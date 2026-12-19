# OriginScope — Functional Test Strategy

**Baseline:** 2026-12-19. This strategy defines the required proof for remediation packages; it does not claim these tests were executed during planning.

## 1. Test principles

1. Test observable behavior and invariants, not file existence.
2. Preserve real image bytes and real pinned model behavior where the test's purpose requires them.
3. Keep fast deterministic unit tests separate from opt-in real-model, adversarial and performance campaigns.
4. Make unsupported, unavailable, failed, cancelled and incomplete states explicit.
5. Every test fixture records provenance, license/rights status, parent grouping, expected result and limitations.
6. A skipped test is not a pass. Report skipped reason and its qualification impact.
7. Never use a synthetic fixture adapter as proof of real-model inference.
8. Do not use benchmark fixtures to claim independent accuracy.
9. Historical report/verdict fixtures are immutable regression assets.
10. Run the suite from a clean supported environment and retain machine-readable receipts.

## 2. Existing test inventory

Repository currently contains:
- Backend tests: `test_analysis.py`, `test_benchmarks.py`, `test_cases.py`, `test_compact_reports.py`, `test_custody_verdict.py`, `test_detection_hardening.py`, `test_diagnostics.py`, `test_dual_detectors.py`, `test_engine_completion.py`, `test_evidence.py`, `test_forensic_processing_controls.py`, `test_forensic_reliability.py`, `test_forensics.py`, `test_generator_traces.py`, `test_independent_forensic_qa.py`, `test_interpretation.py`, `test_model.py`, `test_reader_document.py`, `test_recovery.py`, `test_reports.py`, `test_resident_runtime.py`, `test_sessions.py`, `test_spatial_context.py`, `test_verdict.py`, `test_verdict_v2.py`, `test_visual_report.py`, `test_workbench_cpu.py`.
- Browser E2E: `quick-check.spec.ts`, `workspace.spec.ts`, `save-and-session.spec.ts`, `temporary-workspace.spec.ts`, `report-reader.spec.ts`, `experience.spec.ts`, `upload-drop.spec.ts`, `cinematic.spec.ts`.
- CI: `.github/workflows/ci.yaml`.

The test inventory is not a coverage claim. G0 must map each test to behavior, identify tests requiring optional model assets and ensure no test name is treated as proof without inspecting assertions/fixtures.

## 3. Required QA layers

### QA-A — Unit tests

- Evidence hashing, token hashing, authorization decisions, retention calculation and idempotency conflicts.
- State transition validators and verdict policy resolution.
- Model manifest/receipt validation, alias resolution and canonical identity serialization.
- Forensic method math, recipe selection, limits, unsupported format handling and deterministic output schemas.
- Interpretation grouping and finding/reference resolution.
- Benchmark metrics, positive-class semantics, confidence interval arithmetic and export parsing.
- Report link validation, snapshot version selection, canonical serialization and checksums.

### QA-B — API/database integration

- Upload and retrieve original/preview; verify independent SHA-256.
- Owner/session/case/dataset/report authorization across API boundaries.
- Concurrent uploads with same digest, duplicate retry key with same/different bytes and concurrent delete.
- Fresh migration and upgrade migrations 001–010; simultaneous API/worker startup; interrupted migration.
- Analysis idempotency, queue admission, cancellation, expiry, unsupported stage and retry exhaustion.
- Report creation only for terminal analysis; reject unresolved findings/references; enforce private case context.
- Benchmark admission, frozen spec, owner grants, selected subset and replay.
- Error contracts, trace IDs, no-store headers, bounded request/response and no secret leakage.

### QA-C — Worker and recovery integration

Inject termination at:
1. After job claim, before stage start.
2. After stage set RUNNING, before child start.
3. During parser/model child execution.
4. After child result, before finding persistence.
5. After finding persistence, before next stage.
6. During lease expiry while old worker remains alive.
7. During cancellation and during final status commit.
8. During report artifact creation, before READY.
9. After benchmark prediction but before row commit.
10. After row commit, before next image.
11. During benchmark metrics finalization.
12. During cleanup/reconciliation.

