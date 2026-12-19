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



---

## Second-pass live reference and component research — 2026-12-19

### Research method and limitation

Public pages and official documentation were opened through web retrieval on 2026-12-19. This is source inspection, not a full human browser session: some sites expose text/metadata but not their animations, some demos are blocked, and no screenshots were captured in this environment. Where a motion behavior is described by the site's own case study or documentation, it is recorded as a documented behavior—not claimed as independently measured frame-by-frame playback.

### Website references (15 live pages opened; one additional discovery only)

| Reference | Exact URL | Inspected signal / transferable lesson | Adapt / avoid |
|---|---|---|---|
| Stripe | https://stripe.com/ | Product taxonomy and disciplined navigation; strong product hierarchy | Adapt clear information architecture; do not copy numerical proof or gradients |
| Linear | https://linear.app/ | Product story organized as Intake → Plan → Build → Review; concise embedded product visuals | Adapt coherent workflow narrative and restrained hierarchy; avoid dark-theme cloning |
| Apple iPhone | https://www.apple.com/iphone/ | Image-led product storytelling and carefully staged product sections; URL redirected from model-specific route | Adapt image scale and section pacing; no unverified claim about a specific animation |
| C2PA | https://c2pa.org/ | Primary source for content provenance and transparency; clearly states standard purpose | Use for correct terminology, not as a “verified truth” badge |
| NASA Science | https://science.nasa.gov/ | Scientific editorial hierarchy with imagery, mission context and readable research summaries | Adapt measured captions and scale; avoid institutional clutter |
| Vercel | https://vercel.com/ | Clear product categories and developer-facing route hierarchy | Adapt concise technical product architecture; avoid generic dark SaaS look |
| Figma | https://www.figma.com/ | Design/prototype/development handoff and interaction affordances | Adapt interactive demo and responsive proof; avoid AI positioning |
| Cloudflare | https://www.cloudflare.com/ | Large product taxonomy and clear category navigation | Adapt information scent and grouping; avoid megamenu overload |
| Sentry | https://sentry.io/welcome/ | Trace waterfall relates failing request, span, error, logs and replay | Adapt linked evidence context and source-to-observation traceability |
| Datadog | https://www.datadoghq.com/ | Integrated platform framed by capability groups | Adapt capability grouping; avoid metric-heavy homepage |
| Notion | https://www.notion.com/product | Product tour, use-case grouping and plain-language value proposition | Adapt task-oriented examples; avoid broad AI claims |
| Awwwards | https://www.awwwards.com/ | Award, scrolling, typography and UI design categories for discovery | Use as discovery index, not a quality guarantee |
| SiteInspire | https://www.siteinspire.com/ | Searchable categories for typographic, art-directed, grid and interactive sites | Use for reference discovery; do not assume every listed design is usable |
| Hankatt — The Art of Noticing | https://hankatt.com/en/projects/the-art-of-noticing | Case study emphasizes image-led gallery, large media handling and uninterrupted browsing | Adapt image-first pacing and media performance; do not copy portfolio layout |
| Phenomenon Studio — award-winning experiences | https://phenomenonstudio.com/article/awwwards-winning-digital-experiences-by-phenomenon/ | Case study documents emotional immersion before specifications and scroll-triggered spatial transitions | Adapt narrative timing selectively; avoid long pinned sections and dark glow |
| Format-3 / Pendragon Cycle | https://format-3.co/curiosity/celebrating-our-award-winning-work-for-pendragon-cycle | Case study describes cinematic world-building and editorial craft | Adapt coherent story arc; do not reproduce fantasy spectacle for a forensic tool |

### Five documented interaction/motion patterns studied

1. **Linear workflow narrative:** homepage content presents Intake, Plan, Build and Review as a connected product lifecycle. Adapt the principle: landing sections should form one understandable investigation journey rather than unrelated feature cards. Source: https://linear.app/.
2. **Figma prototype transitions:** Figma's official prototyping page documents click, hover, scroll, Smart Animate, variables/conditional logic and responsive prototype preview. Adapt a small user-controlled lens switch and one image-to-report transition; do not make the whole page a prototype playground. Source: https://www.figma.com/prototyping/.
3. **Sentry trace waterfall:** the public page's image description ties a failing request to span, TypeError, related log and session replay. Adapt the evidence-to-source relationship: a user selecting a finding should reveal its method, output, references and related image region. Source: https://sentry.io/welcome/.
4. **GSAP ScrollTrigger scrub/pin:** official docs describe viewport-linked play/pause/reverse and scrubbed progress. Study only; reject pin/scrub for OriginScope's primary narrative because native scroll and user control are more important than a forced cinematic sequence. Source: https://gsap.com/docs/v3/Plugins/ScrollTrigger/.
5. **Phenomenon Osiris VR scroll narrative:** the agency case study says scroll events trigger spatial narrative transitions. Adapt only one short image-plane chapter transition; reject page-long scroll-controlled camera travel. Source: https://phenomenonstudio.com/article/awwwards-winning-digital-experiences-by-phenomenon/.
6. **Framer Motionset (documented template behavior):** card forms gather into a ring then settle into a wall; reduced motion and a pre-script hero fallback are described. Study as a choreography example only; do not copy flying-card visual or use its limited template license as a source asset. Source: https://www.framer.com/marketplace/templates/motionset/.

These are six source-documented patterns, not six hands-on interaction tests. A real prototype must still be tested in a browser.

### Component and section catalogue

