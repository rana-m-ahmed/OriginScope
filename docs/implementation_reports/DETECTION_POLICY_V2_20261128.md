# Detector-weighted origin verdict (origin-verdict-v2) and generator traces

## Problem

`origin-verdict-v1` never read the CF-224 finding, so a score of 0.70 or even 0.99 always produced
"Inconclusive" / "Unclear". The policy only used signed C2PA declarations and editable IPTC tags.

## Evidence basis for the bands

The frozen development stress campaign (`detection-hardening-20261118/`, 104 camera and 104 generated
variants of 16 parents, 13 processing conditions) shows that CF-224 is **high-precision and low-recall**:

| Threshold | Camera variants at or above | Generated variants at or above |
|---:|---:|---:|
| 0.40 | 3 / 104 | 25 / 104 |
| 0.60 | 3 / 104 | 22 / 104 |
| 0.85 | 2 / 104 | 18 / 104 |

The camera variants at or above 0.60 are two additive-noise copies and one WebP-60 copy. A high score
is therefore informative. A low score is not, because most generated variants also score low, especially
after JPEG compression, which removes nearly all of the detector's response.

The bands were read from this data, not fitted on a held-out set, and the sample is small (8 parents per
class, one generator family). They are development operating points, not calibrated probabilities or
deployment error rates. Retune them only from a new frozen, recorded evaluation.

## Policy order (first match wins)

1. Running or queued: `PENDING`.
2. A valid signed C2PA generative declaration: unchanged v1 result (`AI_GENERATION_DECLARED` / `AI_EDITING_DECLARED`).
3. A trusted signed camera record plus strong/elevated detector or generator traces: `EVIDENCE_CONFLICT` (amber). Without them, `CAMERA_CAPTURE_DECLARED`.
4. Generator traces or an editable IPTC `trainedAlgorithmicMedia` tag: `AI_GENERATION_LIKELY` (red). A low score does not override this.
5. Detector STRONG (0.85 or above), or ELEVATED (0.60 or above) without camera-style EXIF: `AI_GENERATION_LIKELY` (red).
   Camera-style EXIF means Make, Model and an exposure setting. It moves ELEVATED to amber unless
   Deep processing views mostly stay at 0.5 or above.
6. Editable AI-editing labels (`compositeWithTrainedAlgorithmicMedia`): `AI_USE_UNVERIFIED` (amber).
7. ELEVATED with camera EXIF, or WEAK (0.40 or above): `AI_SIGNAL_REVIEW` (amber, "Possibly AI-generated").
8. Otherwise, `INCONCLUSIVE`. The explanation states that a low score does not prove camera capture.

Every flag links the findings it used. The verdict carries `detector_band`, `detector_score` and
`model_decision: DEVELOPMENT_OPERATING_POINT`. Analyses queued under v1 keep the v1 policy, because
`get_analysis` reads the frozen `verdict_policy`. Report fallbacks for snapshots without a stored verdict also use v1.

## New test: generator traces (`generator-traces-v1`)

The new `generator_traces` stage is in pipeline `quick-v8`. It runs in a bounded child process and reads
metadata containers only: PNG tEXt/zTXt/iTXt/eXIf/caBX, JPEG APPn/COM segments before the first scan, and
WebP EXIF/XMP/C2PA. Pixel data is never searched. The scan is bounded to 1 MiB per segment, 8 MiB in total
and 1 MiB per inflated chunk.

- **Generation recipes:** Stable Diffusion WebUI `parameters` (Steps plus Sampler/Seed), ComfyUI graphs, InvokeAI, NovelAI and Fooocus.
- **Named generators:** word-bounded, case-insensitive product names such as Midjourney, DALL·E, Stable Diffusion, Firefly, Ideogram, FLUX.1 and "Made with Google AI".
- **AI-source labels:** the exact IPTC `trainedAlgorithmicMedia` vocabulary URI and the AIGC implicit label with `Label: 1`.
- **Editing labels:** IPTC `compositeWithTrainedAlgorithmicMedia`. These count as editing, never as generation.

The finding records rule IDs and container locations only. Prompts, captions and matched text are never stored.

## Replay on the campaign (detector only, no metadata)

| | Red (likely AI) | Amber (review) | Inconclusive |
|---|---:|---:|---:|
| Generated variants | 22 | 3 | 79 |
| Camera variants | 3 | 0 | 101 |

Under v1 every row was inconclusive. Recall is still limited by the model: heavy JPEG, double JPEG,
grayscale and 64-pixel thumbnails produce no flags. A stronger or second detector is the next lever.

## Signed AI declarations from untrusted signers

The live run found that all eight generated campaign sources carry a valid signed C2PA `trainedAlgorithmicMedia`
record from a signer that is not on the trust list. v1 already returned the red `AI_GENERATION_DECLARED` verdict,
but the headline still said "Unclear". Under v2 a valid signed AI declaration headlines "Likely AI-generated",
and a signed AI-editing record headlines "AI editing declared". Signer trust is still named in the explanation.
Invalid or unvalidated signatures never decide.

## Live verification (local API and worker, qualified CF-224, Quick mode)

| Input | v2 headline |
|---|---|
| 8 generated sources (detector: 3 strong or elevated, 5 low) | 8 × Likely AI-generated |
| 7 camera sources (detector: all low) | 7 × Unclear |
| Camera source plus injected Stable Diffusion `parameters` chunk | Likely AI-generated |

Regression results: 277 backend tests passed and 6 were skipped. All 48 browser tests passed with
`EXPECT_CF224=1` against `run_local`. Ruff, OpenAPI export, TypeScript contracts, typecheck and the production build passed.

## Reports

New reports use `investigation-reader-v6`: band-aware detector rows, a generator-traces evidence row and
updated decision-policy copy. Stored v1 to v5 documents are unchanged.
