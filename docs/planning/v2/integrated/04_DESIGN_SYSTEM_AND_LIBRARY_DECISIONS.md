# OriginScope V2 — Design System and Library Decision Record

**Baseline package:** Next.js 16.4.6, React 19.3.1, Three.js 0.187.0; local Instrument Sans/Serif; bespoke CSS/tokens; typed OpenAPI client. Verified from main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.

## 1. Decision summary

**Do not replace the current design system or primitive stack as part of the visual redesign.** The current package has no shadcn, Radix, Base UI, React Aria, Motion or GSAP dependency. It already has a functional custom component set and a single CSS/token architecture described in AGENTS.md. Adding a primitive library before identifying actual accessibility/interaction gaps increases migration surface without proving value.

- Keep current CSS variables, local fonts, semantic HTML and custom components.
- Keep Three.js; extend the existing scene only if W0 confirms quality and performance.
- Prefer CSS/SVG for standard transitions.
- If complex interruptible React choreography proves necessary, run a small Motion for React spike; do not combine with GSAP.
- Use native/custom SVG/HTML charts until a specific payload proves a chart library is needed.
- Use a headless primitive only for a demonstrated complex widget gap, selecting exactly one after keyboard/screen-reader spike.

## 2. Candidate evaluation

| Candidate | Role | Decision | Reason / constraint |
|---|---|---|---|
| Existing custom CSS/components | Main design foundation | ADOPT / RETAIN | Already integrated with current visual system; minimize churn |
| shadcn/ui | Copy-source patterns/registry | ADAPT selectively | Source ownership is useful, but don't scaffold a new theme or rewrite all components |
| Base UI | Headless primitives | PROTOTYPE only if needed | Current shadcn default for new projects in July 2026; not a reason to migrate a working app |
| Radix UI | Headless primitives | RETAIN only if already present in actual execution branch | Mature; do not add alongside Base UI |
| React Aria Components | Accessibility-first primitives | PROTOTYPE for complex composite widgets if needed | Consider where keyboard and assistive behavior needs are beyond custom implementation |
| Motion for React | React motion | PROTOTYPE | Use for interruptible layout/gesture choreography only; respect reduced motion |
| GSAP + ScrollTrigger | Scroll choreography | REJECT for initial tranche | Overlap with CSS/Motion; adds orchestration and licensing/commercial review |
| React Bits | Copy-ready effects/components | ADAPT selectively | Inspect and copy only a small component; audit license variant and dependencies per component |
| Magic UI / Aceternity / Origin UI / Cult UI / Motion Primitives | Inspiration/registry | REJECT as dependency stack | Avoid aesthetic drift, unreviewed source and overlapping motion systems |
| Three.js | Landing spatial image planes | RETAIN / EXTEND | Already installed; scene is product-relevant if it stays shallow and lazy |
| React Three Fiber | Declarative Three.js | DEFER | No evidence that existing imperative scene needs replacement |
| Recharts / ECharts / Nivo / Visx / D3 | Charts | DEFER | Only adopt for a real visualization need not met by current SVG/HTML |
| OpenSeadragon | Huge tiled image viewing | DEFER | No verified image-size/use-case requirement |
| Icon package | Icons | RETAIN custom icons | Existing icon component; avoid inconsistent icon styles |

## 3. Library adoption protocol

Before adding any dependency:
1. Name the concrete UI requirement and current failure.
2. Verify official current docs, release activity, package compatibility, license and transitive dependencies.
3. Build one isolated spike using the current Next.js/React versions.
4. Test keyboard, screen reader, reduced motion, SSR/client boundary and bundle delta.
5. Record why custom implementation is inadequate.
6. Obtain approval through the implementation task's dependency gate.
7. Add only the required component(s), not the entire registry.
8. Document rollback and ensure lockfile changes are isolated.

Community registries are code sources, not trusted packages. Read every copied file; check remote fetches, analytics, unsafe HTML, dependency scripts and license terms. React Bits has MIT + Commons Clause language in surfaced official material; verify the exact current license file and component before commercial use. Do not treat the MIT wording in an older repository README as sufficient.

