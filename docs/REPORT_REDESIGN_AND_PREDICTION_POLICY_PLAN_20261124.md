# OriginScope report redesign and prediction policy plan

24 November 2026 · Planning pass

## Decision and scope

Build the report around the reader's first three questions. What did OriginScope conclude? What made it say that? What should I do next? Make the outcome and its limits visible in the first phone viewport and the first portion of the printed page. Keep the technical evidence one action away on the web and in the accompanying JSON.

Develop the prediction policy alongside the design. Signed statements, model predictions, and measurements answer different questions. Where sufficient evidence exists, give an explicit model prediction for the tested task. Where it cannot be supported, give an explicit abstention and say why. Release the redesigned report with existing scoped outcomes if the prediction policy is still being evaluated.

### What the current report gets in the way of

The checked-in three-page sample was rendered and inspected. The first page uses a large red declaration heading and a much smaller untrusted-signer line. It takes a paragraph to work out what was observed and what remains uncertain. The recode scores on page two cluster against the left edge of a 0–1 chart, even though their values differ. The crop diagram labels an area without first explaining the practical effect of limited coverage. The final page leads with wavelet terminology, units and a dense reference list. The sample PDF is untagged. The web reader has useful keyboard interactions, source links and zoom, but shares the same projection and technical ordering. The previous verification recorded automated accessibility checks and visual review. Its planned lay-reader study remains outstanding.

Current verdict behavior also shapes the reading problem. An untrusted but valid generative declaration can lead to a red headline. Trust and validation are exposed, but a hurried reader can miss the distinction. Numerical detector responses currently guarantee abstention on their own because there is no validated decision threshold. The 16-parent engineering campaign showed severe compression misses and noise-related false positives. Those observations rule out simply assigning weights and promoting the resulting score to production.

## The reading experience

### First screen and first page

Use the title “Image origin assessment” and a short, visible header notice on every PDF page and at the top of the reader. Proposed copy is **“Automated assessment. It cannot prove how this image was made.”** Keep the source image and report date/ID easy to find, with identifiers in secondary type. Put the actual result in the largest type. Follow it with one plain reason, one action and at most three decision-relevant evidence rows. Make technical details available by disclosure or appendix.

```text
OriginScope                                           Report date
Automated assessment. It cannot prove how this image was made.

Couldn’t determine the image’s origin
The detector could not be used on this file.
Next step   Ask for the earliest available original.

[Image preview]       What we found
                      Signed history     No attached record found
                      Detector           Could not run on this file
                      File integrity     Copy matches the upload

How to read the checks                          Technical details
```

This example uses illustrative copy for a missing-model case. Choose the actual reason from recorded facts. On mobile, put result, reason and action first, then the most important evidence row and preview. Use a two-column summary on desktop and PDF where the aspect ratio fits. Preserve a real reading order in the DOM and exported text. The preview stays uncropped with accessible zoom. Full notes, hashes, units and raw scores stay available on demand and in the verified export. In the PDF, aim for a complete one-page summary, with a second evidence page when useful and additional pages only when needed for selected details. Avoid shrinking body type to hit a page count.

### Visual language and comparisons

