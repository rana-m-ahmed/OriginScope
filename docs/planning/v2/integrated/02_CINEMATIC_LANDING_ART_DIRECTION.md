# OriginScope V2 — Cinematic Landing Art Direction, Motion and 3D

**Baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Creative decision:** The Image Under Examination.  
**Audience:** curious non-specialists, investigators and technical reviewers.

## 1. Three concepts considered

### A. The Image Under Examination — SELECT
An image becomes a spatial object under controlled examination. A shallow stack of image planes and fine registration geometry reveals that different methods inspect different aspects of the same file. The camera does not fly through a fantasy world; it performs a measured, deliberate move from whole image to inspectable detail.

- Hero: oversized image plane, cropped boldly, with restrained edge registration and a thin copper scan boundary.
- Motion: image resolves from soft focus to sharp; one plane separates into three labelled evidence lenses (file/history, metadata, pixels); each returns to the same source image.
- 3D: meaningful shallow depth only, no floating objects.
- Typography: editorial serif headline paired with precise sans-serif explanatory copy.
- Distinctiveness: the image itself is the protagonist and the interaction explains the product.

### B. From Image to Evidence — REJECT AS PRIMARY
Strong educational narrative but risks looking like a generic process animation with icons and numbered steps. Retain its clear explanatory sequencing for the product-demo chapter.

### C. The Evidence Archive — ADAPT
The archive metaphor supports cases and provenance, but as a hero it can become a static institutional catalogue. Adapt its archival labels, indexing, paper/ink language and careful chronology to the workspace and report.

## 2. Hero composition

At desktop:
- Header is quiet and narrow; logo at left, navigation/actions at right.
- Left 42%: eyebrow “IMAGE EVIDENCE WORKBENCH”; headline “Image forensics.” with one editorial word treatment; short promise in two lines; primary CTA “Inspect an image”; secondary anchor “Explore the checks”.
- Right 58%: a large image plane with a single clearly labelled demonstration sample, deliberate crop and subtle depth. Fine measurement marks sit at the image perimeter, not over every pixel.
- Below: three compact factual trust statements (originals not modified; channels shown separately; findings state limits) only if still true on current main.

At mobile, remove the 3D camera move. Render a static, art-directed image study with one meaningful tap interaction and CTA immediately visible. Never hide the product promise below a full-screen animation.

## 3. Scroll narrative

| Chapter | Takeaway | Visual and interaction | Transition |
|---|---|---|---|
| 1. Hero | OriginScope examines image evidence, not just a model score | Signature image-plane reveal and CTA | Image plane aligns to next section |
| 2. One image, different questions | No single signal establishes origin | Three evidence lenses around same sample | Lenses return to one image |
| 3. Examination demo | Methods produce distinct observations and limits | User selects a labelled lens; demo shows fixture values only | Selection becomes evidence ledger |
| 4. Read the evidence | Findings can support, qualify or conflict | Large exhibit + observation/meaning/limitation | Exhibit folds into report layout |
| 5. Keep the work | Case context preserves related work | Case timeline with sample fixture clearly labelled | Timeline resolves into reader |
| 6. Communicate clearly | Reports separate result and evidence | Three-part report spread | Spread closes into final CTA |
| 7. Trust and boundaries | Limits and privacy are part of the product | Calm, text-led trust section | No dramatic transition |

Delete any chapter that cannot be tied to an implemented capability. No fake metrics, customer logos, testimonials, usage counters or claims of certification.

## 4. Motion choreography

| Moment | Trigger | Duration/easing | Start → end | Reduced motion / fallback |
|---|---|---|---|---|
| Hero reveal | First meaningful paint after image decode | 700–1000ms, ease-out | Image opacity/blur and clip inset → crisp full frame | Immediate crisp static frame |
| Depth settle | Hero enters viewport | 900–1400ms, gentle cubic | 3 shallow planes offset 8–18px → aligned composition | No parallax |
| Evidence lens | User clicks/taps a lens | 240–360ms, ease-in-out | Current lens dims; selected labelled layer comes forward | Immediate state swap |
| Scroll chapter | Section intersection, not continuous scroll lock | 350–600ms | Text and exhibit enter with opacity + 8px translation | Opacity only or immediate |
| Image-to-report | CTA or explicit demo action | 450–650ms | Same fixture image becomes report exhibit | Ordinary anchor/navigation |
| CTA feedback | Pointer/keyboard activation | 120–180ms | Button surface/arrow shift ≤2px | No movement needed |