| Candidate | Exact URL | Use | License / risk | Decision |
|---|---|---|---|---|
| shadcn/ui | https://ui.shadcn.com/docs | Source-owned patterns for dialog, command, forms | Main project MIT; copied source and community registry items still require individual review; Tailwind/helper assumptions | Study selectively |
| Base UI | https://base-ui.com/ | Headless dialog, popover, menu, select and combobox | Verify exact package release/license and React 19 compatibility at adoption | Spike only if current controls fail |
| Aceternity UI | https://ui.aceternity.com/ | Landing blocks and interactions inspiration | Inspect each component's source, dependencies, license and keyboard behavior | Study only |
| React Bits | https://www.reactbits.dev/ | Animated image/typography components | Source-owning workflow is attractive; exact component license and accessibility must be checked, do not assume global terms | Study/copy only after audit |
| Magic UI | https://magicui.design/ | Small motion patterns and landing blocks | React/Tailwind/Motion stack; current app is plain CSS; check each component and Pro terms | Reject as a wholesale dependency |
| 21st.dev | https://21st.dev/ | Discovery and prompt/source snippets | Marketplace content varies; individual source/license/security audit required | Discovery only |
| Motion for React | https://motion.dev/docs/react | Interruptible layout/gesture transitions | MIT; adds runtime and client code | Conditional spike only |
| GSAP ScrollTrigger | https://gsap.com/docs/v3/Plugins/ScrollTrigger/ | Scroll-linked timeline | Strong tool but overlaps motion and may introduce scroll lock; license terms must be checked for exact use | Reject for initial implementation |
| Theatre.js | https://www.theatrejs.com/ | Keyframe authoring for cinematic scenes | MIT; extra authoring/runtime surface | Defer |
| React Three Fiber | https://r3f.docs.pmnd.rs/ | Declarative scene graph | R3F v9 pairs with React 19; MIT; existing imperative scene already works | Defer migration |
| Lenis | https://lenis.dev/ | Smooth-scroll wrapper | MIT; nested scroll, touch and iframe caveats | Reject; keep native scroll |
| Framer Motionset | https://www.framer.com/marketplace/templates/motionset/ | Reference for scroll choreography and reduced-motion fallback | Marketplace template license is limited; not approved for source reuse | Study only |
| Framer WebGL Orb Hero | https://www.framer.com/marketplace/components/webgl-orb-hero/ | Responsive WebGL hero with fallback and reduced motion described | Limited license; orb metaphor is wrong for product | Reject as asset/template |
| ORDOO | https://www.framer.com/marketplace/templates/ordoo/ | Monochrome 3D halftone sculpture and scroll morph | Single-use marketplace license; fake metrics and particle sculpture are poor fit | Reject |
| Parvella | https://www.framer.com/marketplace/templates/parvella/ | Dot-to-statue morphing and reduced-motion description | Single-use, monolithic code component and placeholder content | Reject |

### Asset source and license decisions

- **Poly Haven** — https://polyhaven.com/license: asset catalogue states HDRIs, textures and models are CC0; commercial use and redistribution permitted without attribution. Still record exact asset ID and source snapshot.
- **ambientCG** — https://docs.ambientcg.com/license/: assets are CC0 1.0; commercial use permitted, attribution not required. Record exact asset ID and local checksum.
- These are acceptable for background material tests or neutral environment maps, not as a substitute for bespoke forensic imagery. Prefer locally hosted compressed assets.
- No production asset is approved yet. No specific asset ID has been selected; this remains an asset procurement task in implementation.

### Final research synthesis

- Best visual inspiration: Hankatt image-led media handling + NASA scientific editorial clarity + Stripe/Linear information hierarchy.
- Best product information architecture: Linear's workflow narrative and Sentry's linked trace context.
- Best interactive demo principles: Figma's user-triggered prototype transitions and responsive preview.
- Best motion technique: a single CSS/SVG image-plane reveal; optional existing Three.js depth after poster load.
- Best component strategy: current custom CSS plus selected native semantic controls; no new dependency initially.
- Best asset policy: commissioned/local source image first; Poly Haven/ambientCG CC0 only for secondary environment material.
- Reject: generic orb/particle hero, card-swarm template, forced scroll smoothing, marketplace-wide template adoption, fabricated reference sample grids and decorative heatmaps.



### Research coverage correction

Fifteen live reference pages were successfully opened and inspected for structure/content: Stripe, Linear, Apple iPhone, C2PA, NASA Science, Vercel, Figma, Cloudflare, Sentry, Datadog, Notion, Awwwards, SiteInspire, Hankatt and Phenomenon Studio. The Format-3/Pendragon case study was surfaced in search but its page could not be opened; it is an additional discovery, not counted among the fifteen. The six motion/interaction patterns above are source-documented observations, not hands-on interaction tests. A live prototype review remains required.



### Interaction-research source correction

The six source-documented patterns counted as inspected are Linear's product lifecycle narrative; Figma's official prototype flow, click/hover/tap triggers, animations, overlays and scroll overflow documentation (https://help.figma.com/hc/en-us/articles/360040314193-Guide-to-prototyping-in-Figma); Sentry's trace/span/error/log/session-replay relationship; GSAP ScrollTrigger's documented scrub/pin behavior; Phenomenon Studio's Osiris VR scroll-triggered spatial story; and Hankatt's image-led gallery/media-loading case study. The Figma help page was opened directly and confirms the interaction model.

Framer Motionset and other Framer Marketplace pages could not be opened in this research session. They remain discovery-only candidates and are **not counted** as inspected interaction patterns. Their exact behavior and license have not been verified; do not copy or implement them without a fresh review.
