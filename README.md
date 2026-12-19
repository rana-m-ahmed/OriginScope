---
title: OriginScope
sdk: docker
app_port: 7860
---

# OriginScope

Latest workbench implementation: [bounded JPEG and geometric correspondence research](docs/implementation_reports/FORENSIC_WORKBENCH_20261125.md).
Deep inspection runs these experimental CPU methods when their optional pinned dependencies are installed.
Install them in the environment used by both API and worker with `python -m pip install -r requirements.forensics.txt`.
The workbench reports skipped or unavailable checks explicitly.

Latest forensic work: [native-region measurements and controlled CF-224 probes](docs/implementation_reports/FORENSIC_PROCESSING_CONTROLS_20261124.md).
New analyses record regional detail and block-phase measurements. Deep inspection adds a matched lossless resize
and a WebP control when a qualified model is available. Both additions are available in the JSON evidence.

Latest report experience: [complete requested-check report reader and editorial PDF](docs/implementation_reports/REQUESTED_CHECKS_REPORT_RECEIPT_20261201.md).
New revisions share a frozen document across the interactive viewer and flowing PDF, with evidence
inspection, preview zoom, source references and verified exports.

Latest backend work: [detection hardening and stress evaluation](docs/implementation_reports/DETECTION_HARDENING_RECEIPT_20261118.md).
Input resource bounds and model validation are stronger. The expanded real-model campaign also
documents substantial compression/noise failures, so detector accuracy remains unqualified.

Newly generated reports use an editorial visual investigation with scoped evidence rows, measured
exhibits and plain-language camera/AI context. The full technical record stays
in JSON and the reviewer bundle. See the [report revision receipt](docs/implementation_reports/COMPACT_REPORT_RECEIPT_20261117.md).
The current report also lists the outcome of every requested check, including the actual detector response
or an explicit unavailable/incomplete state. New reports use the Soko-786 product name and disclose its upstream
lineage; previously published report revisions remain unchanged.

An evidence-first image investigation workbench with guided inspection, private cases, readable reports and a development evaluation lab:
original upload → SHA-256 receipt → protected sanitized preview → durable worker → independent findings →
Soko-786 model response when qualified → JSON export → deletion.

Soko-786 is the product display name for the unchanged OwensLab `commfor-224` checkpoint. It is not a separately
trained model; the original source, weights, processor, license, method identifiers and historical results remain
recorded as technical provenance.

The local application includes a landing page and complete browser flows for the implemented backend capabilities. Metadata/Content Credentials and versioned
PDF/JSON/ZIP reports, private case APIs, bounded Deep diagnostics and development-only Benchmark Lab APIs are implemented. No calibrated AI probability,
universal authenticity verdict, forensic certification or independent accuracy claim is provided.

The interface uses deep green, warm paper, copper accents and locally served fonts. The landing page includes
an interactive image study and optional 3D illustration with reduced-motion and mobile fallbacks. The [UI and report
redesign receipt](docs/implementation_reports/PRODUCT_UI_REDESIGN_20261124.md) records the design and verification.

## Start the complete local application

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m scripts.run_local
```

That single command builds the web app, starts the API, worker and web server, and waits for the web page and API/worker to become ready. Open http://127.0.0.1:3000. API explorer: http://127.0.0.1:8000/docs. Press Ctrl+C to stop all three services. Logs are written under `.data/logs`. The launcher enables locally qualified models only when their qualification receipt and optional ML environment exist. Nothing deploys externally.

## Fresh checkout

Use Python 3.12 and a supported Node.js 24+ runtime. Verified locally: Python 3.12.10 and Node 26.2.0.

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
```

```powershell
npm.cmd --prefix apps/web ci
```

```powershell
.\.venv\Scripts\python.exe -m scripts.run_local
```

Without qualified model assets the same journey works with `PARTIAL` results and explicit model `UNSUPPORTED`.
All development and validation run locally in `.venv` / `.venv-ml`. Docker is not required; its scaffolding and CI check have been removed per the user request.

## Optional qualified Soko-786 model

The display name maps to the official OwensLab `commfor-224` checkpoint. Its upstream identity and MIT license are
preserved in [ml/cf224-manifest.json](ml/cf224-manifest.json); no custom Soko-786 weights or training are claimed.

