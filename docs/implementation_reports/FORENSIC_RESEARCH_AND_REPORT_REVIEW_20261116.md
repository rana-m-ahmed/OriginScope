# Forensic research and report review

Reviewed 16 November 2026. Scope: improve OriginScope's useful evidence, engineering reliability and reader comprehension after the controlled CF-224 campaign. This is an implementation-oriented literature review, not a systematic meta-analysis or a new claim of detector accuracy.

## Decision

Ship stronger processing diagnostics, explicit uncertainty and source-linked explanations. Keep the qualified CF-224 checkpoint unchanged. Improve Deep inspection so it tests the 4:2:0 JPEG processing that exposed misses in our campaign. Do not combine descriptive measurements into an invented authenticity score.

The earlier [local evaluation](image-evaluation-20261116/EVALUATION.md) remains negative evidence for reliable binary detection: sixteen parent images, substantial recompression sensitivity, no independent calibration. More measurements do not erase those results. This update targets diagnostic coverage and report robustness; new independent classification accuracy has not been demonstrated.

## What the primary research supports

1. **Compression can masquerade as origin.** Grommelt et al. show that image-size and JPEG differences in datasets can become detector shortcuts. Our implication is to retain codec/size controls and expose processing sensitivity. It does not justify classifying a file as generated from its JPEG tables, dimensions or blockiness. [Fake or JPEG?, arXiv v2](https://arxiv.org/abs/2403.17608v2).

2. **Transmission and re-digitization need their own evaluation.** Li et al.'s RRDataset examines scenario shifts, repeated social sharing and re-digitization, rather than only clean benchmark inputs. OriginScope's JPEG/resizing probes address a small processing slice; screenshots, photographs of screens and many platform pipelines remain outside the demonstrated coverage. [RRDataset, ICCV 2025](https://arxiv.org/abs/2509.09172v1).

3. **Training diversity helps, but is not a universal guarantee.** Community Forensics studies detector training across diverse generators. Its paper is the rationale for the existing model, not evidence that this deployment handles every modern generator or camera workflow. Preserve upstream/native preprocessing and assess the qualified checkpoint on sealed, source-matched data before releasing any operational threshold. [Park and Owens](https://arxiv.org/abs/2411.04125).

4. **Recent independent evaluations still report deployment gaps.** Ren et al.'s October 2026 revised preprint evaluates multiple released checkpoint variants across different datasets and reports unstable rankings and training-domain effects. This argues for evaluating candidates against the intended threat model, rather than adding the most recently advertised model to an ensemble. Its findings have not been independently reproduced here. [Out-of-box evaluation, v2](https://arxiv.org/abs/2602.07814v2).

5. **Full-image synthesis and local generative editing are different targets.** DailyBench's October 2026 revision separates full synthesis from object-level manipulation and reports generalization gaps. A whole-image detector must not be marketed as a localization tool or as a reliable way to find every generative edit. Dataset terms, label ancestry and split eligibility require a separate audit before any use here. [DailyBench, v6](https://arxiv.org/abs/2607.24016v6).

6. **Neural compression is another confound, not the same as ordinary JPEG.** Cannas et al. examine JPEG AI artifacts that can interfere with forensic detectors. We do not decode JPEG AI or equate that paper's findings with this app's ordinary JPEG measurements. It reinforces the need to name the codec and avoid attributing every residual artifact to generation. [JPEG AI study](https://arxiv.org/abs/2412.03261).

7. **A simple noise-like residual is not a camera fingerprint.** Binghamton's official method notes distinguish fingerprint estimation, query residuals, removal of non-unique artifacts and matching statistics. Our new four-neighbor residual is an independently implemented detail measurement, not their PRNU method. Trusted same-device references and validated matching would be required for attribution. The upstream implementation also has noncommercial terms; no upstream code was copied or model installed. [Official camera fingerprint notes](https://dde.binghamton.edu/download/camera_fingerprint/).

8. **Localization models require their own qualification and rights review.** TruFor's official README describes RGB/noise-sensitive fusion with localization and reliability outputs. It also limits use to informational/nonprofit purposes. We have not qualified the weights, reproduced its accuracy, audited every weight dependency or obtained product-use rights. It remains a research candidate, not an enabled product capability. [Official TruFor README](https://github.com/grip-unina/TruFor/blob/main/README.md?plain=1).

9. **Valid credentials establish provenance relationships, not truth of every assertion.** The C2PA explainer distinguishes signed, bound and trusted records from factual judgments. This directly informs the cover's separate signer-trust row, the false-signed-camera test and the use of “declared” rather than “detected.” Validity, trust, editable metadata and detector output remain separate. [C2PA 2.3 explainer](https://spec.c2pa.org/specifications/specifications/2.3/explainer/Explainer.html).

10. **Explain progressively, keeping trust signals accessible.** C2PA's implementer guidance describes layered summaries and detailed provenance, including understandable trust signals. The new cover leads with a scoped verdict and signer trust; supporting measurements, alternatives and receipts follow. This is a design rationale, not evidence of a completed lay-reader usability study. [C2PA UX guidance 2.0](https://spec.c2pa.org/specifications/specifications/2.0/ux/UX_Recommendations.html).

Encoding details follow [Pillow's file-format documentation](https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html) and [channel-difference documentation](https://pillow.readthedocs.io/en/stable/reference/ImageChops.html). File fingerprints follow the SHA-256 digest scope in [NIST FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf). None provides camera-versus-AI reference bands for these measurements.

## Method decisions and exact implemented scope

| Evidence or test | Implemented behavior | What it can support | What it cannot establish |
|---|---|---|---|
| Signed history | Existing local C2PA verification; trust conspicuous on cover | A scoped declaration bound to this file, with explicit signer trust | Truth of a dishonest assertion or depicted event |
| Editable camera/AI tags | Existing allowlisted exact IPTC interpretation | What metadata declares | Physical camera capture, or AI absence when tags are missing |
| Native local-detail residual | New: pixel minus mean of four axial neighbors; RMS in a 4x4 grid | Variation in local detail in one bounded native region | PRNU, physical sensor noise, edited pixels or AI origin |
| Eight-pixel boundary diagnostic | New: mean absolute luminance differences across encoded grid boundaries versus elsewhere; both axes | A reproducible description of grid-aligned structure | Number of JPEG encodes, a double-JPEG diagnosis or AI origin |
| Deliberate re-encode error | New: native RGB crop re-encoded as JPEG Q90 4:2:0; gray-level MAE/RMS | Error caused by the declared processing experiment | Error-level tampering localization or origin probability |
| Deep model sensitivity | New default frozen recipe: Q90/Q70 and 75%-size Q90, all 4:2:0 | How one checkpoint responds to three processing changes | Independent votes, calibrated probabilities or a deployment error rate |
| Camera attribution | Explicitly unavailable without references | A future qualified same-camera comparison | Presence/absence of a camera from one generic residual |
| Learned forgery localization | Not enabled; licensing/runtime/qualification still required | Future local-manipulation investigation | A feature already delivered by the whole-image classifier |
| Frequency peaks, ELA, copy-move and geometry heuristics | No new origin rule or unqualified model | Possible future research with method-specific validation | A reliable origin verdict by stacking more weak heuristics |
| Issuer watermarks and source search | No third-party image submission or unsupported verifier | Future consented/issuer-supported checks | “No watermark means AI/real” |

The new native crop is at most 256 x 256 pixels, centered with its origin rounded down to an encoded eight-pixel boundary. It is never resized or EXIF-transposed. A region smaller than 16 pixels in either dimension is explicitly unmeasured. A zero denominator produces an undefined ratio, never a fabricated zero or pass. The one-pixel residual border is excluded. The report shows coordinates, units, sample scope and alternatives. The display preview is separately sanitized and may have a different orientation.

These are intentionally descriptive diagnostics. A future statistically validated classifier could use some such information, but that would be a separate algorithm with training/split/rights gates, calibration and external holdout results. No such classifier was trained in this update.

## Report audit and resulting changes

The prior report put the verdict first and already separated model scores from probabilities. It also had weaknesses: signer trust was less conspicuous than the red declaration heading; pixel detail had only global downsampled statistics; a generic compression illustration could be confused with a source-image test; new scientific references were not uniformly enforced at all report boundaries; and Deep inspection's 4:4:4 recipe missed the exact 4:2:0 pathway implicated by the campaign.

The revised report has a compact cover with declaration trust, separate model/history findings, contrast/detail context, explicit compression experiments, a new native-pixel context page, next steps and references/receipts. The blue grid is a relative detail chart, never a red tampering mask. Native measurements are distinguished from the earlier sanitized-preview illustration. The reader gets actual measurements, why they matter, alternative viewpoints, hypothetical examples and what additional evidence is needed.

The report snapshot is versioned as report-v4/visual-reader-v2. Technical recipe bounded-raster-v2 adds the new measurements; bounded-raster-v1 is still executable for old queued intents. New Deep runs freeze jpeg420-90-70-resize75-v2; legacy 4:4:4 intents retain their original recipe. The pinned CF-224 adapter/weights/processor are unchanged.

Snapshot creation, rendering and offline bundle verification now share reference-link checks, including duplicate finding/reference IDs, panel links, scientific reference resolution, conclusion references, verdict links and automatic claims. New snapshots require scientific references for every panel; legacy immutable exports may retain their earlier empty integrity reference list. Escaped text, no user image URLs, hashed server preview-only pictures, original immutability and owner/capability boundaries remain enforced.

## Required promotion gates

The engineering receipt records executed tests and visual inspection. It must not be read as an external accuracy certificate. The remaining substantial work is a rights-cleared, multi-generator and camera-diverse dataset with ancestor grouping, sealed calibration/holdout boundaries, explicit operating costs, subgroup analysis and adequate sample sizes. Include screenshot/re-digitization, sharpening/denoising, crops, platform recompression, mixed camera-plus-generative edits and unseen generators. Evaluate abstention and definitive-verdict coverage separately from ranking.

Model selection must follow checkpoint/code/license/security audits, native parity, bounded CPU/memory qualification and independent holdout evaluation. A second model should be evaluated for genuinely different errors; averaging correlated scores does not create independent evidence. Human-reader comprehension should be tested with actual lay readers, including whether they understand “declared,” untrusted signers, blue context and inconclusive results. Expert visual inspection and PDF text checks alone do not establish usability.
