# OriginScope V2 — Source-Grounded Traceability, API Contracts and Unresolved Gaps

**Verification date:** 2026-12-19  
**Repository:** `rana-m-ahmed/OriginScope`  
**Main SHA:** `898cb938131f0d2e7d7d8ebb387ecc45a894da17`  
**Canonical PR:** #2  
**Planning branch:** `planning/originscope-v2-integrated-experience`  
**Planning HEAD at start of this consolidation:** `e8fdd1b15d5caeff09b437a1da25a0f3892b1229`  
**Scope:** source inspection and planning only; no application source or tests modified.

## 1. Verified repository and PR state

- Repository default branch is `main`; current observed SHA is `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.
- PR #2 is open, draft, unmerged and based on main. Its head branch is `planning/originscope-v2-integrated-experience`.
- PR #2 is 44 commits ahead and 0 behind main at the time of the check. It contains 20 planning documents and no application source changes.
- PR #1 is also open, draft and unmerged; it remains the predecessor and must not be closed or merged by this task.
- No PR #2 review submissions or inline review comments were returned at the time of the check.
- GitHub confirms push permission and the canonical branch exists.
- Local implementation branch, HEAD, working-tree cleanliness, staged/unstaged/untracked files, stashes, worktrees and local checkpoint are **UNVERIFIED**. The current execution container contains uploaded prompt files only; no OriginScope checkout is mounted. GitHub branch cleanliness is not evidence of local cleanliness.

## 2. Current CI evidence — exact failure diagnosis

### Current PR-head run

- Workflow: `.github/workflows/ci.yaml`, workflow name `foundation`.
- Current PR-head run at the time of the audit: **run 88**, run ID `50480242946`, head `e8fdd1b15d5caeff09b437a1da25a0f3892b1229`.
- Run 88 completed with **failure**.
- The corresponding push run 87, ID `50480238268`, also failed at the same final browser-test stage.

### What passed

Run 88 logs show:
- Python test suite: **268 passed, 26 skipped**, one warning.
- Ruff: all checks passed.
- OpenAPI export: passed.
- npm install, contract generation, TypeScript typecheck and production build: passed.
- Generated contract diff check: passed.
- Playwright Chromium installation: passed.

### What failed

- Playwright ran **52 tests** using one worker.
- **48 passed; 4 failed.**
- All four failures are the same test in `apps/web/tests/workspace.spec.ts`, at the benchmark branch around line 232–235, across viewport projects 360px, 768px, 1024px and 1440px.
- The assertion expects the text: `A locally qualified official checkpoint is required.`
- The workflow file does not set `EXPECT_CF224=1`, so the test enters its unqualified-checkpoint branch.
- Current `services/api/app/benchmarks.py` returns HTTP 409 with code `MODEL_NOT_QUALIFIED` and detail: `A locally qualified checkpoint is required for the selected model.`
- Current `apps/web/components/benchmark-manager.tsx` catches the request failure and passes it through `message(e)` from `workspace-utils.ts`; that helper surfaces the error object's message.
- The expected phrase containing “official” is not present in the current benchmark component or backend error detail. The test's copy expectation is stale relative to the current API/UI error contract.

**Diagnosis:** SOURCE-CONFIRMED mismatch between the Playwright expected copy and current backend/UI error message. This is not evidence of a general backend, build, typecheck or responsive layout failure. It is also not permission to delete or weaken the assertion.

### Required implementation correction

W0/W6 must decide the canonical product-facing copy and align the API/UI/test contract:
1. Preserve the unqualified model's HTTP 409 / `MODEL_NOT_QUALIFIED` behavior.
2. Either update the test to assert the actual canonical API/UI message or deliberately standardize the server/UI message and test that exact contract.
3. Assert that the error is visibly announced in the Benchmark Lab and that the benchmark is not queued.
4. Rerun all four viewport variants and the complete 52-test suite.
5. Do not set `EXPECT_CF224=1` unless the CI runner actually has the exact locally qualified checkpoint, processor and parity receipt.

CI/release status remains **NOT READY** until this correction passes in a new commit-linked workflow run.

## 3. Source map

### Frontend

- Public route: `apps/web/app/page.tsx`.
- Current design tokens: `apps/web/app/theme.css`.
- Global stylesheet: `apps/web/app/styles.css`.
- Landing: `image-study.tsx`, `evidence-perspectives.tsx`, `hero-artwork.tsx`, `optical-scene.ts`, `landing-motion.tsx`.
- Inspection: `workbench.tsx`, `inspection-session.tsx`, `analysis-view.tsx`, `evidence-channels.tsx`.
- Private workspace: `private-workspace.tsx`, `workspace-session.tsx`, `case-manager.tsx`, `case-analysis.tsx`, `case-image-controls.tsx`, `save-to-case.tsx`.
- Report: `report-viewer.tsx`, `report-brief.tsx`, `report-charts.tsx`.
- Benchmark: `benchmark-manager.tsx`, `workspace-utils.ts`.
- Typed API client: `apps/web/components/api.ts`; generated schema: `packages/contracts/schema.d.ts`.

### Backend and worker

- Canonical Pydantic contracts: `services/api/app/contracts.py`.
- Workspace contracts: `workspace_contracts.py`.
- Session lifecycle: `sessions.py`.
- Evidence capabilities and storage: `evidence.py`.
- Case routes: `case_routes.py`; case lifecycle: `cases.py`; owner authentication: `owners.py`.
- Analysis: `analysis.py`; interpretation review: `interpretation.py`; verdict: `verdict.py`.
- Report creation/read: `reports.py`; immutable projection: `report_document.py`.
- PDF dispatch and renderer: `services/worker/reporting/visual_report.py`, `brief.py`.
- Report themes: `packages/report-theme/tokens-v4.json`, `tokens-v5.json`.

## 4. Verified API and domain traceability

| User task | API operation | Contract / semantics |
|---|---|---|
| Create owner session | POST /v1/session | Owner workspace; HttpOnly session cookie, CSRF |
| Create temporary session | POST /v1/session/temporary | Temporary owner/workspace; maximum 24-hour lifetime |
| Read/lock/end session | GET/DELETE /v1/session | Session lifecycle; ending temporary workspace cleans temporary owner context |
| Upload evidence | POST /v1/evidence | UploadReceipt includes evidence ID, digest and per-evidence access token |
| Read/delete evidence | GET/DELETE /v1/evidence/{evidence_id} | Capability or owner-grant scoped |
| Preview/content | GET /v1/evidence/{evidence_id}/preview or /content | Sanitized preview is distinct from original bytes |
| Start analysis | POST /v1/analyses | One evidence ID and Quick/Deep mode |
| Read/cancel/export analysis | GET /v1/analyses/{analysis_id}; POST /cancel; GET /export | Per-evidence analysis capability and terminal status |
| Read model availability | GET /v1/models | ModelCard status is availability/qualification state, not scientific validity |
| Create case | POST /v1/cases | Owner scoped; Idempotency-Key supported |
| Attach evidence | POST /v1/cases/{case_id}/evidence | CaseAttachment: evidence_id, optional SecretStr access_token, retain_days 1–30 |
| Read case histories | GET /v1/cases/{case_id}/analyses, /reports, /events | Analyses appear through evidence ID join; no case-wide multi-image analysis |
| Add/revise notes | POST /notes; POST /notes/{note_id}/revisions; GET /history | Human-authored immutable revisions |
| Create report | POST /v1/reports | Selected terminal analysis; optional case_id and include_case_notes |
| Read report | GET /v1/reports/{report_id}/document | READY-only scoped immutable ReaderDocument |
| Download artifact | GET /v1/reports/{report_id}/{kind} | READY gating and digest verification |

## 5. Temporary-to-case behavior — source-confirmed facts and unverified product path

### Confirmed

- `CaseAttachment` allows an optional SecretStr access_token and requires retain_days between 1 and 30.
- Initial attachment can use the original evidence capability; the case route authenticates the destination owner.
- The attachment function uses the capability to authorize evidence, writes the case_evidence grant, recalculates retention and records an EVIDENCE_ATTACHED event.
- For a temporary destination owner, requested retention is capped by the temporary workspace expiry.
- Temporary workspaces have a maximum 24-hour lifetime; cleanup expires temporary evidence and deletes the temporary owner context.
- Case analysis history joins `analyses` to `case_evidence` using evidence_id. The existing analysis is therefore discoverable after attaching the same evidence ID.
- Case report creation verifies that the selected analysis's evidence is attached to the selected case and requires owner authorization.

### Critical attachment retry limitation

The current `POST /cases/{case_id}/evidence` route has no Idempotency-Key dependency. `cases.attach` uses an upsert, but each repeat recalculates `retain_until` and emits another case event. A blind retry after timeout can extend retention and duplicate history events.

Required UX: after an uncertain response, GET the case and reconcile evidence ID and retain_until before retry. Any exactly-once/idempotency API change is PROPOSED and requires a separately reviewed contract/test.

### Temporary-to-persistent transfer is not yet test-confirmed

The API can authorize attachment to a destination owner's case using the original per-evidence capability, and the destination persistent owner's retention is calculated separately from the temporary workspace expiry. However, there is no retrieved end-to-end test proving that the evidence remains readable after temporary-owner cleanup when attached to a different persistent owner.

Before promising “move to private workspace”, test the complete flow through temporary cleanup and verify the persistent grant still works. If that cannot be proven, ask the user to re-upload into the persistent workspace. Never claim transfer success based solely on an attachment response.

## 6. Report source confirmation and version target

Current main source creates:
- snapshot schema `report-v13`;
- reader policy `investigation-reader-v9`;
- report-v10 already exists and maps to `fieldbook`;
- report-v11/v12/v13 map to `brief`;
- ReaderDocument policy literal currently permits v1–v9 only.

The next additive target is:
- snapshot schema `report-v14`;
- reader policy `investigation-reader-v10`;
- existing `brief` presentation;
- new frozen theme `packages/report-theme/tokens-v6.json`.

Adapt existing `ReportBrief` HTML and `services/worker/reporting/brief.py` PDF renderers. Extend `contracts.py`, `report_document.py`, `reports.py`, `visual_report.py`, HTML/PDF theme dispatch and regression fixtures together. Do not introduce a parallel report renderer.

## 7. Confirmed HTML/PDF theme mismatch

- HTML `report-viewer.tsx` selects `briefTheme` from `tokens-v4.json` for the `brief` presentation except reader policies v6–v8, which use `currentTheme` from `tokens-v5.json`. Reader-v9 therefore uses HTML tokens-v4.
- PDF `brief.py` maps reader-v6 through reader-v9 to `tokens-v5.json`.
- The v4 and v5 token values differ in ink, muted, accent, line, masthead, mark and status surfaces.

This is a source-confirmed reader-v9 HTML/PDF theme mismatch. Do not silently change historical reader-v9 output as part of v10. For v10, both renderers must resolve the same tokens-v6 semantic values; add an automated parity test and visual golden inspection.

## 8. Scientific evidence-position gap

Current `InterpretationPanel` has finding IDs, observation, weight, scope, origin_relevance, meaning, alternative_view, example, next_step and references. It does not have an explicit relation to the primary verdict. Current `ReaderEvidence` has status and tone but no position. Current `Claim` is free text plus finding IDs, not a stable claim key.

Therefore the report-v14/reader-v10 proposal requires a typed, versioned server-side relation to the primary assessment/verdict, copied into the immutable ReaderEvidence projection. Missing/legacy relation defaults to CONTEXTUAL. SUPPORTS/CONTRADICTS/QUALIFIES must be explicit and validated; no score/color/method-name inference. The exact proposed relation contract and section mapping are in document 03.

## 9. Confirmed non-capabilities and don't-promise list

- No batch multi-image analysis request.
- No cross-image forensic comparison endpoint.
- No owner-wide report-list endpoint.
- No proven durable resume of a temporary per-image capability after reload.
- No validated “typical AI vs typical camera” reference corpus established by this audit.
- No verified runtime performance or actual responsive screenshot measurements from this planning environment.
- No local implementation branch/worktree receipt available in this execution environment.
- No current CI green receipt for PR #2.

## 10. W0 execution checklist

- [ ] Inspect local implementation branch, exact HEAD, dirty/staged/unstaged/untracked files, stashes and worktrees.
- [ ] Preserve all user changes; establish a recoverable checkpoint.
- [ ] Compare local execution branch with current main and PR #2.
- [ ] Inspect actual implementation checkpoint and test receipts.
- [ ] Verify runtime versions, lockfiles, migrations, model manifests and environment configuration without exposing secrets.
- [ ] Reproduce the Playwright assertion mismatch; align canonical message/test behavior without weakening the negative path.
- [ ] Test temporary-to-persistent transfer through temporary cleanup or use re-upload fallback.
- [ ] Add attachment timeout reconciliation tests and decide whether API idempotency is needed.
- [ ] Freeze explicit evidence-position semantics and backward-compatible defaults.
- [ ] Implement v14/reader-v10/tokens-v6 only after the contract and report fixture plan is approved.
- [ ] Create and review the visual prototype at 1440/390/320/reduced-motion before full landing motion implementation.
- [ ] Publish exact commit-linked test and visual receipts.

## 11. Evidence and decision register

| Finding | Source evidence | User impact | Decision | Workstream | Acceptance evidence |
|---|---|---|---|---|---|
| Temporary case retention is capped at temporary expiry | `sessions.py`, `cases.py`, `workspace_contracts.py` | User may believe temporary case is durable | Explicit temporary/persistent destination and expiry copy | W2 | Temporary expiry integration test |
| Attachment retry is not exactly-once | `case_routes.py`, `cases.py` | Retry can extend retention and create repeated events | GET/reconcile before retry; propose idempotency separately | W2/W1 | Timeout/retry test |
| No explicit evidence relation | `contracts.py`, `interpretation.py`, `report_document.py` | Arbitrary or misleading report placement | Typed relation policy; legacy default CONTEXTUAL | W1/W3 | Exhaustive mapping fixtures |
| v9 HTML/PDF themes differ | `report-viewer.tsx`, `brief.py`, tokens-v4/v5 | Same report can look different across formats | v10 tokens-v6 parity | W3 | Token equality + visual golden |
| CI message assertion is stale | `ci.yaml`, `workspace.spec.ts`, `benchmark-manager.tsx`, `workspace-utils.ts`, `benchmarks.py` | Current PR cannot pass full browser suite | Align API/UI/test copy contract | W0/W6 | All 52 Playwright tests pass |
| Local work cannot be inspected here | Execution container has no repo checkout | Risk of overwriting user changes | W0 hard stop | W0 | Local status/checkpoint receipt |
| Visual prototype absent | PR #2 contains planning docs only | Design remains conceptual | High-fidelity review gate | W5 | Desktop/mobile/reduced-motion board |

## 12. Readiness distinction

- Planning-package readiness: conditionally ready after consolidation; critical findings have explicit owners and acceptance evidence.
- Application implementation readiness: conditional on W0 local preservation and source revalidation.
- CI/release readiness: not ready; run 88 failed.
- Visual validation: not established until the prototype and actual runtime review are complete.
