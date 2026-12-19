# services/worker/inference/

Isolated, resident child-process inference runtimes for the paired AI detectors.

## Paired Detectors

| Detector | Adapter | Resident Child Service | Parent Proxy |
|---|---|---|---|
| **Soko-786** (`commfor-224`, primary) | `cf224.py` (**pinned — do not edit for orchestration**) | `service.py` | `isolated.py` (`IsolatedCF224`) |
| **DINOv3-L LoRA** (`dinov3l-lora`, secondary) | `dinov3_lora.py` | `dinov3_service.py` | `isolated_dinov3.py` (`IsolatedDINOv3`) |

## Shared Files
| File | Role |
|---|---|
| `base.py` | Common `DetectorResult` / `DetectorDescriptor` protocol |
| `isolated_base.py` | Shared `IsolatedDetector` proxy base class & `validate_model_result()` (identity, finiteness, sigmoid consistency) |
| `input_policy.py` | Bounds native resized-raster allocation before handing pixels to `cf224.py` |
| `resident.py` | Reusable child-process lifecycle manager (60s startup deadline, bounded JSON IPC, cleanup, restart on failure) |

## Rules
- Never modify `cf224.py` to solve orchestration/scheduling issues; wrap it via `resident.py` / `isolated.py`.
- Model assets live only in `.data/models/<id>/` with verified `qualification.json`.
- If a model fails parity or is unqualified, return `UNSUPPORTED` / `MODEL_NOT_QUALIFIED` — never fabricate a fallback score.
