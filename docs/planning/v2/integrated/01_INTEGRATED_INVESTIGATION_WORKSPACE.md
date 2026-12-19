# Integrated Investigation Workspace Specification

**Baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17` (2026-12-19).  
**Scope:** UX and integration of existing capabilities. This document does not authorize new persistence or APIs.

## 1. Mental model

Use these nouns consistently. The first column is the user-facing concept; the second is the verified/expected backend mapping that must be rechecked at W0.

| UX concept | Existing domain mapping | UX rule |
|---|---|---|
| Workspace session | private workspace/session APIs and HttpOnly session | Access context, not a case |
| Case | case resources in cases/case_routes | Durable organizing record |
| Image/evidence item | evidence resource + scoped capability | Original asset identity; do not imply editable original |
| Analysis run | analysis resource | One examination of one evidence item |
| Revision | another analysis run or revision semantics if present | Never overwrite old analysis |
| Finding | finding in analysis contract | Automated method output, traceable |
| Method result | stage + finding payload | Completion status remains explicit |
| Reviewer note | case note/revision history | Human annotation, unverified |
| Report | immutable report resource/document snapshot | Represents a specific analysis snapshot |
| Export | verified PDF/JSON/receipt/bundle artifact | Report artifact with digest and expiry |
| Retention/deletion | existing retention/expiry/revoke APIs | Visible state and consequence |

**Important:** a case may contain multiple evidence items only to the extent existing API contracts permit. Do not invent a case-level “investigation” aggregate. One image may have multiple analyses only if the existing APIs/history confirm it. W0 must inspect exact schemas and sample API responses.

## 2. Navigation and persistent context

Global navigation remains Inspect / Cases / Benchmark Lab / Guide. Inside an active case, use breadcrumbs:
`Cases / [Human case name] / [Image label] / [Analysis revision]`.

Persistent investigation header:
- Case name and case status; or “Temporary inspection”.
- Image display name and stable non-secret identifier in technical details.
- Current analysis status and Quick/Deep scope.
- Save/return action when available.
- Report availability only when READY.
- Retention/expiry notice when relevant.

Do not display UUIDs as primary labels. Provide copyable technical identifiers in a disclosure.

Route changes preserve in-memory capabilities only through the existing inspection/session providers. Do not copy credentials into URL state or browser storage. On lock/expiry, clear protected previews and report content. On reload, explain what can be recovered and what temporary inspection access was lost.

## 3. Core journey

### A. Start
- Landing CTA routes to Inspect.
- Inspect accepts one image at a time if that is the current API constraint.
- Explain accepted formats, size limit, privacy and temporary access before upload.
- Validate client-side for usability and server-side for authority.
- Show preview, dimensions and file details after successful local decode.
- Make “Quick Check” the clear default; explain Deep scope without implying greater certainty.

### B. Examine
- Show queued/running progress using real backend stage state, not a simulated percent.
- Provide cancellation only if the current API supports it.
- Polling errors offer retry/reconnect without duplicate analysis; preserve idempotency key behavior.
- Partial completion is a valid state with a visible coverage ledger.
- Failed stage, unsupported stage, cancelled stage, unavailable stage and completed stage are distinct.

### C. Understand
Assessment appears first in plain language with:
- Result label and exact qualification.
- What it means.
- What it does not establish.
- Scope/mode.
- Most relevant completed observations.
- Any contradictory or qualifying evidence.
- Uncertainty and next step.

Do not show a giant score or “authenticity meter”. A detector score is a model response, not probability.

### D. Explore evidence
Evidence ledger groups by user question/method family, but each row preserves method identity and completion status. Selecting a row opens a detail panel:
1. What the method did.
2. What it observed (actual values and units).
3. What the observation may mean.
4. Alternative explanation.
5. What it cannot establish.
6. Completion/status.
7. Finding and reference identifiers.
8. Reviewer notes, visually distinct and labelled unverified.

### E. Preserve
“Save to case” uses existing case APIs and is offered only when a valid workspace session and API capability exist. If the workflow saves the image, make clear whether the original evidence is linked or a new upload is created; never imply a link unless confirmed. Save confirmation includes case name and the preserved item. Unsaved temporary inspection warns before navigation/close as current behavior requires.

### F. Report
Report creation is offered only when the backend says the analysis is terminal and the report can become READY under existing rules. Report state progression is explicit. Reader opens within the case context where available; standalone report access remains capability-scoped.

### G. Resume
Case detail lists available image/evidence items, analyses/revisions, notes and reports based on real API data. Reopen only when access grant/session allows it. Historical reports remain bound to their original immutable snapshot.

## 4. Workspace layout

### Selected concept: adaptive split workspace

**Desktop (>=1280):**
- 64–72px global header.
- 240–280px case/evidence navigation rail (collapsible).
- Flexible central image/finding canvas.
- 320–360px contextual inspector (collapsible).
- No nested scroll traps; one primary document scroll plus intentional panel scroll.

**Tablet (768–1279):**
- Case navigation becomes a drawer.
- Main content remains dominant.
- Inspector becomes a tabbed side sheet or below-canvas section.
- No forced simultaneous three-panel view.

**Mobile (<768):**
- One column.
- Compact case/image/status context strip.
- Sections: Result → Image → Evidence → Notes → History/Reports.
- Actions available in a bottom action bar only when it does not cover content or keyboard.
- Every drag interaction has buttons/keyboard alternatives.

The split view is an interaction model, not a requirement to show every panel simultaneously. User-controlled collapse state may be local presentation state; it must not pretend to be persisted investigation data.

## 5. Case library and detail

Library uses compact rows or a varied editorial list, not repeated dashboard cards. Each row may show only supported fields: human case name, last-updated timestamp, image/evidence count if returned by API, latest activity if returned, retention state and accessible open action. Search/filter is not promised unless backed by server or complete local collection semantics.

Case detail uses a continuous overview with grouped sections:
- Context and case name.
- Evidence items.
- Analyses grouped under the relevant item.
- Reviewer notes and revision history.
- Reports/exports.
- Retention, lock and deletion.

Use in-page anchors or a compact secondary index rather than a dense tab bar. Keep destructive retention actions in a clearly separated management area with confirmation and consequences.

## 6. State matrix

| State | Visible message | Allowed action |
|---|---|---|
| Empty | No image/case yet; explain next step | Add image/create case |
| Validating | Checking format and size | Cancel/replace |
| Queued | Waiting for examination worker | Leave/revisit if state recoverable |
| Running | Examination in progress; real stage names | Cancel only if supported |
| Completed | All requested checks reached terminal completion | Review/report |
| Partial | Some checks completed; coverage summary | Review completed findings |
| Unsupported | This method is not available in this environment | Continue with other checks |
| Failed | This check failed; no negative inference | Retry only if supported |
| Cancelled | Examination stopped | Restart if supported |
| Expired | Access expired; explain data retention separately | Re-authorize/reopen if supported |
| Locked | Workspace locked | Unlock |
| Deleting | Removal in progress or pending | Wait; prevent duplicate destructive action |
| Permission denied | Access unavailable | Return to authorized context |

Never use a green “complete” indicator for an analysis that is only partially complete.

## 7. Context and recovery rules

- Browser Back returns to the prior meaningful screen without creating duplicate uploads/analyses.
- Breadcrumbs preserve case and image context.
- Internal route transitions do not clear in-memory inspection tokens while their provider remains mounted.
- Reload behavior is explicitly different from in-memory navigation; do not promise recovery of ephemeral credentials.
- Unsaved notes use dirty-state warnings and recoverable drafts only if safe local handling is approved; no secret-bearing state in browser storage.
- Expiry clears sensitive image/report content from the UI.
- Errors preserve non-sensitive form state and provide a retry path.
- Deletion confirmation names the affected case/evidence/report and states the actual cascade behavior from API contract.

## 8. API traceability gate

At W0, create a route → component → API → schema map from:
`apps/web/components/api.ts`, `packages/contracts/openapi.json`, `services/api/app/contracts.py`, `workspace_contracts.py`, `cases.py`, `case_routes.py`, `analysis.py`, `reports.py`, `report_document.py`.

No new endpoint is presumed. For every button, record the exact API operation or classify it as navigation/presentation-only. If an operation is not present, hide the action or raise a separately approved backend requirement.

## 9. Acceptance criteria

- A first-time user can start Quick Check without understanding internal IDs.
- An investigator can navigate between a case, evidence item, analysis and report without losing context or credentials.
- The UI differentiates temporary inspection from durable case work.
- Partial/failed/unsupported states never appear as negative evidence.
- Reviewer notes are unmistakably human annotations.
- A report always identifies its analysis snapshot.
- Mobile users can complete the journey without horizontal scrolling.
- All actions have keyboard equivalents and visible focus.
- Lock/expiry clears private rendered content.
- Every displayed field and action maps to a real API response or is explicitly marked as future work.



---

## Second-pass contract-grounded workflow corrections — 2026-12-19

### Verified domain limits

The generated OpenAPI contract and source confirm these boundaries:

- `POST /v1/evidence` uploads one image and returns an `UploadReceipt` with a per-evidence access token and expiry.
- `POST /v1/analyses` accepts one `evidence_id` and `mode: quick | deep`. It is one analysis per evidence item, not a batch of case images.
- `GET /v1/analyses/{analysis_id}` returns run status, stages, findings and assessment. `POST /v1/analyses/{analysis_id}/cancel` is available.
- `POST /v1/cases/{case_id}/evidence` attaches an uploaded or owner-authorized evidence item to a case with an explicit retention duration. A case supports at most 100 attachments in current local mode.
- Current case limits: up to 100 cases per owner; up to 100 case attachments; up to 100 distinct notes; up to 100 immutable revisions per note. The case list returns at most 100 rows; analysis and report histories return at most 100 each; events return at most 500.
- `GET /v1/cases/{case_id}/analyses` and `GET /v1/cases/{case_id}/reports` are case-scoped history endpoints. There is no owner-wide report-list endpoint.
- Case notes have immutable revisions and optimistic concurrency via `expected_revision`; case update uses `expected_version`.
- The UI currently limits case retention controls to 30 days in a persistent owner session and one day in a temporary workspace. Actual temporary-workspace expiry may shorten this further. Display the server-returned effective expiry, not only a client-side default.

### Journey A — Quick inspection (existing contract)

1. `/` → `/analyze`.
2. Select exactly one JPEG, PNG or still WebP image, up to 20 MiB; the intake text also discloses a 30-megapixel limit.
3. Select Quick Check or Deep inspection; explain that Deep has a current 8-megapixel cap and does not guarantee more certainty.
4. Upload via `POST /v1/evidence` using the in-memory capability and idempotency key.
5. Start via `POST /v1/analyses`; show actual QUEUED/RUNNING and per-stage statuses. Never invent percentage completion.
6. Poll `GET /v1/analyses/{analysis_id}`; offer supported cancellation and retry-connection behavior.
7. Review assessment, evidence channels, coverage, findings and limitations.
8. Optionally create a report via `POST /v1/reports`; expose reader only when READY.
9. Offer Save to Case as a separate, explicit owner/workspace operation. Do not imply that temporary upload is already durable.

### Journey B — Deep case investigation (existing contract)

1. Enter or unlock the private workspace/session.
2. Create/open a case using `POST/GET /v1/cases`.
3. Upload each image separately through `POST /v1/evidence`.
4. Attach each successful receipt through `POST /v1/cases/{case_id}/evidence`, specifying explicit `retain_days`. The owner authorization path is distinct from a temporary per-image token.
5. Start one analysis for each evidence item. Present a case-level collection of independent analysis runs; never label them a single multi-image inference.
6. Use case detail to compare item histories, notes and report records. Do not imply cross-image automated comparison unless a real method/API is added and approved.
7. Add reviewer notes through `POST /v1/cases/{case_id}/notes`; revisions through `POST /v1/cases/{case_id}/notes/{note_id}/revisions`; history through the corresponding `/history` endpoint.
8. Generate a report from a specific analysis and optional case notes. State which image and analysis revision the report describes.

### Journey C — Return and recovery

- `GET /v1/session`, `POST /v1/session`, `POST /v1/session/temporary`, and `DELETE /v1/session` own workspace session lifecycle.
- A valid workspace session does not mean a temporary image capability can be reconstructed after reload. If an evidence token has been lost/expired, explain the boundary and use the owner-authorized case path where the API permits it.
- Case list, selected case and current case section may be navigational state; bearer/owner/evidence/report capabilities remain memory-only.
- The current CaseManager uses local selected-case state and case section controls; route continuity should improve orientation without moving credentials into URL/storage.
- On lock/expiry, clear image preview, report document, cached sensitive content and capabilities. Preserve only safe navigational identifiers and explanatory state.

### Exact API operation map

| Task | Method + path | Contract/authority |
|---|---|---|
| Session status | GET `/v1/session` | SessionInfo |
| Create owner session | POST `/v1/session` | owner/session auth |
| Temporary session | POST `/v1/session/temporary` | bounded temporary session |
| Upload evidence | POST `/v1/evidence` | UploadReceipt; per-image capability |
| Evidence details/preview/content | GET `/v1/evidence/{evidence_id}`, `/preview`, `/content` | evidence capability |
| Delete temporary evidence | DELETE `/v1/evidence/{evidence_id}` | evidence capability |
| Start analysis | POST `/v1/analyses` | AnalysisRequest |
| Read/cancel/export analysis | GET `/v1/analyses/{analysis_id}`; POST `/cancel`; GET `/export` | analysis capability |
| Models availability | GET `/v1/models` | ModelCard; not a promise of qualification |
| Create/read report | POST `/v1/reports`; GET `/v1/reports/{report_id}` | ReportInfo |
| Read report document | GET `/v1/reports/{report_id}/document` | READY-only scoped ReaderDocument |
| Download report artifact | GET `/v1/reports/{report_id}/{kind}` | verified artifact flow |
| Owner identity | GET `/v1/owner` | OwnerInfo |
| Case CRUD | POST/GET `/v1/cases`; GET/PATCH/DELETE `/v1/cases/{case_id}` | owner scoped |
| Case histories | GET `/analyses`, `/reports`, `/events` under case | owner scoped |
| Evidence attach/detach | POST/DELETE `/v1/cases/{case_id}/evidence...` | explicit retention |
| Notes/revisions | POST `/notes`, `/notes/{note_id}/revisions`, GET `/history` | immutable human revisions |

### Product interaction corrections

- In a case, show evidence items first, then their individual analysis revisions and reports. Keep the case as a collection and audit context, not a single mega-analysis.
- Use the server's evidence digest and dimensions as technical detail. A thumbnail is a sanitized preview and must not be described as the original-resolution image.
- Keep case retention, evidence expiry, workspace expiry and report-grant expiry as distinct concepts.
- Report creation requires an eligible analysis and its report status; a queued/running/error report is not READY.
- Do not show a “Save” success toast until the attachment endpoint returns success.
