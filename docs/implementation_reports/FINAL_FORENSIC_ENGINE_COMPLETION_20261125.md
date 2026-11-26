# OriginScope forensic engine evaluation

25 November 2026 · CPU Deep inspection · Experimental release

## 1. Executive summary

**Repeated-region search recovered 77 of 342 planted pairs, up from 69. Its precision fell from 92% to 81%.** The new measurements help a reviewer find small matching areas. They provide little evidence about the full extent of a large edit. In 19 rotated and 19 recompressed 42-pixel examples, the new method found one of each. Both came from the same camera image.

**JPEG grid recovery improved from 5/38 to 9/38 known shifts.** Neither version returned an incorrect phase on the 38 positives or a shifted phase on the 190 controls. Those controls share just 19 parents. On most known shifts the correct product response was still an inconclusive or unsupported result. Both selected enhancements met their frozen engineering gates and are enabled only as experimental Deep inspection findings. The AI origin decision receives zero votes from them. [Performance chart](engine-20261125/holdout-results.pdf) · [Statistics](engine-20261125/statistics.json)

## 2. Repository audit

The starting checkout was branch `work`, commit `12ac68197aac2de2f47166f51bb8d4e56a06ce45`, with earlier UI, reporting, worker and forensic changes already in the working tree. The previous reliability implementation was part of that working tree. The freeze records the exact file bytes used for comparison. The API persists the selected methods in analysis configuration. The leased worker invokes a bounded child on the immutable original. Findings carry the analysis, evidence, original digest and configuration digest. The renderer builds the reader document from the stored snapshot. No database schema or provenance policy change was necessary in this pass. [Freeze](engine-20261125/freeze.json) · [Worker](../../services/worker/pipeline.py) · [API configuration](../../services/api/app/analysis.py)

## 3. Existing implementation reproduction

The fresh backend baseline passed 227 tests with six optional model/runtime skips. Re-executing the earlier final split produced 458 individual child observations on nine parents. Version 3 correspondence recovered 8/9 exact 42-pixel pairs and 54/117 pairs overall. Version 2 recovered 0/9 and 24/117. Both reported four candidates on 18 benign views, all from the grass parent. Both missed every rotated and recompressed 42-pixel copy. The conservative v4 JPEG assessment recovered 2/18 shifts, both on Jolla, with zero false phases on 81 controls. The preceding raw-minimum comparator produced 17 misleading control phases. These nine parents were already known and excluded from the new final cohort. [Prior campaign](FORENSIC_RELIABILITY_20261125.md) · [Replay, including all earlier crop rejections and misleading phases](engine-20261125/baseline-replay.json)

A supplementary replay ran the selected recipes on all 229 inputs from this older cohort. They preserved 8/9 exact 42-pixel localizations, recovered 4/9 rotated and 3/9 recompressed 42-pixel pairs, localized 61/117 pairs overall, and again returned four candidates on the two grass views. JPEG recovered 4/18 phases with zero false shifts on 81 controls. These retrospective results use a known cohort and are reported separately from the 19 fresh parents. [Current recipes on the older cohort](engine-20261125/prior-cohort-current.json)

## 4. Literature and algorithm comparison

The evaluation used published algorithms, author implementations and independently written comparators. The proxy returned HTTP 403 on the requested publisher PDFs and DOI routes, including a retry with network approval. Full-text verification of every cited paper and replication of its published accuracy remain incomplete. The analysis below distinguishes what was inspected and run. The validation images and measured numbers throughout this report belong to OriginScope.

