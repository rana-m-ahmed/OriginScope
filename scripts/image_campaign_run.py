"""Live black-box model/application campaign. Private state contains keys; public results never do."""

import hashlib
import json
import secrets
import subprocess
import sys
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import httpx
from pypdf import PdfReader

from scripts.verify_report_bundle import verify
from services.api.app.config import Settings
from services.api.app.database import Database
from services.api.app.owners import create_owner
from services.worker.benchmarks.metrics import calculate

ROOT = Path(".data/rigorous-campaign-20261116")


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Campaign:
    def __init__(self):
        self.prepared = json.loads((ROOT / "prepared.json").read_bytes())
        assert sha((ROOT / "prepared.json").read_bytes()) == (ROOT / "prepared.sha256").read_text().strip()
        self.state_path = ROOT / "private-state.json"
        self.lock = threading.RLock()
        self.state = (
            json.loads(self.state_path.read_bytes())
            if self.state_path.exists()
            else {"uploads": {}, "analyses": {}, "datasets": {}, "runs": {}, "reports": {}, "checks": []}
        )
        self.client = httpx.Client(base_url="http://127.0.0.1:8000", timeout=45)
        self.database = Database(Settings().data_dir)
        for name in ("analyses", "benchmarks", "reports"):
            (ROOT / name).mkdir(exist_ok=True)
        if "owner" not in self.state:
            info, token = create_owner(self.database, "Disposable rigorous campaign")
            other, other_token = create_owner(self.database, "Disposable campaign outsider")
            self.state.update(
                owner={"owner_id": info.owner_id, "token": token},
                other={"owner_id": other.owner_id, "token": other_token},
                started_at=datetime.now(UTC).isoformat(),
            )
            self.save()
        self.headers = {"Authorization": "Bearer " + self.state["owner"]["token"]}

    def save(self):
        with self.lock:
            temporary = self.state_path.with_suffix(".pending")
            temporary.write_text(json.dumps(self.state, indent=2))
            temporary.replace(self.state_path)

    def check(self, name, passed, detail):
        with self.lock:
            self.state["checks"].append({"name": name, "passed": bool(passed), "detail": detail})
            self.save()

    def request(self, method, path, **kwargs):
        response = self.client.request(method, path, headers=kwargs.pop("headers", self.headers), **kwargs)
        response.raise_for_status()
        return response

    def keyed(self, text):
        return {**self.headers, "Idempotency-Key": sha(text.encode())[:40]}

    def case(self, label):
        key = "case_" + label
        if key not in self.state:
            self.state[key] = self.request(
                "POST", "/v1/cases", json={"title": "Image challenge / " + label}, headers=self.keyed(key)
            ).json()["case_id"]
            self.save()
        return self.state[key]

    def upload(self, row, case_id):
        identifier = row["image_id"]
        with self.lock:
            item = self.state["uploads"].setdefault(identifier, {"token": secrets.token_urlsafe(32)})
            self.save()
        if "receipt" not in item:
            content = Path(row["path"]).read_bytes()
            assert sha(content) == row["sha256"]
            media = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}[row["format"]]
            response = self.request(
                "POST",
                "/v1/evidence",
                content=content,
                headers={
                    "Authorization": "Bearer " + item["token"],
                    "Idempotency-Key": sha(identifier.encode())[:40],
                    "Content-Type": media,
                },
            ).json()
            with self.lock:
                item["receipt"] = response
            self.check(
                "upload_identity:" + identifier,
                response["sha256"] == row["sha256"],
                "Server receipt agrees with immutable campaign input.",
            )
            self.save()
        if not item.get("attached"):
            self.request(
                "POST",
                f"/v1/cases/{case_id}/evidence",
                json={
                    "evidence_id": item["receipt"]["evidence_id"],
                    "access_token": item["token"],
                    "retain_days": 1,
                },
            )
            with self.lock:
                item["attached"] = True
            self.save()
        return item["receipt"]

    def enqueue(self, row, mode):
        identifier = row["image_id"]
        if identifier not in self.state["analyses"]:
            run = self.request(
                "POST",
                "/v1/analyses",
                json={
                    "evidence_id": self.state["uploads"][identifier]["receipt"]["evidence_id"],
                    "mode": mode,
                },
                headers=self.keyed("analysis:" + identifier),
            ).json()
            self.state["analyses"][identifier] = {
                "analysis_id": run["analysis_id"],
                "mode": mode,
                "queued_at": time.time(),
            }
            self.save()

    def wait_analyses(self, rows):
        remaining = {r["image_id"] for r in rows}
        deadline = time.monotonic() + 1200
        while remaining:
            for identifier in list(remaining):
                entry = self.state["analyses"][identifier]
                path = ROOT / "analyses" / (identifier + ".json")
                if entry.get("terminal") and path.exists():
                    remaining.remove(identifier)
                    continue
                result = self.request("GET", "/v1/analyses/" + entry["analysis_id"]).json()
                if result["status"] not in ("QUEUED", "RUNNING"):
                    path.write_text(json.dumps(result, indent=2))
                    entry.update(
                        terminal=True,
                        status=result["status"],
                        elapsed_seconds=time.time() - entry["queued_at"],
                    )
                    self.check(
                        "analysis_completed:" + identifier,
                        result["status"] == "COMPLETED",
                        {
                            "status": result["status"],
                            "stages": [
                                {k: s[k] for k in ("name", "status", "reason_code")} for s in result["stages"]
                            ],
                        },
                    )
                    remaining.remove(identifier)
                    self.save()
            if time.monotonic() > deadline:
                raise RuntimeError("Campaign analysis deadline exceeded")
            if remaining:
                time.sleep(0.75)

    def benchmark(self, condition, rows):
        if condition not in self.state["datasets"]:
            manifest = {
                "name": "Development image challenge / " + condition,
                "task": "FULL_SYNTHETIC_ORIGIN_BINARY",
                "source_url": "local:rigorous-campaign-20261116",
                "license": "Camera: documented CC0/public domain; AI: project-generated for authorized private testing; no redistribution inferred",
                "rights": "DECLARED_PRIVATE_USE_ALLOWED",
                "ancestry": "UNVERIFIED",
                "exposure": "DEVELOPMENT_EXPOSED",
                "retain_days": 1,
                "images": [
                    {
                        "image_id": row["image_id"],
                        "evidence_id": self.state["uploads"][row["image_id"]]["receipt"]["evidence_id"],
                        "sha256": row["sha256"],
                        "format": row["format"],
                        "source": "generated_builtin" if row["label"] else "documented_camera",
                        "parent_id": row["parent_id"],
                        "label": row["label"],
                        "generator": "OpenAI built-in image_gen; underlying version unexposed"
                        if row["label"]
                        else None,
                        "role": "DEVELOPMENT",
                    }
                    for row in rows
                ],
            }
            data = self.request(
                "POST", "/v1/benchmarks/datasets", json=manifest, headers=self.keyed("dataset:" + condition)
            ).json()
            assert data["preflight"]["status"] == "READY_DEVELOPMENT_ONLY", data
            self.state["datasets"][condition] = data
            self.save()
        if condition not in self.state["runs"]:
            self.state["runs"][condition] = self.request(
                "POST",
                "/v1/benchmarks/runs",
                json={"dataset_id": self.state["datasets"][condition]["dataset_id"]},
                headers=self.keyed("benchmark:" + condition),
            ).json()["run_id"]
            self.save()

    def finish_benchmarks(self):
        results = {}
        for condition, run_id in self.state["runs"].items():
            deadline = time.monotonic() + 1200
            while True:
                run = self.request("GET", "/v1/benchmarks/runs/" + run_id).json()
                if run["status"] not in ("QUEUED", "RUNNING"):
                    break
                if time.monotonic() > deadline:
                    raise RuntimeError("Campaign benchmark deadline exceeded")
                time.sleep(0.5)
            response = self.request("GET", f"/v1/benchmarks/runs/{run_id}/export")
            path = ROOT / "benchmarks" / (condition + ".json")
            path.write_bytes(response.content)
            self.check(
                "benchmark_export_hash:" + condition,
                sha(response.content) == response.headers["X-Artifact-SHA256"],
                "Detached response digest verified.",
            )
            self.check(
                "benchmark_completed:" + condition,
                run["status"] == "COMPLETED" and len(run["predictions"]) == 16,
                {"status": run["status"], "row_count": len(run["predictions"]), "reason": run["reason_code"]},
            )
            if run["status"] in ("COMPLETED", "PARTIAL"):
                replay = subprocess.run(
                    [sys.executable, "-m", "scripts.recompute_benchmark", str(path)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=False,
                )
                self.check(
                    "independent_process_replay:" + condition,
                    replay.returncode == 0 and json.loads(replay.stdout)["status"] == "RECOMPUTED",
                    "Separate-process replay of published metric code; not independent ground truth.",
                )
            results[condition] = run
        return results

    def report(self, row):
        identifier = row["image_id"]
        if identifier not in self.state["reports"]:
            self.state["reports"][identifier] = self.request(
                "POST",
                "/v1/reports",
                json={
                    "analysis_id": self.state["analyses"][identifier]["analysis_id"],
                    "case_id": self.state["case_normalized"],
                    "include_case_notes": True,
                },
                headers=self.keyed("report:" + identifier),
            ).json()["report_id"]
            self.save()
        report_id = self.state["reports"][identifier]
        deadline = time.monotonic() + 180
        while True:
            result = self.request("GET", "/v1/reports/" + report_id).json()
            if result["status"] in ("READY", "ERROR"):
                break
            if time.monotonic() > deadline:
                raise RuntimeError("Report deadline exceeded")
            time.sleep(0.5)
        self.check("report_ready:" + identifier, result["status"] == "READY", result["reason_code"])
        if result["status"] != "READY":
            return
        folder = ROOT / "reports" / identifier
        folder.mkdir(exist_ok=True)
        for kind, name in (
            ("pdf", "report.pdf"),
            ("json", "report.json"),
            ("receipt", "receipt.json"),
            ("bundle", "reviewer-bundle.zip"),
        ):
            response = self.request("GET", f"/v1/reports/{report_id}/{kind}")
            (folder / name).write_bytes(response.content)
            self.check(
                "report_hash:" + identifier + ":" + kind,
                sha(response.content) == response.headers["X-Artifact-SHA256"],
                "Verified downloaded artifact bytes.",
            )
        passed = verify(folder / "reviewer-bundle.zip")["status"] == "BYTE_AND_REFERENCE_CHECKS_PASSED"
        self.check(
            "report_references:" + identifier, passed, "Finding, verdict and primary-reference links resolve."
        )
        pages = PdfReader(folder / "report.pdf").pages
        text = " ".join(p.extract_text() for p in pages)
        self.check(
            "report_structure:" + identifier,
            "VERDICT:" in pages[0].extract_text()
            and all(not p.get("/Annots") for p in pages)
            and all(len(p.extract_text()) > 100 for p in pages),
            {
                "pages": len(pages),
                "verdict_first": "VERDICT:" in pages[0].extract_text(),
                "tokens_excluded": self.state["owner"]["token"] not in text,
            },
        )
        wrong = {"Authorization": "Bearer " + self.state["other"]["token"]}
        self.check(
            "private_report_denial:" + identifier,
            self.client.get(f"/v1/reports/{report_id}/pdf", headers=wrong).status_code == 404,
            "Another valid owner cannot read this report.",
        )
        anonymous = {"Authorization": "Bearer " + self.state["uploads"][identifier]["token"]}
        self.check(
            "anonymous_case_report_denial:" + identifier,
            self.client.get(f"/v1/reports/{report_id}/pdf", headers=anonymous).status_code == 404,
            "Original image capability cannot reveal case notes.",
        )

    def execute(self):
        rows = self.prepared["rows"]
        self.state["model_card"] = self.request("GET", "/v1/models").json()[0]
        assert self.state["model_card"]["status"] == "QUALIFIED_LOCAL_ASSET"
        main_case = self.case("normalized")
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda row: self.upload(row, main_case), rows))
        self.request(
            "POST",
            f"/v1/cases/{main_case}/notes",
            json={
                "text": "Campaign labels come from controlled generation or documented camera sources. They are test inputs and were not supplied to the automatic verdict policy."
            },
            headers=self.keyed("curator-note"),
        )
        for condition in dict.fromkeys(row["condition"] for row in rows):
            selected = [r for r in rows if r["condition"] == condition]
            self.benchmark(condition, selected)
            for row in selected:
                self.enqueue(row, "deep" if condition == "native_rgb_png" else "quick")
            self.wait_analyses(selected)
            print(json.dumps({"condition": condition, "analyses_finished": len(selected)}), flush=True)
        native_rows = []
        for source in self.prepared["sources"]:
            from PIL import Image

            with Image.open(source["path"]) as image:
                encoding = image.format
            native_rows.append(
                {
                    **source,
                    "image_id": source["id"] + "__preserved_source",
                    "format": encoding,
                    "parent_id": source["id"],
                    "condition": "preserved_source",
                }
            )
        for row in native_rows:
            self.upload(row, self.case("preserved"))
            self.enqueue(row, "quick")
        self.wait_analyses(native_rows)
        benchmarks = self.finish_benchmarks()
        observations = []
        for row in rows + native_rows:
            result = json.loads((ROOT / "analyses" / (row["image_id"] + ".json")).read_bytes())
            model = next(
                (f["value"] for f in result["findings"] if f["claim_type"] == "MODEL_ORIGIN_SIGNAL"), {}
            )
            evidence_id = self.state["uploads"][row["image_id"]]["receipt"]["evidence_id"]
            response = self.request("GET", f"/v1/evidence/{evidence_id}/content")
            self.check(
                "post_analysis_original_integrity:" + row["image_id"],
                sha(response.content) == row["sha256"] == response.headers["X-Artifact-SHA256"],
                "All analysis processing preserved the submitted original bytes.",
            )
            observations.append(
                {
                    "image_id": row["image_id"],
                    "parent_id": row["parent_id"],
                    "label": row["label"],
                    "condition": row["condition"],
                    "sha256": row["sha256"],
                    "status": result["status"],
                    "raw_logit": model.get("raw_logit"),
                    "sigmoid_score": model.get("sigmoid_score"),
                    "verdict": result["assessment"]["verdict"],
                    "stage_outcomes": [
                        {k: s[k] for k in ("name", "status", "reason_code")} for s in result["stages"]
                    ],
                }
            )
        for condition, run in benchmarks.items():
            for prediction in run["predictions"]:
                observed = next(r for r in observations if r["image_id"] == prediction["image_id"])
                equal = (
                    observed["raw_logit"] is not None
                    and prediction["raw_logit"] is not None
                    and abs(observed["raw_logit"] - prediction["raw_logit"]) <= 1e-5
                )
                self.check(
                    "analysis_benchmark_parity:" + prediction["image_id"],
                    equal,
                    "Same input, checkpoint and native preprocessing agree within 1e-5 raw logit.",
                )
        for condition in benchmarks:
            for prefix in ("ai-astronaut", "camera-astronaut"):
                self.report(
                    next(row for row in rows if row["parent_id"] == prefix and row["condition"] == condition)
                )
        diagnostics = {
            condition: {
                str(t): calculate(run["predictions"], "FULL_SYNTHETIC_ORIGIN_BINARY", t)
                for t in (0.1, 0.5, 0.9)
            }
            for condition, run in benchmarks.items()
            if run["status"] in ("COMPLETED", "PARTIAL")
        }
        summary = {
            "plan_sha256": self.prepared["plan_sha256"],
            "prepared_sha256": sha((ROOT / "prepared.json").read_bytes()),
            "model_card": self.state["model_card"],
            "observations": observations,
            "benchmarks": benchmarks,
            "diagnostic_thresholds": diagnostics,
            "checks": self.state["checks"],
            "verdict_counts": dict(Counter(r["verdict"]["code"] for r in observations)),
            "scope": "Small development-only challenge. Variants are repeated observations of 16 parents. Thresholds are diagnostic only, not fitted or deployed.",
        }
        (ROOT / "results.json").write_text(json.dumps(summary, indent=2))
        self.state["status"] = "SCORED"
        self.save()
        print(
            json.dumps(
                {
                    "status": "SCORED",
                    "analyses": len(observations),
                    "checks": len(self.state["checks"]),
                    "failed_checks": sum(not c["passed"] for c in self.state["checks"]),
                }
            ),
            flush=True,
        )
        assert all(c["passed"] for c in self.state["checks"]), (
            "Campaign software checks failed; see results.json"
        )


if __name__ == "__main__":
    Campaign().execute()
