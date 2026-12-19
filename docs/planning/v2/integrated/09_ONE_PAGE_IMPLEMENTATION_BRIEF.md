# OriginScope V2 — One-Page Implementation Brief

**Authority:** read this first before implementing. Detailed specifications are linked below.  
**Baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Planning branch:** `planning/originscope-v2-integrated-experience`.  
**Mode:** implementation is a separate task; this package itself is planning-only.

## Product direction

Build one continuous image-investigation environment:
- Public landing = **The Image Under Examination**, cinematic but truthful.
- Operational app = calm, adaptive investigation workspace.
- Cases = durable organizing context, not a separate admin dashboard.
- Report = readable communication layer with exactly three dominant sections: RESULT / EVIDENCE IN FAVOUR / EVIDENCE AGAINST.

## Fixed decisions

1. Do not rewrite backend/domain architecture or invent an Investigation entity.
2. Do not force case creation before inspection.
3. Use persistent context + adaptive split workspace + progressive disclosure.
4. Keep existing Next.js/React, local fonts, CSS tokens and Three.js; no blanket UI-library migration.
5. CSS/SVG first. Existing Three.js only for shallow image-plane depth, lazy-loaded with poster/reduced-motion/context-loss fallback.
6. No GSAP + Motion stack. Motion is a spike only if CSS is inadequate.
7. No fake data, fake detector results, fabricated metrics, testimonials or unsupported feature claims.
8. Report semantics changes require a new immutable document version. Historical reports stay frozen.
9. No owner/image/report/CSRF secrets in URL, localStorage or sessionStorage.
10. Every visual exhibit traces to actual payload, finding, unit, method and reference.

## First action: W0 execution reconciliation

The named local implementation branch `implementation/visual-evidence-v2` and `VISUAL_REPORT_CHECKPOINT_20261219.md` were not visible on GitHub at planning time. Do not assume they exist or are absent locally. In the actual execution environment:
- inspect current branch, HEAD, dirty/untracked files and preserve all uncommitted work;
- inspect the checkpoint and full report diff;
- run complete backend, frontend typecheck/build and browser suites;
- inspect exact report schemas and all visualization payloads;
- record exact receipts and limitations.

Stop if any functional work is at risk.

## Workstream order

W0 baseline → W1 tokens/shell → W2 context/navigation → W3 inspection → W4 three-section report → W5 evidence exhibits → W6 case continuity → W7 landing → W8 guide/benchmark → W9 full QA.

## Must-pass release gates

- One coherent case/image/analysis/report journey with context continuity.
- Temporary versus durable work is unmistakable.
- Partial, failed, unsupported and unavailable checks never appear as negative evidence.
- Reviewer notes are human annotations, not findings.
- READY-only report access and verified downloads preserved.
- HTML/PDF parity for new report version; historical fixtures unchanged.
- WCAG 2.2 AA, keyboard, screen reader, reduced motion and responsive widths 360/390/768/1024/1440/1920.
- 3D does not block LCP; static fallback always works.
- Exact test receipts on exact commit.

## Governing documents

- `00_PRODUCT_EXPERIENCE_MASTERPLAN.md`
- `01_INTEGRATED_INVESTIGATION_WORKSPACE.md`
- `02_CINEMATIC_LANDING_ART_DIRECTION.md`
- `03_REPORT_V2_THREE_SECTION_SPEC.md`
- `04_DESIGN_SYSTEM_AND_LIBRARY_DECISIONS.md`
- `05_SCREEN_ROUTE_STATE_MATRIX.md`
- `06_IMPLEMENTATION_AND_FILE_OWNERSHIP_ROADMAP.md`
- `07_INDEPENDENT_CREATIVE_HCI_ENGINEERING_QA_AUDIT.md`
- `08_RESEARCH_REFERENCE_LIBRARY.md`

Do not spend implementation budget redoing this research. Use these fixed decisions, verify W0 facts, then execute in dependency order. If source evidence contradicts a plan statement, repository contracts win and the discrepancy must be recorded.



---

## Second-pass final execution handoff — 2026-12-19

### Verified source baseline