For each: restart worker, assert lease fencing, attempt count, stage/row preservation, deterministic terminal state and no duplicate finding/artifact.

### QA-D — End-to-end browser workflows

Exercise real API/worker/browser:
- Upload → Quick analysis → complete findings → report → PDF/JSON/ZIP export → checksum verification → deletion.
- Deep mode with optional dependency present and absent.
- CF enabled, FVT-639 enabled, both enabled, neither enabled and one detector timing out.
- Temporary workspace, reload recovery, expiry, cross-tab lock, case creation, evidence attachment, note revision, report access and revocation.
- Benchmark dataset admission, run, cancellation, resume, history and export replay.
- Network loss during upload, polling, report creation and download.
- Stale response after selection change; duplicate submission and idempotency.
- Session expiry while report reader is open; private content is cleared and reauthorization is required.

### QA-E — Scientific validation

For every detector/method:
- Freeze a protocol before looking at final confirmation results.
- Keep train/calibration/development/locked confirmation cohorts distinct.
- Group by parent/source/camera/generator/scene and processing lineage to prevent leakage.
- Record rights, consent, acquisition, generation/edit pipeline and labels; label uncertainty explicitly.
- Use format- and processing-matched cohorts; do not let class be confounded with PNG/JPEG or source platform.
- Report confusion matrix, class-specific precision/recall, FPR/TPR at specified operating points, ROC/PR where appropriate, confidence intervals, calibration diagnostics, subgroup results and paired error correlations.
- Evaluate JPEG recompression, resizing, crop, screenshot, blur, noise, color conversion and social-media transcoding.
- Include false-positive camera examples and false-negative generated examples.
- Require independent reviewer of split design and ground truth.
- No universal AI/camera accuracy claim from small convenience datasets.
- Same-model transformed views are sensitivity measurements, not independent votes.

### QA-F — Security and adversarial testing

- MIME/extension/content mismatch, polyglot, truncated file, malformed container, oversized headers and metadata bombs.
- Decompression bombs, extreme aspect ratios, large pixel count, animated images and unsupported formats.
- Path traversal, symlink substitution/race, temp-file collision, file permission and unauthorized object ID probing.
- Cross-owner/cross-token/cross-session access; CSRF, wrong origin, expired/revoked session, stale cookie and direct API bypass.
- ZIP/PDF/JSON malformed export, huge text, HTML/script payload, invalid Unicode, ZIP path traversal and oversized renderer input.
- Model checkpoint/manifest/adapter hash mismatch, corrupt safetensors, native child crash, timeout, malformed/oversized JSON, NaN/Inf and process leak.
- Request flooding, upload concurrency, queue exhaustion, memory/CPU/disk exhaustion and cleanup under pressure.
- Verify logs contain no tokens, image paths, embedded metadata, private notes or image content.

Subprocess timeout is not a complete OS sandbox; sandbox tests must validate the actual OS controls implemented.

### QA-G — Performance and capacity

Measure with fixed hardware, runtime versions, input cohorts and concurrency:
- Upload throughput and peak request memory.
- Decode/preview latency and peak RSS.
- Per-forensic-stage runtime and CPU/RSS.
- CF/FVT cold start, warm inference and memory.
- Queue wait and completion under mixed analysis/report/benchmark loads.
- DB transaction latency, WAL growth, cleanup duration and disk footprint.
- PDF/JSON/ZIP render time and memory.
- Report median/p90/p95 and confidence intervals; do not publish capacity claims from three timings.
- Include model disabled/enabled and optional dependency combinations.

### QA-H — Data integrity and replay

- Original and preview hashes; preview is not a substitute for original.
- Refcount consistency and duplicate lifecycle.
- Retention grants across cases/datasets/temporary workspace.
- DB foreign-key check, migration ledger, backup restore and WAL checkpoint.
- Immutable analysis config hash; immutable report snapshot hash.
- Benchmark spec/code/manifest/model hashes and row-level prediction replay.
- Historical report and verdict policy reproducibility.

