# OriginScope Report V2 — Three-Section Reader Specification

**Governing reader structure:** RESULT / EVIDENCE IN FAVOUR / EVIDENCE AGAINST.  
**Compatibility:** immutable report snapshots and versioned historical renderers remain authoritative.

## 1. Design objective

A high-school-level reader should understand the assessment, why it was reached, what qualifies it and what remains unknown. A technical reviewer must trace each claim to findings, method versions and references. The report is not a forensic certification or a universal image-origin oracle.

## 2. Exact primary structure

### 01 — RESULT
Must answer:
- Which image was examined (safe sanitized preview, filename/display label, stable non-secret identity).
- Requested scope and mode.
- Actual overall assessment using the stored assessment/verdict semantics.
- Plain-language meaning.
- Two to four most important observations, if available.
- The strongest uncertainty/qualification.
- What the result cannot establish.
- Recommended next step only when justified by the evidence.

No invented probability, composite evidence score, confidence gauge or theatrical seal.

### 02 — EVIDENCE IN FAVOUR
Include only observations that support the report's stated interpretation. Each exhibit:
- Number and descriptive title.
- Short plain-language observation.
- Actual measured result and unit (or exact categorical output).
- A visual matched to payload schema.
- Why it matters.
- Method/stage and finding ID.
- Reference IDs.
- Alternative explanation and limitation.
- Completion status.

### 03 — EVIDENCE AGAINST
Include genuine observations that contradict or qualify the interpretation. Do not fill this section with unavailable, failed, unrequested or unsupported checks. An absence of evidence may be discussed only where the method completed, the expected observable was in scope, and the interpretation explicitly explains its limited meaning.

### Examination coverage strip
A compact, separately labelled ledger shows every requested method/stage and its state: completed, partial, unsupported, failed, cancelled or not applicable. It is a coverage statement, not a fourth argumentative section and not evidence against.

### Technical appendix
Subordinate, collapsible in HTML and trailing pages in PDF: method versions, exact measurements, configuration, source finding IDs, references, hashes, report/document version, export digest and provenance details. Raw JSON remains the exact technical record.

## 3. Evidence language

Use a consistent exhibit template:
1. **Observed:** what the method literally measured or returned.
2. **Meaning:** what this observation may support.
3. **Alternative:** another plausible explanation.
4. **Limit:** what it cannot establish.
5. **Source:** method, version, finding and references.
6. **Status:** whether the check completed.

Reviewer annotations appear in a separate human-authored treatment: author/time/revision, “Reviewer note — not an automated finding”. Never merge reviewer prose into the automatic evidence array.

## 4. Reference-image comparison

Only include AI-generation and camera-origin reference examples when the source dataset, rights, provenance, selection criteria and comparable processing conditions are documented. Show sample size and dataset scope. Label every image by its actual source and role. Explain that examples illustrate dataset-specific distributions and do not define universal visual signatures. If no qualified reference collection is available, omit the comparison rather than fabricate one.

## 5. Visualization rules

- Large image exhibit with actual annotation coordinates; preserve coordinate frame/orientation.
- Measurement plots show units, axes, sample count and range.
- Region views display only regions returned by the method; no synthetic heatmaps.
- JPEG/compression displays actual grid/coefficient outputs and sampling caveats.
- Copy-move displays real correspondence pairs, thresholds and false-match caveat.
- Stability views are transformations of the same source image, not independent votes.
- Detector responses remain separate per model, use raw response + explicitly named development band only where contract supports it; never call it probability.
- Metadata/C2PA separate presence, signature validity, binding, signer trust, revocation and factual truth.
- Missing payload means no chart. Failed stage means failed state, not zero.

Every chart has a text/table alternative. HTML and PDF share the same immutable reader projection and semantic labels.

## 6. Versioning and historical compatibility

Inspect current `report_document.py`, `reports.py`, worker `reporting/reader.py`, `editorial.py`, `visual_report.py`, and frontend `report-viewer.tsx` before implementation. The main branch has multiple historical reader policies; do not rewrite old snapshots or renderer semantics.

New three-section semantics require a new document policy/version and explicit dispatch. Store the exact projection in the immutable snapshot. The HTML reader and PDF renderer consume that same projection. Do not recompute historical prose from current code. READY gating, access grants, expiry, image hash verification and export digest behavior remain unchanged.

## 7. PDF composition

- Opening spread: result, source image, scope, status and limitation.
- Favour section: 1–3 exhibits per spread, avoiding card-per-paragraph.
- Against section: qualifying/contradictory exhibits, with visual weight equal to evidence strength, not drama.
- Coverage/status summary visually distinct from argumentative evidence.
- Appendix in smaller but readable type.
- Avoid split exhibit headings, orphaned captions and unreadable chart labels.
- Test short, long, partial, all-unavailable and conflicting evidence fixtures.
- Verify page count and HTML/PDF content parity programmatically and by visual inspection.

## 8. Acceptance criteria

- Exactly three dominant primary sections with exact names.
- No unsupported evidence appears in either argument section.
- Every exhibit resolves to finding and reference IDs.
- Every displayed number has a unit/scale and method context.
- All uncertainty and limitations are plain-language and visible.
- Reviewer notes remain separate.
- Partial/failed/unavailable stages are not converted into negative findings.
- Historical report fixture renders byte/semantic-equivalent output under its frozen renderer.
- HTML/PDF semantic parity passes for each new version.
- Non-specialist comprehension task meets the target in the validation plan.
