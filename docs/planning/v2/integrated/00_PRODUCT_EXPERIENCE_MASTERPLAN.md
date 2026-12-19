# OriginScope V2 — Canonical Product Experience Masterplan

**Status:** Final consolidated planning authority; implementation remains conditional on W0.  
**Repository:** `rana-m-ahmed/OriginScope`  
**Main baseline verified on 2026-12-19:** `898cb938131f0d2e7d7d8ebb387ecc45a894da17`  
**Canonical planning PR:** #2  
**Planning branch HEAD at consolidation start:** `e8fdd1b15d5caeff09b437a1da25a0f3892b1229`  
**Scope:** Planning documents only. No application implementation changes.

## Executive decision

Build OriginScope as one continuous image-investigation product: an expressive but truthful public introduction, a calm and precise operational workspace, and a report that explains what was examined, what the evidence indicates, and what remains unknown.

The canonical creative direction is **The Evidence Plate**.

> The image is the protagonist. The interface reveals how it was examined, what the system observed, what supports or challenges an interpretation, and what remains unknown.

The canonical application identity is **Optical Editorial Lab**: the existing cool-neutral, blue and teal design system with local Instrument Sans and Instrument Serif fonts. The Evidence Plate is an art direction within that identity, not a competing theme.

Four obligations have equal priority:

1. Scientific integrity — no detector output or visual treatment may imply more than the evidence supports.
2. Workflow integrity — inspection, evidence preservation, case history and reporting must form a coherent and recoverable journey.
3. Visual excellence — strong composition, typography, image treatment and purposeful motion without generic AI-site tropes.
4. Engineering integrity — secure capabilities, bounded retention, version compatibility, accessibility and measured performance.

## Current repository and execution truth

GitHub was rechecked on 2026-12-19:

