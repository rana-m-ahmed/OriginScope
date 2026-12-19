# services/

Python backend services following a **modular monolith + separate leased worker** architecture.

## Subfolders

| Folder | Index | Responsibility |
|---|---|---|
| `services/api/` | [api/README.md](api/README.md) | FastAPI HTTP service, SQLite WAL persistence, domain logic, verdicts, report snapshots, pytest suite |
| `services/worker/` | [worker/README.md](worker/README.md) | Leased background worker executing forensic stages, dual-detector inference, and PDF rendering |

## Boundary Rules
- API routes record durable intent in SQLite and return immediately; they **never** run ML inference or blocking forensic subprocesses inline.
- Worker processes claim jobs via lease tokens and write fenced, atomic stage outcomes.
- Core dependencies live in root `requirements.lock`. Optional ML deps live in `ml/requirements.lock` (`.venv-ml`).
- Verify changes with `.\.venv\Scripts\python.exe -m ruff check services scripts` and `pytest`.
