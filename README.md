# OriginScope

Evidence-first image origin investigation workbench with a modular monolith API, durable background worker, dual qualified AI detectors, and an interactive web/PDF report reader.

> **Start here for navigation & AI agents:** Read [REPO_INDEX.md](REPO_INDEX.md) for the complete folder-by-folder map and change playbooks, and [AGENTS.md](AGENTS.md) for architectural boundaries and checks. Every folder contains its own `README.md` index file.

## What OriginScope does

`Upload original bytes` → `SHA-256 receipt & sanitized preview` → `Leased durable worker` → `Independent forensic stages` (`integrity`, `container`, `metadata`, `generator_traces`, `c2pa`, `technical`, `cf224`, `dinov3`, plus opt-in `deep` CPU diagnostics & processing stability) → `Typed origin verdict (origin-verdict-v2)` → `Frozen report snapshot (report-v14 / investigation-reader-v10)` → `Interactive web reader + verified PDF/JSON/ZIP exports` → `Deletion`.

### Paired AI Detectors
| Product Name | Method ID | Upstream / Lineage | Status (local `.data/models`) |
|---|---|---|---|
| **CF-224** (primary) | `commfor-224` | Unchanged [OwensLab/commfor-model-224](https://huggingface.co/OwensLab/commfor-model-224) (MIT) | `QUALIFIED_LOCAL_ASSET` when `qualification.json` + `.venv-ml` exist |
| **FVT-639** (secondary) | `dinov3l-lora` | Team-trained rank-16 LoRA over `vit_large_patch16_dinov3.lvd1689m` (step 4,687 EMA, 5 native 256 px crops) | `QUALIFIED_LOCAL_ASSET` when `qualification.json` + `.venv-ml` exist |

Neither detector score is a calibrated probability, and low scores never prove camera capture. Signed C2PA declarations, metadata generator traces, and statistical signals stay strictly separated.

## Architecture

```text
apps/web (Next.js 16, React 19, :3000)
   │  typed client (packages/contracts/schema.d.ts) + in-memory bearer tokens
   ▼
services/api (FastAPI, SQLite WAL, :8000)
   │  durable intent + leased jobs table
   ▼
services/worker (Python process, optional .venv-ml)
   ├─ forensics/   (container, metadata/ExifTool, c2pa, generator_traces, technical, deep CPU, stability)
   ├─ inference/   (isolated resident child processes for cf-224 & fvt-639)
   └─ reporting/   (report-v14 PDF + reader-v10 validation & checksums)
```

## Quick Start (One Command)

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m scripts.run_local
```

This builds `apps/web`, starts API + worker + web on loopback, enables any qualified local models automatically (`.venv-ml`), waits for `/health/ready`, and writes logs to `.data/logs/`.
- **Web app:** http://127.0.0.1:3000 (`/analyze`, `/guide`, `/reports/[reportId]`)
- **API docs:** http://127.0.0.1:8000/docs

## Fresh Checkout Setup

Requires Python 3.12 and Node.js 24+.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
npm.cmd --prefix apps/web ci
.\.venv\Scripts\python.exe -m scripts.setup_exiftool   # optional pinned ExifTool (Windows)
```

Optional ML environment (required for local detector inference):

```powershell
python -m venv .venv-ml
.\.venv-ml\Scripts\python.exe -m pip install -r requirements.lock
.\.venv-ml\Scripts\python.exe -m pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu
.\.venv-ml\Scripts\python.exe -m pip install -r ml/requirements.lock
.\.venv\Scripts\python.exe -m scripts.download_cf224
.\.venv-ml\Scripts\python.exe -m scripts.qualify_cf224
# Repeat with scripts.download_dinov3 / scripts.qualify_dinov3 for the secondary detector
```

Optional deep CPU diagnostics: `python -m pip install -r requirements.forensics.txt`.
Weights and checkpoints always stay under ignored `.data/models/`, never in Git.

## Repository Map

| Folder | Index | Purpose |
|---|---|---|
| `services/api/` | [services/api/README.md](services/api/README.md) | FastAPI app, SQLite schema/migrations, domain logic, API tests |
| `services/worker/` | [services/worker/README.md](services/worker/README.md) | Leased job worker, forensic analyzers, dual-detector inference, PDF rendering |
| `apps/web/` | [apps/web/README.md](apps/web/README.md) | Next.js web application, components, E2E & visual tests |
| `packages/` | [packages/README.md](packages/README.md) | Generated OpenAPI/TS contracts and versioned report theme tokens |
| `ml/` | [ml/README.md](ml/README.md) | Pinned model manifests, ML lockfile, upstream audit mirror |
| `policies/` | [policies/README.md](policies/README.md) | C2PA local trust policy (default-deny PEM) |
| `scripts/` | [scripts/README.md](scripts/README.md) | Launchers, contract export, model setup/qualification, QA helpers |
| `docs/` | [docs/README.md](docs/README.md) | Architecture baseline, planning docs, UI system, historical receipts |

## Verification Commands

```powershell
# Backend lint & tests
.\.venv\Scripts\python.exe -m ruff check services scripts
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-run

# Real-ML dual-detector check (opt-in)
$env:ORIGINSCOPE_TEST_REAL_ML='1'
.\.venv-ml\Scripts\python.exe -m pytest -vv -p no:cacheprovider --basetemp .data/pytest-ml services/api/tests/test_dual_detectors.py

# Regenerate contracts after editing services/api/app/contracts.py
.\.venv\Scripts\python.exe -m scripts.export_openapi
npm.cmd --prefix apps/web run contracts

# Frontend typecheck, build & E2E (requires running stack)
npm.cmd --prefix apps/web run typecheck
npm.cmd --prefix apps/web run build
npm.cmd --prefix apps/web run test:e2e
```

## Security & Scope

- `POST /v1/evidence` streams raw binary image bytes (not multipart) with byte/pixel limits and SHA-256 verification.
- Evidence access uses bearer tokens returned once in memory; tokens never go into URLs or persistent browser storage.
- Default C2PA trust policy is explicit deny; remote manifest and OCSP fetching are disabled.
- Single-node SQLite WAL mode is intended for local/private use, not horizontal scaling.
- Optional `TrustedGateway` (`services/api/app/gateway.py`) and `apps/web/app/api/[...path]/route.ts` support deferred private hosted deployment behind a shared secret.
