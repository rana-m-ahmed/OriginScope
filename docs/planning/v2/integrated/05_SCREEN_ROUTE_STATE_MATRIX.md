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
