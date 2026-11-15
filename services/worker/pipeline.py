"""Single-node leased queue with fencing, bounded recovery and atomic stage outcomes."""

import hashlib
import json
import time
from uuid import NAMESPACE_URL, uuid4, uuid5

from services.api.app.analysis import STAGES
from services.api.app.contracts import Finding


class Worker:
    def __init__(self, settings, database, store):
        self.settings, self.database, self.store = settings, database, store
        self.worker_id = str(uuid4())
        self.cf224 = None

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

    def process_one(self) -> bool:
        self.store.reconcile()
        job = self.claim()
        if job is None:
            return False
        self.execute(*job)
        return True

    def execute(self, analysis_id: str, lease: str):
        for name in STAGES:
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
                if stage in ("COMPLETED", "UNSUPPORTED", "ERROR"):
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
            try:
                status, reason, finding = self.analyze(
                    name, analysis_id, evidence, config, run["config_sha256"]
                )
            except Exception:  # noqa: BLE001 -- a failing plugin must not erase independent stage results
                status, reason, finding = "ERROR", "STAGE_EXECUTION_FAILED", None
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
                if all(s == "COMPLETED" for s in statuses)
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

    def analyze(self, name, analysis_id, evidence, config, config_sha):
        if name == "cf224" and config.get("cf224_enabled"):
            from dataclasses import asdict

            from services.api.app.model_registry import qualification

            from .inference.cf224 import CF224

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
                    summary="CF-224 produced an experimental model signal; no calibrated origin decision is available.",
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
        if name in ("metadata", "c2pa", "cf224"):
            reasons = {
                "metadata": "EXIFTOOL_NOT_INTEGRATED",
                "c2pa": "C2PA_NOT_QUALIFIED",
                "cf224": "MODEL_NOT_QUALIFIED",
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
