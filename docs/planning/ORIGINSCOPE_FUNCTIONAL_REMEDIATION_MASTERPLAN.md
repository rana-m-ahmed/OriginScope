# OriginScope — Functional Remediation & Engineering Masterplan

**Audit baseline:** \`main\` at \`c905fedaaf39a684293e713b5caa4e6c82577bb9\`  
**Audit date:** 2026-12-19  
**Scope:** Functional architecture, investigation lifecycle, evidence custody, scientific validity, model identity, reliability, trust policy, API/frontend consistency, security and operations.  
**Status:** Planning only. No application source, model manifest, database schema, weights, dependency, workflow or runtime configuration was modified. No tests were executed in this audit.

> The repository head was read from \`refs/heads/main\` and exactly matches the user-supplied SHA. All source findings below are anchored to that commit. Recheck the head before implementation.

## 1. Executive decision

OriginScope is an evidence-first local investigation workbench, not a binary AI detector. The existing modular monolith, FastAPI/Pydantic API, SQLite/WAL store, durable single-node worker, local model adapters, forensic measurement modules, immutable report snapshots and Next.js client are worth preserving.

The previous plan was too generic in four areas: it treated the analysis pipeline as the entire investigation lifecycle; it did not sufficiently distinguish product model identity from asset/parity/scientific qualification; it did not formalize the audit-event coverage gap; and it did not map every issue to a real test and a proposed test specification. This revision corrects those omissions.

### 1.1 Current release classification

Preserve **READY_PRIVATE_DEMO**. The latest readiness document says this is the status on the tested local machine, not public-release readiness. It reports a latest full real-model backend run of 180 tests and older historical runs with different counts; these are dated receipts, not tests rerun during this planning pass. The feature matrix separately records integration-verified intake/custody, fenced queue, CF-224 parity, generated contracts, C2PA validation, reports, private workspace and benchmark workflows, while scientific calibration, independent dataset, hosted identity, quotas, complete OS sandboxing and representative performance remain blocked/deferred.

No status is upgraded by this plan. No test result is claimed for the current audit.

### 1.2 Source-confirmed architecture facts

- \`services/api/app/analysis.py\` creates a new immutable analysis configuration snapshot, stores its hash, stage rows and durable job intent in one DB transaction. Quick and Deep create different stage/config sets.
- Analysis states are \`QUEUED\`, \`RUNNING\`, \`COMPLETED\`, \`PARTIAL\`, \`FAILED\`, \`CANCELLED\`; stage states include \`QUEUED\`, \`RUNNING\`, \`COMPLETED\`, \`UNSUPPORTED\`, \`NOT_APPLICABLE\`, \`ERROR\`, \`CANCELLED\`.
- \`Worker.execute\` finalizes as COMPLETED only when every stage is COMPLETED or NOT_APPLICABLE; PARTIAL when at least one stage completed; otherwise FAILED. A detector being unsupported or failing does not erase successful independent observations.
- \`Assessment.status\` is currently the literal \`INSUFFICIENT_EVIDENCE\`; it is an evidence sufficiency label, not the job lifecycle status.
- \`POST /v1/analyses/{id}/cancel\` sets \`cancel_requested\`; queued work is cancelled immediately, running work observes cancellation at worker checkpoints.
- \`create_report\` rejects only QUEUED/RUNNING analyses, validates finding/reference links, and can therefore admit terminal PARTIAL or FAILED analyses. This is safe only if report language clearly shows empty/failed/incomplete coverage and never suggests a successful forensic examination.
- Report jobs use QUEUED/RUNNING/READY/ERROR, leases and bounded attempts. Rendering is read-only from a frozen snapshot. There is no report-cancel endpoint in the inspected route set.
- Evidence authorization is capability-based with owner grants; evidence rows have expiry/retention fields and cascade to analyses/reports. Evidence lifecycle is derived from timestamps, grants and row existence, not a first-class evidence-state enum.
- The current \`audit_events\` schema is only \`id, object_id, action, at\`. Observed writes include evidence accepted/deleted and analysis queued/finalized. Case events are a separate event stream. This is not a complete actor/configuration/authorization/tool-provenance custody ledger.
- \`model_registry.py\` calls a model \`QUALIFIED_LOCAL_ASSET\` when a qualification receipt, manifest hash, adapter hash, required local files and parity tolerance pass. That is asset/runtime parity admission, not scientific validation.
- \`forensic_policy.snapshot\` freezes ExifTool and C2PA SDK/adapter/trust-anchor identities, policy ID and settings with an analysis. C2PA remote manifest and OCSP fetch are disabled in the current local profile.
- \`services/worker/processes.py\` uses bounded subprocess execution and kills the direct child on timeout/output overflow; its own docstring says this is not a complete OS sandbox. The resident model runtime has a separate bounded JSON channel.
- \`evidence.py\` streams raw request bytes with byte/time limits, fsyncs the quarantine file, decodes a sanitized preview in a bounded child, verifies content type and original digest, and uses SQLite transactions/refcounts/reconciliation. Physical secure erasure and backup purge are explicitly not promised.
- Existing tests are substantial and real: backend \`test_analysis.py\`, \`test_evidence.py\`, \`test_recovery.py\`, \`test_reports.py\`, \`test_verdict.py\`, \`test_dual_detectors.py\`, \`test_resident_runtime.py\`, etc.; browser E2E files cover Quick Check, report reader, workspace, session and temporary workspace. A test file touching a module is not proof that every requirement in that module is covered.

## 2. Architecture principles and non-goals

### Preserve
1. Modular monolith + one local worker + SQLite/WAL for the current private single-node product.
2. Pydantic as the API contract source; regenerate OpenAPI and TypeScript after contract changes.
3. Original-byte preservation, SHA-256 object identity, scoped bearer capabilities and private owner grants.
4. Immutable per-analysis config and per-report snapshots; append-only policy/version evolution.
5. Stage-level failure isolation and finding-linked interpretation.
6. Official model adapters, pinned preprocessing and manifests; no silent model substitution.
7. No-network image processing by default and no upload of user images to external model services.

### Explicit non-goals
- No UI/UX redesign, visual refresh, navigation/typography/motion work or report art-direction change. Functional frontend behavior and state rendering are in scope.
- No replacement of SQLite, worker, queue or modular monolith without measured limits and an ADR.
- No Docker requirement; root AGENTS.md and README explicitly state local virtual environments and no Docker requirement.
- No PRNU/CFA/resampling/splicing implementation commitment merely because it appears in research literature.
- No hosted identity, multi-host queue, public deployment or forensic certification implied by the local-demo plan.
- No retraining, threshold tuning, model architecture changes, precision changes or preprocessing changes as part of detector naming.

## 3. Priority and evidence labels

| Priority | Definition |
|---|---|
| P0 | Demonstrated evidence corruption, unauthorized disclosure, stale-writer mutation or scientifically dangerous false assertion |
| P1 | Core lifecycle, custody, identity, policy, report or security correctness required for the target release profile |
| P2 | Material verification/operational gap or qualification work |
| P3 | Measurement, observability, efficiency or maintainability |
| P4 | Research opportunity / optional capability |

Each issue also carries an issue type: **Confirmed defect**, **Architectural risk**, **Verification gap**, **Qualification gap**, **Research opportunity**, or **User-requested change**. “Confirmed defect” is reserved for reproduced behavior. A source-level design limitation is not automatically a runtime defect.

Confidence:
- **Source-confirmed:** directly visible in code/schema.
- **Receipt-confirmed:** explicitly stated by dated repository audit/receipt.
- **Reproduction required:** plausible risk, no observed failure asserted.
- **Research required:** evidence base or feasibility not yet established.

## 4. G0 — Baseline and source-of-truth reconciliation

Record exact main SHA, clean working tree, local OS/runtime, Python/Node versions, lock hashes, model assets/receipt hashes, database migration ledger, optional dependencies, environment flags and test command outcomes. Reconcile README, AGENTS.md, ARCHITECTURE_AS_BUILT, FINAL_RELEASE_READINESS, SECURITY_AND_PRIVACY_AUDIT and FEATURE_STATUS_MATRIX. Keep historical receipts as history; never merge test totals from different dates.

Inspect all tests' assertions and fixtures to distinguish:
- real model vs stub/fixture adapter;
- local integration vs unit-only;
- model-disabled vs model-enabled;
- normal execution vs crash/recovery;
- API contract vs browser presentation;
- development benchmark vs independent locked evaluation.

**Exit:** reproducible baseline receipt and source-to-claim reconciliation. No code edits in this package.

## 5. G0.5 — Detector identity architecture and ADR

### 5.1 Required identity dimensions

Identity must be structured, not one mutable display string:

| Dimension | CF | FVT-639 |
|---|---|---|
| Product display name | CF | FVT-639 |
| Canonical product ID | \`cf\` (proposed; ADR approval required) | \`fvt-639\` (proposed; ADR approval required) |
| Upstream model identity | OwensLab \`commfor-224\` | OriginScope team detector; exact team artifact lineage |
| Backbone / architecture | Exact architecture as declared by upstream manifest/model card; do not infer from product name | DINOv3-L / ViT-L/16 backbone as declared by manifest |
| Checkpoint identity | Exact upstream checkpoint revision + weights SHA-256 | Exact backbone checkpoint revision + backbone SHA-256 |
| Adapter/head identity | Explicitly none unless upstream source says otherwise | LoRA adapter/head revision + SHA-256 |
| Preprocessing recipe | Official OwensLab native processor, pinned and unchanged | Five native 256 px crops and exact processor recipe, pinned and unchanged |
| Model version | Product registry version distinct from upstream revision | Product registry version distinct from backbone/adapter revision |
| Qualification state | Independent dimensions below | Independent dimensions below |
| Historical aliases | \`soko-786\`, \`commfor-224\` as appropriate to their actual old meanings | \`dinov3l-lora\` |

Never treat \`soko-786\`, \`commfor-224\` and \`cf\` as interchangeable upstream identities. The first was the former product display identity; the second is upstream model identity; the third is the proposed canonical product ID. Likewise, \`dinov3l-lora\` is a legacy internal identifier, not the new product identity.

### 5.2 Four independent qualification axes

1. **Asset integrity:** manifest, checkpoint, adapter, processor, license/source and hashes are present and match.
2. **Implementation parity:** pinned adapter/runtime/preprocessing reproduces the reference outputs within declared tolerance on golden fixtures.
3. **Scientific qualification:** independent rights-cleared datasets, leakage controls, subgroup/processing robustness, operating characteristics, uncertainty and independent review support a stated use.
4. **Operational deployment qualification:** resource bounds, runtime/OS, process containment, monitoring, recovery and deployment profile are approved.

Suggested qualification progression (four axes remain separate; do not collapse into one Boolean):

\`UNVERIFIED → ASSET_INTEGRITY_PASSED → IMPLEMENTATION_PARITY_PASSED → SCIENTIFIC_EVALUATION_PENDING → SCIENTIFICALLY_QUALIFIED_FOR_SCOPED_USE → OPERATIONALLY_QUALIFIED_FOR_PROFILE\`

Any axis can move to \`FAILED\`, \`EXPIRED\`, \`REVOKED\` or \`SUSPENDED\`; a new manifest/runtime/processor changes the relevant qualification and requires re-evaluation. \`SCIENTIFICALLY_QUALIFIED_FOR_SCOPED_USE\` must name the task, cohort, operating point, strata, known limitations and policy. It must not imply universal AI-origin accuracy.

### 5.3 Migration invariants
- New records write canonical product ID plus full upstream/checkpoint/adapter/preprocessing identity.
- Existing analyses, findings, benchmark specs, report JSON/PDF/ZIP and historical aliases remain byte/semantically unchanged.
- Old records are resolved through a read-only alias map. Never bulk rewrite immutable snapshots.
- Preserve manifest and model asset hashes, source/license, score direction, model order, preprocessing, crop selection, thresholds and outputs.
- Model cards must expose the four qualification axes, not mislabel parity as scientific qualification.
- Update API contracts, generated TS, UI labels and report projections from one registry contract.
- Dual-read legacy / single-write canonical migration, rollback by reverting canonical writes while retaining alias readers.

**Exit:** approved ADR; identity matrix; alias test matrix; pre/post hashes and golden inference parity receipt.

## 6. G1 — Evidence integrity and custody

### 6.1 Existing mechanisms to preserve
\`evidence.py\` already streams raw bytes, enforces byte and upload time limits, hashes the original, runs image decode in a timeout child, checks media-type agreement, writes sanitized previews, tracks shared object refcounts, records acceptance/deletion events and reconciles expired/orphan objects. \`test_evidence.py\` covers JPEG/PNG/WebP, original/preview hashes, duplicate refcounts, token isolation, idempotency, malformed media, limits and expiry/orphan cleanup.

Do not replace these with a new storage or event subsystem by default.

### 6.2 Custody event coverage
The existing \`audit_events(id, object_id, action, at)\` is intentionally minimal. It does not currently store actor/service, evidence digest, config/tool version, authorization decision/context, related analysis, outcome detail, clock source or event-chain integrity. Existing writes observed:
- \`EVIDENCE_ACCEPTED\` and \`EVIDENCE_DELETED\` in evidence lifecycle;
- \`ANALYSIS_QUEUED\` and \`ANALYSIS_COMPLETED/PARTIAL/FAILED\` in analysis lifecycle;
- case-specific \`case_events\` for case actions (separate stream).
Do not assert that every stage, report, model call, C2PA trust evaluation, export or benchmark action is covered.

Proposed custody/audit event envelope (additive design; schema change only after ADR):
- event UUID and monotonic per-object sequence;
- event type and schema version;
- actor kind + pseudonymous actor/service ID;
- evidence ID and original SHA-256 (where retained/authorized);
- action and outcome/reason code;
- UTC wall-clock timestamp + monotonic duration/clock source + observed clock skew;
- config hash, tool/model/adapter/recipe version and manifest hash;
- analysis/stage/report/benchmark/case correlation IDs;
- authorization mechanism and decision, never raw bearer token;
- predecessor hash / event hash and export verification metadata.
Avoid storing image bytes, raw EXIF/GPS, secrets, arbitrary notes or sensitive content in event records.

Tamper evidence is not the same as tamper prevention: a local administrator controlling both DB and hash key can rewrite a local chain. Define the threat model. An independent signed export/checkpoint or separately controlled key/storage is required before claiming independently tamper-evident custody.

### 6.3 Failure and retention
Test crash points between quarantine write, fsync, preview generation, object rename, DB transaction, refcount increment and cleanup. Verify recovery under WAL restart and concurrent upload/delete. Expiry immediately blocks authorization; physical cleanup may wait for startup/worker reconciliation. Logical deletion does not guarantee erasure from SQLite WAL/freelist/backups.

**Exit:** event coverage map, custody crash matrix, digest/refcount invariants, verified export procedure and accurate deletion semantics.

## 7. G1.5 — Investigation lifecycle and domain consistency

This package formalizes the investigation as a domain aggregate over existing evidence, analysis revisions, stage outcomes, assessments and report snapshots. It does not require a new “investigation engine” or schema until a concrete need is proven.

### 7.1 Domain entities
- **Evidence object:** immutable bytes addressed by digest; access/retention state is derived from evidence row, expiry, grants and object references.
- **Analysis revision:** one immutable request/config/mode/model/policy snapshot and its own stage/job outcomes.
- **Stage execution:** one named check within one analysis revision.
- **Assessment projection:** deterministic API-time interpretation of findings + stages + policy; currently status is always \`INSUFFICIENT_EVIDENCE\`.
- **Report revision:** immutable snapshot of a terminal analysis plus report policy/reader document and optional human case context.
- **Investigation grouping:** currently implicit through evidence/analysis/case relationships; there is no confirmed first-class investigation aggregate or Quick-to-Deep parent link. Do not invent one without approved product semantics.

### 7.2 Explicit state models

**Evidence access/lifecycle (derived, not persisted enum today):**

\`QUARANTINED → ACCEPTED_ACTIVE → EXPIRED_OR_REVOKED → RECONCILED/UNREFERENCED\`

- QUARANTINED: upload temp file only; not available for analysis.
- ACCEPTED_ACTIVE: original row and stored object ref exist; token or owner grant authorizes access.
- EXPIRED: access denied when expiry/retention cutoff passes; cleanup can be later.
- REVOKED/DELETED: explicit deletion removes evidence row and cascades analyses/reports; shared content bytes remain while live object references remain.
- RECONCILED: no live DB reference; original/preview/quarantine object may be removed.
- Do not call this secure erasure. Existing row schema does not encode all these states explicitly.

**Analysis revision:**

\`QUEUED → RUNNING → {COMPLETED | PARTIAL | FAILED | CANCELLED}\`

- COMPLETED: every requested stage is COMPLETED or NOT_APPLICABLE.
- PARTIAL: at least one stage COMPLETED, but one or more other stages are ERROR/UNSUPPORTED/CANCELLED or otherwise not successful.
- FAILED: no stage completed successfully, or retry exhaustion marks job/analysis failed.
- CANCELLED: explicit cancellation wins at a safe checkpoint; already completed independent findings may remain visible but cancellation is terminal and must be explicit.
- No transition from terminal to RUNNING. Retry creates a new job attempt within the same revision only while lease policy permits; explicit reanalysis creates a new analysis revision/config snapshot.
- Current idempotency behavior: same evidence + same idempotency key returns prior analysis if mode matches; same key with different mode conflicts. Without key, each call creates a distinct analysis.

**Stage execution:**

\`QUEUED → RUNNING → {COMPLETED | UNSUPPORTED | NOT_APPLICABLE | ERROR | CANCELLED}\`

- COMPLETED requires a validated output or an explicit successful no-finding observation.
- NOT_APPLICABLE means method preconditions do not apply (e.g. JPEG-only method on PNG); not a negative result.
- UNSUPPORTED means capability/dependency/recipe is unavailable or unsupported; not a negative result.
- ERROR means execution/integrity/protocol failed; not a negative result.
- CANCELLED means work stopped due to request cancellation.
- No silent conversion of timeout, missing model, unsupported format or exception into zero score/no finding.

**Assessment projection:**
- PENDING while analysis is QUEUED/RUNNING.
- FINAL projection is derived from terminal status + findings + stage coverage + frozen verdict/interpretation policy.
- The API schema currently hardcodes \`Assessment.status = INSUFFICIENT_EVIDENCE\`. Keep this meaning distinct from lifecycle completion. Do not replace it with COMPLETED/PARTIAL or claim sufficient forensic evidence merely because a worker completed.
- Claims, verdict and panels must only reference persisted successful findings and applicable references. Stage failures are coverage gaps, never negative evidence.

**Report eligibility:**
- Current code permits reports for any terminal analysis, including FAILED/CANCELLED, after link validation.
- Recommended contract: report may be generated for terminal revisions, but report must label zero-findings/all-failed/cancelled reports as an incomplete execution record, not a completed examination. If product chooses to disallow empty reports, make that a separately approved contract change.
- Report eligibility requires terminal analysis, immutable config and finding/reference validation; case notes require owner authorization and are human statements, not automated findings.

**Report generation:**

\`QUEUED → RUNNING → {READY | ERROR}\`

- READY only after snapshot hash, PDF validity, JSON and detached artifact receipt are committed under active lease.
- ERROR has typed reason and retry eligibility; exhausted attempts terminal.
- Snapshot is immutable even when renderer fails; retry renders same snapshot, not new analysis.
- No report cancellation endpoint currently observed. Do not imply user cancellation exists.

**Cancellation:**
- Analysis cancel is idempotent while QUEUED/RUNNING; queued cancellation immediate, running cancellation observed at stage boundaries/explicit model/deep checkpoints.
- Cancellation race with final commit must resolve transactionally: terminal completion wins only if committed before cancel request; otherwise CANCELLED. Define and test.
- Report cancellation is not currently exposed. If later added, specify cancellation vs already committed READY artifact.

**Retry:**
- A worker retry is an execution attempt, not a new analysis revision.
- Only transient process/host/dependency failures and lease loss are retryable.
- Invalid evidence, checksum mismatch, unsupported method, changed model identity/runtime/qualification and deterministic schema/contract errors are not retryable without changed inputs/config.
- Retry must preserve successful completed stages/findings and not duplicate persisted findings.

**Reanalysis:**
- Quick and Deep are separate analysis revisions. Deep is not an in-place upgrade of Quick; they have distinct frozen stage/config snapshots. Current code does not record an explicit parent revision relationship.
- Reanalysis after new model qualification/policy/recipe creates a new revision. Preserve old outputs and clearly compare revisions; never silently mutate an earlier analysis.
- If grouping revisions into a user-facing investigation is approved, add stable investigation ID + parent/revision relationship via additive migration and define evidence retention/cascade behavior first.

**Historical retrieval:**
- Historical reports are immutable and use frozen report schema/reader policy/model identity/verdict policy.
- Historical analysis retrieval is capability-dependent and currently cascades with evidence deletion. This differs from report snapshot immutability: deletion removes reports through FK cascade. Do not promise reports survive evidence deletion.
- Historical trust/model policy must be rendered from its snapshot, never current config.

### 7.3 Quick/Deep and partial-result rules
1. Quick and Deep are different frozen analysis configs; do not merge findings or present their stage counts as one execution.
2. Deep includes optional CPU diagnostics and stability probes only when dependencies/recipe are enabled at analysis creation. Missing dependencies become explicit unsupported/error states.
3. A model stage being blocked or timing out does not invalidate integrity, metadata, C2PA or technical findings.
4. Four transformed model views are repeated views of one image, not four independent observations or votes.
5. If no stages complete, status FAILED; if any complete, PARTIAL; do not let a high number of unavailable stages be hidden by a single successful stage.
6. Assessment always explains coverage and limitations; “analysis completed” must not be displayed as “image authenticated.”
7. Report must enumerate every requested stage with exact terminal state, reason code and whether it contributed a finding.
8. Frontend must distinguish job state, stage state, assessment sufficiency and report state. Avoid one generic “complete” badge.
9. Reanalysis should preserve prior revisions and display what changed: mode, model identities, recipes, policy IDs and stage coverage.

### 7.4 Contradiction and gap audit
| Boundary | Current source behavior | Required consistency rule |
|---|---|---|
| Backend vs API analysis | API returns status + stages + findings + synthesized Assessment | Keep run lifecycle separate from assessment status; validate exact enum projection |
| Backend vs frontend | Browser polls/reads analysis; tests cover quick flow, workspace and report reader | Frontend must not infer completion from finding count or request 202; render status enum and stage reasons directly |
| Quick vs Deep | Separate config and stage list | Separate revision; no implicit merge or upgrade |
| Partial vs verdict | Verdict and summary receive findings/status/stages | Unsupported/error/cancelled stage is coverage gap; never negative evidence |
| Terminal vs report eligibility | All terminal statuses can queue reports | Report label must distinguish completed, partial, failed, cancelled |
| Report job vs analysis job | Separate leases/statuses | Report READY must not alter analysis state; report ERROR must not change analysis findings |
| Evidence delete vs history | FK cascade deletes analyses/reports | UI and docs must say deletion removes linked history/artifacts, not only original bytes |
| Historical report vs current policy | Snapshot stores policy/projection | Render exact frozen policy/model identity; never recompute under latest code |
| Assessment.status vs lifecycle | Assessment literal INSUFFICIENT_EVIDENCE | Do not present as a job failure; define as evidence-sufficiency conclusion |

**Exit:** approved domain state chart, API/frontend/report contract matrix, Quick/Deep revision semantics, cancellation/retry race tests and historical retrieval policy.

## 8. G2 — Worker reliability and failure taxonomy

### 8.1 Failure classes and retry policy

| Failure class | Examples / current codes | Retry? | Required behavior |
|---|---|---:|---|
| Process crash | child exits, killed worker, host restart | Yes, bounded | Reclaim after lease; new fencing token; terminate/reconcile orphan child |
| Lease expiry | worker stalls past lease | Yes, bounded | Stale token cannot persist; requeue only eligible job |
| Parser timeout | \`PARSER_TIMEOUT\`, decode timeout | Usually yes once policy-approved; bounded | Kill process tree; stage ERROR with typed code; preserve other findings |
| Transient dependency failure | temporary executable/IO unavailable | Yes, bounded | classify only known transient codes; exponential backoff with jitter |
| Permanent processing error | malformed parser output, unsupported recipe, invalid schema | No | terminal stage ERROR/UNSUPPORTED; no blind retry |
| Invalid evidence | checksum mismatch, malformed/unsupported input | No | fail closed; revoke/quarantine as policy dictates; preserve audit |
| Model qualification failure | manifest/weights/adapter/runtime mismatch | No | detector BLOCKED/ERROR; no automatic fallback to another model |
| Cancellation | user requested, cancellation observed | No | terminal CANCELLED; kill child and clean temp files |
| Report-renderer failure | timeout, malformed PDF, renderer unavailable | selective | retry only transient process/timeout/output failures; snapshot mismatch is permanent |
| Resource exhaustion | disk full, memory/CPU budget | conditional | distinguish transient capacity from deterministic oversized input; backpressure and telemetry |

Current code already bounds analysis attempts and report attempts; benchmark jobs also lease/fence. Report retry currently retries a selected set of parser/process/artifact errors. Do not replace these blindly. First map exact code→classification and identify gaps.

### 8.2 Retry algorithm requirements
- Attempts have stable attempt ID, job ID, worker ID, lease token, start/finish, failure code and retry decision.
- Backoff: exponential with bounded cap and jitter; store next eligible time. No tight retry loop.
- Maximum attempts are explicit per job class and configurable only through reviewed config.
- Retry idempotency: stable finding IDs and unique DB constraints; report snapshot hash unchanged; benchmark row key stable.
- Fencing token checked at every persistence boundary, including heartbeat/lease renewal, stage result, finding insert, report artifact commit, benchmark row and metrics finalization.
- Cancellation checked before launch, between stages, before persistence and after child return.
- Process cleanup includes descendants/process groups, stdout/stderr drain threads, pipe closure and temporary-file cleanup. Direct \`Popen.kill()\` is not proof that descendants are terminated.
- On Windows use a tested Job Object or equivalent process-tree strategy; on POSIX use process groups/session and group termination. Keep platform-specific implementation as a proposal pending support matrix.
- Enforce CPU, memory, file descriptor, disk and wall-clock budgets where OS facilities permit. Timeout alone is not containment.
- Worker shutdown is graceful: stop claiming, finish/cancel current stage according to policy, release/expire leases, terminate child trees, close DB handles and leave temp files reconcilable.

### 8.3 Queue starvation and restart
Current scheduler interleaves analyses, reports and benchmarks with in-memory counters (analysis/report/benchmark thresholds). These counters reset on process restart. No starvation bug is asserted; the bound must be measured under persistent mixed arrivals and worker restarts. Define weighted fair scheduling or DB-derived age/priority only if stress tests fail. Do not add another queue/broker preemptively.

**Exit:** failure code map, retry table, crash-point tests, process-tree tests, mixed-queue starvation bound, restart recovery receipt.

## 9. G3 — Forensic method scientific qualification framework

### 9.1 Governing framework

Use current primary guidance, not a collection of detector papers, as the process baseline:
- SWGDE **Guidelines for Forensic Image Analysis**, 16-I-002-2.0 (2025-03-03): technical preparation, examination, evaluation, quality control, security, documentation, training and SOPs.
- SWGDE **Best Practices for Image Authentication**, 18-I-001-2.0 (2025-03-03): preserve original, evaluate physical scene features, metadata, PRNU if feasible and image structure; explain limitations and report method.
- ISO/IEC 27037:2012: identification, collection, acquisition and preservation of potential digital evidence. It is not a detector validation standard.
- NIST SP 800-86 (2006): incident response and digital forensic process guidance; not an all-inclusive image-authentication SOP.
These are guidance/reference frameworks, not a certification of OriginScope or a substitute for jurisdiction-specific legal/lab SOPs.

### 9.2 Required method record

Every exposed method must have:
- Purpose and scientific hypothesis.
- Exact input requirements and preconditions.
- Mathematical/algorithmic description and implementation reference.
- Recipe ID/version and dependency/runtime hashes.
- Output fields, units, semantics and failure states.
- Independent reference implementation or hand-verified fixtures where feasible.
- Repeatability (same input/config/environment) and reproducibility (independent environment/implementation).
- Transformation sensitivity matrix.
- False-positive and false-negative characterization on representative data.
- Confounders and known non-identifiability.
- Resource limits and worst-case complexity.
- Qualification state and permitted interpretation.
- Reviewer, protocol version, cohort, date and supporting artifacts.

### 9.3 Existing method inventory and permitted interpretation

| Method / source | Purpose + algorithmic family | Input / recipe | Current output semantics | Main confounders / error risks | Qualification / permitted interpretation |
|---|---|---|---|---|---|
| Container inventory — \`container.py\` | Bounded PNG/WebP chunk and JPEG marker parsing; structural inventory | JPEG/PNG/WebP bytes; \`encoded-container-v1\` | Chunk/marker counts, extent/state, first-scan boundary | Malformed but decodable files, trailing bytes, container variants | Engineering-verified structural observation; not provenance or manipulation attribution |
| Metadata — \`metadata.py\` | ExifTool allowlist extraction, numeric tags and dimension consistency | Supported image + pinned ExifTool, allowlist policy | Selected EXIF/XMP fields, tool hash/version, declared-dimension mismatch | Metadata editable, stripped, copied, stale; tool parser/version | Metadata observation only; declaration not truth; privacy allowlist must remain |
| Generator traces — \`generator_traces.py\` | Bounded scan of metadata segments and rule patterns for generator names/recipes/IPTC/AIGC labels | JPEG/PNG/WebP metadata; \`generator-traces-v1\` | Rule IDs, container locations, no matched text | Easily removed/forged/copy-pasted labels; false pattern matches; format coverage | Editable declaration/traces only; never pixel-origin proof |
| C2PA provenance — \`provenance.py\` | Official C2PA SDK reader, active manifest, claim/signature/binding and trust validation normalization | Embedded supported C2PA; frozen SDK/profile/trust-anchor policy | Presence, validation, trust, assertions/ingredients, checks | Trust-root scope, no-network revocation, unsupported assertions, active manifest/history | Cryptographic validation and scoped claims only; signer trust is policy-relative, not factual truth |
| Technical raster — \`technical.py\` | Format/ICC/JPEG quantization/chroma + bounded luminance stats | Original raster; \`bounded-raster-v1..v5\` | File structure, statistics, sampling and geometry | Format/platform pipeline, resize, scene content, texture, export | Descriptive technical measurements only |
| Spatial context — \`spatial.py\` | Four-neighbour luminance residual, 4x4 cells, 8-pixel boundary differences, one JPEG re-encode | Native center crop ≤256 px; \`native-pixel-context-v1\` | Residual RMS, block-grid ratios, re-encode error | Scene edges, textures, quantization, resizing, prior compression | Context only; residual is explicitly not sensor noise or a double-JPEG test |
| Multiscale — \`multiscale.py\` | Three-level orthonormal 2D Haar detail-energy decomposition; model crop geometry | Native center crop ≤256 px; \`native-haar3-v1\` | Band energy fractions and crop geometry | Content texture, scaling/interpolation, image dimensions | Texture/coverage context; no camera fingerprint or origin decision |
| Regional phase/detail — \`regions.py\` | Five disjoint native windows; modulo-8 boundary MAE; four-neighbour residual | Encoded raster, five regions ≤96 px; \`native-region-phase-v1/v2\` | Phase profiles, local residual RMS, optional exposure context | Scene periodicity, edges, texture, resampling and JPEG | Descriptive periodicity only; no tamper localization/noise attribution |
| JPEG coefficient / shifted-grid — \`compression.py\`, \`grid_evidence.py\` | DCT coefficient lattice distance over shifted 8×8 phases and independent windows | JPEG luma, bounded windows; recipe constants and method version | Phase candidates/margins and aligned requantization hypotheses | Natural content, quantizer changes, resizing, recompression, decoder differences | Experimental compression context; cannot establish prior quality, number of saves or editing history |
| Copy-move — \`copy_move.py\`, \`local_matches.py\` | Local feature descriptors/matches, geometric transform verification, native patch matching | Raster under side/feature/patch caps; frozen method recipe | Candidate region pairs, transform/support measurements | Repeated natural patterns, texture, low resolution, crop/resize, interpolation, chance matches | Candidate correspondence only; requires human/context review; not proof of manipulation |
| Grid evidence — \`grid_evidence.py\` | Corroboration of local grid/window measurements | Derived from compression/region observations | Corroboration and status fields | Shared input and correlated evidence; same-image repeated probes | Not independent votes; only supports a stated hypothesis |
| Stability / transformed views — \`stability.py\` | Re-encode JPEG Q90/Q70, resize75+JPEG, optional PNG/WebP controls; compare same model logits | One original, bounded derivative size/time, recipe IDs v1–v4 | Score/logit deltas and derivative lineage | Transform pipeline, model sensitivity, deterministic processing | Model response stability only; repeated views are one source, not independent samples |
| Deep CPU methods — \`deep_cpu.py\`, \`engine_cpu.py\` | JPEG coefficients and geometric correspondence research recipes with pinned optional dependencies | Deep mode; explicit package/release/recipe and size limits | Method-specific measurements or unsupported/error state | Dependency drift, recipe mismatch, input limits, content confounders | Experimental/context-only until method-specific validation signed |

### 9.4 Research candidates — decision gates, not implementation approval

| Candidate | Scientific hypothesis | Minimum prerequisites | Main confounders | Decision |
|---|---|---|---|---|
| PRNU | Sensor-specific photo-response non-uniformity may support source-camera association | Known camera reference set, same-device reference images, validated extraction/correlation, camera/lens/ISO/processing controls | Denoising, resizing, compression, image content, sensor aging, small crop | Research proposal only; require source-attribution protocol and false-match study |
| CFA/demosaicing | Color-filter-array interpolation periodicity may indicate acquisition pipeline | RAW/known pipeline references, sensor/CFA assumptions, validated estimator | Resizing, rotation, demosaicing variants, computational photography, screenshots | Research proposal only |
| Double JPEG | Quantization-grid/coefficient traces may reveal some recompression histories | Controlled single/double JPEG dataset, known quantizers, grid alignment, codec matrix | Unknown prior saves, resizing/crop, content, chroma, encoder variance | Research proposal only; avoid claims about exact save count |
| Resampling | Interpolation periodicity may indicate geometric resampling | Known original/transform pairs, interpolation variants, statistical calibration | Natural periodic texture, repeated resize, compression, denoise | Research proposal only |
| Noise residuals | Sensor/processing residual may differ across acquisition pipelines | Ground-truth camera cohort, content-matched residual model, validated denoise residual, reference implementation | Scene texture, denoising, sharpening, ISO, JPEG, generator pipelines | Research proposal only; never equate generic residual RMS with sensor noise |
| Advanced copy-move | Duplicated regions may yield spatially consistent correspondences | Controlled edits and natural repetition negatives, localization scoring, geometric verification | Repeated windows, textures, reflections, patterns, transformations | Extend existing candidate detector only after independent localization validation |
| Image splicing | Inconsistent local acquisition/lighting/noise/compression cues may support a splice hypothesis | Ground-truth splice masks, multiple complementary methods, content-aware confounder controls | Lighting, depth, shadows, natural boundaries, post-processing | Research proposal only; no single-cue attribution |

**No new forensic method is approved for implementation by this plan.** Research proposals require protocol, data rights, independent ground truth, reference implementation, cost analysis, failure characterization and scientific review before a separate ADR.

### 9.5 Scientific qualification ladder
\`INVENTORIED → IMPLEMENTATION_REPRODUCIBLE → REPEATABILITY_TESTED → CONTROLLED_SENSITIVITY_TESTED → INDEPENDENTLY_EVALUATED → SCOPED_USE_APPROVED\`

Each method can be approved only for its narrow output claim (e.g. “measured candidate correspondence”), not automatically for image-origin attribution. Validation must include matched processing cohorts, parent/source grouping, false-positive and false-negative examples, confidence intervals, blinded/independent review and report-language review.

## 10. G4 — Detector qualification

For CF and FVT-639 separately:
- Pin asset hashes, upstream source, backbone, adapter/head, processor, score direction, runtime, input policy, crop strategy, code hash and qualification receipt.
- Keep asset integrity and implementation parity separate from scientific qualification and operational qualification.
- Evaluation protocol: rights-cleared independent sources; parent/generator/camera/scene grouping; separate train/calibration/development/locked confirmation; no test-set threshold fitting; matched JPEG/PNG/resizing/noise/compression strata.
- Report class-wise precision/recall, FPR/TPR at named operating points, confusion matrices, confidence intervals, calibration diagnostics, subgroup strata, robustness and paired error correlation.
- No sigmoid-as-probability, no aggregate dual-detector score, no “both agree” certainty claim without validated dependence model.
- Detector disagreement is a review signal; one detector unavailable does not fabricate agreement.
- No threshold policy is enabled until scientific review signs the intended scope.

**Exit:** four-axis qualification matrix and independent scientific report per model; no model is promoted merely by canonical renaming.

## 11. G5 — Interpretation, verdict and provenance trust policy

### 11.1 Evidence interpretation
Trace finding → evidence group → review panel → claim → verdict → origin summary → report. Every sentence must resolve to a successful finding/reference. Correlated methods and repeated transformed views are not independent evidence. Pending, unsupported, not-applicable, failed and cancelled stages remain explicit coverage gaps.

### 11.2 C2PA trust-policy specification
Freeze the C2PA specification version, SDK/adapter version, active manifest ID/label, manifest-store discovery outcome, claim/signature validation, hard-binding/asset-binding validation, certificate chain, signer identity representation, trust-root set/hash and scope, timestamp validation, revocation status/source/availability, assertion validation, ingredient validation, manifest history and policy version.

Current source freezes SDK version, adapter profile, policy ID, trust-anchor SHA-256 and verify settings; remote manifest and OCSP fetch are disabled. The normalized output records active manifest assertions/ingredients and check outcomes, but the current audit must not be described as a complete C2PA chain-of-custody history or live revocation service.

Required distinctions:
- signature mathematically valid ≠ signer trusted under this policy;
- signer trusted ≠ assertion factually true;
- asset binding valid ≠ image depicts a true event;
- valid active manifest ≠ all earlier manifests/ingredients complete;
- timestamp unknown ≠ timestamp trusted;
- revocation not checked due to offline policy ≠ verified not revoked.
C2PA trust roots are ecosystem/policy-specific; C2PA does not establish a universal identity trust root for every deployment. Persist historical trust decision with exact spec/SDK/adapter/roots/policy and validation time. Never recompute an old report using today's trust list.

### 11.3 Policy versioning
Any semantic change to trust roots, revocation, active manifest handling, assertion mapping or signer display requires a new policy ID and test fixtures. Existing analysis config already snapshots policy. New policy must not overwrite old decision context.

**Exit:** trust-policy ADR, C2PA state matrix and historical policy replay tests.

## 12. G6 — API, database and contracts

Preserve \`contracts.py\` as the source of truth. Verify all API states, error codes, idempotency, request size/time bounds, auth, cache policy, cancellation, report admission and historical access. Migrations 001–010 use a serialized startup lock; test fresh install, supported upgrade path, interrupted migration, concurrent API/worker startup and FK integrity.

Specific domain-contract work:
- make analysis, stage, assessment, report and evidence lifecycle semantics explicit in API docs;
- do not overload Assessment.status with analysis status;
- add explicit terminal-state/report-eligibility projection if needed, only after G1.5 ADR;
- model identity schema must preserve upstream and historical aliases;
- do not add a first-class investigation ID unless Quick/Deep grouping semantics are approved;
- ensure generated TypeScript uses exact enum and nullable fields.

## 13. G7 — Private workspace and authorization

Test owner A/B, upload bearer vs owner/session key, case and dataset grants, notes, reports, temporary workspaces, idle/absolute expiry, revocation, CSRF, origin, cross-tab lock, direct API bypass and deletion. Private capabilities must not enter persistent browser storage, URL, logs or exports. Hosted identity remains outside local private demo scope.

## 14. G8 — Benchmark and dataset governance

Current preflight performs data QA and similarity/leakage checks but explicitly does not prove rights, ancestry or independence. Add dataset provenance and rights governance:
- dataset owner/curator and lawful basis/license/consent evidence;
- original source, acquisition route, parent/source/camera/generator group;
- label provenance and confidence;
- transformation lineage and duplicate/near-duplicate groups;
- train/calibration/dev/locked-test purpose and access restrictions;
- reviewer sign-off and immutable manifest hash.
Development benchmark runs must never be presented as independent accuracy validation. Frozen specs, model/processor/runtime/metrics hashes, row-level replay, positive class direction and cancellation/resume remain mandatory.

## 15. G9 — Reports and exports

Report snapshot is a frozen representation of a terminal analysis; renderer must not run inference or create new findings. Every requested stage must appear with its exact state, reason and coverage impact. Report eligibility for FAILED/CANCELLED/PARTIAL analyses requires explicit incomplete/failed execution wording. Verify all finding/reference IDs, policy versions, model identity, source hash, report schema/reader policy, case-note scope, PDF/JSON/ZIP artifact hashes and detached receipt.

Existing report worker is leased/fenced and retries selected process failures. Add tests for permanent snapshot mismatch, disk full, report retry exhaustion, cancellation race (if future endpoint), process tree cleanup and export after evidence deletion. Current evidence deletion cascades reports; historical reports do not survive source evidence deletion.

## 16. G10 — Integrated security qualification

Separate early security requirements from final security acceptance.

**Early mandatory controls (G1/G6/G7/G2):** bounded raw upload, strict auth/CSRF/origin, no secrets in logs, parser/model/renderer timeout and output bounds, no network fetch by default, private object authorization, input and output validation, safe errors, file path controls, fail-closed behavior.

**Final qualification:** OS-level process/memory/CPU/filesystem/network containment, Windows process-tree termination, quotas/rate limiting, backup/restore, WAL lifecycle, power-loss/fsync, proxy/HTTPS/CSP for any hosted profile, dependency/SBOM review, adversarial abuse/load tests, incident recovery. Subprocess timeout is not a complete sandbox.

## 17. G11 — Performance and operations

First measure, then set targets. Instrument upload bytes/time, decode/preview time/RSS, queue depth/age, job attempt/retry counts, stage duration/failure, child startup/exit/orphan counts, model cold/warm inference, report rendering, benchmark rows, SQLite transaction duration, WAL size/checkpoint, disk usage, cleanup and clock skew.

Operational acceptance includes:
- backup and tested restore to a clean location;
- WAL checkpoint policy and safe backup method (do not copy only the main DB while WAL contains committed data);
- disk-full behavior for upload, preview, DB, report PDF/ZIP and temp derivative paths;
- graceful restart and recovery for API/worker/browser;
- clock jumps and wall-clock lease anomalies; use monotonic time for in-process deadlines and wall clock only for persisted timestamps with skew monitoring;
- process tree termination on Windows and POSIX;
- mixed-queue fairness under persistent arrival and restart;
- representative image/Deep/model/report workload, repeated enough for median/p90/p95 with hardware/runtime/cohort disclosed.
No numerical SLA/capacity target until baseline data is collected.

## 18. Release profiles

| Requirement | 1. Local private demo | 2. Qualified private investigation platform | 3. Public/hosted deployment |
|---|---|---|---|
| Classification | Preserve READY_PRIVATE_DEMO if fresh baseline supports it | New approval after all private-platform gates | Separate deployment approval |
| Deployment | One trusted local machine, localhost services, SQLite/WAL | Controlled private environment, documented operators and backup | Internet-facing, multi-user threat model |
| Identity | Local bearer/owner/session capabilities | Managed private identity, access lifecycle and audit | Hosted identity, tenant isolation, account recovery, abuse controls |
| Evidence | Current hash/capability/refcount/expiry behavior, honest logical deletion | Complete custody event coverage, tested backup/restore and retention operations | Independent custody/audit protection and tenant-safe storage |
| Forensics | Methods explicitly contextual/unqualified; no certification | Scoped method qualification, SOPs, reviewer controls and independent validation | Same plus formal operational/compliance/legal review |
| Models | Local asset/parity only; no calibrated origin claim | Scientific qualification for named task/cohort plus operational qualification | Same plus hosted inference containment, scale and monitoring |
| C2PA | Frozen local default-deny anchors; remote checks disclosed unavailable | Versioned trust policy, controlled roots, historical replay and revocation strategy | Operational certificate/OCSP trust service, policy governance and audit |
| Worker | Single local worker, bounded retries, recovery | Process containment, restart/fairness and operational telemetry | Tenant-aware scheduling, quotas, isolation and capacity planning |
| Security | Local-only threat model, no public exposure | OS sandbox, backup, abuse and incident response qualification | Full external security assessment, TLS/proxy/CSP, rate limits, monitoring |
| Performance | No capacity claim | Representative p95 and workload target | Load/capacity/SLO and multi-tenant isolation proof |
| Reports | Immutable snapshots, checksums, honest incomplete states | Independent report review and accessibility/comprehension | Same plus privacy/legal retention and tenant export controls |

A higher profile does not retroactively redefine what the local demo claims. Public hosting remains blocked by the current readiness/security documents.

## 19. G12 — Independent system acceptance

Independent reviewer verifies exact baseline, issue closures, state-machine invariants, custody/event coverage, model identity/qualification, method validation, C2PA policy history, worker recovery, process containment, private authorization, benchmark lineage, report replay, backups, operational telemetry and release profile. No P0/P1 open issue for the chosen profile. P2 exceptions require named owner, explicit rationale and expiry/review date.

## 20. Revised dependency order

\`G0 → G0.5 design ADR → (G1 + G6 + early G10 controls) → G1.5 → G2 → G0.5 implementation → G3 + G4 → G5 → (G7 + G8 + G9) → G10 final qualification → G11 → G12\`

This differs from the prior plan by placing G1.5 before worker redesign and detector code migration after worker/API lifecycle contracts are stable. G3 and G4 may run parallel research/evaluation work after baseline; policy integration waits for both. G7/G8/G9 can parallelize only after shared API contracts and job-state semantics are frozen.

## 21. Independent multi-discipline review and revisions

- **Principal software architect:** rejected a new investigation service/aggregate as a default. Current evidence/analysis/report entities already provide most primitives; G1.5 is a domain contract and consistency package first. First-class investigation ID is conditional on approved grouping semantics.
- **Digital forensics scientist:** current technical/spatial/multiscale/region outputs are descriptive measurements; residual RMS is not PRNU/noise; JPEG lattice hypotheses do not prove save count; copy-move matches are candidate correspondences. SWGDE preparation/examination/evaluation, documentation and independent review were made mandatory.
- **Model evaluation researcher:** split local artifact integrity/parity from scientific performance and operational qualification; no threshold or probability claim from sigmoid/AUC alone; independent locked cohorts and correlated-error analysis required.
- **Application security specialist:** found existing useful controls (raw streaming caps, token scopes, no-network C2PA, output limits, direct child timeouts) but no basis for claiming OS sandbox, complete custody log, backup purge or public readiness. Process-tree termination and WAL/backup controls elevated.
- **Distributed systems engineer:** SQLite single-node queue is retained; explicit lease/fencing at every write, retry classification, cancellation races, queue starvation and restart behavior added. In-memory scheduler counters reset at restart and must be stress-tested.
- **Independent QA director:** every issue now maps to existing tests and proposed stable test IDs; module-level test existence is not treated as coverage. Negative, fault-injection, historical and browser-state tests are explicit.
- **Technical programme reviewer:** release profiles split; early security controls are dependencies, final security signoff remains later; shared-file conflicts and non-parallelizable migrations are stated in roadmap.

## 22. External technical reference register

Primary sources consulted on 2026-12-19. Check the current revision before implementation; standards/guidance can be superseded.

1. **SWGDE, Guidelines for Forensic Image Analysis, 16-I-002-2.0 (2025-03-03).** Technical preparation, examination, evaluation, QA, security, documentation, training and SOPs.  
   https://www.swgde.org/documents/published-complete-listing/16-i-002-guidelines-for-forensic-image-analysis/  
   PDF: https://www.swgde.org/wp-content/uploads/2025/05/SWGDE-16-I-002-2.0-Guidelines-for-Forensic-Image-Analysis.pdf
2. **SWGDE, Best Practices for Image Authentication, 18-I-001-2.0 (2025-03-03).** Original preservation, image-structure examination, metadata, PRNU if feasible, result evaluation/reporting and limitations.  
   https://www.swgde.org/documents/published-complete-listing/18-i-001-best-practices-for-image-authentication/  
   PDF: https://www.swgde.org/wp-content/uploads/2025/03/2025-03-03-Best-Practices-for-Image-Authentication-18-I-001-2.0.pdf
3. **ISO/IEC 27037:2012**, Information technology — Security techniques — Guidelines for identification, collection, acquisition and preservation of digital evidence. ISO states this edition was reviewed/confirmed in 2018 and remains current on the consulted page.  
   https://www.iso.org/standard/44381.html
4. **NIST SP 800-86 (2006)**, Guide to Integrating Forensic Techniques into Incident Response. Process guidance, not an image-authentication SOP or legal advice.  
   https://csrc.nist.gov/pubs/sp/800/86/final  
   DOI: https://doi.org/10.6028/NIST.SP.800-86
5. **C2PA Technical Specification 2.5**, current version observed during this audit. Active manifest discovery, claim/signature validation, signer trust, timestamp/revocation, assertion/ingredient and asset-binding validation. Pin the version actually supported by the installed SDK; do not assume SDK 0.39 supports the latest spec without testing.  
   https://spec.c2pa.org/specifications/specifications/2.5/specs/C2PA_Specification.html
6. **C2PA Security Considerations / Trust Model.** Trust decisions depend on signer identity and ecosystem-specific trust anchors; signatures and provenance are not factual truth guarantees.  
   https://spec.c2pa.org/specifications/specifications/2.2/security/Security_Considerations.html
7. **C2PA Implementation Guidance 2.2.** Trust lists are ecosystem-specific and require an explicit relying-party trust relationship.  
   https://spec.c2pa.org/specifications/specifications/2.2/guidance/
8. **GitHub repository baseline.** Source and tests reviewed at the exact immutable commit.  
   https://github.com/rana-m-ahmed/OriginScope/tree/c905fedaaf39a684293e713b5caa4e6c82577bb9

## 23. Final definition of done

The functional transformation is not complete when code merges. It is complete only when:
- all issue IDs have an accepted disposition and evidence-backed closure;
- every state transition and boundary has a mapped passing test;
- canonical CF/FVT-639 identities preserve upstream provenance and historical records;
- asset/parity/scientific/operational qualification remain separate;
- every forensic method has a scope, failure envelope and approved interpretation;
- C2PA decisions are reproducible under historical policy context;
- custody event coverage and export verification match the selected release profile;
- retry/fencing/cancellation/restart/process-tree behavior is proven;
- report snapshots, findings, references and frontend states agree;
- backup/restore/WAL and operational telemetry are proven;
- release profile approval is explicit and independent.

**First implementation package:** G0 — fresh baseline and source/test/receipt reconciliation only. No functional code changes until G0 is accepted.