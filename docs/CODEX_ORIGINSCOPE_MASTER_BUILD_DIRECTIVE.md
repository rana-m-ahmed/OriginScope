# Codex Master Execution Directive — Build OriginScope End-to-End

**Copy/paste this entire document into Codex with the OriginScope project directory open.** Place this file and the companion v3 project plan in the repo so the agent can reopen them during long execution.  
**Companion specification:** `docs/ORIGINSCOPE_MASTER_PROJECT_PLAN_V3.md` (**mandatory reading**)  
**Operating mode:** Autonomous repository engineering; inspect → implement → test → audit → improve → report.  
**Version:** 3.0, November 15, 2026  
**Do not stop at a plan or generate only frontend mockups. Implement actual functioning software, one verifiable milestone at a time.**

---

## 0. Mission and execution standard

You are the principal engineer and adversarial quality reviewer for **OriginScope**, a full-stack, evidence-first **Image Authenticity & Digital Forensics Workbench with a Forensic Benchmark Lab**. Build an elegant, performant, secure, maintainable and scientifically honest product in the **existing repository**, not a separate toy app. Respect all inherited working components, archived experiments, and the design/semantics described in the master specification.

Your deliverable is functional source code, migrations, worker services, model adapters, forensic methods, UIs, API contracts, report generation, Benchmark Lab, tests, CI, deployment instructions, and truthful execution receipts. Make the application progressively demonstrable even if external checkpoints or network access are blocked. Do not mistake synthetic fixture QA for a real pretrained-model result.

**Overarching non-negotiable:** OriginScope should **never** claim that one detector score proves an image is real/fake, that a valid C2PA signature proves the depicted scene, or that editable EXIF establishes camera provenance. Implement independently sourced evidence channels and a deterministic, finding-linked assessment. Avoid “AI probability” without genuine calibration on a specified domain.

### Read these local files before touching code

1. `docs/ORIGINSCOPE_MASTER_PROJECT_PLAN_V3.md` — complete governing product and engineering plan.
2. `docs/PRODUCT_MASTER_SPEC.md` — starter project baseline.
3. `docs/forensic_platform_v2/00_EXECUTIVE_PRODUCT_BLUEPRINT.md`.
4. `docs/forensic_platform_v2/01_FORENSIC_EVIDENCE_AND_ASSESSMENT_ENGINE.md`.
5. `docs/forensic_platform_v2/02_PERFORMANCE_ARCHITECTURE_AND_SECURITY.md`.
6. `docs/forensic_platform_v2/03_BENCHMARK_LAB_AND_SCIENTIFIC_VALIDATION.md`.
7. `docs/forensic_platform_v2/04_UX_WORKFLOWS_AND_REPORT_DESIGN.md`.
8. `docs/forensic_platform_v2/05_FEATURE_PRIORITIZATION_AND_DELIVERY_PLAN.md`.
9. `docs/forensic_platform_v2/09_RESEARCH_TO_PRODUCT_EVIDENCE_BRIDGE.md`.
10. `services/api/app/main.py`, `services/api/tests/test_evidence.py`, `apps/web/app/*`, `compose.yaml`, `apps/web/package.json`, `packages/contracts/openapi.json`.
11. When actually present: `OriginScope_ViT_Arsenal_Selection_Audit_2026-11-13.md` and v8.7.1 forensic audits. Do not fabricate missing paths or assume an archived reference is an available file.

If two documents conflict, use the newest explicit user instruction and **the v3 plan**, then v2 documented science, then historical proposal. The current instructor rule is **custom student model must be a ViT**; the latest conditional shortlist is DINOv3-S/16 or EVA02-S/14, with DeiT-III backup. The older MobileNetV4 and “DeiT-only” decisions are superseded. **CF-224** is the first published reference detector. **CF-384** is a conditional deep comparison; these two are from the same family and are not independent voters. Historical v8.x DINOv3 heads are research comparators, not certified default detectors.

---

