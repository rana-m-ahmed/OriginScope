# Architecture as built

## Soko-786 identity and temporary workspaces, 2026-12-13

The app-facing model identifier and new-product copy use `soko-786`. This is a display alias for the unchanged
OwensLab `commfor-224` checkpoint, not a new model or training claim; source identity, weights, license and internal
method identifiers remain technical provenance. New reports freeze this name in `report-v12` and
`investigation-reader-v8`; published older projections retain their original presentation.

`POST /v1/session/temporary` creates a server-backed owner without an administrator key. The server stores only
the owner-key digest and issues an HttpOnly, SameSite Strict cookie; the session-bound CSRF token stays in memory.
Creation is restricted to the local web origins and capped at 100 active temporary workspaces. Temporary sessions
have an absolute 24-hour expiry, independent of idle activity. Their evidence grants cannot outlive the session;
ending or expiring a workspace revokes its upload capabilities and reconciles unshared originals while preserving
evidence with other live grants. Existing cases, notes, reports and evaluation flows work within the temporary
owner. Persistent administrator-issued workspaces remain available.

## Complete requested-check report, 2026-12-01

New `report-v11` snapshots freeze `investigation-reader-v7`. The shared reader projection lists every
requested stage with its actual state and result, linking completed checks to finding and reference IDs.
Unavailable, failed and unfinished checks are not presented as negative evidence. CF-224's measured response
is explicit and remains distinct from an origin probability; its v2 development bands and low-score limitation
are described in the report. Web and PDF render the same checklist. Reader policies v1-v6 retain their
historical projections and layouts. See REQUESTED_CHECKS_REPORT_RECEIPT_20261201.md for implementation and
verification evidence.

## Shared visual reader and flowing PDF, 2026-11-18

New report-v6 snapshots freeze investigation-reader-v1 documents. `report_document.py` projects
completed findings into typed evidence, exhibits, measurements and sources without inference or
image processing in API routes. The authorized READY-only `/v1/reports/{report_id}/document` endpoint
and bounded PDF renderer validate the stored projection against its snapshot. `editorial.py` renders
the new flowing format; `visual_report.py` preserves legacy policy dispatch. Three-file bundles remain
compatible. The web `/reports/[reportId]` route adds a responsive HTML reader with zoom, evidence dialogs,
source guides and checksum-verified exports. In-memory grants and existing cookie sessions preserve
authorization boundaries. Shared theme tokens and pinned local Adobe fonts serve both formats.
See REPORT_READER_RECEIPT_20261118.md for execution and human-validation limits.

## Detection hardening and multiscale context, 2026-11-18

New quick-v5 intents freeze bounded-raster-v3. `forensics/multiscale.py` adds three-level native
Haar detail energy and the pinned model's geometric center-crop coverage, with no origin thresholds.
Legacy technical recipes remain supported. `inference/input_policy.py` guards native resize allocation
in parent and child. Model qualification, runtime identity, numeric output consistency and protocol
types fail closed. Deep checks cancellation/deadline again after inference. Native adapter and verdict
policy are unchanged. DETECTION_HARDENING_RECEIPT_20261118.md records research, measured failures
and the expanded 208-variant/16-parent actual-checkpoint campaign. Detection generalization is unqualified.

## Compact reports and recovery, 2026-11-17

New snapshots use `report-v5` and `compact-reader-v1`. `visual_report.py` dispatches the policy,
`compact.py` renders two fixed pages, and `reader.py` supplies finding/reference-linked qualitative
camera/AI comparisons. Legacy snapshot policies preserve legacy rendering. Admission bounds the
UTF-8 render envelope before queue insertion. The bounded child strictly validates PDF page count
and passive content. Report jobs retry transient failures with fenced leases and bounded attempts.
See COMPACT_REPORT_RECEIPT_20261117.md for layout, interpretation boundaries and execution evidence.

## Identity and interaction refinement, 2026-11-17

`brand.tsx` supplies the Optical O identity, with exported assets in `apps/web/public/brand/`.
The landing uses distinct method illustrations and a static owned QA PDF sample. File selection and drop handling
share validation in the workbench. `download-feedback.tsx` provides concise verification feedback with optional
digest detail. Export controls keep PDF primary, and selected mobile cases use a compact sidebar disclosure.
The nonsecret `originscope.motion` preference stores only an explicit motion-off setting. Credentials retain their
existing cookie/in-memory boundaries. See UI_REFINEMENT_RECEIPT_20261117.md for executed verification and scope.

## Cinematic frontend, 2026-11-17

