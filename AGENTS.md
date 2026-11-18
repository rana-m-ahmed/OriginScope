# OriginScope engineering map

Read `README.md`, `docs/implementation_reports/ARCHITECTURE_AS_BUILT.md`, then the module you need.
The user's kickoff overrides the attachments on sequencing: functionality and engineering first; basic UI.
The supplied v3 plans are product context, not evidence that referenced historical code or experiments exist.
Backend development and validation run locally in virtual environments. Docker is not required or a release blocker.

## Boundaries

- `services/api/app/contracts.py`: Pydantic source of truth; regenerate OpenAPI and TS after contract changes.
- `services/api/app/evidence.py`: original storage, access grants, refcounts, expiry and reconciliation.
- `workspace_contracts.py`, `owners.py`, `cases.py`, `case_routes.py`: local owners, bounded case notes and retention grants.
- `benchmark_contracts.py`, `benchmark_preflight.py`, `benchmarks.py`: immutable dataset QA and frozen run intent. Never persist raw image capabilities.
- `services/worker/benchmarks/`: real checkpoint execution, fencing and development-only metrics; `scripts/recompute_benchmark.py` validates exports.
- `services/api/app/analysis.py`: durable analysis intent, queries, deterministic finding-linked assessment.
- `services/api/app/verdict.py`: typed declaration-scoped origin verdicts; queued work stays pending, unvalidated model output stays inconclusive.
- `services/worker/pipeline.py`: leased jobs and stage execution. Never infer a model score in an API route.
- `apps/web/components`: thin typed client, in-memory capability tokens, semantic basic UI.
- `private-workspace.tsx`, `case-manager.tsx`, `benchmark-manager.tsx`: functional private workflows. Never persist owner/image keys in browser storage.
- `services/worker/inference/isolated.py`, `resident.py`, `service.py`: resident model child with deadlines, bounded transport, cleanup and confined image paths. Do not edit the pinned native adapter for orchestration changes.
- `ml/`: upstream audit and model qualification. No training without licensed data and approved split/resource gates.
- `docs/implementation_reports`: current execution truth; update receipts when capability changes.

Keep the modular monolith plus separate worker. Add modules only for implemented behavior.
Do not add placeholder endpoints, copied DTOs, arbitrary model URLs, secret tokens to URLs, or synthetic production scores.
Originals never change. C2PA validity, signer trust, editable EXIF and model signals stay separate.
Every automatic summary claim references completed findings. A blocked parser cannot report absent credentials.

## Checks

From root: `python -m pytest -q`, `python -m ruff check services scripts`, `python -m scripts.export_openapi`.
From `apps/web`: `npm.cmd run contracts`, `npm.cmd run typecheck`, `npm.cmd run build`, `npm.cmd run test:e2e`.
Use a workspace `--basetemp .data/pytest-<unique>` if host Temp ACLs block pytest; disable its cache if necessary.
Do not commit `.data`, images, checkpoints, virtual environments or tokens. Keep schemas and lockfiles committed.
Do not deploy publicly or alter external accounts. SQLite is single-node private mode, not a horizontal scaling claim.

## Interpretation and report boundaries

`interpretation.py` and `source_types.py` own scoped evidence weights and exact IPTC declaration semantics.
`references.py` supplies primary references frozen into reports. Every interpretation panel must resolve both
finding IDs and reference IDs. Examples must stay explicitly hypothetical. Strong byte/credential evidence is
strong only within its stated scope; never sum channels or label sigmoid as an origin probability.
`technical.py` emits descriptive measurements without AI thresholds. `stability.py` is opt-in and bounded; four
views are one image, not independent votes. Preserve the native CF orientation and immutable originals.
`forensics/multiscale.py` owns versioned Haar detail context and geometric model crop coverage, never origin
classification. `inference/input_policy.py` bounds native resized-raster allocation before the pinned adapter.
The report renderer escapes all dynamic text before static flowable markup; never accept user HTML/image URLs.
`reporting/visual_report.py` dispatches versioned consumer PDFs; `compact.py` owns the two-page consumer layout;
`reader.py` owns scoped color flags, qualitative comparisons and embedded-image validation. `visuals.py` owns
legacy vector measurement charts. The thin `render.py` entry point validates output in the bounded child process.
`report_document.py` freezes the shared reader projection; `editorial.py` owns investigation-reader-v1 PDFs.
The web report reader consumes the typed READY-only document endpoint. Keep its grants in memory, verify
picture hashes, and clear private content on lock/expiry. Shared theme tokens and pinned fonts serve both formats.
Keep published reader projections reproducible. Version new copy/selection semantics instead of invalidating
stored documents when changing the builder or its measurement catalog.
Only a hashed server-sanitized JPEG embedded in the immutable snapshot may be pictured. Never load image paths/URLs
from report text. Contrast/entropy/compression are context, with no invented camera/AI bands or origin thresholds.
Red currently means a valid signed generative declaration, amber means review, green means only its named check
passed. Do not turn an uncalibrated detector response into a red/green verdict. Keep exact recipes and findings in JSON.
Reports should prioritize human interpretation, clear units, references and viewpoints; raw structured values
belong in report.json. Keep reviewer notes separate and unverified. Inspect rendered pagination after report edits.
