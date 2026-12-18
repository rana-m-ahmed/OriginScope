# 01 — Product and design strategy

## Who uses OriginScope

These roles come from what the product supports. No invented research is implied.

| Role | Evidence in the product | Core job | What they fear |
|---|---|---|---|
| **Verifier** (newsroom, trust and safety, researcher) | Anonymous 24-hour inspection, Quick and Deep modes, report and PDF | Learn quickly what can and cannot be said about one image | Over-claiming; losing work on reload |
| **Investigator** | Owner key, cases, notes with revisions, retention, history, case reports | Build a defensible record across several images over days | Notes or reports drifting from the evidence; accidental erasure |
| **Evaluation engineer** | Benchmark Lab, preflight, frozen runs, exports | Measure detector behaviour on a declared dataset reproducibly | Misleading metrics; unreproducible runs |
| **Report reader** (often not the author) | READY-only reader, PDF, verification hashes | Understand the conclusion and its limits without the app | Confusing a headline with proof |

## Journeys

1. **Check one image.** Inspect → choose a file → Quick or Deep → watch the checks → read the verdict and its evidence channels → report or PDF → keep in a case, or delete.
2. **Build a case.** Cases → unlock → create a case → attach images with retention consent → analyze → notes → report with notes → history.
3. **Evaluate.** Benchmark Lab → choose a case or import a manifest → preflight → queue a run → read metrics → verified export.
4. **Read a report.** Reader → verdict and next action → evidence drawer → exhibits → sources → verified downloads.

## Information architecture

**Navigation: Inspect · Cases · Benchmark Lab · Guide.** The brand links to the overview.

- Quick Check and Deep inspection stay **one destination with a depth choice**. They share intake, results and
  report flows, and differ only in the stages requested. Two nav entries would duplicate the page and add a
  decision before the user has a file (Hick-Hyman law).
- **There is no Reports index.** Report access is an in-memory grant per inspection or case, and there is no
  owner-wide report list API. A Reports page could only be empty or fake. Reports are reached from the
  inspection, from case history and from the reader's breadcrumb.
- "Evaluation lab" is renamed to **Benchmark Lab**, the name the page section, tests and docs already use.
- **The overview (`/`)** keeps the product story and adds a real "Continue" panel. When a workspace session is
  unlocked it lists the most recently updated cases from the existing cases API. With no session it says so.
  There are no vanity statistics.

Every page uses one **PageHeader**: an eyebrow naming the area, a title, one sentence on what the page does,
and at most one primary action. The reader and the case detail add a breadcrumb.

## Design direction: Optical Editorial Lab

- **Light-first.** A cool paper background with white working surfaces. Depth comes from hairline borders and one
  soft elevation, not heavy shadows. The previous dark header and hero are removed.
- **Editorial type.** One display serif moment per page (the landing hero and the report verdict). Everything
  else is a precise grotesque with tabular numerals.
- **Instrument precision.** Measurements, hashes and identifiers use a monospace stack. Evidence is laid out as
  aligned rows with registration ticks, like an instrument readout.
- **Semantic color means state, never channel.** Each evidence channel has an icon and a label. Color only
  says verified, editable or unverified, caution, error, processing or human annotation. Every colored status
  also carries text and a glyph.
- **One signature 3D moment.** A CSS-3D "evidence stack" on the landing separates an image into its layers:
  pixels, editable tags, signed record and detector reading. The existing lazy three.js optical scene stays
  inside the evidence explorer, with its tested fallbacks. Workspaces have no 3D.

## Scientific integrity rules for the UI

1. Evidence channels are always shown separately: signed provenance, signer trust, editable metadata,
   generator traces, technical measurements, detector score and reviewer notes. There is no combined score.
2. A detector score is always labelled "uncalibrated" and shown with its band, never as a percentage or a probability.
3. "Unclear" is never styled as reassuring (no green). Green is used only for a named check that passed, such as
   "Stored bytes match your upload".
4. A limitation sits next to the claim it limits, not in a footer.
5. Reviewer notes are visually distinct from findings (annotation color and label "Unverified note").

## Component strategy

Reuse, don't fork. All controls derive from tokens in `app/theme.css`:

- **Shell:** `SiteNavigation` (desktop row, compact mobile row), `PageHeader` and `Breadcrumbs`.
- **Primitives as classes:** `.button` (primary, secondary, quiet, danger; sm and md), `.field`, `.panel`,
  `.chip` (state), `.segmented`, `.stat`, `.data-table` and `.dropzone`.
- **Evidence:** `EvidenceChannels` (new; derived only from existing findings and stages), `VerdictCard`
  (restyled), `StageChecklist` (replaces the stage `<details>` while running).
- **Brand:** `Brand` (symbol and wordmark), plus SVG and PNG assets in `public/brand`.

## Responsive strategy

The required widths are 360, 390, 768, 1024, 1440 and 1920 px.

- The shell is one 56 px row on phones (symbol plus four short links) and a 64 px row on desktop, so the
  first viewport goes to content.
- Two-column work layouts collapse to one column below 900 px. The primary action stays above the fold.
- Tables become scrollable regions with labelled captions and sticky first columns. Charts keep their labels
  inside the chart width.
- Content max widths are 1200 px for the app and 72 characters for reading measures.

## Accessibility requirements (WCAG 2.2 AA)

- 4.5:1 text contrast and 3:1 for UI boundaries and focus.
- Visible 2 px focus ring with offset.
- Targets at least 24 px, and 40 px for primary controls.
- Semantic landmarks. Live regions for status changes.
- Dialogs use `<dialog>` with focus return.
- `prefers-reduced-motion` removes all non-essential motion.
- axe with zero violations is kept as a test gate.

## Accepted constraints

- Instrument Sans (already installed) is used for UI instead of adding Geist or Inter. It is a contemporary
  grotesque with variable weights, so it meets the brief without a new dependency.
- The monospace face is the platform stack (SF Mono, Cascadia or Consolas), because no mono font is installed and
  adding one is not essential.
- Dark mode is dropped for this release. Light-first is the brief, and an unmaintained second theme was itself
  a source of inconsistency.
