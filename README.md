# OriginScope

**Evidence-first digital image origin investigation.**

OriginScope inspects an uploaded image across independent forensic channels—byte integrity, offline Content Credentials (C2PA), allowlisted metadata, AI generator traces, structural/pixel diagnostics, and paired neural detectors—then freezes the result into a traceable, checksum-verified report. Every claim links to its completed finding and primary reference, separating what supports AI generation, what challenges it, and what remains uncertain.

- **Web App:** [originscope-ai.vercel.app](https://originscope-ai.vercel.app) (`apps/web` — Next.js 16, React 19)
- **Backend Runtime:** Deployed on **Modal** (`modal_app.py` — `4 vCPU`, `8 GB RAM`, persistent Volume, scale-to-zero)
- **Navigation & Agent Map:** [REPO_INDEX.md](REPO_INDEX.md) · **Engineering Boundaries:** [AGENTS.md](AGENTS.md)

---

## Core Principles

1. **Originals never change.** Uploads stream as raw binary bytes (up to 20 MiB / 30 MP), receive an immediate SHA-256 receipt, and are inspected without re-encoding.
2. **Evidence channels stay separated.** Cryptographic provenance (C2PA), signer trust policy, editable EXIF declarations, metadata generator traces, pixel diagnostics, and neural detector outputs are never blended into one score.
3. **No uncalibrated probability claims.** Neither detector output is a probability of origin, and a low detector score never proves camera capture.
4. **Traceable, reproducible reports.** `report-v14` / `investigation-reader-v10` freezes every finding, reference, limitation, and embedded sanitized preview across the interactive web reader, PDF, JSON, and reviewer ZIP bundle.
5. **Private by default.** Capability bearer tokens live strictly in browser memory (never URLs or `localStorage`), C2PA runs fully offline with a default-deny trust policy, and temporary evidence can be deleted at any time.

---

## Architecture

```mermaid
flowchart LR
    U["Browser<br/>(In-memory bearer token)"] --> W["apps/web<br/>Next.js 16 on Vercel"]
    W -->|"Server-side proxy /api/*<br/>X-OriginScope-Gateway"| G["TrustedGateway"]
    G --> A["services/api<br/>FastAPI + SQLite WAL"]
    A --> Q["Leased Jobs Queue<br/>& Persistent Volume"]
    Q --> K["services/worker<br/>Isolated /opt/originscope/.venv-ml"]
    K --> F["forensics/<br/>Integrity · Container · ExifTool<br/>Generator Traces · Offline C2PA<br/>Technical · JPEG · Copy-Move"]
    K --> M["inference/<br/>Resident Child Processes<br/>CF-224 & FVT-639 (CPU float32)"]
    K --> R["reporting/<br/>report-v14 PDF · JSON · ZIP"]
```

---

## Paired AI Detectors

Both models run in isolated resident child processes with hard deadlines, bounded JSON IPC, and pinned SHA-256 manifest/adapter verification (`PARITY_PASSED`, `max_abs_logit_diff: 0.0`). Their outputs corroborate each other under `origin-verdict-v2` without ever summing scores.

| Product Name | Method ID | Architecture & Lineage | Input View | Operating Bands |
| --- | --- | --- | --- | --- |
| **CF-224** *(primary)* | `commfor-224` | Unchanged [OwensLab/commfor-model-224](https://huggingface.co/OwensLab/commfor-model-224) (MIT) | Encoded orientation · 256 px resize → 224 px center crop | Strong `≥ 0.85` · Elevated `≥ 0.60` · Weak `≥ 0.40` |
| **FVT-639** *(secondary)* | `dinov3l-lora` | Team-trained rank-16 attention LoRA over [DINOv3-L (`vit_large_patch16_dinov3.lvd1689m`)](https://huggingface.co/timm/vit_large_patch16_dinov3.lvd1689m), step 4,687 EMA | EXIF transposed · 5 aligned native 256 px crops (no resize) | Same triage bands; NB-9 T2 AUC `0.9874` / T3 AUC `0.9739` |

> **Important limitation:** Resizing, blur, recompression, and unseen generators shift detector scores. Operating bands come from development evaluation and are **not** calibrated probabilities or hard decision cutoffs.

---

## Inspection Pipeline & Modes

| Mode | Limit | Checks Executed |
| --- | --- | --- |
| **Quick Check** *(default)* | 20 MiB · 30 MP | `integrity`, `container`, `metadata` (allowlisted ExifTool), `generator_traces`, `c2pa` (offline), `technical` (bounded raster stats), `cf224` (**CF-224**), `dinov3` (**FVT-639**) |
| **Deep inspection** | 20 MiB · 8 MP | Everything in Quick Check, plus `jpeg_coefficients` (DCT grid research), `copy_move` (geometric correspondence), and controlled processing `stability` probes |

---

## Local Development

### Prerequisites
- Python **3.12**
- Node.js **24+**

### One-command launch (existing checkout)

```powershell
.\.venv\Scripts\python.exe -m scripts.run_local
```

Builds `apps/web`, starts API + worker + web on loopback, enables qualified local models from `.venv-ml` automatically, waits for `/health/ready`, and writes logs to `.data/logs/`.
- **Web app:** `http://127.0.0.1:3000` (`/`, `/analyze`, `/guide`, `/reports/[reportId]`)
- **API docs:** `http://127.0.0.1:8000/docs`

### Fresh checkout setup

```powershell
# 1. Core API & worker environment
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m pip install -r requirements.forensics.txt   # optional deep CPU checks

# 2. Frontend dependencies
npm.cmd --prefix apps/web ci

# 3. Optional pinned ExifTool (Windows)
.\.venv\Scripts\python.exe -m scripts.setup_exiftool
```

Optional ML runtime (`.venv-ml`) for **CF-224** and **FVT-639**:

```powershell
python -m venv .venv-ml
.\.venv-ml\Scripts\python.exe -m pip install -r requirements.lock -r requirements.forensics.txt
.\.venv-ml\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.14.0+cpu torchvision==0.29.0+cpu
.\.venv-ml\Scripts\python.exe -m pip install -r ml/requirements.lock --extra-index-url https://download.pytorch.org/whl/cpu

# Fetch weights into ignored .data/models/ and generate parity receipts
.\.venv\Scripts\python.exe -m scripts.download_cf224
.\.venv-ml\Scripts\python.exe -m scripts.qualify_cf224
.\.venv\Scripts\python.exe -m scripts.download_dinov3
.\.venv-ml\Scripts\python.exe -m scripts.qualify_dinov3
```

---

## Deployment

### Backend — Modal (`modal_app.py`)

Runs FastAPI + background worker inside a single container (`max_containers=1` for single-writer SQLite WAL), `4 vCPU`, `8 GB RAM`, persistent Volume `originscope-data` mounted at `/data`, scaling to `$0` after 5 minutes idle. Core forensics and ML use matching ABI-pinned wheels (`torch==2.14.0+cpu`, `torchvision==0.29.0+cpu`) verified at image build time.

```powershell
modal token new
modal volume create originscope-data
modal volume put originscope-data .data/models/commfor-224 /models/commfor-224
modal volume put originscope-data .data/models/dinov3l-lora/adapter.safetensors /models/dinov3l-lora/adapter.safetensors
modal volume put originscope-data .data/models/dinov3l-lora/qualification.json /models/dinov3l-lora/qualification.json
# Create secret matching Vercel (use a fresh 32+ char random value)
modal secret create originscope-secrets `
  ORIGINSCOPE_FRONTEND_ORIGIN=https://your-app.vercel.app `
  ORIGINSCOPE_GATEWAY_SECRET=<32-plus-random-chars>
modal deploy modal_app.py
```

### Frontend — Vercel (`apps/web`)

Set **Root Directory** to `apps/web` and configure these **server-side** environment variables (never expose `ORIGINSCOPE_GATEWAY_SECRET` via `NEXT_PUBLIC_*`):

| Variable | Value |
| --- | --- |
| `ORIGINSCOPE_API_URL` | Deployed HTTPS backend URL (`*.modal.run` or `*.hf.space`) |
| `ORIGINSCOPE_GATEWAY_SECRET` | Exact match of the backend gateway secret |

Alternative Docker deployment docs (Hugging Face Spaces / Render) are maintained in [docs/DEPLOYMENT_HF_VERCEL.md](docs/DEPLOYMENT_HF_VERCEL.md), [Dockerfile](Dockerfile), and [render.yaml](render.yaml).

---

## Verification & Testing

```powershell
# Backend lint & unit suite
.\.venv\Scripts\python.exe -m ruff check services scripts modal_app.py
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-run

# Real-ML dual-detector parity suite (opt-in)
$env:ORIGINSCOPE_TEST_REAL_ML='1'
.\.venv-ml\Scripts\python.exe -m pytest -vv -p no:cacheprovider --basetemp .data/pytest-ml services/api/tests/test_dual_detectors.py

# OpenAPI & TypeScript contract sync (after editing services/api/app/contracts.py)
.\.venv\Scripts\python.exe -m scripts.export_openapi
npm.cmd --prefix apps/web run contracts

# Frontend typecheck, production build & Playwright E2E (with axe WCAG 2.2 AA)
npm.cmd --prefix apps/web run typecheck
npm.cmd --prefix apps/web run build
npm.cmd --prefix apps/web run test:e2e
```

---

## Repository Map

| Path | Index | Role |
| --- | --- | --- |
| `services/api/` | [services/api/README.md](services/api/README.md) | FastAPI routes, SQLite WAL storage/migrations, verdict & reading projections, tests |
| `services/worker/` | [services/worker/README.md](services/worker/README.md) | Leased worker loop, forensic analyzers, isolated inference proxies, PDF/report renderer |
| `apps/web/` | [apps/web/README.md](apps/web/README.md) | Next.js 16 application, optical landing page, inspection workbench, report reader, E2E suite |
| `packages/` | [packages/README.md](packages/README.md) | Generated OpenAPI/TS contracts and frozen report theme tokens |
| `ml/` | [ml/README.md](ml/README.md) | Pinned model manifests, ML lockfile, and upstream audit mirror |
| `policies/` | [policies/README.md](policies/README.md) | Offline C2PA trust-anchor policy (default-deny PEM) |
| `scripts/` | [scripts/README.md](scripts/README.md) | Local/Space launchers, contract export, model setup/qualification, smoke & QA scripts |
| `docs/` | [docs/README.md](docs/README.md) | Design system, deployment guides, architecture specs, and implementation receipts |
| `modal_app.py` | — | Modal production deployment definition (`4 vCPU`, `8 GB RAM`, persistent `/data` Volume) |
| `Dockerfile` / `render.yaml` | — | Container build & Blueprint configs for self-hosted / alternate cloud deployment |

---

## Security & Privacy

- Raw binary uploads (`POST /v1/evidence`) enforce MIME, byte, pixel, and dimension caps before decoding.
- `TrustedGateway` requires a constant-time-checked `X-OriginScope-Gateway` header on every HTTP endpoint when hosted (including `/health/*`), blocking direct unauthenticated traffic (`403 GATEWAY_REQUIRED`).
- Evidence capability tokens are generated client-side, never written to URLs or persistent storage, and expire after `ORIGINSCOPE_TOKEN_HOURS` (default `24h`).
- Metadata extraction uses a strict ExifTool allowlist that strips GPS and personal identifiers; generator trace scanning never echoes matched prompt/recipe text.
- Report HTML/PDF rendering escapes all dynamic text and embeds only hashed, server-sanitized JPEG previews from the immutable snapshot.
- SQLite WAL mode targets single-node private deployments, not horizontally scaled multi-writer clusters.
