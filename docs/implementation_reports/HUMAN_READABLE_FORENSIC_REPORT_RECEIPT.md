# Interpretable forensic review and bounded Deep diagnostics

## User intent and completed slice

The user requested readable/presentable reports with references, viewpoints and examples, broader forensic coverage,
and tests. The PDF now separates the executive interpretation from raw technical records. It is a human evidence
review, not a generic JSON dump or an origin certificate. The earlier sample-report folder is retained unchanged;
the new actual API export is in `sample-report-readable/`.

Each finding has an observation, qualitative weight for a named scope, meaning, alternative viewpoint, explicitly
hypothetical example, recommended follow-up, primary references and finding IDs. The PDF includes observed-value
tables, coverage gaps, human reviewer questions, optional clearly labeled unverified reviewer notes, and a compact
technical appendix. Structured details remain in report.json with a detached receipt. The final deep sample is nine
pages; it was rendered with pdftoppm, reviewed as a complete page contact sheet, and inspected at readable size for
the cover, processing section and appendix. Pagination was tightened to eliminate the sparse appendix overflow.

## Scientific interpretation rules

Weights are qualitative and **claim-scoped**. Strong hash evidence supports byte identity since intake; strong signed
evidence supports a valid claim/binding under a named signer policy. Neither establishes factual scene truth.
Editable metadata remains context; CF-224 is an experimental signal without an operational threshold. There is no
cross-channel authenticity sum, weighted vote or calibrated origin probability.

The IPTC source-type mapping accepts exact vocabulary URIs only. Generative creation and generative editing are
reported as declarations; computational camera capture and pure algorithmic media are not misclassified as generative
AI merely by string matching. Invalid credentials cannot support a valid signed generative assertion. Missing metadata
and absent C2PA are neutral for origin. All examples are educational hypotheticals, never events claimed about this image.

Primary sources reviewed: C2PA v2.3 Explainer; Park/Owens CVPR 2025 Community Forensics; Ojha/Li/Lee CVPR 2023;
official CF implementation; Phil Harvey ExifTool documentation; Pillow 13 file-format documentation; IPTC Digital
Source Type vocabulary. Bibliography and method scopes are frozen with each report. ExifTool's page was read directly
after the web fetch returned 403. These references do not imply this deployment reproduced paper accuracy metrics.

## Added real observations and processing checks

Quick includes a timeout-isolated technical module: format, encoded dimensions, color mode, alpha, ICC presence/hash,
JPEG progressive flag/chroma sampling/quantization tables, PNG bit depth/color type, and bounded luminance statistics
(at most a 256-pixel longest edge). Entropy, edge-difference energy and exposure fractions are descriptive only. No
validated AI/tampering/noise-attribution threshold is attached to them.

Opt-in `mode=deep` adds native CF-224 baseline plus JPEG quality 90, JPEG quality 70 and 75% LANCZOS resize/JPEG 90.
Original bytes stay unchanged. Every derived row records parent/derived hashes, recipe, dimensions, model identity,
raw output, transformed score, timing and raw-logit change. There is one unique source image and four repeated views,
not four independent samples or votes. Budget: 8 MP, at most three additional evaluations, 20 MiB per derivative,
between-view time/cancellation checks, temporary derivative cleanup. The base model remains resident. Worker recovery
can reload the qualified checkpoint before an unfinished stability stage.

The basic interface now offers the bounded Deep checkbox, report generation, optional reviewer note, protected PDF
and ZIP downloads, and browser-side checksum verification. No visual redesign was undertaken.

## Verification and fixes

- Full backend suite in `.venv-ml` with real model checks: **53 passed**; one upstream Starlette/httpx deprecation warning.
- Full suite includes real CF-224 worker predictions and actual Deep responses, original preservation, cleanup,
  budget/cancellation behavior, interpretation truth tables and metadata/credential neutrality.
- Follow-up report regressions after pagination refinements: **5 passed**. Tests verify readable section order,
  references/examples/viewpoints, hostile text escaping, unverified reviewer-note labeling, idempotency, authorization,
  artifact integrity, independent tamper rejection and deletion.
- Browser: **4 passed** at 360/768/1024/1440px, now including actual PDF generation/download as well as upload and delete.
  The per-test budget is 60 seconds because the test now includes queued report generation; analysis assertions retain
  their explicit bounds. No failing assertion was suppressed.
- OpenAPI generation, generated TypeScript client, TypeScript check, production build, Ruff and both venv pip checks passed.
- Live API smoke in Deep mode completed all seven requested stages, produced the readable PDF/JSON/ZIP, independently
  verified artifact hashes/finding/scientific references, then deleted the QA evidence. No real-world accuracy claim.

Two earlier test defects were corrected: a blanket ban on the word 'probability' incorrectly rejected explanatory
disclaimers, so the guard now checks forbidden probability fields; the JPEG-tamper fixture searched raw bytes and could
hit random certificate bytes, so it now walks actual JPEG segments before altering quantization. The true content-binding
mismatch remains required. A temporary missing KeepTogether import during layout refinement was fixed and checked.

## What 'complete forensic' does not imply here

The report explicitly inventories localization, PRNU/camera references, watermark/issuer checks, contextual search,
visual geometry/anatomy review, ELA/noise/frequency attribution, independent second models and source-matched calibration
as unavailable, reference-dependent or unqualified. It never claims these ran. Processing stability and low-level
statistics are not substitutes for those methods. Cases, Benchmark Lab, CF-384 qualification and the actual student
ViT remain product work; model/domain validation requires admissible labeled data and genuine trained artifacts.
No training, external private-image transfer, public deployment or new dataset acquisition occurred.
