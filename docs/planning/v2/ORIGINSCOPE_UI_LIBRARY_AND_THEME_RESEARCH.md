# OriginScope V2 — UI Library, Theme and Component Ecosystem Research

**Baseline:** `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Research date:** 2026-12-19.  
**Decision status:** Candidate evaluation, not package installation. Verify exact versions and licenses against package metadata before implementation.

## 1. Current frontend constraints

The repository uses Next.js 16.4.6, React 19.3.1, TypeScript, plain CSS and locally bundled Instrument Sans/Serif. `three` 0.187.0 is already installed. The frontend does not currently use Tailwind, a general component library, a chart library or a headless UI package. Styling tokens live in `apps/web/app/theme.css`; `styles.css` is the global styling surface.

The CSP/privacy posture requires locally served assets and no CDN, analytics or third-party font dependency. Avoid a wholesale switch to Tailwind merely to adopt a component gallery.

## 2. Recommended adoption stack

| Need | Candidate | Decision | Reason / boundary |
|---|---|---|---|
| Source-owned component scaffolding | shadcn/ui | **Selective adoption** | Copy source, do not import a parallel visual system. Keep current tokens and rewrite styles. |
| Headless primitives | Base UI **or** Radix | **Choose one after spike** | Accessible behavior for dialogs, menus, popovers, selects, tabs and tooltips. |
| Motion | CSS first; Motion for React if justified | Conditional | React-native declarative transitions; no need for GSAP + Motion together. |
| Charts | Existing custom SVG first; Recharts for conventional charts | Conditional | React-composable SVG charts; retain ECharts as alternative only if richer interaction/data scale demands it. |
| High-resolution image viewer | Native image viewer first; OpenSeadragon if tiled imagery is needed | Defer | Existing evidence is bounded raster images; do not add complexity without a real zoom/tile requirement. |
| 3D | Existing Three.js only | Retain selectively | Already installed; one lazy-loaded public illustration only. |
| Icons | Existing icon component or one local icon package | Retain | Avoid mixed icon styles and extra dependency. |
| Layout/theme | Existing CSS tokens | Retain and consolidate | Current app already has a token architecture; remove override drift rather than replace it. |

## 3. Candidate evaluations

### shadcn/ui
- Official docs: https://ui.shadcn.com/docs
- Component catalog: https://ui.shadcn.com/docs/components
- Registry directory: https://ui.shadcn.com/docs/directory
- Registry model: https://ui.shadcn.com/docs/registry
- GitHub: https://github.com/shadcn-ui/ui
- Model: source distribution and code ownership, not a conventional runtime component package.
- Strength: components can be copied and tailored to OriginScope's visual identity; registries enable reuse of selected blocks.
- Risks: generated components can bring Tailwind assumptions, helper dependencies and copied code requiring maintenance. Community registry items are third-party source and must be audited before use.
- License: inspect the specific component source/repository license at adoption; do not assume every community registry item has identical terms.
- Decision: use as a source/reference for selected primitives only if compatible with existing CSS. Do not run `add --all`, adopt an entire dashboard template, or let shadcn defaults dictate product aesthetics.

### Radix Primitives
- Official docs: https://www.radix-ui.com/primitives/docs/overview/introduction
- Accessibility: https://www.radix-ui.com/primitives/docs/overview/accessibility
- GitHub: https://github.com/radix-ui/primitives
- Strength: unstyled, composable primitives with focus management and keyboard interaction; good for custom visual design.
- Risks: only primitives; visual components and styling still need to be built. Check React 19 and Next 16 compatibility and per-package release activity.
- License: MIT for the open-source project; verify individual package metadata.
- Decision: strong candidate if its API and current release cadence beat Base UI in a small proof-of-concept.

### Base UI
- Official docs: https://base-ui.com/react/overview/about
- GitHub: https://github.com/mui/base-ui
- Strength: unstyled accessible React components, no bundled CSS, compatible with plain CSS/Tailwind/CSS modules.
- Risks: newer ecosystem; validate component coverage, React 19 behavior, docs stability and migration cost.
- License: MIT (confirm at package adoption).
- Decision: preferred first candidate to spike because it aligns with current plain-CSS architecture. Choose Base UI OR Radix, never both as global foundations.

### Motion for React
- Official docs: https://motion.dev/docs/react
- Motion component: https://motion.dev/docs/react-motion-component
- GitHub: https://github.com/motiondivision/motion
- Package: `motion`; current import path `motion/react`.
- Strength: declarative transitions, gestures and layout animations in React; tree-shakable.
- Risks: additional dependency and JS execution; scroll-linked effects can distract; confirm reduced-motion behaviour and SSR/client boundary.
- License: MIT (verify current repository/package metadata).
- Decision: optional for a few stateful transitions after design foundation. CSS remains default for hover, focus and simple transforms. No GSAP in parallel.

### Recharts
- Official docs: https://recharts.org/
- GitHub: https://github.com/recharts/recharts
- License: MIT.
- Strength: composable React/SVG charts with familiar React API; good for small metric plots and detector response comparison.
- Risks: charts are not automatically accessible; provide textual summary, data table and keyboard/tooltip strategy. Avoid decorative charts.
- Decision: conditional adoption for a limited number of actual report/benchmark charts. Keep bespoke SVG if existing report charts already meet requirements.

### Apache ECharts
- Official site: https://echarts.apache.org/en/
- Feature and accessibility docs: https://echarts.apache.org/en/feature.html and https://echarts.apache.org/handbook/en/best-practices/aria/
- GitHub: https://github.com/apache/echarts
- License: Apache-2.0.
- Strength: rich chart types, canvas/SVG rendering, larger datasets, accessibility descriptions and decals (ARIA must be enabled/imported where required).
- Risks: larger configuration surface and bundle; canvas-based interactions need careful accessibility and export parity.
- Decision: do not adopt by default. Consider only if benchmark visual requirements exceed Recharts/custom SVG.

### OpenSeadragon
- Official site/docs: https://openseadragon.github.io/
- GitHub: https://github.com/openseadragon/openseadragon
- License: BSD-3-Clause.
- Strength: mature deep-zoom viewer for high-resolution/tiled images.
- Risks: requires tile source strategy and integration/testing; ordinary bounded raster previews do not justify it.
- Decision: defer until a real requirement for tiled imagery or very high-resolution inspection exists.

### Three.js
- Official docs: https://threejs.org/docs/
- GitHub: https://github.com/mrdoob/three.js
- License: MIT.
- Existing package: `three@0.187.0`.
- Strength: already present and used by lazy public optical scene.
- Risks: GPU cost, context loss, mobile performance, accessibility and test complexity.
- Decision: retain one optional, lazy-loaded landing-page scene only if it directly demonstrates image layers/evidence separation. Do not put 3D in workbench or report.

### GSAP / React Bits / Aceternity / Magic UI / Origin UI / Cult UI / Motion Primitives / Tremor / Nivo / Visx / D3 / Plotly / React Aria / Tailwind Plus / Untitled UI
These remain exploratory candidates, not approved dependencies.
- GSAP: powerful timeline/scroll engine but overlaps Motion and adds imperative complexity. Reject unless a specific timeline cannot be done with CSS/Motion.
- React Bits, Aceternity UI, Magic UI, Origin UI, Cult UI, Motion Primitives: inspect each exact component source, license, dependency and accessibility. Use isolated source snippets only; reject default aesthetic cloning and unreviewed registry installation.
- Tremor: historically useful dashboard blocks but risks imposing a card-heavy analytics aesthetic; benchmark interface should be designed from tasks, not copied.
- Nivo / Visx / D3 / Plotly: capable but redundant for current chart needs. Use only if an identified visualization requires them.
- React Aria Components: strong accessibility-oriented alternative, but overlaps Base UI/Radix. Do not add alongside the selected primitive foundation.
- Tailwind Plus / Untitled UI: commercial/licensing and redistribution terms need procurement review. Not approved as a dependency or asset source.
- Tailwind CSS: not currently installed; adding it only to use a template is not justified.

## 4. Component adoption matrix

| Requirement | Primary recommendation | Alternative | Decision |
|---|---|---|---|
| Dialog / alert dialog | Base UI or Radix | React Aria | One primitive provider |
| Select / combobox | Base UI or Radix | React Aria | Must pass keyboard + screen reader tests |
| Tabs / segmented mode | Native button group or chosen primitive | Radix Tabs | Native if semantics suffice |
| Navigation / menus | Existing shell + chosen primitive | Native links | Keep simple |
| Dropzone | Existing bespoke dropzone | react-dropzone only if needed | No library required yet |
| Image zoom/pan | Native image with accessible controls | OpenSeadragon | Defer deep zoom |
| Evidence chart | SVG/HTML | Recharts | Choose per real payload |
| Benchmark metrics | Table + definition + optional chart | ECharts | Table remains source of truth |
| Motion | CSS | Motion | Add only after prototype |
| Landing 3D | Existing Three.js scene | Static CSS/SVG | One optional moment |
| Report layout | Existing ReaderDocument + HTML/PDF renderers | None | Preserve shared frozen projection |

## 5. Installation policy

Before adding any package:
1. Inspect exact package license and release metadata.
2. Confirm React 19 / Next 16 compatibility.
3. Check peer dependencies and lockfile delta.
4. Inspect bundle impact and tree-shaking.
5. Review accessibility issues and keyboard semantics.
6. Run dependency and security audit.
7. Add one package at a time in a dedicated change.
8. Record reason, version, license, transitive additions and rollback path.

No external font/CDN, analytics or remotely loaded component scripts. Vendor required assets locally and retain license notices.

## 6. Visual reference research

Use live demonstrations and official documentation rather than screenshots alone:
- shadcn components and registry: https://ui.shadcn.com/docs/components and https://ui.shadcn.com/docs/directory
- Radix primitives: https://www.radix-ui.com/primitives
- Base UI examples: https://base-ui.com/react
- Motion examples: https://motion.dev/examples
- ECharts examples: https://echarts.apache.org/examples/en/index.html
- Recharts examples: https://recharts.org/en-US/examples
- OpenSeadragon examples: https://openseadragon.github.io/examples/

The creative benchmark should be publication-quality scientific/editorial design, not a clone of a generic admin template.

## 7. Final recommendation

Start with **existing CSS tokens + one headless primitive foundation + selective source-owned components**. Prototype Base UI against Radix for dialog, select and popover; select one. Use Motion only for transitions that benefit from interruption/gesture support. Keep existing Three.js scene optional. Use SVG/custom charts by default and add Recharts only where it materially improves readability. Defer OpenSeadragon and ECharts until a real data/scale requirement appears.

This strategy delivers a higher visual ceiling without creating a dependency-heavy rebuild.
