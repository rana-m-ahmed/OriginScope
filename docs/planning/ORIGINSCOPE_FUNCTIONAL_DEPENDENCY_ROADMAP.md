# OriginScope — Functional Dependency Roadmap

**Baseline:** 2026-12-19. This is the recommended implementation sequence for a separate execution agent. It is not authorization to modify the repository outside approved packages.

## 1. Critical path

```text
G0 Baseline + test truth
 ├── G0.5 CF/FVT-639 identity design and migration
 ├── G1 Evidence lifecycle
 ├── G6 API/database/contract baseline
 └── G10 Security threat model
        ↓
G2 Analysis/worker reliability
        ↓
G3 Forensic qualification ── G4 Detector qualification
        ↓                       ↓
             G5 Interpretation/verdict
                       ↓
G7 Workspace/case hardening
G8 Benchmark reproducibility
G9 Report/export integrity
G11 Performance/operations
                       ↓
G12 Integrated regression + independent acceptance
```

G1, G6 and G10 can begin in parallel after G0. G0.5 can run in parallel with G1/G6 at the design/inventory stage, but code migration must be coordinated with frozen contracts and report compatibility. G2 depends on G0 and should precede major changes to forensics, models, benchmarks and report workers. G5 depends on qualified evidence/method semantics. G9 depends on G5 and identity decisions. G12 depends on all adopted packages.

## 2. Package roadmap

| Order | Group | Goal | Depends on | Parallelism | Approval gate |
|---:|---|---|---|---|---|
| 0 | G0 | Reproduce current baseline; reconcile receipts and test coverage | None | None | Baseline report approved |
| 1 | G0.5 design | Decide canonical CF/FVT-639 IDs, provenance schema and alias rules | G0 | With G1/G6 audit | Identity ADR approved before code |
| 2 | G1 | Evidence custody, crash consistency, retention/deletion and intake abuse | G0 | With G6/G10 | Custody/security tests pass |
| 3 | G6 | API contracts, migration matrix, endpoint invariants | G0 | With G1 | Contract/migration gate |
| 4 | G10 threat model | Define local/private threat boundary, outstanding OS isolation, quotas, backups | G0 | With G1/G6 | Threat model approved |
| 5 | G0.5 implementation | Add canonical aliases and new-record identity without changing weights/behavior | G0.5 design, G6 | Limited parallelism | Old/new compatibility and parity |
| 6 | G2 | Analysis/report/benchmark worker state machines, leases, fairness and recovery | G0, G1, G6 | Separate tests can parallelize | Crash-injection and fencing gate |
| 7 | G3 | Method inventory, recipe validation, resource and scientific scope | G0, G1, G2 | Per-method audits can parallelize | Method qualification matrix approved |
| 8 | G4 | CF/FVT runtime integration, identity, independent detector evaluation | G0.5, G2, G3 | Independent dataset curation can parallelize | Scientific approval; no unapproved cutoff |
| 9 | G5 | Interpretation, evidence groups, verdict and policy compatibility | G3, G4, G6 | None for semantic changes | Finding-linked policy tests |
| 10 | G7 | Owner/session/case/temporary workspace authorization and retention | G1, G6, G10 | With G8/G9 tests | Cross-owner denial matrix |
| 11 | G8 | Dataset QA, frozen benchmark specs, row replay and metrics | G0.5, G2, G4, G6 | With G7/G9 | Reproducibility gate |
| 12 | G9 | Report snapshot, requested checks, model identity, historical projection and exports | G0.5, G2, G5, G6 | With G7/G8 | Snapshot/export compatibility gate |
| 13 | G10 implementation | OS-level parser/renderer controls, quotas, backup/WAL lifecycle, security tests | G1, G7, G9, threat model | Selected controls parallel | Independent security approval |
| 14 | G11 | Representative performance/operations baseline and measured optimization | G1–G10 adopted changes | Instrumentation parallel | Baseline and regression proof |
| 15 | G12 | Integrated full regression, acceptance, docs and release decision | All adopted packages | None for final signoff | Independent approval |

## 3. Implementation group briefs

### G0 — Repository baseline

**Artifacts:** dated baseline report, exact commit SHA, test-to-behavior map, environment/asset inventory, migration status, CI status.  
**Files:** README/AGENTS and implementation receipts for reconciliation; test suites and CI workflow for inspection.  
**Exit:** all existing checks rerun or explicitly marked unavailable; no guessed status.

