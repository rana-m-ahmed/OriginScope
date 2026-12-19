# apps/web/

Next.js 16 (App Router, Turbopack) + React 19 thin typed web client for OriginScope.

> **Important:** Do not remove or overwrite [AGENTS.md](AGENTS.md) — it contains the Next.js 16 managed agent block.

## Folder Index
| Folder | Index | Purpose |
|---|---|---|
| `app/` | [app/README.md](app/README.md) | Routes (`/`, `/analyze`, `/guide`, `/reports/[reportId]`, `/api/[...path]`), theme tokens, ordered stylesheet |
| `components/` | [components/README.md](components/README.md) | UI components, typed API client, in-memory session/report providers |
| `public/` | [public/README.md](public/README.md) | Locally served fonts, brand marks, landing artwork, sample PDF |
| `tests/` | [tests/README.md](tests/README.md) | Playwright E2E test suite |
| `visual/` | [visual/README.md](visual/README.md) | Visual survey and performance checks |

## Config Files
- `next.config.ts` — Next.js proxy body limit & config
- `playwright.config.ts` — E2E test config (7 widths: 320–1440px)
- `playwright.visual.config.ts` — Visual survey config (`SURVEY_LABEL=...`)
- `tsconfig.json` — Strict TypeScript configuration
- `vercel.json` — Deferred private frontend proxy config

## Scripts (run from `apps/web/` or via `npm.cmd --prefix apps/web`)
- `npm.cmd run contracts` — Regenerate `packages/contracts/schema.d.ts` from `openapi.json`
- `npm.cmd run typecheck` — `tsc --noEmit` (run after `build` if routes were added/removed)
- `npm.cmd run build` — Production build
- `npm.cmd run test:e2e` — Playwright E2E tests (expects running API/worker/web on `:8000` / `:3000`)