| Method and primary source | Input, assumptions and computational cost | Evaluation and decision |
| --- | --- | --- |
| Lowe, *Distinctive Image Features from Scale-Invariant Keypoints*, IJCV 2004. Alcantarilla et al., *Fast Explicit Diffusion for Accelerated Features in Nonlinear Scale Spaces*, BMVC 2013 | Local extrema need texture and distinct neighbours. SIFT searches scale space and compares float descriptors. AKAZE uses nonlinear diffusion and binary descriptors. Keypoint budgets bound matching. | Tested OpenCV SIFT and AKAZE on the same development/validation small-copy conditions. SIFT supplied useful candidates. AKAZE needed a separate offline OpenCV 4 installation and localized none at the tested settings. |
| Lin et al., *Copy-move forgery detection using Regional Density Center clustering*, JVCIR 2024 | Regional feature density and transformation coherence address poor coverage in smooth regions. Several features from one physical location can inflate support. | Tested lower contrast, per-tile quotas, displacement neighbourhoods and unique spatial support. The diagnostic implementation measures those ideas. Exact replication of the regional density center algorithm remains unverified. |
| Cozzolino, Poggi and Verdoliva, ICIP 2014 / IEEE TIFS 2015, dense-field copy-move detection | Neighbouring true correspondences tend to have coherent displacements. Approximate propagation and randomized search reduce exhaustive patch comparisons. Low-order Zernike magnitudes reduce orientation sensitivity and discard directional detail. The field costs memory proportional to lattice size × descriptor size. | Inspected the published method description and an independent implementation. Ran bounded RGB, Zernike, first-order field propagation and DCT comparators. None contributed a correctly localized pair in the tested dense configurations. |
| Novozámský and Šorel, *Detection of copy-move image modification using JPEG compression model*, Forensic Science International 2018 | Registered, unwarped patches under a known JPEG encoding allow coefficient consistency checks. A quantization interval overlap is only a necessary consistency condition under the simplified common-coefficient model. | Tested an independent, restricted interval-overlap comparator on registered 8×8 blocks. Unrelated patches often passed individual coefficient checks. Full paper derivation was inaccessible. Omitted from the deployed decision. |
| Nikoukhah et al., CVPR Workshops 2019 / IPOL 2021, ZERO | Counts transform zeros over grid candidates, using a statistical false-alarm model for spatial votes. Strong current JPEG quantization can dominate a weaker earlier grid. | Built the authors' C code and ran it on full decoded RGB. It found the current grid for all six shifted exports. Its dominant-grid output answered a different question from recovery of the previous phase. |
| Grompone von Gioi and Nikoukhah, *Local JPEG Grid Detector via Blocking Artifacts*, IPOL 2020 | Local blocking differences and statistically meaningful votes require observable block edges. Strong scene edges and later encodings can obscure earlier grids. | Built and ran the authors' GOD code. It identified the earlier phase in one of six shifted cases. The application uses an independently written, bounded boundary measurement. |
| Bianchi and Piva, *Image Forgery Localization via Block-Grained Analysis of JPEG Artifacts*, IEEE TIFS 2012 | Aligned and nonaligned quantization require different statistical models. Primary quantizer, alignment, content and processing history matter. Likelihood over many blocks costs more than reading headers. | Inspected MATLAB aligned and nonaligned code, including quantizer recovery and per-block likelihood. Compared independent aligned histogram and nonaligned residual models. No calibrated double-compression decision emerged. |
| Iakovidou et al., *Content-aware detection of JPEG grid inconsistencies for intuitive image forensics*, JVCIR 2018 | Content filtering, local grid evidence and postprocessing are important near gradients or weak texture. Grid inconsistencies alone cannot determine their cause. | Inspected CAGI's MATLAB tiling, block statistics and map filtering. Tested bounded content-normalized windows. Declined a local manipulation mask. |