### G0.5 — Detector identity migration

**Artifacts:** identity ADR, occurrence inventory, compatibility matrix, canonical registry contract, migration script/plan, before/after manifest and inference parity receipt.  
**Files:** `services/api/app/analysis.py`, `model_registry.py`, `contracts.py`, `services/worker/inference/`, both manifests only if metadata fields require a safe additive update, benchmark worker/specs, report projections, frontend model labels, tests and docs.  
**Exit:** canonical CF/FVT-639 new records; historical records retain old identity; no changed checkpoint/processor/adapter hash or inference output.  
**Rollback:** revert alias writer while retaining read aliases; never rewrite immutable snapshots.

### G1 — Evidence lifecycle

**Artifacts:** custody invariant map, crash-point matrix, adversarial intake corpus, refcount/retention invariants, deletion/backup semantics.  
**Files:** `evidence.py`, imaging subprocess, migrations only if required, evidence tests and security audit.  
**Exit:** hashes stable; crash reconciliation and authorization verified.  
**Rollback:** additive behavior only; retain old storage layout until verified migration complete.

### G2 — Worker reliability

**Artifacts:** analysis/report/benchmark state diagrams, transition table, fencing matrix, fault-injection receipt, queue fairness results.  
**Files:** `pipeline.py`, `processes.py`, inference child lifecycle, `reporting/jobs.py`, `benchmarks/jobs.py`, DB migrations only if state metadata is demonstrably missing.  
**Exit:** stale worker writes rejected; interrupted eligible work resumes or ends deterministically; no loss of independent completed stages.

### G3 — Forensic methods

**Artifacts:** method/recipe catalog, qualification status, input assumptions, resource budget, reference fixture pack and sensitivity report.  
**Files:** `services/worker/forensics/`, `engine_cpu.py`, forensic policy, interpretation blind spots and tests.  
**Exit:** each exposed method's claims are limited to what its validation supports. Research candidates remain gated.

### G4 — Detector system

**Artifacts:** identity-parity receipt, model qualification matrix, independent evaluation protocol/results, threshold decision memo, resource profile.  
**Files:** `model_registry.py`, `analysis.py`, `inference/`, `ml/*.json`, benchmark specs/workers, verdict policy only after approval, tests.  
**Exit:** both detector assets independently identified and safely invoked; no unqualified cutoff or probability claim. FVT-639 label does not imply qualification.

### G5 — Interpretation and verdict

**Artifacts:** evidence claim taxonomy, conflict table, policy version ADR, historical fixtures and independent review.  
**Files:** `interpretation.py`, `source_types.py`, `references.py`, `verdict.py`, `origin_summary.py`, report validators and tests.  
**Exit:** all claims finding-linked; correlated channels not double-counted; policy history immutable.

### G6 — API/database/contracts

**Artifacts:** endpoint matrix, migration matrix, contract generation receipt, DB integrity report.  
**Files:** `main.py`, `contracts.py`, `database.py`, `migrations/`, `packages/contracts/`, web API clients and tests.  
**Exit:** no DTO drift; fresh/upgrade/concurrent startup paths pass.

### G7 — Private workspace

**Artifacts:** authorization matrix, session lifecycle matrix, retention/revocation tests and privacy review.  
**Files:** `sessions.py`, `owners.py`, `cases.py`, `case_routes.py`, workspace contracts, frontend session/workspace components and tests.  
**Exit:** no cross-owner access; private capabilities remain memory-only; local-only deployment claims stay accurate.

### G8 — Benchmark Lab

**Artifacts:** dataset admission rules, leakage/rights limitations, frozen spec schema, replay oracle and metric parity receipt.  
**Files:** `benchmark_contracts.py`, `benchmark_preflight.py`, `benchmarks.py`, `services/worker/benchmarks/`, recompute script and tests.  
**Exit:** deterministic development evaluation and replay; no independent accuracy claims from convenience data.

### G9 — Reports

**Artifacts:** report invariants, historical compatibility matrix, export manifest/hash receipt and renderer failure matrix.  
**Files:** `reports.py`, `report_document.py`, `report_findings.py`, `report_validation.py`, `services/worker/reporting/`, report frontend access/client components and tests.  
**Exit:** immutable snapshots, complete check states, valid references, historical reproducibility and checksum-verified artifacts.

