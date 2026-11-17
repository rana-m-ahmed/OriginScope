# Execution log — kickoff, 2026-11-15 (Asia/Karachi)

## Real-image/model evaluation, 2026-11-16 (latest)

Subsequent research/report continuation: native pixel-detail/grid/re-encode context and 4:2:0 Deep probes added,
with legacy recipe execution preserved and no model adapter/checkpoint changes. Shared panel/reference/claim/
conclusion/verdict validation and cover signer-trust summary implemented. Fixed a textured-image PDF output-limit
failure by bounding embedded display rasters, and removed an orphaned metadata footnote. Corrected one test-only
ReportLab property assumption. Final opt-in real-model backend 107 passed (115.66s); model-enabled browser eight
passed (56.4s); twenty seven-page reports and 96 repeated processing measurements passed 120 isolated checks.
Twelve earlier immutable bundles verified. Ruff/contracts/typecheck/build/dependency checks passed. Refreshed
the private launcher with empty queues; user keys retained. See REPORT_AND_FORENSIC_UPGRADE_RECEIPT_20261116.md
and FORENSIC_RESEARCH_AND_REPORT_REVIEW_20261116.md. No new independent accuracy, training or threshold claim.

Executed a frozen 16-parent challenge: eight first valid generated outputs and eight documented camera photos,
six normalized processing conditions plus preserved sources. Real CF-224: six benchmark runs, 112 analyses,
16 Deep analyses. Checks: 558 main, 32 adversarial, six killed-claimant/replacement-model recovery, 235 cleanup;
all passed. Full opt-in backend: 94 passed (114.58s); model-enabled browser: eight passed (42.3s).
Initial no-model browser expectations and a one-second replacement lease were harness configuration errors;
initial backend run skipped four opt-in model tests. Corrected runs and limits are recorded separately.
Independent sklearn AUROC/pAUC replay agreed exactly. JPEG recompression exposed poor detection:
AUROC 0.625-0.672 versus matched PNG 0.844; diagnostic 0.5 missed 8/8 generated JPEG Q90/Q70 images.
No thresholds were fitted or deployed. All normalized product verdicts remain inconclusive; signed declarations
are scoped credential findings, and an intentionally false untrusted declaration on a camera photo was reported
as such. No raw images, keys, virtual environments or checkpoints committed. Added reproducible campaign
tools, raw numeric exports, source/rights ledger and a visually checked four-page evaluation PDF.
See [image-evaluation-20261116/EVALUATION.md](image-evaluation-20261116/EVALUATION.md).

## Local backend continuation

The user removed Docker from scope. Its files and Compose CI check were removed. `.venv` / `.venv-ml` are canonical.
Implemented metadata/C2PA and immutable PDF/JSON/ZIP reports; full suite: 37 passed with real CF-224. Both `pip check`
commands, Ruff, TS generation/typecheck and production build passed. The live backend smoke completed all five
stages, exported a verified sample bundle and deleted the QA evidence. See LOCAL_BACKEND_PROVENANCE_REPORT_RECEIPT.md
and local-backend-verification.json for exact details. Report-specific follow-up tests also reject a tampered bundle
and assert identical ZIP bytes on repeated downloads of one immutable report.

The browser regression initially used a running Next production server while `.next` had been rebuilt; all four
tests stalled before hydrated file selection. Restarting against the final assets resolved this: 4/4 passed (29.9s)
against the real updated backend/model. No timeout was relaxed to hide that failure.

ExifTool official mirrors reset connections; pinned npm SHA-512 fallback is disclosed in exiftool-source.json.
C2PA's `Remote:` base-error mapping and rejected empty trust bundle were resolved with pinned-version handling
and an explicit default-deny CA anchor. An inherited ML tooling constraint required cryptography 48.0.1 for QA;
both virtual environments were rechecked without conflicts. No global installation was changed.

The sections below are retained historical kickoff receipts; the Docker blocker and pending EXIF/C2PA/PDF entries
are superseded by the local continuation, not current requirements.

## Baseline and inputs

