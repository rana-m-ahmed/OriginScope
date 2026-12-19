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