The OpenCV SIFT runtime is already pinned. The AKAZE reference implementation is BSD-licensed. ZERO and GOD are AGPLv3-or-later and ran as isolated offline references. The MATLAB collection has algorithm-specific licences. CAGI's own README specifies Apache 2.0, and the Bianchi–Piva routines require the MATLAB JPEG Toolbox. No upstream C, MATLAB, Python reference implementation, model weight or benchmark image was copied into the deployed worker. Dataset and protocol differences prevent transferring a paper's accuracy or calibrated false-alarm rate to these recipes. [SIFT](https://doi.org/10.1023/B:VISI.0000029664.99615.94) · [AKAZE authors](https://github.com/pablofdezalc/akaze) · [Lin](https://doi.org/10.1016/j.jvcir.2024.104221) · [Dense method](https://grip-unina.github.io/CMFD/) · [Quantization constraint](https://doi.org/10.1016/j.forsciint.2017.11.031) · [ZERO, pinned](https://github.com/tinankh/ZERO/tree/f0fd24d58e51f69297f9981b6aa7d584e0d8ddcf) · [GOD, pinned](https://github.com/tinankh/GOD/tree/fdd1ed7ae51ebebe2b86aa76a1b66446d77b5f37) · [Bianchi and Piva](https://doi.org/10.1109/TIFS.2012.2187516) · [MATLAB implementations](https://github.com/MKLab-ITI/image-forensics) · [CAGI](https://doi.org/10.1016/j.jvcir.2018.05.011)

## 5. Design decisions

Before opening the final results we froze two selection rules. A correspondence refinement had to recover transformed pairs without adding benign candidates. A JPEG refinement had to increase exact phase recovery without adding a false phase. Both passed in this cohort. The precision loss on edited images, the small gain and the narrow sample rule out promoting either method to an independent classifier. The production investigation interface presents individual observations in Deep inspection. The original versioned worker methods still serve historical jobs. [Acceptance rules and implementation hashes](engine-20261125/freeze.json) · [Dispatcher](../../services/worker/forensics/engine_cpu.py)

## 6. Copy-move implementation

`geometric-correspondence-v4` starts with v3 coarse SIFT geometry and native exact luma patches. When capacity and image size allow, up to 2,400 native-scale SIFT features propose reciprocal matches with a 0.73 ratio against spatially distinct competitors. A second pair must lie 7–36 pixels away and agree within 1.8 pixels of the proposed similarity transform. Four textured quadrants in a warped 25×25 sample require individual normalized correlations of at least 0.92 and a mean of at least 0.97. A repeat extending into a sampled surrounding patch, incomplete surrounding context, or missing texture prevents this compact-support claim. There are at most 160 proposals and three reported pairs. The new stage records measured polygons, point pairs, affine coordinates and correlations. Natural repetition, overlapping detections and unobserved edit boundaries remain possible. Neither side is identified as the original. [Warped-patch verification](../../services/worker/forensics/local_matches.py) · [Existing correspondences and overlap suppression](../../services/worker/forensics/copy_move.py)

## 7. JPEG implementation

`jpeg-coefficients-v5` retains encoded coefficients, quantization tables, component sampling, local aligned-hypothesis measurements and the v4 four-window DCT assessment. A second route tests four windows on 8-pixel-aligned origins. It compares a boundary gradient with its two neighbours, suppresses high-gradient and weakly active samples, and requires at least 64 eligible values per phase per axis. The two nonzero axes must each have a peak and margin of at least 0.015. Three windows must agree, and the center DCT probe must independently select the same phase from a complete 64-cell measurement. These observations share image content and do not define a calibrated probability. The fallback excludes single-axis shifts. An already accepted v4 phase takes precedence. [Boundary measurement](../../services/worker/forensics/grid_evidence.py) · [Coefficient and grid probe](../../services/worker/forensics/compression.py)

| Question | Evidence the app can show |
| --- | --- |
| Is this file currently a JPEG? | Observed file format and encoded component data. A JPEG stage can be inapplicable for other containers or absent luma. |
| Was it saved twice on an aligned grid? | Measured coefficient patterns under candidate quantizers. A reliable save count and primary quality remain unknown. |
| Was it saved twice on a nonaligned grid? | A corroborated earlier-grid candidate may support examination. The double-compression history stays inconclusive. |
| Where is a possible earlier grid? | An offset (x, y) modulo eight from the encoded top-left pixel. The two controlled crop offsets (3, 5) and (1, 6) correspond to phases (5, 3) and (7, 2). |
| How far was it cropped? | Absolute displacement requires independent registration or an anchor. Many displacements produce one phase. |
| Was a particular region manipulated? | Spatial differences can be measured. A local manipulation mask and qualified local grid-inconsistency classifier are unavailable. |

## 8. Datasets and licences

Development used two previously studied source images and validation used four. The original nine final parents were replayed separately. The new final manifest contains **19 different source files**. Fifteen were collected from the pinned CC BY-SA 4.0 EXIF sample archive. Thirteen of those have a long side of at most 100 pixels. Four scikit-image sources cover a clock, cell, retinal detail and a binary horse silhouette, with public-domain or CC0 rights recorded per file. Normalizing tiny images to a larger canvas preserves their limited original detail. The camera samples' prior editing histories, photographer independence and device-native status have not been independently authenticated. Distinct SHA-256 and a standardized thumbnail correlation screen against the earlier parents reduced obvious duplication. That screen cannot prove scene independence. [Final file attribution, sizes, URLs and digests](engine-20261125/sources.json) · [Previous parent assignments](forensic-reliability-20261125/manifest.json)

CoMoFoD and MICC official routes were unavailable through the proxy and their actual rights and annotation quality could not be verified. COVERAGE restricts use to noncommercial research. It was excluded from product evaluation. The Open Images manifest and alternate image hosts were also inaccessible. The requested preliminary 300-original benign target was not reached. [CoMoFoD](https://www.vcl.fer.hr/comofod/comofod.html) · [COVERAGE terms](https://github.com/wenbihan/coverage) · [MICC](https://www.micc.unifi.it/resources/datasets/micc-f220/)

## 9. Experimental protocol and reproduction

Each of 19 parents generated 20 correspondence and 13 JPEG inputs. Both frozen recipe versions received the same bytes for **1,254 fresh child executions on 627 distinct parent/condition combinations**. All derivatives of a parent remain in the same partition. Rectangular source and destination footprints, per-input digests, operation parameters, seed 417, software and hardware identify each fixture. Rotation is bounded within the pasted square. Overlap counts the union for pixel evaluation. A simulated screenshot export is a resized framed raster, not an independently acquired display recapture. The 19 mixed-grid examples have no single global answer and are excluded from known-phase accuracy. For camera JPEG parents the known labels describe processing after normalization. They do not characterize every earlier save of the original.

A pair counts once when both unordered boxes match a single annotation with IoU ≥0.15. Pixel scoring covers measured exact-patch samples and sampled warp polygons. Sparse keypoints supply no pixel mask. Annotated rectangles encode the intended pasted footprint, including padding, and these mask scores therefore describe sampled coverage rather than segmentation quality. Parent bootstrap draws were shared across recipes. No threshold was adjusted after final evaluation. Additional radius, feature-density and full-resolution dense diagnostics used the old validation parents only. [Generator and paired runner](../../scripts/forensic_experiments/holdout.py) · [Transformation recipes](../../scripts/evaluate_forensic_reliability.py) · [Statistics](../../scripts/forensic_experiments/statistics.py)

From the repository root, with the optional forensic requirements installed, execute these commands in an isolated experiment directory. The first command downloads or verifies the public inputs against the manifest. The next two produce measurements and statistics without running an API or touching a workspace database.

```bash
.venv/bin/python -m scripts.forensic_experiments.prepare docs/implementation_reports/engine-20261125/sources.json /tmp/originscope-engine-experiment
.venv/bin/python -m scripts.forensic_experiments.holdout docs/implementation_reports/engine-20261125/sources.json /tmp/originscope-engine-experiment
.venv/bin/python -m scripts.forensic_experiments.statistics /tmp/originscope-engine-experiment /tmp/originscope-engine-summary
```

The earlier manifest and evaluator generate the development and validation variant directories consumed by `compare`, `quantization` and `ablation`. To reproduce the published-grid comparison place the pinned authors' `zero` and `god` executables under `ZERO/` and `GOD/` inside the experiment directory. They received full RGB PPM inputs, GOD used window parameter 128, and no AGPL binary is required by the app. [Observation rows](engine-20261125/observations.jsonl.gz) · [Full measurements](engine-20261125/raw-measurements.jsonl.gz) · [Development and validation records](engine-20261125/development-validation.json.gz)

## 10. Ablations

| Comparison on earlier development/validation images | Result and implication |
| --- | --- |
| Sparse extractor and matching | Across 24 inputs, 900-feature mutual SIFT localized 6 of 6 returned pairs. At 2,400 features the values were 7/8. Relaxing the ratio to 0.85 gave 9/10 and removing reciprocity gave 11/12. AKAZE gave 0/2. Chose conservative reciprocity on the small selection set. |
| Minimum support and surrounding texture | Single-site proposals returned nine candidates on 12 benign views. Two-site geometry alone returned five. Requiring sampled surrounding context reduced this to zero. The selected stage alone localized two rotated and two recompressed 42-pixel cases in validation. |
| Regional density and clustering | On 20 old validation images, contrast 0.012 and a 36-pixel cluster with two distinct sites localized 8 of 22 candidates, including two candidates on pristine inputs. Requiring four sites gave 7/16. A 64-pixel radius gave 8/24. A quota of 32 responses per 96-pixel tile lowered the comparable result to 3/10. Translation clustering alone was insufficient. |
| Dense and hybrid | Half-resolution, stride-four RGB and Zernike descriptors with 8- and 16-pixel support returned no qualifying pair across 24 inputs. Extra first-order Zernike propagation added none. DCT-16 produced three unmatched pairs. Full-resolution Zernike-8 added no candidates on 20 validation images. Pooling it with sparse produced the same 10 localizations in 12 proposals before and after suppression, including two overlapping detections. |
| JPEG-dependent patch check | All six known registered, exact JPEG translations had 100% coefficient-interval overlap. Unrelated control blocks had 74.7–91.2% overlap at the coefficient level. Assumptions fail for added noise, contemporary transformations or unknown registration. Remains offline. |
| Published grid detectors | ZERO gave current phase (0, 0) for all 30 controls and six known shifts. GOD gave the current grid on 29 controls, no grid on one, and the earlier phase on one of six shifts. A published dominant-grid detector can correctly detect the current encoding and miss the earlier grid. |
| Earlier-grid corroboration | On 12 known shifts in the development/validation set, four-window DCT alone recovered one. Boundary margins 0.010 and 0.015 both recovered three with center corroboration and no added false phase. At 0.025 recovery fell to one. Selected 0.015 before the holdout. |
| Aligned and nonaligned models | Held-out block mean log ratios favoured the idealized aligned double model on all six 55→90 exports (0.342–0.892). On 90→55 exports the range was −0.243 to 0.035. A rotated control also scored above zero. The nonaligned wrapped-lattice model changed its ranking with the proposed step and content. Neither supplies a qualified double-save threshold. |

Counts above refer to the indicated sample and configuration. Extra diagnostic timings include shared feature preparation or overlapping computation and should not be summed into a production latency. [Ablation summaries](engine-20261125/ablation-summary.json) · [Offline algorithms](../../scripts/forensic_experiments/compare.py) · [Quantization comparators](../../scripts/forensic_experiments/quantization.py) · [Additional validation-only diagnostics](../../scripts/forensic_experiments/ablation.py)

## 11. Per-condition metrics

Each row uses 19 source images. The two-copy condition contains 38 annotated pairs. Precision includes all unmatched or duplicate candidates.

| Copy condition | Annotated pairs | Previous localized | Current localized | Current candidates |
| --- | ---: | ---: | ---: | ---: |
| Exact, 24 pixels | 19 | 1 | 1 | 1 |
| Exact, 42 pixels | 19 | 9 | 9 | 9 |
| Exact, 64 pixels | 19 | 11 | 11 | 11 |
| Exact, 104 pixels | 19 | 12 | 12 | 15 |
| 42 pixels, lower-texture source | 19 | 5 | 5 | 5 |
| 42 pixels in 1,456×1,088 frame | 19 | 0 | 0 | 1 |
| Rotated 42 pixels | 19 | 0 | 1 | 1 |
| Recompressed 42 pixels | 19 | 0 | 1 | 2 |
| Recompressed 104 pixels | 19 | 6 | 6 | 9 |
| Contrast and brightness change, 104 pixels | 19 | 6 | 6 | 11 |
| Blur, 104 pixels | 19 | 8 | 8 | 11 |
| Two equal-displacement copies | 38 | 9 | 9 | 10 |
| Scale | 19 | 0 | 2 | 2 |
| Affine warp | 19 | 0 | 1 | 1 |
| Scale, affine warp and double export | 19 | 0 | 1 | 1 |
| Added noise | 19 | 1 | 2 | 2 |
| Overlapping pair | 19 | 1 | 2 | 2 |
| Pristine normalized / ordinary export / as supplied | 0 | 0 | 0 | 0 / 0 / 1 |
| **Total** | **342** | **69** | **77** | **95** |

Pair precision, recall and F1 were 92.0%, 20.2% and 33.1% for the previous recipe, and 81.1%, 22.5% and 35.2% for the new one. Mean IoU on the matched annotation's source/destination sides changed from 0.674/0.674 to 0.632/0.630. Of 323 edited views, 87 had any candidate and 74 had a correctly localized pair, versus 69 and 66 previously. The measured pixel support covered 139,174 annotated pixels with 10 pixels outside and 2,681,243 annotated pixels unmarked. Previous counts were 114,906, 0 and 2,705,511. Pixel precision/recall/F1/IoU changed from 100%/4.07%/7.83%/4.07% to 99.99%/4.93%/9.40%/4.93%. High sampled-pixel precision coexists with poor coverage of edit boundaries.

| JPEG condition | Previous correct phase | Current correct phase | Current inconclusive | Current unsupported |
| --- | ---: | ---: | ---: | ---: |
| Known phase (5, 3) | 2/19 | 2/19 | 10 | 7 |
| Known phase (7, 2) | 3/19 | 7/19 | 6 | 6 |
| Single export, 4:2:0 / 4:4:4 | — | — | 16 / 16 | 3 / 3 |
| Aligned 55→90 / 90→55 | — | — | 10 / 11 | 9 / 8 |
| Resize / repeated resize and export | — | — | 16 / 14 | 3 / 5 |
| Rotate 90° / 12° | — | — | 10 / 0 | 9 / 19 |
| Triple aligned / simulated screen export | — | — | 10 / 15 | 9 / 4 |
| Mixed local history, global truth unknown | — | — | 10 | 9 |

All 247 JPEG fixtures had readable encoded measurements. Neither recipe emitted a false shift on the 190 known controls. Across the 228 inputs with a known global answer, **usable shifted-phase coverage was 5/228 (2.2%) versus 9/228 (3.9%)**. Conditional observed error was 0/5 versus 0/9. History classification and absolute offset accuracy are unscored because the app makes neither decision. Local-mask accuracy is undefined. [All condition counts, timing, rates and intervals](engine-20261125/statistics.json)

## 12. Statistical uncertainty

Four thousand paired bootstrap resamples drew whole parents with replacement, retaining every derivative. Current 95% intervals were 68.1–91.7% for pair precision, 13.2–32.7% for recall, 22.2–47.1% for F1, and 10.5–39.5% for phase recovery. The paired precision difference interval was −23.9 to −2.3 percentage points. The recall difference interval was 0.0 to +5.8 points. The F1 difference interval included zero. The parent-level exact McNemar comparison of any rotated/recompressed 42-pixel recovery had one gain, zero losses and two-sided p=1. For any known grid recovery, four parents gained and none lost, p=0.125. Holm-adjusted values for these two comparisons were 1 and 0.25. These parent-level outcomes differ from per-view sensitivities. Selection gates were engineering criteria, not significance tests.

Individual-condition Wilson intervals are provided in the JSON. For example, 1/19 recovered small rotated copies gives 0.9–24.6%, and 7/19 correct (7, 2) phases gives approximately 19.1–59.0%. For zero control false phases, a bootstrap cannot create events. The one-sided exact 95% upper bound for **at least one false phase per parent on the control battery** is 14.6% under independent parent sampling. Likewise one benign copy candidate in 19 parents has a two-sided Wilson interval of 0.9–24.6%. Zero observed conditional phase errors in nine accepts gives limited information, particularly because some accepts share a parent. Parent representativeness is a larger uncertainty than rounding. [Paired tests and per-condition intervals](engine-20261125/statistics.json) · [Control bounds](engine-20261125/ablation-summary.json)

## 13. False positives and duplicate suppression

The one candidate among 57 benign views came from the as-supplied Reconyx camera image, for both versions. Its unknown history means it is an operational false candidate against the no-planted-edit label. The normalized and ordinary-export controls returned zero each. The earlier grass controls demonstrate how two related exports of one repeating scene can dominate a false-positive count.

The new recipe returned **20 extra proposals and eight extra one-to-one localizations**. Retrospective inspection found that the centers of both sampled patches lay within the two annotated regions in all 20. Eleven fell below the fixed 0.15 two-box IoU threshold, often because a compact sample covered little of a 104-pixel edit. Nine cleared the threshold, including one duplicate on the recompressed Reconyx example. All 12 unmatched or duplicate additions remain charged against precision. Separate genuine copies retained the same 9/38 localizations in the equal-displacement condition. The deterministic regression also recovers two separate synthetic copies with identical displacements. Those tests establish neither universal suppression correctness nor reliable discrimination of similar natural objects. [Per-image observations](engine-20261125/observations.jsonl.gz) · [Sampled geometry](engine-20261125/raw-measurements.jsonl.gz)

## 14. False negatives

The current correspondence recipe missed 265/342 annotated pairs. It missed all 19 large-frame small copies, 18/19 rotated 42-pixel copies and 18/19 recompressed 42-pixel copies. The two newly recovered small transformed examples share the same Reconyx parent. Low native detail after upsampling, insufficient distinctive geometry and conservative sample verification are plausible causes. The records support counting misses, not assigning a unique cause to every missed copy.

The new JPEG recipe abstained on 29/38 genuine shifts. Thirteen had conflicting window phases, 13 insufficient active coefficients, two near-tied minima and one a current-grid minimum. In the older 16 missed positive crops, both offsets in astronaut, Chelsea, coffee, Canon and Nikon had disagreeing windows. Both camera-image offsets had insufficient active coefficients. Both grass offsets had near ties. Rocket had one near tie and one disagreement. These are recorded rejection reasons; the unobserved history of an ordinary upload cannot be inferred from them. [Per-window diagnosis of the earlier 16 misses](engine-20261125/baseline-replay.json) · [New per-image results](engine-20261125/observations.jsonl.gz)

## 15. CPU performance and memory

Three independent benchmark children ran concurrently on an AMD EPYC 9V74 host. Each cell below reports median / 95th percentile. Wall time starts immediately before invoking the method in the benchmark child. CPU time is cumulative process CPU including module startup. RSS is process high-water memory including inherited/runtime costs. These timings do not include upload, queue wait or PDF generation and are unsuitable for estimating end-to-end service throughput.

| Recipe | Wall seconds | CPU seconds | Peak RSS, MiB |
| --- | ---: | ---: | ---: |
| Correspondence v3 | 0.295 / 0.609 | 0.511 / 0.759 | 139 / 298 |
| Correspondence v4 | 0.469 / 0.827 | 0.650 / 0.902 | 145 / 298 |
| JPEG v4 | 0.227 / 0.405 | 0.382 / 0.481 | 91 / 159 |
| JPEG v5 | 0.233 / 0.383 | 0.391 / 0.465 | 91 / 159 |

For v4 correspondence, median wall time was 0.493 s on 704×544 exact42 and 0.683 s on 1,456×1,088 large-frame42. The added warp path stops above one megapixel or a 1,200-pixel side. The latter condition therefore exercised earlier branches. Maximum observed RSS was 304.2 MiB. The service admits Deep CPU images up to eight megapixels, 8,192 pixels on a side and a 64-pixel minimum side, with a 15-second child deadline and a 64 KiB output cap. Largest raw observation in the campaign was 57,525 bytes. One 59-pixel-wide source was evaluated directly as supplied in the method comparison. The real service would skip that native input at admission. CPU accounting and cache behavior vary by host. [Per-condition cost distributions](engine-20261125/statistics.json) · [Environment](engine-20261125/qa.json)

## 16. Frontend and report verification

Two independent live uploads traversed the API, worker, reader and PDF/JSON/ZIP exports. Each returned the original submitted bytes to its authorized reader. Repeated analysis/report requests with the same idempotency key resolved to the same object. Export bytes and SHA-256 headers were stable across downloads. Offline ZIP verification passed, the full findings and stage ledger agreed with the live responses, and unauthorized artifact access was denied. Both investigations showed **Unclear**. The PNG correctly skipped the JPEG stage. The accepted JPEG phase (5, 3) appeared in its two-page A4 PDF alongside the unknown absolute crop distance.

The workbench checks the authorized sanitized preview's digest before drawing candidate boxes, sampled polygons and point links. It maps EXIF-oriented previews back to encoded coordinates. A live EXIF 6 fixture verified the inverse transform. The JPEG diagram placed the accepted phase at the measured coordinates within an 8×8 domain, and the four corner measurements came from the finding. A separate portrait workflow verified boxes within 0.9 display pixels at 320, 390, 768 and 1,440 pixels, keyboard focus, no horizontal overflow, scoped axe checks, nine actual timeline stages and a downloadable report. The JSON and ZIP retain the raw measurements and content digests for offline verification. [QA receipts](engine-20261125/qa.json) · [JPEG diagram](../../apps/web/components/jpeg-grid-view.tsx) · [Correspondence overlay](../../apps/web/components/correspondence-view.tsx)

## 17. Database integrity

The original `.data/originscope.sqlite3` retained SHA-256 `05eac36fc8441922e27a07f9fd6bcbb2f945bba690da12d28150800831f15ab9`. An immutable, read-only connection returned `ok` for SQLite quick check and zero foreign-key violations. All six investigation snapshots reproduced their stored reader documents. Five READY reports had valid stored PDF and JSON hashes. The sixth was already in ERROR and had no stored exports. All three original content-addressed blobs matched their filenames. Six evidence rows, six analyses and eight recorded migrations remained. Live QA used a separate database. [Integrity receipt](engine-20261125/integrity.json)

## 18. Application test results

| Check | Observed result |
| --- | --- |
| Backend baseline and final | 227 passed before this increment. **231 passed** after four specific regression tests. Six skipped due to optional ML assets/runtime. One pre-existing Starlette test client deprecation warning. |
| Production frontend | TypeScript check and Next production build passed. **48 Chromium tests passed** on four project viewport profiles. |
| Targeted live and export QA | Two complete upload-to-verified-export flows, live accepted-phase diagram, EXIF 6 correspondence, four responsive widths, keyboard and scoped accessibility checks passed. |
| Failure paths and evidence handling | Existing suite exercised invalid uploads and limits, duplicate uploads and parallel refcounts, failed parsers, missing/corrupt artifacts, original digest mismatch, bounded worker losses, retries and report access control. New regressions cover conflicting/insufficient phase agreement, historical recipe dispatch, weak/incomplete warp evidence and original orientation. These checks cover observed code paths and do not constitute independent security certification. |
| Source quality and runtime | Ruff and diff whitespace checks passed. The preview reports SQLite ready, worker live and CF-224 unqualified. The six skips cover real inference, optional torchvision or qualified model execution. |

During integration the first service startup exposed an import of a helper from the wrong module. The import was corrected and both complete suites reran against the working build. A separate smoke test initially matched two instances of the same status text, and its assertion was scoped to the stage being tested. A pre-release TypeScript render condition was corrected before the successful final build. [QA receipt](engine-20261125/qa.json) · [New regressions](../../services/api/tests/test_engine_completion.py)

## 19. Known limitations

The 19 final sources include 13 very small thumbnails, an instrument image, medical/scientific samples and a binary silhouette. They provide engineering diversity but insufficient camera, photographer and editing-pipeline diversity for population estimates. File-level separation does not guarantee independent acquisition. Only two nonzero two-axis crop phases were held out. Single-axis shifts, the remaining residues, real social-network transcodes, physical screen recapture and independently annotated human edits require further study. Older JPEG history can survive an earlier processing pipeline. A bounding box can include unmodified pixels. The sparse support display cannot reconstruct an editing mask or establish copy direction. The extra native search also increases correspondence latency. The entire test set is now used and must be treated as known in future tuning.

## 20. Qualification decisions

| Capability | Implementation and product status |
| --- | --- |
| Current JPEG encoding and coefficient data | Implemented, tested and available on applicable inputs. Format describes these bytes. |
| Compact warped correspondence and prior grid candidates | Implemented, benchmarked and enabled as **experimental** in Deep inspection. Small controlled gains meet the engineering gates. Neither has independent real-world qualification. |
| Dense fields, tile quotas, blocking/zero-count reference detectors, interval and statistical history comparators | Experimentally evaluated offline. None selected as a separate deployed classifier. |
| Source/destination attribution, local manipulation mask, absolute crop without a registered reference | Unsupported claims. No classification or estimated crop distance is emitted. |
| JPEG analysis on PNG or an unavailable luma component | Not applicable. Missing dependencies, inadequate data or weak agreement remain explicit. |
| AI origin | The existing integrity-validated, trusted signed-declaration policy governs its scoped verdict. JPEG, geometry, sample correlations and experimental detectors cannot promote a verdict. CF-224 is unavailable in this environment. |

## 21. Remaining blockers

Independent qualification requires more licensed, source-diverse benign originals and externally annotated edits, a wider phase and transformation distribution, and blind evaluation after decisions are frozen. The larger corpus, restricted external papers/datasets, and missing official CF-224 weights are specific outstanding limitations. No candidate threshold was relaxed and no substitute model output was introduced to fill these gaps. Engineering QA passed for the enabled experimental paths. [Frozen versions](engine-20261125/freeze.json) · [Held-out measurements](engine-20261125/observations.jsonl.gz) · [Chart](engine-20261125/holdout-results.pdf)
