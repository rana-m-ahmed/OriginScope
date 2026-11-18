# Report UX design plan

Status: initial design proposal retained as context. The user approved a replacement plan adding the
interactive viewer and shared frozen document. See REPORT_READER_RECEIPT_20261118.md for the implemented
replacement, executed checks and remaining human-validation limits.
The user's latest instruction removes the two-page product limit. Prefer the shortest readable report.

## Approach

Design an editorial evidence brief for a person without forensic training. The reading sequence is
result -> supporting evidence -> visual explanation -> limits and next action. Give the image and
the evidence behind the result the most space. Treat secondary measurements as supporting context.

The current report repeats equally weighted colored boxes, squeezes captions into small type,
and repeats camera/AI prose beneath every metric. Its numeric bars can suggest diagnostic ranges
even though those ranges are unqualified. The new design must improve hierarchy and comprehension.

## Scope

- In: consumer PDF information architecture, typography, palette, visual exhibits, compact sources,
  conditional pagination, missing/error states and a reusable renderer design system.
- Out: detector changes, calibration, new origin thresholds, website redesign and changing saved reports.
- Target: three pages for a substantial Deep report. Two pages when evidence is sparse and genuinely fits.
  Add a page when useful evidence, accessible type or complete source references require it.
  No separate cover, contents page or decorative ending page.

## Reader tasks and hierarchy

Within ten seconds, the first page should answer:

1. What image was checked?
2. What conclusion is supported?
3. What is the strongest supporting evidence?
4. What remains uncertain and what should I do next?

Distinguish three layers visually: conclusion, evidence, context. Never give a contrast statistic
the same prominence as a signed declaration. Show an actual uncalibrated detector response in
the visual analysis section, with its limitation adjacent, without turning it into a probability.

## Page sequence and wireframes

### Page 1: Result and key evidence

```text
ORIGINSCOPE                              Image evidence report
Short report identifier                            Checked date
--------------------------------------------------------------
Origin unresolved                         [scoped status marker]
One sentence explaining what the evidence can establish.

+------------------------------------------------------------+
|                                                            |
|          LARGE, UNCROPPED SANITIZED IMAGE PREVIEW            |
|                                                            |
+------------------------------------------------------------+
Display preview                              Image dimensions

What supports this result
01  Signed record          Plain-language observed status
02  Source declaration     Plain-language observed status
03  Evidence limitation    Plain-language observed status
                         small exhibit/source references

Next action: one specific, useful instruction.
--------------------------------------------------------------
Short file fingerprint              Report revision | page n/N
```

- Use the supported scoped title: Origin unresolved, AI generation declared, AI editing declared,
  AI use needs verification, or Camera capture declared. Do not manufacture an AI/real binary answer.
- Use a short colored rule and an explicit status label, rather than a large tinted verdict box.
- Place signer trust directly beside a signed-declaration conclusion. A valid signature from an
  untrusted signer must not read as independently confirmed image origin.
- Keep three evidence rows by default; allow four when a material conflict or blocked check needs it.
  Select them deterministically from completed findings. Prioritize declaration scope, signature/trust,
  conflicting evidence and missing checks. Preserve independent file-integrity scope separately.
- A checked-method count may appear as a small factual label. Do not use a progress ring suggesting certainty.
- Show a short fingerprint; retain the complete SHA-256 in the JSON and verified bundle.
- Aim for 100-150 explanatory words on this page, excluding factual labels.

### Page 2: Visual evidence

```text
What the checks show

EXHIBIT A  Signed source record OR most relevant available check
[structured declaration + signature + signer-trust relationship]
Observed fact in one line. What it means in one line. [sources]

EXHIBIT B  Does processing change the detector response?
                 Original       JPEG 90     JPEG 70     Resized
Uncalibrated     o--------------o-----------o-----------o
                    Four labeled dots on a shared 0-1 axis
One source image; four related views. No authenticity cutoff.

EXHIBIT C  What is the image area considered by the model?
[neutral geometric full-frame diagram with center crop outlined]
Geometric coverage, orientation and upscaling labels.

Optional encoding comparison when it resolves a reader question
[same preview area] [recompressed copy] [amplified difference]
--------------------------------------------------------------
Short limitations adjacent to the exhibit they qualify.
```

- Each exhibit must earn its space by answering a reader question. Use at most two large exhibits
  plus one smaller diagram per page. Move an additional useful exhibit to the next page.
