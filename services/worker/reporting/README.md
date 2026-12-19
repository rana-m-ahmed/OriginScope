# services/worker/reporting/

Report job execution and versioned ReportLab PDF renderers built exclusively from frozen JSON snapshots (no network calls, no HTML engine, no external URLs).

## File Index
| File | Role |
|---|---|
| `jobs.py` | Claims queued report jobs, invokes bounded PDF render subprocess, computes artifact SHA-256 receipts |
| `render.py` | Thin CLI entry point validating snapshot integrity and dispatching renderer in a bounded child process |
| `visual_report.py` | Versioned consumer PDF dispatcher (legacy & current policies) |
| `brief.py` | Current brief PDF layout (`report-v11`..`v14` / `investigation-reader-v10`) |
| `editorial.py` | Investigation-reader editorial PDF layout (`report-v10` / earlier reader policies) |
| `compact.py` | Two-page compact consumer PDF layout |
| `reader.py` | Scoped color flags, qualitative comparisons, embedded sanitized JPEG preview validation |
| `visuals.py` | Legacy vector measurement charts |

## Rules
- **Escape all dynamic text** before ReportLab flowables; never accept user HTML or external image URLs.
- Only embed the hashed server-sanitized JPEG already inside the immutable snapshot.
- Keep older policy layouts reproducible — introduce a new policy version rather than silently changing past revisions.
- Visually inspect rendered PDF pagination whenever modifying layouts.