- Use a light paper theme, near-black ink, cool neutrals, navy/teal for measurements, and accessible amber for caution. Avoid traffic-light origin semantics. Label outcomes and status directly and pair color with shape or text. Reserve strong emphasis for the result and consequential limitations, such as a signer whose identity could not be verified.
- Prototype a single legible sans family, Atkinson Hyperlegible Next, using licensed, pinned static weights for the PDF and local web assets. Verify embedding and fallback coverage before settling the family. Use 16 px or larger for web body copy, about 12 pt for PDF body copy, generous leading and tabular figures for measurement labels. No tiny essential warnings, all-cap paragraphs, decorative numbering or jargon in section titles. Check print and grayscale explicitly.
- Prefer an explanation chart when it answers a reader question. Start with **What we saw**, **What it can mean**, and **What to do**. Each cover evidence row should fit one short sentence at normal width. Keep exact terms such as C2PA, Haar, chroma, logit, and recipe IDs inside definitions or technical details. Keep the full precise data available.
- For regional detail, use a simple five-window frame and a dot or bar per window with common units. Place the observed windows next to an explicitly labeled reference, such as “Center of this image” or “Illustrative example of repeated edges.” A native-orientation diagram must say so. Avoid painting colored regions onto the display preview unless a validated coordinate mapping and a genuine region-level claim exist.
- For processing response, anchor comparisons to the same image's original or matched PNG control. Show a labeled zero and positive/negative direction for a change chart. If the absolute values bunch together, keep the raw values in a secondary view and display changes with their units. Label JPEG, resize-only, and WebP directly. Treat unavailable probes as unavailable rather than drawing a zero. Use an absolute 0–1 axis only where it serves the reader and label a detector response in plain language.
- For “what normal looks like,” use three clearly different comparison types. **This image** compares measured regions or processing copies. **Illustration** demonstrates a known phenomenon with labeled example material. **Reference range** is a data-backed range limited to named formats, processing and source groups, with sample size and a linked version. Until that third type is qualified, use the first two. A percentile for a file property never establishes an origin label by itself.
- Target WCAG 2.2 AA for the web reader. Test keyboard order, visible and unobscured focus, contrast of text and visual marks, 320 CSS px reflow, zoom, and chart alternatives with values and units. For PDF, test text selection, logical extracted order, grayscale, and physical or equivalent print viewing. Add a tagged-PDF accessibility requirement before claiming conformance. First prove the renderer can emit the required structure, or publish the accessible HTML alternative with the PDF limitation stated.

