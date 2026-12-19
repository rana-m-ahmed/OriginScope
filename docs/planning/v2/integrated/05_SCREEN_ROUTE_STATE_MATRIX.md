# OriginScope V2 — Screen, Route, Component and State Matrix

**Verified route baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Purpose:** execution inventory; exact API mapping must be completed at W0 from OpenAPI and Pydantic contracts.

## 1. Route inventory

| Route | Screen | Main task | Context / components |
|---|---|---|---|
| `/` | Public landing | Understand product; start inspection | LandingMotion, ImageStudy, EvidencePerspectives, ContinuePanel |
| `/analyze` | Inspect | Upload one image, choose mode, start examination | Workbench, InspectionSession, preview, AnalysisView |
| `/workspace` | Cases/workspace | Unlock/create temporary workspace; list/open/manage cases | PrivateWorkspace, WorkspaceSession, CaseManager |
| `/benchmarks` | Benchmark Lab | Register dataset, preflight, run evaluation, interpret metrics | BenchmarkManager |
| `/guide` | Guide | Understand methods, result vocabulary, privacy and limits | Guide content |
| `/reports/[reportId]` | Scoped report reader | Read report and export verified artifacts | ReportAccess, ReportViewer, report controls |

No global Reports route. No separate persistent Investigation route until data model proves it necessary.

## 2. Screen state matrix

| Screen | Required states | Key action | Critical acceptance |
|---|---|---|---|
| Landing | default, image loading, no-WebGL, reduced motion | Inspect image | Product promise and CTA available immediately |
| Inspect intake | empty, selected, invalid, uploading, upload error | Upload | One-image constraint and limits clear |
| Mode choice | Quick selected, Deep selected, unavailable detector disclosure | Start | Scope explained; no certainty claim |
| Progress | queued, running, polling error, cancelled if supported | Review | Real stage state only |
| Assessment | completed, partial, failed, unsupported | Open finding/report/save | Qualification and coverage visible |
| Evidence explorer | selected, no payload, failed method, completed method | Open exhibit | Schema-backed visual and text alternative |
| Case library | locked, empty, populated, loading, error | Create/open case | Human-readable names; no fake counts |
| Case detail | evidence, analyses, notes, reports, expiry, deletion | Reopen item/report | Only actual API-backed sections/actions |
| Annotation | empty, editing, saved, revision history, error | Save note | Explicit human/unverified status |
| Report generation | not eligible, pending, READY, failed | Open report | READY gating |
| Report reader | loading, READY, expired, denied, export verifying/error | Download | Capability-safe; hash verified |
| Benchmark | empty, preflight blocked/warning, queued/running/completed/failed | Run/export | Metrics definitions and caveats |
| Guide | normal, anchor navigation | Read method | Plain language and technical expansion |

## 3. Responsive matrix

| Width | Layout |
|---:|---|
| 360 | Single column, no side-by-side inspector, full-width primary action |
| 390 | Same, slightly wider image/exhibit margins |
| 768 | Compact split view; panels become drawer/sections |
| 1024 | Main content plus one contextual panel; navigation collapsible |
| 1440 | Full adaptive split workspace |
| 1920 | Constrained reading width; no stretched text or oversized controls |

No horizontal overflow. Image canvas may pan/zoom inside its own labelled viewport but page itself must reflow.

## 4. Shared state vocabulary

Use exact backend state internally and a stable user-facing label mapping:
- QUEUED → Waiting to start
- RUNNING → Examining
- COMPLETED → Completed
- PARTIAL → Partially completed
- FAILED/ERROR → Check failed
- UNSUPPORTED → Not available
- CANCELLED → Cancelled
- EXPIRED → Access expired
- LOCKED → Workspace locked
- READY → Ready to read/download
- NOT_READY → Preparing / not ready
- UNKNOWN → Status unavailable; refresh or retry

Do not flatten stage status into overall analysis status. A terminal analysis may contain failed/unsupported stages. Never map absent values to 0.

## 5. Route/component/API traceability template

Complete this table at W0 and keep it authoritative:

| Route | Component | User action | API operation | Contract type | Capability | Failure state |
|---|---|---|---|---|---|---|
| /analyze | Workbench | Upload | Inspect exact evidence endpoint | UploadReceipt | temporary token in memory | invalid/expired |
| /analyze | Workbench | Start Quick/Deep | Inspect analysis create endpoint | Analysis | scoped token | rejected/idempotent |
| /workspace | CaseManager | list/create/open | Inspect case routes | Case contracts | workspace session | locked/denied |
| /workspace | CaseManager | note CRUD/revisions | Inspect note routes | Note contracts | workspace session | validation/conflict |
| /reports/[id] | ReportViewer | read/export | Inspect report READY endpoint | ReaderDocument/artifact | report grant | not ready/expired |
| /benchmarks | BenchmarkManager | preflight/run | Inspect benchmark routes | benchmark contracts | workspace session | blocked/failed |

The descriptions above are discovery pointers, not verified endpoint names. Replace with exact method/path/schema from generated OpenAPI and Pydantic source before implementation. No invented endpoint names.

## 6. Route transitions

- Landing → Inspect: CTA, no hidden intermediate splash.
- Inspect → Cases: only via explicit save/open case flow.
- Cases → selected evidence: preserve case context.
- Evidence → report: READY-gated.
- Report → case: only when a valid return context exists; standalone access remains possible.
- Guide → Inspect: link to relevant task, preserving no sensitive state.
- Benchmark Lab remains a separate technical workflow.

## 7. QA scenario inventory

At minimum cover: fresh visitor, temporary session, locked session, expired evidence, one image with Quick, one image with Deep, partial methods, detector unsupported, retry after network failure, save-to-case, multiple case items where supported, multiple analysis runs where supported, note revisions, READY report, report expired, PDF hash mismatch, deletion cascade, benchmark preflight blocked, keyboard-only and reduced-motion journeys.



---

## Second-pass contract and state ownership matrix — 2026-12-19

### Verified route-to-source inventory

| Route | Source screen | Existing state owner | Existing operations | Boundary |
|---|---|---|---|---|
| `/` | `apps/web/app/page.tsx` | server page + LandingMotion context | static content and local asset read/hash | public; no fake live inspection |
| `/analyze` | `workbench.tsx`, `inspection-session.tsx`, `analysis-view.tsx` | inspection provider + component state | upload, analysis start/status/cancel/export, report controls, save-to-case | one evidence item per analysis; capability in memory |
| `/workspace` | `private-workspace.tsx`, `workspace-session.tsx`, `case-manager.tsx` | workspace session + case manager/detail | owner/session, case CRUD, attachment, notes/revisions, histories | owner-scoped; retention explicit |
| `/reports/[reportId]` | `report-access.tsx`, `report-viewer.tsx` | report grant/session + reader state | report info/document/download | READY-only document, scoped grant |
| `/benchmarks` | `benchmark-manager.tsx` | benchmark manager/session | dataset preflight/run/history/export | specialist/development workflow |
| `/guide` | guide route/content | static route | anchors and internal links | public methodology explanation |

### State ownership rules

- **Server-owned:** case title/version, evidence retention, analysis status/stages/findings, report status/version/snapshot, case notes/revisions/events, model registry status.
- **Capability/session-owned:** owner session, temporary workspace token, evidence token, report grant, CSRF token. Keep in memory only; never URL/localStorage/sessionStorage.
- **Local presentation state:** open inspector, selected evidence row, current case subview, image zoom, drawer state, landing lens selection.
- **Derived:** stage coverage counts, report eligibility, result section grouping, evidence-position filters. Derive from server payload and versioned policy; do not store a second copy.

### State transition matrix additions

| From | Event | To | UX response |
|---|---|---|---|
| No image | Valid one-image selection | Local preview | Show actual dimensions/type/size; retain file locally |
| Local preview | Upload accepted | Temporary evidence | Show expiry and fingerprint receipt |
| Upload accepted | Analysis request accepted | QUEUED/RUNNING | State that upload and analysis are distinct operations |
| RUNNING | All stages terminal | COMPLETED/PARTIAL/FAILED/CANCELLED | Show each stage; overall status does not erase stage states |
| Temporary evidence | Save to case confirmed | Case-attached evidence | Show case title and effective retain-until timestamp |
| Case | New image attached | Case evidence list updated | Do not auto-run analysis unless user explicitly starts it |
| Analysis | New revision created | Separate analysis row | Preserve previous analysis and report links |
| Report queued/running | READY | Reader available | Fetch document and validate scoped access before render |
| Any capability | Expired/locked/revoked | Protected content cleared | Remove preview/document/grant; explain safe recovery |

