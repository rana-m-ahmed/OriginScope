# Cinematic frontend design and verification

## Implemented direction

The selected direction uses obsidian, warm ivory and bronze, with original optical artwork and cinematic movement on the landing page. Investigation screens use the same materials and typography with restrained transitions. The visual foundation continues to use the existing Next.js App Router, semantic HTML and CSS.

The landing sequence includes an asymmetric optical hero, selectable explanations of evidence channels, an inspection-to-report workflow, an explicitly illustrative report composition, private-case context and a final inspection action. Shared navigation, footer, inspection forms, selected modes, findings, case navigation, notes, evaluation, dialogs and error states use the new palette. Redundant page eyebrows were removed. Field labels, explanatory status text and evidence-scoped flags remain part of the working interface.

## Palette and typography research

The palette follows Radix's distinction between backgrounds, interactive surfaces, borders and text, with a custom bronze accent. This is an original palette, with contrast calculated for its actual color pairs. [Radix palette composition](https://www.radix-ui.com/colors/docs/palette-composition/composing-a-palette), [scale use cases](https://www.radix-ui.com/colors/docs/palette-composition/understanding-the-scale)

| Role | Hex | Tested contrast |
|---|---|---|
| Background | `#11100E` | Primary text 16.46 to 1 |
| Surface | `#1C1A17` | Primary text 15.02 to 1 |
| Primary text | `#F3EEE5` | Against background and surface |
| Secondary text | `#B8B0A5` | 8.10 to 1 against surface |
| Bronze accent | `#D4AD85` | 8.36 to 1 against surface |
| Button text | `#17130F` | 8.90 to 1 against bronze |
| Control border | `#897967` | 4.13 to 1 against surface |

Instrument Sans supplies application typography. Instrument Serif italic adds contrast to selected editorial landing phrases. Fonts are served by the application through pinned Fontsource packages, including their OFL licenses. Latin Sans and Serif files used by the main page total 52,220 bytes, with an additional 11,144-byte Sans Latin Extended subset available when required. [Instrument Sans](https://github.com/Instrument/instrument-sans), [Instrument Serif](https://github.com/Instrument/instrument-serif)

Leica's presentation of photographic craft informed the restrained photographic direction. The original composition and artwork were created for OriginScope. [Photography reference](https://leica-camera.com/en-int/photography/sl/sl3/campaign)

## Artwork and rendering

The built-in image-generation tool created an original optical studio still. Its project asset is `apps/web/public/art/optical-assembly.webp`, 1536 by 1024 pixels and 64,676 bytes. Sharp performed WebP encoding for local delivery. The generated source PNG remains outside the repository. This public brand asset is intentional website artwork, separate from uploaded evidence, evaluation datasets and report snapshots.

The generation prompt was as follows.

> Create an original luxury product-art still for the OriginScope website, not a screenshot or UI. Wide landscape composition, 3:2. A sculptural exploded optical assembly floats in a pitch-dark warm obsidian photography studio. Three large clear smoked-glass convex lens discs and precisely machined brushed bronze aperture rings aligned along a diagonal optical axis from lower left foreground to upper right background, viewed three-quarter, emphasizing deep dimensionality. Thin bronze edges, exceptionally realistic glass refraction, soft ivory strip-light reflections, restrained warm bronze glints, black internal aperture blades. Hero object fills the center-right, generous dark negative space around all edges, background uniform near #11100e with almost imperceptible warm studio haze. Sophisticated cinematic editorial product photography, beautiful light, physically plausible materials, exceptionally crisp metal edges, deep shadows. No text, no letters, no logos, no badges, no interface, no charts, no neon, no purple, no colorful abstract blobs. Artwork only.

Three.js and its types are pinned to 0.187.0. An isolated dynamically imported scene uses procedural geometry, glass and bronze materials, local strip-light reflections and an aperture assembly. It is a matching interpretation of the still's subject. Glass uses transmission with alpha blending to keep the decorative scene readable against the dark page. [Three.js physical material reference](https://threejs.org/docs/pages/MeshPhysicalMaterial.html)

The scene loads after the poster on screens at least 768 pixels wide when motion is enabled. Pixel ratio is capped at 1.5. The entrance settles, then frames are requested for pointer interaction and resizing. Rendering stops when offscreen or the page is hidden. Cleanup cancels frames, disconnects observers, removes listeners and disposes geometry, materials, environment textures and the renderer. Startup failure or context loss reveals the poster. Narrow screens and reduced-motion preferences use the still.

Landing reveals use native Web Animations and IntersectionObserver. A motion toggle controls decorative movement. Essential content is server-rendered and visible before animation initializes. The browser's reduced-motion setting is honored, including changes during a visit. [W3C motion guidance](https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html), [interaction animation guidance](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html)

## Verification record

Type checking and the production build passed. Backend regression passed 114 tests with four opt-in skips and one existing Starlette deprecation warning in 85.88 seconds. Ruff, OpenAPI export and generated TypeScript contract checks passed. Python dependency checks passed, and npm audit reported zero vulnerabilities at execution time.

The initial mobile/desktop inspection and report checks passed. Visual review identified an overflowing rotated report composition, an unrecognized arrow entity and overly bright glass reflections. These were corrected before final responsive verification. A temporary local development server and its autogenerated guidance file were removed after preview work.

The final browser receipt is `cinematic-ui-verification.json`. It records real-service workflows, new scene/motion regressions, assets and source hashes. Screenshots and full browser logs remain in ignored `.data/design-pass/` and `.data/frontend-experience/`. Browser coverage includes four widths, reduced motion, WebGL fallback, offscreen suspension, context loss and resource cleanup, plus existing inspection, case, report and evaluation journeys.

The final local run passed all **32 browser workflows**, with zero unexpected, skipped or flaky outcomes and zero violations from embedded axe checks. All four landing widths fit their viewport. Local font and artwork delivery produced zero external requests in the captured landing checks. The JavaScript-disabled landing retained its heading, loaded poster and inspection link. The deferred scene chunk is 549,950 bytes, or 133,796 bytes gzipped. The first full run exposed a six-pixel full-bleed section overflow at 768 and 1024 pixels, which was corrected and verified in the final run.

The visual review and automated checks were performed locally. A participant usability study and representative field performance measurements remain separate evaluation work. Existing detector qualification and evidence interpretation continue to determine the meaning of analysis results.