The shared CSS theme uses obsidian, ivory and bronze with locally served Instrument fonts.
The landing page composes original optical artwork, an isolated lazy Three.js scene, selectable evidence
perspectives and native reveal animations. `hero-artwork.tsx` owns responsive/reduced-motion/failure selection,
while `optical-scene.ts` owns disposable WebGL resources and bounded rendering. Three.js loads after the poster
only for motion-enabled screens at least 768px wide. Working routes use the same tokens and restrained motion.
See CINEMATIC_UI_RECEIPT_20261117.md and cinematic-ui-verification.json for design sources and verification.

## Frontend experience and local sessions, 2026-11-17

The App Router provides landing, guided inspection, private cases, evaluation and methods/privacy routes.
Shared in-memory inspection state preserves the file, request identity and receipt across internal navigation.
Case selection uses a nonsecret UUID in the URL. Findings and report creation use progressive disclosure,
and all existing case, retention, notes, report and evaluation operations have browser entry points.

`sessions.py` and migration 008 exchange an existing local owner key for a revocable opaque cookie session.
Only its hash is stored server-side. The cookie is HttpOnly and SameSite Strict for loopback HTTP.
Mutations require a permitted Origin and a session-bound CSRF token. Sessions expire after thirty idle minutes
or eight hours, bounded by owner-key expiry, and recheck revocation on every request. The client stores CSRF
only in memory and broadcasts lock to other application tabs. Bearer API clients remain supported.
The same-origin Next.js proxy has a 21 MiB buffer and the API retains its 20 MiB admission limit.

See FRONTEND_EXPERIENCE_RECEIPT_20261117.md for final workflow, accessibility and regression verification.

## Latest forensic/report continuation, 2026-11-16

New quick-v4 intents freeze bounded-raster-v2, extending the technical child with `forensics/spatial.py`:
a native, eight-pixel-aligned center crop (maximum 256px), sixteen local-detail RMS cells, grid-difference statistics
and explicit Q90 4:2:0 recompression error. These are context only, with no origin thresholds or localization claim.
Old bounded-raster-v1 intents remain supported. Deep now freezes jpeg420-90-70-resize75-v2; its predecessor
still executes 4:4:4 when named by an older run. The pinned model adapter/weights/preprocessing did not change.

Report-v4/visual-reader-v2 adds prominent signer trust, native-pixel context and response-range interpretation.
`report_validation.py` shares finding/reference/claim/conclusion/verdict checks across snapshot creation,
rendering and offline verification, enforcing references for every new panel while preserving legacy bundles.
`visuals.py` bounds embedded display pictures to 144 dpi to stay inside the existing PDF subprocess budget.
Originals and analysis pixels never change. See REPORT_AND_FORENSIC_UPGRADE_RECEIPT_20261116.md for executed
107-test real-model regression, twenty consumer reports and the research/qualification limits.

This is a modular monolith with a separate worker process. The web app uses a functional responsive baseline.
Implemented browser capabilities include inspection, cases, reports and private development evaluation.

```mermaid
flowchart LR
  Web[Next.js typed UI] --> API[FastAPI: auth, intake, queries]
  API --> DB[(SQLite WAL: evidence, intent, stages, findings)]
  API --> Files[Private originals and sanitized previews]
  Worker[Separate leased worker] --> DB
  Worker --> Files
  Worker --> CF[Resident qualified CF-224 CPU adapter]
  DB --> Assessment[Deterministic finding-linked assessment]
  Assessment --> API
```

## Change boundaries

Transport lives in `main.py`; contracts in `contracts.py`; original storage/authorization in `evidence.py`;
analysis intent/query/assessment in `analysis.py`; stage orchestration in `services/worker/pipeline.py`.
`ModelAdapter` is a typed protocol. CF-224 imports torch/timm only in the worker's model path.
OpenAPI and TypeScript definitions are generated, and `openapi-fetch` uses the generated `paths` types.
No Python/TS DTO pairs are maintained manually. The binary browser upload uses a narrow Blob serializer override
because OpenAPI's binary schema maps to TypeScript string; response/error schemas remain generated and typed.

## Identity and storage

The request stream is capped at 20 MiB, SHA-256 hashed before decode, fsynced in private quarantine and validated
by a timeout-bound Pillow child process (30 MP, 16k maximum dimension, still JPEG/PNG/WebP).
The child returns a separately sanitized JPEG derivative: EXIF orientation applied, RGB raster only, maximum 1280px.
Original bytes are atomically renamed to their digest key and are never transformed.

An immediate transaction fences object finalization, duplicate reference changes and deletion/reconciliation.
Each logical upload has an independent UUID and hashed capability token with expiry, including duplicate bytes.
The preview has its own digest. No filename is used as a storage path; user filenames are not retained.
Cross-owner dedup existence is not exposed. Physical dedup is local implementation detail, not authorization.