The current artifact is public, ~87 MB, MIT-licensed according to its model card. We pin its revision,
SHA-256, source, native preprocessing, label direction and exact tested runtime in [ml/cf224-manifest.json](ml/cf224-manifest.json).
Keep checkpoints in `.data`, never in Git. Upstream source is retained under its MIT license for review/parity.

```powershell
python -m venv .venv-ml
```

```powershell
.\.venv-ml\Scripts\python.exe -m pip install -r requirements.lock
```

```powershell
.\.venv-ml\Scripts\python.exe -m pip install torch==2.14.0 --index-url https://download.pytorch.org/whl/cpu
```

```powershell
.\.venv-ml\Scripts\python.exe -m pip install -r ml/requirements.lock
```

```powershell
.\.venv\Scripts\python.exe -m scripts.download_cf224
```

```powershell
.\.venv-ml\Scripts\python.exe -m scripts.qualify_cf224
```

Qualification requires exact tested versions and local hashes. Different hardware/runtime requires a new qualification;
GPU, mixed precision and optimization are not qualified. Locally the existing global CPU PyTorch was reused through
a project ML environment with system-site packages; this bootstrap shortcut is recorded in the execution receipt.
The clean environment instructions above are provided but have not been replayed from scratch on a separate machine.

If the API uses a different local port, set `ORIGINSCOPE_API_PORT` before starting the web development server
or building the production frontend. Its default is `8000`.

To start services manually use three terminals. The internal compatibility flag `ORIGINSCOPE_ENABLE_CF224=1` must be set in API and worker terminals
only after qualification; both need the same absolute `ORIGINSCOPE_DATA` if it is overridden.

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

```powershell
.\.venv-ml\Scripts\python.exe -m services.worker
```

```powershell
npm.cmd --prefix apps/web run start
```

## Engineering map

| Area | Entry point |
|---|---|
| API, auth and transport | `services/api/app/main.py` |
| Evidence storage and expiry | `services/api/app/evidence.py` |
| Schema and migrations | `services/api/app/database.py`, `migrations/` |
| Durable analysis intent and assessment | `services/api/app/analysis.py` |
| Private owners, cases and human notes | `services/api/app/owners.py`, `cases.py`, `case_routes.py` |
| Dataset admission and frozen benchmark intent | `services/api/app/benchmark_preflight.py`, `benchmarks.py` |
| Real benchmark execution and metrics | `services/worker/benchmarks/` |
| Leased worker and stage isolation | `services/worker/pipeline.py` |
| Model protocol and official adapter | `services/worker/inference/` |
| Canonical API types | `services/api/app/contracts.py` |
| Generated OpenAPI and TS | `packages/contracts/` |
| Frontend routes and navigation | `apps/web/app/`, `apps/web/components/site-navigation.tsx` |
| Inspection and readable findings | `apps/web/components/workbench.tsx`, `analysis-view.tsx` |
| Local browser sessions | `services/api/app/sessions.py`, `apps/web/components/workspace-session.tsx` |
| Product context | `docs/ORIGINSCOPE_MASTER_PROJECT_PLAN_V3.md` |
| Current truth and next tranche | `docs/implementation_reports/FINAL_RELEASE_READINESS.md` |

Read [AGENTS.md](AGENTS.md) for concise change boundaries. Avoid scanning upstream ML source for ordinary API edits.
The supplied plan references an older starter and archives that are absent here; no historical experiments were recovered.

Start at http://127.0.0.1:3000. Guided inspection is at `/analyze`, private cases at `/workspace`,
development evaluation at `/benchmarks`, and methods/privacy help at `/guide`.
Create an owner locally with `.venv\Scripts\python.exe -m scripts.create_owner`; the ignored `.data/private-owner.json`
contains its secret key. See [the private workspace receipt](docs/implementation_reports/PRIVATE_WORKSPACE_AND_BENCHMARK_RECEIPT.md)
for retention, revocation, API usage, sample reports and verification. Do not use an owner key as an upload key.

New users can start a temporary workspace from `/workspace` or `/benchmarks` without an administrator key. It supports
the existing case, note, report and evaluation flows in an HttpOnly-cookie session. The session and workspace data
expire after 24 hours; ending it early removes its owner records and reconciles unshared image objects. Credentials
are never written to browser local storage.

