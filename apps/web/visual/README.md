# apps/web/visual/

Playwright visual-survey and performance capture suite (outputs ignored `.data/ui-redesign/<SURVEY_LABEL>/`).

## Files
| File | Purpose |
|---|---|
| `survey.spec.ts` | Captures landing, guide, inspect (empty/result/report-ready), report reader, and 404 across 7 widths (320–1440px), checking overflow & console errors |
| `performance.spec.ts` | Basic frontend rendering/performance measurement checks |

## Run
```powershell
cd apps/web
$env:SURVEY_LABEL='after'
npx playwright test -c playwright.visual.config.ts
```
