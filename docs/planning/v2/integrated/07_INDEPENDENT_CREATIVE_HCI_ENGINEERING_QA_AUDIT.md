# OriginScope V2 — Independent Adversarial Audit and Corrected Decisions

**Audit date:** 2026-12-19.  
**Source baseline:** main `898cb938131f0d2e7d7d8ebb387ecc45a894da17`; prior plan branch `c129cfa2a55de2029aa291e91958550de6b61033`.

## 1. What the repository evidence says

The current main already has a designed landing page, image study, evidence perspectives, optional Three.js artwork, case manager, workbench, inspection session, report viewer, typed API and local font assets. Therefore a plan that says “build a landing page from scratch” or “replace the entire UI library” is not justified by the repository. The task is to improve the composition and integration, not discard working product capabilities.

AGENTS.md imposes strict boundaries: preserve domain semantics, token architecture, capability security, immutable reader projections and original evidence bytes. The supplied prompt's local implementation checkpoint could not be verified remotely; its named branch was not in the remote branch list and checkpoint path returned 404. This is the highest-priority uncertainty.

## 2. Independent pass A — Creative director

**Score: 7/10 direction, pending visual prototype.**

Strengths:
- “The Image Under Examination” gives the hero a specific subject and narrative.
- A recurring image plane can connect hero, evidence and report without unrelated 3D motifs.
- Editorial typography and controlled negative space suit the scientific product.

Weaknesses and corrections:
- “Cinematic” can become over-produced; keep one signature hero movement and a small number of section transitions.
- Technical annotations can become pseudo-scientific decoration. Each mark must refer to an actual image boundary, selected region or labelled illustrative overlay.
- Do not use fake scanlines, floating data, glowing edges or fabricated measurements.
- Use one hero image as a recurring narrative anchor; do not change visual metaphor in every section.
- The existing green/paper/copper identity should be refined, not replaced.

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