- If signed actions are unavailable, show a compact unavailable/absent/blocked state as appropriate.
  Do not invent a provenance timeline from status fields. A chronological timeline requires actual
  timestamped signed actions retained in the snapshot.
- Plot Deep responses as categorical dot plots, preserving the four named conditions and numeric values.
  Connecting lines may guide reading but must not imply a continuous time series or independent votes.
  No 50% cutoff, confidence gauge, pie chart, red/green zones or invented reference distribution.
- Use a labeled vector frame for crop coverage. Overlaying crop geometry on a pictured preview requires
  a server-frozen, tested encoded-to-display orientation/scale mapping. Until that exists, keep the
  geometry separate from the preview. Label interpolation support as a geometric approximation.
- Encoding differences remain illustrative processing changes. Show original/difference at useful size,
  print the amplification and codec recipe, and state that the display does not locate AI edits.
- Skip absent Deep plots entirely and show a brief 'Deep check not performed' line. Never fabricate zeros.

### Page 3: Supporting measurements, limits and sources

```text
Supporting measurements

Tone and detail                          Processing context
[compact grayscale tonal histogram]      [JPEG change, unit + recipe]
[selected values in aligned rows]        [grid ratios, H and V]

Detail at different scales, when helpful
[three grouped bars: fine / medium / coarse, X / Y / diagonal]
Context caption: scene texture, editing and compression affect it.

How to read these observations
One shared explanation of overlap between camera and AI images.
One case-specific caveat or alternative explanation when supported.

Limits and next step                     Reviewer note, if included
[brief applicable limits]                [explicitly unverified]

Sources actually used
[1] Issuer, short primary-source title, version/year, readable URL
[2] ...
Full findings, recipes and notes: accompanying JSON/bundle.
```

- Tone histogram requires actual frozen histogram bins. Current mean/standard-deviation/entropy values
  cannot reconstruct a histogram. Until bins exist, use aligned numeric rows with explicit units.
- Prefer three to five useful measurements. Brightness, contrast and tonal variety can share one
  compact group. Avoid a large card for every available number.
- Show the measured Haar detail bands only when available and useful. Use native pixel-support labels
  (2, 4 and 8 pixels) and coefficient units. A sequential neutral palette describes magnitude only.
  These are texture measurements, without calibrated origin thresholds.
- Use a shared camera/AI interpretation statement for a metric group. Explain genuine differences
  in provenance expectations where supported. Do not print repetitive, near-identical camera/AI lines
  or fabricate population bands, sample photographs or distribution curves.
- Label hypothetical examples explicitly. Do not mix them into actual evidence exhibits.
- Print the sources used by displayed claims in legible type, with stable source numbers across pages.
  Full citations and exact finding IDs remain in JSON. Move references to another page if needed.

## Theme and typography

Direction: a restrained editorial investigation brief. White paper, charcoal text, bronze rules,
generous whitespace and carefully aligned figures. Keep the Optical O identity small and consistent.
No decorative 3-D imagery, gradients, heavy shadows, pill clusters or dashboard-like metric walls.

| Role | Specification |
|---|---|
| Paper | White #FFFFFF, pale neutral sections #F4F3F0 used sparingly |
| Main text | Ink #202B33 |
| Secondary text | Slate #56616A |
| Identity accent | Bronze #806344 |
| Signed generative declaration | Muted red #A23D38, explicit scope label |
| Needs review | Amber #865E20, explicit reason |
| Named check passed | Green #2C6757, never whole-image authenticity |
| Context/missing states | Neutral grayscale, different labels and symbols |

All six text/accent colors have calculated contrast above 4.5:1 on white. Re-test any actual tinted
background combination. Print and grayscale must retain hierarchy through wording, rules and markers.

- Body and charts: Source Sans 3 Regular/Semibold, with tabular numerals for aligned measurements.
- Main result/section titles: Source Serif 4 Semibold, used sparingly for an editorial character.
- Body: 11-11.5pt with 15-16pt leading. Exhibit labels: 10-11pt. Captions and sources: at least 9pt.
  Main result: 26-30pt. Section headings: 17-20pt. Utility footer: 8.5-9pt, never critical interpretation.
- Use two font families and three weights at most. Sentence case, left alignment and short line lengths.
- Embed pinned local static TTF builds and their OFL licenses. Verify the chosen numerals and font metrics.
  Web variable WOFF files cannot be assumed to work in the current ReportLab pipeline.