The local setup now includes `.data/private-owner.json` on this machine. Paste its key into the workspace form;
the form exchanges it for an opaque HttpOnly, SameSite Strict browser session and clears the input.
Fresh checkouts still need the create-owner command. Sessions survive reload, expire after thirty idle minutes
or eight hours, and honor source-key expiry and revocation. Lock ends the session and clears open application tabs.
Saved cases, note revisions, analysis/report history and benchmark runs remain on the server until deleted.
Temporary inspection credentials stay in application memory across internal navigation. Reload loses temporary
access, so save the image to a case for later retrieval. The browser warns before leaving a temporary inspection.

The frontend plan and executed UX checks are recorded in
[FRONTEND_EXPERIENCE_RECEIPT_20261117.md](docs/implementation_reports/FRONTEND_EXPERIENCE_RECEIPT_20261117.md).
New workflows, verdict semantics and runtime hardening are recorded in
[VERDICT_WORKSPACE_RUNTIME_RECEIPT.md](docs/implementation_reports/VERDICT_WORKSPACE_RUNTIME_RECEIPT.md).

The latest reader-facing PDF uses an image preview, scoped color flags, contrast/detail charts and compression
comparisons. [Open the consumer report sample](docs/implementation_reports/sample-consumer-report/report.pdf).
The sample uses illustrative owned QA artwork; it is not an independent accuracy example. New PDF/JSON downloads
contain visible image content through a sanitized preview. Existing report revisions remain unchanged.

