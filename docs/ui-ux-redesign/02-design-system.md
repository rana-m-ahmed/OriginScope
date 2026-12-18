# 02 — Design system: Optical Editorial Lab

Everything below exists in code. Tokens live in `apps/web/app/theme.css`; components consume them through
`apps/web/app/styles.css` (ordered sections 1–11) and a small set of React primitives.

## Identity

**Concept: registered aperture.** An image frame and an optical aperture are registered on one another. Their overlap,
the filled lens, is the origin under examination. It avoids magnifiers, shields, robots and AI sparkles. It holds at
16 px because the lens is a solid shape, and it works in one color.

| Asset | File | Use |
|---|---|---|
| Primary logo (mark + two-tone wordmark) | `public/brand/wordmark.svg` | Documents, light backgrounds |
| Monochrome logo | `public/brand/wordmark-mono.svg` | Single-ink print, embossing |
| Compact symbol (color) | `public/brand/mark.svg` | Small spaces, light backgrounds |
| Compact symbol (mono) | `public/brand/mark-mono.svg` | `currentColor` contexts |
| App icon / favicon | `public/brand/icon.svg`, `icon-32.png`, `apple-touch-icon.png` (180), `icon-512.png` | Browser tab, home screen |
| In-app lockup | `components/brand.tsx` (`Brand`, `BrandMark`) | Header, footer, 404 |

Geometry is frame `(4,11,17,17) r3` and aperture `(19,13) r9` on a 32-unit grid, with a 2.2-unit stroke. The
wordmark is "Origin" in ink and "Scope" in slate, set in Instrument Sans 620 with -0.028em tracking. Clear space
is half the symbol height. Do not rotate the mark, add effects, or recolor the lens with anything except
the accent or `currentColor`.

## Color

Neutrals carry the interface; color carries **evidence state**, never the evidence channel. Every colored status
also has a text label and a glyph.

