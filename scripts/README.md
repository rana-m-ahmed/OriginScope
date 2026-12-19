# scripts/

Operational launchers, setup tools, contract generation, model qualification, and QA scripts. All scripts run from the repository root as `python -m scripts.<name>`.

## Script Index

### Launchers & Contracts
| Script | Purpose |
|---|---|
| `run_local.py` | **Primary one-command launcher** — builds web, enables qualified models, starts API + worker + web on loopback |
| `run_space.py` | Optional private hosted container entry point (with `TrustedGateway`) |
| `export_openapi.py` | Exports `services/api/app/contracts.py` to `packages/contracts/openapi.json` |

### Environment, Models & Local Owners
| Script | Purpose |
|---|---|
| `setup_exiftool.py` | Installs pinned portable ExifTool into `.tools/exiftool/` (Windows) |
| `download_cf224.py` | Downloads pinned `OwensLab/commfor-model-224` checkpoint into `.data/models/commfor-224/` |
| `qualify_cf224.py` | Runs float32 parity check and writes `.data/models/commfor-224/qualification.json` |
| `download_dinov3.py` | Downloads/stages pinned DINOv3-L backbone & LoRA adapter into `.data/models/dinov3l-lora/` |
| `qualify_dinov3.py` | Runs float32 5-crop parity check and writes `.data/models/dinov3l-lora/qualification.json` |

### Verification, Smoke & Report Review
| Script | Purpose |
|---|---|
| `backend_smoke.py` | End-to-end smoke test against a running API/worker (supports `--mode deep`) |
| `check_frontend_proxy.py` | Verifies Next.js `/api/*` proxy behavior |
| `verify_artifact.py` | Verifies a downloaded file against its `X-Artifact-SHA256` digest |
| `verify_report_bundle.py` | Verifies `reviewer-bundle.zip` hashes, sizes, and finding references |
| `review_compact_reports.py` | Generates/checks compact consumer PDF layouts |
| `review_investigation_reports.py` | Generates/checks investigation-reader PDF layouts |
| `review_report_upgrade.py` | Compares report revisions during upgrades |

### Offline Research & Experiments
| Path | Index |
|---|---|
| `evaluate_forensic_reliability.py` | Offline reliability evaluation for forensic analyzers |
| `forensic_experiments/` | [forensic_experiments/README.md](forensic_experiments/README.md) — ablation, quantization, holdout, and comparison scripts |
