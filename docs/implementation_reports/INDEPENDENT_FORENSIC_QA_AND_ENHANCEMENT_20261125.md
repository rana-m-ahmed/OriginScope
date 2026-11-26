# OriginScope independent forensic QA and engineering enhancement

25 November 2026 · Branch `work` · Starting revision `12ac681`

## 1. Executive summary

The CPU forensic workbench is ready for continued development and testing in an isolated preview. The checkpoint needed for real CF-224 inference is unavailable in this environment. JPEG and correspondence results remain experimental findings with no weight in the AI verdict under the existing policy.

This pass corrected the JPEG color-component gate, counted distinct correspondence support, fixed original-coordinate diagrams, and validated the relationship between observations and the evidence named in reports. The original database remained byte-identical and all six saved report projections reproduced. The final suites recorded 221 backend passes, six explicit skips and 48 Chromium passes. The scientific evaluation is preliminary. A small out-of-sample cohort showed useful behavior on controlled edits alongside clear failure modes on small patches and complex JPEG transformations.

## 2. Independent verification of previous claims

The audit inspected the prior [workbench receipt](FORENSIC_WORKBENCH_20261125.md), its [390 px findings capture](/workspace/scratch/originscope-workbench/findings-390.png) and its [two-page report](/workspace/scratch/originscope-workbench/qa-report.pdf). The earlier artifacts showed a controlled matching-region example and an Unclear result with the unavailable model called out. The fresh backend baseline reproduced 201 passes and six skips. Fresh uploads and a production browser run exercised both CPU checks, the investigation timeline and evidence-linked exports. The six older report projections were independently reconstructed from the original database. The reported checkpoint failure was reproduced and traced to the cloud network proxy during HTTPS tunnel setup.

## 3. Repository and implementation audit

The baseline captured Git status and the tracked patch before any source edits. Existing working-tree changes are part of the audit input. The audit traced admission and byte storage through JPEG/PNG/WebP structure, EXIF and exposure inspection, offline C2PA, isolated processing stages, leases and terminal findings, then through assessment, snapshot creation, reader projection and PDF/JSON/ZIP export. The new CPU versions retain dispatch for queued recipes from the earlier increment. No migration or report regeneration was required. The frozen analysis and six frozen snapshots were read without writing to the original database. [Baseline inventory](/workspace/scratch/originscope-independent-qa/baseline-git.txt)

## 4. Defects discovered

| ID | Reproduced issue | Resolution |
| --- | --- | --- |
| D-01 | The coefficient reader could treat the first component of valid encoded RGB or CMYK JPEGs as luminance. The Python JPEG wrapper also compared unrelated enum members as equal. | Gate the current method on the encoded JPEG color-space name. Expose `JPEG_LUMA_COMPONENT_REQUIRED` for unsupported spaces while other stages continue. |
| D-02 | Multiple keypoint orientations at the same position could increase geometric support without additional spatial observations. Coordinates were scaled without the pixel-center offset. | Keep the lowest-residual correspondence per distinct point at both endpoints, reapply the support gates and map coordinates through the recorded pixel-center transform. |
| D-03 | The matching-region view could stretch tall images and distort the apparent position of the boxes. | Give the image and boxes the same intrinsic coordinate frame. Include support counts and region extents as text. |
| D-04 | A report could contain a headline reference to an unrelated finding or a finding tied to another analysis or original. | Verify headline references and finding identity against the report's original and analysis during creation, reader projection and bundle verification. Preserve unversioned document compatibility by checking identity fields where present. |
| D-05 | Checkpoint acquisition could surface a generic transport exception. Concurrent downloads could share a staging name. | Distinguish proxy/network errors from endpoint HTTP responses and use a unique staging file before digest-checked atomic publication. |

## 5. Stress-test methodology

