# OriginScope V2 — Source-Grounded Traceability, API Contracts and Unresolved Gaps

**Verification date:** 2026-12-19  
**Repository:** `rana-m-ahmed/OriginScope`  
**Source branch:** `main` at `898cb938131f0d2e7d7d8ebb387ecc45a894da17`  
**Planning branch:** `planning/originscope-v2-integrated-experience`  
**Scope:** repository-grounded planning; no application source changes.

## 1. Repository and PR state

- Default branch: `main`, observed HEAD `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.
- Remote planning branches observed: `planning/originscope-v2-product-experience` at `c129cfa2a55de2029aa291e91958550de6b61033`; `planning/originscope-v2-integrated-experience` at `edefad4328b68186e76238e15801ad8b4ebff89d` before this enhancement pass.
- PR #1 is open and draft, head `planning/originscope-v2-product-experience`, base `main`.
- PR #2 is open and draft, head `planning/originscope-v2-integrated-experience`, base `main`.
- PR #2 contains the eight PR #1 commits followed by ten integrated-package commits; its file diff includes all eight original planning documents plus ten integrated documents. It is a true continuation and is the recommended canonical planning PR.
- Do not close or merge PR #1 or PR #2 without explicit authorization. PR #1 can be marked superseded in the PR discussion after human review, but is not automatically closed.
- Local branch/worktree/checkpoint state cannot be inferred from GitHub. No claim is made about local uncommitted files or Windows state.

## 2. CI evidence and blocker

The GitHub Actions run associated with the initial PR #2 planning commit (run 48, head `edefad4328b68186e76238e15801ad8b4ebff89d`) completed with failure. Job steps show:
- setup Python/Node: pass;
- `python -m pytest -q`: pass;
- `python -m ruff check services scripts`: pass;
- `python -m scripts.export_openapi`: pass;
- `npm ci && npm run contracts && npm run typecheck && npm run build`: pass;
- `git diff --exit-code packages/contracts`: pass;
- Playwright browser install: pass;
- **Run complete local pipeline: fail**.

The connector metadata did not expose the full log for the failing final step. Therefore the exact failure cause is **unknown**. Do not infer it is the historical benchmark assertion or declare CI green. W0 must retrieve the complete job log, identify the failing subcommand/assertion, and reproduce in a disposable worktree. The same main commit also had failing check runs, so the failure may predate this planning branch.

## 3. Source map

### Frontend
- Public route: `apps/web/app/page.tsx`.
- Current design tokens: `apps/web/app/theme.css`.
- Ordered global stylesheet: `apps/web/app/styles.css`.
- Landing: `apps/web/components/image-study.tsx`, `evidence-perspectives.tsx`, `hero-artwork.tsx`, `optical-scene.ts`, `landing-motion.tsx`.
- Inspection: `workbench.tsx`, `inspection-session.tsx`, `analysis-view.tsx`, `evidence-channels.tsx`, `verdict-card.tsx`.
- Private workspace: `private-workspace.tsx`, `workspace-session.tsx`, `case-manager.tsx`, `case-analysis.tsx`, `case-image-controls.tsx`, `save-to-case.tsx`.
- Report: `report-access.tsx`, `report-controls.tsx`, `report-viewer.tsx`, `report-viewer.css`, `report-charts.tsx`, `report-brief.tsx`.
- Typed client: `apps/web/components/api.ts`; generated schema: `packages/contracts/schema.d.ts`.

### Backend and worker
- Canonical Pydantic: `services/api/app/contracts.py`.
- Workspace contracts: `workspace_contracts.py`.
- Session/owner routes: inspect application router registration and owner modules; do not invent a `workspace_routes.py` path (that file was not present).
- Case routes and behavior: `case_routes.py`, `cases.py`, `owners.py`, evidence/retention modules.
- Analysis: `analysis.py`, `verdict.py`, `interpretation.py`, `source_types.py`, worker `pipeline.py`.
- Report projection: `report_document.py`; report API: `reports.py`.
- PDF: `services/worker/reporting/visual_report.py`, `editorial.py`, `reader.py`, `visuals.py`, `compact.py`, `render.py`.
- Generated OpenAPI: `packages/contracts/openapi.json`.

## 4. Verified API traceability

| User task | Operation | Request / response | Important semantics |
|---|---|---|---|
| Read/create/delete session | GET/POST/DELETE `/v1/session` | SessionInfo | session lifecycle, not evidence grant |
| Create temporary session | POST `/v1/session/temporary` | SessionInfo | bounded expiry |
| Upload one image | POST `/v1/evidence` | UploadReceipt | image/jpeg, image/png, image/webp; per-image capability |
| Read/delete evidence | GET/DELETE `/v1/evidence/{evidence_id}` | Evidence / 204 | scoped capability |
| Preview/content | GET `/v1/evidence/{evidence_id}/preview`, `/content` | preview/content | never expose arbitrary paths |
| Start analysis | POST `/v1/analyses` | AnalysisRequest → 202 | one evidence ID + quick/deep |
| Read/cancel/export analysis | GET `/v1/analyses/{analysis_id}`; POST `/cancel`; GET `/export` | Analysis / export | status + stages + findings; cancel is supported |
| Model registry | GET `/v1/models` | ModelCard[] | local asset status is not scientific qualification |
| Queue/read report | POST `/v1/reports`; GET `/v1/reports/{report_id}` | ReportInfo | report lifecycle QUEUED/RUNNING/READY/ERROR |
| Read report | GET `/v1/reports/{report_id}/document` | ReportReadView | scoped READY document; immutable snapshot |
| Download artifact | GET `/v1/reports/{report_id}/{kind}` | verified artifact | digest verification required |
| Owner identity | GET `/v1/owner` | OwnerInfo | owner scope |
| Cases | POST/GET `/v1/cases`; GET/PATCH/DELETE `/v1/cases/{case_id}` | CaseInfo/CaseSummary | owner scoped; up to 100 cases |
| Case analyses/reports/events | GET under `/v1/cases/{case_id}/...` | typed histories | histories belong to case; no global report index |
| Attach/detach evidence | POST/DELETE `/v1/cases/{case_id}/evidence...` | CaseInfo / 204 | explicit retain_days; up to 100 evidence items |
| Notes/revisions/history | POST `/notes`; POST `/notes/{note_id}/revisions`; GET `/history` | CaseNote[] | human-authored immutable revisions |

## 5. Data ownership and limits

- `Evidence`: evidence_id, SHA-256, size, media type, dimensions, created_at, expires_at, sanitized preview digest.
- `UploadReceipt`: Evidence + access_token. Never persist the token to browser storage or URL.
- `AnalysisRequest`: exactly one evidence_id and mode quick/deep.
- `Analysis`: analysis_id, evidence_id, original hash, config hash, created_at, run status, stages, findings, assessment.
- `Finding`: finding/channel/claim/method identity, method version, input hash, config hash, observation timestamp, summary, structured value, limitations.
- `Assessment`: claims and evidence review; review panels carry finding IDs, references, observation, weight, scope, origin relevance, meaning, alternative view and next step.
- `CaseInfo`: title/version, evidence items, current notes; notes have revisions; case events provide history.
- `ReportInfo`: report ID, analysis ID, version, status, snapshot SHA, PDF/JSON digests.
- `ReaderDocument`: versioned reader policy, title/explanation/tone/trust/next step, evidence, exhibits, checks, measurements, limitations, references, notes, deep_requested.
- Case list up to 100; case attachments up to 100; distinct notes up to 100; note revisions up to 100; case analysis/report histories up to 100; events up to 500.
- Normal workspace retention controls cap at 30 days; temporary workspace at one day, further bounded by workspace expiry. Effective server expiry is authoritative.

## 6. Required v10 contract change proposal

Current ReaderEvidence has no explicit support/contradiction stance. Add a typed `position` for v10 only (or a versioned equivalent) with SUPPORTS, CONTRADICTS, QUALIFIES, CONTEXTUAL. Keep stage status separate. Do not overload tone or status.

- Source: assessment review panels + finding semantics + deterministic policy.
- Validation: every evidence item references completed finding IDs and known reference IDs.
- If no safe classification is possible, use CONTEXTUAL; never force into a persuasive section.
- Failed/unsupported/unrequested checks are represented only by ReaderCheck/coverage.
- Human notes stay separate and labelled unverified.
- Pydantic source, OpenAPI, TS types, projection builder, schema validation, report renderer and tests must change together under one owner.

## 7. Confirmed non-capabilities / don't promise

- No batch multi-image analysis request.
- No cross-image forensic comparison endpoint.
- No owner-wide report-list endpoint.
- No durable resume of a temporary per-image capability after reload.
- No validated “typical AI vs typical camera” corpus established by this audit.
- No verified runtime performance measurement from this planning environment.
- No verified real-model inference during this pass.

## 8. W0 checklist

- [ ] Record current local branch, HEAD, tracked/untracked/dirty state and preserve it.
- [ ] Find and inspect the actual implementation checkpoint if it exists locally.
- [ ] Compare local execution branch with main and planning branches.
- [ ] Retrieve complete CI failure log and reproduce final pipeline failure.
- [ ] Run full backend, frontend and browser suites in disposable worktree.
- [ ] Capture actual runtime screenshots at six widths.
- [ ] Verify exact current report policy selected by create_report.
- [ ] Inspect all method payload schemas before visualizing them.
- [ ] Confirm session/capability expiry and lock recovery.
- [ ] Publish exact receipts; distinguish current results from historical reports.



## 9. Latest report-version source confirmation

A further source pass of `services/api/app/reports.py`, `report_document.py`, `contracts.py`, `visual_report.py`, `report-brief.tsx` and `brief.py` confirms:
- Current generated snapshot schema is `report-v13`.
- Current selected reader policy is `investigation-reader-v9`.
- `ReaderDocument.policy` currently allows v1–v9 only.
- The current presentation mapping already assigns report-v10 to `fieldbook` and report-v11/v12/v13 to `brief`.
- The current user-facing HTML brief is `ReportBrief`; the corresponding PDF is `services/worker/reporting/brief.py`.
- Current PDF theme registry maps reader-v5 to `tokens-v4.json` and reader-v6 through reader-v9 to `tokens-v5.json`.

Therefore the next additive implementation target is **snapshot schema `report-v14` + reader policy `investigation-reader-v10` + new frozen report theme `tokens-v6.json`**. Map report-v14 to the existing brief presentation. Extend the existing brief HTML/PDF renderers; do not introduce an unrelated report renderer. Keep report-v10's existing fieldbook mapping intact.



## 10. Additional confirmed HTML/PDF theme mismatch

For current `brief` presentation, `apps/web/components/report-viewer.tsx` selects imported `briefTheme` from `packages/report-theme/tokens-v4.json`. The PDF renderer `services/worker/reporting/brief.py` maps `investigation-reader-v9` to `tokens-v5.json`. The two token files differ in several visible colors. This is a source-confirmed current HTML/PDF visual parity issue, not merely an unverified suspicion.

For report-v14/reader-v10, add `tokens-v6.json` and select the same exact semantic token values in both HTML and PDF. Add an automated theme-parity test. Do not silently restyle v1–v9 snapshots; any v9 correction must be separately scoped and validated against historical golden screenshots/PDFs.
