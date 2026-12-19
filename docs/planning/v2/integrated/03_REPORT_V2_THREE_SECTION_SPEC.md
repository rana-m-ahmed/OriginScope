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



---

## Second-pass report contract and scientific audit — 2026-12-19

### Current source truth

The current `ReaderDocument` in `services/api/app/contracts.py` supports reader policies v1–v9. Its fields include `evidence`, `exhibits`, `checks`, `measurements`, `limitations`, `references`, `notes` and `deep_requested`. The current UI in `report-viewer.tsx` presents an overview/result, evidence/exhibits, measurements, limitations, reviewer notes and sources. It is not yet the required three-section reader.

The current API projection is built in `services/api/app/report_document.py`; PDF policy dispatch lives in `services/worker/reporting/visual_report.py`, with reader/visual helpers and editorial renderers. Do not add report copy only in React or only in the PDF renderer.

### New policy decision

Introduce **`investigation-reader-v10`** as an additive reader policy. Do not mutate v1–v9, their stored snapshots, report tokens or renderer dispatch. Confirm the exact current report policy chosen by `create_report` before implementing; do not assume that v9 is used for every report.

Version the Pydantic/OpenAPI ReaderDocument contract, projection builder, HTML renderer, PDF renderer and report theme together. Preserve the top-level report version and immutable snapshot digest semantics. A report is still tied to a particular analysis and report version; v10 changes the reader projection, not the underlying scientific finding.

### Exactly three primary sections

1. **RESULT** — plain-language assessment, examined image identity, Quick/Deep scope, completion/coverage statement, strongest observation, most important qualification and what must not be concluded.
2. **EVIDENCE IN FAVOUR** — completed findings that support the stated assessment under a versioned semantic policy.
3. **EVIDENCE AGAINST** — genuine contradictory and qualifying evidence, with alternative explanations and method limits.

A compact **coverage ledger** is metadata about what ran, not a fourth argumentative section. Technical sources, method versions, hashes, configuration and raw values are subordinate appendix material. Do not use “Evidence against” to hold failed, unavailable or unrequested methods.

### Evidence-position contract

Current `ReaderEvidence` has status and tone but no explicit semantic stance. Do not infer stance from colour, detector score, arbitrary thresholds or method name alone. The v10 contract must add a typed, versioned `position` (or equivalent explicit field) with:
- `SUPPORTS`
- `CONTRADICTS`
- `QUALIFIES`
- `CONTEXTUAL`

The stage/coverage contract remains separate: COMPLETED, QUEUED, RUNNING, UNSUPPORTED, NOT_APPLICABLE, ERROR, CANCELLED. Failed/unavailable checks belong in coverage, not the evidence-against list. Reviewer notes remain `notes`, with an unmistakable human-authored/unverified label; never convert them into automatic evidence.

**Classification authority:** use completed finding IDs, typed claim/source semantics, assessment policy and review-panel semantics from the analysis. If the existing assessment does not determine a safe stance, use CONTEXTUAL and expose the limitation. Do not classify from numeric detector cutoffs. Any new stance must be emitted by deterministic server-side projection and validated against source finding IDs/reference IDs.

### Comparison corpus: do not fake the benchmark

The existing reader has explanatory `camera` and `generated` strings in `ReaderMetric` and a hypothetical SVG illustration. This is not a validated reference corpus and must not be presented as “what normal samples usually look like” or “what AI samples usually look like”. In v10:
- keep only explicitly hypothetical explanations if they materially help comprehension;
- remove pseudo-typical comparison labels and duplicate schematic panels from the primary reader;
- add a comparative cohort only after a separately governed corpus exists with rights, source, camera/generator diversity, processing-matched cohorts, sample counts, selection rules, frozen split, validation and bias/limitations report;
- label all cohort images with actual dataset provenance and distinguish illustrative examples from statistical reference distributions.

### Visual hierarchy and plain-language exhibit contract

Each exhibit answers one question and follows:
- **What we observed** — literal method output and unit.
- **What it may mean** — bounded interpretation.
- **What else could explain it** — plausible alternative.
- **What it cannot tell us** — explicit limit.
- **Where it came from** — method/version, finding ID and source references.

