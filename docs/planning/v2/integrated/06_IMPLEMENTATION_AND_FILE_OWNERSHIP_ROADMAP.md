# OriginScope V2 — Implementation Dependency and File Ownership Roadmap

**Planning baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Execution prerequisite:** W0 must identify the true implementation branch and uncommitted state. The GitHub connector cannot inspect local working trees.

## 1. Workstreams

| ID | Outcome | Likely files/areas | Dependencies | Acceptance gate |
|---|---|---|---|---|
| W0 | Exact execution baseline and receipts | Git refs, AGENTS, implementation_reports, package manifests, tests | none | Branch/HEAD/worktree/checkpoint reconciled; no dirty work lost |
| W1 | Vocabulary, tokens, shell and component contracts | `apps/web/app/theme.css`, `styles.css`, layout, site-navigation, shared components | W0 | One token source; no duplicate CSS architecture |
| W2 | Integrated route/context model | `inspection-session.tsx`, `workspace-session.tsx`, `site-navigation.tsx`, analyze/workspace routes | W0, W1 | Context continuity; no secret persistence |
| W3 | Inspection workflow | `workbench.tsx`, `analysis-view.tsx`, preview, save-to-case, API client | W2 | Upload/Quick/Deep/progress/partial/failure/retry flows |
| W4 | Report V2 reader and projection | `report_document.py`, worker reporting modules, `report-viewer.tsx`, report CSS | W0, W1 | New version, three sections, old versions unchanged, HTML/PDF parity |
| W5 | Evidence visualization | `evidence-channels.tsx`, method-specific components, worker payload schemas | W3, W4 | Every visual is schema-backed and accessible |
| W6 | Case continuity/history | `case-manager.tsx`, `case-analysis.tsx`, case routes and contracts | W2, W3 | Human labels, evidence/analysis/note/report continuity |
| W7 | Landing experience | `page.tsx`, `landing-motion.tsx`, `image-study.tsx`, `optical-scene.ts`, local assets | W1; can prototype in parallel | Memorable hero, truthful demo, fallback and performance |
| W8 | Benchmark/Guide consistency | `benchmark-manager.tsx`, guide route/content | W1, terminology freeze | Specialist lab remains accurate and visually aligned |
| W9 | Integrated QA and release | Playwright, pytest, axe, visual snapshots, report fixtures | W2–W8 | All release gates satisfied |

## 2. File ownership

- **Design-system owner:** owns theme tokens, global CSS, shell and shared primitives. Other workstreams request changes through a token/component contract; no ad-hoc overrides.
- **Workflow owner:** owns inspection/session context and route integration. No report rendering or case schema changes without coordination.
- **Report owner:** sole owner of ReaderDocument policy/version and PDF dispatch. No other workstream changes report semantics.
- **Visualization owner:** owns schema-to-exhibit mapping and visual test fixtures; cannot alter method payloads or interpretation.
- **Case owner:** owns case list/detail, note revisions, retention/deletion UI; must consume existing API semantics.
- **Creative owner:** owns landing narrative/assets/motion; cannot create synthetic production data or change global app shell.
- **QA owner:** owns route-state coverage, visual baselines, accessibility and release receipts; must test exact commit.

## 3. Dependency graph

W0 → W1 → W2 → W3 → W5 → W9  
W0 → W4 → W9  
W2 → W6 → W9  
W1 → W7 → W9  
W1 → W8 → W9

W4 and W2 can proceed in parallel after W0, but report document semantics must be frozen before W5 binds exhibits to it. W7 can prototype in parallel after W1, but it cannot consume engineering resources needed to resolve core workflow/report defects.

## 4. Change control

Every pull request:
- Names workstream and exact acceptance criteria.
- Lists files owned and shared files touched.
- States whether change is frontend-only, existing-contract integration, API contract or backend capability.
- Includes before/after screenshots at relevant viewports.
- Includes tests and exact command output/receipt.
- States rollback method.
- Must not update package/lockfile without dependency gate.
- Must not edit immutable report policy/history in place.

## 5. Risk register

| Risk | Prevention | Rollback |
|---|---|---|
| Local uncommitted functional work overwritten | W0 preserve working tree and create safety ref/copy before edits | restore exact checkpoint; no clean/reset |
| Competing context stores | designate one inspection/session owner; route mapping | revert integration layer |
| Report history altered | new document policy and fixture tests | restore prior renderer dispatch |
| Credentials leak into storage/URL | security tests and source audit | remove persistence and rotate/revoke affected grants |
| CSS override accumulation | one token source and ordered stylesheet | revert workstream styles |
| Landing page harms LCP | deferred 3D and static poster | disable scene |
| Misleading chart | schema review and test fixtures | remove visualization, retain text |
| Unbounded dependency growth | one-at-a-time spike and lockfile review | revert dependency commit |

## 6. Definition of done per workstream