### Missing or unverified screen states to add to test fixtures

- Session create/unlock rejected; session expiry during analysis; temporary workspace expires before requested retention duration.
- Upload accepted but analysis start fails; upload retry with same idempotency key; analysis poll network interruption and reconnect.
- Evidence uploaded but not attached to case; attachment fails after upload; retention rejected; attachment duplicate.
- Case updated by another request (409); note revision conflict (409); case delete while report grant remains; evidence detach while another retention grant exists.
- Report queued, running, error, READY, expired grant, missing image, bad digest and PDF/JSON checksum mismatch.
- Model registry unavailable, detector blocked externally, local asset qualified but model scientifically unqualified.
- Browser back, refresh and reload with in-memory capability lost; lock clears private content.

### Responsive and interaction additions

- 360/390: one-column, upload button full width, no sticky bar over keyboard, image can fit width and zoom through explicit controls.
- 768: one contextual panel at a time; case list opens as drawer or section.
- 1024: main task + collapsible inspector; avoid three narrow columns.
- 1440: adaptive split workspace with case/evidence rail, image/findings canvas and inspector.
- 1920: reading width constrained; no stretching of report prose or giant image.
- Drag/drop must have file-picker equivalent; panel resize must have collapse/open buttons; image region selection must have keyboard or coordinate-input alternative.



## Final consolidation — temporary/persistent save and attachment states

Add the following states to the route and test matrix. These are required because the current UI must distinguish a temporary case from a persistent private case.

| State | Trigger / source | Visible context | Allowed next action | Forbidden implication |
|---|---|---|---|---|
| TEMPORARY_INSPECTION | SessionInfo.kind = TEMPORARY | Temporary workspace expiry and selected evidence | Save temporarily, unlock persistent workspace, or end session | “Saved permanently” |
| PERSISTENT_OWNER_INSPECTION | SessionInfo.kind = OWNER | Owner workspace and evidence expiry | Attach to persistent case with explicit retain_days | Retention beyond server limit |
| SAVE_DESTINATION_REQUIRED | User selects Save to case without a destination | Explain temporary vs persistent case | Select/open destination | Silent destination choice |
| RETENTION_CONSENT | Before CaseAttachment POST | Exact selected days and effective expiry | Confirm or cancel | Consent inferred from previous upload |
| ATTACH_PENDING | POST attachment in flight | Evidence ID and destination case | Wait; prevent duplicate click | Success before server response |
| ATTACH_OUTCOME_UNKNOWN | Network timeout / dropped response | “Checking whether this was saved” | GET case and reconcile | Blind automatic POST retry |
| ATTACHED_VERIFIED | GET case confirms evidence ID and grant | Case, evidence, retention expiry | Open its analyses | Claim of case-wide analysis |
| ATTACH_REJECTED | 401/404/422/429/409 | Error reason and safe recovery | Unlock, re-upload, choose valid retention, or reload | Hide authorization or retention failure |
| TEMPORARY_CASE_EXPIRING | Temporary workspace near expiry | Absolute expiry and consequence | Export/transfer only if verified; otherwise re-upload to persistent workspace | Implied extension |
| PERSISTENT_TRANSFER_UNVERIFIED | Cross-session path not yet proven by integration test | Clearly label as not yet transferred | Re-upload fallback | “Transfer complete” |
| REPORT_CASE_CONTEXT_INVALID | Selected analysis evidence is not attached to selected case | Explain mismatch | Select correct case/evidence | Generate report with unrelated case notes |

### Additional transition assertions

- SessionInfo.kind, workspace expiry, evidence expires_at and case retain_until are different values; show the relevant destination's effective expiry.
- After an uncertain attachment result, read GET /v1/cases/{case_id}; only retry after comparing evidence ID and retain_until.
- A duplicate attachment may update retain_until and emit another event; test and disclose the behavior until an idempotency contract exists.
- A temporary case/report must be treated as ephemeral and becomes unavailable after temporary owner cleanup.
- The same evidence ID is the join key for its analyses; do not create a duplicate analysis just to show the evidence in the case.
- Reports are created for a selected terminal analysis; case context requires that exact evidence item to be attached to the selected case.
