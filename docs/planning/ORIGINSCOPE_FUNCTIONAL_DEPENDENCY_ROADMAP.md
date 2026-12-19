# OriginScope — Functional Dependency Roadmap

**Audit baseline:** \`main\` at \`c905fedaaf39a684293e713b5caa4e6c82577bb9\`.  
**Purpose:** implementation order for a separate execution session. Planning only; no code change is authorized by this roadmap.

## 1. Recommended sequence

| Order | Package | Goal | Depends on | Parallelism / constraints | Exit gate |
|---:|---|---|---|---|---|
| 0 | G0 — Baseline | Reproduce current state and reconcile source, tests and receipts | None | Single owner; freeze exact SHA | BASE-0 |
| 1 | G0.5 — Identity architecture and ADR | Define CF/FVT-639 dimensions, aliases and four-axis qualification | G0 | Design may run with G1/G6 audits; no code until ADR | ID-1 design |
| 2 | G1 — Evidence integrity | Custody, crash consistency, event coverage and retention semantics | G0 | Can parallel with G6 and early security design; avoid schema edits conflict | CUST-1 |
| 3 | G6 — API/database/contracts | Contract semantics, migrations and generated TS baseline | G0 | Shared \`contracts.py\` and generated artifacts require one owner | API-1 |
| 4 | G1.5 — Investigation lifecycle | Formal state machines, Quick/Deep revisions, assessment/report eligibility, cancellation and UI projection | G1 + G6 design; G0.5 identity contract | Must precede worker redesign and broad frontend state changes | INV-1 |
| 5 | G2 — Worker reliability | Retry taxonomy, fencing, process cleanup, queue fairness and restart | G1.5 + G6; G1 custody events | One worker-state ADR across analysis/report/benchmark jobs | RETRY-1 / WRK-1 |
| 6 | G0.5 implementation — Canonical detector migration | Dual-read/single-write CF/FVT-639 IDs and registry projections | G0.5 ADR + G1.5/G6 contracts + historical fixtures | Do not parallelize with report/model registry contract changes | ID-1 / ID-2 |
| 7 | G3 — Forensic qualification | Method inventory, reference tests, sensitivity and permitted claims | G0/G1; G2 stable execution | Method science review can parallel with G4 data protocol; no new methods without ADR | METHOD-1 |
| 8 | G4 — Detector qualification | Asset/parity/science/operational matrix and independent evaluation | G0.5 implementation + G2 + dataset governance | CF/FVT evaluations may parallel if dataset split governance common | MODEL-1 / SCI-1 |
| 9 | G5 — Interpretation and verdict | Finding groups, C2PA trust policy, versioned verdict and history | G1.5 + G3 + G4 + G6 | Semantic policy and report projection must share reviewer | C2PA-1 / POL-1 |
| 10 | G7 — Private workspace | Owner/session/case/dataset/report authorization and retention | G1 + G6 + G1.5 + early security | Can parallel with G8 after API contracts frozen | AUTH-1 |
| 11 | G8 — Benchmark reliability | Dataset rights/lineage, frozen specs, replay and row fencing | G2 + G4 + G6 + G7 grants | Data governance before locked evaluation | DATA-1/2 / BEN-1 |
| 12 | G9 — Report/export correctness | Snapshot consistency, failed/partial/cancelled report semantics, history and renderer | G1.5 + G2 + G5 + G6 + identity migration | Report schema/reader policy must not conflict with verdict/model identity changes | RPT-1 |
| 13 | G10 — Integrated security qualification | OS isolation, process-tree control, quotas, backup/WAL and adversarial tests | G1/G2/G7/G9 + early security controls | Final independent security review; public profile separate | SEC-1..3 / PROC-1 |
| 14 | G11 — Performance and operations | Telemetry, restore, workload baseline, capacity and measured optimization | Stable G1–G10 behavior | Instrumentation may start earlier; optimization after baseline | OPS-1 / OBS-1 / PERF-1 |
| 15 | G12 — Independent system acceptance | Full matrix, known limitations, selected release profile | All selected-profile packages | No broad parallel feature development during signoff | FINAL |

This honors the requested structure while moving G1.5 before G2 and canonical detector code migration after the API/lifecycle contract. Early security controls begin with G1/G6/G7/G2; G10 is final integrated security qualification, not the first time security is considered.

## 2. Critical path

\`\`\`text
G0
 ↓
G0.5 identity ADR ───────────────┐
 ↓                              │
G1 + G6 + early security        │
 ↓                              │
G1.5 investigation lifecycle ←─┘
 ↓
G2 worker retry/fencing/process model
 ↓
G0.5 canonical ID implementation
 ↓
G3 forensic method qualification ──┐
 ↓                                  ├──> G5 interpretation / C2PA policy
G4 detector qualification ─────────┘              ↓
                         G7 private workspace     G9 reports
                         G8 benchmark governance ──┘
                                   ↓
                         G10 integrated security
                                   ↓
                         G11 operations/performance
                                   ↓
                         G12 independent acceptance
\`\`\`

### Why this order
- G0 prevents planning against stale receipts.
- G0.5 design comes early because model identity affects analysis config, benchmark specs, report snapshots and model cards.
- G1/G6 are foundational; G1.5 cannot define domain semantics without evidence and contract realities.
- G1.5 precedes G2 because cancellation, retry, reanalysis and report eligibility define what the worker must preserve.
- Canonical detector writes follow identity ADR and stable contract semantics, not before.
- G3/G4 establish what observations mean before G5 can change verdict semantics.
- G7/G8/G9 can proceed after shared API/state contracts freeze, but report semantics depend on G5 and G0.5.
- G10 final security qualification requires the actual process, report and workspace behavior.
- G11 performance targets follow stable functionality and representative measurement.

## 3. Safe parallel work

After G0:
- G1 evidence/custody audit, G6 API/migration audit and early security threat-model update.
- G0.5 identity occurrence inventory and ADR research can run with these audits.
- Scientific protocol and dataset rights/curation planning can run while G2 is implemented, but cannot produce a qualification claim until G4.
- Test authors can create isolated fixture corpora and traceability harnesses in parallel, provided they do not edit shared contracts.
- Telemetry requirements and backup/restore runbook design can begin early; implementation waits for stable event/state semantics.

After G1.5/G2:
- G3 method qualification and G4 detector evaluation can run in parallel with separate fixture/data owners.
- G7 authorization tests and G8 dataset governance can run in parallel after contracts are frozen.
- G9 report snapshot tests can be authored in parallel, but report schema changes must coordinate with identity and verdict policy changes.

## 4. Shared-file conflicts and coordination rules

| Shared resource | Potential collision | Rule |
|---|---|---|
| \`services/api/app/contracts.py\` + generated OpenAPI/TS | Identity fields, assessment/report states and error enums | One contract owner per PR; regenerate once; no parallel edits |
| \`services/api/app/analysis.py\` | model registry, config snapshot, Quick/Deep and identity semantics | G1.5 domain ADR first; G0.5 migration after contract freeze |
| \`services/worker/pipeline.py\` | retry taxonomy, cancellation, queue fairness and state finalization | One worker state-machine owner; no split PRs that assume different transitions |
| \`services/worker/processes.py\` + resident adapters | process-tree handling and error-code mapping | Cross-platform process ADR; tests before implementation |
| \`services/api/app/evidence.py\` + migrations | custody events, retention, quota and storage | G1 event schema reviewed before any migration; preserve object/refcount behavior |
| \`services/api/app/forensic_policy.py\` + \`provenance.py\` | C2PA policy schema and SDK normalization | G5 policy owner; new policy ID for semantic changes |
| \`model_registry.py\` + \`ml/*.json\` | four-axis qualification and canonical identity | No manifest/hash edits as a side effect of renaming |
| \`reports.py\` + report document/reader modules | incomplete state, model IDs and historical policy | Immutable snapshot compatibility suite must pass before schema change |
| migrations 001–010 | evidence, audit, investigation and job-state fields | Additive migration only after backup/restore test; sequential PRs |
| benchmark specs/metrics | dataset lineage, canonical IDs, retry and model state | Freeze spec schema and replay fixtures before migration |

## 5. Package handoff and required artifacts

### G0 — Baseline
- Exact commit, clean/dirty state, environment, dependency and model asset hashes.
- Full backend/ruff/OpenAPI/contracts/typecheck/build/E2E receipts or explicit skip reasons.
- Fresh and supported-upgrade migration matrix.
- Reconciliation of readiness/feature matrix and dated historical receipts.
- Test-to-behavior inventory.

### G0.5 — Identity ADR
- Canonical product ID proposal (\`cf\`, \`fvt-639\`), product display names.
- Upstream/checkpoint/backbone/adapter/head/preprocessing/version fields.
- Four qualification axes and transitions.
- Alias map for \`soko-786\`, \`commfor-224\`, \`dinov3l-lora\`.
- Historical compatibility and rollback plan.

### G1 — Evidence/custody
- Existing custody feature inventory; event coverage matrix.
- Crash injection and refcount/retention invariants.
- Proposed event envelope, threat boundary and independent export verifier.
- Logical deletion/WAL/backup semantics.

### G6 — API/database
- Endpoint/state/error matrix.
- Contract source and generated artifact diff.
- Migration fresh/upgrade/concurrent/interrupted matrix.
- Explicit evidence/analysis/report state schema semantics.

### G1.5 — Investigation lifecycle
- Domain glossary and state diagrams.
- Quick/Deep/reanalysis/idempotency semantics.
- Assessment vs run status vs report state mapping.
- Cancellation linearization and retry boundaries.
- Report eligibility and FAILED/CANCELLED report wording.
- Frontend API-to-state projection and historical retrieval/deletion behavior.
- No new aggregate/table unless ADR demonstrates need.

### G2 — Worker reliability
- Shared failure taxonomy and retry table.
- State transitions and fencing matrix for analysis/report/benchmark.
- Process tree containment plan and platform support matrix.
- Mixed queue starvation/restart and resource exhaustion tests.

### G0.5 implementation
- Compatibility alias reader and canonical new writer.
- Manifest/artifact hash and inference parity receipt.
- Old report/benchmark replay.
- No changed model behavior.

### G3/G4 — Science and models
- Method qualification sheets and independent reference fixtures.
- Rights-cleared dataset protocol, leakage audit, locked split.
- Model four-axis qualification evidence.
- Scoped-use decision; no blanket “AI detector accuracy” statement.

### G5 — Interpretation/C2PA
- Trust policy version ADR and C2PA validation state table.
- Historical trust decision replay.
- Claim/finding/reference consistency tests.

### G7/G8/G9
- Owner isolation and retention matrix.
- Dataset lineage/rights manifest and benchmark replay.
- Immutable report snapshot and artifact verification, including failed/cancelled analysis semantics.

### G10/G11/G12
- OS isolation/adversarial report, backup restore and WAL lifecycle.
- Operational telemetry, representative performance baseline and runbook.
- Independent acceptance checklist and release profile decision.

## 6. Release-profile sequencing

### Profile 1 — Local private demo
Minimum: fresh local baseline, evidence/capability integrity, existing bounded queue, honest model/method status, private session safety, immutable exports, local-only warning, no public exposure. Preserve READY_PRIVATE_DEMO only if G0 confirms current state.

### Profile 2 — Qualified private investigation platform
Additional: G1.5 domain consistency, complete custody event coverage, scoped method/model scientific qualification, versioned C2PA trust, process containment, tested backup/restore/WAL, owner authorization, report comprehension and operational telemetry.

### Profile 3 — Public/hosted deployment
Additional: hosted identity/tenant isolation, quotas/rate limits, OS-level parser/model/renderer isolation, TLS/proxy/CSP, abuse response, backup/restore/purge, multi-host storage/queue design, independent security assessment, load/capacity targets and legal/privacy review. Not a continuation implied by local demo approval.

## 7. Rollback and migration principles

- Branch from the exact approved baseline and record SHA in every PR.
- Prefer additive schema and dual-read/single-write migration.
- Back up SQLite and prove restore before migration.
- Never rewrite analysis/report snapshots, historical verdicts or model identity.
- Keep old aliases/readers until the supported history window is explicitly closed.
- Do not run old/new worker binaries concurrently against an incompatible schema.
- If a migration is not safely reversible, document forward repair and restore procedure.
- Every PR states files changed, issue IDs, test IDs, output/hash parity, non-changes, risks and rollback.

## 8. First implementation package — exact handoff

**Start G0 only.** The first execution task is to produce a repository-grounded baseline report at the current main SHA:
1. Reconfirm main head and working tree.
2. Run the documented local backend, lint, OpenAPI, contract, typecheck, production build and browser E2E commands where environment permits.
3. Separate model-disabled and real-model runs.
4. Inspect existing tests' assertions and map them to the 34 issues.
5. Reconcile readiness receipts and feature matrix with current code and CI.
6. Report blockers and discrepancies; do not change application code.
7. Submit G0 evidence for review before starting G0.5 ADR or implementation.

**Do not start with renaming detectors, changing schemas, adding methods, replacing the queue or redesigning the UI.**
