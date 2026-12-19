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
