# Forensic processing controls and native-region measurements

## Research and design

The preceding implementation already records file structure, selected metadata, C2PA validation and signer trust, local detail, Haar energy, JPEG recompression error, model crop geometry and CF-224 responses. This pass addresses two gaps. One center crop can miss differences in detail or periodicity outside the center. The previous resized model probe changes pixel dimensions and performs lossy encoding in the same step.

| Candidate | Decision | Evidence and limitation |
|---|---|---|
| Native grid phase and regional detail | Measure eight phases on each axis in five native windows. Retain the existing center measurements. | Ordinary JPEG uses 8×8 DCT blocks. Crops can shift the raster phase and scene edges can produce equally strong periodicity in lossless images. The observation describes pixel differences, with no inference about the number of encodes or the source. [libjpeg-turbo documentation](https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/doc/libjpeg.txt) |
| Matched lossless resize and WebP | Compare a lossless PNG of the exact raster fed to the resized JPEG probe, and add a native-size lossy WebP probe. | Lossless PNG recreates the resized RGB pixels exactly. A same-size pair reveals the effect of adding the specified JPEG procedure after resize. WebP tests a distinct codec without changing dimensions. Neither pair can establish why the original was processed. [PNG specification](https://github.com/w3c/png/blob/main/index.html) · [Pillow format and encoder documentation](https://github.com/python-pillow/Pillow/blob/main/docs/handbook/image-file-formats.rst) |
| ELA and double-JPEG detection | Retain the existing deliberate JPEG error measurement. Defer any tamper heatmap or compression-history classifier. | A reconstructed pixel difference varies with texture, saving quality and chroma. A double-compression method would need coefficient-level validation on aligned and unaligned re-encodes, crops and lossless transcodes. Format bias can itself change apparent detector accuracy. [Fake or JPEG?](https://arxiv.org/abs/2403.17608v2) |
| PRNU and learned localization | Keep separate research tracks. | Same-device attribution requires trusted reference collections and discrimination against other devices. Noiseprint and TruFor use learned traces, have separate validation targets, and their upstream terms restrict use. A small luminance residual is only a detail observation. [Binghamton camera fingerprint notes](https://dde.binghamton.edu/download/camera_fingerprint/) · [Noiseprint](https://github.com/grip-unina/noiseprint) · [TruFor](https://github.com/grip-unina/TruFor) |
| Another whole-image checkpoint | Evaluate candidates separately before integrating a second prediction. | Community Forensics and UniversalFakeDetect use different training or feature designs. Their papers do not establish independent errors on our deployment population. Check code and weight rights, preprocessing parity, specimen ancestry and paired gains before choosing a candidate. [Community Forensics](https://github.com/JeongsooP/Community-Forensics) · [UniversalFakeDetect](https://github.com/WisconsinAIVision/UniversalFakeDetect) |

Primary GitHub implementation and specification sources were checked directly during this pass. The cloud proxy blocked direct paper-host and checkpoint requests. The prior research receipt provides its reviewed paper notes and the retained results provide the empirical motivation.

### Paired reanalysis of the previous CF-224 campaign

Each condition below was paired by parent ID with the same parent's normalized RGB PNG. These are median changes in raw logit, computed from the archived real-checkpoint rows. Changes can vary by image within each group. There are eight parents per group and the generated images come from one tool family. The table is a reanalysis of the prior development campaign, without newly decoded inputs or new inference.

| Processing condition | Camera median Δ logit | Generated median Δ logit |
|---|---:|---:|
| JPEG 95, 4:4:4 | −0.131 | −0.901 |
| JPEG 40, 4:2:0 | −0.739 | −6.698 |
| Double JPEG 75 → 40 | −0.740 | −6.406 |
| WebP 60 | +0.941 | −2.458 |
| 64-pixel thumbnail | +1.407 | −2.329 |
| Light noise | +2.405 | −0.348 |
| Crop to 75% | −0.319 | −0.922 |

These shifts motivate same-image controls and separate reporting of distinct processing operations. The previous crop and thumbnail rows do not substitute for the new matched 75% resize test. [Archived condition results and reproducibility files](detection-hardening-20261118/condition-results.md)

## Implementation and acceptance

1. Freeze new analysis intents as `quick-v6` with `bounded-raster-v4`. Continue to execute earlier bounded-raster recipes. A new Quick or Deep request publishes `value.native_region_diagnostics` through the existing technical finding and authorized JSON exports.
2. Measure four corners and the center in the original encoded orientation, with disjoint windows. The square side is the largest multiple of eight no larger than 96 pixels or one third of the short edge. A side below 16 produces `INSUFFICIENT_REGION`. The cap is five windows and 46,080 pixels. Accumulate each phase with equal support. A flat profile returns no dominant phase, and ties among nonzero peaks are retained. Each window includes residual RMS and the phase-zero mean absolute difference minus the mean over phases 1–7. No image or derivative is retained in the finding.
3. Freeze new Deep intents as `jpeg420-webp60-resize75-control-v3`. Keep the four original rows for existing consumers. Under `controlled_tests`, store the resize-only PNG and native-size WebP 60 observations, parameters and derivative hashes. PNG's `matched_jpeg_raw_logit_delta` is **resized JPEG minus resized PNG**. Each completed control also has a delta from the original. WebP quality and JPEG quality are codec-specific settings. Probes share one source image and one checkpoint.
4. Verify the original against the upload digest before deriving views and again after processing, stream file hashes, reuse the exact resized raster, and remove temporary derivatives after success or failure. The resident child uses the smaller of its usual timeout and the remaining Deep budget, including a restart during probing. The Deep window stays at 45 seconds for probe work. File encoding, filesystem operations, and child cleanup can take time outside the receive timeout. Optional failures and skips carry typed reasons and preserve the four completed rows. Cancellation and model identity failures terminate the stability stage. Earlier frozen Deep recipes still run their original codecs and return the original shape.
5. Keep the report presentation and verdict policy independent of the new observations. The technical JSON and Deep JSON provide the input for a future report pass. Neither path creates an AI threshold, a tampering map, a device fingerprint, or an ensemble score.

The raster child still runs under its existing process timeout and output cap. After native measurements finish, it thumbnails RGB in place and streams adjacent-gradient sums. On a generated 4000×3000 RGB JPEG (five fresh Linux processes per recipe), the previous v3 routine used a median peak RSS of **108.1 MiB**, updated v3 **67.2 MiB**, and updated v4 **67.5 MiB**. Median inspection time was **344 ms**, **130 ms**, and **141 ms**, respectively, under the measured session load. Common fields were exactly equal for this fixture. These are local observations for one JPEG, with no production latency or memory guarantee.

## Qualification and next research gate

- Known-pattern fixtures cover aligned and shifted 8-pixel phases, equal sample support, flat and undersized inputs, and a textured corner with a flat center. Codec fixtures verify decoded PNG bytes, matched raster dimensions, original and derivative digests, the contrast sign, late cancellation, unavailable optional responses, and cleanup. A real child-process test exercises a shortened deadline independent of model weights.
- Cloud regression passed 186 backend tests and 48 browser tests. Six optional ML tests were skipped. Ruff, TypeScript and regenerated contract comparisons passed. A signed fixture completed the live upload, worker analysis and report flow on the cloud API. The exported findings contained all five regions and the reviewer bundle passed byte and reference verification. The standard web and worker services remain running.
- The published checkpoint was unavailable in this cloud session. The existing model weights, manifest, runtime qualification, and native adapter were preserved. The optional real-model integration test now covers both controls when a qualified checkpoint is available. No new accuracy measurements were made.
- Before the prediction-policy pass, qualify the pinned Linux runtime and replay the real probes on a rights-cleared, source-matched corpus. Group all variants by parent and keep people, devices, generators and pipelines from leaking across splits. Include untouched and edited cameras, several known and unseen generator families, screenshots and re-digitization, uniform images, periodic scene texture, and common platform codecs. Freeze the recipes and evaluation plan before scoring.
- Evaluate detection, localization and source attribution as separate tasks. Compare baseline CF-224 with each proposed use of the new evidence on sealed holdouts. Report per-group ROC/PR and parent-grouped paired uncertainty, false positive rates at any proposed operating points, and abstention versus coverage. Use controls as descriptive findings unless an independent evaluation supports a stronger claim.