## 1. Audit actual repository state; preserve and version it

Before changing any source:

- Print repository tree (bounded), git status, active branch, `git log -n 5` if available, package/dependency manifests and current OpenAPI routes.
- Identify implemented vs missing. The previous starter provided upload/hash/private storage/preview/delete and basic web pages; the analysis endpoint deliberately returns 501. Do not say CF inference already works unless you run it.
- Run the baseline Python tests, frontend typecheck/build if install available, and `docker compose config`. Record exit codes and important errors. If npm packages cannot be downloaded, mark `BLOCKED_NETWORK` and preserve the attempted commands. Do not treat skip as success.
- Create `docs/implementation_reports/BASELINE_REPO_AUDIT.md` listing **verified code paths**, threat issues and enhancements; include a file/change manifest and input source version.
- Work on a versioned branch/commit if git is available; do not reset or delete any unrelated user changes. Never overwrite historical v8.x evidence archives.
- Use `git diff` to review your own work; do not unilaterally change cloud, GitHub, secrets, Kaggle settings or public deployment.
- Prepare a **migration**, not wholesale replacement, of existing API and web code, preserving `/v1/evidence` compatibility until the new client is ready.

If you cannot access a necessary secret, pretrained weight or independent external dataset, use a **conspicuously labeled fixture/mocked implementation only for unit tests** and keep real inference **unavailable** until correct assets load. Do not return synthetic scores on the real API as if official CF inferred them.

---

## 2. Prioritized execution phases — implement immediately

Complete the stages below in dependency order. Make progress until all eligible milestones are done or genuinely blocked by unavailable external dependencies. After each stage, run its tests, save a concise receipt, fix failures, and continue. Prefer a smaller fully working vertical slice to many inert classes and placeholder endpoints.

### Phase A — Repo, contracts, baseline safety and durable state

**Build:**

1. Organize/retain `apps/web`, `services/api`, `services/worker`, `packages/contracts`, `ml`, `docs`, `infra` as needed. Do not unnecessarily split simple modules into distributed microservices.
2. Pin reproducible package versions/lockfiles with recorded source hashes; maintain `.env.example`, `.gitignore`, secret handling, README and CI. Use current supported Next.js/React and Python/PyTorch versions only after compatible-install verification.
3. Keep the original image-upload API but improve actual stream limits, pixel caps, decompression warning treatment, quarantine cleanup, original atomic storage, crash reconciliation, duplicate/refcount handling and error semantics. **Hash input bytes before decode.** Preserve the original file unchanged; previews use sanitized raster derivatives.
4. Add relational DB layer/migrations (SQLite for single-machine demo; PostgreSQL-ready schema), application transaction boundaries, `EvidenceFile`, `StoredObject`, `AnalysisRun`, `StageExecution`, `ForensicFinding`, `ModelVersion`, `ModelRun`, `AuditEvent`, `Report`, `Case`, `BenchmarkDataset`, `BenchmarkRun`. Do not over-engineer persistence before first slice. The schema must support **versioned analyses and deletion**.
5. Add ownership: a scoped expiring anonymous evidence token for private Quick Check, and a minimal explicit private-demo user/auth mode for cases; do not expose evidence by guessed UUID alone when public deployment is configured. Enforce authorization for original bytes, sanitized preview, reports and job events.
6. Define Pydantic request/response/error contracts, generate OpenAPI to the repo, generate the TS client from it, use those types in the web UI. Avoid hand-maintaining incompatible client DTOs.
7. Implement unique idempotency keys for upload retry/analysis requests, typed errors, required monitoring IDs, and safe logs. Recovery must handle store and DB partial commit.

**Tests:** valid JPEG/PNG/WebP, corrupted and mislabeled bytes, bytes/pixels caps, EXIF orientation, duplicate uploads and delete, `sha256(upload)==sha256(stored)`, concurrency and crash cases, safe error payloads, cross-user IDOR (in multiuser mode), no files under public webroot.

