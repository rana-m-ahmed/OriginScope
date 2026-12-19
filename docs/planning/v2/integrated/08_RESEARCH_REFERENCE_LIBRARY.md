# OriginScope V2 — Research Reference Library

**Research/verification date:** 2026-12-19. Primary sources were prioritized. “Inspected” means the official documentation/repository page was opened or its current content was available in search results; it does not mean a full user journey was exhaustively usability-tested.

## A. Product and visual references

| Reference | URL | Inspect / transferable principle | OriginScope decision |
|---|---|---|---|
| Apple Human Interface Guidelines — Spatial Design | https://developer.apple.com/design/human-interface-guidelines/spatial-design | Spatial depth should communicate hierarchy and interaction, not exist as ornament | ADAPT the idea of meaningful depth; do not copy platform-specific UI |
| Linear | https://linear.app/ | Strong hierarchy, keyboard-aware product navigation, compact work surfaces | ADAPT interaction discipline, not dark visual skin |
| Stripe | https://stripe.com/ | Editorial typography, clear product narrative and restrained motion | ADAPT section rhythm and explanatory clarity |
| Adobe Content Credentials | https://contentcredentials.org/ | Provenance is a chain of claims/credentials, not a universal truth badge | ADAPT careful provenance explanation; preserve validity/trust distinction |
| C2PA specification | https://c2pa.org/specifications/specifications/ | Technical source for signed provenance semantics | ADOPT as domain authority, not visual authority |
| ExifTool | https://exiftool.org/ | Technical metadata vocabulary and limits | ADAPT field-level transparency; never expose sensitive metadata indiscriminately |
| OpenTimelineIO | https://opentimeline.io/ | Timeline model makes revisions and sequence relationships explicit | ADAPT chronology as a case history pattern, not dependency |
| OpenSeadragon | https://openseadragon.github.io/ | High-resolution image navigation for tiled assets | DEFER until image scale justifies tiled viewer |
| GitHub code review | https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests | Inline comments anchored to an artifact and revision | ADAPT anchored reviewer annotations, clearly human-authored |
| Are.na | https://www.are.na/ | Curated collections and references can be organized with editorial restraint | ADAPT visual grouping only; not its collaboration model |

These are comparative references, not claims that their products share OriginScope's security or forensic semantics. Product references should be revisited in a live visual review during implementation.

## B. Components and interaction references

| Reference | URL | What it offers | Decision |
|---|---|---|---|
| shadcn/ui | https://ui.shadcn.com/docs | Source-owned components and community registries; registry source must be reviewed | ADAPT selected source patterns; no wholesale scaffold |
| Base UI | https://base-ui.com/ | Headless React primitives | PROTOTYPE only if a real widget gap exists |
| Radix UI | https://www.radix-ui.com/primitives | Headless primitives and behavior | RETAIN only if already used in execution branch; don't add alongside Base |
| React Aria Components | https://react-spectrum.adobe.com/react-aria/components.html | Accessibility-first components and interaction behavior | PROTOTYPE for complex composites if custom implementation fails |
| Motion for React | https://motion.dev/docs/react | Declarative React animation/gestures | PROTOTYPE for interruptible layout transitions |
| React Bits | https://www.reactbits.dev/ | Copy-ready animated React components | ADAPT at most a few components after exact license/dependency audit |
| GSAP ScrollTrigger | https://gsap.com/docs/v3/Plugins/ScrollTrigger/ | Scroll-linked choreography and pinning | DEFER; avoid competing animation runtime |
| Lucide | https://lucide.dev/ | Consistent open-source icon family | RETAIN current icon approach; use only where semantic |
| Playwright | https://playwright.dev/docs/test-snapshots | Deterministic screenshot comparison workflow | ADOPT for visual regression with stable environment |

## C. Motion, 3D and engineering sources

| Source | URL | Verified guidance | Application |
|---|---|---|---|
| Motion accessibility | https://motion.dev/docs/react-accessibility | Respect reduced-motion; disable parallax/autoplay and replace large movement with opacity | Required for any Motion use |
| Motion useReducedMotion | https://motion.dev/docs/react-use-reduced-motion | Hook reflects system preference and can adapt behavior | Optional implementation helper |
| Three.js WebGLRenderer | https://threejs.org/docs/pages/WebGLRenderer.html | Renderer has dispose and context-loss APIs | Explicit lifecycle cleanup |
| Three.js disposal guide | https://threejs.org/manual/en/how-to-dispose-of-objects.html | Geometries/materials/textures require explicit disposal; ImageBitmap close; inspect renderer.info | Required scene cleanup |
| Next.js lazy loading | https://nextjs.org/docs/app/guides/lazy-loading | Dynamic imports defer client components/libraries | 3D must not block initial render |
| Next.js App Router | https://nextjs.org/docs/app | Server/Client Components and Suspense are part of App Router architecture | Keep server boundaries; client only where interaction needs it |
| Playwright visual testing | https://playwright.dev/docs/test-snapshots | Screenshot comparisons need stable browser/OS/hardware baselines | Run visual tests in pinned CI/runtime |
| WCAG 2.2 | https://www.w3.org/TR/WCAG22/ | AA target size minimum 24 CSS px with defined exceptions; dragging alternatives and focus requirements | Keyboard/single-pointer alternatives and target sizing |
| Core Web Vitals | https://web.dev/articles/vitals | LCP, INP, CLS measure loading, interaction and layout stability | Measure before/after and set budgets from baseline |

## D. Current stack findings

- `apps/web/package.json` on main lists Next.js 16.4.6, React 19.3.1, Three.js 0.187.0, local Instrument fonts and Playwright/axe dev tools.
- The current frontend does not list shadcn/ui, Radix, Base UI, React Aria, Motion or GSAP as dependencies.
- `AGENTS.md` requires one ordered stylesheet and token usage; report tokens are frozen.
- The current landing page already uses LandingMotion, ImageStudy, EvidencePerspectives and ContinuePanel.
- `optical-scene.ts` and `hero-artwork.tsx` are in the main tree; inspect exact contents before editing.

## E. Current shadcn and React Bits caveats

The shadcn documentation search results show Base UI as the default for new projects from July 2026, while Radix remains supported and existing projects are explicitly not expected to migrate. This supports the decision not to migrate OriginScope merely to follow a default.

The shadcn registry directory warns that community registries are third-party and source should be reviewed before installation. React Bits' current site describes a free MIT + Commons Clause license and a separate Pro license; confirm the exact component's license before commercial use. Do not copy a license conclusion from a README snapshot without checking the actual repository LICENSE and the chosen component's terms.

## F. Research gaps

This planning pass did not perform a full hands-on audit of every product reference, every component candidate, every component license or all live interactions. Before adopting any reference, capture screenshots/notes, verify current source/license and record the exact component/interaction. References are inspiration and evidence sources, not pre-approved dependencies.
