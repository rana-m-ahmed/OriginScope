# OriginScope Repository Index

Master navigation file for humans and AI coding agents. Every substantive folder contains its own `README.md` with exact file roles, boundaries, upgrade playbooks, and checks.

## Complete Folder Index

```text
OriginScope/
├─ README.md                              # Product overview, setup, quickstart, checks
├─ AGENTS.md                              # Hard rules, boundaries, report & UI policies
├─ REPO_INDEX.md                          # (this file) Master index & agentic playbooks
├─ Dockerfile, .dockerignore              # Optional private hosted container packaging
├─ .env.example                           # Environment variable template
├─ pyproject.toml                         # Ruff & pytest configuration
├─ requirements.lock                      # Core API/worker Python dependencies
├─ requirements.forensics.txt             # Optional pinned deep-CPU forensic packages
├─ .github/workflows/ci.yaml              # CI verification pipeline
│
├─ services/                              [README](services/README.md)
│  ├─ api/                                [README](services/api/README.md)
│  │  ├─ app/                             [README](services/api/app/README.md)
│  │  │  └─ migrations/                   [README](services/api/app/migrations/README.md)
│  │  └─ tests/                           [README](services/api/tests/README.md)
│  └─ worker/                             [README](services/worker/README.md)
│     ├─ forensics/                       [README](services/worker/forensics/README.md)
│     ├─ inference/                       [README](services/worker/inference/README.md)
│     └─ reporting/                       [README](services/worker/reporting/README.md)
│
├─ apps/                                  [README](apps/README.md)
│  └─ web/                                [README](apps/web/README.md)
│     ├─ AGENTS.md                        # Next.js 16 managed agent notice (keep intact)
│     ├─ app/                             [README](apps/web/app/README.md)
│     ├─ components/                      [README](apps/web/components/README.md)
│     ├─ public/                          [README](apps/web/public/README.md)
│     ├─ tests/                           [README](apps/web/tests/README.md)
│     └─ visual/                          [README](apps/web/visual/README.md)
│
├─ packages/                              [README](packages/README.md)
│  ├─ contracts/                          [README](packages/contracts/README.md)
│  └─ report-theme/                       [README](packages/report-theme/README.md)
│
├─ ml/                                    [README](ml/README.md)
│  └─ upstream/                           # Pinned OwensLab MIT reference mirror (do not edit)
│
├─ policies/                              [README](policies/README.md)
├─ scripts/                               [README](scripts/README.md)
│  └─ forensic_experiments/               [README](scripts/forensic_experiments/README.md)
│
└─ docs/                                  [README](docs/README.md)
   ├─ implementation_reports/             [README](docs/implementation_reports/README.md)
   ├─ planning/                           [README](docs/planning/README.md)
   └─ ui-ux-redesign/                     [README](docs/ui-ux-redesign/README.md)
```

Ignored local runtime folders (never commit): `.data/` (SQLite DB, originals, previews, model weights, logs), `.venv/`, `.venv-ml/`, `.tools/`, `apps/web/node_modules/`, `apps/web/.next/`.

## Agentic Change Playbooks

Follow these exact touchpoints to make minimal, regression-free upgrades.

### 1. Modify an API contract or add an endpoint
1. Edit Pydantic models in `services/api/app/contracts.py`.
2. Implement handler logic in the owning module (`analysis.py`, `evidence.py`, `reports.py`, `sessions.py`), never inferring ML scores in API routes.
3. Wire route in `services/api/app/main.py`.
4. Regenerate contracts:
   - `.\.venv\Scripts\python.exe -m scripts.export_openapi`
   - `npm.cmd --prefix apps/web run contracts`
5. Add/update tests in `services/api/tests/`.
6. Consume typed schema in `apps/web/components/`.

### 2. Add or upgrade a database migration
1. **Never edit applied migrations** (`001`–`012`). Existing SQLite DBs track filenames in `schema_migrations`.
2. Create `services/api/app/migrations/013_<short_name>.sql` ending with `INSERT INTO schema_migrations(version) VALUES ('013_<short_name>.sql');`.
3. Avoid semicolons inside comments or string literals (`database.py` splits statements on `;`).
4. Test both fresh DB creation and upgrade from populated legacy rows with `PRAGMA foreign_key_check`.

### 3. Add a forensic check / stage
1. Implement isolated bounded analyzer in `services/worker/forensics/<check>.py` (CLI entry point compatible with `run_bounded`).
2. Add stage name, recipe constant, and config entry in `services/api/app/analysis.py`.
3. Dispatch stage execution in `services/worker/pipeline.py` (never let failures erase independent stage findings).
4. Add interpretation & references in `services/api/app/interpretation.py` / `references.py` (and `verdict.py` only if policy-approved).
5. Bump report policy if reader output changes, and add tests in `services/api/tests/`.

### 4. Add or upgrade an AI detector
1. Create manifest in `ml/<detector>-manifest.json` with pinned weights/hashes/direction.
2. Add download & parity qualification scripts in `scripts/download_<id>.py` and `scripts/qualify_<id>.py`.
3. Implement isolated child adapter in `services/worker/inference/` (do not modify `cf224.py` for orchestration changes).
4. Register qualification loader in `services/api/app/model_registry.py` and `ModelCard` in `services/api/app/analysis.py`.
5. Wire stage in `services/worker/pipeline.py`, auto-enable in `scripts/run_local.py`, pair in `services/api/app/verdict.py` (never sum scores).
6. Add unit + opt-in real-ML parity test in `services/api/tests/test_dual_detectors.py`.

### 5. Change report layout, copy, or theme
1. **Never mutate already-published policy versions** (`report-v1`..`v14`, `investigation-reader-v1`..`v10`, `tokens-v1`..`v6`). Stored snapshots must reproduce identically.
2. Create the next versioned token JSON in `packages/report-theme/tokens-v<N>.json` and wire new policy string in `contracts.py`, `reports.py`, `report_document.py`, `worker/reporting/`, and `report-viewer.tsx`.
3. Escape all dynamic text before ReportLab flowables; allow only hashed server-sanitized JPEG previews.
4. Re-export contracts and run `test_reader_document.py`, `test_visual_report.py`, and `report-reader.spec.ts`.

### 6. Change web UI or styles
1. Use tokens from `apps/web/app/theme.css` inside `apps/web/app/styles.css` (do not hardcode colors/radii/durations).
2. Exclude `.investigation *` from app-level element rules.
3. Keep capability tokens strictly in memory (never `localStorage` / `sessionStorage` / URL query strings).
4. Run `npm.cmd --prefix apps/web run typecheck`, `build`, and Playwright E2E/visual specs.

## Source-of-Truth Rules
- **API DTOs:** `services/api/app/contracts.py` → `packages/contracts/openapi.json` → `packages/contracts/schema.d.ts`
- **Model pins:** `ml/*.json` + ignored `.data/models/*/qualification.json`
- **Verdict policy:** `services/api/app/verdict.py` (`origin-verdict-v2` current; `v1` frozen)
- **Report theme tokens:** `packages/report-theme/tokens-v6.json` (`investigation-reader-v10` current)
- **App design tokens:** `apps/web/app/theme.css`
