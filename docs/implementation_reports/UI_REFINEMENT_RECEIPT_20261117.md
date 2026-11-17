# OriginScope identity and experience refinement

## Delivered changes

The selected Optical O identity uses an open outer ring, a finer inner optical arc and an inset origin point. The original vector mark replaces the concentric-circle placeholder in navigation and footer. Public brand assets include bronze, light and dark SVG marks, outlined light/dark wordmarks, 32/180/512px PNG icons and the SVG browser icon. Wordmark outlines derive from Instrument Sans at weight 500. Its OFL license accompanies the exports. The assets are in `apps/web/public/brand/`.

The landing page now has four sections, comprising the retained optical hero, what the checks examine, an actual sample report and saved investigations. Repeated slogans, the extra process section, decorative process symbols, repeated optical imagery and the fabricated report-layout text were removed. File integrity, signed history and processing clues have separate explanatory diagrams. These diagrams illustrate methods and contain no analysis result or measured score.

The report preview is rendered from the existing owned QA sample. The six-page PDF at `apps/web/public/samples/example-report.pdf` is byte-identical to `docs/implementation_reports/sample-consumer-report/report.pdf`. Its first page is supplied as a 760px WebP preview. The link explicitly opens a PDF in a new tab. The public sample remains labelled as an illustrative QA report. Its SHA-256 is `4b5048b5f7462f251b8b29e76908040bc7923ec42ea5c59c7a12a17d58017ecd`.

## Working interactions

- File selection and drag-and-drop share type/size validation. Multiple files and files over 20 MiB are rejected. Invalid selections disable upload, and replacement drops are ignored while upload is busy. The native file picker reflects the dropped file. The existing mutation identity and in-memory inspection state support response-loss retries and internal navigation.
- PDF is the primary report download. JSON and reviewer bundles remain accessible through Other export formats. Download verification still hashes the returned bytes and compares the server digest before saving. Concise confirmation accompanies an expandable SHA-256 record. Mismatched downloads fail and can be retried.
- Reviewer notes have consistent wording and a clear statement that they are unverified observations. Case revision numbers appear in history, report metadata in report details, and session expiry information in session details.
- At widths through 900px, selected cases collapse the case search/create area behind Choose or create a case. Desktop keeps the sidebar visible. Selection continues to use a nonsecret case UUID in the URL, and drafts survive task switching.
- Evidence-view changes and disclosure content receive short opacity/translation transitions. The hero renderer is retained. The motion control sits below the landing content, and an explicit off preference survives navigation and reload through the single nonsecret `originscope.motion` localStorage key. System reduced-motion preferences remain part of initialization.

The backend contracts and forensic interpretation modules continue to supply the application data. Session cookies, owner keys, image capabilities and forensic findings use their existing security and evidence boundaries. The new browser preference contains only the string `off`, and no owner or image credentials enter it.

## Asset generation and validation

Vector geometry was authored directly. FontTools generated self-contained wordmark outlines from the pinned Fontsource font, and Sharp encoded PNG brand variants. PDFium rendered the existing report cover, with Sharp encoding its WebP derivative. Asset-generation tools were isolated under ignored `.data/refinement-tools/`. The original hero artwork and Three.js scene were retained.

Production build, TypeScript, Ruff, OpenAPI export and generated contract checks passed. Python dependency checks passed, and npm audit reported zero vulnerabilities at execution time. Backend regression passed **114 tests**, with four opt-in skips and one existing Starlette warning, in 102.35 seconds.

Browser verification covers the existing journeys and the new drop handling, export disclosure, checksum rejection/recovery, remembered motion choice, public brand/sample delivery and mobile case chooser. The sanitized final totals, source hashes and asset hashes are recorded in `ui-refinement-verification.json`. Runtime screenshots and complete browser logs remain under ignored `.data/` directories.

The final local run passed **40 of 40 browser workflows** in 260.81 seconds, with zero skipped, unexpected or flaky outcomes. All embedded axe assertions reported zero violations for their selected WCAG tags. The report-export checks exercised PDF, JSON and ZIP downloads, rejected a deliberately mismatched checksum, and then completed a valid retry. Responsive checks covered 360, 768, 1024 and 1440 pixels.

Visual review covered landing and upload screens at mobile and desktop sizes, plus all four landing widths. Each checked landing fits its viewport and generated no page errors. Review and automated checks supply engineering validation. Participant usability testing remains a separate evaluation activity.
