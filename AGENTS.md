# OriginScope engineering map

Read [README.md](README.md), [REPO_INDEX.md](REPO_INDEX.md), and the `README.md` index inside the directory you are editing.
Backend development and validation run locally in `.venv` / `.venv-ml`. Docker is optional and not a release blocker.
Cases and benchmarks were removed cleanly in migration `012_remove_cases_and_benchmarks.sql`; do not reintroduce dead case/benchmark routes or tables.

## Boundaries

- `services/api/app/contracts.py`: Pydantic source of truth; regenerate OpenAPI and TS after contract changes.
- `services/api/app/evidence.py`: immutable original storage, capability token checks, expiry and reconciliation.
- `services/api/app/gateway.py`, `apps/web/app/api/[...path]/route.ts`: optional trusted server-to-server proxy boundary (`ORIGINSCOPE_GATEWAY_SECRET`).
- `services/api/app/database.py`: SQLite WAL storage and job-queue boundary (`queue_counts()`, `prune_runtime_tables()`). Cases, benchmarks, owners, and browser sessions were removed cleanly (`012` / `013`).
- `services/api/app/analysis.py`: durable analysis intent, queries, deterministic finding-linked assessment and model cards.
- `services/api/app/verdict.py`: typed origin verdicts. `origin-verdict-v2` ranks signed C2PA, then metadata generator traces, then paired detector bands (primary `commfor-224` / CF-224 strong 0.85, elevated 0.60, weak 0.40; secondary `dinov3l-lora` / FVT-639 corroborates without summing scores). Low scores never imply camera capture. v1 stays frozen for old analyses.
- `services/api/app/origin_reading.py`: three-part reading projection (result, evidence in favour, evidence against) for `report-v14` / `investigation-reader-v10`.
- `services/worker/forensics/generator_traces.py`: bounded metadata-only scan for generator recipes, names and AI labels; never echo matched text.
- `services/worker/pipeline.py`: leased jobs and stage execution. Never infer a model score in an API route.
- `services/worker/inference/`: isolated resident child processes for `commfor-224` (`isolated.py`, `service.py`, `cf224.py`) and `dinov3l-lora` (`isolated_dinov3.py`, `dinov3_service.py`, `dinov3_lora.py`). Do not edit the pinned native `cf224.py` adapter for orchestration changes.
- `apps/web/components/`: thin typed client, in-memory capability tokens, semantic UI.
- `scripts/run_local.py`: one-command local launcher (builds web, enables qualified models, starts API/worker/web).
- UI system: tokens in `apps/web/app/theme.css`, one ordered `styles.css`, rules in `docs/ui-ux-redesign/02-design-system.md`.
  Use tokens only; color is evidence state, never channel; entrances animate transform only (axe contrast).
  App element rules exclude `.investigation *`. Report tokens are frozen per reader policy (`tokens-v6` = `reader-v10`).
  `npx playwright test -c playwright.visual.config.ts` (`SURVEY_LABEL=...`) captures screens to ignored `.data/ui-redesign`.
- `ml/`: pinned manifests (`cf224-manifest.json`, `dinov3l-manifest.json`), ML lockfile and upstream audit mirror. No training without licensed data and approved split/resource gates.
- `docs/implementation_reports/`: historical and current execution receipts; update receipts when capability changes.

Keep the modular monolith plus separate worker. Add modules only for implemented behavior.
Do not add placeholder endpoints, copied DTOs, arbitrary model URLs, secret tokens to URLs, or synthetic production scores.
Originals never change. C2PA validity, signer trust, editable EXIF and model signals stay separate.
Every automatic summary claim references completed findings. A blocked parser cannot report absent credentials.

## Checks

From root:
- `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-<unique>`
- `.\.venv\Scripts\python.exe -m ruff check services scripts`
- `.\.venv\Scripts\python.exe -m scripts.export_openapi`
- Opt-in real ML: `$env:ORIGINSCOPE_TEST_REAL_ML='1'; .\.venv-ml\Scripts\python.exe -m pytest -vv -p no:cacheprovider --basetemp .data/pytest-<unique> services/api/tests/test_dual_detectors.py`

From `apps/web`:
- `npm.cmd run contracts`
- `npm.cmd run typecheck`
- `npm.cmd run build`
- `npm.cmd run test:e2e`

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
`report_document.py` freezes the shared reader projection; `editorial.py` and `brief.py` own investigation-reader PDFs.
The web report reader consumes the typed READY-only document endpoint. Keep its grants in memory, verify
picture hashes, and clear private content on lock/expiry. Shared theme tokens and pinned fonts serve both formats.
Keep published reader projections reproducible. Version new copy/selection semantics instead of invalidating
stored documents when changing the builder or its measurement catalog.
Only a hashed server-sanitized JPEG embedded in the immutable snapshot may be pictured. Never load image paths/URLs
from report text. Contrast/entropy/compression are context, with no invented camera/AI bands or origin thresholds.
Red means a signed generative declaration, metadata generator traces, or an elevated/strong detector band (v2). Amber means
review or conflict; green means only its named check passed. Never call a band a probability; retune bands only from a
frozen, recorded evaluation. Keep exact recipes and findings in JSON.
Reports should prioritize human interpretation, clear units, references and viewpoints; raw structured values
belong in report.json. Keep reviewer notes separate and unverified. Inspect rendered pagination after report edits.
