# OriginScope forensic workbench execution receipt

## Repository and baseline

The work ran on branch `work` at base `12ac681`, including the existing working-tree redesign and earlier forensic changes. The application has a Next.js frontend, a FastAPI API, one SQLite database, immutable original-file storage and a separate worker. Analysis requests freeze recipes and enqueue jobs in one transaction. The worker fences leases and saves each completed finding with its stage outcome. Report jobs separately freeze their inputs and build checksum-verified PDF/JSON/ZIP artifacts. Existing bearer and owner-session permissions protect originals, findings and reports.

The dependency path is intake and storage → frozen analysis configuration → bounded worker methods → findings and stage states → scoped assessment → frozen reader document and exports. The API and the report renderer share finding-reference validation. The frontend uses generated OpenAPI types and the existing evidence and report views.

The baseline passed **190 backend tests**, with six model-dependent skips, and **48 Chromium tests**. SQLite on the original workspace passed `quick_check` and had zero foreign-key errors across eight applied migrations. The original database contained six evidence, six analysis and six report records and no cases. Those counts and all six saved reader projections verified after the changes. The running preview uses an isolated database so automatic expiry cannot affect records in the original workspace.

## Implemented

| Area | Changes |
|---|---|
| Acquisition | The existing hash gate now feeds a bounded structural inventory. It inventories PNG and WebP chunk headers and JPEG markers through the first scan. File suffix is irrelevant. Inventory reports a limit or structural discrepancy explicitly. |
| Signed provenance | Added a pinned-reader interpretation profile with separate signature and asset-binding states, timestamp trust, revocation knowledge, ingredient review and action coverage. It recognizes supported action assertion labels. An incomplete action list blocks the decisive headline. Unknown revocation remains unknown. The existing offline manifest and OCSP policy remains in effect. |
| Metadata | ExifTool reads selected namespace and instance groups and keeps numeric output for allowed tags. The receipt now includes a narrow dimension-disagreement rule that cites stale tags, crops and routine export as explanations. |
| Existing pixels | New raster recipe records luminance mean, variation and clipping fractions in each native window alongside residual detail and 8-pixel phase. Values have no AI cutoff. The center-crop and historical recipes remain available. |
| JPEG research | Pinned jpeglib reads quantized luma coefficients, quantization tables and component sampling. Eight low AC frequencies are measured across the full logical grid and four regions when large enough. The method records clipped histogram counts and ideal aligned requantization gap counts. A bounded decoded-luma DCT probe reports lattice distances for all 64 offsets, with counts and coordinates. This is a research probe for shifted grids. It assigns neither a prior encoder nor a number of saves. |
| Geometric correspondence | The OpenCV SIFT pilot uses a bounded feature count, self and near-neighbor exclusion, a descriptor ratio filter and partial affine RANSAC. It requires spatially distributed support and low overlap. Exports retain encoded-frame coordinates, sample correspondences and the fitted transformation. The inspection page shows paired support in an encoded-frame diagram. A geometrically supported match can also come from natural repetition. |
| Stability | New model-dependent transformation recipe records hashes, IDs, creation time and geometry mapping for ephemeral derivatives. The worker retains lineage and removes derivative files. Existing transformation recipes can still run. |
| Evidence and reports | Findings are linked to a group by likely shared mechanism and one or more of the four investigation dimensions. The workbench surfaces progress, signed validation details, a timed stage history, and method limits. The reports label the new CPU observations as research and retain raw measurements in JSON. New and historical snapshots replay under their existing source-linked policies. |
| Evaluation | Dataset submissions can record archive release, manifest digest, acquisition, limitations and declared donor/parent relationships. The admission screen checks exact duplicates, shared parents and donors and optional curator-supplied 64-bit visual fingerprints across roles. The fingerprint screen bounds comparisons and can report incomplete coverage. It does not compute fingerprints or establish independent lineage. Calibration and sealed-test roles still cannot run through the development evaluator. |

### Main changed files

- `services/api/app/analysis.py`, `forensic_policy.py` and `contracts.py` freeze and expose method, stage and evidence details.
- `services/worker/pipeline.py` integrates the new and revised checks with existing leases and storage. `services/worker/forensics/` contains the bounded parser and measurement implementations.
- `services/api/app/origin_summary.py`, `interpretation.py`, `report_document.py` and `report_validation.py` keep decisive provenance scoped and link the new findings and groups into the report.
- `services/api/app/benchmark_contracts.py`, `benchmark_preflight.py` and `benchmarks.py` preserve archive and declared ancestry information. Optional fields are omitted from serialization when absent so old idempotency keys still resolve.
- `apps/web/components/analysis-view.tsx`, `correspondence-view.tsx` and `workbench.tsx` expose the measurements with the existing design. `packages/contracts/` contains regenerated contracts.
- `requirements.forensics.txt` pins the optional CPU packages. Source release terms observed in installed distributions are MPL-2.0 for jpeglib and Apache 2.0 for the OpenCV package, which also distributes third-party notices. NumPy includes its package and bundled-component notices. Packaging or redistribution requires retaining the applicable notices.