### G10 — Security and privacy

**Artifacts:** updated threat model, OS isolation evidence, quotas/rate-limit test report, backup/restore and WAL lifecycle procedure, independent security signoff.  
**Files:** upload/API boundaries, image parser and report renderer process wrappers, session/configuration, operational scripts/docs and adversarial tests.  
**Exit:** all local release gates addressed; public release still requires separate hosted identity/deployment qualification.

### G11 — Performance and operations

**Artifacts:** representative workload definition, baseline dashboard/receipt, bottleneck analysis, optimization parity report and runbook.  
**Files:** worker/forensics/inference/reporting hot paths, DB indexes only if measured, operational scripts/docs.  
**Exit:** quantified improvement without semantic changes; no arbitrary concurrency/cache changes.

### G12 — Integrated qualification

**Artifacts:** complete QA receipt, test scenario matrix, independent review, known-limitations register, release decision.  
**Files:** no broad feature work; only evidence-backed fixes and docs.  
**Exit:** zero P0/P1 issues; approved P2 exceptions; every acceptance criterion demonstrated.

## 4. Critical path and parallel work

**Critical path:** G0 → G0.5 identity decision → G2 reliability → G3/G4 qualification → G5 policy → G9 report compatibility → G10 security → G12.

**Safe parallel work after G0:**
- G1 evidence audit, G6 contract/migration audit and G10 threat-model update.
- Dataset curation/legal-rights review can run alongside G2 but cannot use results to claim qualification until G4 approval.
- G7 authorization tests and G8 benchmark fixture design can proceed after their API/worker interfaces are frozen.
- Report renderer threat modeling can run with G9 invariant tests, but code changes must coordinate with G2 worker state.

**Do not parallelize:**
- Competing changes to `contracts.py`/generated contracts.
- Detector ID migration and report projection changes without a shared ADR.
- Worker lease schema changes across analysis/report/benchmark jobs without one compatibility plan.
- Verdict policy changes while report historical fixtures are being re-baselined.

## 5. Required artifacts per PR

Every implementation PR must include:
1. Issue IDs addressed and exact current behavior.
2. Files/functions changed and why.
3. Explicit non-changes (especially original bytes, model weights, historical snapshots and thresholds).
4. Migration/compatibility impact.
5. Unit/integration/E2E tests and negative cases.
6. Raw test output and environment.
7. Before/after hashes where identity or evidence is involved.
8. Rollback steps.
9. Updated implementation receipt/feature matrix only after verification.
10. Independent reviewer approval for P0/P1 and scientific/security changes.

## 6. Rollback principles

- Prefer additive schema changes and dual-read/single-write migrations.
- Back up and restore-test SQLite before data migrations.
- Preserve old detector aliases and report readers through a compatibility window.
- Never delete historical model identities, verdict policies or report projection code until retention requirements and replay are satisfied.
- Do not force-push or rewrite immutable artifacts.
- If a migration cannot be safely reversed, provide forward repair and tested backup restore before deployment.

## 7. Completion gates

| Gate | Must be true |
|---|---|
| Baseline | Reproducible environment, tests and exact main commit recorded |
| Evidence | Custody, authorization, refcounts, cleanup and crash tests pass |
| Identity | CF/FVT-639 canonical new IDs; legacy history intact; weights/recipes unchanged |
| Reliability | Analysis/report/benchmark leases and recovery proven |
| Science | Methods and models have honest qualification status; independent evaluation approved where claimed |
| Domain | Verdicts and interpretations are scoped, versioned and finding-linked |
| Contracts | OpenAPI/TS generated and migration matrix passes |
| Privacy | Session/case isolation, deletion semantics and backup policy proven |
| Exports | Snapshot, PDF/JSON/ZIP and hashes verify |
| Operations | Resource/performance baseline and runbooks approved |
| Final | Independent QA signs all P0/P1 closure and remaining limitations |

## 8. Execution-agent handoff

Start with G0 and produce the baseline report before changing code. Submit the G0.5 identity ADR for reviewer approval before implementing any detector rename. Do not interpret this roadmap as approval to add PRNU, CFA, a new queue, a new database, hosted identity, Docker or public deployment. Those require separate evidence-based decisions.
