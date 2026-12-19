# ml/

Pinned detector manifests, optional ML Python lockfile, and upstream audit source mirror. Actual model weights and qualification receipts live in ignored `.data/models/`, never in Git.

## Files & Subfolders
| Path | Purpose |
|---|---|
| `cf224-manifest.json` | Pinned upstream revision, SHA-256, native preprocessing, label direction, and tested runtime for **Soko-786** (`OwensLab/commfor-model-224`) |
| `dinov3l-manifest.json` | Pinned backbone/adapter SHA-256, LoRA config, 5-crop protocol, and parity target for **DINOv3-L LoRA** (`vit_large_patch16_dinov3.lvd1689m` + team checkpoint) |
| `requirements.lock` | Pinned Python packages for `.venv-ml` (installed on top of CPU PyTorch 2.14.0) |
| `upstream/` | Unmodified OwensLab reference mirror retained under MIT license for parity audit (**do not edit**) |

## Rules
- Never commit checkpoints, safetensors, or training datasets.
- No training or threshold retuning without licensed data and frozen, recorded evaluation gates.
- Do not scan `ml/upstream/` for routine API/UI changes.
