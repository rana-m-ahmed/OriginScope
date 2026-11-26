# OriginScope interface and report redesign

## What changed

The visual identity uses deep green for the viewing surface, warm paper for evidence, and copper for actions. Instrument Serif leads the headings and Instrument Sans covers controls and body copy. The print design embeds Source Serif 4 and Source Sans 3. The implementation uses the existing React, Next.js, Three.js and ReportLab dependencies.

| Surface | Change |
|---|---|
| Landing | The responsive Atlas moth illustration has a keyboard-operable 2× zoom and a visible AI-generated caption. The evidence explainer shows the real SHA-256 fingerprint of the WebP it displays. The optional 3D illustration loads when the reader opens “The details.” |
| Inspect | The whole drop area opens the file chooser by click or keyboard. The upload screen checks detector availability before submission. Findings lead with the result, reason and next action. |
| Cases, Evaluation Lab and Guide | Shared navigation, headings, surfaces and focus styles carry through the private workspace and guide. |
| Web and PDF reports | The assessment and submitted image sit side by side where space permits. The disclaimer appears in the masthead, followed by the next action and the findings. The web report stacks these elements on phones. Raw measurements and full references remain available in the technical export. |

Completed reports read the detector stage and findings from the selected inspection. The report shows detector crop coverage only when the original image has a completed detector response.

## Result labels

**AI detected** requires a trusted, valid, file-bound creation statement explicitly declaring full generative origin, a completed integrity finding, and no competing trusted creation scope. The headline explains that the evidence comes from a signed source record. **Unclear** covers insufficient, missing, incompatible and uncalibrated evidence. The technical verdict and the finding history remain available record by record.

**AI not detected** is documented as a qualified negative result. The current runtime lacks a qualified model decision policy, so OriginScope cannot issue that result on live evidence. A missing detector, a low experimental response, missing credentials, or an ordinary capture declaration cannot produce it.

New snapshots use `report-v10` and `investigation-reader-v4`. The browser and PDF use the same outcome copy and measured evidence. Earlier report versions retain their original export and rendering policies. The web reader continues to verify preview bytes and the three-file reviewer bundle retains artifact and reference checks.

## Validation scope

The browser matrix covers 320 to 1920 CSS pixels, system light and dark, reduced motion, keyboard controls, and both the unavailable and authorized report views. The end-to-end suites cover upload/retry, reports and verified export, private case and note revisions, lock and recovery, and evaluation dataset flows. Backend tests include real scoped C2PA signatures under a test-only trust root, a conflicting-record case, and replay of the previous report format.

The review used the cloud Chromium build and local production assets. Field Core Web Vitals, Firefox/Safari, formal tagged-PDF accessibility, and a first-time-reader study remain unverified. The model-dependent tests need the official CF-224 checkpoint and a qualified runtime.

The base commit matched remote `main` at `12ac681`. The production web build, TypeScript and Ruff passed. The backend suite passed 190 tests and skipped six that require optional ML assets or runtime packages. All 48 Chromium end-to-end cases passed across 360, 768, 1024 and 1440 CSS pixels. The broader layout sweep covered Home, Inspect, Cases, Evaluation lab, Guide, a missing route and a report without access, plus an authorized report generated from a real upload. Automated checks found no horizontal overflow or accessibility violations in the tested combinations. Both pages of a generated PDF were inspected and the exported bundle passed byte and reference verification.

Landing browser tests check the picture and fingerprint, initialize the Three.js scene on desktop, restore the poster with reduced motion, and verify that the keyboard zoom control remains available.
