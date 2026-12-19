# OriginScope V2 — The Evidence Plate
## Canonical Landing Art Direction, Motion and Visual Validation

**Status:** Canonical creative direction, superseding the first-pass concept labels and palette.  
**Application identity:** Optical Editorial Lab.  
**Source baseline reviewed:** `main` at `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Scope:** Planning specification only; no production UI was modified.

## 1. Creative thesis

**The image is the protagonist.** OriginScope should feel like a serious image-evidence instrument with the clarity of a well-designed scientific publication and the pacing of a premium editorial experience.

The page should reveal, in sequence:

1. The image being examined.
2. The different questions that can be asked of the same file.
3. The difference between an observation and its interpretation.
4. How evidence may support, qualify or challenge an interpretation.
5. How an investigation is preserved and communicated.
6. What the product cannot establish.

The Evidence Plate is not a literal laboratory set. Its marks, crops, labels and transitions must explain a real relationship or be explicitly labelled illustrative.

## 2. Source-grounded composition

The current source has a layered image-study hero (`ImageStudy`) and a separate Three.js optical scene in the evidence-perspectives area. The optical scene is not the current hero. The first implementation task is to inspect and recompose these actual components, not replace them with a newly imagined hero.

### Desktop hero — 1440px

- Quiet, compact navigation; one primary action.
- Editorial text column: concise promise, one explanatory paragraph, primary “Inspect an image” action and secondary “Explore the checks” anchor.
- Image plate occupies the visual majority without pushing the promise or CTA below the first meaningful viewport.
- One captioned specimen image; visible source/illustration status.
- Registration marks are sparse and tied to the composition, not fake coordinates or invented measurements.
- No carousel, logo strip, testimonial, false accuracy claim or decorative dashboard.

### Mobile hero — 390px and 320px

- Art-direct as a separate composition, not a compressed desktop split.
- Promise and primary CTA appear before any extended animation.
- Image plate becomes a static or tap-controlled crop sequence.
- No WebGL dependency, hover interaction, pinned scroll narrative or horizontal overflow.
- Captions and controls remain readable at 320px and 200% zoom.

## 3. Narrative chapters

| Chapter | User takeaway | Visual composition | Interaction | Exit transition |
|---|---|---|---|---|
| 1. The image | OriginScope examines image evidence, not just a model score | One dominant Evidence Plate with caption | Inspect CTA; optional labelled lens toggle | Image framing carries into next chapter |
| 2. Different questions | One file contains distinct evidence channels | Same image shown through file, signed-history, metadata and pixel perspectives | User selects a perspective; keyboard equivalent | Selected lens becomes a finding/exhibit |
| 3. Examination | Methods produce observations with scope and limits | One realistic, labelled product demonstration | Reveal observation / may mean / cannot establish | Exhibit becomes report structure |
| 4. Evidence relationship | Evidence can support, contradict, qualify or remain contextual | Two or three editorial evidence exhibits, not generic cards | Select exhibit to reveal provenance and limitation | Exhibits align into report spread |
| 5. Case continuity | A case organizes multiple images and separate analyses | Synthetic case timeline with individually labelled evidence items | Select an item/revision | Timeline resolves into report |
| 6. The report | A result is not the same as proof | Three-section report preview | Navigate RESULT / FAVOUR / AGAINST | Report becomes closing CTA |
| 7. Trust and boundaries | Privacy and limitations are part of the product | Quiet typographic section with concise method definitions | Expand terms without hiding essential content | Direct path to inspect |
| 8. Closing | Start an examination with realistic expectations | Image plate returns, one clear CTA | Inspect image | Footer |

Remove a chapter if it cannot be tied to a real capability or a clearly labelled conceptual explanation.

## 4. Image and exhibit art direction

- Prefer an original commissioned or carefully licensed image with a documented source.
- The existing Atlas moth artwork may be used only as an explicitly labelled AI-generated illustration, never as forensic evidence or a detector output.
- Use image crops only when their source coordinates and transformations are known.
- Do not invent bounding boxes, heatmaps, scanlines, pixel anomalies or camera metadata.
- Every exhibit must distinguish “What we observed”, “What it may mean”, “What else could explain it” and “What it cannot tell us”.
- Keep technical labels in HTML, not baked into textures.
- The image is not modified in place; any display preview must be described as a sanitized preview, not the original analysis pixels.

## 5. Motion choreography

| Moment | Trigger | Duration | Motion | Fallback |
|---|---|---:|---|---|
| Image resolves | After poster/image decode | 350–550ms | Opacity and restrained clip reveal | Immediate static image |
| Plate depth | Once, after hero is visible | 400–650ms | 8–16px shallow separation | Flat composition |
| Lens selection | Explicit click/tap/keyboard | 180–260ms | Selected layer shifts 4–8px; label and copy update | Immediate state swap |
| Exhibit reveal | Explicit selection or viewport entry | 200–320ms | Small opacity/position change | Static visible exhibit |
| Report transition | Explicit CTA | 250–400ms | Shared image framing aligns to report exhibit | Normal anchor/navigation |
| CTA feedback | Focus/press | 100–160ms | Border/arrow feedback | Visible focus ring |

Rules:

- Motion must serve orientation, continuity, reveal, comparison or feedback.
- Every motion is interruptible.
- Native scrolling remains in control; no scroll hijack or forced pinning.
- Do not animate scores, evidence weights, measurements or verdict values.
- No continuous movement behind body text.
- Respect `prefers-reduced-motion`; provide a complete static experience.
- CSS/SVG is the default. Existing Three.js is optional and limited to one image-plane sequence after profiling.
- Motion for React is a conditional option only if a specific transition cannot be implemented cleanly with existing CSS/WAAPI.
- Do not add GSAP, Lenis or React Three Fiber as default dependencies.

## 6. Responsive, device and accessibility behavior

| Width/device | Required behavior |
|---|---|
| 320px | Single column, CTA visible, no horizontal overflow, no WebGL |
| 390px | Static plate with one tap interaction; concise caption |
| 768px | Image and explanatory copy stack; no pinned scroll story |
| 1024px | Restrained split layout; image retains dominance |
| 1440px | Full editorial composition; optional shallow desktop depth |
| 1920px | Constrained reading width; image and text do not stretch excessively |

Touch users must not depend on hover. All lens selection has keyboard and screen-reader equivalents. Decorative layers are hidden from assistive technology; meaningful image alternatives and captions remain available. Focus never disappears during transitions.

## 7. Performance and failure policy

- Static poster and primary CTA render before any 3D chunk.
- WebGL is dynamically imported and never required for page comprehension.
- No remote fonts, remote model runtime or hotlinked production image.
- Detect WebGL availability and context loss; dispose renderer, geometry, materials, textures and ImageBitmap resources.
- Pause when the page is hidden or the scene is outside the viewport.
- Cap pixel ratio and texture dimensions based on measurement.
- Reserve image/canvas dimensions to prevent CLS.
- Test low-power devices and no-WebGL behavior.
- Target field Core Web Vitals at p75: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1. Lab measurements must be reported separately with device, browser, network and sample conditions.

## 8. High-fidelity prototype gate — mandatory before full implementation

No high-fidelity runtime prototype or actual responsive screenshots are present in the current planning PR. This direction remains a specification, not a visually validated result.

Before committing to the full landing motion system, create a planning/review prototype or isolated non-production visual board showing:

1. Desktop hero at 1440px.
2. Mobile hero at 390px.
3. Narrow mobile at 320px.
4. One Evidence Plate lens interaction.
5. One image → evidence exhibit → report transition.
6. Static/reduced-motion/no-WebGL equivalent.
7. Workspace/report composition showing visual continuity.

Review the prototype from four independent perspectives: creative director, product designer, forensic researcher and accessibility/performance reviewer. Record accepted/rejected changes. Do not treat a prose plan, generated reference image or library demo as prototype validation.

## 9. Decision history — superseded

The first-pass label “The Image Under Examination” and warm-paper/deep-green/copper art direction are superseded. The current direction is **The Evidence Plate within Optical Editorial Lab**. The first-pass direction may be retained as historical context only; it must not be implemented as an alternate theme.
