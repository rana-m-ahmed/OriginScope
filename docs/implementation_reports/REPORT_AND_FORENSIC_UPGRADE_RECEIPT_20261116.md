# Forensic diagnostics and consumer report upgrade

Executed locally on 16 November 2026. No Docker, training, fitted threshold, new detector checkpoint or external image submission.

## Delivered behavior

The consumer report now puts declaration trust on the cover, explains native pixel/processing measurements with a blue detail grid, names units and coordinates, and gives alternative explanations and hypothetical examples. It distinguishes original-based experiments from the sanitized-preview compression illustration. Deep reports summarize the observed detector-response range, rather than leaving readers to interpret bars alone. The current inspected examples are seven pages.

New bounded native measurements: four-neighbor residual RMS across sixteen regions, encoded eight-pixel boundary versus non-boundary difference statistics on both axes, and gray-level MAE/RMS after one explicit JPEG Q90 4:2:0 re-encode. These are processing/detail context, not PRNU, a double-JPEG detector, a tampering mask or AI thresholds. Tiny images explicitly return insufficient-region status; zero baselines produce undefined ratios.

The default Deep recipe now uses 4:2:0 for Q90, Q70 and 75%-size Q90 copies. This covers the chroma-subsampling path implicated by the prior campaign. Both earlier technical and Deep recipes remain executable for frozen old intents. The native CF-224 adapter, checkpoint and preprocessing remain unchanged. No new detector accuracy claim is made.

New report-v4 snapshots require all interpretation panels to resolve findings and primary references. A shared validator is used at snapshot creation, PDF rendering and offline verification; it also checks duplicate identities, conclusions, verdicts and automatic claim links. Older immutable report bundles retain backward compatibility.

## Failures found and fixed

The first image campaign exposed a metadata footnote spilling onto a nearly empty eighth page and a textured generated image exceeding the 4 MiB report subprocess output budget. The redundant footnote was removed. Raster pictures are now embedded at at most 144 dpi for their printed size; this changes display derivatives only, not original or model-analysis pixels.

A new regression initially assumed ReportLab's Image.filename remained a BytesIO object; it is a string in this runtime. The corrected test renders an actual PDF and measures its bytes, while checking source-image immutability. These initial failures are preserved in [initial-failures.json](report-upgrade-20261116/initial-failures.json), separate from successful reruns.

## Executed verification

- **107 backend tests passed, no skips**, with ORIGINSCOPE_TEST_REAL_ML=1 and the qualified CPU model (115.66s). Thirteen newly added tests cover mathematical invariants, native crop alignment, tiny inputs, versioned recipes, actual encoded JPEG subsampling, evidence/reference boundaries, queued PDF behavior and bounded textured-raster rendering.
- **8 browser workflows passed** at 360, 768, 1024 and 1440 pixels against the refreshed model-enabled app (56.4s).
- **120/120 isolated image/report checks passed**: twenty analyses, nineteen Deep analyses, twenty verified PDF/JSON/ZIP bundles, cover trust checks, original-byte invariants, page structure and cleanup. This includes the sixteen retained labeled sources, two processed copies, a false-signed camera photograph and one tiny transport-only fixture.
- New native measurements executed on **96 processing variants of sixteen parents**. They are repeated measurements, not 96 independent examples. Mean in-process technical-inspection time was 0.196s; maximum 0.309s on this run. This is descriptive local timing, not queue, p95 or production-load performance.
- All **20 consumer PDFs had seven pages**, with sizes 57,900 to 795,469 bytes. All seven pages of the generated-astronaut report, the camera pixel page, false-signed-camera cover and tiny-region page were visually inspected. Automated checks also rejected active PDF annotations and capability leakage. Actual lay-reader comprehension was not tested.
- **12 pre-upgrade immutable bundles** passed the strengthened offline verifier.
- Ruff, OpenAPI export, TypeScript regeneration/typecheck, production web build and both environment pip checks passed. Existing Starlette/httpx and pytest-asyncio deprecation warnings remain; they did not fail execution.
- The local launcher was refreshed only after the main analysis/report/benchmark queues were empty. Readiness returned 200: READY_PARTIAL, SQLITE_READY, worker LIVE, model QUALIFIED_LOCAL_ASSET. User owner keys were preserved. Isolated QA evidence was deleted; downloaded test reports remain local.

Numeric results and image-free byte receipts are in [report-upgrade-20261116](report-upgrade-20261116/results.json). No source photographs, embedded-image report JSON, consumer picture PDFs, access keys, virtual environments or checkpoints are committed. Local consumer examples are under `.data/report-upgrade-20261116/reports/`.

## Interpretation of results

The updated Deep test made a relevant failure visible: the generated astronaut source responded 0.9391 originally, 0.6951 after Q90, 0.02457 after Q70 and 0.7407 after 75%-size Q90, all JPEG copies using 4:2:0. These are uncalibrated responses, not probabilities. Different size recipes can produce different results; these native-size copies are not the earlier matched-512 benchmark condition.

The generated Chelsea subject remained low-response across these views. Stable output therefore does not establish camera capture. The false-signed camera photograph still produced a scoped signed AI declaration with UNTRUSTED signer and a low model response. It is the deliberately false declaration, not independent evidence of generated pixels. The cover now makes the trust limitation conspicuous.

The work improves engineering, diagnostic coverage and interpretability. It does not establish reliable binary detection, camera attribution, full-image manipulation localization, universal forensic coverage or an improved classification error rate. The earlier failed detector challenge remains in the readiness assessment.

Research, primary sources, method-by-method decisions and promotion requirements are in [FORENSIC_RESEARCH_AND_REPORT_REVIEW_20261116.md](FORENSIC_RESEARCH_AND_REPORT_REVIEW_20261116.md). Remaining product gates include rights-cleared source-diverse data, sealed splits, operational threshold validation, independent detector qualification and actual human-reader evaluation.

## Reproduce

Use `.venv-ml` Python to run `python -m scripts.review_report_upgrade` after the earlier campaign sources and local qualified model are available. It uses an isolated database, runs the real model, verifies reports and deletes its temporary API evidence. Run `python -m scripts.review_report_upgrade --export-existing` to regenerate numeric exports from the successful retained receipt. Keep original failures as an audit record. `python -m scripts.verify_report_bundle <bundle.zip>` independently checks report byte/reference consistency.
