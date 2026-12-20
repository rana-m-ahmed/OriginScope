# apps/web/components/

Reusable client/server UI components, API client, and in-memory state providers.

## Component Index

### 1. App Shell & Shared Primitives
| File | Role |
|---|---|
| `site-navigation.tsx` | Top navigation (`Inspect`, `Guide`) |
| `page-header.tsx` | Shared eyebrow + heading + intro header |
| `brand.tsx` | OriginScope mark and wordmark |
| `icons.tsx` | Inline SVG icon set |
| `confirm-action.tsx` | Accessible confirmation dialog for destructive actions |
| `download-feedback.tsx` | Checksum verification status feedback |
| `service-status.tsx` | API/worker status indicator |

### 2. Core API & In-Memory State
| File | Role |
|---|---|
| `api.ts` | `openapi-fetch` typed client (`packages/contracts/schema.d.ts`), auth/CSRF headers |
| `workspace-utils.ts` | Shared `unwrap`, `message`, `ensure`, `verifiedDownload`, `pending` helpers |
| `inspection-session.tsx` | In-tab image upload & analysis state (survives internal navigation, clears on reload) |
| `use-evidence-preview.ts` | Fetches and SHA-256-verifies sanitized image previews |
| `report-access.tsx` | In-memory capability grants for opening `/reports/[reportId]` |

### 3. Inspection & Findings Workbench
| File | Role |
|---|---|
| `workbench.tsx` | `/analyze` orchestrator: upload dropzone, Quick/Deep mode, live polling, detector availability, export/delete |
| `analysis-view.tsx` | Renders analysis status, headline verdict, channels, and deep diagnostics |
| `verdict-card.tsx` | Origin verdict headline, color state, and paired detector bands |
| `evidence-channels.tsx` | Side-by-side evidence channel cards (C2PA, metadata, traces, detectors, pixels) |
| `jpeg-grid-view.tsx` | Deep JPEG coefficient/grid measurement display |
| `correspondence-view.tsx` | Deep repeated-region correspondence display |

### 4. Visual Report Reader
| File | Role |
|---|---|
| `report-controls.tsx` | Queues reports, optional reviewer note, polls status, opens reader or downloads verified PDF/JSON/ZIP |
| `report-viewer.tsx` + `report-viewer.css` | `/reports/[reportId]` reader shell, policy token loader, preview zoom dialog, evidence drawer |
| `report-brief.tsx` + `report-brief.css` | Brief layout renderer (`report-v11`..`v14` / `investigation-reader-v10`) |
| `report-charts.tsx` | SVG/vector report exhibits (processing responses, coverage, detail, regions) |

### 5. Landing Page & Interactive Study
| File | Role |
|---|---|
| `landing.css` | Evidence & Signal landing stylesheet scoped under `.landing` (uses `app/theme.css` tokens only) |
| `landing-motion.tsx` | Progressive reveal wrapper respecting reduced-motion preference |
| `hero-artwork.tsx` | Butterfly comparison slider and static fallback. Loads the 3D renderer only when visible with motion enabled. |
| `wing.ts` + `optical-scene.ts` | Locally drawn wing textures and articulated Three.js model. Illustrative only, independent of user images and findings. |
| `image-study.tsx` | Zoomable example illustration and shared perspective controls |
| `evidence-perspectives.tsx` | Diagrams, fingerprint and measurements for the selected perspective (`example-plate-measurements.json`) |
| `example-reading.tsx` + `example-reading.json` | Illustrative sample three-part report preview |

## Security Rules
- Never persist capability tokens, owner keys, or report grants in `localStorage`, `sessionStorage`, or URL query strings.
- Keep `report-viewer.css` and `report-brief.css` scoped strictly to `.investigation`.