- Read both supplied v3 markdown files; copied unchanged and SHA-256 recorded in `input-sources.json`.
- Empty workspace; no starter/old docs/code/archives/Git. Baseline pytest collected zero tests. Git inventory failed
  because `.git` was absent. No prior four-test starter result was represented as current evidence.
- Created Git branch `build/foundation`; no remote/deployment/account changes.
- Verified package registry versions, official model source/processor/checkpoint and compatible installations.

## Dependency and implementation receipts

- `python -m venv .venv`; project-local package install: exit 0. Exact versions in `requirements.lock`;
  Windows package source hashes in `python-install.json`. Python lock versions are cross-platform pins;
  hashes in this receipt describe the Windows artifacts, not Linux wheels.
- `npm install` in `apps/web`: exit 0; package-lock includes integrity hashes; latest audit: zero reported vulnerabilities.
- Next 16.4.6, React 19.3.1, FastAPI 0.163.1, Pydantic 2.14.3, Pillow 13.0.0 installed and exercised.
- Attempted TypeScript 7.0.2 with current OpenAPI generator: ERESOLVE (exit 1, generator peer requires TypeScript ^5).
  Kept compatible pinned TypeScript 5.9.3; no forced peer resolution.
- Optional ML environment reused existing global CPU torch 2.14.0+cpu through system-site packages; all additional
  dependencies installed locally. Model and inference runtime pins in `ml/requirements.lock` and manifest.
- Official CF safetensors downloaded at fixed revision; 86,678,644 bytes; SHA verified before real inference.
- `python -m scripts.qualify_cf224`: exit 0. Three fixtures, tensor/logit max differences both 0. `cf224-parity.json`.
- `pip check` in primary API venv: exit 0, no broken requirements.

## Tests and builds

Exact final backend/static/generation command outputs and exit codes are in `verification-results.json`.
Latest full real-model backend suite: **24 passed**, including actual killed-child worker recovery, real official model
worker parity and corrupt model rejection. There is one upstream Starlette TestClient deprecation warning for httpx;
it does not fail tests. The no-model environment intentionally skips the two opt-in real-model checks.

- `python -m ruff check services scripts`: exit 0.
- `python -m scripts.export_openapi`: exit 0.
- Web `npm run contracts`, `npm run typecheck`, `npm run build`: exit 0.
- Browser no-model mode: 4 passed at 360/768/1024/1440px.
- Browser qualified real CF-224 mode: 4 passed at those widths; API, worker and web were separate actual processes.
- Browser tests include real decode/preview, raw model panel or honest unavailable state, JSON download, no horizontal
  overflow and deletion. Final browser export also recomputes SHA-256 and checks the detached response header.
- Screenshots retained in `screenshots/`; responsive results visually inspected.
- `docker compose config`: unavailable command, Docker missing; container config/build/runtime are NOT_VERIFIED.
- CI workflow written, not executed on a hosted runner.
- `python -m scripts.run_local`: starts all three loopback services; final real-model browser suite with in-browser
  export SHA verification: 4 passed (14.7s). The local launcher remains available for review.
- Git index bytes were compared against qualified local artifacts; upstream/model/source/input byte preservation
  is explicit in `.gitattributes`. No checkpoints, tokens, virtual environments or private `.data` files are staged.

## Failures corrected or bounded

- Host Temp and initial pytest cache ACLs caused 19 setup errors; using a workspace basetemp and disabling pytest
  cache yielded passing tests. The errors were not reported as product test passes.
- An initial npm build invocation from the repository root failed ENOENT; corrected to apps/web and passed.
- Initial browser locator matched both prose and hidden JSON text; narrowed locator and all four tests passed.
- Runtime version guard first used torchvision module version `0.29.0+cpu`, while installed distribution metadata is
  `0.29.0`; corrected the manifest to the exact tested distribution, then reran parity successfully.
- The sandbox process launcher reported setup refresh failures; reviewed escalated local executions continued.

## Scope boundary

This closes the first coherent functionality-first slice. Metadata/C2PA, PDF reporting, cases, Benchmark Lab, Deep
Inspection, student ViT training, deployment and generalization validation are pending. No synthetic score was returned
in place of missing inference. No original/private user image or checkpoint is committed. No external dataset was acquired.

