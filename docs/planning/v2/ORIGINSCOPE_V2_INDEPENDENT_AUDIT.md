# OriginScope V2 — Independent Critical Audit

**Reviewed baseline:** `898cb938131f0d2e7d7d8ebb387ecc45a894da17`.  
**Mode:** Repository source/document review via GitHub. Application was not run; no new screenshots or tests were produced in this planning assignment.

## 1. Executive assessment

The V2 direction is coherent and feasible as a frontend-led transformation with a bounded report-version workstream. It is not implementation-ready until current runtime screenshots, exact contract/payload mapping, package compatibility and report fixture parity are validated.

The most important correction to the brief is that OriginScope already has a substantial design system, previous UX audits, existing report design work and tested flows. Repeating a greenfield design system or installing multiple component ecosystems would add risk without solving the central comprehension problems.

## 2. Creative review

**Strengths**
- Evidence Atelier direction emphasizes image-led editorial composition and instrument precision.
- Restrains 3D to one optional public demonstration.
- Avoids template-like dashboards and excessive cards.
- Gives report a coherent publication identity.

**Risks**
- “Editorial” could become decorative and slow down common operational tasks.
- Warm paper / serif styling may reduce density and contrast if not carefully controlled.
- Landing motion could distract from the actual task.

**Corrections**
- Use strong typographic hierarchy and measured image annotation; keep workbench task-first.
- Ensure first viewport has a clear action and no cinematic intro gate.
- Do not animate essential evidence or status.
- Prototype with real application screenshots and real report output.

## 3. HCI review

**Strengths**
- Single Inspect destination reduces duplicate navigation.
- Progressive disclosure exposes evidence without overwhelming first-time users.
- Plain-language terminology and distinct reviewer annotations improve comprehension.
- Report comprehension becomes an explicit test.

**Risks**
- “Quick” and “Deep” may still be ambiguous unless scope, time and coverage are described accurately.
- A secondary evidence rail may be too dense at 1024 px.
- Case tabs may hide key history from users.

**Corrections**
- Explain exactly which method families are requested by each mode, only when backend contracts confirm it.
- Use a responsive one-column fallback until two-column readability is demonstrated.
- Case detail overview should summarize image, analysis, notes and report availability without hiding them behind unfamiliar labels.

## 4. Engineering review

**Strengths**
- Preserves Pydantic as source of truth and generated API types.
- Protects capability tokens and report grants.
- Recognizes report document versioning and immutable snapshots.
- Selects one primitive foundation rather than installing every library.

**Risks**
- Current app CSS has history of appended overrides; visual redesign without a CSS migration strategy may worsen specificity.
- Adding shadcn source components may pull in Tailwind assumptions/helpers.
- Base UI is newer than Radix and must be checked for required controls and current release quality.
- New report contract may require schema/migration changes beyond the desired UI scope.
- Existing ReaderDocument may not expose every desired label/caption/field.

**Corrections**
- First create a contract-to-screen matrix and inspect exact generated OpenAPI schema.
- Do not approve shadcn components until dependencies and copied code are reviewed.
- Run Base UI/Radix spike before selecting.
- Make report V2 additive, versioned and backward compatible.
- Keep API changes out of W1/W2 unless documented gap requires them.

## 5. Source-grounded issues and hypotheses

| ID | Finding | Evidence status | Severity | Next validation |
|---|---|---|---|---|
| V2-01 | Evidence result presentation requires a more scannable ledger | Prior UI audit reports seven equally weighted collapsed details | P1 | Reproduce current route and run comprehension task |
| V2-02 | Raw IDs in case history harm user recognition | Prior audit documents UUID-first labels | P1 | Inspect current case manager at all widths |
| V2-03 | App and report visual identities differ | Prior audit documents green/copper app vs navy/blue reader | P2 | Capture current reader and compare |
| V2-04 | Stylesheet has accumulated overlapping passes | Prior audit measured large appended stylesheet and overrides | P2 | Reinspect current CSS cascade and computed styles |
| V2-05 | Mobile report first viewport prioritizes toolbar over verdict | Prior audit documents stacked masthead/toolbar/export controls | P1 | Reproduce at 360/390/768 |
| V2-06 | Historical case-note selection may omit latest notes | Prior audit claims oldest-50 ordering defect | P0/P1 data correctness | Verify current query and add regression fixture before deciding |
| V2-07 | Motion test timing may be flaky | Prior audit identifies fixed waits | P2 | Replace with deterministic observable state if still present |
| V2-08 | Landing page lacks sufficient distinctiveness | User-reported product issue; current runtime not captured | P2 | New screenshot and moderated first-impression test |
| V2-09 | Current app may need additional UI primitive foundation | Hypothesis | P3 | Base UI/Radix spike; no package until justified |

Do not treat historical audit findings as newly observed defects. They require revalidation against current HEAD and current runtime.

## 6. Unresolved decisions

1. Base UI vs Radix: resolve via prototype, compatibility and keyboard/AT test.
2. Recharts vs current bespoke SVG: inspect chart payloads and compare bundle/accessibility.
3. OpenSeadragon: defer unless high-resolution tile requirement exists.
4. Motion: CSS first; add Motion only for concrete gesture/layout use case.
5. Report V2 schema: determine whether existing ReaderDocument supports full narrative or needs additive versioned fields.
6. Case-note limit/order: verify actual query and product semantics.
7. Landing visual concept: test at least two static compositions before committing to 3D.

## 7. What was not verified

- Application runtime, local services or actual browser screenshots.
- Current full browser/backend test status.
- Current uncommitted working tree (GitHub connector exposes repository refs, not the user's local working tree).
- Exact dependency vulnerability state.
- Package release metadata beyond official docs and repository references.
- Live report rendering and PDF page breaks.
- All backend method payloads and report contract fields.
- Full content of every previous implementation receipt.

No claims of successful runtime validation are made.

## 8. Final recommendation

Proceed to implementation only after a short G0 execution survey on the same main commit: run the prescribed local test suite, capture route/state screenshots, inspect report fixtures and confirm the noted historical defects. Then implement W1, W2 and W3 with a coordinated vocabulary/ReaderDocument contract. The report reader and investigation ledger are the make-or-break work; landing-page spectacle is secondary.

**Readiness:** Directionally approved; implementation gated by G0 runtime evidence, package spike and report versioning review.
