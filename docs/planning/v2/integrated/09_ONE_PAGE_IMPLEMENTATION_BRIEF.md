# OriginScope V2 — Final One-Page Implementation Brief

**Planning authority:** PR #2, `planning/originscope-v2-integrated-experience`  
**Main baseline verified:** `898cb938131f0d2e7d7d8ebb387ecc45a894da17`  
**Planning head at consolidation start:** `e8fdd1b15d5caeff09b437a1da25a0f3892b1229`  
**Status:** Planning is conditionally ready; application execution is blocked on W0.

## Product direction

Build one coherent forensic-image investigation product around **The Evidence Plate**, within the actual **Optical Editorial Lab** design identity. The image is the protagonist. Show what was examined, what was observed, what an observation may mean, what alternative explanations remain and what the system cannot establish.

## Frozen product facts

- One analysis is tied to one evidence item.
- A case organizes multiple evidence items and their individual analysis/report histories; it is not a multi-image analysis.
- Temporary workspace expiry is distinct from persistent owner-case retention.
- Attaching evidence does not require a new analysis; case history discovers analyses through the attached evidence ID.
- Reports are generated for a selected terminal analysis and may include a case context only when that same evidence is attached to the selected case.
- No credential or evidence capability is persisted in browser storage or URLs.
- Missing, failed, unsupported, cancelled or unrequested methods are coverage states, not evidence against.
- Historical report policies and immutable snapshots remain unchanged.

## Canonical creative decisions

- Landing: **The Evidence Plate**.
- Application identity: **Optical Editorial Lab**, cool neutral / blue / teal, local Instrument typography.
- Existing `ImageStudy` is the hero foundation; the separate Three.js optical scene is not the hero.
- CSS/SVG first; existing Three.js only as an optional, poster-first desktop enhancement.
- No arbitrary orbs, particles, fake heatmaps, glowing data, forced scroll, Lenis or automatic multi-library animation stack.
- A high-fidelity desktop/mobile/reduced-motion prototype gate is mandatory; no prototype screenshots have yet been verified in this planning environment.

## Report version target

Current main source creates `report-v13` snapshots with `investigation-reader-v9`. The next additive target is:

- `report-v14`
- `investigation-reader-v10`
- existing `brief` presentation
- new frozen `packages/report-theme/tokens-v6.json`

Reuse `ReportBrief` HTML and `services/worker/reporting/brief.py` PDF rendering. Add explicit evidence relation semantics, exact HTML/PDF theme parity and immutable v10 projection. Keep report-v1–v13 and reader-v1–v9 behavior unchanged. Do not confuse report-v10 (existing fieldbook presentation) with the proposed report-v14.

## First action — W0 is a stop gate

1. Inspect local branch, exact HEAD, dirty/staged/unstaged/untracked files, stashes and worktrees.
2. Preserve all user work; do not reset, clean, force-push, rebase destructively or overwrite unknown files.
3. Reconcile local execution branch with current main and PR #2; inspect any implementation checkpoint.
4. Verify Python/Node versions, lockfiles, migrations, model manifests, environment configuration without exposing secrets and CI workflow.
5. Reproduce the current Playwright assertion failure described in document 10.
6. Create a recoverable checkpoint and record exact starting SHAs.

**If local state cannot be inspected or safely preserved, stop before editing application files.**

## Critical workflow requirement

Implement the truthful path from temporary inspection to case:

- Keep evidence capability in memory only.
- Explain whether the destination case is temporary or persistent.
- A temporary-workspace case and its attachments expire with that workspace (maximum 24-hour temporary lifetime).
- Persistent owner case attachment requires explicit `retain_days` (1–30) and valid owner authorization.
- Existing analysis becomes visible through the same evidence ID after attachment; no re-association endpoint exists.
- The attach API has no idempotency-key contract and retries can extend retention and create repeated case events. Reconcile uncertain outcomes by reading case state before retry; any exactly-once API improvement must be a separately approved contract change.

## Workstream order

W0 baseline/preservation → W1 contracts and design foundations → W2 inspection/case continuity → W3 report-v14/reader-v10 → W4 evidence exhibits → W5 Evidence Plate landing after prototype approval → W6 integrated security/accessibility/performance/regression/release QA.

See documents 01, 03, 05 and 06 for detailed state, contract and ownership specifications.

## Must-pass release gates

- Existing upload, idempotency, analysis, cancel, retry, case attach, retention, notes/revisions, history, report READY gating and verified downloads remain correct.
- Temporary and persistent retention semantics are visibly distinct and covered by tests.
- Attachment timeout/retry cannot silently mislead the user; case state is re-read before retry.
- Evidence-position mapping is explicit, deterministic, versioned and source-linked.
- Partial/failed/unavailable methods never become evidence against.
- v1–v13 historical fixtures remain unchanged; v14 HTML/PDF parity passes.
- Six responsive widths include 320, 390, 768, 1024, 1440 and 1920px.
- Keyboard, screen-reader, reduced-motion and WCAG 2.2 AA manual/automated review.
- Poster-first LCP; no WebGL dependency for core content.
- Security checks cover owner isolation, capability expiry, lock/clear behavior, CSRF, retention and artifact digest failures.
- Test receipts identify exact commit, command, environment and pass/fail/skip counts.

## Current readiness

- Planning package: conditionally ready after final consolidation.
- Application implementation: conditional on local W0 preservation and source revalidation.
- CI/release: not ready; current PR-head run fails four Playwright viewport variants on one stale benchmark message assertion.
- Visual validation: conceptual only until the prototype gate is completed.