- Default branch `main`: `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.
- PR #2 remains open, draft and unmerged; base `main`; head `planning/originscope-v2-integrated-experience`; head SHA at the start of this consolidation `e8fdd1b15d5caeff09b437a1da25a0f3892b1229`.
- PR #2 is 44 commits ahead and 0 behind main, containing 20 planning documents.
- PR #1 remains open, draft and unmerged. It is the predecessor; do not close or merge either PR.
- PR #2 has no review submissions or inline review comments at the time checked.
- The local implementation branch/worktree is **UNVERIFIED**: the current execution environment contains the uploaded planning directive but no OriginScope Git checkout. Do not claim local cleanliness or preservation. W0 must inspect the actual machine where implementation will run.

Evidence labels used throughout this package: SOURCE-CONFIRMED, TEST-CONFIRMED, CI-CONFIRMED, DOCUMENTED, INFERRED, PROPOSED and UNVERIFIED. A proposal is not an implemented feature.

## Product model and invariants

The active investigation is a composed context, not a new persisted domain entity. Preserve the existing resources:

- Session and owner identity.
- Temporary workspace.
- Evidence item and its SHA-256 identity.
- Per-evidence capability.
- Individual analysis and its revisions.
- Finding, assessment and method coverage.
- Private case and separately attached evidence.
- Human-authored notes and immutable note revisions.
- Immutable report snapshot and scoped report access.

One analysis belongs to one evidence item. A case organizes multiple evidence items and their individual analyses; it is not a case-wide multi-image analysis. Do not invent a multi-image analysis endpoint or a persisted Investigation table.

### User-facing navigation

- **Inspect** — start or continue an image examination.
- **Cases** — private case library and selected case.
- **Benchmark Lab** — specialist evaluation, separate from ordinary inspection.
- **Guide** — methods, interpretation, privacy, limitations and help.

### Primary journeys

1. Temporary inspection without mandatory case creation.
2. Persistent owner workspace inspection and case attachment.
3. Returning to a case and reviewing evidence-specific analysis revisions.
4. Generating a report for one selected analysis, optionally with the containing case context.
5. Recovering from expiry, failed operations, stale state and interrupted connections.

The exact temporary-to-case behavior, including retention and retry semantics, is specified in [01 — Integrated Investigation Workspace](01_INTEGRATED_INVESTIGATION_WORKSPACE.md).

## Canonical visual direction

### Optical Editorial Lab

Use current source tokens as the authority. The source defines a light-first cool-neutral canvas, ink typography, blue action accent, teal verification state and separate semantic caution/error/processing/annotation colors. Preserve the local Instrument Sans Variable and Instrument Serif assets.

Do not introduce a warm-paper/deep-green/copper palette. The root README's older palette description is documentation drift, not the application design baseline.

### The Evidence Plate

Use a single, clearly captioned image as the visual protagonist. The plate may use deliberate crops, shallow image planes, scale changes, restrained registration marks and labelled lenses. Every mark must correspond to a real value or be explicitly labelled illustrative. No fake scanlines, arbitrary heatmaps, glowing data, floating lens ornaments, particle clouds or decorative forensic theatre.

The landing page and workspace should share typography, semantic colors, image framing and evidence vocabulary. The landing page may be more expressive; operational work remains quiet and predictable.

### Motion and 3D

CSS/SVG is the default for layout, annotation and transitions. The existing Three.js scene may be retained only for a single optional, poster-first image-plane sequence after profiling. No new motion framework is automatic. Native scroll, interruptible motion and a complete static/reduced-motion/no-WebGL experience are mandatory.

The visual prototype gate in [11 — Visual Storyboard](11_VISUAL_STORYBOARD_AND_ASSET_ADAPTATION_CATALOGUE.md) must pass before full landing animation implementation.

## Report direction

The next additive report target, revalidated against current source, is:

- Snapshot schema: `report-v14`.
- Reader policy: `investigation-reader-v10`.
- Presentation: existing `brief`.
- Theme: new frozen `packages/report-theme/tokens-v6.json`.

The reader has exactly three dominant sections:

1. RESULT
2. EVIDENCE IN FAVOUR
3. EVIDENCE AGAINST

Coverage is a separate status ledger, not a fourth argumentative section. Failed, unavailable, unsupported, cancelled and unrequested methods are never evidence against. Reviewer notes remain human-authored and unverified. Evidence placement must be driven by explicit, versioned server-side relation semantics; ambiguous findings remain contextual.

Preserve report-v1–v13 and reader-v1–v9 behavior. Reuse the existing ReportBrief HTML reader and brief.py PDF renderer. The current v9 HTML/PDF theme-token mismatch is documented in [10 — Source-Grounded Traceability](10_SOURCE_GROUNDED_TRACEABILITY_AND_GAPS.md); v10 must have exact token parity.

## Implementation programme

| Workstream | Objective | Exit gate |
|---|---|---|
| W0 — Baseline and preservation | Verify local branch/worktree, checkpoint, runtime, dependencies and current CI; preserve user work | Exact local and remote SHAs, clean recovery plan, reproducible CI diagnosis |
| W1 — Contracts and design foundations | Freeze evidence-position semantics, theme tokens, shared UI vocabulary and state ownership | Pydantic/OpenAPI/TS contract review; design tokens and ownership agreed |
| W2 — Inspection and case continuity | Implement truthful temporary/persistent transitions, evidence attachment, history and recovery | API-backed end-to-end tests including expiry, retries and retention |
| W3 — Report v14 / reader v10 | Add three-section projection, explicit relation policy, immutable version and HTML/PDF parity | v1–v13 regression fixtures pass; v14 mixed/partial/failed fixtures and parity pass |
| W4 — Evidence exhibits | Make each exhibit traceable, legible and scientifically restrained | Finding/reference/method/unit/limitation links validated |
| W5 — Landing and visual system | Build Evidence Plate after high-fidelity prototype approval | Desktop/mobile/reduced-motion prototypes accepted; no-WebGL fallback complete |
| W6 — Integrated quality and release | Security, accessibility, responsive, performance, regression and release evidence | Exact commit-linked receipts and no unresolved P0 |

The workstream dependency graph and exclusive file ownership live in [06 — Implementation Roadmap](06_IMPLEMENTATION_AND_FILE_OWNERSHIP_ROADMAP.md).

## Frozen decisions

- Preserve existing domain resources; do not create a new Investigation entity.
- One analysis per evidence item; case is a collection and history context.
- No browser persistence of bearer tokens, evidence capabilities, owner keys, report grants or CSRF secrets.
- Explicit retention consent; temporary workspace expiry must never be described as durable retention.
- Pydantic remains canonical; regenerate OpenAPI and TypeScript contracts when approved schema changes are made.
- Report-v14 / reader-v10 / tokens-v6 is the next version target, subject to W0 revalidation.
- Preserve historical report versions.
- Existing CSS and direct Three.js before adding dependencies.
- No Lenis, no GSAP + Motion stack, no React Three Fiber migration without a demonstrated need.
- No unqualified AI/camera comparison corpus, fake statistics, testimonials or unsupported accuracy claims.

## Autonomous decisions and owner approval

**Implementation may decide autonomously:** component boundaries within existing architecture, CSS values within approved tokens, semantic HTML details, error copy that accurately reflects API responses, test organization and low-risk refactors.

**Owner approval required:** new persistent domain entities, new external services or telemetry, new dependency with material maintenance/security cost, retention-policy changes, new scientific claims or thresholds, changes to historical report output, and any change to the frozen creative identity or three-section report structure.

**Stop conditions:** unsafe/unpreserved local work; PR #2 no longer a safe target; a backend limitation that changes the intended retention or evidence semantics; inability to define scientifically defensible evidence relations; or a required destructive Git operation.

## Decision history — superseded

The first-pass direction used the label **The Image Under Examination** and described a warm-paper/deep-green/copper palette. These are retained only as decision history. They are not active implementation instructions. The current canonical direction is **The Evidence Plate within Optical Editorial Lab**.

## Governing documents

- [01 — Integrated Investigation Workspace](01_INTEGRATED_INVESTIGATION_WORKSPACE.md)
- [02 — Canonical Landing Art Direction](02_CINEMATIC_LANDING_ART_DIRECTION.md)
- [03 — Three-Section Report Specification](03_REPORT_V2_THREE_SECTION_SPEC.md)
- [04 — Design System and Library Decisions](04_DESIGN_SYSTEM_AND_LIBRARY_DECISIONS.md)
- [05 — Screen, Route and State Matrix](05_SCREEN_ROUTE_STATE_MATRIX.md)
- [06 — Implementation and File Ownership Roadmap](06_IMPLEMENTATION_AND_FILE_OWNERSHIP_ROADMAP.md)
- [07 — Independent Adversarial Audit](07_INDEPENDENT_CREATIVE_HCI_ENGINEERING_QA_AUDIT.md)
- [08 — Research Reference Library](08_RESEARCH_REFERENCE_LIBRARY.md)
- [09 — One-Page Implementation Brief](09_ONE_PAGE_IMPLEMENTATION_BRIEF.md)
- [10 — Source-Grounded Traceability and Gaps](10_SOURCE_GROUNDED_TRACEABILITY_AND_GAPS.md)
- [11 — Visual Storyboard and Asset Adaptation Catalogue](11_VISUAL_STORYBOARD_AND_ASSET_ADAPTATION_CATALOGUE.md)

## Readiness status

- **Planning-package readiness:** Conditionally ready after this consolidation; all known P1 blockers have owners and verification paths.
- **Application implementation readiness:** Conditional on W0 local-state preservation, current source revalidation and CI assertion alignment.
- **CI/release readiness:** Not ready. Current PR-head CI is failing in four Playwright viewport variants on one repeated benchmark error-message assertion.
- **Runtime visual validation:** Not performed in this planning environment. High-fidelity prototype and actual browser review remain mandatory.