## Human-readable forensic report continuation (latest)

Implemented typed deterministic interpretation panels, scoped qualitative weights, primary references, alternative
viewpoints, explicitly hypothetical examples, measurement definitions and coverage gaps. Added neutral bounded
technical diagnostics and opt-in real CF224 JPEG/resize processing sensitivity. Original bytes stay unchanged;
repeated views represent one source image. Added reviewer notes and browser report generation/download controls.

Full real-model suite: 53 passed (75.17s). Later report/interpretation regressions after layout/definition changes:
12 passed (16.09s). Browser suite including readable PDF generation/download: 4 passed (22.2s). TS/build/Ruff and
both venv pip checks passed. The live Deep smoke completed seven stages and independently verified its PDF/JSON
receipt, then deleted the generated QA evidence. Sample: sample-report-readable/. No earlier sample was overwritten.

All PDF pages were inspected through rendered contact sheets, with cover/processing/appendix inspected at readable
size. Removed a sparse overflow appendix page and replaced raw JSON paragraphs with interpretation and value tables.
The full JSON retains measurements/recipes; the PDF includes a traceable method index. Cases, independent Benchmark
Lab validation, CF384 and own trained ViT remain incomplete; no dataset/training/generalization claim was invented.

## Private workspace / benchmark continuation (16 November 2026, latest)

Implemented local owner bootstrap/revocation, owner-isolated cases, explicit case/dataset retention, versioned human
notes with optimistic concurrency and private case-report snapshots. Added immutable capability-free dataset
manifests, development-only admission checks, qualified real CF224 benchmark jobs with frozen specs, fenced
row persistence/recovery/cancellation and hashed exports. Added replay CLI and bounded binary metric recipe.
Fixed scheduler fairness so a stream of report jobs cannot starve queued benchmarks.

Full suite with actual CPU checkpoint: 70 passed in 94.03s. Final targeted benchmark run, including exhausted
retry recovery: 13 passed in 16.76s. AUROC and standardized pAUC matched scikit-learn 1.9.0 across 250 score
arrays (max difference 1.1102230246251565e-16). Ruff, TS, generated contracts, production build and both pip checks
passed. Browser workflow: 4 passed in 19.0s with EXPECT_CF224=1. Initial browser test setting expected absent
ML and failed that assertion; corrected the test invocation, then all four viewports passed.

Live local API smoke created private case attachments/notes, ran seven-stage Deep analysis, generated the new
nine-page readable case report and executed four procedural performance-only benchmark rows using the actual model.
Verified report/benchmark hashes, separate-process replay and detached bundle reference consistency; deleted QA
server records and revoked the disposable owner key. Sample PDF opening matrix and case-note section visually
inspected; all page text extracted. Artifacts: sample-private-workspace/. Existing samples preserved.

Case/benchmark management currently uses the API explorer; basic Quick Check/report UI remains verified.
No independent accuracy, dataset ancestry certification, calibrated threshold, training, hosted identity or public
deployment claim. Latest full scope and reproduction steps: PRIVATE_WORKSPACE_AND_BENCHMARK_RECEIPT.md.

## Consumer report redesign (latest)

Replaced the engineering-document PDF with a six-page visual reader flow: picture/result, scoped colored test flags,
plain-language findings, measured contrast/detail charts, camera/AI comparison limitations, compression pictures and
actual Deep rerun responses, next steps, then references/compact receipt. Report-v3 freezes a hashed sanitized preview;
missing/corrupt preview fails explicitly. Dynamic image paths/URLs remain prohibited. The browser discloses visible
image content in downloads. Existing immutable sample/report revisions were preserved.

Full real-ML backend suite: 75 passed in 94.70s. Browser: 4 passed in 32.6s. Ruff/TS/build passed. Live seven-stage
Deep smoke, report hashes, detached bundle verification and QA deletion passed. All six sample pages visually checked;
four embedded pictures and no active annotations. See CONSUMER_VISUAL_REPORT_RECEIPT.md and sample-consumer-report/.
No invented contrast/AI thresholds, reference distributions, calibrated probabilities or new accuracy claims.

