# 00 — Baseline UI/UX audit

Audited on 2026-11-28 against `main` at `2943ef5`, plus the uncommitted origin-verdict-v2 work.
The 2026-11-23 audit (revision `12ac681`) was used as a list of claims to re-check, not as evidence.

Method: source review of every route and component in `apps/web` plus `visual/survey.spec.ts`. The survey drove
the running local stack (API, worker and qualified CF-224) through 11 screens at 360, 390, 768, 1024, 1440
and 1920 px. It recorded full-page screenshots, horizontal overflow and console errors. Before images are in
`.data/ui-redesign/before/` (ignored; images are never committed).

Severity: **S1** blocks a task or misleads the user; **S2** is serious friction; **S3** is quality debt; **S4** is polish.

## Application map

| Route | Purpose | Main components |
|---|---|---|
| `/` | Landing: hero image study, evidence explorer (three views, lazy three.js scene), report outline, cases CTA | `landing-motion`, `image-study`, `evidence-perspectives`, `hero-artwork`, `optical-scene` |
| `/analyze` | Quick Check and Deep inspection (a mode choice): upload, polling, verdict, findings, report, save to case, delete | `workbench`, `analysis-view`, `verdict-card`, `report-controls`, `save-to-case`, `confirm-action` |
| `/workspace` | Unlock with owner key; cases, images, notes (revisions), history, settings, per-image analysis and reports | `private-workspace`, `case-manager`, `case-image-controls`, `case-analysis` |
| `/benchmarks` | Same unlock; dataset registration from a case or manifest, preflight, frozen runs, metrics, export | `case-manager` (benchmarks mode), `benchmark-manager` |
| `/reports/[id]` | READY-only reader with an in-memory grant: verdict, evidence drawer, exhibits, zoom, verified downloads | `report-viewer`, `report-brief`, `report-charts`, `report-access` |
| `/guide` | Methods, result key, privacy, troubleshooting | static page |
| 404 / error | Recovery routes | `not-found`, `error` |

Cross-cutting state comes from three providers in `layout.tsx`: workspace session, inspection (in-memory
evidence token) and report access grants. Tokens are memory-only by design.

## Critical functionality that must not break

These are asserted by the 48 existing browser tests:

- Idempotent upload retry after a lost response.
- Polling and cancel.
- Verified (SHA-256) downloads of analysis JSON, report PDF, JSON and ZIP, including the checksum-mismatch path.
- Confirmed deletion with focus return.
- Owner unlock, lock and restore.
- Cases, notes with revisions, history, retention and erase.
- Report reader zoom, expiry and corrupt-picture refusal.
- Benchmark register, run and export.
- Reduced-motion and WebGL fallbacks.
- axe WCAG 2.2 AA with zero violations on landing, inspect and guide.
- No horizontal overflow.

Accessible names in those tests are the UI contract.

## Findings