Use a large source image only when safe sanitized preview exists in the immutable snapshot. Region callouts must preserve original coordinate/orientation semantics and link back to the parent image. No fabricated heatmaps, synthetic crops, or “normal vs AI” imagery.

### Visual grammar

- Result: large plain-language conclusion, scope/coverage and one or two decisive caveats.
- Favour/Against: editorial exhibit spread with image/crop left and observation/meaning/alternative/limit right at desktop; linear reading order on mobile.
- Coverage: compact labelled checklist/table with every stage state, not a chart.
- Technical appendix: tabular measurements with units, method IDs, versions, references and hashes.
- No giant confidence gauge, aggregate score, AI probability, “authenticity meter” or celebratory seal.
- Colour encodes named evidence status only; section position is carried by explicit text, not colour.

### Required fixtures and comprehension

Fixtures: supports-only; contradictory-only; mixed; qualifying-only; contextual/no useful evidence; partial analysis; failed method; unsupported detector; no completed findings; reviewer note; maximum references; large image; old v1–v9 snapshots. For each v10 fixture, assert classification, finding/reference links, section placement and coverage integrity.

Non-specialist formative test: ask a reader to explain (a) the result, (b) two supporting observations, (c) one contradictory/qualifying observation or why none exists, (d) what was not examined, and (e) what the report cannot prove. Target ≥80% correct on critical comprehension questions in a formative sample; report participant count and uncertainty and do not treat this as scientific model validation.

HTML/PDF must consume the same immutable v10 projection. Golden tests must prove old v1–v9 render paths remain unchanged.



## Critical second-pass correction — actual latest report version

The source audit was extended into `services/api/app/reports.py` and the existing HTML/PDF brief renderers. The current main source creates snapshots with **`schema_version: report-v13` and `reader_policy: investigation-reader-v9`**. The previous section correctly proposed reader-v10 but did not state the next report schema number. The implementation target is therefore:

- Snapshot schema: **`report-v14`**.
- Reader policy: **`investigation-reader-v10`**.
- Presentation: existing `brief` presentation (do not create a third presentation enum unless source needs it).
- HTML renderer: evolve existing `apps/web/components/report-brief.tsx` and `report-viewer.tsx`.
- PDF renderer: evolve existing `services/worker/reporting/brief.py`, dispatched by `services/worker/reporting/visual_report.py`.
- Projection/validation: `services/api/app/report_document.py`, `reports.py`, canonical `contracts.py`.
- Theme: add a new frozen `packages/report-theme/tokens-v6.json` for reader-v10; current reader-v6–v9 PDF uses tokens-v5. Do not edit tokens-v4/v5.

The report-v14 schema mapping in `reports.py` must return `presentation="brief"`; report-document read authorization and accepted policy allowlist must include reader-v10. The worker PDF dispatch and theme lookup must include reader-v10. HTML and PDF consume the exact same frozen v10 ReaderDocument. Preserve report-v1–v13 and reader-v1–v9 behavior and fixtures.

### Existing renderer to adapt, not replace

Current `ReportBrief` is the actual public brief reader. It currently contains an overall verdict, “What we found”, detector panel, requested checks, measurements, limitations, reviewer notes and sources. Current `brief.py` uses the same projection for PDF. Refactor these existing components into the three primary sections rather than building a parallel report application. The existing `ReaderCheck` is the coverage ledger; the existing `notes` field remains reviewer annotations.

Do not use “report-v10” to mean the new report schema. It is an existing schema version and currently maps to fieldbook presentation. The new schema is report-v14.



### Additional source-confirmed report parity issue

Current reader-v9 brief HTML selects `packages/report-theme/tokens-v4.json` through `report-viewer.tsx`, while the PDF renderer `brief.py` selects `tokens-v5.json` for reader-v9. The two files have different ink, muted, accent, border, masthead and status colors. This is a source-confirmed HTML/PDF visual-token mismatch. Do not silently change historical v9 styling as part of v10. For v10, add `tokens-v6.json` and have both HTML and PDF select that exact file; add a test that serializes/compares the resolved theme values. Treat any v9 correction as a separately approved historical presentation fix with before/after golden evidence.



