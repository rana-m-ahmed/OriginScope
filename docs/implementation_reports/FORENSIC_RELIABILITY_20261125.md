# OriginScope copy-move and JPEG reliability

25 November 2026 · Starting revision `12ac681` on `work`

## Result

Exact small-copy localization improved. On nine held-out source images, the revised correspondence method localized 8/9 exact 42-pixel copies, up from 0/9 in this benchmark. Across every final edit, it localized 54/117 annotated pairs, up from 24/117. Both versions returned four false candidate pairs across 18 benign views. Small rotated and recompressed copies remained undetected in this sample.

The JPEG workbench now reports a possible shifted block grid only if four windows agree with sufficient activity and separation. It abstained on all 81 final controlled cases without a known recoverable nonzero grid, compared with 17 nonzero minima from the raw central-window comparator. The new gate also abstained on 16/18 shifted-crop positives. It gives clearer applicability and uncertainty at a substantial cost in phase recovery. Both methods remain experimental evidence with no role in the AI decision policy.

## Reproduced baseline and root causes

The prior 140-case campaign was rerun using the existing frozen method settings. On its four previously held-out images, the baseline localized 4/4 exact copies and 1/4 exact 42-pixel copies. It recovered the same raw (5,3) phase on all four seeded crops. Resize and 12° rotation produced multiple different minima. The new version localized the 42-pixel regions in all four of the prior images and accepted 2/4 crop phases on those same fixtures. These are validation results because those images had been examined before this pass. [Prior campaign replay](/workspace/scratch/originscope-independent-qa/reliability-baseline.json) · [New methods on the prior cohort](/workspace/scratch/originscope-reliability/old-cohort-forensics.json)

### Correspondence

The prior method uses up to 900 SIFT descriptions from a raster capped at 1,200 pixels on its long side. It removes near neighbors, applies a descriptor-distance ratio and fits up to three partial affine hypotheses. A result needs at least eight distinct spatial samples, 12-pixel span in both directions, five occupied cells per region and limited overlap. In the three missed 42-pixel cases, the largest observed hypotheses had only two to five unique inliers. Three images were at or near the descriptor cap. The affected hypotheses failed before the span and cell coverage checks, and these data cannot attribute every loss to extraction versus matching.

Orientation variants were also influencing two different decisions. Neighbor ratios compared descriptor records even when two records referred to one destination. At geometric verification a nominal 10-inlier contrast-adjusted match fell to seven distinct sites, and a nominal nine-inlier second region fell to seven. Both correctly failed the eight-point gate. A synthetic control also produced one wide coarse candidate over two disjoint copies sharing a translation. A single global transform can describe both copies without localizing either accurately. [Gate counts](/workspace/scratch/originscope-reliability/copy-gates.json)

### JPEG

The center-window probe decodes luminance and computes eight low-frequency DCT coefficients per block at each of 64 raster phases. It measures distance to integer multiples of six trial step sizes. The reported raw crop phase was the offset with the lowest fractional distance over the center window. Cropping left three and top five shifts old block boundaries to (5,3) modulo eight. Resampling changes pixel spacing and mixes old boundary samples, and an arbitrary-angle rotation can destroy a single axis-aligned phase. The probe still has a mathematical minimum in those cases. A right-angle rotation on the aligned, eight-pixel-multiple control preserves grid alignment. The encoded current quantization tables, ideal aligned requantization gap counts, and decoded shifted phase are separate measurements. The latter cannot determine a full crop distance, historical quality, double compression or number of saves.

## Changes

- **Correspondence v3** compares SIFT neighbors at distinct rounded positions and expands the bounded search from 10 to 16 records to retain eligible competitors. Geometric acceptance gates remain in place. A second path samples up to 5,000 native luma corners on eligible images, keeps 9×9 exact tiles with two sampled occurrences, and groups separated matches by integer displacement and local support. It requires eight tile sites, five occupied local cells, compact disjoint regions and at least 95% pixel identity over the compared support bounds. If a coarse match covers two separately verified copies, the bounded result retains the two compact candidates. Both paths emit the same original-coordinate pair structure with the support method identified.
- **JPEG v4** retains raw encoded measurements and the historical center probe. A separate assessment uses four disjoint windows on 8-pixel-aligned origins, each 96–136 pixels wide. Each phase needs at least 256 active coefficients and the same nonzero winner in all four windows. Every winner must beat the next phase by at least 0.005 fractional lattice distance. It reports `SHIFT_CANDIDATE`, `INCONCLUSIVE` or `UNSUPPORTED`, along with window bounds, margins and typed reasons. Spatial windows test agreement within one image. They are statistically dependent and the margin has no probability interpretation.
- New Deep jobs freeze the new method versions. Older recipe dispatch, the evidence schema, reports and AI policy remain compatible. The findings page exposes JPEG uncertainty and the native patch size limit. PDF and reader projection semantics retain their existing versions. The export JSON carries the exact new observations.

