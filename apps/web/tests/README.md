# apps/web/tests/

Playwright end-to-end tests covering the live web UI against the local API and worker.

## Spec Index
| File | Covers |
|---|---|
| `cinematic.spec.ts` | Landing page, reduced-motion, evidence plate lenses, WebGL fallback, axe accessibility |
| `experience.spec.ts` | Keyboard nav, skip link, invalid file rejection, `/guide` axe check, 404 recovery, upload retry idempotency |
| `quick-check.spec.ts` | Full `/analyze` flow: upload → inspection → findings → verified report → confirmed deletion |
| `report-reader.spec.ts` | `/reports/[reportId]` reader, evidence drawer, accessible zoom, downloads, corrupt image refusal, reload expiry |
| `upload-drop.spec.ts` | Drag-and-drop validation and upload-in-progress guard |

## Run
```powershell
# With API (:8000), worker, and web (:3000) running:
npm.cmd --prefix apps/web run test:e2e -- --workers=2 --project=320px --project=390px --project=768px --project=1440px
```
Set `EXPECT_CF224=1` / `EXPECT_DINOV3=1` when running against qualified real-model mode.
