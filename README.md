# OriginScope

An evidence-first image investigation workbench. This kickoff implements a working private Quick Check:
original upload → SHA-256 receipt → protected sanitized preview → durable worker → independent findings →
real CF-224 CPU inference when qualified → JSON export → deletion.

**This is the first engineering milestone, not the completed product.** Metadata/Content Credentials,
PDF reports, cases, Deep Inspection and Benchmark Lab are still pending. No calibrated AI probability,
universal authenticity verdict, forensic certification or independent accuracy claim is provided.

## Start the already-installed local build

From the repository root in PowerShell:

```powershell
python -m scripts.run_local
```

Open http://127.0.0.1:3000. API explorer: http://127.0.0.1:8000/docs. Ctrl+C stops all three services.
The launcher enables CF-224 only when a local qualification receipt and optional ML environment exist.
Do not start another instance on the same ports. Nothing deploys externally.

## Fresh checkout

Use Python 3.12 and a supported Node.js 24+ runtime. Verified locally: Python 3.12.10 and Node 26.2.0.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
```

```powershell
npm.cmd --prefix apps/web ci
```

```powershell
npm.cmd --prefix apps/web run build
```

```powershell
python -m scripts.run_local
```

Without qualified model assets the same journey works with `PARTIAL` results and explicit model `UNSUPPORTED`.
Docker Compose is included for this no-model mode but **not tested locally: Docker is not installed**.
Do not equate YAML presence with container verification. The optional model runtime is not included in that image yet.

## Optional real CF-224

The current artifact is public, ~87 MB, MIT-licensed according to its model card. We pin its revision,
SHA-256, source, native preprocessing, label direction and exact tested runtime in [ml/cf224-manifest.json](ml/cf224-manifest.json).
Keep checkpoints in `.data`, never in Git. Upstream source is retained under its MIT license for review/parity.

```powershell
python -m venv .venv-ml
```

```powershell
.\.venv-ml\Scripts\python.exe -m pip install -r requirements.lock
```

```powershell
.\.venv-ml\Scripts\python.exe -m pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu
```

```powershell
.\.venv-ml\Scripts\python.exe -m pip install -r ml/requirements.lock
```

```powershell
.\.venv\Scripts\python.exe -m scripts.download_cf224
```

```powershell
.\.venv-ml\Scripts\python.exe -m scripts.qualify_cf224
```

Qualification requires exact tested versions and local hashes. Different hardware/runtime requires a new qualification;
GPU, mixed precision and optimization are not qualified. Locally the existing global CPU PyTorch was reused through
a project ML environment with system-site packages; this bootstrap shortcut is recorded in the execution receipt.
The clean environment instructions above are provided but have not been replayed from scratch on a separate machine.

To start services manually use three terminals. Set `ORIGINSCOPE_ENABLE_CF224=1` in API and worker terminals
only after qualification; both need the same absolute `ORIGINSCOPE_DATA` if it is overridden.

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

```powershell
.\.venv-ml\Scripts\python.exe -m services.worker
```

```powershell
npm.cmd --prefix apps/web run start
```

## Engineering map

| Area | Entry point |
|---|---|
| API, auth and transport | `services/api/app/main.py` |
| Evidence storage and expiry | `services/api/app/evidence.py` |
| Schema and migrations | `services/api/app/database.py`, `migrations/` |
| Durable analysis intent and assessment | `services/api/app/analysis.py` |
| Leased worker and stage isolation | `services/worker/pipeline.py` |
| Model protocol and official adapter | `services/worker/inference/` |
| Canonical API types | `services/api/app/contracts.py` |
| Generated OpenAPI and TS | `packages/contracts/` |
| Basic functional UI | `apps/web/components/workbench.tsx` |
| Product context | `docs/ORIGINSCOPE_MASTER_PROJECT_PLAN_V3.md` |
| Current truth and next tranche | `docs/implementation_reports/FINAL_RELEASE_READINESS.md` |

Read [AGENTS.md](AGENTS.md) for concise change boundaries. Avoid scanning upstream ML source for ordinary API edits.
The supplied plan references an older starter and archives that are absent here; no historical experiments were recovered.

## Verify

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-new-run
```

Use a new basetemp path if Windows ACLs prevent reuse. Real-model tests are opt-in:

```powershell
$env:ORIGINSCOPE_TEST_REAL_ML='1'
```

```powershell
.\.venv-ml\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-new-ml-run
```

```powershell
.\.venv\Scripts\python.exe -m ruff check services scripts
```

```powershell
.\.venv\Scripts\python.exe -m scripts.export_openapi
```

```powershell
npm.cmd --prefix apps/web run contracts
```

```powershell
npm.cmd --prefix apps/web run typecheck
```

For browser tests start the three services first, then run `npm.cmd --prefix apps/web run test:e2e`.
Set `EXPECT_CF224=1` when services are in qualified real-model mode; otherwise tests expect explicit unavailable state.

## API and privacy

`POST /v1/evidence` accepts **raw binary image bytes**, not multipart, to enforce byte caps before multipart spooling.
Supply a client-generated cryptographically random `Authorization: Bearer <token>` and `Idempotency-Key` to make upload
retry reproducible. The receipt returns the token; only its digest persists. If omitted, a new token is minted.
All evidence, previews, originals, analyses and exports require the scoped token. Analysis creation also accepts an
idempotency key. Tokens never enter URL query strings or persistent browser storage.

The basic UI keeps its token in memory: closing/reloading loses access. Default access/retention is 24 hours.
The running worker purges expired evidence; offline expiry blocks reads immediately, but physical purge waits for
the worker/startup reconciliation. Deletion revokes reads and removes unreferenced objects and previews; shared objects
remain while another live upload references them. No backup purge or filesystem secure-erasure promise is made.

JSON export is the analysis record, not a completed forensic PDF report. `X-Artifact-SHA256` provides its detached digest;
`python -m scripts.verify_artifact <file> <digest>` independently verifies bytes. Original images and tokens are excluded.

Local private deployment only. The decoder has a timeout subprocess, not a complete OS resource sandbox. Hosted auth,
quotas/rate limits, parser memory isolation, PostgreSQL/multi-host queues and deployment testing remain release gates.