**Exit:** real file → accepted evidence UUID / digest → authorization-protected preview/details → safe deletion. Existing baseline tests still pass. Save `PHASE_A_RECEIPT.md` with actual commands/results.

### Phase B — durable asynchronous orchestration and CF-224 real inference

**Build:**

1. Add Redis + RQ (or a comparably durable well-understood queue) in Docker Compose; separate worker process from FastAPI web process. DB is authoritative for persistent job state and stage outcomes. Implement transactional intent/outbox or a tested recovery mechanism for API-crashes-between-DB-and-queue.
2. Model stage states: `CREATED/QUEUED/RUNNING/COMPLETED/PARTIAL/FAILED/CANCELLED`; per-stage `NOT_RUN/QUEUED/RUNNING/COMPLETED/UNSUPPORTED/SKIPPED/ERROR/CANCELLED` with reason codes and timestamps. Support retry with bounded attempts, idempotent stage keys, dead letters and cancellation between batches. API returns 202, never blocks a web worker on heavy inference.
3. Implement a **typed `ModelAdapter` interface** with a verified model registry, weights SHA-256, source commit, license, pretrained checkpoint identity, processor revision/hash, score direction and threshold policy. No arbitrary user-supplied model URL or untrusted pickle.
4. Integrate the **official OwensLab Community Forensics 224 checkpoint** from `OwensLab/commfor-model-224` and its actual official implementation. Inspect upstream code before writing wrapper; pin safe artifact hashes and exact transform (resize/crop/orientation/RGB/normalization). Record `raw_logit`, score transformation and **higher-is-synthetic vs higher-is-real** polarity. Keep model resident and under `eval()` / `torch.inference_mode()`. Document CPU/GPU environment, model cold/warm load. Do not infer class mapping from guesswork.
5. Make a real golden test: official inference reference and API worker produce matched continuous outputs on the same images within measured precision tolerance. Verify threshold mapping and negative/positive control fixtures with known image provenance (but fixture origin doesn't establish model correctness alone).
6. Publish `POST /v1/analyses`, `GET /v1/analyses/{id}`, status/events and `/v1/models`; store real model result with weight/processor checksum, input digest, latency, warnings and decision policy. If no calibrated policy exists, show **raw model signal** and label decision as experimental/indeterminate as scientifically appropriate, not “94% likely AI.”
7. Separate CPU parser queue and model queue where beneficial; bound GPU workers and job admission. No fake progress percentage.

**Tests:** at-least-once job replay, worker kill/restart, GPU unavailable fallback/declared block, missing weights, corrupted model SHA, wrong label polarity, cache hash mismatch, retry model failure, health readiness and API error state. **Real inference must be visibly distinguished from fixture tests**.

**Exit:** upload a real supported image, enqueue CF224, produce and persist a real score, retrieve it from the API and display in browser with version and limitations. If official model access unavailable, this phase is `BLOCKED_EXTERNAL_MODEL`, not `COMPLETE`; continue building independent forensic modules without false claims.

### Phase C — independent forensic evidence channels + assessment policy

**Build:**

1. Implement isolated ExifTool metadata parser using `subprocess` with `shell=False`, timeout, bounded JSON output and escaped display. EXIF/IPTC/XMP fields are **editable assertions**, not capture proof; GPS redacted by default. Capture parser/version identity and error states.
2. Integrate official `c2pa-python.Reader` (and `Context`/`Settings` as supported by installed version), with explicit trust-anchor policy and pinned list version. Distinguish manifest absent; binding/signature valid; trusted under policy; valid but untrusted; invalid; unsupported; parser error. Disable remote manifest fetching and arbitrary external URLs by default. Parse active manifest, assertions and ingredients without presenting signed claims as facts about depicted reality.
3. Implement typed `ForensicFinding` and `ProvenanceRecord`; include evidence level, method, input original digest, configuration/tool version, error and limitations. Ensure **every user-visible claim** points to one or more eligible `finding_id`s.
4. Build deterministic `AssessmentPolicy` with four separate display channels: custody, signed provenance, statistical model signal, technical/processing diagnostics. No cross-channel weighted authenticity probability or fake majority vote. Show contradictions as distinct claims.
5. Record file/container details, optional JPEG quantization table and technical observations. Treat recompression, EXIF software tag, missing metadata and absent C2PA as **neutral for AI origin**.
6. Build validation fixtures: valid/trusted signed sample, valid/untrusted signer, intentionally invalid binding, absent manifest, corrupt manifest, oversized EXIF, GPS and malicious XMP strings. Use only licensed fixtures and record how generated; no invented trust state.

**Tests:** C2PA truth table with actual SDK integration when package/resources available; missing manifest is **COMPLETED scan with `ABSENT` finding**, not `UNSUPPORTED` module; replay after trust-anchor change yields new result revision; claim-policy assertion tests; script injection cannot render in UI/report; no original byte mutation.

**Exit:** Quick Check produces true hash, declared metadata, C2PA status, CF result or explicit blocked state, and qualified finding-linked summary. Every module and error is individually inspectable.

### Phase D — excellent frontend and complete Quick Check experience

**Build:**

1. Use Next.js App Router/TypeScript, accessible components and controlled design tokens, dark premium scientific instrument aesthetic. Maintain neutral semantic accents, readable type, polished component states and responsive desktop/tablet/mobile. Prefer meaningful clean design over flashy effects, fictitious charts or fake scores.
2. Pages: landing and `/analyze`, real upload/dropzone with supported formats and limits; progress `/analyses/{id}` with truthful stage updates; results evidence-channel overview; full hash/copy, model info and limitations; metadata and C2PA detail panels, simple model-card view.
3. Use generated OpenAPI client; do not copy Python/TS schemas manually. Use authorized/expiring access handles and privacy controls; render sanitized preview, not unrestricted original file.
4. Support empty/loading/partial/error/retry/unsupported/no-credentials/invalid-credentials/scientific-conflict and privacy states. No empty decorative buttons. All interactive controls work; show partial results if CF unavailable.
5. Inspect screenshots at 360, 768, 1024 and 1440px. Run Playwright real browser E2E with actual API; accessibility keyboard/focus and common screen-reader state announcement; test light background content if provided.

**Exit:** compelling, reliable, complete Quick Check web user journey connected to actual backend—not only a landing page. Record build/TS/Playwright results and reviewed screenshots. If npm install blocked, report `BLOCKED_NETWORK` and exact steps; don't mark compiled.

### Phase E — structured forensic report, receipts and privacy-safe export

**Build:**

1. Deterministic evidence summary templates; report preview, HTML→PDF in isolated renderer (no network/file egress), JSON evidence dump, detached artifact hash manifest after PDF bytes finalized.
2. Include original SHA and integrity scope, model+processor versions/threshold policies, raw and normalized score interpretation, EXIF editable disclaimers, C2PA binding/trust, diagnostic recipes, unsupported/errors and analysis timestamp. Every conclusion has resolvable finding refs.
3. Version report/analysis; emit new report version on recomputation; preserve earlier receipt. A hash of PDF goes in **detached receipt**, not self-referential within PDF body. Keep raw image absent from reviewer bundles unless user expressly selects an authorized private export.
4. Redact EXIF GPS by default, avoid personal data logs, add delete and anonymized export options; verify permitted downstream redistribution.

**Exit:** real analysis → UI report preview → downloadable PDF+JSON+hash receipt → independent sha verifier; malicious/Unicode metadata cannot inject scripts, leak secrets or corrupt the PDF.

### Phase F — Deep Inspection, processing diagnostics and model extensibility

**Build:**

1. CF-384 secondary adapter: pin official weights/processor, golden parity; only offer if measured improvement/cost justifies and resource budget permits. Do not present CF224 and CF384 as independent evidence votes.
2. Model registry UI and run selector. Add `originscope-vit-v1` adapter when **actual team-trained ViT** checkpoint and model card exist; until then label `NOT_TRAINED`, never a pretrained fake model score.
3. Controlled JPEG quality/resize transformations applied to derived copies only; preserve original unchanged and store transform+processor hashes, compression parameters, model responses and unique-image/parent identity. Label results as *stability diagnostics*, never proof of image tampering.
4. Side-by-side original/derived viewer, model comparison with same-image identifiers, technical metadata/codec panel, method limitations and ability to download authorized diagnostic data.
5. Cancel/queue optional Deep analysis independently of Quick. Deep path needs per-image budget and user confirmation when computationally expensive.

**Exit:** optional real Deep Inspection with one validated higher-resolution or second model (if available), correctly labeled stability chart and explicit partial state; measurable incremental value and resource cost.

### Phase G — Benchmark Lab (core product differentiator)

**Build:**

1. Data registry with task and label meaning: `FULL_SYNTHETIC_ORIGIN_BINARY`, `MANIPULATION_LOCALIZATION`, `PROVENANCE_VALIDATION`, `STABILITY`, `DEPLOYMENT_PERFORMANCE`; prevent incompatible metrics across tasks.
2. Dataset preflight with source/license/rights/split roles, image IDs and hashes, exact/near-duplicate flags, parent/camera/generator group and original format × label association, potential model-training exposure, role contamination. Source ancestry uncertainty must remain `UNVERIFIED` rather than magical `INDEPENDENT`.
3. Freeze `BenchmarkRunSpec` JSON digest before eval, including model/processor/checkpoint/threshold, sampling IDs, transformations, device and code revision. Do small **stratified** smoke then run bounded full inference, saving row-level records and stage resumes.
4. Compute AUROC (only if two compatible labels), standardized pAUC @5% with stated convention, authentic FPR and CI, synthetic recall, per-source/held-generator, worst supported group, balanced metrics and same-image paired difference. Bootstrap parent/source groups; offsets are repeated measures not new images. No test-informed threshold recalibration.
5. Add dataset-health UI, model comparison panels, robustness matrix, false-positive/error explorer, coverage/limitations cards and reviewer ZIP (no restricted raw images by default). Include a script to independently recompute reported metrics from exported rows.
6. Handle DATA-002 as **development-exposed and acquisition-format-confounded**, not as the sole external proof. Mark unavailable independent sources `EXTERNAL_BLOCKED`; never invent generalization or promote a repeatedly consulted set to pristine held confirmation.
7. Add separate hardware performance study with cold/warm CPU/GPU inference, full-path p50/p95/p99, peak RAM/VRAM, throughput and real cost estimates based on measured host; mark target vs measured.

**Exit:** one real, licensed/admissible benchmark run with checks, frozen models, row-level predictions, correct metrics/intervals, independent recomputation and inspectable error atlas. If only one model currently available, implement scaffold and real single-model benchmark; the two-model comparison requirement remains `BLOCKED` until second validated model is integrated. Do not use demo fixtures to claim external generalization.

### Phase H — cases, model training integration, product hardening

**Build:**

1. Case workspace with user-auth checks, attach evidence, analyst notes separate from automated findings, version history, compare and report export. Include retention/deletion, shared objects and audit event tests.
2. Add `ml/` Kaggle training/export runbook for our own ViT, choosing DINOv3/EVA02 via bounded rights-and-lineage-aware pilot, DeiT fallback. Do not run full train unless dataset license, split and resource gates pass; export team-trained checkpoint, model card, hashes, inference parity and source-held evaluation.
3. Security adversarial sweep: polyglot, huge pixels, metadata script injection, C2PA remote URL, zip bomb/EXIF abuse, IDOR, auth bypass, malicious model artifacts, SQL/HTML injection, report rendering network exfiltration, failed queue and deletion races.
4. Performance profiling and tuning: warm persistent models, bounded batches, per-device queue, separate CPU/GPU workers, caching by all relevant image+model+processor+policy revisions, hardware-specific latency and cost. Optimize only after score/low-FPR parity.
5. CI/release: pinned packages, static/type/pytest/Playwright, Docker builds, sample fixtures, runbooks, migrations, secret scanning, reproducibility, minimum requirements. Generate real demo and academic submission checklist.

**Exit:** coherent course-complete private demo with a real trained ViT, cases, report, Benchmark Lab baseline and honest scientific limitations. Public beta readiness is a separate security/licensing/operations gate.

---

## 3. Exact scientific, security and product rules (enforce programmatically)

### 3.1 Forensic interpretation

- Original SHA-256 is original-byte identity **since upload**; not historical scene/camera authenticity.
- EXIF/XMP/IPTC declared origin is editable, not proven provenance.
- C2PA manifest presence, binding/signature validity and signer trust are **separate properties**; absence neutral. Signed claims don't establish a pictured event as true. Remote C2PA resources blocked by default.
- CF model score must identify its exact model ID/weights/processor/score direction. No generic `% fake`, no uncalibrated probability. No silent model/threshold fallback.
- JPEG double-compression, resampling, quality and patch translation effects are not direct forgery proofs.
- Full-image origin detection does not supply trustworthy pixel-level manipulation masks; no unsupported heatmaps.
- A failed module returns explicit `ERROR` and can produce `PARTIAL` run, **never** “authentic.”
- No paper/research score reported as observed product performance until paired product deployment evaluation is actually executed.

### 3.2 Engineering reliability

- Original bytes never mutated. Derived transformations use parent SHA and reproducible transform specs.
- At-least-once queue with DB-authoritative stage status, idempotent retries, bounded resource/time, deterministic finalization and restart recovery.
- File hash/cache keys include decoder and original image; ML cache also includes model weights, processor, precision/method revision and transform. C2PA cache includes trust policy/anchor revision.
- Auth scopes all evidence/case/report/job data. Do not leak across tenants via dedup or error messages.
- Apply OWASP-style defense in depth to uploads, isolate subprocesses, deny arbitrary external fetch, safe HTML/pdfs and sanitized previews.
- Session/retention choices documented, private by default, no default third-party image sharing.

### 3.3 Scientific study validity

- Dataset source and generator ancestry checks, license gate, format/label shortcut audit, separate training/dev/calibration/external/locked/confirmation roles.
- Count **unique source images**, and preferably parent/source groups, not shifted transforms as independent data.
- Model thresholds frozen on declared permitted calibration data; test and final confirmation never refit the decision rule.
- Same-image fair model comparisons and compute-matched multi-view controls. CF224/384 same family, no pseudo-independent consensus.
- Negative results are legitimate; distinguish insignificant, equivalent and underpowered.
- In current historical v8.7.1 corpus, 1,200 phase images were already exposed; do not claim novel independent replication.

### 3.4 UX quality

- One primary upload path; real stage progress; plain-language cautious summary and optional deep details; mobile accessible.
- No inert controls or generated placeholder numbers presented as reality. Real empty/loading/error states.
- Reports, charts and model comparisons have actual denominator, source, method and version. A reviewer should be able to trace the origin of every number.
- Screenshot and browser review are required. Improve designs iteratively, don't just call them premium.

---

## 4. API, contracts and schema constraints

The full schema is in the v3 master plan §§6, 11–14. Build typed responses around these invariants:

```text
EvidenceFile ──(1:N)── AnalysisRun ──(1:N)── StageExecution
             │                         ├── ForensicFinding ──(N:M)── Claim
             └── StoredObject          ├── ModelRun ──(N:1)── ModelVersion
                                       └── Report (versioned)
Case ──(N:M)── EvidenceFile
BenchmarkDataset ──(1:N)── BenchmarkRun ──(1:N)── BenchmarkPrediction
```

Minimum API additions: `POST/GET /v1/analyses`, `GET /v1/analyses/{id}/events`, `retry/cancel`, `GET /v1/models`, case CRUD, report create/get/download, benchmark dataset/preflight/run/results, live/ready checks. Preserve existing `/v1/evidence` until migration. Provide error `code`, `retryable`, `trace_id`, safe description. Generate the TypeScript client from backend OpenAPI and use it.

**Claim provenance:** every assessment statement must point to `finding_ids[]` and required method input hash. `C2PA_NOT_PRESENT` produces a completed scan finding with presence `ABSENT`; it does not imply model origin. Report PDF SHA belongs in detached receipt calculated *after* final PDF write.

---

## 5. Execution/test runbook; do not conceal failures

After every phase:

1. Run applicable commands (`pytest`, Python typecheck/lint, `npm run typecheck`, `npm run build`, `npm run lint` when configured, Playwright, Docker build/config, migration check). Record actual pass/fail/skipped with command and exit code.
2. Test at least one **real decoded-image** pipeline and one deliberately malicious/invalid fixture; where model weights are present test **official checkpoint**. Mock-only tests do not count as real model integration.
3. Re-read file diffs for unintended changes/unsafe migrations, compare new source files to inherited starter, audit versioned contracts.
4. Perform three explicit review passes:
   - **Pass 1 — Functional:** end-to-end request, correct UI state and audit trail.
   - **Pass 2 — Adversarial:** wrong label polarity, corrupt C2PA, malicious file, unknown dataset, worker death, privacy cross-owner.
   - **Pass 3 — Scientific/UX:** unsupported certainty and model calibration, misleading heatmap, hidden denominator, report citation and accessibility.
5. Fix all P0/P1 defects before declaring phase complete. If a dependency prevents verification, mark it `BLOCKED` with reason, resolution and exact rerun command; do not inflate coverage or invent test metrics.
6. Update `docs/implementation_reports/FEATURE_STATUS_MATRIX.csv` with `PLANNED`, `IMPLEMENTED_UNTESTED`, `UNIT_TESTED`, `REAL_INFERENCE_VERIFIED`, `INTEGRATION_VERIFIED`, `SCIENTIFICALLY_VALIDATED`, `BLOCKED`, `DEFERRED` (per feature, not global success).
7. Update `docs/implementation_reports/EXECUTION_LOG.md` with action, commands, outputs, timestamp, commit/source IDs and measured hardware/latency when applicable.
8. Commit coherent working changes only after their tests pass (if repository user permissions allow); preserve original and new docs. Never rewrite old scientific evidence ZIPs.

### Required adversarial fixtures and scenarios

- Correct simple JPEG/PNG/WebP, different EXIF orientation, 20 MiB byte cap, pixel limit, truncated file, malicious name, embedded fake HTML, huge PNG text, animated WebP/unsupported modes, near-pixel-limit JPEG.
- C2PA absent, valid trusted under test roots, signature valid but untrusted root, invalid binding, corrupt parse, remote URI blocked.
- Official CF adapter raw direction and native processor parity, missing weights, checksum mismatch, GPU absence, model OOM, severe codec transform and unexpected image types.
- Queue job double-delivery, worker SIGKILL, DB outage during stage, storage failure after file move, idempotent retry, cancel, partial success and stage history.
- Anonymous expired token, cross-tenant original/preview/report access, duplicate uploads from separate users, deletion and shared object remaining.
- Data-role contamination, exact/near-duplicate, unknown rights, same format per label, single-class dataset, unsupported manipulation masks, recalibration leak, mismatched model comparison IDs.
- Report data leakage, self-referential checksum trap, phrase “proven real” with no valid evidentiary support, missing finding IDs and markdown/script injection.

### Honest performance measurements

Benchmark **on known hardware**: checkpoint cold load, initial forward, warm p50/p95 full model path, end-to-end Quick Check, preprocess/metadata/C2PA/PDF, peak RAM/VRAM and concurrency. Targets in master plan are provisional. No fake SLO pass without measurements. GPU/CPU profiles not directly comparable. Any ONNX/quantization/FP16 path must pass golden score and false-positive nonregression before it is named “optimized.”

---

## 6. Deliverable reports and final response format

At the end of each meaningful working session, provide a compact factual summary plus files changed, real behaviors demonstrated, missing/blocked features and exact next steps. Don't make the user deduce whether the app was tested.

**Expected repo documents:**

```text
docs/implementation_reports/
    BASELINE_REPO_AUDIT.md
    ARCHITECTURE_AS_BUILT.md
    FEATURE_STATUS_MATRIX.csv
    EXECUTION_LOG.md
    SECURITY_AND_PRIVACY_AUDIT.md
    MODEL_PARITY_AND_CHECKPOINTS.md
    FORENSIC_SDK_QA.md
    BENCHMARK_METHODS_AND_RESULTS.md
    PERFORMANCE_PROFILE.md
    FINAL_RELEASE_READINESS.md
```

**Final response template** (populate only verified facts):

- Implemented: working product vertical slices and paths.
- Verified: tests/builds executed, totals, failures and exact commands.
- Real ML: model ID/revision/hash, official parity results, actual hardware inference status, calibration/threshold caveats.
- Forensics: validated C2PA statuses and metadata checks; methods that remain unsupported.
- Benchmark: actual dataset source/role, admissibility and results; independent evaluation blocked if unavailable.
- Performance: measured hardware-tagged p50/p95/cost or `NOT_MEASURED`.
- Security/privacy: results and unresolved threats, public/private readiness.
- Artifacts: completed repository changes, screenshots, sample reports, model cards, frozen manifests, docs.
- Blockers: exact external requirements/permissions with reproduction command; no fabricated completion.
- Next action: smallest unblock/implementation task, not a new broad research expedition.

---

## 7. Strict fail and release gates

Never declare `READY_PUBLIC_BETA` unless all of the following pass in an actually deployed configuration: private authorization, input parser isolation and caps, rate limits/quotas, retention/deletion, secrets security, model hash/preprocessor/polarity, report provenance and integrity, worker recovery, performance and source licensing. `READY_PRIVATE_DEMO` has a separate narrower definition with localhost-only explicit limits and real functionality; it is **not** permission to expose anonymous image ingestion on the public internet.

Never declare `GENERALIZATION_VALIDATED` solely from DATA-002 or repeatedly examined CF-Eval; these may be source/format confounded or development exposed. Never imply published model benchmark scores are app-measured performance. Never say a trusted signature proves the scene is true. Never call a full-image classifier's attention map a pixel-accurate manipulation mask.

---

## 8. Working style: relentless iteration with scope discipline

- **Do the work.** Read first, then write code and tests; do not respond with a generic architecture essay without implementation.
- Work in small irreversible-risk-minimizing commits. Preserve working upload endpoint and old user files. Maintain backward-compatible API migration where feasible.
- Spend effort on real golden model parity, secure file handling, C2PA trust semantics, evidence claim traceability and Benchmark Lab scientific validity before advanced visuals.
- Be aesthetically ambitious: use deliberate design tokens, polished responsive layouts, meaningful charts, keyboard interactions, empty/error states, skeletons for real loads, and high-quality report typography. But science and security outrank animation.
- When dependencies are missing, keep implementing independent functional areas. State the verified blockers; don't stop to ask low-value confirmations. Seek explicit authorization for secrets, public deployment, financial changes or irreversible external actions.
- Never invent source code APIs; consult exact installed package docs and official upstream implementation as needed. Pin and test.
- When local environment/tool limit prevents complete output, preserve a truthful working checkpoint, tests and detailed continuation command; do not pretend future work has been executed.

**NOW START:** audit actual repository, preserve baseline, implement Phase A→B as a real upload-to-CF224 vertical slice, and continue through the phases only as their quality gates pass. Produce a functional OriginScope product, not an attractive demo of unimplemented science.
