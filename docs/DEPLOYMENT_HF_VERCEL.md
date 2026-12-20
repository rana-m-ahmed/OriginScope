# Deploying OriginScope (Hugging Face Spaces + Vercel)

OriginScope runs as two decoupled services:

- **Backend (API + durable worker + ExifTool + C2PA + optional CPU detectors `CF-224` & `FVT-639`)** → **Hugging Face Docker Space** (port `7860`, private recommended).
- **Frontend (`apps/web`)** → **Vercel** (proxies `/api/*` server-side with `ORIGINSCOPE_GATEWAY_SECRET` so secrets never enter the browser).

No historical database files, `.data/` contents, model weights, or retired case/benchmark/owner/session tables are tracked in git or copied into the Docker build context.

---

## 1. Hugging Face Spaces (Backend)

Create a **private Docker Space** pointing to this repository. In the Space repository's `README.md`, include:

```yaml
---
title: OriginScope Backend
sdk: docker
app_port: 7860
---
```

### Required Space variables & secrets

| Name | Type | Example / Value | Notes |
| --- | --- | --- | --- |
| `ORIGINSCOPE_DATA` | Variable | `/data` | Explicit data directory (SQLite WAL DB + immutable originals are created fresh on first boot). |
| `ORIGINSCOPE_FRONTEND_ORIGIN` | Variable | `https://your-app.vercel.app` | Exact HTTPS origin of the Vercel frontend (no trailing slash/path). |
| `ORIGINSCOPE_GATEWAY_SECRET` | **Secret** | `<32+ random chars>` | Shared secret required on `X-OriginScope-Gateway` for all HTTP requests. |
| `ORIGINSCOPE_DISPOSABLE_FIXTURES` | Variable | `0` (with `/data` mount) or `1` (no persistent volume) | Without `1`, `scripts/run_space.py` requires `/data` to be a verified mount point. |
| `ORIGINSCOPE_TOKEN_HOURS` | Variable | `24` | Expiry window for temporary evidence capability tokens. |
| `ORIGINSCOPE_ENABLE_CF224` | Variable | `0` or `1` | Enable only when `model.safetensors` + `qualification.json` exist in `/data/models/commfor-224/`. |
| `ORIGINSCOPE_ENABLE_DINOV3` | Variable | `0` or `1` | Enable only when `backbone.safetensors`, `adapter.safetensors` + `qualification.json` exist in `/data/models/dinov3l-lora/`. |
| `ORIGINSCOPE_PREWARM_MODELS` | Variable | `0` or `1` | Optional eager model prewarm on worker boot. |
| `ORIGINSCOPE_TRUST_ANCHORS` | Variable | *(optional)* | Path to PEM bundle for C2PA signer trust policy. |

### Docker build options

- **Default (core forensics + C2PA + ExifTool + JPEG/OpenCV + PDF reports):** builds straight from `Dockerfile` (`INSTALL_ML=0`).
- **With qualified ML runtime (`.venv-ml`):** build with `--build-arg INSTALL_ML=1` so `torch==2.14.0+cpu`, `torchvision==0.29.0`, and `ml/requirements.lock` live in an isolated `/opt/originscope/.venv-ml` (avoiding `numpy` pin conflicts with `requirements.forensics.txt`). `scripts/run_space.py` automatically detects and uses `/opt/originscope/.venv-ml/bin/python` for the worker.
- **Health check:** `TrustedGateway` enforces `X-OriginScope-Gateway` on every HTTP endpoint including `/health/live`, so `Dockerfile` uses a lightweight TCP probe against `127.0.0.1:7860`.

---

## 2. Vercel (Frontend — `apps/web`)

Set **Root Directory** to `apps/web` and configure:

| Name | Environment | Value |
| --- | --- | --- |
| `ORIGINSCOPE_API_URL` | Production / Preview | `https://<your-space-host>.hf.space` |
| `ORIGINSCOPE_GATEWAY_SECRET` | Production / Preview | Exact match of the HF Space secret |

Do **not** expose `ORIGINSCOPE_GATEWAY_SECRET` via `NEXT_PUBLIC_*`.

---

## 3. Pre-deploy checks

```powershell
# Lint
.\.venv\Scripts\python.exe -m ruff check services scripts

# Backend test suite
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-deploy

# Verify Space smoke checks against the deployed backend (with gateway secret)
.\.venv\Scripts\python.exe -m scripts.backend_smoke
```
