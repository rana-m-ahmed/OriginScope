# Complete requested-check report — 2026-12-01

## Delivered

New reports use `report-v11` and the frozen `investigation-reader-v7` projection. The web reader and PDF
now list every requested analysis stage, including detector, metadata, credentials, measurements and optional
diagnostics. Each row says whether the check completed, was unavailable, did not apply, failed, was cancelled
or remained unfinished when the report was saved. A completed check links to its finding and source references;
an unavailable check is explicitly neutral about image origin. The exact finding values and method recipes
remain in `report.json`.

The report includes the actual CF-224 response when inference completed, while distinguishing the numeric
model response from an origin probability. The v7 explanation identifies strong (>=0.85), elevated
(0.60-<0.85), weak (0.40-<0.60) and low (<0.40) development bands. A low response is not evidence that an
image came from a camera. Detector unavailability and other non-completed states remain explicit.

The checklist appears in the shared web/PDF reader projection and is validated against the immutable snapshot.
Prior reader policies keep their frozen projection and print layout. No model inference, image processing or
new origin decision runs while building or rendering a report.

## Verification

| Check | Result |
|---|---|
| Focused report tests | 18 passed |
| Full backend suite | 280 passed, 6 skipped |
| Ruff, OpenAPI export, generated TypeScript contracts, web typecheck and production build | Passed |
| Real local API → worker → qualified CF-224 → report flow | Passed; detector returned `0.0002034343488048762`; the v7 report contained all 7 requested checks and rendered to a 3-page PDF |
| PDF layout inspection | All 3 pages of the archived v7 report fixture were readable, with no apparent clipping; evidence states, model response, measurements, limits and sources were visible |
| Browser suite, qualified model enabled | 48 passed across 360, 768, 1024 and 1440 px, using 2 workers |
| Timed-out browser flows | 4 reruns passed with 1 worker |

The initial 6-worker browser run had three 45-second analysis waits time out while the single local worker
was processing concurrent analyses; 45 other tests passed. The affected flows passed individually, and the
complete suite then passed with bounded concurrency. This was an execution-capacity issue, not a change to
the analysis completion contract.

Automated browser accessibility checks ran in the existing end-to-end flows. The browser suite is not a
substitute for a first-time-reader study, formal tagged-PDF accessibility certification, or cross-browser
field testing. The detector remains an experimental signal without a calibrated probability or general
accuracy claim.
