# OriginScope V2 — Complete Product Experience Masterplan

**Status:** Planning proposal; not implemented.  
**Repository baseline inspected:** `main` at `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Planning branch:** `planning/originscope-v2-product-experience`.  
**Authority:** This document governs the companion V2 specifications in this directory.  
**Scope:** Product UX, visual system, interaction design, report redesign, library adoption and implementation sequencing. No backend rewrite is authorized by this plan.

## 1. Executive decision

OriginScope should become an evidence-led investigation environment, not a dashboard of technical modules. The product's primary promise is to help a person understand what can and cannot be concluded about an image, inspect the evidence behind that assessment, preserve the work in a case, and communicate it through a readable report.

The redesign is not a blank-slate rewrite. The repository already contains meaningful working systems: Next.js 16 / React 19, typed OpenAPI client, memory-only inspection/report grants, private workspace and case workflows, forensic result components, benchmark evaluation, a shared report projection, and versioned HTML/PDF report paths. Reuse those capabilities. Rebuild the experience and presentation around them.

**Priority order**
1. Comprehensible, scientifically honest report and assessment.
2. Unified investigation journey and evidence navigation.
3. Cohesive application shell and case continuity.
4. Distinctive but restrained public landing experience.
5. Consistent forensic visualizations and benchmark experience.
6. Responsive, accessible, performance and regression hardening.

## 2. Verified baseline and constraints

The current main tree contains routes for `/`, `/analyze`, `/workspace`, `/benchmarks`, `/guide`, and `/reports/[reportId]`. Main frontend components include `workbench.tsx`, `analysis-view.tsx`, `evidence-channels.tsx`, `verdict-card.tsx`, `case-manager.tsx`, `benchmark-manager.tsx`, `report-viewer.tsx`, `report-brief.tsx`, and `report-charts.tsx`. Backend source of truth includes `contracts.py`, `analysis.py`, `verdict.py`, `evidence.py`, `cases.py`, `report_document.py`, and versioned worker reporting modules.

Existing engineering guidance is binding:
- Preserve the modular monolith plus separate worker.
- Pydantic contracts remain canonical; regenerate OpenAPI and TypeScript types for contract changes.
- Preserve evidence custody, original bytes, SHA-256 verification, idempotent uploads, scoped private access, memory-only capabilities, expiry, retention, deletion and verified downloads.
- No browser persistence of owner/image access keys.
- No fabricated metrics, unavailable method output, model probability, universal authenticity verdict or unsupported product capability.
- Detector bands are development operating points, not calibrated probabilities. A low score never proves camera capture.
- Signed C2PA validity, signer trust, editable EXIF, generator traces, forensic measurements, model signals and reviewer notes remain separate evidence types.
- Every automatic interpretation claim must link to completed findings and references.
- Existing report projections and theme tokens are frozen. New semantics require a new report/document version; never restyle historical reports in place.
- CSP/privacy posture forbids third-party fonts, analytics and CDN dependencies without explicit review.

The repository's prior UI audit records 0px horizontal overflow across its tested screen-width combinations and existing browser/accessibility coverage. It also records meaningful UX defects, including collapsed evidence groups, raw identifiers in case history, inconsistent reader/application styling, stylesheet overrides and mobile report toolbar priority. Treat prior audit results as a historical evidence source, then revalidate them against the implementation before execution.

## 3. Product principles

### 3.1 Evidence before verdict theatre
Show the assessment as a concise interpretation of linked evidence, not as a magic confidence meter. Distinguish:
- What was observed.
- What the observation may mean.
- What alternative explanation remains.
- Which method produced it.
- Whether the method completed.
- What cannot be concluded.

Never sum heterogeneous evidence channels into a single score.

### 3.2 Progressive disclosure, not hidden evidence
The first view should answer the reader's immediate question. Detailed methods, raw measurements and technical payloads remain available one level deeper. Do not bury all channels behind equally weighted collapsed panels.

### 3.3 One connected workflow
Inspection, evidence review, case saving and report creation should share a consistent context and vocabulary. Route changes must not destroy in-memory capability grants or silently lose unsaved work.

### 3.4 Plain language without scientific distortion
Use ordinary-language labels first and technical names second. Explain uncertainty next to the relevant result. Do not turn an inconclusive state into a positive or negative assertion.

### 3.5 Visual distinction through composition
Premium quality comes from typography, hierarchy, image treatment, editorial rhythm, spacing, precise data presentation and restrained motion—not excessive gradients, glows, glass panels, generic 3D objects or decorative charts.

## 4. Creative direction

Adopt **Evidence Atelier** as the working creative direction: an editorial image-investigation environment with the precision of a scientific instrument and the clarity of a well-edited research publication.

This is a new proposal, not a command to revive the previous Optical Editorial Lab styling unchanged.

**Visual language**
- Light-first warm-neutral paper foundation, restrained ink typography and one controlled accent.
- Distinctive image-led compositions: large image crops, fine registration marks, measured labels, evidence annotations and deliberate negative space.
- UI typography optimized for scanning; reserve expressive serif display typography for selected editorial moments.
- Monospaced type only for hashes, technical values and provenance identifiers.
- Use semantic status color only for status, never to encode evidence-channel identity.
- Avoid repetitive card grids. Prefer grouped lists, evidence timelines, split-pane inspection, annotated image canvases and editorial report spreads.
- Motion communicates transitions, progress and spatial relationships; never animate measurements or imply confidence.

**Reject**
- Generic hero with floating 3D sphere.
- Repeated glassmorphism and gradient cards.
- Unexplained waveform/heatmap decoration.
- Animated counters or fabricated dashboard statistics.
- Color-only distinctions.
- Dense raw JSON in the primary reading path.

## 5. Information architecture

Retain the current public route structure unless validation proves a specific route is redundant:
- **Overview** `/`: product explanation, meaningful live demonstration, entry point and optionally a real Continue panel when an unlocked session exists.
- **Inspect** `/analyze`: one destination for Quick Check and Deep Investigation; mode selection belongs after image intake context is established.
- **Cases** `/workspace`: case library and selected case detail; images, analysis history, reviewer notes, report history and retention.
- **Benchmark Lab** `/benchmarks`: technical evaluation only, with strong separation from ordinary investigation.
- **Guide** `/guide`: method explanations, result vocabulary, privacy, limitations and troubleshooting.
- **Report reader** `/reports/[reportId]`: report-specific, capability-scoped view; not a global Reports index unless a real API is introduced.

Do not create a Reports dashboard without an owner-wide report-list API and a security design for access grants. Do not add product navigation for future capabilities.

## 6. Core experience

### 6.1 First-time visitor
1. Understand the product and its scientific limits from the first screen.
2. See a real, non-sensitive example of evidence being separated—not a fabricated verdict.
3. Understand the distinction between Quick and Deep.
4. Start an inspection with one obvious action.
5. Learn privacy/retention before upload and at the point of decision.

### 6.2 Quick Check
1. Open Inspect.
2. Add image using dropzone or file picker.
3. Show validated image preview, dimensions, format and file-size; do not expose unnecessary raw IDs.
4. Explain Quick Check scope in plain language and disclose any detector availability limitation without presenting it as an alarm.
5. Start analysis.
6. Show truthful stage progress; partial/unsupported/error stages remain explicit.
7. Present concise assessment plus evidence-channel ledger.
8. Let user inspect a finding, generate report, save to case if a valid workspace exists, or delete.

### 6.3 Deep Investigation
Use the same intake, context, assessment and report patterns as Quick Check. Explain the additional examination categories and expected trade-offs before starting. Do not imply deeper means more certain. Group results by user question/method family; show actual stage status and coverage gaps.

### 6.4 Cases
Case library uses meaningful case title, updated date, image thumbnail, image count, analysis/report availability and retention state. Case detail organizes:
- Overview and case context.
- Images and their analysis status.
- Analysis revisions per image.
- Reviewer annotations with author/time/revision history and explicit unverified label.
- Reports and verified exports.
- Retention and deletion controls.

Replace UUID-first navigation with human labels; identifiers remain in technical details and copyable metadata.

### 6.5 Benchmark Lab
Preserve its technical audience. Provide a guided sequence: dataset registration → rights/ancestry declaration → preflight → blocked/warning explanation → immutable run configuration → execution → metric interpretation → export. Every metric includes definition, denominator, unit, class balance and caveat. Do not present a single accuracy number without context.

## 7. Report is the primary product deliverable

The report is a reader-facing explanation with an optional technical appendix. It should answer, in order:
1. What image was examined?
2. What is the overall assessment?
3. Which checks completed?
4. What observations support the assessment?
5. Where do channels agree or conflict?
6. What remains uncertain?
7. What can and cannot be concluded?
8. What are the methods, references and technical details?

Use a layered report:
- **First page / Finding at a glance:** image, assessment, scope, completion state, top 2–4 evidence points, important limitation and short takeaway.
- **Evidence overview:** all requested channels, each with completion state, observation, plain-language meaning and caveat.
- **Detailed findings:** method-by-method exhibits and measured outputs with source/finding references.
- **Detector responses:** models shown separately, status/qualification, raw score and operating band only where supported, calibration warning, agreement/disagreement.
- **Interpretation and boundaries:** evidence convergence/conflict, alternative views, limitations and next steps.
- **Methodology and references:** versions, inputs, configuration hashes and references.
- **Technical appendix:** exact structured measurements and hashes; machine-readable JSON remains the canonical detailed record.

A reader must be able to distinguish observation from interpretation visually and verbally. Reviewer notes are explicitly unverified annotations, not findings. Missing/failed checks are listed as missing/failed, never converted into negative evidence.

## 8. Investigation workbench redesign

The workbench becomes a guided single-page investigation with persistent context:
- Top: image identity and current investigation status.
- Left/main: image viewer and current section.
- Secondary rail: progress, evidence navigation and available actions.
- Assessment view: plain-language summary, scope and limitations.
- Evidence ledger: one row per channel/method family, status, finding summary and inspect action.
- Finding detail: observation, interpretation, alternative explanation, limitations, technical measurements and references.
- Footer/action rail: create report, save to case, delete; show only actions actually available.

Avoid making a multi-column layout mandatory on narrow screens. On mobile, use a clear vertical sequence and sticky action only if it does not obscure content.

## 9. Forensic visualization principles

Visualizations must be faithful renderings of actual method output. For each method, record input, output schema, units, algorithm/version, limitations and unavailable states before designing the visualization.

- JPEG/compression: render actual coefficient/grid measurements with scale, units and sampling caveat.
- Multiscale/Haar: show actual decomposition levels and detail context; do not label as origin classifier.
- Spatial/region analysis: show actual regions/coordinates and explain sampling/coverage.
- Copy-move: show actual correspondence pairs, threshold/configuration and false-match caveats.
- Stability/sensitivity: show related processed views as repeated measurements of one image, not independent votes.
- Metadata: table of selected fields, source and editability; privacy-sensitive values remain redacted per backend policy.
- C2PA: separate presence, validation, asset binding, signer trust, revocation and action coverage.
- Detector: separate models and raw outputs; no probability language.
- Image viewer: original/sanitized preview identity, zoom/pan, fit, reset and accessible controls.

No visualization is shown when a method is unavailable or has no compatible payload. Show a meaningful explanation instead.

## 10. Component and library strategy

Adopt one coherent stack, not a collection of fashionable libraries:
- shadcn/ui as source-owned component scaffolding only if it can be introduced without replacing the existing CSS/token system wholesale.
- Select **one** headless primitive foundation: prefer Base UI or Radix, after a short compatibility spike. Do not install both.
- Keep existing Instrument fonts, local assets, Next.js and typed OpenAPI client.
- CSS transitions first; add Motion only if the interaction specification demonstrates value that CSS cannot reasonably provide.
- Keep existing Three.js scene only if its value and performance remain validated; lazy-load it and preserve static/reduced-motion fallbacks.
- Keep current bespoke SVG/HTML charts where adequate. Evaluate Recharts for small conventional charts; evaluate ECharts only if complex interactive plots or large data volume justify its bundle/complexity.
- Do not add OpenSeadragon unless current image dimensions/interaction needs justify tiled high-resolution imagery. A normal image viewer is preferable for current raster scale.
- No new dependency is approved solely for landing-page decoration.

Full decision matrix and research links: `ORIGINSCOPE_UI_LIBRARY_AND_THEME_RESEARCH.md`.

## 11. Design system

Create one token source and one documented component API:
- Color tokens: page, surface, elevated surface, text, muted text, border, focus, action, success, warning, error, processing, annotation.
- Typography: display, page title, section title, body, label, numeric, technical.
- Layout: 4px spacing base; consistent page gutters and content widths; responsive breakpoints grounded in actual layout.
- Components: app shell, navigation, page header, breadcrumbs, button variants, field, file dropzone, status badge, segmented mode control, dialog, drawer, tabs, data table, evidence row, stage list, image viewer, report section, chart frame, empty/error state.
- Semantic states use both text and icon/pattern; color alone is insufficient.
- Existing report tokens remain version-frozen. App tokens and report tokens may share values only through explicit versioned mapping.

## 12. State and failure design

Every screen maps backend state to a human-readable label, explanation and available action. Cover: idle, empty, validating, queued, running, completed, partial, unsupported, failed, cancelled, expired, restricted, retryable and terminal error. Preserve exact backend truth. A failed detector does not imply the whole analysis failed; an incomplete analysis cannot be called complete.

## 13. Security and architecture guardrails

No design change may:
- Move owner keys, evidence tokens, report grants or CSRF secrets into localStorage/sessionStorage/URLs.
- Bypass capability checks or use unscoped endpoints.
- Fetch external image URLs from report content.
- Modify original uploaded bytes.
- skip SHA-256 verification for downloads.
- Weaken upload idempotency, retention, expiry, deletion, report snapshot immutability or session locking.
- Present a report that is not READY.
- Make a client-only state appear persisted.
- Infer unavailable backend functionality.

Classify changes as frontend-only, existing-contract integration, contract change, backend capability or future feature. Contract changes need canonical Pydantic source, OpenAPI/TS regeneration, migration/compatibility analysis and tests.

## 14. Implementation workstreams

1. **W0 Baseline and design inventory:** revalidate current HEAD, route map, screenshots, API/state map, dependency/license inventory.
2. **W1 Design foundation:** token consolidation, shell, navigation, typography, interaction primitives, accessibility.
3. **W2 Investigation IA:** intake, mode choice, progress, assessment, evidence ledger, finding details.
4. **W3 Report V2:** report document version, reader hierarchy, PDF parity, sample fixtures, migration compatibility.
5. **W4 Case continuity:** case library, meaningful labels, image thumbnails, analysis/report history, notes and retention UX.
6. **W5 Forensic visualization:** schema-to-visual mapping, image viewer and method-specific exhibits.
7. **W6 Landing/public:** creative direction, authentic product demonstration, responsive fallback, motion.
8. **W7 Benchmark and guide:** technical workflow and terminology parity.
9. **W8 Integrated QA:** functional, visual, accessibility, security, report comprehension and release evidence.

Dependencies: W0 precedes all. W1 precedes W2/W4/W6/W7. W2 and W3 share assessment vocabulary and evidence ledger contracts; define those contracts before parallel implementation. W3 precedes report visual parity work. W5 depends on actual method payload inventory. W8 is continuous and final release gate.

## 15. Acceptance and release gates

- Existing core flows remain functional; no regression to upload, polling, cancel, save, case, notes, history, retention, deletion, report access, verified downloads or benchmark.
- A first-time user can complete Quick Check without knowing internal method names.
- A non-specialist can accurately explain the report's finding, top evidence, uncertainty and limitation after reading it.
- Technical reviewer can trace each interpretation to finding IDs and references.
- Every requested check has a truthful terminal state.
- No uncalibrated score is described as probability.
- Historical report fixtures render unchanged.
- New HTML and PDF are projections of the same frozen document.
- Keyboard-only completion and WCAG 2.2 AA audit pass.
- Viewports 360, 390, 768, 1024, 1440 and 1920 have no unintended overflow.
- No new third-party runtime network dependency or font CDN.
- Performance budgets and test evidence are recorded; visual validation is claimed only after actual browser runs.
- Rollback can restore previous reader and route presentation without data migration reversal.

## 16. Independent review — resolved decisions

**Creative review:** Distinctiveness must come from image-led editorial composition and genuine evidence interaction, not a heavy WebGL hero. Retain only one optional 3D moment.

**HCI review:** Do not force users to select technical mode before seeing the image and its properties. Use one inspection destination and explain the scope difference in plain language.

**Engineering review:** Keep current route and API model where it already matches capability boundaries. Avoid a frontend-only report rewrite that bypasses the frozen ReaderDocument.

**Critical reviewer:** The plan must not promise full visual transformation before a screenshot survey. The previous design audit is a starting point, not proof of current defects. The report design cannot be approved without testing actual report examples, including partial results, conflict, missing methods and long evidence sets.

## 17. Remaining uncertainties

- Current screenshots and runtime visual behaviour must be recaptured from the current commit; this planning-only GitHub inspection did not run the application.
- Exact component package versions and transitive dependency impact must be checked against the current lockfile at implementation time.
- Report V2 schema/version compatibility needs a concrete migration review before any report builder change.
- The historical note ordering defect must be confirmed against current backend source and test fixtures before being included as an active code issue.
- Browser and PDF parity must be measured with actual rendered output, not inferred from shared data model alone.

## Companion documents

- `ORIGINSCOPE_UI_LIBRARY_AND_THEME_RESEARCH.md`
- `ORIGINSCOPE_INVESTIGATION_WORKFLOW_AND_INFORMATION_ARCHITECTURE.md`
- `ORIGINSCOPE_REPORT_V2_REDESIGN_SPECIFICATION.md`
- `ORIGINSCOPE_FORENSIC_VISUALIZATION_SPECIFICATION.md`
- `ORIGINSCOPE_SCREEN_AND_STATE_MATRIX.md`
- `ORIGINSCOPE_IMPLEMENTATION_AND_QA_PLAN.md`
- `ORIGINSCOPE_V2_INDEPENDENT_AUDIT.md`
