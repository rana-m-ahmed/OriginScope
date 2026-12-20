# services/api/app/

Core FastAPI application and domain logic. Grouped below by responsibility to guide upgrades and safe refactoring.

## File Index

### 1. HTTP, Config & Security
| File | Role |
|---|---|
| `main.py` | FastAPI app factory, middleware, error handlers, health checks, and `/v1/*` routes |
| `config.py` | `Settings` dataclass from env vars (`ORIGINSCOPE_DATA`, model flags, limits, gateway secret) |
| `contracts.py` | **Source of truth** Pydantic DTOs exported to `packages/contracts/openapi.json` |
| `errors.py` | `DomainError` typed HTTP error contract |
| `gateway.py` | Optional `TrustedGateway` ASGI middleware for deferred private hosted proxy |
| `database.py` | SQLite WAL storage & job-queue boundary (`Database` class, `queue_counts()`, `prune_runtime_tables()`, sequential migrations) |
| `migrations/` | See [migrations/README.md](migrations/README.md) |

### 2. Evidence Storage
| File | Role |
|---|---|
| `evidence.py` | Immutable original storage, SHA-256 receipts, capability token auth, expiry & orphan reconciliation |
| `imaging.py` | Bounded subprocess image decoder, pixel/dimension checks, sanitized JPEG preview generator |

### 3. Analysis, Model Registry & Verdicts
| File | Role |
|---|---|
| `analysis.py` | Pipeline stage definitions (`STAGES`), `ModelCard` registry, durable analysis creation & reads |
| `model_registry.py` | Reads/validates pinned `qualification.json` receipts for `CF-224` (`commfor-224`) and `FVT-639` (`dinov3l-lora`) |
| `forensic_policy.py` | Freezes ExifTool & C2PA policy snapshots (default-deny PEM hash, tool SHA-256) into analysis configs |
| `verdict.py` | Typed origin verdict engine (`origin-verdict-v2` current; `v1` frozen); pairs dual detectors without summing scores |
| `origin_summary.py` | Short user-facing origin summary projected from completed findings and verdict |
| `source_types.py` | Exact IPTC digital-source-type declaration semantics |

### 4. Interpretation & Report Projection
| File | Role |
|---|---|
| `interpretation.py` | Scoped evidence weights, panels, coverage gaps, and evidence groups |
| `references.py` | Frozen primary reference catalog (`R1`–`R17+`) linked from findings and panels |
| `origin_reading.py` | Three-part reading projection (result, evidence in favour, evidence against) for `report-v14` / `investigation-reader-v10` |
| `report_findings.py` | Translates raw findings into reader-facing evidence rows, exhibits, and checks |
| `report_document.py` | Builds and verifies immutable `ReaderDocument` snapshots |
| `report_validation.py` | Validates finding/reference links and bounded PDF render budgets |
| `reports.py` | Report creation, idempotency, snapshot freezing, authorization, `/document`, `/pdf`, `/json`, `/receipt`, `/bundle` |

## Upgrade Playbook
- **New/changed DTO:** Edit `contracts.py` → `.\.venv\Scripts\python.exe -m scripts.export_openapi` → `npm.cmd --prefix apps/web run contracts`.
- **New verdict/report semantics:** Add a new policy version constant; never rewrite semantics of frozen historical versions (`origin-verdict-v1`, `report-v1`..`v13`, `investigation-reader-v1`..`v9`).
- **Keep API stateless of ML:** Never import `torch`, `timm`, or model adapters in this package.

## Verify
```powershell
.\.venv\Scripts\python.exe -m ruff check services/api/app
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-api services/api/tests
```
