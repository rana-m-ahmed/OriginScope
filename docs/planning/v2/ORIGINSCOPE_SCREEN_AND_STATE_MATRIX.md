# OriginScope V2 — Screen and State Matrix

## 1. Route matrix

| Route | Audience/task | Main UI | Primary action | Backend/data boundary |
|---|---|---|---|---|
| `/` | Understand product/start | Editorial landing, real demo, scope/limits | Start inspection | Public content; optional real session/cases only if API allows |
| `/analyze` | Inspect one image | Intake, mode, progress, assessment, evidence ledger | Start/continue check | Evidence upload, analysis lifecycle, findings, report |
| `/workspace` | Manage cases | Case library and case detail | Create/open case | Owner/session scoped case APIs |
| `/reports/[reportId]` | Read report | Finding-first report reader | Verify/download | READY-only document + in-memory grant |
| `/benchmarks` | Evaluate models/datasets | Dataset preflight, run configuration/history, metrics | Start run | Development benchmark APIs |
| `/guide` | Understand methods/privacy | Searchable guide and terminology | Return to inspect | Static, contract-consistent content |
| Error/404 | Recover | Human-readable error and next route | Retry/go home | No sensitive data leakage |

## 2. Shared component state matrix

| Component | Initial/empty | Loading/running | Completed | Partial/unavailable | Failed/expired |
|---|---|---|---|---|---|
| Intake | Explain file requirements | Validate/upload | Preview + receipt | Unsupported file explanation | Retryable error / clear file |
| Mode selector | Quick/Deep descriptions | Locked once job submitted | Selected scope visible | Explain unsupported scope | Preserve selection |
| Stage list | Not started | Actual queued/running stages | Completed per stage | Unsupported/not requested | Error/cancelled state |
| Assessment | Explain pending | Pending, not verdict | Qualified summary | Inconclusive/partial | No fabricated summary |
| Evidence ledger | Explain categories | Stage progress | Actual observation per channel | Reason and no-result explanation | Retry only if allowed |
| Finding detail | Select a finding | Load detail | Observation + interpretation | Partial data | Safe error |
| Case library | No cases | Fetching | Real case entries | Empty filtered result | Session expired/retry |
| Case detail | Select/create | Loading | Images/history/notes/reports | Some data unavailable | Scoped error |
| Reviewer notes | No notes | Saving revision | Persisted annotation | Note not included if excluded | Save failure, retain draft visibly |
| Report controls | Not available until eligible | Queued/running | READY link/download | Partial report disclosure | Error/expired access |
| Report reader | Access check | Loading | V2 or historical reader | Incomplete checks clearly shown | Clear content on expiry |
| Benchmark preflight | No dataset | Validating | Admitted | Warnings/blockers | Retry preflight if allowed |
| Benchmark run | Not started | Queued/running | Metrics/export | Partial or unsupported | Failed/cancelled |
| Download | Not ready | Downloading/verifying | Hash verified | Not available | Mismatch: reject file |

## 3. State vocabulary mapping

Backend states must map centrally and deterministically. Suggested user vocabulary:
- QUEUED → Waiting to start
- RUNNING → In progress
- COMPLETED → Completed
- PARTIAL → Partially completed
- UNSUPPORTED / NOT_APPLICABLE → Not available for this image / Not part of this check
- ERROR → Could not complete
- CANCELLED → Cancelled
- READY → Ready
- EXPIRED → Access expired
- BLOCKED → Cannot run yet
Exact mapping must be checked against generated contracts; never assume all listed states exist in every schema.

## 4. Route-by-state scenarios

| Scenario | Required UI response |
|---|---|
| No workspace session | Explain temporary/private workspace boundary and available entry path |
| Session expires | Clear private data, explain access expiry, offer unlock path |
| Upload response lost | Retry idempotently; do not create duplicate evidence |
| One method errors | Preserve successful methods; overall result marked partial where backend says so |
| Detector unavailable | Show unavailable reason; do not infer no AI |
| Analysis cancelled | Show cancelled and only valid next actions |
| Report not READY | Do not expose reader; show actual report status |
| Report grant expires | Clear report content and revoke local capability |
| Hash mismatch | Reject download and show integrity failure |
| Case deletion | Confirm scope, then refresh; do not claim deletion before API success |
| Note save fails | Preserve unsaved draft visibly; do not show persisted state |
| Dataset preflight blocked | Explain each blocker and corrective action |
| Benchmark model unavailable | Disable run with reason; do not silently substitute model |
| No results for a method | Show no observation because no supported result exists, not “clear” |

## 5. Responsive matrix

| Width | Layout |
|---|---|
| 360 / 390 | Single column; compact navigation; no side-by-side evidence panes; controls touch sized |
| 768 | Tablet single column or carefully bounded split view; no tiny secondary rail |
| 1024 | Two-column workbench only if image and text remain readable |
| 1440 | Main work area + contextual evidence rail; report editorial grid |
| 1920 | Centered max-width content; no stretched reading line; charts may use additional plot area |

Test all six widths: 360, 390, 768, 1024, 1440, 1920. Include keyboard and screen-reader paths.

## 6. API mapping rules

- Intake → existing evidence upload and validation contracts.
- Analysis → existing typed analysis request/status endpoints.
- Assessment/evidence → existing Analysis, Assessment, Finding and Stage contracts.
- Cases/notes/history → existing case/workspace contracts and scoped auth.
- Report → READY-only ReaderDocument endpoint and report grant.
- Download → existing verified-download mechanism.
- Benchmark → canonical DatasetCreate/preflight/run/metric/export contracts.
Any desired field not available must be flagged as a contract gap, not filled with hard-coded data.
