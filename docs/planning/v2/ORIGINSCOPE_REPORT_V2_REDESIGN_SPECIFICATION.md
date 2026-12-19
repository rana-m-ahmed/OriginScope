# OriginScope — Report V2 Redesign Specification

**Priority:** P0 product comprehension.  
**Compatibility:** New report/document version; existing published reports remain frozen.  
**Canonical data:** Existing typed ReaderDocument projection and source findings; any new field requires canonical contract change.

## 1. Report design objective

The report must be understandable to a reader who has never used OriginScope, while preserving traceability for an investigator. It is not a raw export of internal data. It is a carefully edited narrative of actual observations, their interpretation and limits.

A reader should be able to answer within the first page:
- What image is this?
- What was examined and when?
- What is the assessment?
- Which observations matter most?
- What remains uncertain?
- What should not be inferred?

## 2. Report audiences and reading modes

**Primary:** non-specialist recipient, journalist, reviewer, trust/safety operator.  
**Secondary:** investigator and technical reviewer.

Provide a concise main narrative with expandable HTML details and a structured technical appendix. PDF uses the same order and content; technical detail may be laid out as appendices but cannot disappear.

## 3. Proposed narrative architecture

### Page 1 — Finding at a glance
- Product/report title and unique report reference.
- Large image preview with verified identity/caption.
- Assessment title and plain-language explanation.
- Examination scope: Quick or Deep; completion status.
- Two to four key observations, each linked to its evidence.
- A prominent “Important limits” paragraph.
- Short “What this means” conclusion.
Avoid a decorative cover page that delays the answer.

### Section 2 — What was examined
- Image filename or safe display label, dimensions, media type, file size if appropriate.
- Original SHA-256 and report snapshot integrity in technical metadata.
- Date/time of examination with timezone policy.
- Requested mode and completed coverage.
- Explicit statement if result is partial.

### Section 3 — Evidence overview
A compact ledger listing every requested evidence channel:
- Check name and plain-language purpose.
- Status: completed / partial / not available / failed / not requested.
- Actual observation, if any.
- Meaning and limitation.
- Link/anchor to detail.
This is not a scorecard; do not sum channels or use colored channel coding.

### Section 4 — Detailed findings
For each finding:
1. What the method examined.
2. What was observed (factual description).
3. What the observation may indicate.
4. What alternative explanation remains.
5. What this method cannot establish.
6. Exhibit/chart with caption, units and source.
7. Method/version and finding/reference links.
Use a repeated editorial component so readers learn the structure once.

### Section 5 — Detector responses
Show each model separately:
- Model name and exact identity/lineage where relevant.
- Whether it ran and whether it is qualified.
- Raw score and descriptive operating band only where allowed.
- Threshold/policy and model/method version.
- Agreement or disagreement with another detector.
- Calibration and known performance caveats.
Explicitly state that scores are not probabilities and cannot establish origin alone. Do not map scores to percent confidence.

### Section 6 — Where evidence aligns or conflicts
Only describe actual observed overlap or disagreement. Explain that independent evidence channels have different scopes and failure modes. Do not create a numeric consensus score.

### Section 7 — Limitations and interpretation boundaries
Place critical limitations near claims, then summarize:
- Missing or failed examinations.
- Unavailable model(s).
- File transformations/confounders.
- Method scope and known limitations.
- What the result cannot prove.
- No inference that a low detector score proves camera capture.
- No inference that missing metadata proves AI or camera origin.

### Section 8 — Methodology and references
- Method names/versions and configurations.
- Input identity/configuration hash.
- References with publisher/year/URL and the scope they support.
- Policy/version identifiers.

### Appendix — Technical record
- Full measurements and units.
- Selected metadata (respecting privacy/redaction).
- Hashes and verification details.
- Detailed stage outcomes and reason codes.
- Machine-readable JSON remains the canonical raw record.
- Reviewer notes remain clearly marked as unverified annotations.

## 4. Writing and evidence language

Use this vocabulary consistently:
- **Observation:** directly measured or read from the image/file.
- **Interpretation:** what the observation may mean within a defined scope.
- **Alternative explanation:** another plausible cause.
- **Limitation:** what the method or result cannot establish.
- **Not available:** method did not run or could not produce a result.
- **Inconclusive:** completed evidence does not establish a supported conclusion.
- **Partial:** at least one requested check did not complete or is unavailable.

Do not write “AI probability”, “authenticity score”, “verified real”, “camera confirmed” or “forensic proof” unless a future validated contract and policy explicitly support that exact claim. Detector operating bands are not probabilities. A signed record's validity is distinct from signer trust and from truth of depicted events. Editable metadata is a declaration, not cryptographic proof.

