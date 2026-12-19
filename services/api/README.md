# services/api/

HTTP API service, SQLite database layer, analysis/verdict/interpretation logic, report snapshot projection, and backend pytest suite.

## Subfolders

| Folder | Index | Responsibility |
|---|---|---|
| `services/api/app/` | [app/README.md](app/README.md) | FastAPI app, domain modules, and route wiring |
| `services/api/app/migrations/` | [app/migrations/README.md](app/migrations/README.md) | Sequential SQLite schema migrations (`001`–`012`) |
| `services/api/tests/` | [tests/README.md](tests/README.md) | Pytest suite covering API, forensics, verdicts, reports, sessions, and dual detectors |

## Entry Point
- ASGI app: `services.api.app.main:app`
- Factory: `create_app(settings)` in `services/api/app/main.py`
- Local run: `.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000`