Avoid scroll-jacking, forced pinned sequences on mobile, long intros, cursor-following effects and continuous movement behind text. Every motion can be interrupted by navigation or user input. Do not animate charts or numerical measurements in ways that imply the data is changing.

## 5. 3D implementation decision

Main already has Three.js 0.187.0 and a custom scene entry `optical-scene.ts` plus `hero-artwork.tsx`. Extend only after inspecting those exact components in the execution branch. Do not add React Three Fiber unless the existing imperative scene is materially unmaintainable; do not add GSAP alongside Motion unless a measured scroll choreography cannot be delivered by CSS/WAAPI/Motion.

Preferred stack:
1. CSS/SVG for registration marks, labels, masks and most transitions.
2. Existing direct Three.js scene for the hero image planes only, dynamically loaded after first paint/idle and after user preference/device checks.
3. Existing `LandingMotion` or CSS for simple reveal; Motion for React is a conditional candidate for interruptible shared transitions, not an automatic dependency.
4. Static poster image as the canonical no-WebGL, low-power, reduced-motion and context-loss fallback.

Scene specification:
- Orthographic camera; shallow image planes with low depth separation.
- One physically plausible soft key light and restrained ambient fill; no bloom/glow by default.
- Text and labels remain HTML for crispness, semantics and accessibility.
- Image texture is a local, licensed asset; no remote fetch.
- Render only while visible and only when motion preference permits.
- Cap pixel ratio (initial target 1.5, tune by measurement); pause on document hidden; stop animation loop when out of view.
- Dispose renderer, geometry, material and textures; close ImageBitmap when applicable. Track `renderer.info` during QA.
- Handle WebGL context lost/restored; if restoration fails, swap to poster.
- Dynamic import and loading placeholder; do not block LCP on 3D.
- No 3D on small screens unless profiling proves it is safe and valuable.

## 6. Art direction system

- Canvas: existing warm paper / deep green / copper identity. Preserve existing font assets.
- Images: choose a coherent set of high-resolution, licensed, non-sensitive demonstration images; document source, license, crop rights and local asset path.
- Use a single image as recurring visual motif. Do not use stock photos of people looking at laptops.
- Add fine technical annotations only where they explain a real spatial relationship.
- Avoid neon, holographic UI, pseudo-scientific scanlines, random grids and generic glass cards.
- Hero headline should fit at 1440×900 without obscuring the image; at 390px CTA and promise appear before extensive scroll.

## 7. Product demonstration integrity

All demonstration content is isolated from live APIs unless the product has a safe, explicitly seeded demo fixture. Label it “Illustrative example — not a live examination”. Include:
- The source image.
- Which evidence lenses are being demonstrated.
- A sample observation and its unit, if grounded in a known fixture.
- A limitation.
- A report excerpt using the three-part structure.

Never invent detector output, provenance signature, sample measurements or a real-world origin conclusion. The landing demo must not create a fake report or persist synthetic data into a user's case.

## 8. Technical and quality gates

- Lighthouse/field baseline captured before creative work.
- Landing LCP unaffected by 3D initialization; scene loads after primary content.
- No layout shift from late font/image/scene load; reserve geometry.
- WebGL failure produces a complete image-led page.
- Keyboard can activate all demo lens choices; focus is visible.
- Reduced motion disables parallax, camera movement and autoplay.
- Touch interaction does not depend on hover.
- All text contrast and target sizes pass WCAG 2.2 AA.
- Test 360, 390, 768, 1024, 1440 and 1920 widths.
- Verify no third-party font/CDN/analytics request; align with CSP and privacy policy.
