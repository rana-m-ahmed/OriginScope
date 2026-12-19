# OriginScope — Functional Test Strategy and Traceability Matrix

**Audit baseline:** \`main\` at \`c905fedaaf39a684293e713b5caa4e6c82577bb9\`.  
**Purpose:** test proof for OS-F-001 through OS-F-034.  
**Planning-only:** this document does not claim tests ran in the second-pass audit.

## 1. Test discipline

- Test observable invariants and externally visible states, not module presence.
- Existing test means a relevant assertion was inspected, not merely a filename matched.
- **Direct coverage**: existing assertion exercises the exact invariant.
- **Partial coverage**: related path is exercised but a specified edge/boundary is not proven.
- **Module-only**: test imports/executes module but does not prove requirement.
- **Missing**: no direct existing test identified in the reviewed test inventory.
- Skipped tests are not passes. Model-enabled, real-runtime, OS-specific and independent scientific tests must be reported separately.
- A test fixture cannot prove scientific accuracy if it is synthetic, convenience-sampled, leakage-prone or lacks ground truth.
- Keep unit, API/DB integration, browser E2E, fault injection, scientific validation, adversarial security and performance campaigns distinct.

## 2. Existing test inventory reviewed

### Backend
\`services/api/tests/test_analysis.py\`, \`test_benchmarks.py\`, \`test_cases.py\`, \`test_custody_verdict.py\`, \`test_detection_hardening.py\`, \`test_dual_detectors.py\`, \`test_evidence.py\`, \`test_forensic_reliability.py\`, \`test_forensics.py\`, \`test_generator_traces.py\`, \`test_independent_forensic_qa.py\`, \`test_interpretation.py\`, \`test_recovery.py\`, \`test_reports.py\`, \`test_resident_runtime.py\`, \`test_sessions.py\`, \`test_verdict.py\`, plus compact report, diagnostics, processing-control, engine-completion, visual-report and workbench tests.
### Browser E2E
\`apps/web/tests/quick-check.spec.ts\`, \`workspace.spec.ts\`, \`save-and-session.spec.ts\`, \`temporary-workspace.spec.ts\`, \`report-reader.spec.ts\`, \`experience.spec.ts\`, \`upload-drop.spec.ts\`, \`cinematic.spec.ts\`.

Inventory is based on the exact repository tree. The test names listed below were checked against representative assertions where source was inspected; all other existing coverage is marked partial until the execution agent inspects the full assertions.

## 3. Issue-to-test traceability matrix

| Issue | Source path : function/class | Existing test and actual coverage | Coverage gap / proposed tests | Group / gate |
|---|---|---|---|---|
| OS-F-001 | \`analysis.py:models/create_analysis\`; \`model_registry.py\`; manifests; report projection | \`test_dual_detectors.py\` exercises two detectors; \`test_reports.py\` asserts historical Soko-786/upstream lineage | No canonical CF/FVT-639 alias migration or old/new mixed-record matrix: T-ID-001..004 | G0.5 / ID-1 |
| OS-F-002 | \`model_registry.py:_verified_qualification\`; \`verdict.py\` | \`test_detection_hardening.py\`, \`test_dual_detectors.py\` exercise model output/runtime; feature receipts document calibration blocked | No independent scientific qualification state progression: T-MOD-001..004 | G4 / SCI-1 |
| OS-F-003 | \`evidence.py:finalize\`; \`imaging.py\`; \`processes.py:run_bounded\` | \`test_evidence.py\` bounds bytes/pixels and malformed input; \`test_forensic_processing_controls.py\` covers bounded processing | No OS sandbox escape/resource/descendant proof: T-SEC-001..003 | G1/G10 / SEC-1 |
| OS-F-004 | \`main.py:upload\`; \`config.py\` | \`test_evidence.py:test_limits\` verifies streamed byte and pixel limits | No per-owner/global rate/quota and concurrency pressure test: T-SEC-004 | G10 / SEC-2 |
| OS-F-005 | \`sessions.py:cleanup_expired_temporary\`; \`evidence.py:reconcile\` | \`test_sessions.py\`, \`test_evidence.py\` expiry/orphan tests | Offline-expiry/restart/clock behavior matrix incomplete: T-CUST-005 | G1/G7 / RET-1 |
| OS-F-006 | \`evidence.py:delete/reconcile\`; \`database.py\` | \`test_evidence.py:test_duplicates_and_delete\`, expiry/orphan tests | No WAL/freelist/backup residual lifecycle proof: T-CUST-006..007 | G10 / RET-2 |
| OS-F-007 | \`pipeline.py:claim/active/execute\`; benchmark/report jobs | \`test_analysis.py\` stale fencing/retry; \`test_recovery.py\` killed worker reclaim; benchmark tests | Need write-boundary matrix across all job types: T-WRK-001..004 | G2 / WRK-1 |
| OS-F-008 | \`pipeline.py:process_one\` | Existing recovery tests do not establish mixed queue starvation | Persistent mixed-arrival and restart fairness: T-WRK-005..006 | G2/G11 / WRK-2 |
| OS-F-009 | \`analysis.py\`; \`benchmarks/jobs.py\`; \`reports.py\` | \`test_reports.py\` asserts frozen Soko-786 identity; \`test_benchmarks.py\` frozen specs | Identity agreement across new analysis, benchmark, report and historical aliases: T-ID-003..004 | G0.5/G9 / ID-2 |
| OS-F-010 | \`verdict.py:verdict/legacy_verdict\`; \`interpretation.py\` | \`test_verdict.py\` directly covers legacy policy; \`test_verdict_v2.py\`, \`test_interpretation.py\` cover v2/review | Cross-version historical report replay matrix: T-POL-001..002 | G5/G9 / POL-1 |
| OS-F-011 | \`forensics/*.py\`; \`engine_cpu.py\` | \`test_forensics.py\`, \`test_independent_forensic_qa.py\`, \`test_spatial_context.py\` cover method fixtures/outputs | Per-method qualification records and independent references not complete: T-FOR-001..006 | G3 / FOR-1 |
| OS-F-012 | \`benchmark_preflight.py\`; \`benchmarks.py\` | \`test_benchmarks.py\` checks admission/leakage/manifest rules | Rights/ancestry/independent cohort governance: T-DATA-001..003 | G8/G4 / DATA-1 |
| OS-F-013 | \`benchmarks/jobs.py:process_one\` | \`test_benchmarks.py\` covers real run/spec/rows/replay; \`test_recovery.py\` focuses analysis worker | Benchmark crash/cancel/fencing row boundaries: T-BEN-001..003 | G8/G2 / BEN-1 |
| OS-F-014 | \`reports.py:create_report\`; \`report_validation.py\`; report jobs | \`test_reports.py\` validates terminal admission, links, snapshot/export and deletion | FAILED/CANCELLED/zero-findings report wording and renderer retry exhaustion: T-RPT-001..004 | G1.5/G9 / RPT-1 |
| OS-F-015 | \`contracts.py\`; \`database.py\`; migrations | \`test_analysis.py\` and test fixtures start migrated DB; CI contract generation | Full old-version migration/interruption/enum compatibility: T-API-001..003 | G6 / API-1 |
| OS-F-016 | \`sessions.py\`; \`owners.py\`; \`cases.py\` | \`test_sessions.py\`, \`test_cases.py\`, \`test_workspace\` browser flow | Full cross-owner matrix across reports/datasets and revocation race: T-AUTH-001..003 | G7 / AUTH-1 |
| OS-F-017 | \`database.py\`; storage operations | No direct backup/WAL restore test identified | Safe online backup, restore, checkpoint and purge: T-OPS-001..002 | G10/G11 / OPS-1 |
| OS-F-018 | \`reporting/jobs.py\`; \`reporting/render.py\`; \`report_validation.py\` | \`test_reports.py\` verifies PDF/ZIP hash and invalid link rejection | Renderer OS isolation/process tree/disk exhaustion: T-RPT-005..006 | G9/G10 / SEC-3 |
| OS-F-019 | Worker, API and benchmark hot paths | A few QA timings in receipts; no representative perf test in tree | Workload profile, repeatable percentiles, resource telemetry: T-PERF-001..003 | G11 / PERF-1 |
| OS-F-020 | \`report_document.py\`; \`report-viewer.tsx\`; PDF renderer | \`report-reader.spec.ts\` exercises reader workflow; receipt says comprehension study pending | First-time comprehension/accessibility: T-HUM-001..002 | G9/G12 / HUMAN-1 |
| OS-F-021 | \`main.py:upload\`; \`evidence.py:finalize\` | \`test_evidence.py:test_limits\` tests chunked byte limit | Slow-client, disconnect, request-body memory and proxy edge: T-SEC-005 | G1/G10 / INTAKE-1 |
| OS-F-022 | \`processes.py\`; local launcher; CI | Existing CI and local receipts are environment-specific | Clean checkout and process cleanup on supported OS matrix: T-XPLAT-001..003 | G0/G11 / XPLAT-1 |
| OS-F-023 | \`analysis.py\`; \`pipeline.py\`; \`contracts.py:Assessment\`; \`reports.py\`; \`main.py:cancel\` | \`test_analysis.py\` covers queue/stage/partial; \`test_reports.py\` terminal admission | No complete analysis→assessment→frontend→report state matrix: T-INV-001..008 | G1.5 / INV-1 |
| OS-F-024 | \`migrations/001_foundation.sql:audit_events\`; \`evidence.py\`; \`analysis.py\`; \`cases.py\` | \`test_custody_verdict.py\` covers custody/verdict scenarios; not a full event envelope audit | No per-action event completeness/sequence/tamper evidence: T-CUST-001..004 | G1 / CUST-1 |
| OS-F-025 | \`pipeline.py\`; \`processes.py\`; report/benchmark jobs | \`test_analysis.py\` bounded retries; \`test_recovery.py\` killed worker; report/benchmark tests partial | No unified retry classification/backoff matrix: T-WRK-001..004, T-RPT-003 | G2 / RETRY-1 |
| OS-F-026 | \`model_registry.py\`; \`analysis.py:models\`; manifests | \`test_detection_hardening.py\`, \`test_dual_detectors.py\` asset/runtime | No four-axis qualification model progression: T-MOD-001..004 | G0.5/G4 / MODEL-1 |
| OS-F-027 | \`forensic_policy.py:snapshot\`; \`provenance.py:normalize\`; \`verdict.py\` | \`test_custody_verdict.py\`, \`test_verdict.py\` signed/unsigned trust states | No historical trust-root/SDK/spec/manifest replay: T-C2PA-001..005 | G5 / C2PA-1 |
| OS-F-028 | \`forensics/*.py\`; recipes | \`test_forensics.py\`, \`test_independent_forensic_qa.py\`, \`test_spatial_context.py\` are method-level | No common repeatability/reproducibility/sensitivity corpus: T-FOR-001..006 | G3 / METHOD-1 |
| OS-F-029 | \`benchmark_preflight.py\`; dataset contracts | \`test_benchmarks.py\` duplicate/parent similarity controls | No rights/label lineage/curator approval: T-DATA-001..003 | G8/G4 / DATA-2 |
| OS-F-030 | Analysis config snapshots, manifests, recipes, report snapshots | Existing report and benchmark replay tests prove selected frozen inputs | Cross-environment historical runtime replay not established: T-REPRO-001..003 | G3/G4/G9 / REPRO-1 |
| OS-F-031 | \`processes.py:run_bounded\`; \`resident.py:cleanup\`; imaging/model/renderer children | \`test_resident_runtime.py\` covers resident timeout/restart/cleanup; \`test_recovery.py\` kills worker | Descendant process tree and Windows Job Object/POSIX process-group proof: T-PROC-001..004 | G2/G10 / PROC-1 |
| OS-F-032 | \`contracts.py\`; \`apps/web/components/api.ts\`; analysis/report/workspace components | Quick Check, report-reader, workspace E2E cover happy paths | Full API error→frontend message/state and stale/network behavior: T-UIFUNC-001..005 | G1.5/G6/G9 / UXFUNC-1 |
| OS-F-033 | \`main.py:cancel\`; \`pipeline.py:cancel/execute\`; \`stability.py:check_cancel\` | \`test_analysis.py\` cancellation scenarios; \`test_forensic_reliability.py\` bounded stage processing | Cancel-before-claim, during child, after result/before commit and finalization race: T-CANCEL-001..005 | G1.5/G2 / CANCEL-1 |
| OS-F-034 | \`pipeline.py\`; report/benchmark jobs; \`main.py:ready\`; \`database.py\` | Readiness/heartbeat and worker tests cover basic liveness | Queue age/depth, attempt metrics, disk/WAL, clock skew, orphan children: T-OBS-001..004 | G2/G11 / OBS-1 |

## 4. Stable proposed test specifications

Every test below has a stable ID. Test IDs are planning identifiers, not existing test names. The execution agent may split one spec into multiple test functions but must preserve the ID in a marker, parametrization ID or test-plan mapping.

### T-ID — Model identity migration
- **T-ID-001:** Precondition: historical fixture analyses/reports with \`soko-786\`, \`commfor-224\`, \`dinov3l-lora\`. Fixture: frozen JSON/PDF/ZIP + manifest hashes. Execution: load through new alias reader. Expected: historical identity unchanged and correctly interpreted. Failure: unknown or conflated upstream/product identity. Environment: backend + report renderer. Issues OS-F-001/009. Artifact: alias compatibility receipt.
- **T-ID-002:** Precondition: approved identity ADR. Fixture: both manifest/checkpoint/adapter assets. Execution: resolve canonical registry records. Expected: CF maps to OwensLab commfor-224; FVT-639 maps to team DINOv3-L LoRA; dimensions remain distinct. Failure: alias ambiguity or missing provenance. Issues OS-F-001/026. Artifact: identity matrix.
- **T-ID-003:** Precondition: current baseline real-model environment. Fixture: fixed golden images and pinned assets. Execution: compare before/after inference and processor outputs. Expected: byte-identical derived preprocessing where deterministic and logits within existing tolerance. Failure: changed score/output/processor or artifact hashes. Issues OS-F-001/009. Artifact: parity receipt.
- **T-ID-004:** Precondition: mixed old/new data fixture. Execution: create new analysis, benchmark, report; retrieve old artifacts. Expected: new writes canonical; old snapshots unchanged. Failure: historical rewrite or model label disagreement. Issues OS-F-009. Artifact: migration compatibility report.

### T-INV — Investigation lifecycle
- **T-INV-001:** Precondition: API+worker test DB. Fixture: valid image, Quick config. Execution: create analysis and advance each stage. Expected: QUEUED→RUNNING→terminal; no illegal transition. Failure: terminal re-entry or inconsistent status. Environment: backend integration. Issue OS-F-023. Artifact: state transition log.
- **T-INV-002:** Fixture: Quick + Deep requests for same evidence with distinct idempotency keys. Expected: separate immutable configs/revisions; no silent merge. Failure: Deep mutates Quick or shares stage set. Issue OS-F-023. Artifact: config hash comparison.
- **T-INV-003:** Fixture: same idempotency key, same mode; then same key/different mode. Expected: first returns same revision, second 409 conflict. Failure: duplicate revision or cross-mode alias. Issue OS-F-023. Artifact: API transcript.
- **T-INV-004:** Fixture: one completed stage + unsupported and error stages. Expected: PARTIAL; findings from completed stage preserved; unsupported/error listed as gaps. Failure: detector failure treated as negative evidence or successful whole investigation. Issue OS-F-023. Artifact: response + report JSON.
- **T-INV-005:** Fixture: all stages unsupported/error/not-applicable with no completed result. Expected: documented terminal FAILED behavior; report if admitted must say no successful checks. Failure: misleading COMPLETE or origin conclusion. Issue OS-F-023/014. Artifact: empty-finding report fixture.
- **T-INV-006:** Fixture: terminal FAILED and CANCELLED analyses. Expected: report admission behavior matches approved contract and explicitly marks incomplete execution. Failure: report implies completed examination. Issue OS-F-014/023. Artifact: PDF/JSON snapshot.
- **T-INV-007:** Fixture: analysis and report state transitions. Execution: report generation error/retry while analysis remains terminal. Expected: report ERROR/READY independent of analysis state. Failure: report error mutates analysis. Issue OS-F-023. Artifact: state matrix.
- **T-INV-008:** Fixture: delete source evidence after report READY. Expected: current FK cascade behavior and UI semantics accurately reflect report deletion; no stale downloadable artifact. Failure: frontend presents deleted history as available. Issue OS-F-006/023. Artifact: API/browser deletion transcript.

### T-CUST — Custody and audit events
- **T-CUST-001:** Precondition: event design ADR. Fixture: upload, preview, analysis, model, report, export, deletion and case action. Execution: compare expected event matrix with persisted events. Expected: all mandatory actions present once with stable correlation. Failure: missing/duplicate event. Issue OS-F-024. Artifact: event coverage report.
- **T-CUST-002:** Fixture: same action with actor A/B, bearer vs owner grant. Expected: actor kind/authorization mechanism captured without token leakage. Failure: secret stored or actor ambiguous. Issue OS-F-024/016. Artifact: redacted audit export.
- **T-CUST-003:** Fixture: altered event row/hash chain and reordered events. Expected: verifier detects local chain inconsistency; documentation states local admin threat boundary. Failure: tamper undetected or overstated external trust. Issue OS-F-024. Artifact: independent verifier output.
- **T-CUST-004:** Fixture: wall clock moved backward/forward; event timestamps + monotonic durations. Expected: order sequence remains unambiguous and skew flagged. Failure: chronology inferred from wall time alone. Issue OS-F-024/034. Artifact: clock test receipt.
- **T-CUST-005:** Fixture: expired evidence/temp workspace with API/worker offline then restarted. Expected: access denied immediately after expiry; cleanup occurs on restart/reconciliation. Failure: expired access accepted or cleanup semantics misreported. Issue OS-F-005. Artifact: retention timeline.
- **T-CUST-006:** Fixture: duplicate object with two live evidence refs, delete one, then second. Expected: bytes retained until last reference removed. Failure: premature deletion or leak. Issue OS-F-006. Artifact: refcount report.
- **T-CUST-007:** Fixture: SQLite DB with WAL activity and backup. Expected: supported backup procedure restores committed data; purge semantics documented for WAL/freelist/backups. Failure: incomplete restore or false secure-erasure claim. Issue OS-F-006/017. Artifact: restore/purge receipt.

### T-WRK — Retry, lease, cancellation and scheduling
- **T-WRK-001:** Fixture: injected transient child crash/timeout. Expected: typed retry decision, bounded backoff, new lease token and eventual terminal status. Failure: hot loop or retry permanent error. Issues OS-F-007/025. Artifact: attempt timeline.
- **T-WRK-002:** Fixture: permanent invalid evidence/checksum mismatch/unsupported recipe/model identity mismatch. Expected: no automatic retry; stage terminal with typed reason. Failure: repeated deterministic work or false no-finding. Issues OS-F-025/002. Artifact: failure classification table.
- **T-WRK-003:** Fixture: old worker paused past lease while new worker claims. Expected: old token rejected at every DB write. Failure: stale worker overwrites new result. Issue OS-F-007. Artifact: fencing matrix.
- **T-WRK-004:** Fixture: crash after child result but before DB persistence; crash after DB persistence before next stage. Expected: no duplicate finding, completed stage retained, retry deterministic. Issues OS-F-007/025. Artifact: recovery receipt.
- **T-WRK-005:** Fixture: sustained simultaneous analysis/report/benchmark arrivals. Expected: each eligible class has bounded wait under documented workload. Failure: starvation beyond agreed bound. Issue OS-F-008. Artifact: queue fairness report.
- **T-WRK-006:** Fixture: kill worker while counters are nonzero and queues all populated. Expected: replacement worker still services all classes fairly. Failure: restart-induced starvation or stuck work. Issues OS-F-008/034. Artifact: restart stress receipt.

### T-CANCEL
- **T-CANCEL-001:** Fixture: cancel queued analysis before claim. Expected: immediate CANCELLED, no child launched. Failure: work executes. Issue OS-F-033. Artifact: API+DB trace.
- **T-CANCEL-002:** Fixture: cancel during parser/model child. Expected: cancellation observed at documented checkpoint; child tree terminated and temp files removed. Failure: child continues or findings committed after cancel linearization. Issue OS-F-033/031. Artifact: process timeline.
- **T-CANCEL-003:** Fixture: cancel after stage result before DB commit. Expected: transactionally defined winner; no mixed terminal state. Failure: status/stages disagree. Issue OS-F-033/023. Artifact: race test log.
- **T-CANCEL-004:** Fixture: cancel concurrent with final analysis commit. Expected: exactly one terminal result according to linearization rule. Failure: CANCELLED with completed job or COMPLETED after acknowledged cancel. Issue OS-F-033. Artifact: concurrency trace.
- **T-CANCEL-005:** Fixture: report/benchmark cancellation semantics. Expected: report API accurately documents no cancellation endpoint today; benchmark cancellation remains distinct. Failure: UI offers unsupported action or state confusion. Issue OS-F-033. Artifact: endpoint contract test.

### T-PROC — Process containment
- **T-PROC-001:** Fixture: parser child spawns grandchild then times out. Expected: all descendants terminated on POSIX process-group strategy. Failure: orphan persists. Issue OS-F-031. Artifact: process tree snapshot.
- **T-PROC-002:** Fixture: Windows parser/model child spawns descendant then killed. Expected: Job Object/equivalent terminates entire tree on supported Windows profile. Failure: descendant survives. Issue OS-F-031. Artifact: Windows process tree receipt.
- **T-PROC-003:** Fixture: repeated timeout/output overflow/worker shutdown. Expected: no pipe thread, process handle, temp file or resident child leak. Failure: resource count grows. Issues OS-F-031/034. Artifact: leak test.
- **T-PROC-004:** Fixture: resource exhaustion and path/network probes. Expected: configured OS controls enforce boundaries; if not, profile remains blocked. Failure: child accesses unrelated files/network or exceeds resource cap. Issue OS-F-003/031. Artifact: security test report.

### T-MOD — Model qualification
- **T-MOD-001:** Fixture: valid/mismatched manifest, checkpoint, adapter, processor and qualification receipt. Expected: asset integrity state exact; no conflation with science. Failure: one Boolean reports full qualification. Issues OS-F-002/026. Artifact: four-axis state matrix.
- **T-MOD-002:** Fixture: golden reference images/runtime. Expected: parity result tied to exact hashes, runtime and recipe. Failure: parity passes with changed dependency or model artifact. Issue OS-F-026. Artifact: reproducibility receipt.
- **T-MOD-003:** Fixture: rights-cleared grouped independent cohorts. Expected: no source/parent leakage; metrics and CI reported per stratum. Failure: convenience split presented as independent. Issues OS-F-002/012/029. Artifact: locked evaluation report.
- **T-MOD-004:** Fixture: calibration and deployment profile review. Expected: scoped operating point approved separately from local parity and operational readiness. Failure: sigmoid interpreted as probability or model enabled beyond approved scope. Issue OS-F-002/026. Artifact: scientific/operational approval memo.

### T-FOR — Method qualification
- **T-FOR-001:** Fixture: each method's same input and pinned runtime. Expected: deterministic/repeatable output within documented tolerance. Failure: unexplained variance. Issues OS-F-011/028. Artifact: repeatability report.
- **T-FOR-002:** Fixture: independent implementation or hand-calculated small numeric fixture. Expected: correct math/algorithm. Failure: reference disagreement. Issue OS-F-028. Artifact: reference parity output.
- **T-FOR-003:** Fixture: matched camera/generated/edited images under JPEG, resize, crop, blur, noise and screenshot transformations. Expected: sensitivity/confounder report; no untested generalization claim. Failure: unreported class-specific error. Issues OS-F-011/028. Artifact: transformation matrix.
- **T-FOR-004:** Fixture: natural repeated textures and controlled copy-move edits with masks. Expected: localization precision/recall and false-match rate. Failure: correspondences described as confirmed manipulation. Issue OS-F-011. Artifact: localization evaluation.
- **T-FOR-005:** Fixture: JPEG known single/double encoding with aligned/misaligned grids and controls. Expected: method-specific error/limits; no exact save-count claim. Failure: natural content creates unsupported history claim. Issue OS-F-011. Artifact: compression study.
- **T-FOR-006:** Fixture: five-window/region/spatial/multiscale deterministic raster. Expected: units, coordinates, recipe and limits reproduce. Failure: residual/energy mislabeled sensor noise or attribution. Issues OS-F-011/028. Artifact: numeric fixture report.

### T-C2PA — Trust-policy history
- **T-C2PA-001:** Fixture: valid signature, invalid signature, valid binding, mismatched binding. Expected: signature and asset binding separate. Failure: one check masks another. Issue OS-F-027. Artifact: validation matrix.
- **T-C2PA-002:** Fixture: valid signature from signer trusted/untrusted under different root sets. Expected: signer trust is policy-scoped. Failure: global trust assumption. Issue OS-F-027. Artifact: trust-root replay.
- **T-C2PA-003:** Fixture: active manifest plus ingredient/history chain and unsupported assertion. Expected: active manifest and assertion scope explicit; unsupported data not silently omitted. Issue OS-F-027. Artifact: manifest history record.
- **T-C2PA-004:** Fixture: trusted/untrusted/unknown timestamp and revocation evidence; no-network policy. Expected: UNKNOWN remains unknown; no claim of live revocation check when network disabled. Issue OS-F-027. Artifact: timestamp/revocation report.
- **T-C2PA-005:** Fixture: report created under policy v1, then trust anchors/SDK/policy change. Expected: old report preserves old policy and trust decision. Failure: re-evaluation under current policy. Issues OS-F-010/027. Artifact: historical replay.

### T-DATA / T-BEN / T-REPRO
- **T-DATA-001:** Fixture: dataset manifest with parent IDs, rights/consent/label provenance. Expected: preflight QA and curator rights review are separate approvals. Failure: similarity pass implies rights/independence. Issues OS-F-012/029. Artifact: dataset governance receipt.
- **T-DATA-002:** Fixture: near-duplicate images, transformed siblings and shared source parent across splits. Expected: leakage grouping rejects split. Failure: related images cross locked split. Issue OS-F-029. Artifact: leakage audit.
- **T-DATA-003:** Fixture: locked confirmation cohort and blind labels. Expected: immutable access/split protocol; no threshold tuning on test. Failure: test leakage. Issue OS-F-012/029. Artifact: locked-set audit.
- **T-BEN-001:** Fixture: benchmark job killed after prediction before row commit. Expected: row retry idempotent and fenced. Issue OS-F-013. Artifact: row replay receipt.
- **T-BEN-002:** Fixture: cancellation/restart during dataset iteration. Expected: explicit cancelled/resumable terminal semantics, no duplicate rows. Issue OS-F-013/025. Artifact: benchmark state trace.
- **T-BEN-003:** Fixture: frozen spec, metrics code and model hashes. Expected: exact metric replay and positive-class semantics. Failure: metric drift or wrong class. Issue OS-F-013. Artifact: metric parity receipt.
- **T-REPRO-001:** Fixture: historical analysis config and model/forensic manifests. Expected: reconstruct identity/recipe versions. Failure: mutable latest config substituted. Issue OS-F-030. Artifact: replay manifest.
- **T-REPRO-002:** Fixture: same analysis in pinned clean environment. Expected: exact deterministic outputs or documented tolerance for nondeterministic values. Issue OS-F-030. Artifact: cross-environment replay.
- **T-REPRO-003:** Fixture: historical report. Expected: byte-stable or semantically stable render according to stated guarantee. Failure: current renderer changes old report silently. Issue OS-F-030. Artifact: report replay diff.

### T-RPT / T-API / T-AUTH / T-SEC / T-OPS / T-PERF / T-HUM / T-UIFUNC / T-OBS
- **T-RPT-001:** Preconditions: terminal FAILED/PARTIAL/CANCELLED analyses. Expected: report visibly enumerates exact incomplete/failed stages and no success implication. Issue OS-F-014. Artifact: PDF/JSON text assertions.
- **T-RPT-002:** Fixture: report snapshot with missing finding/reference IDs. Expected: rejected before queue. Issue OS-F-014. Artifact: API error receipt.
- **T-RPT-003:** Fixture: renderer timeout, transient process unavailable, permanent snapshot mismatch, attempts exhausted. Expected: retry only eligible classes; terminal ERROR on exhaustion. Issues OS-F-014/025. Artifact: retry trace.
- **T-RPT-004:** Fixture: report READY then source evidence delete. Expected: FK cascade/404 behavior matches UI and docs. Issue OS-F-023. Artifact: browser/API transcript.
- **T-RPT-005:** Fixture: malicious reviewer note, long unicode, malformed snapshot. Expected: escaped plain text, bounded render, no HTML/network resource loading. Issue OS-F-018. Artifact: adversarial PDF check.
- **T-RPT-006:** Fixture: disk full and renderer descendant. Expected: no corrupt READY artifact; cleanup and retry state correct. Issue OS-F-018/031. Artifact: disk/process report.
- **T-API-001:** Fixture: fresh DB and every supported prior schema. Expected: migration ledger/FK/integrity pass. Issue OS-F-015. Artifact: migration matrix.
- **T-API-002:** Fixture: concurrent API and worker startup plus interrupted migration. Expected: serialized migration, no partial schema. Issue OS-F-015. Artifact: startup race log.
- **T-API-003:** Fixture: regenerated OpenAPI/TS with added enums/identity fields. Expected: no drift; frontend exhaustive switch handles all states. Issue OS-F-015/032. Artifact: contract diff.
- **T-AUTH-001:** Fixture: owner A/B and evidence bearer. Expected: no cross-owner evidence/case/report/dataset access. Issue OS-F-016. Artifact: auth matrix.
- **T-AUTH-002:** Fixture: idle/absolute expiry, revoked key, CSRF/origin mismatch. Expected: deny and clear client private state. Issue OS-F-016/032. Artifact: session matrix.
- **T-AUTH-003:** Fixture: concurrent revocation during active report/download. Expected: documented authorization linearization and no subsequent access. Issue OS-F-016. Artifact: race trace.
- **T-SEC-001:** Fixture: malformed/polyglot/decompression bomb and huge dimensions. Expected: bounded typed rejection; no original mutation. Issue OS-F-003. Artifact: adversarial corpus.
- **T-SEC-002:** Fixture: path traversal, symlink race, temp collision. Expected: no write/read outside data root. Issue OS-F-003. Artifact: filesystem probe report.
- **T-SEC-003:** Fixture: OS sandboxed parser/model/renderer. Expected: only intended paths/resources available. Issue OS-F-003. Artifact: sandbox proof.
- **T-SEC-004:** Fixture: sustained upload/request burst across owner scopes. Expected: quota/rate limits and backpressure. Issue OS-F-004. Artifact: abuse test.
- **T-SEC-005:** Fixture: slow chunked upload, disconnect, proxy body truncation. Expected: bounded memory, timeout, quarantine cleanup. Issue OS-F-021. Artifact: upload stress report.
- **T-OPS-001:** Fixture: active WAL DB and backup. Expected: backup includes committed WAL content and restores. Issue OS-F-017. Artifact: restore receipt.
- **T-OPS-002:** Fixture: DB/WAL/disk pressure and checkpoint. Expected: safe bounded behavior, no false successful deletion. Issues OS-F-006/017. Artifact: WAL lifecycle report.
- **T-PERF-001:** Fixture: declared representative still-image cohort, fixed hardware/runtime. Expected: repeatable stage timings and median/p90/p95. Issue OS-F-019. Artifact: performance report.
- **T-PERF-002:** Fixture: mixed queue and model cold/warm workloads. Expected: queue age, CPU/RSS/disk and fairness measured. Issues OS-F-008/019. Artifact: capacity baseline.
- **T-PERF-003:** Fixture: long report, deep diagnostics, disk pressure. Expected: bounded resource behavior and no semantic drift. Issue OS-F-019. Artifact: resource profile.
- **T-HUM-001:** Fixture: first-time readers with completed/partial/failed/conflicting reports. Expected: users correctly distinguish observation, declaration, signer trust, model signal and uncertainty. Issue OS-F-020. Artifact: comprehension study.
- **T-HUM-002:** Fixture: exported PDFs with screen reader/tag/accessibility tooling. Expected: documented accessibility findings and remediation. Issue OS-F-020. Artifact: accessibility report.
- **T-UIFUNC-001:** Fixture: all API analysis/stage/report status values. Expected: UI maps each state to exact label/reason, no inferred completion. Issue OS-F-032. Artifact: browser state matrix.
- **T-UIFUNC-002:** Fixture: API 401/403/404/409/413/415/422/429/5xx. Expected: useful typed message, retryability and no leaked internals. Issue OS-F-032. Artifact: error UX transcript.
- **T-UIFUNC-003:** Fixture: stale poll response after switching evidence/analysis. Expected: stale data not overwrite selected investigation. Issue OS-F-032. Artifact: browser race log.
- **T-UIFUNC-004:** Fixture: offline/reconnect while analysis/report runs. Expected: loading/pending state recovers without duplicate request. Issue OS-F-032. Artifact: network E2E.
- **T-UIFUNC-005:** Fixture: evidence deleted while report view open. Expected: clear unavailable state and purge private view. Issues OS-F-006/032. Artifact: browser deletion flow.
- **T-OBS-001:** Fixture: jobs of all types with known injected durations/failures. Expected: queue age/depth/attempt and stage metrics correlate by stable IDs. Issue OS-F-034. Artifact: telemetry sample.
- **T-OBS-002:** Fixture: child timeout, crash, output overflow and process cleanup. Expected: orphan count and cleanup outcome visible without sensitive path/token. Issue OS-F-034. Artifact: process telemetry.
- **T-OBS-003:** Fixture: clock jump, disk low/full, WAL growth. Expected: skew/resource alert and explicit degraded readiness. Issue OS-F-034. Artifact: ops telemetry.
- **T-OBS-004:** Fixture: restart with pending analysis/report/benchmark. Expected: queue age, retries and recovery are visible and not reset as if new. Issues OS-F-008/034. Artifact: restart telemetry.

## 5. Test environment and execution

### Required environments
1. **Fast deterministic backend:** Python 3.12, locked dependencies, isolated \`.data/pytest-<unique>\`.
2. **Real model backend:** exact ML environment, manifest/weights/adapter/processor hashes and qualification receipts; report as separate run.
3. **Browser E2E:** API + worker + Next.js local services; test real API/worker integration; report viewport but do not treat visual checks as functional proof.
4. **Windows process tests:** supported Windows local profile; verify descendant cleanup.
5. **POSIX process tests:** only if POSIX is a declared supported profile; verify process-group cleanup.
6. **Scientific cohort environment:** rights-cleared independent dataset, frozen protocol, blinded/locked confirmation, independent reviewer.
7. **Performance environment:** fixed hardware/runtime, representative cohort, controlled concurrency and repeated samples.

### Repository commands (from README/AGENTS)
\`\`\`powershell
.\\.venv\\Scripts\\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-second-pass
.\\.venv\\Scripts\\python.exe -m ruff check services scripts
.\\.venv\\Scripts\\python.exe -m scripts.export_openapi
npm.cmd --prefix apps/web run contracts
npm.cmd --prefix apps/web run typecheck
npm.cmd --prefix apps/web run build
npm.cmd --prefix apps/web run test:e2e
\`\`\`
Run real-model tests only with the exact qualified ML environment and assets. Do not count skipped real-model tests as model qualification.

## 6. Release gates

- **BASE-0:** exact main SHA, reproducible baseline, test/receipt reconciliation.
- **ID-1:** canonical identity ADR and historical alias compatibility.
- **CUST-1:** custody event completeness and integrity export.
- **INV-1:** analysis/stage/assessment/report lifecycle consistency.
- **RETRY-1:** failure taxonomy, backoff, fencing and retry exhaustion.
- **SCI-1 / METHOD-1 / MODEL-1:** scientific method/model qualification for explicitly scoped use.
- **C2PA-1:** trust policy versioning and historical replay.
- **API-1 / AUTH-1:** contracts, migrations and private authorization.
- **BEN-1 / DATA-1:** benchmark reproducibility, rights and dataset lineage.
- **RPT-1:** report snapshot, error, history and incomplete execution semantics.
- **SEC-1..3 / PROC-1:** process containment, abuse limits, backup and adversarial security.
- **OPS-1 / OBS-1 / PERF-1:** backup/restore, WAL, telemetry and measured workload.
- **HUMAN-1 / UXFUNC-1:** comprehension, accessibility and frontend/API consistency.
- **FINAL:** independent reviewer approves selected release profile.

Any P0/P1 issue blocks that release profile. A skipped required test is a failed gate unless an equivalent independently reviewed proof is approved.