A workstream is complete only when:
- Its user-facing outcomes exist in the running application.
- All data comes from a verified API/fixture with explicit demo labeling.
- All states and responsive variants are implemented.
- Keyboard and screen-reader interactions are covered.
- No protected secret is exposed or persisted.
- Tests pass on the exact commit.
- Screenshots and receipts are attached.
- Known limitations are explicit.
- Independent reviewer has no unresolved critical defect.



---

## Second-pass implementation programme and ownership — 2026-12-19

### Critical path

**P0 — Execution baseline and pipeline:** identify local execution branch and worktree, preserve dirty work, reconcile checkpoint and receipts, reproduce the diagnosed benchmark error-message assertion in a disposable worktree and align the API/UI/test contract without weakening the 409 behavior. No redesign work starts on an unknown implementation baseline.

**P1 — Contract freeze:** create exact source → API → UI state inventory. Freeze evidence-position semantics for reader-v10, report projection, coverage behavior, report tokens and historical dispatch. Pydantic remains canonical; regenerate OpenAPI and TS if the new field is approved.

**P2 — Functional continuity:** improve temporary-to-case attachment and case context navigation using existing APIs. Do not add an Investigation table or a new case/report API.

**P3 — Report v10:** server projection, validation, HTML, PDF, versioned theme, fixture/golden parity and non-specialist comprehension.

**P4 — Evidence exhibits and case history:** use only actual method payloads and case data; provide accessible image/table alternatives.

**P5 — Landing and visual system:** recompose current landing around Evidence Plate; preserve static poster and CSS first; one optional 3D scene.

**P6 — integrated release qualification:** regression, accessibility, scientific semantics, security, performance, visual review, comprehension, receipts.

### File ownership matrix (one accountable owner per shared area)

| Owner role | Exclusive shared files | Must coordinate with |
|---|---|---|
| Product/contract lead | Pydantic `contracts.py`, OpenAPI/schema generation, reader policy enum | report and API owners |
| Design-system lead | `theme.css`, `styles.css`, shared shell/navigation primitives | all UI owners; no parallel overrides |
| Workflow/state lead | `inspection-session.tsx`, `workspace-session.tsx`, `private-workspace.tsx`, route integration | case/report owners |
| Inspection lead | `workbench.tsx`, `analysis-view.tsx`, evidence detail components | workflow + visualization |
| Case lead | `case-manager.tsx`, case image controls, note/history UI | workflow + API |
| Report lead | `report_document.py`, `report-viewer.tsx/css`, `visual_report.py`, `editorial.py`, report-theme versions | contract lead + QA |
| Visualization lead | `evidence-channels.tsx`, `correspondence-view.tsx`, `jpeg-grid-view.tsx`, report charts | forensic reviewer + report lead |
| Landing creative lead | `page.tsx`, `image-study.tsx`, `evidence-perspectives.tsx`, `hero-artwork.tsx`, `optical-scene.ts`, landing CSS/assets | design-system + performance |
| QA/release lead | Playwright fixtures, screenshots, axe tests, receipts | all owners; cannot edit product semantics unilaterally |

### Parallelization rules

Parallel work may begin only after W0 and the relevant shared contract freeze:
- Report v10 projection and landing storyboard research may proceed independently after W0.
- Case UI and inspection UI may proceed in parallel only after session/capability ownership and route transition contract is frozen.
- Evidence visualizations may proceed only after payload schemas and finding/reference traceability are frozen.
- Global tokens, shell and report tokens are not parallel editing targets.
- All changes to `contracts.py`, OpenAPI and generated TS are serialized under one owner.

### Work package definition of done

Every PR/work package includes exact baseline SHA; source files touched; API methods/schemas; state transitions; desktop/mobile screenshots; keyboard and screen-reader notes; reduced-motion behavior; bundle/performance delta; test commands and pass/fail/skip counts; known limitations; rollback. No “done” based only on screenshots.

### Test commands and release evidence

Run in disposable/approved execution worktree, never against unknown dirty user state:
- Backend: `python -m pytest -q`, `python -m ruff check services scripts`, `python -m scripts.export_openapi`.
- Frontend: `npm.cmd run contracts`, `npm.cmd run typecheck`, `npm.cmd run build`, `npm.cmd run test:e2e`.
- Visual: `npx playwright test -c playwright.visual.config.ts` with pinned browser/runtime and baseline screenshots.
- Accessibility: axe on landing, inspect, case library/detail, report v10, benchmark and guide; manual keyboard and screen-reader pass.
- Report: v1–v9 golden fixtures; v10 semantic validation; HTML/PDF parity; PDF page-break inspection; export digest checks.
- Security: expired/locked capability clears; no tokens in URL/browser storage; owner scoping; CSRF; report READY gating; verified artifact mismatch blocks acceptance.
- Performance: Web Vitals and route bundles before/after; 3D poster-first LCP; 3D offscreen/hidden cleanup; low-power/WebGL failure fallback.

Historical baseline claims (268 backend tests, 26 skipped, 48 browser passes/4 failures; later 52 browser passes and 6 targeted backend tests) are not current receipts. Re-run and publish exact results.