## Final consolidation — evidence-position policy and v14 contract requirements

The three-section structure is fixed. The evidence-position mechanism must not be implemented by guessing from detector score, method name, color, narrative wording or the mere presence of a finding.

### Current source limitation

The current `InterpretationPanel` carries finding_ids, observation, weight, scope, origin_relevance, meaning, alternative_view, example, next_step and reference_ids. It does not carry an explicit relation to the report's primary assessment. `Claim` currently carries free text and finding IDs but no stable claim key. `ReaderEvidence` currently has status and tone but no explicit position.

Therefore, the proposed `ReaderEvidence.position` alone is insufficient unless the source relation is made explicit and testable.

### Proposed additive relation contract

For v14/reader-v10, add a typed, versioned relation to the analysis review and copy it into the immutable reader projection:

- `position`: SUPPORTS | CONTRADICTS | QUALIFIES | CONTEXTUAL.
- `relative_to`: the explicit primary assessment/verdict code to which the relation applies; nullable only when the panel is CONTEXTUAL.
- `position_policy_id`: a stable policy identifier recorded in the reader snapshot.

The canonical Pydantic model for the analysis review must emit this relation from deterministic server-side policy. Existing stored analyses that predate the field must default to CONTEXTUAL; never retroactively infer a position from their prose. The reader-v10 projection copies the relation and validates that every non-contextual position has a known target verdict, completed finding IDs and valid reference IDs.

### Deterministic classification rules

1. SUPPORTS only when the versioned review policy explicitly relates a completed finding to the target assessment and states why its scope supports that assessment.
2. CONTRADICTS only when the versioned review policy explicitly identifies a completed finding as inconsistent with the target assessment. Absence of a signal is not contradiction.
3. QUALIFIES when a completed finding narrows the scope, confidence or applicability of the assessment without directly negating it.
4. CONTEXTUAL is the default for ambiguous, experimental, neutral, out-of-scope or unmapped findings.
5. A numeric detector response, tone/color, generic weight label or method name alone must never determine position.
6. A failed, unsupported, unavailable, cancelled, queued, running or unrequested stage is a ReaderCheck/coverage item only. It cannot be placed in either evidence argument section.
7. Human reviewer notes remain separately labelled human statements, not model findings and not automatic evidence positions.

The policy must have exhaustive unit fixtures for every supported finding/claim family. If a relation cannot be defended by a domain-reviewed mapping, it remains CONTEXTUAL. The review policy ID and position policy ID are frozen in the snapshot.

### Section placement

- RESULT: report outcome, scope, coverage summary, decisive qualification and plain-language limits.
- EVIDENCE IN FAVOUR: only SUPPORTS exhibits.
- EVIDENCE AGAINST: CONTRADICTS and QUALIFIES exhibits, explicitly labelled as contradiction or qualification.
- CONTEXTUAL items remain in a subordinate contextual/technical exhibit or limitations area; they are not silently discarded and do not become a fourth dominant section.

If no qualifying contradictory evidence exists, state that no contradictory evidence was identified among the completed checks in this report. Do not imply that no contradiction exists outside the performed examination.

### Contract and migration safety

- Keep the new position field additive and backward-compatible for older analysis snapshots.
- Pydantic is canonical; regenerate OpenAPI and TypeScript contracts.
- Validate every relation against completed finding IDs, target verdict and reference IDs.
- Snapshot the exact relation and policy ID so future code changes cannot rewrite historical report meaning.
- Preserve report-v1–v13 and reader-v1–v9 fixtures and renderers unchanged.
- Add mixed, support-only, contradiction-only, qualification-only, contextual-only, no-completed-finding, partial, failed, unavailable and legacy-analysis fixtures.
- HTML and PDF must consume the same immutable v14 ReaderDocument and the same v10 semantic theme tokens.

This is a PROPOSED contract change, not current functionality.
