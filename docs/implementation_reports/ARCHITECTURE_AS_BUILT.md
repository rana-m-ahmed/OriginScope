# Architecture as built

This is a modular monolith with a separate worker process. The web app is deliberately basic.
The current product slice is Quick Check, not the full v3 roadmap.

```mermaid
flowchart LR
  Web[Next.js typed UI] --> API[FastAPI: auth, intake, queries]
  API --> DB[(SQLite WAL: evidence, intent, stages, findings)]
  API --> Files[Private originals and sanitized previews]
  Worker[Separate leased worker] --> DB
  Worker --> Files
  Worker --> CF[Resident qualified CF-224 CPU adapter]
  DB --> Assessment[Deterministic finding-linked assessment]
  Assessment --> API
```

## Change boundaries

Transport lives in `main.py`; contracts in `contracts.py`; original storage/authorization in `evidence.py`;
analysis intent/query/assessment in `analysis.py`; stage orchestration in `services/worker/pipeline.py`.
`ModelAdapter` is a typed protocol. CF-224 imports torch/timm only in the worker's model path.
OpenAPI and TypeScript definitions are generated, and `openapi-fetch` uses the generated `paths` types.
No Python/TS DTO pairs are maintained manually. The binary browser upload uses a narrow Blob serializer override
because OpenAPI's binary schema maps to TypeScript string; response/error schemas remain generated and typed.

## Identity and storage

The request stream is capped at 20 MiB, SHA-256 hashed before decode, fsynced in private quarantine and validated
by a timeout-bound Pillow child process (30 MP, 16k maximum dimension, still JPEG/PNG/WebP).
The child returns a separately sanitized JPEG derivative: EXIF orientation applied, RGB raster only, maximum 1280px.
Original bytes are atomically renamed to their digest key and are never transformed.

An immediate transaction fences object finalization, duplicate reference changes and deletion/reconciliation.
Each logical upload has an independent UUID and hashed capability token with expiry, including duplicate bytes.
The preview has its own digest. No filename is used as a storage path; user filenames are not retained.
Cross-owner dedup existence is not exposed. Physical dedup is local implementation detail, not authorization.

The DB owns reference counts. A crash after filesystem rename but before commit can leave only an orphan;
reconciliation deletes files without committed references. Expired grants deny reads before physical TTL cleanup.
Worker/startup cleanup purges expired records and unreachable originals/previews. Backup purge and power-loss
durability of directory metadata have not been certified.

## Persistence and migration

Versioned SQL migrations create stored_objects, evidence, analyses, stages, findings, jobs, audit_events,
worker_heartbeats and immutable per-run analysis_configs. Foreign keys cascade analysis records on evidence deletion.
The current persistence adapter is SQLite-specific. PostgreSQL requires an explicit later adapter/migration;
it is not claimed to work by changing a connection string. Cases/reports/benchmarks will get real schemas when implemented.

## Durable execution

Analysis and job intent commit in the same DB transaction: there is no queue dispatch gap.
`BEGIN IMMEDIATE` serializes claims. Lease tokens fence stale workers; expired leases replay unfinished stages,
with three maximum attempts and a dead state on exhaustion. Stage outcome and finding commit atomically.
Completed stages replay without duplicate findings (deterministic UUID and unique analysis/stage constraint).
Cancellation is best effort between stages. A fresh analysis creates a new revision; there is no silent score replacement.
Admission bounds pending jobs at 100. Worker heartbeat is separate from model qualification.

The local queue supports a private single node, not horizontal scale. No Redis/RQ, PostgreSQL, SSE or distributed
broker is claimed. Scaling should replace the queue/repository layer, retaining domain contracts and findings.
Parser failures don't erase independent stage results. Unknown stage exceptions become typed ERROR states.

## Model contract

The administrator-controlled manifest pins official source/weights/processor revisions, exact weight SHA, adapter
source hash, processing semantics, direction, license and tested runtime. Qualification checks source hashes and
compares the official class/transform against the adapter. The official constructor's redundant base download is
suppressed; strict full-state loading replaces every parameter. No user-supplied checkpoint or remote code executes
in production. Safetensors only. The original encoded raster (RGB, no EXIF transpose) matches upstream inference;
the preview's display orientation is a separate derivative policy.

Per-run config snapshots include the model manifest. Enabled jobs fail if qualification changes. Before load the
worker verifies the weight hash and runtime; before inference it rechecks the original digest. The model stays resident.
No threshold is calibrated: raw logit and sigmoid score are model response, not probability of AI origin.

## Current constraints

Tokens live only in UI memory; page reload loses access. The basic UI polls at 1.2 seconds.
No durable browser session, case auth, PDF report or hosted/public mode is implemented.
Metadata and C2PA are explicitly UNSUPPORTED, not negative/ABSENT findings.
All current claims cite successful findings; the assessment stays INSUFFICIENT_EVIDENCE.