### Report version numbering correction

The latest source snapshot is `report-v13` + `investigation-reader-v9`. The next three-section report is **`report-v14` + `investigation-reader-v10`**, not report-v10. Reuse the existing `ReportBrief` HTML component and `brief.py` PDF renderer. Add v10 to Pydantic policy literal, projection validation, reports.py allowlist/presentation map, visual_report.py dispatch and brief.py theme registry. Add `packages/report-theme/tokens-v6.json` and leave v4/v5 untouched. This correction supersedes any earlier shorthand that called the new report “report-v10”.



## Final consolidation — dependency, ownership and W0 stop gates

### Workstream order

| ID | Accountable area | Primary modules/files | Dependency | Exit evidence |
|---|---|---|---|---|
| W0 | Execution lead / repository owner | Git state, checkpoint, workflow logs, manifests, migrations, model manifests | None | Local state receipt, preserved user changes, exact branch/base/head, reproducible CI diagnosis |
| W1 | API contract owner + design-system owner | `services/api/app/contracts.py`, `workspace_contracts.py`, `packages/contracts/*`, `apps/web/app/theme.css`, shared primitives | W0 | Approved relation contract, generated schema diff, token ownership and design prototype acceptance |
| W2 | Workspace frontend owner + API owner | `private-workspace.tsx`, `workspace-session.tsx`, `inspection-session.tsx`, `case-manager.tsx`, `save-to-case.tsx`, `case_routes.py`, `cases.py`, `sessions.py`, evidence/session tests | W0, W1 | Temporary/persistent journey, retention, attachment timeout reconciliation and case history tests |
| W3 | Report contract owner | `contracts.py`, `report_document.py`, `reports.py`, `visual_report.py`, `brief.py`, `report-viewer.tsx`, `report-brief.tsx`, report-theme tokens | W1; W2 for case context | report-v14/reader-v10, immutable snapshots, v1–v13 regression, theme parity and PDF golden review |
| W4 | Forensic visualization owner | `analysis-view.tsx`, `evidence-channels.tsx`, `correspondence-view.tsx`, `jpeg-grid-view.tsx`, report exhibits | W1, W3 | Finding-linked exhibits with source, method, unit, alternative and limitation |
| W5 | Creative/frontend owner | `page.tsx`, `image-study.tsx`, `evidence-perspectives.tsx`, `hero-artwork.tsx`, `optical-scene.ts`, `landing-motion.tsx`, styles | W1 and approved prototype; may prototype in parallel without changing shared production files | Accepted 1440/390/320/reduced-motion prototype; poster-first responsive implementation |
| W6 | Independent QA/release owner | frontend/backend/browser tests, security review, accessibility/performance receipts | W2–W5 integrated | Exact commit-linked test receipts, manual AT review, Web Vitals and release decision |

### W0 is a hard stop

The current chat execution environment has no OriginScope Git checkout; only uploaded planning files are mounted. The local branch, dirty state, stashes, worktrees and implementation checkpoint are UNVERIFIED. The implementation executor must inspect the actual development machine before touching application files.

W0 must record:
- local and remote branch names and exact SHAs;
- staged, unstaged and untracked changes;
- stashes and worktrees;
- implementation checkpoint and receipts;
- main and PR #2 ancestry;
- Python/Node versions, lockfiles and generated-contract state;
- database migration state and model assets/manifests;
- environment configuration without exposing secrets;
- current workflow run and exact failing test/log;
- recovery checkpoint and rollback procedure.

Never reset, clean, force-push, destructively rebase or overwrite untracked user work.

### Safe parallel work

- W5 may develop an isolated visual prototype while W2/W3 proceed, but may not modify shared theme tokens or production landing files before W1 and prototype approval.
- W2 and W3 may design/test in parallel, but the report schema and case-context contract must be integrated by one owner before merge.
- W1 owns canonical Pydantic/OpenAPI/TypeScript changes. No other workstream edits generated schemas.
- W3 owns report theme files and both HTML/PDF version dispatch. No parallel changes to report-viewer or brief.py.
- W6 is independent reviewer; it does not author implementation code while auditing.

### API change controls

Proposed evidence-position fields and any attachment idempotency change require:
1. Pydantic model change;
2. generated OpenAPI and TypeScript contract;
3. compatibility defaults for historical analyses;
4. server validation and immutable snapshot tests;
5. frontend and PDF projection parity;
6. security and owner-scope tests.

The current attachment endpoint has no idempotency-key support. Do not describe it as exactly-once. Any API enhancement must be separately owned and explicitly tested.

### Workstream exit and rollback

Each workstream must record exact changed paths, source/API contracts affected, migrations (if any), automated and manual test receipts, screenshots/PDF artifacts, security checks, performance impact and rollback. If a contract change breaks a historical snapshot or capability boundary, revert that workstream before proceeding; do not patch around the failure in presentation code.
