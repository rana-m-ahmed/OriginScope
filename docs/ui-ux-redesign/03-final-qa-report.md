# 03 — Final QA report

Date: 2026-11-28. Environment: local `run_local` stack (API, worker, production Next build) with the qualified
CF-224 model enabled, on Windows, using Playwright Chromium.
Screenshots: `.data/ui-redesign/before/` and `.data/ui-redesign/after/`. These are 11 screens × 6 widths each, plus
`after/12-likely-ai-*` and `after/13-focus-*`. They are kept out of git per repo policy and can be regenerated with
`SURVEY_LABEL=after npx playwright test -c playwright.visual.config.ts`.

## Tests actually executed (final run)

| Check | Command | Result |
|---|---|---|
| Backend | `python -m pytest -q` | **278 passed**, 6 skipped |
| Lint | `python -m ruff check services scripts` | Passed |
| Types | `npx tsc --noEmit` | Passed |
| Production build | `npm run build` (clean `.next`) | Passed, 7 routes |
| Browser e2e incl. axe WCAG 2.2 AA, overflow, downloads, motion | `EXPECT_CF224=1 npx playwright test` against `run_local` | **48 / 48 passed** (360, 768, 1024, 1440 px) |
| Visual survey | `visual/survey.spec.ts` | 66 captures; **0 px horizontal overflow**; no console errors except the known 401 (below) and the intentional 404 |
| Keyboard walk | Scripted Tab order on `/analyze` | Logical order; every stop shows a 2 px outline or a 3 px ring |

### Failures found during QA (and fixed)

1. **axe color-contrast (9 tests at first run).** The staggered opacity fade-ins left text measurably translucent,
   for example `#717989` (muted at about 85% opacity). Fix: all entrances animate transform only, now recorded as a system rule.
2. **axe scrollable-region-focusable.** The benchmark results table scrolls but could not receive focus.
   Fix: it is now a labelled, focusable region.
3. **upload-drop e2e.** The new preview card dropped the `.selected-file` hook. Restored on the filename.
4. **24 px overflow at 360 px** in a selected case. Grid items with scrollable tabs refused to shrink. Fix: `min-width: 0` on layout children.
5. **Hero stack overlapping the hero facts on phones** and an **evidence panel clipped at 360 px.** Fixed by adding stage spacing and `minmax(0, 1fr)`.
6. **Focus ring delayed 200 ms** on the dropzone and controls by a color transition. Fix: focus states have zero-duration transitions.
7. **Section eyebrows rendered as muted body text.** A specificity bug; fixed.

## QA passes

**1 · Product design.** One identity across shell, app, reader and PDF (new reports). The serif display appears only at
editorial moments: hero, section titles and verdict. Everything else is a consistent grotesque scale, a single
radius ladder and three elevations. Weak spots remaining: the report reader keeps its earlier layout (now in the new
palette), and its crop exhibit is sparse at desktop widths.

**2 · HCI and usability.**

| Heuristic | Result |
|---|---|
| Visibility of system status | Live stage checklist with real counts; stepper with completed steps; workspace indicator in the header |
| Recognition over recall | Evidence channels summary; images named "Image 2 · JPEG · 720 × 480" instead of UUIDs in note scope and history; runs labelled by date |
| Error prevention | The depth-specific "examines / cannot establish" panel appears before upload; a disabled primary button is visually disabled |
| Hick-Hyman law | One Inspect entry with a depth choice |
| Fitts's law | 40 to 48 px primary targets |
| Gestalt | Channels in one bordered list; details grouped under one label |

Remaining friction: the case workspace still exposes retention consent and Deep mode as separate controls;
benchmark registration lives inside collapsed sections.

**3 · Accessibility.**
- axe WCAG 2.2 AA shows zero violations on all asserted pages at four widths.
- Text contrast is computed in `02-design-system.md`, and the fill-only colors never carry text.
- Status is never color-only: each chip has text and a glyph, and verdicts have a glyph.
- Reduced motion removes entrances and pointer tilt; the 3D stack renders as a static composition.
- The phone nav keeps full accessible names: "Lab" is visual, "Benchmark Lab" is announced.

Not verified: real screen-reader sessions (NVDA or VoiceOver) and Safari/Firefox rendering.

**4 · Frontend engineering.**
- The stylesheet was rebuilt as one token-driven, ordered system with no override layers.
- New components are small and derive only from existing contracts.
- No new dependencies; strict TypeScript passes.
- three.js stays lazily loaded (the largest chunk, 134 KB gzipped, is not on the initial path).
- App element rules exclude the report reader subtree, so the versioned report styles are not disturbed.

**5 · Scientific integrity.** Verified with a real generated image (`after/12-likely-ai-1440.png`):

- The headline "Likely AI-generated" sits above separate channels.
- Signed history is amber ("valid · signer not trusted"), generator traces are red ("can be copied"), and the
  detector reads "strong · 0.94 uncalibrated, not a probability".
- No combined score anywhere. "Unclear" is styled neutral, never green.
- The Guide's result key was **wrong** (S1: it said AI detection required a trusted signer) and now matches origin-verdict-v2.
- Low scores are explicitly "not evidence of a camera photo". Reviewer notes are labelled unverified.

**6 · End-to-end journeys** (all executed by the e2e suite against the live stack):

- Image intake by file picker and drag-drop, with validation and retry after a lost response.
- Analysis polling and cancel.
- Case creation, notes with revisions and history.
- Report generation; HTML reader with zoom, expiry and a corrupt-picture refusal.
- PDF, report JSON, reviewer ZIP and analysis JSON, all verified by SHA-256, including the mismatch path.
- Confirmed deletion with focus return.
- Benchmark register, run and verified export.
- Session lock and restore.

## Cross-layer regression checks

| Item | Status |
|---|---|
| Latest reviewer notes omitted from reports | **Fixed.** The query kept the oldest 50; it now keeps the 50 most recent in reading order. New test: `test_case_report_keeps_the_latest_fifty_notes_in_reading_order`. |
| READY shown as failed | Not reproduced (reader e2e passes). |
| Quick Check PDF and HTML exhibit differences | Not reproduced; both render the frozen reader document. |
| Timing-sensitive animation test | **Fixed.** Fixed sleeps were replaced with a check that the frame counter stays still across 30 browser frames. |
| Mobile report readability | Improved: the site header is 56 px and non-sticky on phones, so the verdict reaches the first viewport sooner. No overflow. Layout otherwise unchanged. |

## Known issues and remaining limitations

- `GET /v1/session` returns 401 when no workspace is unlocked, so every public page logs a console error. Removing
  it needs an API contract change (for example 204 with an empty body). This is left for a separate change.
- Full-page screenshots in Chromium look tinted (`#ebeefa`) because the sticky header's backdrop filter is
  applied during stitching. Viewport captures and real rendering are `#f7f8fc`.
- The report reader received the new palette (`tokens-v5`, new reports only) but not a structural redesign.
  Masthead ordering on phones and the sparse crop exhibit are candidates for a reader-v7.
- Rendering was checked in Chromium only. No real screen-reader session was run. The 1920 px layout was checked in the
  survey but is not asserted by e2e.
- Dark mode was removed (light-first scope).
- The previous brand SVGs (`mark-dark.svg`, `mark-light.svg` and `wordmark-dark.svg`) were deleted; nothing referenced them.
  The PNG icons were regenerated from the new `icon.svg`.