## Verify

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-new-run
```

Use a new basetemp path if Windows ACLs prevent reuse. Real-model tests are opt-in:

```powershell
$env:ORIGINSCOPE_TEST_REAL_ML='1'
```

```powershell
.\.venv-ml\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-new-ml-run
```

```powershell
.\.venv\Scripts\python.exe -m ruff check services scripts
```

```powershell
.\.venv\Scripts\python.exe -m scripts.export_openapi
```

```powershell
npm.cmd --prefix apps/web run contracts
```

```powershell
npm.cmd --prefix apps/web run typecheck
```

For browser tests start the three services first, then run `npm.cmd --prefix apps/web run test:e2e`.
Set `EXPECT_CF224=1` when services are in qualified real-model mode; otherwise tests expect explicit unavailable state.

## API and privacy

`POST /v1/evidence` accepts **raw binary image bytes**, not multipart, to enforce byte caps before multipart spooling.
Supply a client-generated cryptographically random `Authorization: Bearer <token>` and `Idempotency-Key` to make upload
retry reproducible. The receipt returns the token; only its digest persists. If omitted, a new token is minted.
All evidence, previews, originals, analyses and exports require the scoped token. Analysis creation also accepts an
idempotency key. Tokens never enter URL query strings or persistent browser storage.

The basic UI keeps its token in memory: closing/reloading loses access. Default access/retention is 24 hours.
The running worker purges expired evidence; offline expiry blocks reads immediately, but physical purge waits for
the worker/startup reconciliation. Deletion revokes reads and removes unreferenced objects and previews; shared objects
remain while another live upload references them. No backup purge or filesystem secure-erasure promise is made.

Analysis JSON export remains available. Reports now have their own immutable versions and durable jobs, with human-readable interpretations and primary-source references. `X-Artifact-SHA256` provides each download digest;
`python -m scripts.verify_artifact <file> <digest>` independently verifies bytes. Original images and tokens are excluded.

Local private deployment only. The decoder has a timeout subprocess, not a complete OS resource sandbox. Hosted auth,
quotas/rate limits, parser memory isolation, PostgreSQL/multi-host queues and deployment testing remain release gates.

## Metadata, provenance and report APIs

Install the pinned local portable ExifTool on Windows (no system installation):

```powershell
.\.venv\Scripts\python.exe -m scripts.setup_exiftool
```

The default installer uses the pinned `exiftool-vendored.exe` npm mirror with SHA-512 verification. Official SourceForge
downloads failed in this environment; `--source official` remains available and checks the author's ZIP SHA-256. The
actual source receipt is in `.tools/exiftool/receipt.json`. On other platforms configure `ORIGINSCOPE_EXIFTOOL` explicitly.

The normal worker now extracts an allowlist of EXIF/XMP/IPTC fields with a timeout/output cap. GPS tags, serial numbers,
ownership and arbitrary free-text fields are excluded. Selected metadata fields remain user-editable assertions.
C2PA uses the official SDK in a bounded child process: presence, signature/binding and signer trust are separate. Remote
manifest/OCSP fetching is disabled and tested with a local network sentinel. Default trust deliberately accepts no publisher;
see [policies/README.md](policies/README.md) before configuring `ORIGINSCOPE_TRUST_ANCHORS`.

After an analysis reaches a terminal state, call authenticated `POST /v1/reports` with `{"analysis_id": "..."}`.
Poll `GET /v1/reports/{id}`. Download `/pdf`, `/json`, `/receipt` or `/bundle` with the same evidence bearer token.
The worker freezes the analysis and method/policy identities, renders plain text directly to PDF without HTML or network
resources, then computes detached artifact hashes. This intentionally avoids an HTML renderer's external resource resolver.
New report requests create new versions; idempotent retries reuse the same request. Deleting evidence cascades its reports.

The basic frontend now generates and downloads readable PDF and reviewer ZIP reports, with an optional unverified reviewer note.
The bundled Vera font supports the tested Latin text; full complex-script
typography and representative long-report layout review remain later work.

```powershell
.\.venv\Scripts\python.exe -m scripts.backend_smoke
```

This exercises a running local server with a generated signed QA raster, exports a sample under
`docs/implementation_reports/sample-report/`, then deletes the uploaded evidence. It does not establish real-world detector accuracy.

```powershell
.\.venv\Scripts\python.exe -m scripts.verify_report_bundle docs/implementation_reports/sample-report/reviewer-bundle.zip
```

The verifier checks PDF/JSON hashes, sizes and finding references. It does not authenticate a signer of the detached receipt.
Latest local verification: [LOCAL_BACKEND_PROVENANCE_REPORT_RECEIPT.md](docs/implementation_reports/LOCAL_BACKEND_PROVENANCE_REPORT_RECEIPT.md).

## Readable forensic interpretation and bounded Deep mode

The current report opens with an explicit evidence-based verdict, then its supporting findings and references,
scoped color flags, image preview, contrast/detail charts, compression pictures, actual Deep score reruns and next
steps. Full measurements and scoped qualitative interpretations stay in JSON. Verdicts distinguish signed AI
generation, signed AI editing, unverified editable declarations, trusted capture declarations and inconclusive
evidence. A camera-capture declaration does not exclude later AI editing. No model threshold or probability is invented.

[Open the verdict-first sample](docs/implementation_reports/sample-verdict-report/report.pdf).
CF-224 now runs in a reusable child process with a 60-second startup deadline, 30-second request deadline and bounded
JSON transport. The official adapter, weights and native preprocessing remain unchanged; real parity tests pass.
This isolates native failures, but is not a complete operating-system memory/security sandbox.

`POST /v1/analyses` accepts `mode=quick` or `mode=deep`. Quick now includes bounded technical diagnostics: file/color
facts, JPEG quantization and chroma sampling, ICC presence and statistics on at most a 256-pixel longest-edge luminance
sample. These measurements have no calibrated AI-origin threshold. They do not identify manipulation or camera noise.

Deep adds three explicitly derived views (JPEG quality 90, JPEG quality 70, 75% resize then JPEG 90) to the native
CF-224 response. It requires the qualified model, supports up to 8 MP, bounds derived bytes/time, checks cancellation
between views and preserves original bytes. Four views remain one source image, not four independent votes. Native
encoded orientation matches the official CF processor; previews have their own display-orientation policy.

Use the checkbox in the basic upload form, or run the local QA smoke:

```powershell
.\.venv\Scripts\python.exe -m scripts.backend_smoke --mode deep
```

The resulting new sample is saved under `docs/implementation_reports/sample-report-readable/`; the earlier sample
is retained unchanged. A full forensic-method inventory explains unavailable localization, PRNU, watermark, contextual
search, visual geometry and second-detector checks. No report claims every possible method ran or that a single image
has a universally established AI/camera origin. Current validation is in `HUMAN_READABLE_FORENSIC_REPORT_RECEIPT.md`.