### Storage, compatibility and limits

No SQL migration or backfill was needed. The work extends frozen JSON and accepts a new terminal stage state in the existing text column. Existing queued intents retain their named recipes. A preview can run alongside preserved data using a dedicated data directory. Reverting application code around a pre-change database remains possible. An old reader should not consume newly produced research reports before restoring compatible code because it cannot rebuild the new findings.

| Container | Status |
|---|---|
| JPEG | Still-image intake, bounded marker inventory, allowed metadata, C2PA reader, raster context and optional JPEG/correspondence research. |
| PNG | Still-image intake, chunk inventory, allowed metadata, C2PA reader, raster context and optional correspondence research. |
| WebP | Still-image intake, RIFF inventory, allowed metadata, C2PA reader, raster context and optional correspondence research. |
| HEIF, HEIC, AVIF, TIFF, RAW, DNG, GIF | Unsupported at intake. |

The native children have bounded stage durations, pixel limits and output limits. The 8-megapixel cap and 8,192-pixel maximum side apply to the new optional CPU checks. The correspondence feature scan uses a longest edge of 1,200 pixels and a maximum of 900 retained features. These process and input bounds are not an OS security sandbox or production-wide load-test result. The PNG inventory measures chunk extents. Intake and decoder verification cover the underlying decode path. JPEG marker inventory ends before entropy-coded data. No embedded preview bytes are exported.

## CF-224 and research qualification

The existing manifest fixes the official checkpoint SHA-256, pinned source and weight revisions, processor identity, native RGB/encoded orientation, short-edge resize of 256, center crop of 224, float32 normalization and synthetic-positive logit direction. The pinned adapter uses the upstream ViT-S/16 architecture with a single-logit head and strict full-state loading. The CPU qualification script compares exact upstream preprocessing and golden logits. The archived 16-parent engineering campaign documented misses after JPEG and false positives after added noise. A population-valid threshold, confidence calibration, training overlap on a new target corpus and current-workspace inference remain unestablished. The official pinned download returned HTTP 403 on both attempts, so CF-224 and derivative inference reported unavailable in the live verification.

JPEG coefficient and geometric correspondence measurements are **experimental**. Controlled fixtures check measurement arithmetic, expected transforms, a natural-repetition control and scoped verdict behavior. They do not establish real-world manipulation error rates. Build an independently labelled evaluation corpus with benign camera exports, matched compression, known manipulations, held-out devices and generator families before promoting either research output. Record positive-case coverage alongside false alarms and rare-event confidence bounds.

UniversalFakeDetect, Editprint and RAW–RGB alignment are listed in the model registry as unqualified research candidates. Independent checkpoint, license, reproducibility and holdout evaluation remain open. No GPU activity occurred. TruFor still requires appropriate rights and localization evaluation. PRNU needs enrolled references and consent. Watermark verification needs an authorized verifier. CFA and source attribution, physical recapture or scene analysis, embedded-preview comparison, and fuller ingredient traversal and trust-list operation also remain open.

## Verification

The final build and typecheck passed, OpenAPI and TypeScript contracts regenerated, Ruff and Git diff whitespace checks passed, and optional package dependencies were consistent. The corrected full backend run passed **201 tests**, with six model-dependent skips and one existing Starlette deprecation warning. The final Chromium suite passed **48 tests** across 360, 768, 1024 and 1440 CSS pixels. The first in-progress backend run exposed stale recipe expectations and a report failure while the implementation was changing. The final, unchanged build passed the previously affected tests, including the JPEG-to-report path.

The live smoke test used explicitly generated QA fixtures and the normal Next.js proxy, FastAPI and worker. A 440 × 320 JPEG and a 3,200 × 2,400 variant each ran both experimental CPU checks while the AI model remained unavailable. Their origin assessments were **Unclear**. The small fixture’s PDF and bundle were exported and verified against their hashes and evidence references. A separate 12,589,062-byte original passed proxied upload and byte comparison, while a payload exceeding 20 MiB was refused.

| Live observation | 440 × 320 | 3,200 × 2,400 |
|---|---:|---:|
| Upload | 0.329 s | 0.726 s |
| Submission to terminal result | 4.266 s | 5.239 s |
| Queue to first stage | 0.671 s | 0.236 s |
| JPEG measures | 0.923 s | 0.826 s |
| Correspondence | 0.706 s | 1.247 s |

Separate single-child measurements on a 3,200 × 2,400 test JPEG recorded 0.358 s wall time, 0.631 CPU seconds and 80,740 KiB peak RSS for JPEG, and 0.633 s, 1.037 CPU seconds and 344,788 KiB peak RSS for correspondence. A separate Chromium run verified the actual correspondence diagram and report at 390 px, verified findings at 1,440 px, and passed the selected axe checks without layout overflow or browser errors.

These are single-run observations from a shared local environment during parallel tests. They do not establish deployment throughput or latency percentiles. The isolated service health reported `READY_PARTIAL`, SQLite ready and a live worker.