The DB owns reference counts. A crash after filesystem rename but before commit can leave only an orphan;
reconciliation deletes files without committed references. Expired grants deny reads before physical TTL cleanup.
Worker/startup cleanup purges expired records and unreachable originals/previews. Backup purge and power-loss
durability of directory metadata have not been certified.

## Persistence and migration

Versioned SQL migrations create stored_objects, evidence, analyses, stages, findings, jobs, audit_events,
worker_heartbeats and immutable per-run analysis_configs. Foreign keys cascade analysis records on evidence deletion.
The current persistence adapter is SQLite-specific. PostgreSQL requires an explicit later adapter/migration;
it is not claimed to work by changing a connection string. Reports use migration 003 with frozen snapshots and immutable artifact BLOBs. Migrations 004/005 add private owners, case retention/notes, immutable dataset manifests and leased benchmark runs.

## Durable execution

Analysis and job intent commit in the same DB transaction: there is no queue dispatch gap.
`BEGIN IMMEDIATE` serializes claims. Lease tokens fence stale workers; expired leases replay unfinished stages,
with three maximum attempts and a dead state on exhaustion. Stage outcome and finding commit atomically.
Completed stages replay without duplicate findings (deterministic UUID and unique analysis/stage constraint).
Cancellation is best effort between stages. A fresh analysis creates a new revision; there is no silent score replacement.
Admission bounds pending jobs at 100. Worker heartbeat is separate from model qualification.

The local queue supports a private single node, not horizontal scale. No Redis/RQ, PostgreSQL, SSE or distributed
broker is claimed. Scaling should replace the queue/repository layer, retaining domain contracts and findings.
Parser failures don't erase independent stage results. Unknown stage exceptions become typed ERROR states.

## Model contract

The administrator-controlled manifest pins official source/weights/processor revisions, exact weight SHA, adapter
source hash, processing semantics, direction, license and tested runtime. Qualification checks source hashes and
compares the official class/transform against the adapter. The official constructor's redundant base download is
suppressed; strict full-state loading replaces every parameter. No user-supplied checkpoint or remote code executes
in production. Safetensors only. The original encoded raster (RGB, no EXIF transpose) matches upstream inference;
the preview's display orientation is a separate derivative policy.

Per-run config snapshots include the model manifest. Enabled jobs fail if qualification changes. Before load the
worker verifies the weight hash and runtime; before inference it rechecks the original digest. The model stays resident.
No threshold is calibrated: raw logit and sigmoid score are model response, not probability of AI origin.

## Current constraints

Tokens live only in UI memory; page reload loses access. The basic UI polls at 1.2 seconds.
No durable browser session or hosted/public mode is implemented. Private case authorization uses locally bootstrapped owner keys, not hosted identity.
ExifTool metadata and official C2PA are implemented with per-run frozen policies; missing tools still produce explicit unsupported states.
Versioned PDF/JSON/receipt exports are queued in the same DB and inherit evidence authorization and deletion.
All current claims cite successful findings; the assessment stays INSUFFICIENT_EVIDENCE.

## Local provenance/report continuation

The user's latest instruction removes Docker from the workflow. Run locally in `.venv` / `.venv-ml`; Docker files and
the CI Compose check were removed. The worker now bounds metadata/C2PA child runtime and stdout/stderr. It validates
original SHA before parsing. Metadata uses a fixed allowlist with GPS/serial/owner/free-text exclusion; C2PA uses explicit
trust anchors (default deny) and disabled remote/OCSP fetching. Policy/tool identities and roots are frozen per analysis.

Report jobs persist immutable snapshots and status/lease state in `reports`. PDF/JSON/receipt BLOBs finalize atomically
under a fenced lease. Escaped text flows through static ReportLab flowables; no user HTML/URLs/images enter a renderer. Final PDF/JSON
hashes live in a detached receipt, not inside the PDF itself. Deletion cascades artifacts. The local queue gives reports
a turn after four analyses and benchmarks a turn after eight other completed jobs. Report creation also has basic
browser controls; private case and benchmark workflows currently use the API explorer.

Relevant entry points: `forensic_policy.py`, `services/worker/forensics/`, `reports.py`, `services/worker/reporting/`.
`policies/README.md` explains the default deny anchor and opt-in local trust root bundle. The current C2PA policy does
not represent a maintained public publisher trust list. This remains local private software with timeout isolation,
not a full OS parser security sandbox or public deployment certification.

## Interpretable evidence review and bounded Deep continuation

`interpretation.py`, `source_types.py` and `references.py` build typed deterministic evidence panels, scope-specific
weights, examples, viewpoints, references and coverage gaps. They contain no origin score fusion. Review objects are
frozen into report-v2 snapshots. `technical.py` emits bounded neutral structural/quality observations; `stability.py`
uses at most three explicit derived views with the already-qualified resident model. Quick has six stages; opt-in Deep
has seven. The stage list is frozen per run so old queued revisions retain their requested modules. Recovery can
reload CF before unfinished stability work. Original hashes and bounded scratch cleanup are enforced.