## Evaluation protocol

The sources, evaluator and method bytes were frozen before opening the final results. The manifest SHA-256 is `7c468dcc18230365af9f81b3930bb937c8b43c5137b0e68f5caa43b2ee32751a`. The two development and four validation parents come from the prior campaign. The nine final parents are separate sources and include photos, natural grass texture, and supplied JPEG examples with camera metadata. The Jolla source is 3,264×2,448. The Canon and Nikon examples are 100-pixel public EXIF samples. All derivatives remain in their parent's split. Most controlled captures use a 704×544 raster, with a separate 1,456×1,088 copy-move condition. The manifest records source rights, dimensions and digests. No weights, thresholds or production models were trained. [Pinned sources and evaluation rules](forensic-reliability-20261125/manifest.json) · [Evaluator](../../scripts/evaluate_forensic_reliability.py) · [Development summary](forensic-reliability-20261125/development-summary.json) · [Validation summary](forensic-reliability-20261125/validation-summary.json) · [Final summary](forensic-reliability-20261125/final-summary.json)

A positive localization is a one-to-one match with IoU ≥0.15 on **both** unordered support boxes. The pair IoU shown below is the smaller of the two matched IoUs. Image-level detection counts any candidate in an edited image. Localized image recall requires a matching pair. Texture strata use upper or lower entropy among a fixed set of source locations. The benchmark compares bounding support rather than edited-pixel masks. It ran 762 isolated method executions across all splits and two versions. Final runs comprise 126 correspondence and 103 JPEG inputs per version, including four as-supplied JPEGs with unknown histories. [Final observations and variant hashes](/workspace/scratch/originscope-reliability/final-observations.json)

## Final copy-move results

| Condition | Prior v2 | Revised v3 |
| --- | ---: | ---: |
| Exact 24 pixels | 0/9 | 2/9 |
| Exact 42 pixels | 0/9 | 8/9 |
| Exact 64 pixels | 2/9 | 9/9 |
| Exact 104 pixels | 7/9 | 9/9 |
| 42 pixels, lower-entropy source window | 0/9 | 3/9 |
| 42 pixels in a 1,456×1,088 frame | 0/9 | 1/9 |
| 42 pixels after 16° rotation | 0/9 | 0/9 |
| 42 pixels after Q65 export | 0/9 | 0/9 |
| 104 pixels after Q65 export | 6/9 | 6/9 |
| 104 pixels after contrast/brightness change | 6/9 | 6/9 |
| 104 pixels after blur | 3/9 | 4/9 |
| Two 42-pixel copies sharing one displacement | 0/18 | 6/18 |
| All annotated pairs | 24/117 | 54/117 |

| Measure | Prior v2 | Revised v3 |
| --- | ---: | ---: |
| Image-level precision | 94.4% | 96.7% |
| Image-level recall | 31.5% | 53.7% |
| Localized image recall | 22.2% | 49.1% |
| Localized pair precision | 24/53 (45.3%) | 54/85 (63.5%) |
| Localized pair recall | 20.5% | 46.2% |
| Median matched pair IoU | .470 | .663 |
| Extra candidates in edited views | 25 | 27 |
| Duplicate candidates matching a used annotation | 0/53 | 1/85 |
| Pristine and ordinary export candidates | 4 across 18 views | 4 across 18 views |

Both versions returned two candidate pairs on the untouched grass image and two on its ordinary export. That is 0.22 false candidate pairs per pristine image and 0.22 per ordinary export in this cohort. All four arose from one source. A separate evenly spaced synthetic grid produced zero candidates in the new regression. Revised approximate 95% source-cluster bootstrap intervals were 35.9%–55.6% for pair recall and 37.4%–98.5% for pair precision. Baseline intervals were 12.0%–29.1% and 19.8%–100% respectively. Nine sources and one influential repetitive scene make these intervals illustrative. The measured benefits are strongest for exact copies with enough local texture.

## Final JPEG results