## 4. Design tokens and component contracts

Keep one token source in `apps/web/app/theme.css` and one ordered `styles.css`. Define semantic tokens:
- Color: canvas, surface, surface-raised, ink, muted-ink, border, focus, action, success, warning, error, processing, annotation.
- Typography: display, heading, body, label, numeric, technical.
- Spacing: 4px base scale; document content widths and responsive gutters.
- Shape: restrained corner radius; avoid every element becoming a pill.
- Motion: duration-short/standard/signature; easing-standard/emphasized; reduced-motion policy.
- Layering: header, drawer, popover, dialog, toast; documented z-index scale.

Core component contracts: Button, IconButton, Field, FileDropzone, Status, Breadcrumbs, PageHeader, CaseRow, EvidenceRow, StageLedger, ImageCanvas, FindingExhibit, NoteAnnotation, ContextPanel, EmptyState, ErrorState, ConfirmDialog, ReportSection, ChartFrame.

Every component must define semantic HTML, accessible name, focus behavior, disabled/loading semantics, responsive behavior and error state.

## 5. Motion rules

CSS first. Restrict animated properties to transform and opacity where practical. No continuous animation of values/measurements. Motion for React is justified only for:
- interruptible panel/layout transitions,
- meaningful shared-element transitions,
- touch/keyboard gesture states where CSS is inadequate.

Set a global reduced-motion policy. Disable parallax/autoplay/camera motion; replace large spatial movement with static state or opacity. Do not run both Motion and GSAP.

## 6. Performance and security

- Preserve server/client boundaries; do not turn route trees into client components for animation convenience.
- Dynamically load heavy client-only 3D and optional visualizations.
- Reserve image/scene dimensions to prevent CLS.
- Keep fonts local; no external font requests.
- No analytics, tracking pixel or external CDN without privacy/CSP review.
- Dispose Three.js GPU resources; stop offscreen render loops.
- Track route bundle sizes and Web Vitals before/after.
- Never accept untrusted HTML, remote image URLs or arbitrary shader source.

## 7. Rollback

All library adoption is isolated to a single workstream and can be removed without changing domain logic or API contracts. If the spike fails accessibility, SSR, bundle or maintenance criteria, revert to existing primitives and CSS. The visual design must not depend on a library's default theme.



---

## Second-pass source-verified design-system and dependency decision — 2026-12-19

### Actual tokens — authoritative correction

The current theme is not warm paper / green / copper. `apps/web/app/theme.css` defines:
- background `#f7f8fc`, white surface, ink `#121827`, muted `#5b6577`, borders in cool grey;
- action accent `#365be3`, teal `#16a6a0`;
- distinct verified, caution, danger, processing and annotation tokens;
- local Instrument Sans Variable / Instrument Serif / system monospace;
- 4px spacing base, restrained 4–14px radii, documented shadows, focus ring and 120/200/320/560ms motion tokens;
- 1200px shell and 64px desktop / 56px mobile header.

**Decision:** retain and refine this system. Do not replace it with a competing green/copper palette. Remove actual cascade drift and tune tokens based on contrast and prototype evidence. Landing may use more expressive image composition and display typography but still uses the same semantic identity. Do not recolor historic reports; add the frozen `tokens-v6.json` theme for reader-v10; do not alter historical tokens-v4/v5.

### Component stack

Current package is pinned to Next.js 16.4.6, React/React DOM 19.3.1, Three.js 0.187.0, openapi-fetch 0.17.0, Instrument fonts, Playwright 1.65.1 and axe Playwright 4.14.0. It does not list Tailwind, shadcn, Radix, Base UI, React Aria, Motion, GSAP, R3F, Lenis, Recharts or ECharts.