### QA-I — Independent acceptance

A reviewer who did not implement the package must inspect:
- Diff against approved plan.
- Tests and raw receipts.
- Before/after hashes and schema state.
- Negative tests and failure paths.
- Known limitations and any skipped checks.
- Documentation claims versus verified behavior.

## 4. Mandatory scenario corpus and expected behavior

| Scenario | Expected behavior |
|---|---|
| Ordinary camera JPEG | Intake/custody succeeds; no camera-authenticity claim without verified provenance |
| Recompressed camera JPEG | Custody records current uploaded bytes; compression findings remain contextual |
| Generated PNG/JPEG | Analyze available checks; detector response remains scoped, not calibrated probability |
| Camera image with editable AI metadata | Report editable declaration as unverified; no automatic verified-origin claim |
| Valid signed provenance | Verify signature/asset binding and signer trust separately; claim limited to signed assertion |
| Invalid/untrusted signed provenance | Explicit invalid/untrusted state; never treat as trusted capture/generation |
| Conflicting evidence | Preserve conflict and uncertainty; no forced binary result |
| Corrupt image | Reject at intake with bounded typed error; no worker job |
| Unsupported image | Explicit unsupported format/state; no silent conversion to supported semantics |
| Large image | Reject/limit before unbounded allocation; original bytes remain unchanged |
| Missing model | Detector stage BLOCKED/UNSUPPORTED according to contract; other stages proceed |
| Model timeout | Detector stage ERROR with stable reason; child cleaned/restarted; other findings preserved |
| Model crash | Same as timeout; no stale response accepted |
| Worker termination | Eligible work reclaimed; stale lease fenced; completed stages preserved |
| Interrupted analysis | Resume/retry within attempt policy; final state explicit |
| Expired session | Private requests denied; private browser state cleared |
| Revoked authorization | Direct API and browser access denied immediately |
| Deleted evidence | Grants revoked; linked artifacts follow documented deletion semantics |
| Historical report | Old identity, schema and policy render unchanged |
| Failed report rendering | Report state ERROR/retryable as defined; snapshot remains immutable |
| Interrupted benchmark | Resume without duplicate/missing rows; metrics replay from frozen rows |
| Duplicate upload | Idempotent response for same key/payload; conflict for same key/different payload; refcounts correct |

## 5. Test execution and release gates

### Local baseline commands

Run from repository root as prescribed in `AGENTS.md`:

```bash
python -m pytest -q
python -m ruff check services scripts
python -m scripts.export_openapi
```

From `apps/web`:

```bash
npm run contracts
npm run typecheck
npm run build
npm run test:e2e
```

Use the documented unique `.data/pytest-<unique>` basetemp workaround only if host temp ACLs require it. Run model-enabled tests only in the exact qualified ML environment with matching assets and qualification receipts.

### Release gates

- **Gate 0:** exact baseline commit, clean working tree, reproducible commands and environment.
- **Gate 1:** evidence custody/security and migration tests pass.
- **Gate 2:** worker recovery/fencing and API contracts pass.
- **Gate 3:** scientific qualification state is explicit; no unsupported model claims.
- **Gate 4:** CF/FVT-639 migration compatibility and hash/parity checks pass.
- **Gate 5:** interpretation/verdict/report historical fixtures pass.
- **Gate 6:** private workspace and benchmark isolation/replay pass.
- **Gate 7:** security/adversarial/backup and operational gates approved.
- **Gate 8:** full browser E2E, export verification, performance baseline and independent acceptance.

A gate is failed if a required test is skipped without an approved alternative. Any P0/P1 issue blocks release. Public deployment remains separately blocked until hosted identity, quotas, OS-level isolation, backup lifecycle, proxy/HTTPS/CSP and deployment threat model are qualified.