Design references are the [WCAG 2.2 recommendation](https://www.w3.org/TR/WCAG22/), the [GOV.UK check answers design pattern](https://design-system.service.gov.uk/patterns/check-answers/), and [C2PA user experience recommendations](https://spec.c2pa.org/specifications/specifications/2.0/ux/UX_Recommendations.html).

## Prediction policy

### Claims and states

Define the first model prediction narrowly as **full AI generation versus non-generative camera content in an evaluated domain**. Evaluate mixed editing, out-of-domain imagery and unknown labels separately. The reader presents the image-source result and, where relevant, a separate one-line source-history observation. A report where the model could not help still has a clear headline.

| Outcome | Example headline | When appropriate |
|---|---|---|
| Positive model prediction | Likely AI-generated | The exact model and policy are qualified for the input. The result clears the validated decision and abstention gates. |
| Negative model prediction | Likely camera-captured | The negative decision independently meets its release criteria in the tested domain. Explain that the task cannot rule out local edits. Enable independently of the positive label. |
| Scoped source history | Signed record reports AI editing | A valid file-bound statement is available. Show signer trust adjacent to the statement and identify its actual scope. A trusted capture declaration describes capture history and can coexist with later editing. |
| Contradictory evidence | The checks disagree | Applicable, material signals conflict, or a trusted claimed scope and candidate result cannot safely be reconciled. Show both in plain language. Genuine sequential capture and editing are compatible facts. |
| Abstention | Couldn’t determine the image’s origin | Insufficient, invalid, out-of-domain, borderline or unstable evidence. State the most consequential reason and a practical next action. |
| In progress | Checks still running | The analysis is nonterminal. Completed individual checks can be shown as progress. |

A signed declaration from an untrusted signer and an editable tag remain visible as claims, with no model weight. Neither becomes a predictive headline. “No attached record found,” “could not check,” and “record invalid” are distinct states. Camera capture and later AI editing need separate evidence labels. “Likely” is a bounded decision label with an evaluated policy, not a user-facing percent chance. Keep uncalibrated model values descriptive.

### Evidence hierarchy and how to learn weights

| Test | Role in the decision |
|---|---|
| Stored-file digest and decoder checks | Eligibility. A mismatch blocks prediction. A match confirms the bytes examined. Directional weight is zero. |
| File-bound signed history | A separate scoped declaration channel. Validate signature, binding, exact claim, and signer trust. It can explain or trigger a conflict review. It never substitutes for a detector score. |
| Editable metadata | Weak declared context. Directional weight starts at zero. Missing tags supply no directional evidence. Test conflicts explicitly. |
| Qualified CF-224 original response | Primary quantitative input. Use the raw logit, pinned model and processor, and verified applicability. Learn the response-to-decision mapping on a calibration split. Never treat sigmoid as a posterior probability. |
| JPEG, resize-only and WebP response changes | Reliability evidence from the same source and checkpoint. Candidate use is to reduce coverage or widen abstention when unstable. Keep their directional weight at zero unless a separately evaluated candidate demonstrates a benefit. Correlated views count once. |
| Dimensions, crop coverage, format and input quality | Applicability or reliability signals only when validated. An unsupported input or significant unexamined area can warrant abstention. |
| Grid phase, local detail and Haar energy | Descriptive context. Start at zero directional weight. Prospective use requires an incremental evaluation controlling for codec, texture, device and dataset source. |

Pre-register a comparison of three policies before evaluation.

1. **Baseline** uses the pinned original response with a monotone calibration map or two frozen decision boundaries and an abstention interval. Fit on development/calibration groups, and characterize model failures and coverage.
2. **Reliability policy** adds frozen applicability gates and same-image stability rules. Compare errors at matched coverage and coverage at matched risk. Define at least two separately validated availability patterns if Quick and Deep will each be allowed to predict. Missing probes in Deep cannot silently acquire Quick eligibility.
3. **Weighted challenger** can introduce a small regularized model using the original logit and predeclared feature groups. Fit coefficients on development data, calibrate on a separate split, and freeze all coefficients, preprocessing, dependency groups, thresholds and missing-value behavior before seeing the holdout. Test one group at a time with ablations and check coefficient stability. Keep provenance qualitative and require a qualified primary model. A challenger earns promotion only with measurable paired improvement, stable subgroup results and no new material regression. Otherwise retain the simpler eligible policy or continue abstaining.

Decide the allowed domain and risk tolerance before looking at holdout results. For design discussion, propose a **one-sided 95% upper bound of 1% on false AI accusations among independent, eligible camera cases**, together with predeclared minimum recall and prediction coverage so abstaining on every image cannot pass. The 1% is a proposed release target, not an operating threshold. With zero errors, roughly 299 independent camera cases are needed even for a simple pooled binomial bound. Dependent derivatives do not increase that count, and key subgroup claims need adequate independent evidence of their own. Set a separate false-camera bound before enabling the negative label, including unseen generators. Report error rates both across eligible inputs and among answered cases, with abstentions and failures counted explicitly. Measure recall and coverage together. Any population-specific predictive values need a justified prevalence assumption.

Use rights-cleared data with provenance for labels, balanced codec and resize paths, and source/ancestor grouping. Split development, calibration, and holdout by parent, device and relevant generator/source families. Hold out unseen devices and generators, mixed camera-plus-AI edits, screenshots, optical recapture, platform compression, WebP, cropping, low texture and noise. Freeze the plan and hash data manifests before scoring. Evaluate conditional errors, coverage, class-wise precision/recall, calibration, paired parent-grouped uncertainty and worst meaningful subgroups. Use an exact binomial or another predeclared valid bound for rare errors. A bootstrap that returns zero-width intervals on a zero-error subgroup cannot establish the risk target.

The policy cannot be qualified in the present cloud runtime. The official CF-224 checkpoint is blocked and the Linux CPU package pin needs requalification. The existing development campaign supplies failure examples and informs hypotheses. It does not provide independent release evidence. [Forensic controls and paired diagnostic results](implementation_reports/FORENSIC_PROCESSING_CONTROLS_20261124.md)

## Implementation and QA sequence

| Pass | Work | Exit evidence |
|---|---|---|
| 1. Information architecture and wireframes | Produce phone, desktop and print prototypes with realistic copy for model available, unavailable, signed but untrusted, mixed history, conflicting signals and sparse evidence. Inspect first viewport and first print page. Compare two typography and spacing treatments. | A reader can find the result, one reason, the limitation and one next action without opening details. Use observed comprehension failures to revise copy and layout. |
| 2. Policy specification and replay | Write a versioned decision table and a test-only evaluation harness. Verify prediction and abstention states before learning weights. Qualify the model and compare frozen candidates on independent data when available. | Deterministic fixtures and property tests pass. The release gate records eligible domains, hashes, applicable versions, measured risk and coverage, or an explicit blocked decision. |
| 3. Shared report implementation | Version the reader projection, theme assets and PDF rendering separately from the existing version. Freeze decision, scoped declarations, cited findings and visual comparisons in a new report snapshot. Render the web and PDF from that snapshot. | Same outcome, reason and evidence ordering in both formats. Earlier revisions replay and verify with their original policies. Unavailable and invalid cases render truthful explanations. |
| 4. Engineering and accessibility QA | Test viewport sizes, zoom, keyboard and screen reader, grayscale print, fake/user notes, max-length notes and labels, page breaks, expired access, cancellation, frozen evidence and artifact integrity. Test CSP-compatible local assets and renderer limits. | Browser matrix and generated PDF checks pass. Captured examples are visually inspected in phone/desktop/print form. No unresolved defects that hide or change the result or break evidence access. |
| 5. Reader testing and refinement | Recruit at least five first-time readers for qualitative discovery, including low technical literacy. Use a separate round after revisions. Ask each to explain the result, uncertainty, what a measurement shows, and the next action unaided. Include a report with an untrusted signed claim and one with abstention. | In the formative round, aim for at least four of five to answer the core questions unaided in about 30 seconds, with zero “proof of AI” or “confirmed authentic” misunderstandings on ambiguous examples. Treat this as a discovery criterion, not a population estimate. Re-run with different first-time readers after material design changes. |

### Policy and report regression matrix

- Pending, cancelled, missing, malformed, failed, ineligible and stale findings. Existing reports stay frozen. The same completed findings and versions produce the same reason codes and evidence order after retry, input shuffling or duplicate receipt delivery.
- Valid, invalid and unverified signatures; trusted capture with a later editing claim; untrusted false claim; copied or contradictory editable tags; genuine provenance without model availability; absent credentials versus a failed reader.
- Exact boundaries and ties, score saturation, nonfinite values, image too small, extreme geometry, single- and multi-probe timeouts, codec or model unavailable, changed checkpoint and missing calibration. Extra flags or repeated correlated views cannot amplify a weak result. Insufficient coverage cannot produce a new definitive result.
- Verification must resolve evidence and comparison links to a completed finding or a clearly labeled illustrative/validated reference. No visual presents an unavailable value as zero. No hatch, color or region label silently becomes a tamper attribution.
- Test authorization and owner-session expiry, original and preview digests, legacy report download, artifact parity, cancellation and immutable snapshot validation. Use synthetic scores for policy mechanics only and keep real inference qualification as independent recorded evidence.

### Code map for the next pass

- Policy currently starts in `services/api/app/verdict.py` and is attached by `analysis.py`. Keep feature extraction in the worker and policy evaluation deterministic and versioned. Freeze selected policy/model/reference versions and decision inputs so reading or exporting a historic run cannot silently recompute it with current defaults.
- `services/api/app/report_document.py`, `reports.py`, and the Pydantic contracts own the shared projection and its snapshot checks. Extend through the normal report API and regenerate OpenAPI and TypeScript contracts if types change.
- The web reader lives in `apps/web/components/report-viewer.tsx`, its CSS and `report-charts.tsx`. The PDF path dispatches through `services/worker/reporting/visual_report.py` and currently uses `editorial.py`. Keep asset provenance and a shared versioned report theme. Legacy PDFs and browser documents retain their frozen policy.
- Use the existing fixture-driven and browser report suites, report-bundle verification, and benchmark metrics as starting points. Add focused policy, statistical and comprehension checks where these suites have gaps.