| Token | Value | Role | Contrast |
|---|---|---|---|
| `--bg` | `#F7F8FC` | Page | — |
| `--surface` | `#FFFFFF` | Working surfaces | — |
| `--sunken` / `--sunken-2` | `#F1F3F8` / `#E9EDF4` | Wells, segmented tracks, disabled | — |
| `--text` | `#121827` | Primary text | 16.7:1 on bg |
| `--muted` | `#5B6577` | Secondary text (brief's `#647084` was only 4.7:1) | 5.5:1 on bg |
| `--border` / `--border-strong` | `#E6EAF1` / `#D3D9E4` | Decorative dividers | — |
| `--control-border` | `#8A94A6` | Input boundaries | 3.06:1 (UI 3:1) |
| `--accent` | `#365BE3` | Primary action fill, focus ring | white on it 5.6:1 |
| `--accent-ink` | `#2B4BC4` | Links, accent text | 6.8:1 on bg |
| `--teal` | `#16A6A0` | Fill only (indicator, legend, completed stage) | not for text |
| `--verified` (+ `-soft`, `-line`) | `#0B7570` | A named check passed | 4.9:1 on its soft |
| `--caution` (+ `-fill`, `-soft`, `-line`) | `#8C5A0B` | Editable or unverified claims, review | 5.2:1 |
| `--danger` (+ `-fill`, `-soft`, `-line`) | `#B7313C` | AI indicators, invalid, destructive | 5.3:1 |
| `--processing` (+ `-soft`) | `#2B4BC4` | Queued and running | 6.5:1 |
| `--annotation` (+ `-soft`, `-line`) | `#6941C6` | Human reviewer notes | 5.8:1 |

The brief's teal `#16A6A0`, amber `#C68A25` and red `#D64B55` measure about 3:1 and 4.2:1 on white. They are
kept only as fills; text uses the darker ink variants above. "Unclear" is never green.

## Typography

| Role | Face | Size / line | Notes |
|---|---|---|---|
| Display (landing hero, verdict title, landing section titles) | Instrument Serif 400 | `clamp(52px, 8.4vw, 112px)` / 0.92 | One editorial moment per view |
| Page title (h1) | Instrument Sans 600 | `clamp(30px, 3.6vw, 40px)` / 1.15, -0.03em | |
| Section (h2) / subsection (h3) | Instrument Sans 600 | 21 / 18 px | Balanced wrapping |
| Body | Instrument Sans 400 | 16 / 1.6 | `ss01`, `cv11` |
| Secondary | Instrument Sans 400 | 14 px, `--muted` | |
| Label / eyebrow | Instrument Sans 600 | 12.5 px, 0.06em, uppercase | `.eyebrow` |
| Buttons / nav | Instrument Sans 600 / 560 | 14 px | |
| Numbers | Instrument Sans | inherit | `.tabular` (tabular numerals) |
| Hashes, IDs, detector bands | Platform mono stack | 12.5 px | `.hash`, `code` |
| Report reader | Source Sans 3 / Source Serif 4 (pinned TTF) | unchanged | Shared with the PDF renderer |

No font dependency was added. Instrument Sans was already installed and fills the brief's Geist and Inter role.

## Space, shape, elevation, motion

- **Space:** 4 px base: `--s-1` (4) … `--s-24` (96). Page gutter `clamp(16px, 4vw, 40px)`; shell 1200 px (1280 px from 1600 px wide).
- **Radius:** controls 6 px, cards and inputs 10 px, panels 14 px, chips are pills. Nothing else.
- **Elevation:** `--shadow-1` (resting), `--shadow-2` (raised or hover), `--shadow-3` (dialogs only).
- **Controls:** heights 32, 40 and 48 px. Focus is a 2 px accent ring with a 2 px surface gap (`--ring`).
- **Motion:** durations 120, 200, 320 and 560 ms. `--ease-out` for entrances, `--ease-in-out` for state swaps.
  Entrances animate **transform only**, so text is never translucent. The first build faded opacity, and axe
  caught mid-fade contrast failures; that fix is now a rule.

## Components

| Component | Where | Notes |
|---|---|---|
| `SiteNavigation` | `components/site-navigation.tsx` | Icon and label links, the current page as a raised tab, an unlocked-workspace indicator. On phones: one 56 px row, short label "Lab" with the full accessible name kept. |
| `PageHeader` | `components/page-header.tsx` | Eyebrow, h1, intro, optional actions and breadcrumbs |
| `Icon` | `components/icons.tsx` | 23 line icons; 20-unit grid; 1.6 stroke; always paired with text |
| `EvidenceChannels` | `components/evidence-channels.tsx` | One row per channel, derived only from findings and stage status. Gaps are shown as "Unavailable" rows. |
| `VerdictCard` | `components/verdict-card.tsx` | State glyph, serif title, uncalibrated detector band, next step, limits |
| `ContinuePanel` | `components/continue-panel.tsx` | Current in-tab inspection and recent cases (real API data only) |
| `ImageStudy` | `components/image-study.tsx` | Signature CSS-3D evidence stack with pointer tilt (motion on only) |
| Buttons | `.button`, `button` + `.secondary`, `.quiet`, `.danger`, `.button-sm`, `.button-lg` | Variables `--btn-bg`, `--btn-fg` and `--btn-border` per variant |
| Inputs | `input`, `select`, `textarea`, `label.check`, `label.choice`, `.upload-dropzone` | A styled native file button; a dropzone with local preview |
| Status | `.chip-{verified, caution, alert, processing, muted, neutral}`, `.status-chip`, `.status-text` | |
| Segmented control | `.segment[aria-pressed]`, `.perspective-choice` | Case sections, evidence explorer |
| Data | `.data-table`, `.table-scroll` (focusable labelled region), `.stat-row`, `.metrics-grid` | |
| Disclosure | `details` / `summary` with a rotating chevron | Excluded from the reader subtree |
| Dialog | native `<dialog>` with backdrop blur and an entrance | Used by `ConfirmAction` |
| Stage checklist | `.stage-checklist` | Real stage statuses and counts; no invented percentages |

## Boundaries

- App element rules exclude `.investigation *`, so the versioned report stylesheet keeps control of its own elements.
- Report colors are frozen per reader policy. `investigation-reader-v6` uses `packages/report-theme/tokens-v5.json`
  (aligned with this system) in both the web reader and `brief.py`; v1–v5 documents keep their original tokens.
- Light-only: dark mode was intentionally dropped (see 01).
