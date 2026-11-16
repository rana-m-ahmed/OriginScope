# OriginScope real-model evaluation - 16 November 2026

The application completed this local campaign without failed software checks. CF-224 did not demonstrate reliable AI-versus-camera classification under common recompression. Do not release a binary origin claim from this detector.

Eight newly generated AI images and eight documented camera photographs were frozen before scoring. Six processing conditions give 96 repeated observations; 16 untouched source files give 112 total analyses. There are only 16 parent images, not 112 independent samples. Six real checkpoint benchmark runs produced 96 predictions; 16 Deep analyses added three diagnostic views each. No training, model changes or fitted thresholds occurred.

## Detector results

Threshold 0.5 below is predeclared, uncalibrated and diagnostic only. It is not the production verdict policy. Higher sigmoid response means a stronger synthetic model response, not probability of AI origin.

| Processing | AUROC | pAUC at 5% FPR | AI detected / 8 | AI missed / 8 | Camera false flags / 8 |
|---|---:|---:|---:|---:|---:|
| Native RGB PNG | 0.828 | 0.744 | 3 | 5 | 0 |
| 512 PNG | 0.844 | 0.744 | 3 | 5 | 0 |
| 512 JPEG Q90 | 0.625 | 0.487 | 0 | 8 | 0 |
| 512 JPEG Q70 | 0.672 | 0.487 | 0 | 8 | 1 |
| 256 JPEG Q70 | 0.625 | 0.487 | 1 | 7 | 1 |
| 512 WebP Q80 | 0.734 | 0.487 | 1 | 7 | 1 |

AUROC measures ranking: 0.5 is chance ranking and 1.0 is perfect ranking on this set. Standardized partial AUROC uses the McClish/sklearn convention. With eight cameras the empirical FPR step is 12.5%, so a 5% FPR region is interpolation, not an observed operating point. Zero observed false flags still has a Wilson 95% upper bound of 32.4%. Parent bootstrap intervals in summary.json are descriptive and do not repair selection bias or possible training overlap.

## Actual product verdicts

Normalized inputs: {'INCONCLUSIVE': 96}. Preserved source files: {'INCONCLUSIVE': 8, 'AI_GENERATION_DECLARED': 8}. All 96 normalized inputs were inconclusive. The eight preserved generated files carried signed generative declarations. These are credential-based statements, not successful threshold classifications by CF-224. Stripping metadata preserved raw logits within 0 but removed those declarations.

The adversarial camera photo with a valid, untrusted, false AI declaration received AI_GENERATION_DECLARED with signer trust UNTRUSTED. That behavior matches the scoped policy, but demonstrates why a signed declaration must never be marketed as independently verified image origin. Editable AI metadata remains unverified; invalid signatures do not qualify as valid declarations.

## Software and reports

Main campaign: {'passed': 558, 'failed': 0}. Adversarial probes: {'passed': 32, 'failed': 0}. OS-killed claimant recovery with real replacement-model inference: {'passed': 6, 'failed': 0}. Independent scikit-learn 1.9.0 metric replay maximum difference: 0. All 96 per-image/benchmark raw logits agreed within 1e-5. All 112 originals were re-downloaded and hash-checked after analysis. Twelve fixed consumer report bundles passed hash/reference/structure checks; a thirteenth shows the misleading signed-camera declaration. All 13 PDFs exclude disposable campaign keys.

Adversarial coverage includes malformed, truncated, oversized, decompression-bomb and animated inputs; concurrent idempotency; capability and owner isolation; rejected dataset leakage/confounds; cancellation; editable declarations; false signed declarations; signature tampering and revoked keys. Individual checks and outcomes are exported; these counts are not detection accuracy.

The recovery probe initially misconfigured its replacement lease to one second; model startup correctly outlived the lease and its result was fenced. The corrected probe uses the normal 120-second replacement lease. The original incomplete isolated run is retained locally; this is not counted as a successful model run.

## Limits and release decision

One generator tool with undisclosed model version, eight images per class, convenience camera samples and possible detector-training exposure prevent any independent generalization or certified accuracy claim. Processing variants and Deep views share parents. Historical photo documentation supports test labels, not independent sensor attestation. Latencies describe this local CPU campaign, not production p95, concurrent load or cross-machine reproducibility. AUC bootstrap intervals are conditional on this sample. No calibration dataset, sealed independent holdout or supported production decision threshold exists.

Keep the evidence workbench and human-readable, scoped findings. Binary AI/not-AI detection remains unqualified. Before promotion, obtain a licensed, multi-generator, camera-diverse dataset with parent-level sealed splits; predeclare operating costs and thresholds; validate external generators and editing chains; test subgroup FPR/recall with adequate sample sizes. Do not fit decisions to this campaign.

## Sources and reproducibility

[Camera documentation and rights](https://scikit-image.org/docs/stable/api/skimage.data.html), [frozen upstream registry](https://github.com/scikit-image/scikit-image/blob/v0.26.0/src/skimage/data/_registry.py), [official CF-224 checkpoint](https://huggingface.co/OwensLab/commfor-model-224), [scikit-learn AUROC convention](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html). Exact camera URLs/hashes/rights, controlled generation receipts and prompts are in source-ledger.json and frozen-plan.json. AI generation was authorized through the built-in image generator; eight first valid outputs were retained without aesthetic culling. Generation cannot be reproduced bit-for-bit; preserve the original bytes and receipts locally.

Frozen plan SHA-256: `284106328d37d25f3ba1dca28d6dc90428f30a65d5bb8a66b6d7ff9c6de048f6`. Prepared manifest SHA-256: `e50bef83325cbf1cca836f17a2d50342e2cf6ba216ae4a0e86a1bc1b5e452a52`. Checkpoint SHA-256: `a6cc439d5a6d2dfadd60c77d27a2838ad55b34e601ecd30f46ad97266d6ac4e0`.

Run scripts.image_campaign_plan, scripts.image_campaign_assets download/prepare, scripts.image_campaign_run, scripts.image_campaign_probes, scripts.image_campaign_recovery, then scripts.image_campaign_report with appropriate local environments. Generation is a separate tool step between download and prepare. Plan/prepare refuse overwrites; the live campaign resumes only while its disposable keys remain valid. Start a fresh ignored campaign directory for a new run. Replay exported benchmarks using `python -m scripts.recompute_benchmark <export.json>`. Raw images, capability keys, embedded-image report JSON and image-bearing consumer PDFs stay under ignored .data; the shareable evaluation PDF contains vector charts and text only.

## Final regression and cleanup receipt

Full opt-in real-model backend: 94 passed, no skips (114.58s). Browser workflows at four viewport widths with EXPECT_CF224=1: 8 passed (42.3s). Ruff, OpenAPI export, TypeScript regeneration/typecheck and both environment pip checks passed. No production/UI code changed; production build was not repeated for evaluation-only scripts and receipts. Initial backend run had 90 passes and four opt-in skips; initial browser run had eight incorrect no-model expectation failures. These configuration failures are preserved in regression-results.json, separate from corrected runs. Starlette/httpx and pytest-asyncio deprecation warnings remain.

Campaign cleanup: 235 passed, 0 failed. Disposable API dataset/case/image grants removed and only campaign owner keys revoked; local source bytes and downloaded consumer reports retained under ignored .data. Shared-object physical erasure is not claimed. Four evaluation PDF pages and two representative consumer cover pages were visually inspected; all 13 consumer PDFs were checked for campaign-key exclusion.
