# scripts/forensic_experiments/

Offline forensic algorithm evaluation scripts (not imported by the API or worker).

## File Index
| File | Role |
|---|---|
| `prepare.py` | Prepares experiment cohorts/variants under ignored `.data/` |
| `dense.py` | Dense matching/diagnostic helper experiments |
| `quantization.py` | JPEG quantization table analysis experiments |
| `ablation.py` | Feature/policy ablation runner |
| `holdout.py` | Holdout evaluation against JPEG/copy-move challenge sets |
| `compare.py` | Compares new observation runs against prior cohorts |
| `statistics.py` | Summary metric calculation helpers |

Results from recorded runs live under `docs/implementation_reports/engine-20261125/` and `forensic-reliability-20261125/`.
