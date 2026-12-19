# OriginScope V2 — Integrated Product Experience Masterplan

**Status:** Planning-only, implementation-ready proposal.  
**Verified repository baseline:** `main` — `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Planning source branch:** `planning/originscope-v2-product-experience` — `c129cfa2a55de2029aa291e91958550de6b61033`.  
**New planning branch:** `planning/originscope-v2-integrated-experience`.  
**Verification date:** 2026-12-19.  
**Authority:** This package supersedes earlier V2 UX proposals where it explicitly records a changed decision. Existing backend contracts, security constraints and historical report semantics remain authoritative.

## Executive decision

Build OriginScope as **one continuous image-investigation environment**. The public site is an expressive editorial invitation; the authenticated/private workspace is a calm, precise instrument; the report is the readable communication layer of the same investigation. Cases are not a second product or an admin dashboard. They are the durable organizing context that makes work resumable.

The selected creative direction is **The Image Under Examination**: an editorial scientific studio in which an image is treated as an object to inspect, not a canvas for decorative effects. A controlled spatial image-plane reveal is the signature of the public landing page. The operational application uses the same visual grammar—registration marks, measured labels, image-led evidence, restrained copper accent—but not the same cinematic motion.

The product promise: *Understand what an image's file, signed history and pixels can tell you about how it was made—and what they cannot.*

## Repository truth and confidence

Verified on GitHub:
- `main` points to `898cb938131f0d2e7d7d8ebb387ecc45a894da17`; the repository default branch is `main`.
- The remote branch list contains `main`, `planning/originscope-v2-product-experience`, and `codex/originscope-forensics-and-reports`. The named `implementation/visual-evidence-v2` branch was not present remotely.
- The V2 checkpoint path `docs/implementation_reports/VISUAL_REPORT_CHECKPOINT_20261219.md` returned 404 on the prior planning branch. The reported 52 browser tests and six backend regression tests are therefore **not independently verified** here.
- The repository AGENTS.md says current execution truth belongs in `docs/implementation_reports`, functional and engineering correctness precede UI polish, and the working tree/local uncommitted state is outside GitHub connector visibility.
- Current main contains Next.js 16.4.6, React 19.3.1, Three.js 0.187.0, local Instrument Sans/Serif fonts, bespoke CSS/tokens, custom image-study/evidence-perspective landing components, a client workbench, case manager, inspection session, report viewer and typed OpenAPI client.
- Routes confirmed in the main tree: `/`, `/analyze`, `/workspace`, `/benchmarks`, `/guide`, `/reports/[reportId]`.
- Backend source areas confirmed: contracts, cases/case routes, report projection, report validation, analysis and worker reporting/forensics modules.

Not verified:
- Any uncommitted local implementation branch or working-tree diff.
- The claimed latest visual-report checkpoint and its test receipts.
- Current local screenshots, runtime behavior, browser performance, complete backend test results, package audit/license details for every optional library, and full payload examples for every method.

**Gate W0:** before implementation, the execution environment must reconcile its local branch and working tree with main, preserve uncommitted changes, inspect the actual checkpoint, and rerun the complete relevant test suites. Do not infer that the newer report implementation exists from the prompt.

## Product principles

1. Evidence before verdict theatre. Never combine heterogeneous channels into one score.
2. Show the result first, but keep every interpretation traceable to completed findings and references.
3. Distinguish observation, interpretation, alternative explanation, limitation and reviewer annotation.
4. A missing/failed/unrequested check is a coverage state, never negative evidence.
5. Preserve the original bytes and capability boundaries. UX convenience never justifies credential persistence.
6. One investigation context survives navigation where the existing session/capability model permits it.
7. Discovery can be expressive; work must be predictable.
8. Visualizations are derived from actual schemas and measurements, not from what looks impressive.
9. Use the least new technology necessary. Existing code and design tokens are assets, not obstacles.
10. Every important interaction has a keyboard, touch, reduced-motion and recovery path.

## Product architecture

Keep the public route and core application route structure unless source validation identifies a concrete problem. The navigation vocabulary is:
- **Inspect** — begin or continue an image examination.
- **Cases** — private investigation library and selected case.
- **Benchmark Lab** — specialist evaluation, separate from ordinary case work.
- **Guide** — methods, interpretation, privacy, limitations and help.

The active investigation is a context, not a new API entity. It is composed from existing case, evidence, analysis, findings, notes and report resources. Do not invent a persisted “investigation” table or multi-image case semantics without backend proof.

A user should experience:
**Open → create/open case (optional) → add image → select Quick/Deep → examine → understand assessment → inspect evidence → annotate → preserve/revise → generate report → return and resume.**

For users who begin without a case, inspection remains possible. Offer a clear “Save to case” action when supported. Do not silently imply that temporary memory-only inspection is durable.

## Information hierarchy

### Public landing
1. Product promise and one unmistakable action.
2. Interactive but explicitly illustrative product demonstration.
3. Independent evidence categories and what each can/cannot establish.
4. Case continuity and report readability.
5. Privacy, provenance and limitations.
6. Start inspection.

### Operational application
1. Current context and status.
2. Primary task/content.
3. Next meaningful action.
4. Evidence and supporting detail.
5. History, annotations and technical metadata.
6. Privacy/retention controls.

### Report
Exactly three dominant reader-facing sections:
1. RESULT
2. EVIDENCE IN FAVOUR
3. EVIDENCE AGAINST

A concise examination coverage/status strip may precede or accompany the evidence sections; technical methods, references and raw values belong in a subordinate appendix. See the report specification.

## Visual system: Evidence Atelier

Retain the existing warm-paper/deep-green/copper identity and local Instrument typography as the starting point. Do not replace it with a generic dark dashboard or a second theme system.

- Foundation: warm neutral paper, high-contrast ink, subtle ruled borders and quiet surface differentiation.
- Accent: deep green for primary action/identity; copper for measured emphasis and annotation—not as a universal status.
- Status: explicit label + icon/shape + semantic color. Color is never the only carrier.
- Display type: Instrument Serif for a few editorial headlines only.
- UI type: Instrument Sans for controls, body and navigation.
- Technical type: monospace for hashes, IDs, exact measurements and provenance values only.
- Composition: large image areas, aligned baselines, measured annotations, editorial whitespace, compact evidence ledgers and deliberate asymmetry.
- Avoid: repeated cards, glassmorphism, gradients as structure, random particles, fake metrics, decorative heatmaps, giant confidence gauges and excessive pills.

## Design decision: one integrated workspace

Select an adaptive split workspace:
- Header: case name (or “Temporary inspection”), selected image, analysis revision/status, breadcrumb and contextual actions.
- Main canvas: image or current selected finding.
- Evidence rail: assessment, check coverage, evidence groups and navigation.
- Context drawer/panel: selected finding details, notes and technical traceability.
- History/report area: part of the case context, not a separate disconnected app.

Desktop supports resizable/collapsible panels only if keyboard and stable layout behavior are implemented. Tablet collapses the rail into a labelled inspector. Mobile becomes a linear sequence with a compact sticky context strip; no tiny three-column layout.

## Scope classification

- **Frontend-only:** visual hierarchy, layout, accessible controls, client-side navigation, truthful presentation of existing states.
- **Existing-contract integration:** use current case/image/analysis/note/report APIs without changing semantics.
- **API-contract change:** new fields or endpoints requiring canonical Pydantic changes, OpenAPI regeneration, TS generation and compatibility tests.
- **Backend capability:** new persistence or domain behavior. Not presumed in this plan.

No backend change is implied by the word “integrated”. Every proposed UI action must map to an existing API or be explicitly marked as a future capability.

## Implementation order

W0 baseline reconciliation → W1 vocabulary/tokens/shell → W2 shared investigation context and route continuity → W3 inspection workflow → W4 report presentation/versioned projection → W5 evidence exhibits → W6 case continuity and history → W7 cinematic landing → W8 benchmark/guide alignment → W9 integrated QA/release.

This sequencing intentionally puts working product comprehension and workflow ahead of marketing spectacle. Landing-page art direction can be prototyped in parallel after the shared design tokens and asset policy are fixed, but must not delay functional acceptance.

## Non-negotiable invariants

Preserve evidence custody, immutable original bytes, SHA-256 verification, idempotent uploads, private scoped access, memory-only capabilities, expiry/lock, retention/deletion, verified downloads, READY report gating, immutable report snapshots, reviewer-note revision history, analysis state semantics and backend authorization.

Never place owner keys, image access tokens, report grants or CSRF secrets in URLs, localStorage or sessionStorage. Do not load report image URLs or dynamic user-supplied HTML. Do not mutate original bytes. Do not present an unavailable detector as negative evidence or an uncalibrated detector band as probability.

## Final release definition

A release candidate is acceptable only when:
- All primary user journeys pass functional tests.
- The report contains exactly the three required primary sections and has HTML/PDF semantic parity for its document version.
- Every visualized measurement traces to a real finding, unit, method and reference.
- Historical report versions render unchanged.
- Keyboard, screen-reader, reduced-motion and WCAG 2.2 AA checks pass.
- Responsive screenshots are reviewed at the specified widths.
- Performance budgets are measured against baseline and met.
- Complete backend and frontend test receipts name exact commit, command, environment and pass/fail/skip counts.
- The four independent critique passes have no unresolved critical issue.
