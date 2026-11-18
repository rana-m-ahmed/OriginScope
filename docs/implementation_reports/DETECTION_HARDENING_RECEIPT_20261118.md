# Detection hardening and expanded stress evaluation

The implementation is safer and its failure cases are measured. CF-224's generalization
remains unqualified. Its weights, native adapter, score direction and origin-verdict policy
are unchanged. This pass makes no report-layout changes.

## Research and implementation decisions

The [JPEG/size-bias study](https://arxiv.org/abs/2403.17608v2) shows that codec and image-size
confounds can change apparent detector performance. Both classes therefore receive identical,
frozen processing conditions in this campaign. The
[CVPR 2025 bias-free training study](https://openaccess.thecvf.com/content/CVPR2025/html/Guillaro_A_Bias-Free_Training_Paradigm_for_More_General_AI-generated_Image_Detection_CVPR_2025_paper.html)
supports semantically controlled evaluation and generator diversity. Its published results
are not evidence of this app's accuracy. No training or threshold fitting was performed.

[MIRAGE](https://arxiv.org/abs/2508.13223) and the October 2026
[WildAIGC-Bench preprint](https://arxiv.org/html/2610.28087v2) document difficult real-world
conditions and distribution gaps. The latter includes compression, screenshots and recapture.
Our bounded image-transform campaign tests several processing failures, but does not reproduce
optical recapture, social-platform pipelines or unseen-generator coverage. These remain gaps.

The [PyWavelets mathematical reference](https://pywavelets.readthedocs.io/en/latest/ref/2d-dwt-and-idwt.html)
supports a small independent Haar implementation, with exact energy and directional-pattern
oracles. Haar energy describes texture across scales. It supplies no calibrated AI/camera bands.
The [official model code](https://github.com/JeongsooP/Community-Forensics) also makes the native
Resize(256), CenterCrop(224) coverage limitation explicit. Geometric coverage now exposes that
limitation without changing the qualified processor.

Two future comparison candidates have primary release sources:
[official CF-384](https://huggingface.co/OwensLab/commfor-model-384) and
[UniversalFakeDetect](https://github.com/WisconsinAIVision/UniversalFakeDetect).
These are research candidates, not integrated or evaluated models in this release. Promotion
requires pinned weights/runtime/preprocessing, separate code and weight-license verification,
parity tests, declared resources and an independent multi-generator/camera evaluation. The current
16-parent development sample cannot select a production model or operating threshold.

## Concrete fixes

- Qualification receipts reject NaN, infinity, negative/oversized parity differences, booleans,
  numeric strings, wrong shapes and unrepresentable integers. Malformed qualification fails closed.
- Resident model identity must match every pinned ModelInfo field. Identity is rechecked after
  a restarted child. Invalid startup metadata closes the child.
- Model outputs reject booleans, invalid numeric types, nonfinite/overflowing values, negative
  latency and inconsistent sigmoid/logit pairs. Float32 rounding and saturated tails are supported.
- Protocol request IDs require actual integers, and success requires the actual boolean `true`.
- Header-only input checks bound the native resized raster to eight million pixels in parent
  and child, before the pinned adapter runs. A 16000-by-1 image could otherwise create a
  4096000-by-256 intermediate, over a billion pixels, despite a small upload. It now yields a
  typed `MODEL_RESIZE_BUDGET_EXCEEDED` stage error and no fabricated model finding.
- Deep diagnostics check cancellation and their elapsed-time budget again after native inference
  returns, and remove the temporary derivative on failure. The resident's hard per-call timeout
  remains in force. This does not claim to interrupt a native call at the exact 45-second boundary.

## New bounded forensic measurements

New `quick-v5` intents freeze `bounded-raster-v3`. Legacy v1/v2 recipes still execute unchanged.

`forensics/multiscale.py` emits three orthonormal Haar levels, each with X, Y and diagonal detail
mean-square coefficients and energy fractions. The native center region is at most 256 square,
aligned to eight-pixel origins, with dimensions divisible by eight, no padding and no resize.
Zero input variance and insufficient dimensions remain explicitly undefined/unmeasured. There
is no interpretation as sensor PRNU, tampering localization or AI probability.

The same technical finding includes projected model crop geometry: resized dimensions, the
224-square crop, its geometric projection into the encoded image, area fraction and whether
the short edge is upscaled. Resampling mixes neighbors, so the projection is not an exact
receptive field or attribution mask. Geometry describes the recipe, not proof that a model ran.

Full recipes, reference IDs and measurements are retained in analysis/report JSON. The existing
PDF layout is untouched for the later planning pass requested by the user.

## Expanded actual-checkpoint evaluation

The plan and script hash were frozen before this campaign's scores. Sixteen previously inspected,
rights-documented development parents (eight camera, eight generated by one tool family) produce
**208 dependent variants across 13 conditions**. Each class receives the same normalization and
processing. Conditions cover JPEG 4:4:4, heavy 4:2:0, double JPEG, WebP, 64px thumbnails, blur,
sharpening, small deterministic noise, gamma, grayscale, cropping and borders.

All 208 actual predictions completed. All sixteen parents also completed the normal API and
worker Deep flow, with new versioned technical findings and original-byte checks. Two selected
report bundles passed byte/reference verification and retained two pages. Raw images, checkpoints,
capability tokens and image-bearing development reports stay under ignored local `.data`.

The [condition table](detection-hardening-20261118/condition-results.md) exposes failures. At the
predeclared, **test-only, uncalibrated cutoff 0.5**, baseline RGB PNG detects 3/8 generated images,
heavy and double JPEG detect 0/8, and light noise falsely flags 2/8 camera images. Grayscale AUROC
is 0.531 on this tiny sample. These are development stress observations, with only eight parents
per class, not deployment error-rate estimates. No cutoff was fitted, promoted or installed.

The existing inconclusive/declaration-scoped verdict remains necessary. Additional texture metrics
cannot repair this classifier's demonstrated domain shift by voting or arbitrary weights.

## Verification and reproducibility

Machine-readable plan, observations, condition metrics and final checks are in
`detection-hardening-20261118/`. New tests exercise numeric/identity/protocol corruption, pathological
aspect ratios, actual native crop dimensions, known Haar patterns, energy conservation, brightness
invariance, zero-variance/small inputs, legacy recipes and derivative cleanup on late cancellation/deadline.

Final local regression: **175 backend tests passed with the qualified real model enabled**,
including fifty additional cases since the preceding report revision. **40 browser tests passed**
across 360, 768, 1024 and 1440px, with zero skips or flaky cases. Ruff, OpenAPI export, generated
TypeScript contracts, typecheck and production build passed. Both Python environments passed
dependency checks. One existing Starlette/httpx deprecation warning remains in pytest.

Run the full regression with `ORIGINSCOPE_TEST_REAL_ML=1` under `.venv-ml`. Run
`python -m scripts.evaluate_detection_robustness --prepare` before `--run` only in a fresh campaign
root with the retained parents available. Completed campaign results are immutable. Repeating a
campaign requires a new root and plan. This script is local engineering QA, not a public accuracy benchmark.
