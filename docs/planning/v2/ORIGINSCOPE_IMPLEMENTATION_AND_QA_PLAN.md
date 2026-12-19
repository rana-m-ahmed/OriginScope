# OriginScope V2 — Implementation and QA Plan

## 1. Execution model

Implement as a coordinated product programme, not a single uncontrolled rewrite. Preserve the verified baseline commit and create a feature branch. No backend/API scope expansion unless a documented screen requirement cannot be satisfied with existing contracts.

## 2. Workstreams and dependencies

| ID | Workstream | Primary files/areas | Dependencies | Exit criteria |
|---|---|---|---|---|
| W0 | Baseline survey | routes, components, screenshots, contracts, reports | none | Current route/screenshot/state inventory and baseline tests |
| W1 | Design foundation | `theme.css`, `styles.css`, shell, nav, primitives | W0 | Single token source; no cascade drift; keyboard/a11y pass |
| W2 | Investigation UX | workbench, analysis view, evidence ledger, verdict | W1 | Quick/Deep journeys and all states work |
| W3 | Report V2 | report document, reader, report PDF renderer | W0, vocabulary contract | V2 projection + parity; historical snapshots unchanged |
| W4 | Case continuity | private workspace, case manager, image controls, notes | W1, W2 | Human-readable case navigation and safe persistence |
| W5 | Forensic exhibits | evidence components, method visualization adapters | W0 payload inventory, W1 | Only real payloads rendered; accessible alternatives |
| W6 | Landing | page, hero, image study, motion/scene | W1 | Distinctive, authentic, fast, reduced-motion fallback |
| W7 | Benchmark + Guide | benchmark manager, guide page | W1 | Metrics comprehensible; vocabulary consistent |
| W8 | Integrated QA/release | e2e, backend tests, visual, a11y, report fixtures | all | All gates green and receipts published |

## 3. Recommended sequencing

1. Revalidate baseline and current tests; capture screenshots.
2. Create route/component/API inventory and confirm defects.
3. Prototype Base UI vs Radix in isolated branch with dialog, select and popover. Select one, or retain native components if no meaningful benefit.
4. Consolidate tokens and global CSS without visual redesign scope creep.
5. Implement application shell and shared component primitives.
6. Redesign assessment and evidence ledger; use actual API state.
7. Implement report V2 document contract and renderer dispatch while preserving old reader.
8. Redesign case library and case detail.
9. Build visualization adapters from real payloads.
10. Redesign landing and benchmark/guide.
11. Run integrated functional, visual, accessibility, security and comprehension tests.
12. Ship behind controlled route/version selection if needed; remove flag only after release gate.

## 4. Change classification

Every task is labelled:
- **F:** frontend-only.
- **E:** existing endpoint/contract integration.
- **C:** API contract change; Pydantic canonical source and OpenAPI/TS regeneration required.
- **B:** backend behavior change; requires explicit scope and tests.
- **Future:** not implemented in V2.

No contract or backend change should be hidden inside a UI refactor.

## 5. Test plan

### Functional regression
Retain existing browser flows for:
- Upload and idempotent retry.
- Polling/cancel.
- Quick and Deep analysis.
- Partial/unavailable/error states.
- Report creation and READY gating.
- Verified PDF/JSON/ZIP download and hash mismatch.
- Workspace unlock/lock/restore and expiry.
- Case create/attach/list/delete.
- Reviewer note revision/history.
- Analysis and report history.
- Retention and deletion.
- Benchmark register/preflight/run/metrics/export.

### Visual QA
Capture baseline and after screenshots for all primary routes at 360, 390, 768, 1024, 1440 and 1920. Include empty, loading, populated, partial, failed and expired states. Test long labels, large images, long filenames, large metric tables, many notes and long reports. Compare screenshots; inspect all regressions manually.

### Accessibility
- axe WCAG 2.2 AA on landing, inspect, workspace, report, benchmark and guide.
- Keyboard-only completion of every journey.
- Focus order, focus return and visible focus.
- Screen-reader labels and status announcements.
- Zoom to 200% and reflow.
- Reduced motion.
- Chart summary/table alternative.
- Contrast and target size.

### Scientific integrity
- No uncalibrated probability wording.
- No channel aggregation.
- No absent check interpreted as negative.
- Every automatic claim links to findings and references.
- Reviewer notes remain unverified.
- C2PA validation and signer trust remain separate.
- Original bytes and hashes unchanged.

### Report
- Fixture matrix from Report V2 spec.
- HTML/PDF semantic parity.
- Historical reports unchanged.
- Dynamic text escaped; no arbitrary HTML/external image URL.
- PDF pagination and image exhibit inspection.
- Verified downloads and expired grant behavior.
- Independent comprehension and technical review.

### Security/privacy
- No access tokens in URL or browser storage.
- No private data after lock/expiry.
- No scope bypass in report/case endpoints.
- No external font/CDN/analytics.
- No change to evidence retention/deletion or custody.
- Download checksum mismatch blocks artifact acceptance.

## 6. Performance gates

Record baseline and post-change:
- Route JS and CSS transfer size.
- Landing LCP/CLS/INP on representative desktop and mobile.
- Image decode and memory for max supported upload.
- Chart render time and long-task behavior.
- Three.js scene load cost, GPU/context behavior and fallback.
- No animation of layout-heavy properties where transform/opacity suffice.
- Route-level code splitting and lazy load of optional visuals.

Set budgets after measuring baseline; do not invent a target unsupported by the current build. Any regression requires documented justification.

## 7. Rollback

- Keep existing report renderer and version dispatch.
- Feature-flag new report version if necessary.
- Revert presentation layer independently of persisted data.
- Use additive schema migrations only with explicit compatibility plan.
- Do not remove existing routes or component implementations until replacement passes tests.
- Preserve last known-good main commit and CI evidence.
- No production deployment is part of this planning branch.

## 8. Release gate

No release until all existing regression tests pass, new state matrix coverage is complete, accessibility and visual surveys pass, report parity/history pass, privacy/security invariants hold, and independent reviewers approve the reader comprehension. Update implementation receipts with exact commit, commands, environment, results and known limitations.
