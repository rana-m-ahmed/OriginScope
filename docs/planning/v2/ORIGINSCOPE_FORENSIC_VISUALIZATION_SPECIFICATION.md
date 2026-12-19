# OriginScope — Forensic Visualization Specification

## 1. Governing rule

A visualization is a view of a real, versioned method output—not an illustration of what the method might have found. Every visual must identify its finding, method/version, units, input scope and limitations. If the method did not run, show a status explanation and no fabricated chart.

## 2. Shared exhibit contract

Every exhibit contains:
- Human-readable title and method label.
- Status and reason if incomplete.
- Plain-language purpose.
- Observation (actual value).
- Interpretation (qualified).
- Alternative explanation.
- Limitations.
- Visual with axes/units/legend where applicable.
- Technical details: method ID/version/configuration hash.
- Finding IDs and references.
- Accessible text/table equivalent.

Color communicates status only. Evidence channels are differentiated by names/icons, not semantic colors.

## 3. Method families

| Method family | Appropriate display | Required source data | Avoid |
|---|---|---|---|
| JPEG coefficients / compression | Measured coefficient or block-grid plot; clear scale and image dimensions | Actual coefficient/grid payload and method version | Fake heatmap, “AI probability” |
| Compression grid | Grid with numeric values, legend, coordinate convention and missing-cell handling | Actual grid values and spatial dimensions | Color-only result |
| Haar/multiscale | Detail levels or bands with captions describing transformation | Actual versioned decomposition measurements | Calling detail energy an origin classifier |
| Spatial context | Region map with measured region values and coordinate frame | Actual region list/coordinates | Invented hotspots |
| Copy-move correspondence | Paired region overlays/lines, match list and thresholds | Actual correspondence pairs, boxes and method config | Implying tampering from isolated similarity |
| Stability/sensitivity | Small multiples for original and processed variants; values labeled as related views | Actual rows and processing metadata | Treating variants as independent votes |
| Metadata | Field/value/source table with editable/verified distinctions | Sanitized metadata findings | Revealing GPS/personally identifying metadata |
| Content Credentials/C2PA | Structured validation checklist: presence, validation, asset binding, signer trust, revocation, action coverage | Actual provenance record/checks | Single green “verified” badge |
| Generator traces | Match category, source field and scope | Sanitized generator trace result | Echoing raw matched text/recipe |
| Detector response | Separate model rows with raw score/band/status and caveat | Actual model output and qualification state | Percent confidence, combined detector score |
| Benchmark metrics | Table first; confusion matrix/ROC/PR only where data exists | Actual counts, class labels, split and run metadata | Metrics without denominator or split context |

## 4. Image viewer

- Preserve original identity; display only permitted sanitized preview.
- Show fit-to-view, zoom in/out, reset, pan, and actual pixel dimensions.
- Keyboard shortcuts must be discoverable and not conflict with browser behavior.
- Provide non-gesture controls and touch alternatives.
- Keep coordinates consistent between displayed preview and backend findings; document scaling/crop transform.
- Annotations must be distinct from automated evidence and must not mutate original.
- If high-resolution tiled image requirement emerges, evaluate OpenSeadragon; do not adopt it for current bounded previews by default.

## 5. Chart rules

- Axes have units and meaningful bounds.
- Missing values are gaps, not zero.
- Use patterns/labels as well as color.
- Include an accessible summary and adjacent data table.
- Do not smooth data unless method output is explicitly smoothed and labeled.
- Do not normalize across methods without a documented scientific reason.
- Avoid radar charts and gauges for evidence channels.
- Do not place different detector scores on one common probability scale.
- Preserve exact values in technical appendix.
- Report PDF charts must use same source values and semantic meaning as HTML.

## 6. Status presentation

- Completed: method ran and produced an output.
- Partial: method ran but output coverage is incomplete.
- Unsupported/not available: method did not run due to capability/dependency/input policy.
- Error: execution failed; show safe reason and retryability.
- Not requested: not part of selected examination depth.
- Pending/running: no result yet.
Never label an unavailable check as “clear”, “negative” or “passed”.

## 7. Method-specific caveats

- JPEG/compression measurements depend on encoding history and transformations; they are contextual measurements.
- Multiscale detail is not a standalone origin decision.
- Spatial variation may reflect scene content, optics, processing or compression.
- Copy-move matching may arise from repeated textures or natural patterns.
- Stability views are transformations of one source image.
- Metadata may be absent, edited, copied or stripped.
- A valid signed manifest is not identical to signer trust or truth of depicted events.
- Generator trace absence does not establish camera origin.
- Detector operating bands are development triage points, not calibrated probabilities; low detector response does not prove non-AI origin.

## 8. Implementation sequence

1. Inventory every finding/method payload in canonical contracts and worker output.
2. Create a method-to-visualization mapping table with payload fixtures.
3. Build shared exhibit frame and status/limitation pattern.
4. Implement highest-value existing payloads only.
5. Add accessible textual/table alternatives.
6. Integrate HTML report and PDF renderer through frozen report document.
7. Add visual regression and scientific semantics tests.