Every automated interpretive sentence must link to its finding IDs and reference IDs. No source-free automatic narrative.

## 5. Visual system

- Editorial publication grid; generous margins; clear page rhythm.
- One readable body face and one display face; pinned local fonts shared between HTML/PDF.
- High contrast and restrained semantic color.
- Use section numbering, running headers and consistent page folios.
- Charts have title, units, legend, method note, source finding and textual interpretation.
- Tables use clear row headings, repeated headers in PDF and mobile overflow handling in HTML.
- Exhibits have numbered captions and identify whether original/sanitized preview/processed view.
- Avoid card-per-paragraph design; use rules, columns and typography to create hierarchy.
- Avoid oversized masthead/toolbars before the report finding.

## 6. HTML reader

First viewport should prioritize report identity, image, finding and key evidence. Export/verify controls are compact and secondary. Use sticky contents navigation only if it does not consume excessive mobile height. Evidence details may expand but the main report remains readable without interaction. On mobile, use a single column and avoid stacked navigation bars. Expired access must clear report content and capability grants.

## 7. PDF parity and rendering

HTML and PDF must consume the same immutable versioned ReaderDocument. Do not maintain separate narrative logic. Differences allowed only for medium-specific pagination, navigation and interactive controls.

Parity tests compare:
- Heading order and text.
- Evidence rows and statuses.
- Finding observations/interpretations/limitations.
- Detector model identities, scores, bands and caveats.
- Exhibit identity/captions.
- References and methodology.
- Reviewer note labels.
- Missing/partial states.

PDF renderer must escape dynamic text, reject unsafe HTML and external image URLs, and embed only server-sanitized hashed preview content. Verify PDF hash on download. Inspect page breaks, table splits, captions and image scaling.

## 8. Versioning and historical compatibility

- Keep existing report/document versions and tokens unchanged.
- Introduce a new reader/document version for changed copy, ordering, semantic selection or visual token set.
- Persist frozen snapshot and schema version.
- Reader must dispatch renderer by version.
- New report generation uses V2 only after all compatibility tests pass.
- Existing reports remain reproducible and visually unchanged.
- Any data migration must be additive and explicitly reviewed.

## 9. Required report fixtures

Build fixture coverage for:
1. Strong signed generative declaration.
2. Editable metadata declaration only.
3. Detector elevated with no provenance.
4. Two detectors disagree.
5. No detector available.
6. Partial analysis with several unsupported methods.
7. Conflicting evidence.
8. No metadata.
9. Very long measurements.
10. Many exhibits and long captions.
11. Multiple reviewer notes and revisions.
12. Case report with maximum notes.
13. Historical report versions.
14. Large image and multi-page appendix.

Use existing owned QA fixtures and synthetic *data structures* only where explicitly labeled as fixtures; do not claim illustrative fixture output is real-world accuracy evidence.

## 10. Comprehension and technical tests

Non-specialist test:
- Participant identifies examined image and scope.
- Participant paraphrases overall assessment.
- Participant names two supporting observations.
- Participant identifies one uncertainty and one prohibited inference.
- Participant can distinguish observation from interpretation.
Target: at least 80% correct on critical comprehension questions in a small formative study; report confidence interval/sample limitations and do not treat small-sample usability as scientific validation.

Technical reviewer test:
- Trace each claim to findings and references.
- Identify method version/configuration.
- Identify all missing/failed checks.
- Verify detector interpretation is not probability.
- Verify hash and downloaded artifact.

Automated tests:
- Frozen snapshot schema validation.
- HTML/PDF projection parity.
- All requested checks represented.
- Every interpretive claim has finding/reference links.
- No unsafe dynamic markup or external image URL.
- PDF text extraction, page count, page geometry and overflow.
- Visual regression for all fixture classes.
- Verified download and expiry behavior.
- Historical report snapshots unchanged.

## 11. Known issues to revalidate

Prior baseline audit records a case-note selection issue where query ordering/limit may retain oldest rather than latest 50 despite copy claiming latest. Reinspect current `services/worker/reporting` and associated tests before treating as active defect. Fix selection only with explicit product semantics, deterministic ordering and regression tests.

## 12. Release gate

No V2 report ships until an independent reader (not involved in design) can explain the finding, key evidence, limitations and uncertainty; technical reviewer can trace claims; HTML/PDF parity passes; historical reports remain unchanged; and every requested check is represented truthfully.