The CPU campaign pinned the public scikit-image v0.26.0 sources and predeclared transforms, hashes, source groups and metrics before evaluation. Development parents were brick and retina. Held-out parents were gravel, coins, printed text and Hubble. Derivatives stayed with their parent, and these sources were separate from the existing eight-photo detector study. The rights manifest records CC0, public domain or the source's no-known-copyright-restrictions statement as appropriate. The plan SHA-256 is `222189472c70a93dfcb4608b4f503653b1fe5d6137c3e80974f8803c76c84d15`. An independent phone sample is documented separately and was used for operational coverage. No detector cutoff or overlap gate was fit to this study.

Each baseline and revised run executed 68 JPEG and 72 correspondence cases in fresh child processes, with zero child failures. Copy-move truth consisted of annotated source/destination support boxes. A pair matched when each unordered box overlapped its corresponding annotation with IoU ≥ 0.15. This measures coarse support localization. The JPEG study recorded the minimum phase/lattice distance without training a history classifier. Source parents are the independent units. Counts across derivatives describe this cohort and do not give population confidence intervals. [Source attribution](https://raw.githubusercontent.com/scikit-image/scikit-image/v0.26.0/src/skimage/data/_fetchers.py) · [Pinned manifest and protocol](/workspace/scratch/originscope-independent-qa/plan.json) · [Campaign runner](/workspace/scratch/originscope-independent-qa/campaign.py) · [Baseline observations](/workspace/scratch/originscope-independent-qa/baseline.json) · [Revised observations](/workspace/scratch/originscope-independent-qa/after.json)

## 6. JPEG qualification results

| ID | Input and expectation | Observation and result | Evidence and limitation |
| --- | --- | --- | --- |
| J-01 | Four held-out Q85 single-save parents in 4:2:0 and 4:4:4, and progressive JPEGs. Recover the current aligned phase. | **Pass on these cases.** All 12 variants had minimum phase (0,0). | Revised observations. This gives single-save phase behavior for this cohort. |
| J-02 | Q55 → crop left 3/top 5 → Q90. Recover the known old grid phase. | **Pass on these cases.** All four had minimum phase (5,3). | Revised observations. Covers one clean crop and quality transition. |
| J-03 | Aligned Q55→Q90, aligned Q90→Q55, and triple save. Record whether phase separates the histories. | **Qualification unmet.** Both aligned transition orders shared (0,0) with singles in all four cases. Three of four triple saves shared that phase. | Revised observations. Phase alone cannot distinguish these histories. |
| J-04 | Resize, rotate, grayscale, synthetic display-like export and as-supplied JPEG. Probe benign variability. | **Variable.** Resize and rotation each yielded four different minima, two of four grayscale saves selected a nonzero minimum, and the held-out supplied JPEG selected (5,3) with unknown history. Four synthetic display-like exports selected (0,0). | Revised observations. The supplied file has no verified historical phase. The display-like variant uses a software transformation. |
| J-05 | Valid encoded YCbCr, grayscale, RGB and CMYK through Deep analysis. Measure real luminance or provide a bounded reason. | **Pass.** YCbCr and grayscale were measured. RGB and CMYK were marked not applicable while other stages completed. | `test_jpeg_research_only_measures_a_luma_component`. Covers the pinned decoder and the tested color spaces. |
| J-06 | As-supplied 4,608×1,976 publicly documented Nokia 8.3 5G JPEG and a 3,200 px Q82 export. Respect the CPU budget and analyze the eligible export. | **Pass on coverage.** Both research stages were not applicable on the original due to the research pixel cap and completed on the resized export. The workflow reported Unclear and model unavailable. | [Phone manifest](/workspace/scratch/originscope-independent-qa/phone-plan.json) · [Runtime observations](/workspace/scratch/originscope-independent-qa/phone-results.json) · [Source and rights](https://raw.githubusercontent.com/ianare/exif-samples/5332a9cf0220e9c6c93f88a187daa90808051e10/README.rst). One phone sample with no independently verified in-camera pipeline. |
| J-07 | Real Chromium JPEG screenshots of all four held-out photos. Repeat phase and correspondence measurements on fixed bytes in fresh processes. | **Pass on reproducibility.** All four browser screenshots selected (0,0). The eight JPEG inputs and four exact-copy inputs each gave identical canonical findings in three fresh children. | [Screenshot and repeat measurements](/workspace/scratch/originscope-independent-qa/supplement-display-and-repeat.json). Browser capture covers a digital screenshot, with no optical screen recapture or cross-platform repeat. |

The study quantified overlap and variation on benign exports. A binary history cutoff has not been qualified, so false-positive rate, AUROC and AUPRC for a historical-compression classifier are undefined here. The measurements do not establish edit intent or the use of AI.

## 7. Copy-move qualification results

| ID | Held-out input | Baseline / revised localized pairs | Result and limitation |
| --- | --- | --- | --- |
| C-01 | Exact planted copy | 4/4 → 4/4 | **Pass on cohort.** Median revised matched support IoU .561. |
| C-02 | Rotation 16°, scaled to 75%, JPEG Q65 | 4/4 → 4/4 each | **Pass on cohort.** Median revised support IoU .453, .436 and .588 respectively. Each condition represents one transform magnitude or quality. |
| C-03 | Blur and seeded noise | 3/4 → 3/4 and 4/4 → 4/4 | **Mixed.** One blurred case missed. |
| C-04 | Contrast/brightness adjustment | 3/4 → 2/4 | **Detection loss.** One additional case was missed after requiring distinct spatial support. |
| C-05 | 42-pixel region and partial copy | 1/4 → 1/4 and 3/4 → 3/4 | **Weak small-region coverage.** Recall for the tested 42-pixel condition was 25%. |
| C-06 | Two planted regions per parent | 7/8 → 6/8 | **Detection loss.** One additional annotated pair was missed. |
| C-07 | Unedited source and ordinary export, including repetitive scenes | 0/8 → 0/8 images with candidate pairs | **Pass on cohort.** Zero localized candidate area on these eight views from four parents. Wider false-positive rate remains unqualified. |
| C-08 | Duplicate feature positions and downsampled coordinate conversion | Distinct support and pixel-center alignment verified | **Pass.** Focused geometry regressions and live rendered boxes covered; these checks do not measure sensitivity. |

Across the held-out edited images, the revised worker localized 35/44 annotated pairs (79.5%) with 36 candidate pairs, compared with 37/44 (84.1%) with 39 candidates at baseline. By the specified box-matching rule, candidate localization precision was 35/36 (97.2%) and 37/39 (94.9%) respectively. One unmatched candidate remained on edited images, compared with two before the fix. Across all six parents, localized pairs were 52/66 before and 50/66 after, and neither version returned a pair on the 12 negative views. Results are conditional on this corpus and the support-box rule. A missed match gives no authenticity evidence. [Per-case observations and IoUs](/workspace/scratch/originscope-independent-qa/after.json)

## 8. Provenance validation results

| ID | Input category and expected behavior | Observation and result | Evidence and limitation |
| --- | --- | --- | --- |
| P-01 | Local signed fixtures with valid/trusted status, invalid binding, untrusted signer, missing or malformed manifest. Preserve each validation dimension. | **Pass on fixtures.** Trust, binding and presence stayed independently represented. | Existing C2PA fixture suite. Local QA trust root only. |
| P-02 | SDK adapter success, failure and unknown codes for signature, timestamp and revocation, including revoked and unavailable. Preserve unknown as distinct from verified. | **Pass at adapter boundary.** Signature, binding, signer trust, timestamp and revocation remained separate. | `test_signed_validation_status_matrix`. Timestamp and revocation states are synthetic SDK status inputs. |
| P-03 | AI creation, AI edits, camera presence, unsupported assertions and incomplete history. Keep the prior policy. | **Pass on covered policy/fixture paths.** Trusted, integrity-validated qualifying AI creation remained decisive. AI editing alone, absence, incomplete history and invalid/unbound/untrusted signatures did not independently qualify. Experimental CPU measurements remained outside the verdict. | Existing workbench, custody and verdict tests, plus the new adapter matrix. Some policy cases are typed observations rather than signed files. |
| P-04 | Historically valid timestamp after signing certificate expiry, real revocation, competing manifests and invalid multi-ingredient history. Verify with independent cryptographic fixtures. | **Open.** The suite covers relevant status and conservative decision branches. Historical and ingredient semantics still need end-to-end qualification. | Requires dedicated timestamped fixtures, a pinned test trust environment and source-specific multi-manifest inputs. |

## 9. File handling and security testing results

| ID | Input category and expected behavior | Observation and result | Evidence and limitation |
| --- | --- | --- | --- |
| S-01 | Ordinary truncated JPEG/PNG/WebP, bad PNG CRC and a declared-type mismatch. Reject without losing the worker. | **Pass.** Four decode failures returned 422 `INVALID_IMAGE`. The type mismatch returned 415. Ordinary PNG and WebP returned 201 and the worker remained live. | [Live format observations](/workspace/scratch/originscope-independent-qa/format-result.json). Bounded malformed inputs. |
| S-02 | Oversize/dimension gates, parser deadlines, repeat storage and worker claim loss. Isolate failure and preserve unrelated results. | **Pass on regression fixtures.** Bounded admission, optional-timeout cleanup, failure isolation and retry/fencing tests passed. | Backend suite. Timing and fencing tests do not establish runtime behavior under arbitrary resource pressure. |
| S-03 | Artifact retrieval without a session or owner token; offline credentials containing an external URL. Enforce authorization and offline behavior. | **Pass on examined paths.** Original, PDF, JSON and ZIP requests were denied live without authorization. Existing offline network-sentinel tests passed. | Live export workflow and provenance suite. This is targeted defensive verification. |
| S-04 | Declared dimensions, EXIF orientation and differing metadata. Expose context and keep geometry aligned. | **Pass on exercised fixtures.** JPEG/PNG/WebP header inventory, dimension inconsistency and orientation regressions passed. | Workbench and processing-controls tests. Complex polyglots, embedded collections, full parser fuzzing and production resource-load testing remain unqualified. |

## 10. Frontend and mobile QA

| ID | Input and expectation | Observation and result | Evidence and limitation |
| --- | --- | --- | --- |
| U-01 | Live 260×1,560 synthetic JPEG with planted regions at 320, 390, 768 and 1,440 px. Keep the original ratio and align overlays. | **Pass.** Rendered coordinates agreed with finding boxes within 0.9 px in the smoke check. Four viewports showed no horizontal overflow or page errors. | [390 px findings](/workspace/scratch/originscope-independent-qa/renders/actual-findings-390.png) · [1,440 px findings](/workspace/scratch/originscope-independent-qa/renders/actual-findings-1440.png). One portrait fixture. |
| U-02 | Timeline, keyboard skip link, report navigation and unavailable inference. Provide focus, honest status and readable findings. | **Pass on exercised pages.** Keyboard skip and scoped axe checks passed, all nine timeline stages terminated, report and PDF opened, and CF-224 stayed visibly unavailable. | [390 px report](/workspace/scratch/originscope-independent-qa/renders/actual-report-390.png) · [Controlled QA PDF](/workspace/scratch/originscope-independent-qa/synthetic-spatial-qa.pdf) · [Browser smoke log](/tmp/originscope-independent-ui.log). Chromium and limited assistive-tech coverage. |
| U-03 | Production browser build with upload, quick/deep analysis, error/empty states, saved reports and private workspace navigation. | **Pass.** 48 production Chromium tests. The initial replay on port 3100 hit the existing local session-origin policy. Retesting on the supported port 3000 passed without changing that policy. | [Browser suite log](/tmp/originscope-independent-browser-final.log). Very long histories, large evidence lists, multiple browsers and physical devices remain unqualified. |

## 11. Database and workspace integrity

| ID | Input category and expected behavior | Observation and result | Evidence and limitation |
| --- | --- | --- | --- |
| I-01 | Original SQLite database and stored blobs. Preserve bytes, relationships and frozen reader output. | **Pass.** `quick_check=ok`, zero foreign-key issues, eight applied migrations, six evidence/analysis/report rows, six matching frozen projection digests and three matching distinct original-blob digests. The original DB SHA-256 remained `05eac36fc8441922e27a07f9fd6bcbb2f945bba690da12d28150800831f15ab9`. | [Database baseline](/workspace/scratch/originscope-independent-qa/baseline-database.json) · [Post-run database verification](/workspace/scratch/originscope-independent-qa/final-database.json). Read-only checks on the original. |
| I-02 | Bad finding/summary/ledger relationships. Reject mismatching IDs and digests and keep legacy snapshots readable. | **Pass.** Cross-evidence, cross-run, unresolved and absent current identity fixtures were rejected. The unversioned fixture passed after validating only its stored identity fields. | `test_origin_summary_and_measurements_resolve_to_the_same_original`, report suite, I-01. |
| I-03 | Live repeat upload access, analysis and report creation, detached exports. Preserve the received bytes and provide reproducible artifacts. | **Pass.** Stored original bytes and SHA matched, repeated analysis/report creation resolved idempotently, repeated PDF/JSON/ZIP bytes matched, and the ZIP passed offline byte, identity and reference checks. | Independent verifier and phone smoke. ZIP verification establishes integrity and consistency relative to the supplied receipt. Publisher authentication is outside that verification. |

QA records were isolated in `.data/independent-qa` and `.data/independent-qa-final`. The final preview uses `.data/independent-qa-preview`. Files from the original workspace and earlier QA database remain in their respective locations.

## 12. Changes implemented

- `jpeg-coefficients-v3` checks for encoded grayscale or YCbCr before reading component zero. The older v2 dispatch remains available to frozen recipes.
- `geometric-correspondence-v2` deduplicates spatial support and uses a pixel-center resize transform. It keeps the existing acceptance gates and v1 recipe routing. The live view preserves the image aspect ratio and describes each pair in text.
- Report validation checks same-evidence identity, original SHA-256 and headline result references. Current typed reports require identity and compatible older snapshots check the identity information available to them. The offline export verifier runs the same link checks.
- The model downloader uses a unique temporary download and distinct proxy/endpoint messages. It retains the pinned checkpoint digest and atomic publication.
- Added 20 regression test cases. No existing tests were removed or weakened. The full rerun on current code verified the compatibility fix after an earlier complete run exposed the missing legacy field.

## 13. Test execution and CF-224 status

| ID | Check and expected behavior | Observation and result | Evidence and limitation |
| --- | --- | --- | --- |
| T-01 | Fresh baseline and final backend suites. Pass supported feature tests. | **Pass.** Baseline 201 passed and six skipped. Final 221 passed and six skipped. One existing dependency deprecation warning. | [Baseline](/tmp/originscope-independent-base.log) · [Final](/tmp/originscope-independent-verified.log). Skips are itemized below. |
| T-02 | Chromium, static checks, build and service startup. Start a working production build. | **Pass.** 48 Chromium tests, TypeScript check, production build, focused Ruff lint/format and `git diff --check`. Web, API, worker and isolated SQLite preview started. | [Chromium](/tmp/originscope-independent-browser-final.log). Python lint and formatting scoped to this pass. |
| M-01 | Download the official pinned checkpoint through the current authorized route. | **Blocked.** The HTTPS proxy rejected the tunnel with HTTP 403. Diagnostic reproduced `Checkpoint acquisition failed: the workspace network proxy denied the HTTPS tunnel (HTTP 403).` | [Acquisition log](/tmp/originscope-independent-checkpoint-current.log). The request did not reach the checkpoint server, so hosting, authorization, URL validity and expiry cannot be inferred. |
| M-02 | Live Deep analysis without qualified weights. Return a real availability state and preserve the independent checks. | **Pass.** API and worker reported `MODEL_NOT_QUALIFIED`, and the live result was Unclear. JPEG and correspondence executed on eligible inputs. | Phone runtime and live browser capture. No model score was substituted. |
| M-03 | Optional torchvision resize and center-crop geometry using the official Linux CPU wheels. Match the analytical bounds to the actual transforms. | **Pass.** All four geometry cases agreed with torchvision 0.29.0+cpu. | [Optional suite log](/tmp/originscope-independent-cpu-tests.log). This geometry check requires no weights or qualified model runtime. |
| M-04 | Optional corrupt-weight check on the available Linux packages. Reach the pinned SHA-256 guard. | **Blocked at runtime setup.** The CPU build reported 0.29.0+cpu, which the exact 0.29.0 pin rejects. The PyPI 0.29.0 build could not initialize its native operators with the CPU PyTorch wheel. | [CPU wheel attempt](/tmp/originscope-independent-cpu-tests.log) · [Exact-version attempt](/tmp/originscope-independent-cpu-exact-vision.log). The checksum assertion remains unverified here. |

Four skips require the qualified official checkpoint and supported CPU runtime. `test_benchmarks.py:180` covers real benchmark execution, `test_diagnostics.py:94` covers model-enabled diagnostics, `test_model.py:32` covers real checkpoint parity and `test_model.py:71` covers the qualified resize-budget failure path. The optional-runtime tests `test_detection_hardening.py:275` and `test_model.py:61` were skipped by default and exercised separately as M-03 and M-04. Their dependencies were isolated from the application preview. Non-ML budget checks ran in the full suite.

## 14. Performance measurements

| Workload and measure | Baseline | Revised |
| --- | ---: | ---: |
| JPEG median child wall time, held-out variants | 0.125 s | 0.114 s |
| JPEG maximum child peak RSS, held-out variants | 90,852 KiB | 92,308 KiB |
| Correspondence median child wall time, held-out variants | 0.322 s | 0.239 s |
| Correspondence maximum child peak RSS, held-out variants | 155,724 KiB | 155,736 KiB |

The campaign used concurrent fresh CPU children on one cloud machine, so these are descriptive timings that include child startup. The live as-supplied phone upload reached a result in 2.815 s and the eligible export in 4.257 s. On the latter, JPEG and correspondence stages took 0.485 s and 1.426 s respectively. The study makes no throughput or latency guarantee under concurrent user traffic. [Raw child timings](/workspace/scratch/originscope-independent-qa/after.json) · [Live stage timings](/workspace/scratch/originscope-independent-qa/phone-results.json)

## 15. Remaining limitations

Scientific qualification is open. The core campaign contains four held-out parents and known transformations of those parents. It does not represent multiple verified modern camera pipelines, actual social platform exports, optical screen recaptures or a representative set of high-resolution native images. The correspondence support change traded sensitivity for better support semantics and fewer unmatched candidates in this cohort. The JPEG measurement did not identify a reliable compression history across benign resizing or rotation. Learned manipulation localization, camera fingerprint matching and watermark verification remain unavailable. Historical C2PA validation, production-scale security and load evaluation, larger private-workspace UI loads and real model inference remain outside the scope of the successful tests.

## 16. Prioritized next steps

1. Obtain the pinned CF-224 asset from an authorized source reachable by the cloud or through approved offline staging. Verify its digest and qualify a compatible CPU runtime for this Linux deployment. Run the corrupt-weight check and all four real-checkpoint integrations before relying on model output.
2. Freeze a larger, rights-documented evaluation set grouped by parent and camera pipeline. Set operating criteria on a separate development set and evaluate condition-wise error rates and source-clustered intervals on the untouched final set. Include true platform exports, optical recaptures, several modern devices and matched small/low-texture correspondence cases.
3. Add independently signed C2PA fixtures for historical timestamps, revoked certificate records and competing manifests or invalid ingredients. Verify the actual SDK behavior offline before extending provenance interpretation.
4. Exercise parser resource bounds and the report/case interface at sustained realistic volume in an isolated environment. Recheck representative physical devices and other browsers before broad deployment.
