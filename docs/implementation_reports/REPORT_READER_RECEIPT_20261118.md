# Visual investigation reader and editorial PDF

New report revisions use `report-v6` and `investigation-reader-v1`. A frozen, typed reader document
supplies the interactive HTML report and editorial PDF. Saved older snapshots and PDF bytes retain
their original policies. Detector weights, native preprocessing, verdict policy and qualification
limits are unchanged.

## Delivered experience

The result leads the report, followed by a large uncropped sanitized image, three evidence rows and
a specific next action. The reader provides Overview, Evidence, Measurements and Sources navigation.
Evidence rows open a keyboard-accessible dialog with the observation, meaning, alternative viewpoint,
method and source identifiers. The picture opens a bounded zoom dialog with keyboard zoom/reset,
Escape dismissal and focus restoration. Preview resolution is explicit.

Processing responses use four directly labeled dot rows on a common 0-1 axis, with no cutoff or
origin-probability claim. Separate vector exhibits explain geometric model crop coverage and native
Haar detail energy. Crop geometry is never overlaid on an orientation-mismatched image. Supporting
measurements use aligned values and units, with an expandable hypothetical comparison guide.
References retain primary titles, issuers, dates, scope and source links in the reader.

The PDF uses white paper, charcoal/slate text and bronze accents. Locally embedded Source Sans 3
and Source Serif 4 replace the generic small-type card layout. Official Adobe revisions, hashes and
OFL notices are committed with the fonts. Web and PDF consume the same theme-token file.
Body text is 11.5pt, with 9.5pt captions and sources. Reference blocks stay together. Content flows
instead of shrinking or truncating automatic interpretations. Quick PDFs condense the supplemental
detail chart; the full selected measurements remain available in the reader and JSON.

The final sample Deep investigation is three pages. The retained presentation QA set uses two or
three pages. There is no two-page product cap for the new policy. Long reviewer notes are explicitly
excerpted in the PDF and remain complete in the reader/JSON. Unsupported note scripts receive a
visible PDF notice instead of broken glyphs; the HTML viewer uses browser font fallback.

## Data flow and compatibility

`contracts.py` defines the reader types. `report_document.py` builds the deterministic projection
from completed findings, frozen references and factual stage availability. The projection is embedded
once in the immutable snapshot without duplicating its image. New OpenAPI and TypeScript types are
generated from Pydantic. The reader uses `GET /v1/reports/{report_id}/document` after generation.

The typed endpoint enforces existing evidence/case authorization and READY state. It returns the
frozen document and hashed sanitized preview, with no-store headers. The PDF, endpoint and offline
bundle verifier reject unresolved references or projections inconsistent with the snapshot.
The ZIP remains the same three-artifact format. Existing PDF/JSON/receipt/bundle access is preserved.
Legacy revisions return an explicit legacy-format response from the new reader endpoint and retain
their existing PDF download. Generating a new revision creates the new presentation.

`editorial.py` owns the new flowing PDF. `visual_report.py` dispatches by policy and keeps legacy
renderers. The bounded rendering child still limits input, output, runtime and active PDF content.
The Next.js report route is a client-readable HTML document; it does not force mobile readers into
a PDF canvas. A narrowly scoped monorepo Turbopack root resolves the shared theme tokens.

## Private access and failure behavior

Report capability keys stay in a bounded in-memory map, never browser storage or URL parameters.
Saved owner sessions reuse the existing HttpOnly cookie. Opening a quick report after a full reload
requires reopening it from its inspection, while saved workspace reports can recover through their
authorized session. Lock/expiry clears viewer data. A small periodic authorization check removes
expired/deleted reports and revokes picture Blob URLs. Requests abort and object URLs are revoked
on unmount or access changes.

The browser verifies the image SHA-256 before creating a local Blob URL. Invalid pictures remain
undisplayed. Downloads reuse SHA-256 verification. Preparation, generation failure, legacy format,
lost capability, expired access and connection retry states have explicit user-facing handling.
All dynamic PDF markup is escaped and HTML uses React text rendering.

## Verification

- Full qualified real-model backend suite: **180 passed**, including new shared-document and renderer tests.
- Focused report regression: **31 passed** across report lifecycle, retry/fencing, legacy pagination,
  reader authorization/immutability, traceability, image placement, embedded fonts and hostile notes.
- Frozen presentation QA: **22 reports rendered**, each two or three pages, with a pictured preview,
  extractable text and no page annotations. These reuse development findings, not new accuracy evidence.
- A fresh normal API/worker Deep run produced the new PDF/JSON/ZIP and passed offline byte/reference checks.
- Phone and desktop viewer tests cover evidence detail, accessible image zoom, keyboard reset/focus,
  export verification, comparison guide, corrupt-image refusal, access expiry and lost in-memory grants.
- The complete browser results and final build/static checks are recorded in the adjacent machine receipt.

The full browser regression passed **48 tests** across 360, 768, 1024 and 1440px, with no skips or
flaky cases. Four final phone/desktop release checks also passed after the last viewer refinements.
Ruff, OpenAPI/TypeScript generation, typecheck and production build passed. Both Python environments
passed dependency checks; the production npm audit reported zero vulnerabilities.

Rendered source/camera/example PDFs and phone/desktop screenshots were visually inspected. Automated
WCAG checks are engineering evidence, not a substitute for the planned three-person lay-reader study.
That human comprehension study has not been executed. No PDF/UA conformance is claimed.

Raw image-bearing QA artifacts remain under ignored `.data`. Only sanitized receipts and the owned,
explicitly illustrative public sample/cover are included in the repository. Existing user records
were preserved during local service restarts. Docker and public deployment are outside this delivery.