- Test multilingual reviewer notes with proper glyph coverage and shaping. Unsupported scripts must
  receive an explicit notice and complete structured export, rather than silently rendering broken glyphs.

## Layout system and content rules

- A4 portrait, 15-16mm outer margins, a 12-column alignment grid and 4mm baseline spacing increments.
- One dominant image or chart per page, consistent exhibit numbers, and generous caption spacing.
- Preserve image aspect ratio. Never stretch an image or crop the primary preview to fit a box.
- Put observed values next to their units and explanations next to the relevant exhibit.
- Use one or two sentences per exhibit: observation, then meaning/limitation. Eliminate repeated disclaimers.
- Keep warnings visible at the point of interpretation. A red declaration may coexist with an untrusted signer.
- Critical explanations wrap or flow onto another page. Do not silently truncate them or shrink the type.
- Reviewer notes remain a separate unverified block. If excerpted, label the excerpt and retain complete notes.
- Remove empty sections. Keep meaningful unavailable/blocked results visible. Do not fill space with filler charts.

## Pagination and engineering plan

- Introduce a new versioned report presentation policy. Retain the existing compact and legacy renderers
  for immutable older snapshots. Change the new-policy page guard independently from compact-reader-v1.
- Freeze exhibit selection, actual measurements, display transformations and any new histogram recipe
  into the server-owned snapshot. New display bins describe the sanitized preview unless explicitly stated otherwise.
- Keep all images restricted to the validated, hashed server-sanitized preview. Never read external image URLs.
- Build reusable typography, spacing, evidence-row, chart, caption and source-list primitives. Keep layout
  selection separate from drawing. Continue escaping dynamic text and using the bounded render child.
- Retain passive PDF validation and subprocess byte/time limits. Printed source URLs avoid introducing
  active link annotations, which the present validator rejects. Tagged accessible PDFs need separate
  verified renderer support; this plan does not claim PDF/UA compliance.

## Action items

1. [ ] Define presentation fixtures for unresolved, signed AI, untrusted signer, editable AI declaration,
   blocked provenance, missing model, failed stage, long notes and legacy technical recipes.
2. [ ] Produce visual prototypes of the three page types using real frozen snapshots and the chosen fonts.
3. [ ] Review information priority, exhibit selection and word counts against the four reader tasks.
4. [ ] Implement local licensed fonts and reusable visual/layout primitives.
5. [ ] Implement the new snapshot presentation manifest and conditional flow layout, preserving old policies.
6. [ ] Add actual preview histogram bins only if the prototype demonstrates that they help interpretation.
7. [ ] Implement evidence exhibits, concise grouped measurements, references and explicit missing states.
8. [ ] Validate rendering, factual traceability, print/grayscale legibility and lay-reader comprehension.
9. [ ] Refresh the website sample only after the rendered report passes the design review and regression checks.

## Validation and acceptance

- Render the full frozen QA set plus hostile/long/unicode notes. Inspect every page at normal reading size
  and 150-200% zoom, and inspect selected pages as grayscale prints.
- Verify no clipped claims, overlapping elements, orphan captions, broken glyphs or image distortion.
  Measure font sizes and page bounds programmatically. Keep text selectable and references extractable.
- Verify every automatic claim and exhibit resolves actual completed finding IDs and source IDs.
  Preserve original-byte receipts, frozen snapshots, authorization and offline bundle verification.
- Test each missing/error state: blocked parser cannot become absent credentials, missing score cannot
  become zero, and a passed signature/integrity check cannot become a camera-origin conclusion.
- Have at least three non-specialist readers identify the result, its strongest evidence and its main
  limitation without assistance. Target correct answers within 30 seconds for the first page.
  This is a planned user test, not an executed result. Record misunderstandings and revise before release.
- Aim for roughly 250-350 explanatory words across the standard report, excluding labels, citations and
  included notes. Treat this as a content target rather than another compression constraint.
- Run backend, browser/download, font and PDF regressions after implementation. Do not train or tune a detector
  as part of this report design pass.

## Primary design references

- Source Sans: https://github.com/adobe-fonts/source-sans
- Source Serif: https://github.com/adobe-fonts/source-serif
- W3C contrast guidance: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html

## Open questions

No blocking questions. Proceed with this editorial direction when implementation is requested.