- `main`: `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.
- Planning branch at prior package: `edefad4328b68186e76238e15801ad8b4ebff89d`; this branch now has second-pass updates.
- PR #2 contains all eight commits from PR #1 followed by the integrated package commits; it is the canonical continuation for review. PR #1 and PR #2 remain open/draft; do not close or merge either without authorization.
- The named local implementation branch/checkpoint and local dirty state remain unverified.
- PR #2's latest visible CI run had all setup, pytest, Ruff, OpenAPI export, contract generation, typecheck, build and contract diff steps pass, but the final “complete local pipeline” step failed. Do not claim CI green; inspect the job log and reproduce.
- The actual application source is unchanged by this planning branch.

### Final creative and visual decision

Use **The Evidence Plate**: one image is the protagonist, with an editorial forensic plate composition, measured labels and sparse evidence overlays. Retain/recompose the existing `ImageStudy` hero; the current Atlas moth is AI-generated and must remain labelled illustrative. The current Three.js lens-ring scene is not the hero and should be reworked or removed from its current second-section role. Do not introduce arbitrary 3D objects, orb/particle scenes, glowing data or decorative pseudo-measurements.

Refine the actual Optical Editorial Lab tokens: cool neutral, blue/teal semantic state colors, local Instrument typography. Do not migrate to green/copper. CSS/SVG first; existing Three.js only for one optional, poster-first desktop image-plane sequence. No GSAP, Lenis or R3F migration.

### Final product model

- One image per analysis; a case can collect multiple separately uploaded evidence items (current limit 100).
- Quick/Deep are modes for one evidence item; Deep is capped at 8 megapixels in current UI.
- Temporary inspection is valid without a case. Save to case is explicit and uses owner/session scope plus explicit retention.
- Cases support evidence, analysis/report history, notes/revisions and events; they do not imply a single multi-image analysis.
- No owner-wide report index. Reports are created from a specific analysis and are read only through scoped READY document access.
- Preserve separate capabilities and all retention/expiry semantics.

### Report v10 decision

Introduce additive `investigation-reader-v10` with exactly three primary sections: RESULT / EVIDENCE IN FAVOUR / EVIDENCE AGAINST. Add explicit evidence position semantics SUPPORTS / CONTRADICTS / QUALIFIES / CONTEXTUAL. Failed/unavailable methods remain in coverage; reviewer notes remain human/unverified. Existing reader policies v1–v9 remain unchanged. HTML and PDF consume the same immutable v10 projection. Do not present the existing hypothetical camera/generated illustration as a reference corpus.

### Critical blockers before implementation

1. Reconcile local implementation branch, checkpoint, dirty state and latest receipts without destructive operations.
2. Inspect and reproduce PR #2 CI's failing “complete local pipeline” step.
3. Freeze report-v10 stance mapping and ensure each claim is finding/reference-linked.
4. Confirm no report history or token version is rewritten.
5. Run the prescribed full tests and browser screenshots in an approved disposable/clean worktree.

### Workstream order

W0 baseline + CI → W1 contracts and shared vocabulary → W2 inspection/case context → W3 report-v10 projection/HTML/PDF → W4 evidence exhibits → W5 case history polish → W6 landing art direction and 3D → W7 guide/benchmark alignment → W8 full QA/release.

### Must-pass release gates

- All current core flows preserved: upload, idempotency, analysis, cancel, retry, case attach, retention, notes/revisions, history, report READY, verified downloads.
- One analysis is always tied to one evidence item.
- No secret in URL or browser storage; lock/expiry clears private content.
- Partial/failed/unsupported/unrequested checks never become evidence against.
- Every report exhibit has a method, finding ID, reference IDs, unit where applicable and limitation.
- v1–v9 historical fixtures remain unchanged; v10 HTML/PDF parity passes.
- Six responsive widths; keyboard, screen reader, reduced motion and WCAG 2.2 AA.
- Landing LCP is poster-first; no WebGL dependency for core content.
- Test receipts identify exact commit, commands, environment, pass/fail/skip counts and known limitations.

Read `10_SOURCE_GROUNDED_TRACEABILITY_AND_GAPS.md` for exact API/source ownership and `11_VISUAL_STORYBOARD_AND_ASSET_ADAPTATION_CATALOGUE.md` for the storyboard, reusable patterns and asset decision log. This brief supersedes earlier execution summaries wherever it corrects a source claim.



### Report numbering correction

Current main generates `report-v13` snapshots with `investigation-reader-v9`. The next three-section version is **`report-v14` + `investigation-reader-v10`**. Extend existing `ReportBrief` HTML and `brief.py` PDF renderers; add v10 to all server/worker/client dispatch and use a new frozen `tokens-v6.json`. Existing v1–v9 readers and report-v1–v13 snapshots remain unchanged.