| # | Sev | Area | Finding |
|---|---|---|---|
| 1 | S1 | Integrity | The Guide's result key says "AI detected" requires a trusted signed record and that "AI not detected" is unavailable. Since origin-verdict-v2 the product also says "Likely AI-generated" (traces or detector band), "Possibly AI-generated" and "Conflicting evidence". The help text contradicts behavior. |
| 2 | S1 | Results IA | After analysis, the evidence sits behind seven equally weighted collapsed `<details>`. There is no at-a-glance view of which evidence channels ran and what each found (signed history, editable tags, generator traces, detector, pixels). Users must recall what to open. |
| 3 | S1 | Workspace | The note-scope select lists raw evidence UUIDs. History reads "Open analysis 1a2b3c4d" plus a raw `COMPLETED`. Images are identified only by MIME type and SHA-256, with no thumbnail. |
| 4 | S1 | Reports (backend) | Case notes in a report use `ORDER BY created_at LIMIT 50`, which keeps the oldest 50, while the report states "at most 50 latest". A case with more than 50 notes silently drops its newest reviewer notes. Confirms the prior audit item. |
| 5 | S2 | Identity | Two unrelated visual systems: the app is dark green and copper with a condensed display serif; the reader is navy and blue in Source Sans/Serif. The dark header plus dark hero contradicts a light-first product. |
| 6 | S2 | Navigation | "Evaluation lab" in the nav and page title, but "Benchmark Lab" in the section. Mobile nav is a second row of four links (about 96 px) with no current-workspace context. |
| 7 | S2 | Forms | Workspace tabs look like large primary buttons. Disabled primary buttons look like a lighter brand fill, not disabled. The case file input is the unstyled native control; Inspect has a styled dropzone, so the same task has two patterns. |
| 8 | S2 | Benchmark | Dataset issues are shown as raw `SEVERITY: CODE`. Run history reads "Open run 1a2b3c4d" plus a raw status. Metrics render as a bare `<dl>` with no units or context; the full metrics object is a raw `<pre>`. |
| 9 | S2 | Feedback | The detector availability notice appears in the upload panel as an amber callout, reading like a warning on every visit. |
| 10 | S2 | Console | Every unauthenticated page logs `401 Unauthorized` from the session-restore probe. This is noise for developers and the accessibility tooling (it was seen on all 7 public screens). |
| 11 | S3 | CSS | `app/styles.css` (1,743 lines and 453 rule blocks) is six appended design passes that override one another. "Identity and focused refinement" and "Shared application shell" redefine earlier rules, and tokens are bypassed with literal values. |
| 12 | S3 | Type | Instrument Serif (a condensed display face) is used for every page title, at up to about 110 px on the landing. That is strong for one hero but monotonous and hard to scan as a page-heading system. Body uses Instrument Sans; the reader uses Source fonts. |
| 13 | S3 | Reports | Mobile reader: the masthead, toolbar and export controls stack before the verdict. The sticky site header (about 96 px at 360 px wide) plus the reader toolbar consume about a third of the first viewport. The 540 px exhibit minimum from the old audit is no longer present (no overflow measured). |
| 14 | S3 | Motion test | `cinematic.spec.ts` checks that the scene sleeps using two fixed `waitForTimeout` calls (200 and 400 ms). The test is timing-sensitive (prior audit item, still present). |
| 15 | S4 | Copy | Status vocabulary drifts ("Complete", "Partially complete", "Needs attention", raw enums in history and benchmarks). |

## Prior-audit regression checks

| Item (2026-11-23) | Status now |
|---|---|
| Latest reviewer note omitted from reports | **Confirmed**: oldest-50 query (finding 4). The single latest *revision* of each note is selected correctly. |
| Report going READY shown as failed | Not reproduced. Polling sets READY, and the reader e2e passes at all four widths. |
| Quick Check PDF and HTML exhibit differences | Both now use the frozen `reader_document`. The PDF lists the detector separately; not reproduced. |
| Animation tests sensitive to timing | **Still present** (finding 14). |
| Mobile report readability | **Partly fixed**: no overflow, but first-viewport priority is poor (finding 13). |
| 540 px exhibit minimum width | Fixed (0 px overflow at 360 px in the survey). |

## Baseline measurements

- Horizontal overflow: 0 px on all 66 screen and width combinations.
- Console: one 401 per unauthenticated page; one expected 404 on the missing page.
- Existing tests: 48 of 48 browser tests and 277 backend tests pass (6 skipped), with `EXPECT_CF224=1` against `run_local`.

## Technical limitations to design within

- Next 16 App Router; React 19; no UI library.
- `three` is already a dependency and is used only by the lazily imported landing scene.
- Two variable font packages are installed (Instrument Sans and Serif). Report fonts (Source Sans 3, Source Serif 4) are pinned TTFs shared with the PDF renderer.
- Report colors are versioned JSON tokens read by both the web reader and `brief.py`. Changing an existing version would silently restyle already-published reports.
- Tokens are memory-only. Navigation must not drop the inspection or report-grant providers mounted in the root layout.
- The CSP and privacy posture forbid third-party fonts, analytics and CDNs.