| Input or measure | Raw center comparator | Four-window assessment |
| --- | ---: | ---: |
| Accurate phase, left 3 and top 5 crop | 7/9 | 1/9 |
| Accurate phase, left 1 and top 6 crop | 8/9 | 1/9 |
| Incorrect nonzero phase on shifted crops | 1/18 | 0/18 |
| Nonzero estimate on controlled negatives | 17/81 | 0/81 |
| Negative varieties with a raw nonzero result | Resize 8, arbitrary rotation 4, aligned recompression 2, right-angle rotation 1, triple export 2 | None measured |
| As-supplied JPEGs with unknown history | 2/4 nonzero minima | 0/4 candidates |

The updated check produced two candidates, 81 inconclusive results and 20 unsupported results across all 103 final JPEG inputs. Both accepted crops came from the same Jolla parent. Source-grouped bootstrap intervals for exact crop-phase recovery were 61%–100% for the raw comparator and 0%–33% for the four-window assessment. Zero false recoveries on nine source groups still permits a 28.3% one-sided 95% binomial upper bound on the probability of at least one false recovery per parent on such a battery. The comparison measures a conservative abstention tradeoff, and it leaves broader real-world phase accuracy unqualified. The prior product exposed a raw grid without treating its minimum as a qualified result.

## Performance and QA

| Check | Result |
| --- | --- |
| Correspondence median child time and maximum peak RSS | .353 s → .383 s and 321,020 → 325,288 KiB |
| JPEG median child time and maximum peak RSS | .208 s → .304 s and 218,188 → 218,188 KiB |
| Backend | 227 passed, six model/runtime skips. Six new regression cases cover two equal-displacement copies, repeated patterns, shift acceptance, unavailable states and old recipe support. The baseline replay without the ExifTool path was 219 passed/eight skipped. The final suite set the existing portable ExifTool path and ran those two metadata tests. |
| Chromium | 48 production browser tests passed across four viewport profiles. Separate live smoke checked 320, 390, 768 and 1,440 px with no horizontal overflow, coordinate error below 0.9 px, keyboard focus, scoped axe checks and a saved portrait report. |
| Live API, worker and report | A JPEG crop and compact PNG copy returned the expected new findings, with the same original digest. The Unclear verdict and unavailable CF-224 stage were preserved. Analysis and report creation resolved idempotently, authorized repeated PDF/JSON/ZIP downloads matched, anonymous requests were denied, and detached ZIP verification passed. |
| Checks | Production build, type check, targeted Ruff and diff whitespace verification. The preview runs on port 3000 with isolated storage. |

Child timings are campaign medians on the same cloud machine with concurrent workers. Maximum per-child RSS includes decoded rasters and native libraries. The unchanged copy cap for the coarse path is 8 MP. Native patch analysis is bounded at 2.5 MP and a 2,000-pixel long side. These are coverage limits and do not define a validated minimum reliably detectable region. [Backend log](/workspace/scratch/originscope-reliability/backend-final.log) · [Chromium log](/workspace/scratch/originscope-reliability/chromium.log) · [Live API and export checks](/workspace/scratch/originscope-reliability/live-results.json) · [Responsive smoke](/workspace/scratch/originscope-reliability/browser-live.log) · [Controlled QA PDF](/workspace/scratch/originscope-reliability/synthetic-spatial-qa.pdf)

## Workspace integrity and limitations

The original SQLite database was opened with immutable read-only settings. Its SHA-256 remains `05eac36fc8441922e27a07f9fd6bcbb2f945bba690da12d28150800831f15ab9`. Integrity and foreign-key checks passed, eight existing migrations remained, six saved projections and their snapshot digests replayed, and all three distinct original blobs matched their digests. Live QA ran in `.data/forensic-reliability-qa`. [Database replay](/workspace/scratch/originscope-reliability/database-replay.json)

The final cohort is small and mostly uses controlled derivatives. The workbench still misses small rotated, blurred, low-texture and recompressed regions. Candidate matches can arise in naturally repeated content. Copy-move cannot determine which region came first. JPEG may abstain on a valid prior grid. Real social-media pipelines, arbitrary editing workflows and a larger native camera cohort remain unqualified. CF-224 remains unavailable following the documented checkpoint proxy HTTP 403. The CPU findings carry no AI-origin weight. [Prior checkpoint diagnosis](INDEPENDENT_FORENSIC_QA_AND_ENHANCEMENT_20261125.md)
