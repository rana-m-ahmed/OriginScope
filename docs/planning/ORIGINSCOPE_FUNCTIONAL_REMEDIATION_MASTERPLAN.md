# OriginScope — Functional Remediation & Engineering Masterplan

**Repository:** [rana-m-ahmed/OriginScope](https://github.com/rana-m-ahmed/OriginScope)  
**Baseline branch:** `main`  
**Planning baseline:** 2026-12-19  
**Scope:** Functional correctness, scientific validity, reliability, data integrity, security, contracts, operations and verification. UI/UX redesign is explicitly excluded.

> **Planning-only document.** No application source, schema, model, dependency or runtime configuration is changed by this plan. Findings distinguish source-confirmed facts from execution claims in dated receipts. No test suite was executed as part of this planning pass.

## 1. Executive assessment

OriginScope is a substantial local-first modular monolith with a separate worker, SQLite/WAL persistence, immutable evidence-oriented workflows, private owner/case features, two model adapters, forensic diagnostics, benchmark workflows and versioned report snapshots. It is not an empty prototype and should not be rewritten.

The repository's own readiness record classifies the current state as **READY_PRIVATE_DEMO** on the tested local machine, while explicitly withholding public-release qualification. The feature matrix marks private intake, custody, worker recovery, CF-224 inference, contracts, basic Quick Check, reports, cases and development benchmark workflows as verified at differing levels. The same matrix marks detector calibration, a team-trained qualified ViT, hosted identity, public hosting and representative performance as blocked or deferred. These are the correct starting assumptions—not a reason to rebuild existing subsystems.

### Highest-value engineering conclusion

The critical work is **qualification and consistency**, not feature-count expansion:

1. Preserve the existing evidence custody and authorization model; close its documented operational release gates.
2. Make detector identity canonical without changing either model's technical provenance or inference semantics.
3. Establish a single explicit model qualification/evaluation state model across registry, analysis snapshots, findings, benchmarks and reports.
4. Keep evidence interpretation conservative and finding-linked; do not turn model scores or diagnostic measurements into unsupported origin claims.
5. Strengthen cross-job recovery, resource limits, retention/deletion behavior and end-to-end regression.
6. Measure performance before optimizing or changing architecture.

### Confirmed baseline facts

- `services/api/app/contracts.py` is declared the Pydantic source of truth; generated OpenAPI and TypeScript are expected to remain synchronized.
- `services/api/app/evidence.py` implements SHA-256 identity, capability authorization, owner grants, quarantine preview decoding in a bounded subprocess, media-type checks, duplicate-object reference counting and atomic file moves.
- `services/worker/pipeline.py` implements leased analysis jobs, per-stage outcomes, stale lease recovery, attempt limits and token fencing.
- `services/api/app/model_registry.py` validates manifest hash, adapter hash, qualification receipt and required local model assets before enabling model execution.
- `ml/cf224-manifest.json` identifies the upstream model as `commfor-224`, with pinned weights/processor hashes and a null threshold policy.
- `ml/dinov3l-manifest.json` identifies the team-developed DINOv3-L LoRA adapter and records an evaluation note explicitly limiting NB-9 operating points to research triage; its threshold policy is null.
- `services/api/app/verdict.py` preserves `origin-verdict-v1` and uses a versioned v2 policy with development operating bands; comments explicitly state these are not calibrated probabilities or deployment error rates.
- `services/api/app/interpretation.py` groups correlated evidence channels and documents PRNU, CFA, pixel localization and other capabilities as not implemented/not qualified.
- `services/api/app/benchmark_preflight.py` explicitly states manifest admission is data QA, not proof of rights or independent ancestry.
- `docs/implementation_reports/SECURITY_AND_PRIVACY_AUDIT.md` documents remaining OS-level parser isolation, quotas/rate limiting, hosted identity, proxy/HTTPS/CSP review, power-loss/fsync, backups and renderer isolation gates.
- The repository has a substantial backend and browser test inventory. The latest report receipt records 280 backend tests passing, 48 browser tests passing in its stated run, and four timed-out browser flows passing on rerun with bounded concurrency. These are historical receipts, not a claim that this planning session reran them.

## 2. Architecture and boundaries

### Current architecture (source-grounded)

- **Web:** Next.js/TypeScript under `apps/web`; functional clients in `apps/web/components`.
- **API/domain:** FastAPI/Pydantic under `services/api/app`; contracts, evidence, analysis, sessions, owners, cases, benchmark admission and report snapshot creation.
- **Worker:** separate Python worker under `services/worker`; analysis pipeline, forensics, model inference, benchmark execution and report rendering.
- **Persistence:** SQLite in WAL mode, migrations under `services/api/app/migrations`; private single-node boundary.
- **Assets:** pinned model manifests under `ml/`; actual model weights live outside Git under local data storage.
- **Contracts:** Pydantic → generated OpenAPI → generated TypeScript.
- **Artifacts:** immutable, versioned report snapshots and protected PDF/JSON/ZIP exports.

### Constraints to preserve

Keep the modular monolith plus worker and the local single-node SQLite deployment boundary. Do not introduce Docker as a requirement, distributed queues, cloud storage, arbitrary model URLs, hosted identity or public deployment as part of routine remediation. Any proposed architecture departure requires a measured bottleneck or demonstrated correctness/security limitation, an ADR, migration/rollback design and comparative tests.

### Explicit non-goals

No visual redesign, typography, color, motion, navigation, component appearance, report-reader art direction or landing-page work. Functional frontend behavior is in scope; visual treatment is not.

## 3. Priority model

| Priority | Meaning | Release handling |
|---|---|---|
| P0 | Evidence corruption, unauthorized disclosure, security boundary failure, or scientifically dangerous unsupported claim | Stop release; fix and independently verify |
| P1 | Core workflow/state/identity/report correctness failure | Required before private-demo expansion |
| P2 | Important qualification, recovery, compatibility or capability gap | Required before broader qualification |
| P3 | Efficiency, observability and maintainability | Baseline and schedule after correctness |
| P4 | Optional research or product capability | Research/approval gate; not a release blocker unless adopted |

Confidence labels: **source-confirmed**, **receipt-confirmed**, **hypothesis/reproduction required**, **research required**. A source-level observation is not automatically an observed runtime defect.

## 4. Functional work packages

### G0 — Baseline, inventory and reproducibility

**Objective:** establish one trustworthy baseline for code, migrations, contracts, tests, receipts and local run instructions.

**Existing state:** root `AGENTS.md`, README, architecture/readiness receipts, feature matrix and a broad test inventory exist. Readiness documents are dated and contain different test totals; the latest dated source must be treated as current, and older receipts as historical evidence.

**Work:**
- Capture the exact base commit SHA, clean/dirty state, Python/Node versions, lockfile hashes, model asset presence and qualification receipts.
- Re-run root backend tests, Ruff, OpenAPI export, web contract generation, typecheck, production build and Playwright E2E using the documented local workflow.
- Record every command, environment, duration, result and skip reason; do not silently treat skipped model tests as qualified.
- Reconcile README, `FINAL_RELEASE_READINESS.md`, `FEATURE_STATUS_MATRIX.csv` and latest dated receipts into a dated baseline report.
- Verify migration startup against fresh and pre-existing databases.

**Affected paths:** `README.md`, `AGENTS.md`, `docs/implementation_reports/`, `services/api/app/migrations/`, test suites and CI workflow (documentation/CI changes only when justified).

**Exit:** reproducible baseline report; no unresolved mismatch in what is claimed verified versus what the tests actually run.

### G0.5 — CF / FVT-639 identity migration

**Objective:** make product-facing detector names canonical while preserving model provenance and historical semantics.

**Required naming:**
- **CF** — existing upstream OwensLab `commfor-224` detector, previously product-displayed as Soko-786.
- **FVT-639** — OriginScope team's DINOv3-L LoRA detector.

**Important distinction:** do not rename the upstream model, backbone, checkpoint, architecture, source commit, license, hashes, processor, recipe or evaluation lineage. The CF model's upstream identity remains `commfor-224`; FVT-639 remains the DINOv3-L backbone plus its LoRA adapter and head.

**Work:**
1. Inventory all name/ID occurrences across API model cards, analysis configuration, persisted JSON, findings, benchmark frozen specs, report projections, web labels, tests, docs and scripts.
2. Define separate fields for canonical product ID/name, upstream model ID, architecture/backbone, checkpoint/adapter identity, version, source/license, preprocessing recipe and artifact hashes.
3. Decide canonical new-record IDs (`cf` and `fvt-639`) through an ADR before changing code. Treat existing `soko-786`, `commfor-224` and `dinov3l-lora` as compatibility identifiers with distinct meanings—not interchangeable strings.
4. Add alias resolution at read/ingest boundaries; write only canonical IDs for new records.
5. Preserve original IDs and names in historical reports and frozen benchmark specs. Never rewrite immutable snapshots or recompute historical verdicts.
6. Update model cards, frontend bindings, documentation and report labels from the canonical registry, not independent string literals.
7. Verify manifests, weights, processor and adapter hashes before/after migration; inference parity must be identical.
8. Test old analysis retrieval, old report rendering, benchmark replay, new CF/FVT-639 records, mixed historical/new data and idempotency.

**Do not:** alter weights, score direction, thresholds, model order, preprocessing, crop strategy, architecture, evaluation metrics or model qualification status as a side effect of naming.

**Exit:** every new record uses the canonical identity; historical records remain readable and unchanged; manifest/checkpoint hashes and golden inference outputs match baseline.

### G1 — Evidence intake, custody and lifecycle

**Existing state:** substantial protection is implemented in `evidence.py`; security audit records byte hashing, protected original storage, sanitized preview, byte/pixel/dimension caps, duplicate refcounts, access isolation, expiry and reconciliation.

**Work:**
- Verify upload streaming limits apply before unbounded buffering and across every accepted content type.
- Add adversarial fixtures for polyglots, malformed headers, metadata bombs, truncated files, decompression bombs, extreme dimensions, animation/MPO and format confusion.
- Verify original digest before and after preview, analysis, export, deduplication, retention extension, deletion and recovery.
- Test crash points between quarantine write, original move, preview move, DB transaction and refcount update; define deterministic reconciliation for each.
- Validate refcount invariants under concurrent duplicate uploads/deletes and process termination.
- Specify retention behavior when API and worker are both offline. Existing audit says temporary expiry cleanup runs at startup/worker activity; no process means no scheduled cleanup.
- Define deletion truth: revoke access and logical deletion; do not promise secure physical erasure while WAL/freelist/backups may retain bytes.
- Add bounded cleanup/backup lifecycle and operator-visible integrity checks.

**Exit:** adversarial and crash-injection suite passes; custody hashes remain stable; every orphan/refcount state has a tested reconciliation outcome.

### G2 — Analysis lifecycle and worker reliability

**Existing state:** analysis jobs use SQLite transactions, leases, unique lease tokens, stale recovery, per-stage outcomes and max attempts. Worker runs analysis, report and benchmark jobs with in-process fairness counters.

**Work:**
- Model analysis/report/benchmark jobs as explicit state machines and document allowed transitions.
- Verify fencing on every mutation after lease expiry, including lease renewal, cancellation, stage completion and finalization.
- Test simultaneous workers, long stages, clock jumps, worker death at each stage boundary, stale child process, duplicate delivery, retry exhaustion and shutdown.
- Inspect fairness counters and queue ordering under continuous mixed workloads; define bounded starvation criteria and metrics.
- Verify stage retries preserve already completed independent findings and never turn a failed/unavailable stage into negative evidence.
- Confirm job attempts, stage attempts and report/benchmark attempts have distinct, explainable semantics.
- Add structured lifecycle events with stable IDs, durations and reason codes while excluding image contents, private tokens and local secrets.

**Exit:** all state transitions are legal and auditable; stale workers cannot commit; eligible interrupted jobs recover without duplicate or lost findings.

### G3 — Forensic methods and scientific qualification

**Existing state:** `services/worker/forensics/` includes container, metadata, provenance, generator traces, compression/JPEG coefficients, grid evidence, multiscale, spatial, local matches, copy-move, regions, stability and technical measurements. `engine_cpu.py` dispatches frozen recipes. `interpretation.py` explicitly distinguishes measured context from qualified attribution.

**Work:**
- Build a method inventory from actual registry/dispatch code: purpose, input assumptions, recipe ID/version, dependency, cost bound, output schema, failure states, validation fixture and current qualification state.
- For each method, separate descriptive measurement, candidate detection, localization and source attribution. Do not upgrade one category into another without independent validation.
- Verify all methods run against immutable original bytes or documented derived copies; persist source digest and transformation lineage.
- Ensure unsupported dependency/format, resource limit, low signal and processing failure have distinct explicit outcomes.
- Add reference implementations or hand-verified fixtures for numeric transforms where possible.
- Establish sensitivity tests across JPEG quality, resize, crop, screenshot, noise, blur, color conversion and recompression.
- Treat PRNU, CFA, double-JPEG attribution, resampling and advanced splice localization as research candidates, not committed capabilities. PRNU requires trusted same-camera reference images; CFA requires known pipeline assumptions; compression signatures require confounder-aware controls.
- Do not add ELA, noise, frequency or metadata heuristics as origin verdicts absent controlled validation and error characterization.

**Exit:** each production-visible method has a documented scope and tested failure envelope; unqualified methods remain explicitly contextual/experimental.

### G4 — Detector qualification and integration

**Existing state:** CF and DINOv3-L have separate adapters and manifests, local qualification gates, subprocess/resident execution, deadlines, bounded JSON transport and output validation. Both manifests have `threshold_policy: null`. DINOv3 manifest records T2/T3 evaluation values and explicitly notes higher T3 false-positive rates than nominal R-cal targets; this is research-triage evidence, not production calibration.

**Work:**
- Complete G0.5 identity separation first.
- Audit model card and frozen analysis config to ensure exact manifest bytes, adapter hash, weights hash, processor hash, runtime versions, input policy, crop policy, score direction and qualification receipt are pinned.
- Add negative tests for manifest tampering, wrong checkpoint, missing asset, changed runtime, corrupt safetensors, NaN/Inf, inconsistent logit/sigmoid, timeout, oversized output and child restart.
- Establish rights-cleared, independent, source-diverse evaluation cohorts with parent/source grouping and leakage review. Keep training, calibration, development and locked confirmation sets separate.
- Report class-wise recall/precision, FPR at operating points, confidence intervals, subgroup/format/processing strata, calibration diagnostics and paired error correlation.
- Do not call sigmoid a probability of AI origin. Do not combine correlated detector outputs into an aggregate score. Detector agreement/disagreement remains a scoped triage signal until validated.
- Keep DINOv3-L research-triage status separate from production qualification. A team-developed checkpoint does not become production-qualified by receiving a product name.

**Exit:** canonical IDs are stable; inference parity is preserved; no production threshold is enabled without independent qualification approval.

### G5 — Interpretation, verdict and origin summary

**Existing state:** `verdict.py` has frozen v1 and versioned v2 policies; `interpretation.py` uses finding-linked panels and mechanism groups to avoid double counting correlated methods; `report_validation.py` validates finding/reference links.

**Work:**
- Trace raw findings → interpretation → evidence groups → verdict → origin summary → report projection.
- Ensure every statement references completed findings and applicable references; pending, unsupported, failed and unavailable checks remain neutral.
- Keep C2PA signature validity, asset binding, signer trust, assertion scope and timestamp trust distinct.
- Keep editable metadata declarations distinct from verified provenance.
- Ensure camera capture declarations never become proof of an unedited image or truthful depicted event.
- Verify v1 historical policy is immutable and v2 policy changes create new version identifiers.
- Review detector bands against dated evaluation receipts; retain explicit development-only labels and avoid any claim of calibrated probability.
- Add conflict fixtures: trusted generative declaration vs detector, untrusted capture declaration, editable AI tag on camera photo, missing C2PA, detector split, low detector score, correlated repeated views and partial stage completion.

**Exit:** no unsupported conclusion, no silent policy drift and no historical verdict rewrite.

### G6 — API, database and generated contract integrity

**Existing state:** Pydantic source of truth is `contracts.py`; generated OpenAPI and TypeScript are committed. Migrations 001–010 exist. SQLite uses WAL, foreign keys and `BEGIN IMMEDIATE` transactions.

**Work:**
- Test every endpoint's auth, validation, status code, error contract, idempotency, pagination/limits and no-store behavior.
- Validate generated OpenAPI and TS are clean after regeneration; prohibit handwritten duplicate DTOs.
- Test fresh DB, every supported upgrade path, concurrent API/worker startup, interrupted migration and foreign-key integrity.
- Review schema constraints/indexes and transaction boundaries for case grants, report creation, benchmark row writes, retention recalculation and deletion.
- Verify migration scripts are deterministic and safely replay-skipped by migration ledger.
- Establish compatibility policy for adding fields and enums; unknown future states must fail closed or map to explicit unsupported states.

**Exit:** clean generated contract diff, migration matrix passes, no orphan references or unauthorized endpoint access.

### G7 — Sessions, cases and private workspaces

**Existing state:** local owner keys, HttpOnly SameSite Strict cookie sessions, in-memory CSRF, local-origin checks, temporary workspaces, case evidence grants, notes and private reports are implemented. Owner and evidence capabilities must remain out of persistent browser storage.

**Work:**
- Verify cookie lifecycle, idle/absolute expiry, revocation, CSRF on mutating requests, origin rejection, cross-tab behavior and session renewal.
- Verify temporary workspace expiry and evidence/case/dataset retention cannot outlive the workspace.
- Test owner-to-owner isolation for cases, notes, datasets, reports and evidence; test revocation during active requests.
- Verify no raw key/token in logs, URLs, local/session storage, analytics, crash reports or export bundles.
- Validate case deletion and evidence deletion ordering, shared evidence grants, retention recomputation and report snapshot behavior.
- Document local-only trust assumptions and explicitly exclude hosted identity/multi-user readiness.

**Exit:** authorization matrix passes for owner A/B, expired/revoked sessions, temporary workspaces and direct evidence/report endpoints.

### G8 — Benchmark reproducibility

**Existing state:** immutable manifests, preflight checks, frozen run specs, real model execution, row-level predictions, cancellation/recovery and metric replay exist. The preflight explicitly does not certify dataset rights or ancestry.

**Work:**
- Preserve development-only restrictions; do not allow local benchmark manifests to masquerade as locked independent confirmation.
- Test exact duplicate IDs/bytes, parent leakage, perceptual near-duplicates, label/format confounding, unsupported roles, missing evidence grants and rights declarations.
- Freeze model/processor/runtime, code hash, metric implementation hash, dataset manifest hash, selection IDs, threshold policy and evaluation protocol.
- Verify per-row writes are fenced and idempotent; interrupted runs resume without duplicate predictions or lost rows.
- Test metric parity against independent reference implementations, positive class direction, empty/single-class subsets and confidence interval calculations.
- Export full provenance and explicit limitations; never infer legal rights or independent ancestry from a manifest.

**Exit:** exact replay yields equivalent row outputs/metrics under the same pinned environment; all development-only limits remain explicit.

### G9 — Reports and export integrity

**Existing state:** report creation requires terminal analyses and validates finding/reference linkage. Snapshots are versioned; report document is frozen; PDF/JSON/ZIP generation and protected downloads are implemented.

**Work:**
- Verify every requested check has exactly one explicit terminal/pending state in report snapshots.
- Ensure all report claims, panels, verdicts, summaries and evidence groups resolve to the exact snapshot findings and references.
- Test historical report policies, detector aliases, old model identities and v1/v2 verdict behavior without rewriting snapshots.
- Verify PDF, JSON and ZIP bytes, detached checksums, manifest completeness and offline replay.
- Test report renderer timeout, malformed input, oversized snapshot, invalid font/asset, cancellation, retry, stale worker and deletion during rendering.
- Verify user-controlled text is escaped; no arbitrary HTML, remote image URL or local path is accepted.
- Keep report rendering read-only: no inference, image processing or new origin decision during render.

**Exit:** report content equals the immutable analysis snapshot; all export hashes verify; historical reports remain reproducible.

### G10 — Security and privacy release gates

**Existing state:** security audit documents substantial local controls and explicitly outstanding controls.

**Work:**
- Treat parser/model child processes as fault isolation, not OS sandboxing.
- Design OS-level resource/process/filesystem restrictions for untrusted image parsers and native model runtime; prove them with escape/resource tests before public exposure.
- Add upload quotas, rate limits, bounded request bodies and concurrency limits.
- Review local-origin/CORS/CSRF, proxy headers, HTTPS, CSP, cookie flags and browser threat assumptions.
- Test path traversal, symlink races, polyglot inputs, metadata bombs, decompression bombs, ZIP bombs, malformed PDF and export abuse.
- Define backup encryption/access/retention/purge and WAL checkpoint lifecycle; state that logical deletion is not secure erasure.
- Add dependency/SBOM and vulnerability review; do not silently upgrade pinned model runtime dependencies.
- Keep no-network image processing and no external image upload as defaults.

**Exit:** security threat model and independent adversarial test report approved. Public deployment remains blocked until all applicable gates are satisfied.

### G11 — Performance and operations

**Work:**
- Instrument upload, decode, preview, queue wait, each forensic stage, model cold/warm inference, report rendering, benchmark rows, DB transaction time and cleanup.
- Establish representative image cohorts and repeated runs; report median/p90/p95 with hardware/runtime and concurrency metadata.
- Profile CPU, peak RSS, disk IO, WAL growth, queue wait and child process lifecycle.
- Optimize only measured bottlenecks. Any change to image resampling, model precision, crop selection, concurrency or cache semantics requires output parity and scientific regression.
- Add worker heartbeat freshness, queue depth/age, dead jobs, retry counts, stage failure distribution, report failures, orphan counts and storage usage.
- Test graceful shutdown and restart on Windows and supported local environments.

**Exit:** baseline and target are measured; no optimization changes forensic or model semantics without explicit qualification.

### G12 — Integrated qualification and independent acceptance

Run the full workflow corpus, backend suite, browser E2E, model-enabled and model-disabled modes, migrations, adversarial tests, recovery tests, export replay and human report review. Independent reviewer signs the release matrix. No P0/P1 open issue; P2 exceptions require explicit owner/approval and documented limitation.

## 5. Cross-domain workflow contracts

| Workflow | Required invariant | Failure behavior |
|---|---|---|
| Ordinary investigation | Original digest is stable from upload through report; analysis config frozen; every finding bound to evidence/config | Partial/unsupported/error states explicit; no false negative inference |
| Deep investigation | Optional recipes pinned; resource limits applied; unsupported methods do not invalidate completed independent checks | Stage-level failure isolated; final assessment accurately partial |
| Dual detector | Exact model identity, manifest and preprocessing pinned independently | One detector unavailable does not fabricate agreement or invalidate the other |
| Interrupted analysis | Lease token fences every write; completed stages retained | Retry only eligible unfinished work; exhaustion terminal and explicit |
| Private workspace | Owner/session/grant checks on every private object access | Revocation/expiry denies access; browser clears private state |
| Benchmark | Frozen spec, exact evidence digest, dataset ancestry limitations and code hash | Resume idempotently; no leakage or silent row omission |
| Historical report | Snapshot and policy version remain immutable | Renderer uses historical projection; never reruns current inference/policy |

## 6. Critical dependency graph

```text
G0 Baseline
 ├── G0.5 Detector identity ADR + alias design
 │    ├── G4 Detector qualification/integration
 │    ├── G8 Benchmark identity/replay
 │    └── G9 New report identity projection
 ├── G1 Evidence custody hardening
 │    ├── G2 Worker lifecycle/recovery
 │    │    ├── G3 Forensic method qualification
 │    │    ├── G4 Detector integration
 │    │    ├── G8 Benchmark reliability
 │    │    └── G9 Report job reliability
 │    └── G7 Session/case retention
 ├── G6 API/schema contract baseline ──> all contract-changing groups
 └── G10 Security gates ──> G12 release qualification

G3 + G4 ──> G5 Interpretation/verdict qualification ──> G9 Report acceptance
G1 + G2 + G5 + G6 + G7 + G8 + G9 + G10 + G11 ──> G12
```

## 7. Risk register

| Risk | Consequence | Mitigation / gate |
|---|---|---|
| Alias migration conflates display ID with upstream model identity | Wrong model attribution or historical corruption | Registry schema/ADR; immutable provenance; old/new fixture matrix |
| Detector bands interpreted as calibrated probability | Scientifically misleading conclusion | Null threshold policy; explicit development status; independent validation |
| Historical snapshots rewritten | Non-reproducible reports/verdicts | Append-only policy/version semantics; hash comparison |
| Worker lease race | Stale process overwrites newer work | Lease fencing tests at every write boundary |
| Cleanup misses offline period | Retained private data beyond expected TTL | Startup/worker cleanup plus explicit operational cleanup and expiry semantics |
| Logical delete represented as secure erase | False privacy promise | Document WAL/backup behavior; approved purge lifecycle |
| Benchmark leakage or non-independent data | Inflated performance claims | Parent/source grouping, locked sets and independent audit |
| Resource optimization changes evidence/model output | Scientific regression | Golden parity and sensitivity suite |
| Public exposure before OS sandbox/quotas | Parser abuse/data compromise | Public release hard-blocked pending security gates |

## 8. Acceptance criteria

- Zero critical custody hash mismatches or original-byte mutation in tested workflows.
- Zero unauthorized cross-owner access in direct API and browser workflows.
- No stale worker can mutate state after losing its lease.
- Every requested check has a correct terminal/pending/unsupported/error state.
- Every interpretation/verdict/report claim resolves to valid finding IDs and references.
- New detector records use CF/FVT-639 canonical IDs; old reports and benchmark records preserve their recorded provenance.
- Manifest, checkpoint, adapter and processor hashes unchanged by naming migration.
- Golden inference outputs and preprocessing parity unchanged by naming migration.
- OpenAPI and generated TypeScript remain synchronized.
- Interrupted eligible analysis, report and benchmark work resumes or terminates explicitly within configured attempts.
- Benchmark exports replay from frozen specs and source rows.
- PDF/JSON/ZIP checksums verify; report snapshots are immutable.
- No sigmoid is represented as calibrated origin probability.
- No unqualified method is represented as production-qualified.
- Public release is blocked until the security and deployment gates are independently approved.
- Performance targets are set only after representative baseline measurement.

## 9. Rollback and migration strategy

- Implement in isolated branches/package-sized PRs; one state/contract migration at a time.
- Before schema migration: backup DB, verify backup restore, capture migration ledger and row counts.
- For detector IDs: dual-read old and new IDs, single-write canonical IDs, preserve old values in immutable history; do not bulk rewrite report snapshots.
- For report/verdict policy: add new version, keep prior readers/policies, verify old artifacts before rollout.
- For worker changes: retain compatible queue schema and old worker startup until new worker passes shadow/fixture parity; never run incompatible worker versions concurrently against shared DB without an explicit compatibility proof.
- Roll back by reverting code while retaining additive schema; destructive down-migrations are not assumed safe.
- Any data repair must be deterministic, dry-run reviewed, backed up and independently verified.

## 10. Independent plan audit and revisions

**Principal architecture review:** rejected microservice/queue/database replacement absent measured limits; kept modular monolith and SQLite boundary; moved contract baseline and identity ADR ahead of dependent work.

**Forensics review:** rejected adding PRNU/CFA/double-JPEG methods as immediate implementation commitments; requires same-camera references, controlled pipelines and held-out cohorts; preserved descriptive-vs-attribution distinction.

**Security/reliability review:** elevated offline expiry cleanup, backup/WAL semantics, parser sandboxing, quotas and child-process threat boundaries; explicitly blocked public deployment.

**QA review:** replaced broad “test thoroughly” language with state-transition, crash-point, negative authorization, historical snapshot and scenario-corpus gates; distinguishes receipt evidence from tests rerun by execution agent.

**Programme review:** sequenced baseline → identity/evidence → lifecycle → domain qualifications → integrated release; parallel work only where contracts/dependencies permit.

## 11. Definition of done

The plan is complete when all four planning documents agree, every issue has a source-grounded disposition, all accepted work packages have measurable exit gates, no historical evidence is rewritten, and the execution agent can implement without guessing. The application transformation is complete only after G12 independent acceptance—not merely when code merges.