The PDF uses flowable tables and escaped dynamic text with a reference-indexed human narrative and technical appendix.
There are no image tags, external fetches or active links in the renderer. JSON retains exact raw values/recipes.
The UI's ReportControls uses generated types and capability-authorized, checksum-verified downloads; reviewer notes
remain explicitly unverified human text. Earlier raw-style report artifacts are retained unchanged.

## Private workspaces and development evaluation

`owners.py` owns hashed expiring/revocable local keys; `cases.py` owns case mutations, bounded immutable note
revisions and explicit retention grants. Evidence authorization accepts the original live image capability or
a live owner key with a current case/dataset grant. Storage retention is the maximum of anonymous expiry and
all explicit grant deadlines. Anonymous access does not extend when storage does. Cascading deletes and
reconciliation preserve shared physical-object refcounts; originals remain unchanged.

`benchmark_preflight.py` checks manifests, not legal rights or independent ancestry. `benchmarks.py` strips raw
capabilities, checks original identities and commits a frozen model/task/selection/code/threshold spec together
with queued intent. Only development/QA roles execute. The separate worker module persists one row at a time
under a fenced lease and reuses committed rows after interruption. Missing originals are error rows with no score.
`metrics.py` separates performance-only QA from binary-origin metrics, carries sample/dependence limitations
and uses only a declared threshold. `scripts/recompute_benchmark.py` checks exported row identities against the
frozen spec and replays the same published metric function without model/API services.

Case reports snapshot only applicable notes on explicit inclusion and require the case owner even when the
original image capability is known. Schema/contract generation includes all private APIs. They currently have
API-explorer access; browser case/benchmark controls were subsequently completed as recorded below. Hosted identity and independent evaluation remain future work.
Migration 006 indexes grants by evidence, owner/expiry lookups, case histories and benchmark queue/lease scans.

## Consumer visual report revision

Report-v3 snapshots freeze a verified sanitized JPEG preview plus the original structured findings. The consumer
renderer prioritizes picture/result summary, scoped red/amber/green/context labels, plain-language test results,
brightness/contrast/tonal-variety vector charts, camera/AI comparison limitations, an illustrative preview compression
strip and actual Deep score reruns. The preview compression strip is explicitly distinct from original-based model
reruns. No contrast/entropy AI thresholds or fictional camera/AI distributions are supplied. References and the file
receipt follow the reader's next steps; precise findings and recipes remain in JSON.

Only bounded, hashed embedded JPEG bytes may enter the PDF renderer, never dynamic image URLs or filesystem paths.
The original image remains excluded, but the report now contains visible picture content; the browser says so before
download. Preview absence/corruption blocks a new report with an explicit error. Older immutable revisions remain
unchanged and are readable without embedded pictures. Every dynamic text field remains escaped, with no active links.

## Verdict and complete private browser workflows

`verdict.py` returns a typed, versioned, finding-linked result shared by API, browser and frozen reports. It
distinguishes generation/editing declarations, editable unverified tags, trusted capture declarations and abstention.
Unknown/invalid credentials and uncalibrated scores cannot establish a binary origin decision. Reports put the
verdict before supporting material and link short F-labels to the finding receipt. Exact source-type semantics
come from IPTC; computational capture is not conflated with generative AI editing.

The `/workspace` route uses private-workspace, case-manager, case-image-controls, case-analysis and benchmark-manager
components. Keys remain only in tab memory. Cases, notes, retained evidence, analysis/report history and benchmark
runs survive reload behind owner authorization. Imported manifests remain server-validated. Mutation retry keys
preserve uncertain intent; migration 007 retains original case creation digests. History responses are bounded
metadata, avoiding artifact BLOB reads. Dataset summaries project task metadata without decoding whole manifests.

Native CF224 now runs through `isolated.py` / `resident.py` / `service.py` in a resident child, with serial request IDs,
bounded JSON/stderr, startup/request deadlines, strict finite result checks, path confinement and cleanup/restart.
Native initialization precedes the Windows pipe-reader thread to avoid a tested numerical-library import stall.
The pinned CF224 adapter and preprocessing remain unchanged. Runtime policy is frozen in new run configurations.
Worker process heartbeat is separate from queue lease fencing. This is failure isolation, not an OS memory sandbox.

Original/preview routes hash stored bytes before serving and send a detached digest for browser verification.
Corruption or missing storage produces a typed failure. Reports retain their existing capability/privacy/deletion
boundaries. See VERDICT_WORKSPACE_RUNTIME_RECEIPT.md for tests and remaining research/public-release gates.
