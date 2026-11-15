"""Run from the repository root before npm run contracts."""

import json
from pathlib import Path

from services.api.app.main import app

Path("packages/contracts/openapi.json").write_text(
    json.dumps(app.openapi(), indent=2) + "\n", encoding="utf-8"
)
