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
