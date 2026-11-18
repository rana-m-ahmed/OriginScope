# Compact consumer report and backend hardening

## Result and scope

New report revisions use `report-v5` with `compact-reader-v1`: two fixed A4 pages.
Previous immutable report snapshots and downloaded artifacts retain their original format.
The public sample is owned illustrative QA artwork with a test credential, not an accuracy example.
The existing verdict policy remains declaration-scoped. An unresolved origin remains unresolved.

## Layout plan implemented

Page 1 answers the reader's first questions in order: verdict, what image was checked,
what supports the verdict, what needs review, and what to do next. A full-width verdict
panel leads into a sanitized preview and explicit signer-trust context. Six evidence cards
form a 3-by-2 grid: source declaration, signed history, editable tags, experimental detector,
stored-file integrity, and pixel/processing context. Each card resolves completed findings
and frozen primary references. A compact legend and next step complete the page.

Page 2 shows the same preview area, a JPEG Q35 copy, and an eight-times-brightened absolute
difference. These are encoding illustrations, with the recipe printed alongside them.
Eight measurement cards form a 2-by-4 grid. Each supplies the actual value and unit,
qualitative camera-photo behavior, qualitative AI-image behavior, finding IDs and references.
The local-detail grid describes relative detail in the native center. Reviewer-note excerpts
are explicitly unverified. Full notes, citations, recipes and structured findings remain in JSON.

Warm ivory, charcoal and bronze support readable print. Scoped red borders mark valid signed
generative declarations. Amber requests review. Green means the named integrity/signature
check passed. Blue is context. Missing measurements remain unavailable. Text is escaped and
bounded without shrinking type or creating a third page. Long notes are excerpts in the PDF.

## Interpretation constraints

Brightness, contrast, tonal variety, local detail, periodic grids and JPEG changes overlap
between camera and generated images. No qualified population reference bands exist in this
product. Comparisons therefore explain behavior without invented normal/AI numeric ranges.
The detector response is uncalibrated and has no validated origin cutoff. Four Deep views
are processing views of one image. Colored evidence cards do not localize AI-generated pixels.
Signer trust, signed declaration scope and the truth of the depicted scene remain separate.

Primary references frozen into reports include C2PA technical guidance [R1], IPTC Digital
Source Type vocabulary [R7], detector research [R2/R3], JPEG/content-bias research [R8],
Pillow measurement recipes [R5], and camera-fingerprint research [R10]. Existing exact IPTC
terms and provenance semantics were preserved. See `services/api/app/references.py`.

## Backend changes

- Admission checks the complete render request against the 2 MiB child-input bound before
  committing a queued report. UTF-8 snapshots are transported without ASCII re-escaping.
- Preview reads are bounded to the allowed byte count and fail with a controlled response.
- Recoverable rendering/process failures retry up to the configured three attempts. Lease
  recovery clears stale ownership; replacement workers fence obsolete completion attempts.
- The bounded rendering child parses its output strictly, enforces the compact page limit,
  and rejects active actions and annotations. The parent rejects malformed PDF transport.
- `visual_report.py` dispatches versioned policies. `compact.py` owns the fixed layout;
  `reader.py` owns source-linked metric comparisons. Legacy rendering remains available
  only for legacy snapshot policies. Unknown policies fail closed.

## Executed verification

- Full backend regression with the qualified real CF-224 checkpoint: **125 passed**.
  One existing Starlette/httpx deprecation warning remains.
- Seven new failure/regression tests cover Unicode transport, oversize admission without
  orphan jobs, transient retry, corrupt output, stale worker fencing, long hostile notes,
  and rejection of a three-page render.
- Presentation QA re-rendered **21 frozen development snapshots**, each exactly two pages,
  with resolvable references, extractable text and no page annotations. These include camera
  sources, generated sources, compressed copies, a contradictory test declaration and a
  one-pixel transport example. This reuses prior findings and supplies no new accuracy result.
- Generated-source pages were rasterized and visually inspected for placement, readable
  units, scoped colors and page boundaries. Camera and owned sample pages were also rendered.
- The normal API and qualified model worker completed a fresh Deep analysis of owned QA
  artwork, created a new two-page PDF, exported JSON/ZIP, and passed offline byte/reference
  verification. Its test credential is explicitly illustrative and supplies no accuracy result.
- Browser regression: **40 passed**, zero skipped/flaky, across 360, 768, 1024 and 1440 pixels.
  Case-workflow downloads assert exactly two PDF pages and retain the included reviewer note.
- Ruff, OpenAPI export, TypeScript generation/typecheck and production build passed. Both
  Python environments passed dependency checks; the production npm audit reported zero vulnerabilities.

Machine-readable receipts are in `compact-report-20261117/`. Raw image-bearing development
reports remain ignored under `.data`. The website sample and cover are intentionally published
owned QA assets. Final local verification completed on 2026-11-18 (Asia/Karachi).
