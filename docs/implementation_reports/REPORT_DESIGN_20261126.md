# Image origin report redesign

26 November 2026

## Design decisions

The old report put the same visual weight on routine custody checks, possible JPEG processing traces and the evidence behind the verdict. Its navigation and duplicated branding delayed the summary on a phone. The new reading order answers how the result was reached and what to do next before opening supporting measurements.

| Reader question | Design |
| --- | --- |
| What is the verdict? | Put the existing policy verdict in the largest type on the first screen and first PDF page. Keep the requested automated-assessment disclaimer in the report header. |
| Which image did OriginScope examine? | Show the verified preview beside the result on large screens and immediately below it on small screens. Use the actual upload as the main visual. When copy-move supplies valid geometry and the original orientation is known, outline the first measured pair and name it in the caption. |
| What did we find? | Lead with the signed source record. Bring up meaningful processing observations, explain each in ordinary language and put file handling further down. In the PDF, the first page carries the three highest-priority rows and the next page carries the rest. |
| What did the model detect? | Identify CF-224. Show its observed response on a 0–1 scale only when a persisted, completed model result exists. Give a plain status for unavailable or failed inference. Explain the current verdict policy alongside the result. |
| What can I compare? | Show observed differences within this image. Put caveats and qualitative comparisons behind descriptive controls in the web reader. Current evidence supports neither a population-wide normal range nor an origin cutoff. |
| Can another reader review it? | Keep the saved findings, method versions, source references, reviewer notes, report identifiers and checksums accessible in the existing views and exports. |

Body text uses Source Sans 3. Source Serif 4 gives the verdict and section heads a distinct hierarchy. The verdict sits on a dark navy panel, and figures and evidence rows sit on light backgrounds with dark text. Result meaning is conveyed by words as well as visual emphasis. A candidate JPEG history uses the actual measured position on the repeating 8-pixel grid and leaves the absolute crop distance unknown.

## Policy and custody

The report projects the existing origin summary from the same stored findings and verdict used by the analysis. With the current evidence policy, a verified, trusted, non-conflicting signed AI creation record can support **AI detected**. Insufficient evidence yields **Unclear**. The experimental model score and CPU image checks supply context. There is no calibrated model cutoff in the active policy.

New snapshots use report-v11 and investigation-reader-v5. Older saved reports retain their layouts and projections. The new web reader and PDF use one frozen document for the verdict, the model result, policy explanation, measured preview coordinates and sources. The report preview is checked against its stored SHA-256. Full numerical precision and all finding IDs remain in JSON.

## Verification approach

- Re-run the backend and production Chromium suites. Check the live reader and exports for an inconclusive JPEG and a detected pair of repeated areas on separately uploaded fixtures.
- Verify both sides of the AI model section using the live unavailable state and an archived real CF-224 observation. Exercise trusted signed declarations through the test suite.
- Inspect the mobile layout and first-page PDF at rendered size. Test focus, image enlargement, web disclosure controls, overlay alignment and scoped axe checks. Verify the original database and earlier reports using a read-only connection.

The [web layout](../../apps/web/components/report-brief.tsx), [reader projection](../../services/api/app/report_document.py) and [PDF layout](../../services/worker/reporting/brief.py) implement this design.

## Verification results

The full suite passed 233 backend and 48 Chromium tests. Six optional model and runtime checks were skipped. The live JPEG report showed the measured (5, 3) grid candidate. The repeated-area report displayed its measured A/B pair. Both uploaded fixtures generated PDF, JSON and ZIP exports that passed checksum and reference verification. The real archived CF-224 response replayed with an **Unclear** verdict. The current cloud environment reports CF-224 unavailable.

Responsive browser checks covered 320, 390, 768 and 1,440 pixels, with scoped axe checks, image enlargement and overlay alignment. Both live PDF examples used two A4 pages. The original database kept its exact SHA-256, passed SQLite quick check and foreign-key checks, and replayed six saved reader documents. Five READY reports retained their original PDF and JSON checksums. An existing ERROR record had no stored exports.
