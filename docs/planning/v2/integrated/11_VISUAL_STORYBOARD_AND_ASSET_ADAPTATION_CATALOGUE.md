# OriginScope V2 — Visual Storyboard, Section Adaptation and Asset Catalogue

**Date:** 2026-12-19  
**Creative direction:** The Evidence Plate  
**Purpose:** convert research into a buildable, coherent public experience without importing a generic template.

## 1. The chosen visual grammar

The primary object is a single, clearly captioned image. The design borrows the discipline of a scientific plate and the emotional pacing of a premium editorial site, but it does not pretend to be a laboratory instrument or claim that a decorative overlay is a measurement.

### Materials and form

- Canvas: existing cool-neutral light-first theme.
- Image: large, locally hosted and properly licensed; clear caption and role.
- Marks: thin registration/crop boundaries only when tied to a real fixture coordinate or explicitly called illustrative.
- Labels: HTML text, never texture-baked.
- Evidence grouping: ruled lines and typographic hierarchy, not repeated cards.
- Depth: shallow separation of one source image into explanatory lenses.
- Accent: existing blue action, teal verified state and semantic caution/error/annotation colors.
- Texture: only subtle, local, license-cleared material if it supports the image plate; no random noise overlays or pseudo-scanlines.

## 2. Detailed section build specifications

| Section | Layout / content | Interaction and state | Implementation basis | Acceptance |
|---|---|---|---|---|
| Hero | 42% text / 58% image plate; eyebrow, one promise, Inspect CTA, Explore checks anchor; image caption | One zoom/toggle or selected-lens control; no forced intro | `page.tsx`, `image-study.tsx`, existing CSS | At 360px promise + CTA above fold; at 1440px image dominates without hiding text |
| Evidence perspectives | One shared image, four labelled lenses: file integrity, signed history, editable declarations, pixel context | User selects lens; text explains scope and limit | `evidence-perspectives.tsx`, `image-study.tsx` | Each lens is understandable and not mistaken for a live result |
| Examination sequence | Upload → examination → findings; one image per analysis | Click/tap reveals step detail | new small content component or current section refactor | Mirrors actual API lifecycle; no fake percentage |
| Evidence exhibit | One finding with observed / may mean / cannot establish | Select finding or region; keyboard equivalent | existing analysis/evidence components adapted as static product story | Exhibit has method, unit, source, alternative and limit |
| Evidence conflict | Supporting evidence beside contradictory/qualifying evidence | Select one side to reveal source/limit | custom semantic layout | Does not invent equal-strength evidence or a composite score |
| Case continuity | Case with two or more separately attached items, each with its own analysis history | Timeline/list selection | case manager vocabulary and clearly synthetic fixture | No implied batch analysis; labels say “example case” |
| Report preview | RESULT / EVIDENCE IN FAVOUR / EVIDENCE AGAINST | Anchor links or section navigation | report reader v10 fixture only | Same hierarchy as production report; mock data labelled |
| Trust | Privacy, original preservation, signed-history caveats, model status | Expand methodology definitions | guide links and source citations | Claims trace to actual implementation/policy |
| Closing CTA/footer | One action, guide, privacy, methods and status links | Standard links | existing navigation/footer | No unsupported customer or certification claims |

## 3. Component adaptation catalogue

### Adapt from existing code first
- `ImageStudy`: retain as hero foundation; replace generic decorative planes with a precise, captioned Evidence Plate.
- `EvidencePerspectives`: retain selectable perspective pattern; ensure labels are tied to actual product questions.
- `HeroArtwork` / `optical-scene`: recompose or remove lens-ring artwork; keep lazy-load/fallback/lifecycle patterns.
- `LandingMotion`: retain explicit reduced-motion gate and user control.
- `AnalysisView`, `EvidenceChannels`, `CorrespondenceView`, `JpegGridView`: reuse real evidence visual language; do not create separate fake landing-page charts.
- `ReportViewer` and `ReportChart`: use a real v10 fixture in marketing preview, clearly labelled.
- `CaseManager`: reuse actual case vocabulary and state; never invent fake customer data.

### Optional copy-source patterns
- shadcn/ui: selected accessible primitives only, after source review and no global Tailwind conversion.
- React Bits / Aceternity / Magic UI / 21st.dev: inspect exact component source; only copy if it is visually and semantically appropriate, accessible and license-cleared.
- Motion for React: only for interruptible shared layout/gesture states not adequately handled by CSS.
- No marketplace template, template hero, prebuilt dashboard or complete section bundle is approved for direct reuse.

## 4. Storyboard timing

| State | Trigger | Duration | Easing | Motion | Reversal / fallback |
|---|---|---:|---|---|---|
| Poster to crisp image | poster decode / first paint | 450–650ms | ease-out | opacity + small clip reveal | immediate static image |
| Layer separation | section enters viewport | 500–700ms | emphasized ease-out | 8–16px depth separation | reduced-motion: static layers |
| Lens selection | click/tap/keyboard | 180–260ms | standard | selected plane moves 4–8px forward, labels update | direct state swap |
| Finding reveal | explicit selection | 220–320ms | standard | image crop and text panel align | static side-by-side |
| Evidence comparison | section enters / user selects | 280–420ms | ease-in-out | split view aligns two exhibits | linear stack |
| Report transition | CTA click | 300–450ms | ease-out | image becomes report exhibit | normal anchor |
| CTA feedback | focus/press | 100–160ms | standard | subtle border/arrow shift | static focus ring |