## Verdict / private workflow / supervised runtime delivery (latest)

Completed `/workspace` owner-key, case management, consented upload/retention, preview/original verification, notes,
optimistic revisions, analysis/report recovery and private note-inclusive PDF flows. Added Benchmark Lab registration,
JSON import, admission display, run selection/cancellation/history and verified exports. Added bounded owner-scoped
history APIs; original case-creation intent digests survive later edits. Summary/status reads avoid large BLOBs.

Added shared typed verdict policy: signed generation/editing declarations, unverified editable declarations,
trusted capture declarations, pending and inconclusive. No unvalidated score threshold decides origin. The verdict
is first in the six-page sample-verdict-report/ PDF and resolves to completed finding/reference IDs.

Added supervised resident CF224 process with hard deadlines, bounded transport, confined inputs, finite output
validation and cleanup/restart. Kept pinned native adapter unchanged. Fixed a Windows import/input-reader ordering
stall exposed by the first real-model regression; corrected native parity/Deep/benchmark regressions: 25 passed.
Process transport probes: 6 passed. Independent CLI heartbeat remains separate from fenced job leases.

Final full real-model backend: 94 passed (126.25s). Final verdict/report wording regressions: 16 passed (16.13s).
Full browser Quick Check and workspace: 8 passed (59.4s); additional preview/download/retention mobile+desktop:
2 passed (18.0s). Ruff/TS/build and both venv dependency checks passed. Live Deep sample, receipt/reference checks
and QA cleanup passed; verdict cover visually checked and inconclusive browser PDFs confirmed six pages.

Prepared ignored `.data/private-owner.json` for local access without printing/committing the key. No new training,
calibration dataset, independent detector accuracy, public deployment or complete OS sandbox claim. Full receipt:
VERDICT_WORKSPACE_RUNTIME_RECEIPT.md. Existing immutable samples preserved.
# Frontend continuation, 2026-11-17

Completed the planned mixed-audience frontend with landing, guided inspection, private cases, evaluation and help routes. Added local cookie sessions, CSRF/Origin checks, reload recovery, cross-tab lock, retained internal-navigation retry state, progressive findings, explicit retention and destructive-action confirmation. Production build, generated contracts, Ruff and dependency checks passed. Full opt-in real-model backend regression passed 118 tests. Final real-service browser run passed 20 workflows at four widths in 168.10 seconds, including embedded accessibility assertions. A 12.6 MB proxy probe passed upload/hash/limit/deletion checks. See FRONTEND_EXPERIENCE_RECEIPT_20261117.md and frontend-experience-verification.json for scope, decisions, limitations and source hashes.

# Cinematic frontend enhancement, 2026-11-17

Implemented the selected obsidian/bronze visual system, self-hosted Instrument fonts, original optical artwork, an isolated Three.js assembly, motion controls, reduced-motion/mobile/WebGL fallbacks and responsive editorial landing sections. Updated all working routes through shared tokens and retained their typed workflows. Added browser checks for evidence perspectives, motion controls, offscreen suspension, context loss, fallback and cleanup. Backend regression passed 114 tests with four opt-in skips. Production build, Ruff, contracts and dependency checks passed. See CINEMATIC_UI_RECEIPT_20261117.md and cinematic-ui-verification.json for final browser totals, source hashes, artwork prompt and design research.

# Identity and UX refinement, 2026-11-17

Added the original Optical O identity and exports, shortened the landing page, introduced method-specific illustrations and an existing owned sample report, simplified report downloads and verification detail, added validated drag-and-drop, and made mobile case navigation compact. Explicit motion-off choice survives navigation and reload through a nonsecret preference. Final local browser verification passed 40 workflows in 260.81 seconds. Backend regression passed 114 tests with four opt-in skips. Build, type checking, Ruff, generated contracts and dependency checks passed. See UI_REFINEMENT_RECEIPT_20261117.md and ui-refinement-verification.json.
