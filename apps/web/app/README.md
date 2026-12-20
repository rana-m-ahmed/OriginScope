# apps/web/app/

Next.js App Router pages, API proxy, global layout, theme tokens, and application stylesheet.

## Route & File Index
| Path | Route / Role |
|---|---|
| `layout.tsx` | Root HTML shell, fonts, `WorkspaceSessionProvider`, `InspectionProvider`, `ReportAccessProvider`, header/footer |
| `template.tsx` | Route transition wrapper |
| `page.tsx` | `/` — Interactive butterfly comparison, measured example illustration and sample reading |
| `analyze/page.tsx` | `/analyze` — Guided image upload, Quick/Deep inspection, findings, and report export |
| `guide/page.tsx` | `/guide` — Method definitions, result key, detector disclosures, privacy guide |
| `reports/[reportId]/page.tsx` | `/reports/[reportId]` — Interactive visual report reader (in-memory capability grant) |
| `api/[...path]/route.ts` | `/api/*` — Server-side proxy forwarding to local API (and optional `TrustedGateway` secret header) |
| `error.tsx` | Route error boundary |
| `not-found.tsx` | 404 recovery page |
| `theme.css` | **Source of truth** design tokens (colors, typography, spacing, radii, motion) |
| `styles.css` | One ordered app stylesheet using `theme.css` tokens only |

## Rules
- Use tokens from `theme.css`; never introduce literal colors, radii, or durations in `styles.css`.
- Exclude `.investigation *` from app-level element rules — the report reader has its own versioned CSS & tokens (`packages/report-theme/`).
- After deleting or adding a route, clear `apps/web/.next` before running `tsc --noEmit` standalone so `.next/types/validator.ts` stays fresh.