Do not animate data values, score bars, evidence strength or report conclusion.

## 5. Responsive behavior

- **360/390:** no WebGL; flat image plate; one lens selection control; single column; CTA visible immediately.
- **768:** no pinned scroll story; image then lens list; report preview stacked.
- **1024:** restrained image/text split; 3D only if measured GPU budget passes.
- **1440:** full image plate and shallow optional 3D.
- **1920:** constrain text and image plate width; preserve editorial whitespace.
- Touch devices never depend on hover; pointer tilt is disabled for touch.
- Zoom is a labelled button and respects the fact that sanitized preview resolution may not expose original pixels.

## 6. Asset procurement ledger template

No production asset is selected by this plan. For each later asset record:
- exact source page and asset ID;
- creator/author;
- license name and version;
- attribution obligations;
- commercial use/redistribution permission;
- downloaded filename, format, pixel dimensions and byte size;
- local asset path and SHA-256;
- transformation/compression performed;
- role in product story;
- whether image is AI-generated, camera-origin or purely illustrative;
- approval owner and date.

Potential sources:
- Poly Haven CC0 assets: https://polyhaven.com/license
- ambientCG CC0 1.0: https://docs.ambientcg.com/license/
- commissioned original specimen/forensic plate: preferred for distinctive hero art.
- real comparison images: only from a separately governed, licensed and matched reference corpus.

## 7. Asset and performance budget

Measure baseline first. Do not set a budget by guessing current route cost. Hard constraints:
- static poster and primary CTA render before 3D chunk;
- 3D chunk is a separate lazy chunk and never part of critical initial JS;
- no remote image/model/font requests;
- no unbounded texture resolution; use compressed local textures and KTX2 only if the asset pipeline supports it;
- reserve image/canvas dimensions to prevent CLS;
- render only while visible; pause on hidden tab; dispose all GPU resources;
- test low-power, no-WebGL and context-loss behavior;
- target Core Web Vitals “good” thresholds at p75: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1, measured on a documented mobile profile. Report sample size and test environment.

## 8. License and reuse gates

- Poly Haven: current public license page says all HDRIs/textures/models are CC0, including commercial use and redistribution; still preserve source metadata.
- ambientCG: current license page says all assets are CC0 1.0 and commercial use is allowed without required attribution; preserve source metadata.
- shadcn/ui: repository states MIT. Community registry content still needs per-component review.
- Motion for React: repository states MIT; premium Motion+ services/APIs are separately licensed. Do not confuse MIT core with paid services.
- React Three Fiber: MIT; current docs state v9 pairs with React 19, but migration is still unnecessary for this scene.
- GSAP: verify current commercial/standard license terms for the exact usage before any adoption; this plan rejects it anyway.
- Framer marketplace templates/components: licenses vary (limited/single-use); do not copy their source into a commercial product without rights review.
- 21st.dev and community registries: individual components may have distinct licenses/terms. No assumption of blanket commercial permission.

## 9. Creative QA checklist

- [ ] Image is the protagonist; no unrelated 3D ornament.
- [ ] Every annotation corresponds to a real value or is explicitly illustrative.
- [ ] No fake result, fake metric, logo strip, testimonial or accuracy claim.
- [ ] Headline and CTA visible immediately on mobile.
- [ ] Story has a clear beginning, explanation, evidence, limitations and action.
- [ ] Motion has purpose and can be interrupted.
- [ ] Reduced motion is complete, not merely slower.
- [ ] No scroll hijack or forced pinned sequence.
- [ ] WebGL failure leaves a complete page.
- [ ] Asset ledger and license snapshot complete.
- [ ] Visual review performed at all six widths.



## 10. Final visual validation gate

No high-fidelity runtime prototype, approved screenshot set or hands-on OriginScope visual test is present in this planning PR. All proposed visual outcomes remain **DOCUMENTED / PROPOSED**, not demonstrated.

Before implementation of the full landing animation system, the creative owner must provide:
- 1440px desktop hero;
- 390px mobile hero;
- 320px narrow mobile hero;
- one functional Evidence Plate lens state;
- one image → evidence exhibit → report transition;
- exact static/reduced-motion/no-WebGL equivalent;
- one workspace/report visual showing continuity with the landing identity.

The prototype review must record feedback from creative direction, HCI, forensic science and accessibility/performance. Approval is based on the actual rendered prototype, not on generated inspiration images, reference websites or prose descriptions.

Acceptance: clear hierarchy at first paint, image as protagonist, no false measurements, accessible keyboard/touch state changes, no scroll hijack, complete reduced-motion fallback, no horizontal overflow at 320px and no WebGL dependency for essential content.