| Candidate | Actual current use | Decision | Specific use / rejection |
|---|---|---|---|
| Existing CSS + native semantic components | Core app | **KEEP** | First choice; current tokens and ordered stylesheet are real architecture |
| shadcn/ui | Not installed | **STUDY / SELECTIVE SOURCE ONLY** | MIT source scaffolding; inspect each copied component and its helper/Tailwind assumptions. No global CLI migration |
| Base UI | Not installed | **SPIKE ONLY** | Potentially useful for dialog/popover/combobox only if current custom control fails AT tests |
| Radix UI | Not installed | **SPIKE ALTERNATIVE** | Do not add alongside Base UI; choose at most one primitive foundation |
| React Aria Components | Not installed | **DEFER** | Strong alternative if a complex composite interaction fails accessibility; overlaps primitive role |
| Motion for React (`motion`) | Not installed | **CONDITIONAL** | MIT; add only if measured React layout/gesture transitions cannot be maintained in CSS |
| GSAP/ScrollTrigger | Not installed | **REJECT FOR V1** | Powerful scrub/pin timeline, but overlaps motion and risks scroll-lock; no need for two controllers |
| Lenis | Not installed | **REJECT** | Native scroll is preferred; smooth-scroll adds touch/nested-scroll/reduced-motion integration cost |
| React Three Fiber | Not installed | **DEFER** | R3F v9 pairs with React 19, but current imperative Three.js scene is small and already implemented; migration adds abstraction without demonstrated need |
| Theatre.js | Not installed | **DEFER** | Useful authoring timeline but unnecessary for one small image-plane sequence |
| Spline | Not installed | **REJECT AS RUNTIME DEPENDENCY** | External authoring/runtime and asset control are not justified |
| Recharts/ECharts/Nivo/Visx/D3 | Not installed | **DEFER** | Current report visuals are schema-specific; SVG/HTML table is adequate until a measured need proves otherwise |
| OpenSeadragon | Not installed | **DEFER** | No verified tiled-image/very-large-raster requirement |
| React Bits / Aceternity / Magic UI / 21st.dev | Not installed | **STUDY, COPY ONLY SELECTED SOURCE** | Do not install whole registries/templates; component-by-component source, license, keyboard, reduced-motion and bundle review required |

### Component adoption candidates

- **Hero:** adapt a custom image-mask/reveal pattern, not a WebGL orb or particle sculpture.
- **Editorial split section:** use current CSS grid and semantic content; no third-party component required.
- **Scroll story:** intersection-triggered section reveals; no smooth-scroll manager or pinned scroll narrative.
- **Evidence exhibit:** bespoke schema-backed image/crop + observation/meaning/alternative/limit layout.
- **Timeline:** native ordered list with date/status and grouped activity; no generic timeline library.
- **Navigation:** current navigation component; improve active context, focus and mobile disclosure.
- **Report:** current ReaderDocument, reader and PDF renderer; do not use a template marketplace report component.
- **Dialog/drawer/select:** keep native/custom unless test proves a real keyboard/focus gap; then run one Base UI vs Radix spike with the same test fixture.

### Exact dependency policy

No new package is approved by this plan. A dependency proposal must include exact package/version range, React/Next compatibility, license URL and snapshot, transitive dependency list, bundle delta, accessibility proof, SSR/hydration proof, maintenance signal, rollback and custom fallback. Do not change package manifests/lockfiles until a separate implementation approval.

### 3D technical decision

Keep imperative Three.js 0.187.0 for one optional desktop-only scene. The current code already handles lazy import, offscreen pausing, DPR cap, disposal and context-loss fallback. The reauthored scene must:
- use one local, compressed texture/image plane and minimal geometry;
- render only while visible and motion is enabled;
- preserve poster as primary content and keep labels in HTML;
- stop after the reveal settles; no idle continuous animation;
- dispose all textures, geometry, materials, render targets and ImageBitmap resources;
- test context-loss fallback, low GPU, WebGL unavailable and tab visibility;
- stay out of workbench and report.



### Documentation drift finding

The root README still claims deep-green/warm-paper/copper branding. The current source token file and the design-system document both define cool-neutral/blue/teal Optical Editorial Lab. The root README is stale; do not use it as the palette source. Correct it during a separately approved non-planning documentation task, not in this planning-only change.
