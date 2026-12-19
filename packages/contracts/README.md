# packages/contracts/

Generated API contract artifacts derived solely from `services/api/app/contracts.py`. **Do not hand-edit these files.**

| File | Generator | Consumer |
|---|---|---|
| `openapi.json` | `.\.venv\Scripts\python.exe -m scripts.export_openapi` | `schema.d.ts`, API tooling |
| `schema.d.ts` | `npm.cmd --prefix apps/web run contracts` | `apps/web/components/api.ts` and all typed frontend components |

CI checks `git diff --exit-code packages/contracts` to guarantee backend and frontend schemas never drift.
