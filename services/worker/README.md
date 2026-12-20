# services/worker/

Separate background worker process that polls SQLite for queued analyses and reports, runs isolated forensic and ML stages, and renders PDFs.

## Files & Subfolders

| Path | Index / Role |
|---|---|
| `__main__.py` | Worker loop entry point (`python -m services.worker`) |
| `pipeline.py` | `Worker` class: lease claiming, fencing, cancellation, stage dispatch, temporary cleanup |
| `processes.py` | `run_bounded()` subprocess helper with timeout, output byte cap, and `ProcessFailure` |
| `forensics/` | [forensics/README.md](forensics/README.md) — isolated metadata, C2PA, generator trace, raster, stability & deep-CPU analyzers |
| `inference/` | [inference/README.md](inference/README.md) — isolated resident child processes for `CF-224` (`commfor-224`) & `FVT-639` (`dinov3l-lora`) |
| `reporting/` | [reporting/README.md](reporting/README.md) — versioned PDF rendering, charts, and snapshot validation |

## Rules
- Run under `.venv-ml` whenever qualified local model checkpoints are enabled (`scripts/run_local.py` handles this automatically).
- Keep stage failures isolated: one failing analyzer records `ERROR` for its stage without erasing independent completed findings.
- Always re-verify `sha256` against the original bytes before trusting stored files.
