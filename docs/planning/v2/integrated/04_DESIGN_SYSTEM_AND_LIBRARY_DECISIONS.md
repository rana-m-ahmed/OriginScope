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
