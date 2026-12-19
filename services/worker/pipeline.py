"""Single-node leased queue with fencing, bounded recovery and atomic stage outcomes."""

import hashlib
import json
import logging
import sys
import time
from uuid import NAMESPACE_URL, uuid4, uuid5

from services.api.app.contracts import Finding
from services.worker.processes import ProcessFailure, run_bounded

LOG = logging.getLogger("originscope.worker.pipeline")
RECONCILE_INTERVAL_SECONDS = 30.0


class Worker:
    def __init__(self, settings, database, store):
        self.settings, self.database, self.store = settings, database, store
        self.worker_id = str(uuid4())
        self.cf224 = None
        self.dinov3 = None
        self.analyses_since_report = 0
        self._last_reconcile = 0.0

    def claim(self):
        now = time.time()
        with self.database.transaction() as db:
            db.execute("INSERT OR REPLACE INTO worker_heartbeats VALUES (?,?)", (self.worker_id, now))
            stale = db.execute(
                "SELECT * FROM jobs WHERE state='RUNNING' AND lease_until<?", (now,)
            ).fetchall()
            for job in stale:
                if job["attempts"] >= self.settings.max_attempts:
                    db.execute("UPDATE jobs SET state='DEAD' WHERE analysis_id=?", (job["analysis_id"],))
                    db.execute(
                        "UPDATE analyses SET status='FAILED' WHERE analysis_id=?", (job["analysis_id"],)
                    )
                    db.execute(
                        "UPDATE stages SET status='ERROR', reason_code='WORKER_RETRY_EXHAUSTED', "
                        "finished_at=? WHERE analysis_id=? AND status IN ('RUNNING','QUEUED')",
                        (now, job["analysis_id"]),
                    )
                else:
                    db.execute("UPDATE jobs SET state='QUEUED' WHERE analysis_id=?", (job["analysis_id"],))
                    db.execute(
                        "UPDATE stages SET status='QUEUED',started_at=NULL WHERE analysis_id=? "
                        "AND status='RUNNING'",
                        (job["analysis_id"],),
                    )
            job = db.execute(
                "SELECT j.analysis_id FROM jobs j JOIN analyses a USING(analysis_id) "
                "WHERE j.state='QUEUED' ORDER BY a.created_at LIMIT 1"
            ).fetchone()
            if not job:
                return None
            token = str(uuid4())
            db.execute(
                "UPDATE jobs SET state='RUNNING',attempts=attempts+1,lease_until=?,lease_token=? "
                "WHERE analysis_id=?",
                (now + self.settings.lease_seconds, token, job[0]),
            )
            db.execute("UPDATE analyses SET status='RUNNING' WHERE analysis_id=?", (job[0],))
            return job[0], token

    def active(self, db, analysis_id, lease):
        row = db.execute(
            "SELECT * FROM jobs WHERE analysis_id=? AND state='RUNNING' AND lease_token=?",
            (analysis_id, lease),
        ).fetchone()
        return row is not None and row["lease_until"] > time.time()

    def process_one(self, *, force_reconcile: bool = False) -> bool:
        now = time.monotonic()
        if force_reconcile or now - self._last_reconcile >= RECONCILE_INTERVAL_SECONDS:
            self.store.reconcile()
            self._last_reconcile = now
        from services.worker.reporting.jobs import process_one

        if self.analyses_since_report >= 4 and process_one(self):
            self.analyses_since_report = 0
            return True
        job = self.claim()
        if job is None:
            return process_one(self)
        self.execute(*job)
        self.analyses_since_report += 1
        return True

    def execute(self, analysis_id: str, lease: str):
        with self.database.connect() as db:
            names = [
                r[0]
                for r in db.execute(
                    "SELECT name FROM stages WHERE analysis_id=? ORDER BY rowid", (analysis_id,)
                )
            ]
        for name in names:
            with self.database.transaction() as db:
                if not self.active(db, analysis_id, lease):
                    return
                run = db.execute("SELECT * FROM analyses WHERE analysis_id=?", (analysis_id,)).fetchone()
                if run["cancel_requested"]:
                    self.cancel(db, analysis_id)
                    return
                stage = db.execute(
                    "SELECT status FROM stages WHERE analysis_id=? AND name=?", (analysis_id, name)
                ).fetchone()[0]
                if stage in ("COMPLETED", "UNSUPPORTED", "NOT_APPLICABLE", "ERROR"):
                    continue
                evidence = dict(
                    db.execute("SELECT * FROM evidence WHERE evidence_id=?", (run["evidence_id"],)).fetchone()
                )
                config_row = db.execute(
                    "SELECT payload FROM analysis_configs WHERE analysis_id=?", (analysis_id,)
                ).fetchone()
                config = json.loads(config_row[0]) if config_row else {"cf224_enabled": False}
                db.execute(
                    "UPDATE stages SET status='RUNNING',started_at=? WHERE analysis_id=? AND name=?",
                    (time.time(), analysis_id, name),
                )
                db.execute(
                    "UPDATE jobs SET lease_until=? WHERE analysis_id=?",
                    (time.time() + self.settings.lease_seconds, analysis_id),
                )
            stage_started = time.perf_counter()
            try:
                status, reason, finding = self.analyze(
                    name, analysis_id, evidence, config, run["config_sha256"]
                )
            except ProcessFailure as exc:
                status, reason, finding = "CANCELLED" if exc.code == "CANCELLED" else "ERROR", exc.code, None
            except Exception:  # noqa: BLE001 -- a failing plugin must not erase independent stage results
                status, reason, finding = "ERROR", "STAGE_EXECUTION_FAILED", None
            elapsed_ms = int((time.perf_counter() - stage_started) * 1000)
            LOG.info(
                "stage_finished analysis_id=%s stage=%s status=%s reason=%s elapsed_ms=%d",
                analysis_id,
                name,
                status,
                reason or "NONE",
                elapsed_ms,
            )
            with self.database.transaction() as db:
                if not self.active(db, analysis_id, lease):
                    return
                db.execute(
                    "UPDATE stages SET status=?,reason_code=?,finished_at=? WHERE analysis_id=? AND name=?",
                    (status, reason, time.time(), analysis_id, name),
                )
                if finding:
                    db.execute(
                        "INSERT OR IGNORE INTO findings VALUES (?,?,?,?)",
                        (finding.finding_id, analysis_id, name, finding.model_dump_json()),
                    )
        with self.database.transaction() as db:
            if not self.active(db, analysis_id, lease):
                return
            if db.execute(
                "SELECT cancel_requested FROM analyses WHERE analysis_id=?", (analysis_id,)
            ).fetchone()[0]:
                self.cancel(db, analysis_id)
                return
            statuses = [
                r[0] for r in db.execute("SELECT status FROM stages WHERE analysis_id=?", (analysis_id,))
            ]
            final = (
                "COMPLETED"
                if all(s in ("COMPLETED", "NOT_APPLICABLE") for s in statuses)
                else ("PARTIAL" if "COMPLETED" in statuses else "FAILED")
            )
            db.execute("UPDATE analyses SET status=? WHERE analysis_id=?", (final, analysis_id))
            db.execute("UPDATE jobs SET state='DONE',lease_until=NULL WHERE analysis_id=?", (analysis_id,))
            db.execute(
                "INSERT INTO audit_events(object_id,action,at) VALUES (?,?,?)",
                (analysis_id, f"ANALYSIS_{final}", time.time()),
            )

    @staticmethod
    def cancel(db, analysis_id):
        db.execute(
            "UPDATE stages SET status='CANCELLED',finished_at=? WHERE analysis_id=? "
            "AND status IN ('QUEUED','RUNNING')",
            (time.time(), analysis_id),
        )
        db.execute("UPDATE analyses SET status='CANCELLED' WHERE analysis_id=?", (analysis_id,))
        db.execute("UPDATE jobs SET state='DONE',lease_until=NULL WHERE analysis_id=?", (analysis_id,))

    def analyze_cpu(self, name, analysis_id, evidence, settings, config_sha):
        from .forensics.deep_cpu import installed
        from .forensics.engine_cpu import METHODS, supports

        package, release, _ = METHODS[name]
        recipe = settings.get("recipe")
        if not supports(name, recipe):
            return "UNSUPPORTED", "CPU_RECIPE_UNAVAILABLE", None
        if name == "jpeg_coefficients" and evidence["media_type"] != "image/jpeg":
            return "NOT_APPLICABLE", "JPEG_ORIGINAL_REQUIRED", None
        pixels = evidence["width"] * evidence["height"]
        if pixels > 8_000_000 or max(evidence["width"], evidence["height"]) > 8192:
            return "NOT_APPLICABLE", "CPU_DIAGNOSTIC_IMAGE_LIMIT", None
        if min(evidence["width"], evidence["height"]) < 64:
            return "NOT_APPLICABLE", "CPU_DIAGNOSTIC_MINIMUM_SIDE", None
        if not settings.get("enabled"):
            return "UNSUPPORTED", "CPU_METHOD_DEPENDENCY_UNAVAILABLE", None
        if not installed(package, release):
            return "ERROR", "CPU_METHOD_DEPENDENCY_CHANGED", None
        path = self.store.original(evidence["sha256"])
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                return "ERROR", "CHECKSUM_MISMATCH", None
        value = json.loads(run_bounded(
            [sys.executable, "-m", "services.worker.forensics.engine_cpu", name, str(path), recipe],
            timeout=15, max_output=64 * 1024,
        ))
        if value.get("unavailable_reason") == "JPEG_LUMA_COMPONENT_REQUIRED":
            return "NOT_APPLICABLE", "JPEG_LUMA_COMPONENT_REQUIRED", None
        is_jpeg = name == "jpeg_coefficients"
        return "COMPLETED", None, Finding(
            finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
            analysis_id=analysis_id,
            evidence_id=evidence["evidence_id"],
            channel="technical",
            claim_type="JPEG_COEFFICIENT_CONTEXT" if is_jpeg else "REGION_CORRESPONDENCE",
            method_id=name,
            method_version=recipe,
            input_original_sha256=evidence["sha256"],
            method_configuration_sha256=config_sha,
            observed_at=time.time(),
            summary=(
                "Measured encoded JPEG coefficients and ideal aligned requantization hypotheses."
                if is_jpeg else "Checked physically separated regions for geometric feature matches."
            ),
            value=value,
            limitations=[
                "This experimental method contributes no origin verdict.",
                "Routine exports can explain compression traces." if is_jpeg
                else "Natural repetition can produce geometric matches. A pair does not identify the original region.",
            ],
        )

    def analyze(self, name, analysis_id, evidence, config, config_sha):
        if name in config.get("cpu_diagnostics", {}):
            return self.analyze_cpu(name, analysis_id, evidence, config["cpu_diagnostics"][name], config_sha)
        if name in ("cf224", "stability"):
            from services.api.app.model_registry import INFERENCE_RUNTIME

            if config.get("inference_runtime", INFERENCE_RUNTIME) != INFERENCE_RUNTIME:
                return "ERROR", "MODEL_RUNTIME_POLICY_CHANGED", None
        if name == "dinov3":
            from services.api.app.model_registry import DINOV3_RUNTIME

            if config.get("dinov3_runtime", DINOV3_RUNTIME) != DINOV3_RUNTIME:
                return "ERROR", "MODEL_RUNTIME_POLICY_CHANGED", None
        if name == "technical":
            from .forensics.technical import RECIPES

            recipe = config.get("technical_recipe", "bounded-raster-v1")
            if recipe not in RECIPES:
                return "ERROR", "TECHNICAL_RECIPE_UNSUPPORTED", None
            path = self.store.original(evidence["sha256"])
            with path.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                    return "ERROR", "CHECKSUM_MISMATCH", None
            value = json.loads(
                run_bounded(
                    [sys.executable, "-m", "services.worker.forensics.technical", str(path), recipe], timeout=20
                )
            )
            return (
                "COMPLETED",
                None,
                Finding(
                    finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
                    analysis_id=analysis_id,
                    evidence_id=evidence["evidence_id"],
                    channel="technical",
                    claim_type="FILE_STRUCTURAL",
                    method_id="bounded-raster-diagnostics",
                    method_version=recipe.rsplit("-", 1)[1],
                    input_original_sha256=evidence["sha256"],
                    method_configuration_sha256=config_sha,
                    observed_at=time.time(),
                    summary="Container, JPEG encoding and bounded raster statistics were observed; none has a validated AI-origin threshold.",
                    value=value,
                    limitations=[
                        "Quality and compression observations do not establish image origin or identify editing.",
                        "Statistics are measured on a bounded luminance sample and are not camera noise attribution.",
                    ],
                ),
            )
        if name == "generator_traces":
            from .forensics.generator_traces import RECIPE

            if config.get("generator_traces_recipe") != RECIPE:
                return "UNSUPPORTED", "GENERATOR_TRACE_RECIPE_UNAVAILABLE", None
            path = self.store.original(evidence["sha256"])
            with path.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                    return "ERROR", "CHECKSUM_MISMATCH", None
            value = json.loads(run_bounded(
                [sys.executable, "-m", "services.worker.forensics.generator_traces", str(path)],
                timeout=10, max_output=64 * 1024,
            ))
            found = value["generation_traces"] or value["editing_traces"]
            return "COMPLETED", None, Finding(
                finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
                analysis_id=analysis_id,
                evidence_id=evidence["evidence_id"],
                channel="metadata",
                claim_type="GENERATOR_TRACE",
                method_id="generator-traces",
                method_version=RECIPE,
                input_original_sha256=evidence["sha256"],
                method_configuration_sha256=config_sha,
                observed_at=time.time(),
                summary=(
                    f"Found {len(value['traces'])} AI generator trace(s) in the file's metadata."
                    if found else "No AI generator recipe, name or AI-source label was found in the file's metadata."
                ),
                value=value,
                limitations=[
                    "Metadata traces are editable declarations; they can be removed, copied or forged.",
                    "Absence of traces is common for generated images that were exported, shared or screenshotted.",
                ],
            )
        if name == "stability":
            if not config.get("cf224_enabled"):
                return "UNSUPPORTED", "MODEL_NOT_QUALIFIED", None
            with self.database.connect() as db:
                row = db.execute(
                    "SELECT payload FROM findings WHERE analysis_id=? AND stage_name='cf224'", (analysis_id,)
                ).fetchone()
            if not row:
                return "UNSUPPORTED", "BASE_MODEL_RESULT_UNAVAILABLE", None
            if self.cf224 is None:
                from services.api.app.model_registry import qualification

                from .inference.isolated import IsolatedCF224 as CF224

                if qualification(self.settings) != config["model"]:
                    return "ERROR", "MODEL_CONFIGURATION_CHANGED", None
                self.cf224 = CF224(self.settings.data_dir / "models" / "commfor-224" / "model.safetensors")
            from .forensics.stability import inspect_stability

            def check_cancel():
                with self.database.connect() as db:
                    state = db.execute(
                        "SELECT cancel_requested FROM analyses WHERE analysis_id=?", (analysis_id,)
                    ).fetchone()
                if not state or state[0]:
                    raise ProcessFailure("CANCELLED")

            value = inspect_stability(
                self.store.original(evidence["sha256"]),
                self.cf224,
                self.store.root / "quarantine",
                json.loads(row[0])["value"],
                check_cancel,
                recipe_id=config.get("stability_recipe", "jpeg90-jpeg70-resize75-v1"),
                expected_sha256=evidence["sha256"],
            )
            return (
                "COMPLETED",
                None,
                Finding(
                    finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
                    analysis_id=analysis_id,
                    evidence_id=evidence["evidence_id"],
                    channel="diagnostics",
                    claim_type="PROCESSING_SENSITIVITY",
                    method_id="cf224-processing-stability",
                    method_version=value["recipe_id"].rsplit("-", 1)[1],
                    input_original_sha256=evidence["sha256"],
                    method_configuration_sha256=config_sha,
                    observed_at=time.time(),
                    summary="CF-224, the app display name for the unchanged OwensLab commfor-224 classifier, was evaluated on bounded derived copies to measure processing sensitivity, not tampering or origin.",
                    value=value,
                    limitations=[
                        "Four views represent one source image, not four independent detector votes."
                        if "controlled_tests" not in value
                        else "All processed views come from one source image and their responses are correlated.",
                        "No calibrated threshold or accuracy claim is available for these transformed responses.",
                    ],
                ),
            )
        if name in ("metadata", "c2pa"):
            policy = config.get("forensics", {}).get(name)
            if not policy or not policy.get("enabled"):
                return (
                    "UNSUPPORTED",
                    "EXIFTOOL_UNAVAILABLE" if name == "metadata" else "C2PA_SDK_UNAVAILABLE",
                    None,
                )
            path = self.store.original(evidence["sha256"])
            with path.open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                    return "ERROR", "CHECKSUM_MISMATCH", None
            if name == "metadata":
                from .forensics.metadata import inspect_metadata, tool_info

                tool = tool_info()
                if (
                    not tool
                    or tool["executable_sha256"] != policy["executable_sha256"]
                    or tool["version"] != policy["version"]
                ):
                    return "ERROR", "METADATA_TOOL_CHANGED", None
                encoded_size = (
                    (evidence["width"], evidence["height"])
                    if policy.get("adapter_id") == "exiftool-allowlist-v2" else None
                )
                value = inspect_metadata(path, tool, encoded_size=encoded_size)
                summary = "The allowlisted metadata fields are editable declarations, not verified camera provenance."
                claim_type, channel, version = "METADATA_DECLARED", "metadata", policy["version"]
                limitations = [
                    "Missing or editable metadata provides no determination of AI origin.",
                    value["privacy"],
                ]
            else:
                from services.api.app.contracts import ProvenanceRecord

                payload = run_bounded(
                    [
                        sys.executable,
                        "-m",
                        "services.worker.forensics.provenance",
                        str(path),
                        evidence["media_type"],
                    ],
                    stdin=json.dumps(policy).encode(),
                    timeout=20,
                )
                record = ProvenanceRecord.model_validate_json(payload)
                value = record.model_dump()
                if record.presence == "ABSENT":
                    summary = "No supported Content Credentials manifest was found; absence is neutral for image origin."
                elif record.validation == "VALID":
                    summary = (
                        "Content Credentials binding and signature validate; the signer is trusted under the configured policy."
                        if record.trust == "TRUSTED_UNDER_POLICY"
                        else "Content Credentials binding and signature validate; the signer is not trusted under the configured policy."
                    )
                elif record.validation == "INVALID":
                    summary = "Content Credentials validation reported an invalid claim or content binding."
                else:
                    summary = "Content Credentials inspection could not establish binding and signature validity under this policy."
                claim_type, channel, version = "PROVENANCE_PRESENCE", "provenance", policy["sdk_version"]
                limitations = [
                    "Signed assertions do not establish the factual truth of the depicted scene.",
                    "Remote manifest and OCSP fetching are disabled; revocation freshness is not established.",
                    record.privacy,
                ]
            return (
                "COMPLETED",
                None,
                Finding(
                    finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
                    analysis_id=analysis_id,
                    evidence_id=evidence["evidence_id"],
                    channel=channel,
                    claim_type=claim_type,
                    method_id="exiftool-allowlist" if name == "metadata" else "c2pa-reader",
                    method_version=version,
                    input_original_sha256=evidence["sha256"],
                    method_configuration_sha256=config_sha,
                    observed_at=time.time(),
                    summary=summary,
                    value=value,
                    limitations=limitations,
                ),
            )
        if name == "cf224" and config.get("cf224_enabled"):
            from dataclasses import asdict

            from services.api.app.model_registry import qualification

            from .inference.isolated import IsolatedCF224 as CF224

            pinned = qualification(self.settings)
            if pinned != config["model"]:
                return "ERROR", "MODEL_CONFIGURATION_CHANGED", None
            if self.cf224 is None:
                self.cf224 = CF224(self.settings.data_dir / "models" / "commfor-224" / "model.safetensors")
            with self.store.original(evidence["sha256"]).open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                    return "ERROR", "CHECKSUM_MISMATCH", None
            result = self.cf224.predict(self.store.original(evidence["sha256"]))
            return (
                "COMPLETED",
                None,
                Finding(
                    finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
                    analysis_id=analysis_id,
                    evidence_id=evidence["evidence_id"],
                    channel="statistical",
                    claim_type="MODEL_ORIGIN_SIGNAL",
                    method_id="commfor-224",
                    method_version=pinned["weights_revision"],
                    input_original_sha256=evidence["sha256"],
                    method_configuration_sha256=config_sha,
                    observed_at=time.time(),
                    summary="CF-224, the app display name for the unchanged OwensLab commfor-224 classifier, scored this image. The origin verdict applies development operating bands to this score; it is not a calibrated probability.",
                    value={
                        **asdict(result),
                        **asdict(self.cf224.describe()),
                        "threshold_policy": None,
                        "interpretation": "sigmoid(raw_logit), higher is synthetic; not a probability of image origin",
                    },
                    limitations=[
                        "No operating-domain calibration or independent benchmark has been established.",
                        "Implementation parity on QA rasters does not establish detector accuracy.",
                        "Encoded orientation matches upstream; preview orientation may differ.",
                    ],
                ),
            )
        if name == "dinov3" and config.get("dinov3_enabled"):
            from dataclasses import asdict

            from services.api.app.model_registry import dinov3_qualification

            from .inference.isolated_dinov3 import IsolatedDINOv3

            pinned = dinov3_qualification(self.settings)
            if pinned != config.get("dinov3_model"):
                return "ERROR", "MODEL_CONFIGURATION_CHANGED", None
            if self.dinov3 is None:
                self.dinov3 = IsolatedDINOv3(self.settings.data_dir / "models" / "dinov3l-lora")
            with self.store.original(evidence["sha256"]).open("rb") as handle:
                if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                    return "ERROR", "CHECKSUM_MISMATCH", None
            result = self.dinov3.predict(self.store.original(evidence["sha256"]))
            return (
                "COMPLETED",
                None,
                Finding(
                    finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
                    analysis_id=analysis_id,
                    evidence_id=evidence["evidence_id"],
                    channel="statistical",
                    claim_type="MODEL_ORIGIN_SIGNAL",
                    method_id="dinov3l-lora",
                    method_version=pinned["source_commit"],
                    input_original_sha256=evidence["sha256"],
                    method_configuration_sha256=config_sha,
                    observed_at=time.time(),
                    summary="FVT-639, the team-trained secondary classifier (DINOv3-L LoRA, step 4,687 EMA, 5 native 256 px crops), scored this image for cross-detector triage; it is not a calibrated probability.",
                    value={
                        **asdict(result),
                        **asdict(self.dinov3.describe()),
                        "threshold_policy": None,
                        "interpretation": "sigmoid(mean_5crop_logit), higher is synthetic; not a probability of image origin",
                    },
                    limitations=[
                        "NB-9 measured strong ranking (T2 AUC 0.9874, T3 AUC 0.9739) alongside 15.2%/5.8% T3 FPRs at nominal 5%/1% R-cal targets.",
                        "No hard production cutoff or universal source-independent accuracy is claimed.",
                        "EXIF orientation is applied with 16-px JPEG grid alignment matching NB-9 evaluation.",
                    ],
                ),
            )
        if name in ("metadata", "c2pa", "cf224", "dinov3"):
            reasons = {
                "metadata": "EXIFTOOL_NOT_INTEGRATED",
                "c2pa": "C2PA_NOT_QUALIFIED",
                "cf224": "MODEL_NOT_QUALIFIED",
                "dinov3": "MODEL_NOT_QUALIFIED",
            }
            return "UNSUPPORTED", reasons[name], None
        if name == "integrity":
            with self.store.original(evidence["sha256"]).open("rb") as handle:
                actual = hashlib.file_digest(handle, "sha256").hexdigest()
            if actual != evidence["sha256"]:
                return "ERROR", "CHECKSUM_MISMATCH", None
            channel, claim, summary = (
                "custody",
                "BYTE_INTEGRITY",
                "Stored bytes match the digest recorded at upload.",
            )
            value = {"sha256": actual, "scope": "since application intake"}
            limitations = ["This does not establish historical camera provenance or scene truth."]
            version = "sha256-python-v1"
        else:
            channel, claim, summary = (
                "technical",
                "FILE_STRUCTURAL",
                "The accepted still image has recorded container dimensions.",
            )
            value = {
                key: evidence[key] for key in ("media_type", "width", "height", "size", "preview_sha256")
            }
            limitations = [
                "Container properties do not attribute image origin.",
                "Dimensions refer to the original encoded raster.",
            ]
            version = "ingest-receipt-v1"
            if config.get("container_recipe"):
                from .forensics.container import RECIPE

                if config["container_recipe"] != RECIPE:
                    return "UNSUPPORTED", "CONTAINER_RECIPE_UNAVAILABLE", None
                path = self.store.original(evidence["sha256"])
                with path.open("rb") as handle:
                    if hashlib.file_digest(handle, "sha256").hexdigest() != evidence["sha256"]:
                        return "ERROR", "CHECKSUM_MISMATCH", None
                value["inventory"] = json.loads(run_bounded(
                    [sys.executable, "-m", "services.worker.forensics.container", str(path)],
                    timeout=8, max_output=32 * 1024,
                ))
                version = RECIPE
                summary = "Measured the original signature and bounded container structure."
        finding = Finding(
            finding_id=str(uuid5(NAMESPACE_URL, f"{analysis_id}/{name}/{config_sha}")),
            analysis_id=analysis_id,
            evidence_id=evidence["evidence_id"],
            channel=channel,
            claim_type=claim,
            method_id=name,
            method_version=version,
            input_original_sha256=evidence["sha256"],
            method_configuration_sha256=config_sha,
            observed_at=time.time(),
            summary=summary,
            value=value,
            limitations=limitations,
        )
        return "COMPLETED", None, finding
