# OriginScope V2 — Independent Adversarial Audit and Corrected Decisions

**Audit date:** 2026-12-19.  
**Source baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`; prior plan branch `c129cfa2a55de2029aa291e91958550de6b61033`.

## 1. What the repository evidence says

The current main already has a designed landing page, image study, evidence perspectives, optional Three.js artwork, case manager, workbench, inspection session, report viewer, typed API and local font assets. Therefore a plan that says “build a landing page from scratch” or “replace the entire UI library” is not justified by the repository. The task is to improve the composition and integration, not discard working product capabilities.

AGENTS.md imposes strict boundaries: preserve domain semantics, token architecture, capability security, immutable reader projections and original evidence bytes. The supplied prompt's local implementation checkpoint could not be verified remotely; its named branch was not in the remote branch list and checkpoint path returned 404. This is the highest-priority uncertainty.

## 2. Independent pass A — Creative director

**Score: 7/10 direction, pending visual prototype.**

Strengths:
- “The Evidence Plate” gives the hero a specific image-led subject and narrative.
- A recurring image plane can connect hero, evidence and report without unrelated 3D motifs.
- Editorial typography and controlled negative space suit the scientific product.

Weaknesses and corrections:
- “Cinematic” can become over-produced; keep one signature hero movement and a small number of section transitions.
- Technical annotations can become pseudo-scientific decoration. Each mark must refer to an actual image boundary, selected region or labelled illustrative overlay.
- Do not use fake scanlines, floating data, glowing edges or fabricated measurements.
- Use one hero image as a recurring narrative anchor; do not change visual metaphor in every section.
- The existing Optical Editorial Lab cool-neutral/blue/teal identity should be refined, not replaced.

## 3. Independent pass B — HCI/product designer

**Score: 6.5/10 before prototype; 8/10 target.**

Main risk: “one integrated workspace” can be interpreted as showing every tool at once. That creates a dense cockpit and increases cognitive load. Corrected decision: persistent context + adaptive split layout + progressive disclosure. The user sees the image, current task and next action; secondary details are revealed when requested.

Other corrections:
- Do not force users to create a case before inspection.
- Explain temporary versus durable access at the moment it matters.
- Keep Quick/Deep choice close to intake, with scope and trade-off.
- Make case context visible without making a case detail page a dashboard of cards.
- Never imply every case has multiple images or every image has revision history until API contracts confirm it.
- Mobile is a first-class linear journey, not desktop panels squeezed together.
- Avoid tab proliferation. Prefer one contextual inspector and grouped in-page sections.

## 4. Independent pass C — Principal engineer

**Score: 6/10 readiness until W0; 8/10 after reconciliation.**

Critical uncertainties:
- Report checkpoint and uncommitted implementation branch are not visible on GitHub.
- Full exact payload schemas for every forensic visualization have not been inspected in this planning pass.
- Existing report policy history contains multiple revisions; the three-section report must be a new version if semantics change.
- Existing inspection and workspace session state must be understood before routing changes.
- Main's app already uses Three.js and local fonts; replacing those is unnecessary.
- No new API entity named “Investigation” is justified.

Correction: W0 blocks implementation until exact execution branch, local dirty diff, report checkpoint, test receipts and OpenAPI schemas are reconciled. Do not merge a planning branch into main. No application source changes are part of this task.

## 5. Independent pass D — QA/accessibility reviewer

**Score: 6.5/10 until acceptance matrix is automated.**

Critical QA requirements:
- Test every route at 360/390/768/1024/1440/1920.
- Use WCAG 2.2 AA; ensure keyboard equivalent for drag, pan, resize and image selection.
- Test reduced-motion at system preference and explicit override.
- Screen-reader announcements for queued/running/completed/partial/failed states.
- Charts require text/table alternatives and units.
- Test expiry/lock clearing protected content.
- Snapshot report fixtures across versions.
- Visual snapshots must run in a stable environment; font/browser/OS differences can produce noise.
- Do not treat axe automation as proof of accessibility.

## 6. Adversarial questions and answers

**Is this one product or redesigned pages?** It becomes one product only if case/image/analysis/report context survives transitions and every action has a single source of truth. A shared sidebar alone is insufficient.

**Does the landing page communicate within seconds?** The headline, plain-language promise and Inspect CTA must be visible in first viewport. 3D is subordinate.

**Is 3D meaningful?** Yes only when separating visual evidence lenses from one original image. Otherwise remove it.

**Can a first-time user inspect without a case?** Yes. Temporary inspection remains valid; saving is explicit.

**Can a non-specialist understand the report?** Only if RESULT is plain-language, evidence is grouped by argumentative role, and each exhibit explains observation/meaning/alternative/limit.

**Does the UI hide limitations?** No; uncertainty and missing checks must be visible adjacent to the interpretation.

**What looks like AI slop?** Repeated gradient cards, stock imagery, random 3D objects, fake metrics, decorative heatmaps, generic copy, inconsistent motion and excessive pill/badge chrome.

**Most likely implementation failure?** Parallel contributors editing shared CSS, route state and report projection without ownership; or spending the budget on hero spectacle while functional state and report semantics remain incomplete.

## 7. Corrected scorecard

| Dimension | Score | Reason |
|---|---:|---|
| Product mental model | 8 | Coherent if no invented persistence |
| Workflow integration | 7 | Existing contracts and session behavior need W0 confirmation |
| Report clarity | 8 | Three-part structure is strong; new version/parity needed |
| Landing distinctiveness | 8 | Specific concept; visual execution not yet prototyped |
| 3D appropriateness | 7 | Product-related, but risk/performance remains |
| Design-system pragmatism | 9 | Retain existing architecture and avoid dependency churn |
| Accessibility plan | 8 | Concrete, but requires manual assistive-tech testing |
| Engineering readiness | 6 | Local branch/checkpoint unverified |
| QA measurability | 8 | Clear criteria; test fixtures and budgets still needed |
| Overall readiness | 7 | Strong direction, implementation gated by W0 |

## 8. Stop conditions

Do not proceed with implementation if:
- local execution branch differs from expected and has not been preserved;
- full backend test suite fails;
- report projection changes cannot preserve old versions;
- any UX proposal requires storing credentials in browser persistence or URL;
- a visual exhibit cannot be traced to a real schema/finding;
- 3D blocks first content or lacks poster fallback;
- case UI implies API capability that does not exist.



---

## Second-pass independent adversarial audit — 2026-12-19

### Audit evidence boundary

This pass inspected the GitHub-visible source, OpenAPI, planning documents, implementation receipts, public design references and current official library/asset pages. It did not execute the local app, interact with its local runtime, inspect the user's Windows working tree, or run model inference. Public-site HTML extraction does not equal a hands-on browser interaction test. Those gaps remain explicit.

### Findings and disposition

| ID | Severity | Finding | Evidence / impact | Required correction | Status |
|---|---|---|---|---|---|
| A-01 | P0 | Execution baseline is not reconciled | Local implementation branch/checkpoint and worktree cannot be observed from this execution environment; overwrite risk | W0 preserve local state and inspect checkpoint before implementation | Owner-blocked; hard stop until local W0 receipt |
| A-02 | P1 | Landing concept is partially disconnected from real product | Current 3D scene is decorative three-ring optical assembly; hero itself is CSS image planes | Recompose around the actual specimen image and evidence questions; make all annotations truthful | Corrected in plan |
| A-03 | P1 | Prior palette description contradicts source | Current theme is cool neutral/blue/teal Optical Editorial Lab | Retain/refine source identity; no green/copper migration | Corrected in plan |
| A-04 | P1 | Case and analysis lifecycle can be misrepresented | API accepts one image per analysis but up to 100 case evidence attachments | Model case as a collection of individual evidence items and runs | Corrected in plan |
| A-05 | P1 | Current reader is not the requested three-section report | ReaderDocument v1–v9 and current HTML show overview/evidence/measurements/limits/sources | Add reader-v10 with explicit evidence position and immutable history | Corrected in plan |
| A-06 | P1 | Comparison illustration could be mistaken for a corpus | Current ReaderMetric has camera/generated explanatory fields and hypothetical SVG; no verified matched cohort in this pass | Remove generalizing language; no corpus claims without frozen validated reference corpus | Corrected in plan |
| A-07 | P1 | PR #2 CI fails in the final Playwright step | Current PR-head run 88: 268 backend tests passed, 26 skipped, Ruff/contracts/typecheck/build passed; 48/52 browser tests passed and four viewport variants failed on the same benchmark error-message assertion. The exact expected string is absent from current UI/backend source; current API message differs. | Align the test expectation with the canonical API/UI error contract without weakening the 409 behavior; rerun all browser widths | Diagnosed; implementation blocker |
| A-08 | P2 | Existing route transitions do not yet prove a single shared case/inspection context | Separate inspection/workspace providers; case manager has own selected state | Integrate context without merging capability stores or persisting secrets | Plan specified |
| A-09 | P2 | Landing page has only four main sections | Source page has hero, evidence, report and continue/case panel | Add carefully sequenced contradiction, report, trust and final CTA chapters | Plan specified |
| A-10 | P2 | 3D fallback is strong but should be verified under GPU/context loss | Existing scene has poster fallback, lazy load, offscreen pause and disposal; no runtime verification here | Add automated context-loss and reduced-motion tests; no continuous idle loop | Plan specified |
| A-11 | P2 | Case limits and retention are not sufficiently visible in product language | APIs enforce 100-case, 100-attachment, 100-note limits; retain days are bounded and temp session can shorten them | Expose effective policy and avoid implying indefinite archive | Plan specified |
| A-12 | P2 | Prior reports' semantic versions need stronger golden testing | Reader policy versions v1–v9 already exist | Freeze v1–v9 snapshots, token maps and render dispatch | Plan specified |
| A-13 | P3 | A new UI primitive library is not yet justified | Existing app uses native/custom CSS controls and no UI library | Retain custom controls until a measured accessibility gap is proven | Decision |
| A-14 | P3 | Website research pages are not all inspectable as live interactive demos through text-only retrieval | Some galleries/template pages blocked or text-only | Mark evidence type; do not claim hands-on interaction tests where not performed | Explicit limitation |

### Five independent reviewer passes

**A — Creative director:** Evidence Plate is stronger than an abstract observatory or generic archive because the image itself carries the story. Reject floating 3D, lens ornaments, fake scanlines, glowing data and generic dark SaaS tropes. The current hero's AI-generated specimen is visually coherent but must stay labelled illustrative. The page needs a complete editorial narrative and one signature motion sequence, not motion in every section.

**B — HCI reviewer:** The highest-risk mental-model break is the handoff from temporary inspection to owner workspace/case. Users must know whether they are still in a temporary capability context, whether their image is attached, how long it is retained and whether a report is tied to this run. A case can hold many images, but the system does not run a batch multi-image analysis. Progressive disclosure and a single visible next action are more important than showing all panels at once.

**C — Principal engineer:** Pydantic remains canonical; OpenAPI and TS are generated. Session, evidence and report grants must remain distinct. Reader-v10 must be additive. Do not add an Investigation entity, R3F, GSAP, Lenis, a chart framework or new report index without a demonstrated requirement. The CI failure is now source-diagnosed as a stale benchmark error-copy assertion; implementation must align the test and API/UI contract and rerun the full suite.

**D — Forensic/scientific reviewer:** Detector scores and development operating bands are not calibrated probabilities. C2PA validity, signer trust, editable EXIF, generator traces, file integrity and pixel measurements remain separate. A missing/failed/unavailable check is not negative evidence. Reference examples must be cohort-valid and matched for processing; otherwise omit the comparison. Every claim and exhibit must resolve to completed finding and source references.

**E — QA director:** A plan is not release evidence. Require exact commit-linked test receipts, six responsive widths, report v1–v9 golden fixtures, v10 mixed/partial/failed fixtures, expiry/lock tests, checksum failures, keyboard alternatives, screen-reader announcements, reduced-motion and actual performance budgets. The CI failure must be fixed without weakening the unqualified-model error-path assertion; preserve exact receipts.

### Overall disposition

The planning package is **conditionally ready**: no unresolved P0 is identified, but application execution remains blocked on W0 local-state preservation and the P1 CI assertion correction. Local visual quality, performance and interaction remain unverified until the required prototype and runtime review.



| A-15 | P2 | Root README branding statement is stale | README claims deep green/warm paper/copper; current theme tokens and `docs/ui-ux-redesign/02-design-system.md` specify cool neutral/blue/teal | Treat source tokens as current and correct README separately | Open documentation drift |



| A-16 | P1 | Earlier report-version shorthand was ambiguous | Actual latest `reports.py` snapshot is report-v13 / investigation-reader-v9; report-v10 already exists and maps to fieldbook | Use report-v14 / reader-v10, extend existing brief renderers and add tokens-v6 | Corrected in plan |



| A-17 | P1 | Existing reader-v9 HTML/PDF theme tokens diverge | `report-viewer.tsx` selects `tokens-v4.json` for brief presentation, while `brief.py` maps reader-v9 to `tokens-v5.json`; values differ in ink, muted, accent, line, masthead, status surfaces | Add a dedicated v10 token file and assert HTML/PDF token parity; separately decide whether to correct v9 HTML without silently changing historical presentation | Open source-confirmed issue |


## Final consolidation — independent adversarial disposition (2026-12-19)

### Canonical decisions

- Creative direction: **The Evidence Plate**, within the source-grounded **Optical Editorial Lab** identity.
- Product model: one analysis per evidence item; cases organize multiple evidence items and their separate analysis/report histories.
- Report target: report-v14 / investigation-reader-v10 / tokens-v6; historical report-v1–v13 and reader-v1–v9 remain unchanged.
- Evidence position: explicit, versioned server-side relation; never infer from score, tone, color or method name.
- Temporary and persistent case retention must be visibly distinct.
- Existing source and CSS first; optional Three.js only after visual prototype and performance gates.

### New source-confirmed findings

| ID | Priority | Finding | Required action | Owner / gate |
|---|---|---|---|---|
| A-18 | P1 | Temporary-workspace cases are capped at temporary expiry; ending the temporary owner removes its case context. | Label temporary saves as ephemeral; add verified transfer or re-upload fallback. | W2 |
| A-19 | P1 | Case attachment route has no idempotency-key contract; retry can update retain_until and emit another event. | Reconcile by GET after uncertain outcome; propose API idempotency only with explicit contract/test. | W2 / W1 |
| A-20 | P1 | Current InterpretationPanel has no explicit relation to the primary verdict; ReaderEvidence has no position field. | Add a typed relation and policy ID; legacy/missing relation defaults CONTEXTUAL. | W1 / W3 |
| A-21 | P1 | No approved high-fidelity OriginScope visual prototype or responsive screenshot evidence exists in PR #2. | Complete the 1440/390/320/reduced-motion prototype gate before full animation implementation. | W5 |
| A-22 | P1 | Current PR-head CI failure is a stale error-copy assertion: test expects “A locally qualified official checkpoint is required.”; current backend returns “A locally qualified checkpoint is required for the selected model.”; UI helper surfaces the API error message. | Align canonical copy/test contract; preserve the unqualified-model 409 path; rerun 52 browser tests. | W0/W6 |
| A-23 | P1 | Local implementation branch, working tree, stashes, worktrees and checkpoint cannot be inspected in this environment. | Verify and preserve on the actual implementation machine before edits. | W0 |
| A-24 | P1 | Temporary-to-persistent transfer using an original evidence capability is technically permitted by current API structure but has no end-to-end post-cleanup proof. | Add an integration test for transfer, temp cleanup and continued persistent-case access; otherwise use re-upload fallback. | W2 |

### P1 issue status

- A-07: diagnosed; implementation CI blocker remains.
- A-17: source-confirmed v9 HTML/PDF theme mismatch; v10 parity requirement is specified.
- A-18–A-24: recorded with owners and verification paths.
- A-15 root README branding drift remains P2 and is intentionally outside this planning-only PR.

### Final sign-off

- **P0:** A-01 remains owner-blocked because local implementation state cannot be inspected here. W0 is a hard stop; the implementation executor must resolve it before application edits.
- **Planning-package readiness:** conditionally ready under the directive's explicit owner-blocked P0 allowance; decisions are consolidated and every blocker has an owner and verification path.
- **Application implementation readiness:** not yet established; W0 is mandatory.
- **CI/release readiness:** not ready; run 88 failed.
- **Visual validation:** not established; prototype remains a required gate.

This is a planning sign-off only. It is not an implementation-complete or release approval.
