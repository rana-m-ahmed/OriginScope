# OriginScope — Comprehensive Master Product, Forensic Science & Engineering Plan

**Document ID:** OS-PLAN-3.0  
**Date:** 15 November 2026  
**Status:** Implementation baseline / proposal for execution; **not** a certification of completed software  
**Project:** OriginScope — Image Authenticity & Digital Forensics Workbench + Forensic Benchmark Lab  
**Primary audience:** OriginScope team, coding agents, technical supervisor, QA/research reviewers  
**Companion:** [`CODEX_ORIGINSCOPE_MASTER_BUILD_DIRECTIVE.md`](./CODEX_ORIGINSCOPE_MASTER_BUILD_DIRECTIVE.md)  
**Source of truth:** Existing `OriginScope_Product_Kickoff` project; `docs/PRODUCT_MASTER_SPEC.md`; `docs/forensic_platform_v2/*`; November 13 ViT-arsenal selection and continuity handoff; OriginScope v8.3–v8.7.1 audits. The source citations and direct official links are in §29.

> **Product thesis:** OriginScope is an *evidence-centered image investigation and detector-evaluation platform*. It preserves submitted bytes, separates cryptographically verified claims from editable metadata and statistical predictions, documents failure conditions, supports structured investigations, and makes each report reproducible. A model score is evidence about a model's response—not proof about reality.

> **Current implementation truth:** The existing v0.2 starter has a limited FastAPI upload/hash/private-store/deletion API, a basic Next.js upload/evidence UI, and four passing backend tests in the prior build. CF inference, C2PA, metadata workers, cases, Benchmark Lab and report generation **are not yet implemented**. The current frontend build, deployment latency and live end-to-end model correctness are **unverified**. This document plans those capabilities; it does not pretend they exist.

---

## 1. Executive resolution and acceptance contract

### 1.1 Two mutually reinforcing product pillars

1. **OriginScope Investigation Studio:** One image or a collection of images → safe intake → original-byte preservation → independent evidence channels → qualified assessment → optional Deep Inspection → case record → versioned human and machine-readable report.
2. **OriginScope Benchmark Lab:** Registered datasets and sources → label, rights, ancestry and leakage audit → frozen model/protocol selections → matched image-level inference → source/generator/processing metrics and uncertainty → failure explorer → reproducible reviewer bundle.

Both consume a common **finding registry**, **model registry**, **artifact registry**, **evaluation policy**, and **versioned analysis record**. The Benchmark Lab supplies *measured operating-domain limitations* to Investigation Studio's model explanations; it must **not** retroactively declare an arbitrary uploaded image in-distribution or authentic.

### 1.2 What makes the product credible and distinctive

- A separate, human-readable result for **file custody integrity**, **signed provenance**, **untrusted metadata**, **statistical AI-origin signals**, and **processing sensitivity**; never a naive weighted “truth percentage.”
- A clickable **claim-to-evidence graph**: every summary statement connects to finding IDs, source bytes/derived artifacts, exact software revisions, execution receipts, and limitations.
- Explicit differences between *presence*, *cryptographic validation*, *signer trust*, *asserted creation history* and *factual scene truth*.
- Reproducible **analysis versions**: re-evaluating the same file under new model thresholds generates a new record and retains the old decision.
- A **forensic benchmark and error atlas** that reveals where detectors fail on real camera sources, generator families, codecs, unseen sources, and harmless transformations.
- **Conservative automation**: uncertainty/unsupported status is a valid answer; machine learning and signed provenance never mechanically certify all claims.
- **High engineering quality**: correct feature parity, secure intake, durable jobs, measured performance, resource isolation, comprehensive audit trails, and accessible UI.

### 1.3 Definition of successful release

At minimum a user can upload a real JPEG/PNG/WebP file; the service verifies and stores the original unchanged; calculates a reproducible SHA-256; runs a **real pinned CF-224 inference**; records observed file facts, supported EXIF/C2PA states, and an evidence-qualified narrative; then renders the result and exports a hashed report. The app must demonstrate failure and contradiction cases, not only happy-path images.

The coursework release also needs a real team-trained Vision Transformer checkpoint, documented training/evaluation and model card; an investigation workspace; a functional higher-resolution Deep Inspection; and a non-deceptive Benchmark Lab (a core **small fully working** benchmark is preferable to a broad broken dashboard).

### 1.4 Hard non-goals for the first release

No promise of universal real/fake truth; no legal admissibility certification; no “proof of original camera capture” from EXIF; no proof from a missing C2PA manifest; no forged/manipulated-region mask based on a whole-image detector; no camera attribution without references; no arbitrary URL ingestion/SSRF; no real-time video; no public reverse-image upload of private user images without consent; no invented model ensemble confidence; no uncapped anonymous data retention; no reliance on Kaggle as a serving API.

---

## 2. Decision hierarchy, existing evidence and historical corrections

| Topic | Current decision | Why / evidence boundary |
|---|---|---|
| Product identity | Image-authenticity *and* digital-forensics workbench, extended with Benchmark Lab | Original university proposal, build plan, v2 research |
| Initial model | Official **OwensLab CF-224** | Small reference ViT, available weights; must verify exact preprocessing, logit polarity and domain behavior before production |
| Deep model | **CF-384 only when justified** | Same detector family; higher compute; cannot be treated as independent juror |
| Custom coursework model | **ViT only**; conditional DINOv3-S/16 vs EVA02-S/14; DeiT-III-S/16 fallback | Latest November 13 arsenal audit supersedes earlier MobileNetV4 and DeiT-only plans |
| Historical OriginScope DINOv3 B1 | Research comparator, not automatically deployed | v8.5–v8.7.1 exposed DATA-002 evidence; cross-generator and acquisition-confound concerns |
| Model fusion | Disabled by default | Requires proper independent calibration, paired errors, domain/coverage studies |
| Tech | Next.js + TypeScript; FastAPI/Pydantic; PyTorch; ExifTool; official c2pa-python; relational persistence; worker queue | Preserves starter architecture; specific package versions pinned at integration |
| Storage | SHA-addressable originals in protected store; DB records and audited reference counts; optional S3-compatible backend | Never alter original bytes; later deletion still possible under explicit retention policy |
| Benchmarks | Source/parent/generator-aware; train/dev/calibration/locked/confirmation separate | Exact hashes are necessary, not enough for ancestry exclusion |
| Product environment | Docker Compose reproducible private demo, deployable cloud/VM later | Kaggle is for research, not persistent production serving |
| Appearance | Premium, restrained scientific instrument; responsive and accessible | No artificial certainty or decorative forensic imagery masquerading as evidence |

**Evidence that must actively influence design:** OriginScope v8.5 B0's resampled authentic FPR rose sharply relative to native; simple augmentation helped but degraded some held-family recall. In v8.7.1, a period aligned with ViT patch size appeared internally, but the 1,200-image DINOv3 panel had already appeared in v8.5; boundary handling affected reversals; no independent external confirmation; and four-view “phase” averaging covered only two patch residues. Therefore processing-stability diagnostics are **qualified model diagnostics**, never provenance certificates. DATA-002's authentic JPEG versus synthetic PNG acquisition confounding disqualifies it as a stand-alone external product-certification benchmark. All such numbers are historical exposed findings, not our future performance targets.

### 2.1 Historical scientific bridge — directly actionable lessons

The v8.5 development comparison (1,976 authentic / 1,624 synthetic) found the following **development-only**, not external, authentic FPR under a fixed resampling perturbation. The exact values are carried forward as historical audit outcomes, **not claims about CF-224 or the production application**:

| Historical trained DINOv3 head | Authentic FPR after resampling | Resampled synthetic recall | Engineering implication |
|---|---:|---:|---|
| B0 — unaugmented logistic head | **42.51%** | 97.54% | Do not trust native AUROC as a guarantee of benign-processing robustness |
| B1 — class-symmetric augmentation | **5.21%** | 95.14% | Simple mitigation may drastically reduce false alarms but must be tested externally |
| B2 — consistency regularization | **4.76%** | 93.10% | Small FPR gains need paired uncertainty and recall trade-off, not arbitrary winner labels |

Family-held exploratory evidence reported B0 latent-diffusion recall **53.38%** versus B1 **39.11%**; this shows why optimizing authentic FPR alone can worsen unseen-generator detection. The v8.7.1 patch-period result was architecture-associated but not uniquely causal, was based on a development-exposed 1,200-image phase panel and lacked independent external confirmation. **Action:** release model decisions require both transformed-authentic specificity and source-/generator-held sensitivity; the Bench Lab must surface conflicting error objectives, not one ranking.


### 2.2 Governance and change control

- Scope/architecture decisions go in `docs/DECISION_REGISTER.md` or a versioned ADR; source-derived changes identify the superseded decision and reason.
- All model/dataset assets require revision, SHA-256, license, provenance, intended role, exposure status, deployment approval, source lineage uncertainties.
- Any result claiming `external_independent` requires source-ancestry and exposure assessment with an explicit adjudicated status.
- All user-facing material is subject to a **claim-to-evidence linter**; if proof is missing, qualify or omit the statement.
- No single “PASS” flag may represent test passing, real inference, internal metric replication and independent scientific validation.

---

## 3. Personas, jobs-to-be-done and product tiers

### 3.1 Personas

| Persona | Core job | Most valuable capability | Important risk |
|---|---|---|---|
| Curious user / student | Understand why an image might be synthetic | Anonymous Quick Check with plain-language limitations | Misreading score as a truth probability |
| Journalist / OSINT investigator | Maintain traceable investigative notes on suspect images | Evidence roster, provenance claim history, comparisons and report | Private asset leakage via external search |
| Digital-forensics practitioner | Verify the exact file, methods, records and signer claims | Original hashes, finding provenance, verified tool revisions, report bundle | Mistaking product output for forensic certification |
| ML researcher | Evaluate detector failure domains | Source-aware Benchmark Lab and row-level predictions | Leakage and post-hoc model shopping |
| Supervisor / evaluator | Audit a working end-to-end student ML project | Model card, trained checkpoint, golden parity, reproducible experiment | “Pretrained API only” masquerading as custom model |
| System administrator | Run the product safely and economically | Quotas, queue health, metrics, retention, versioned deploys | GPU exhaustion, insecure uploads, data residency |

### 3.2 Release tiers (workflow levels, **not** subscription pricing)

**Quick Check (P0/P1):** no login for privacy-bounded one-off demo; file validation, original hash, CF-224 model, core file data, optional EXIF/C2PA status, limitations, qualified assessment. A report can optionally be downloaded under an ephemeral access token; no unlimited persistent anonymous data.

**Deep Inspection (P1/P2):** additional CF-384 and qualified team ViT when available; score/decision comparison, complete metadata taxonomy, C2PA asserted action/ingredient graph, controlled JPEG/resize sensitivity tests, file-structure observations, technical report. Expensive diagnostics are asynchronous and opt-in.

**Investigation Workspace (P2):** authenticated or clearly local single-user cases, notes, evidence grouping, read-only originals, analysis versions, side-by-side comparison, consistent exports, deletion/retention.

**Benchmark Lab (P2 parallel, release signature):** dataset registry, schema/rights QA, split/overlap checks, frozen comparison runs, metrics by independent unit, error explorer, performance benchmark, versioned reviewer ZIP.

**Advanced Lab (P3 only with validation):** near-duplicate relationship exploration, specialist manipulation masks, additional model families, contextual reverse-source search with consent, analyst-assisted report comparison, graph and structured plugin integrations.

---

## 4. Complete product information architecture

```text
/
├── /analyze                         upload, Quick Check / mode selection
├── /analyses/:analysisId            live real stage status; final overview
│   ├── /models                      detector evidence and limitations
│   ├── /provenance                  Content Credentials + signed assertions
│   ├── /metadata                    EXIF / IPTC / XMP / container facts
│   ├── /diagnostics                 processing stability and file observations
│   ├── /compare                     model, intervention and original views
│   └── /report                      preview/export of exact analysis revision
├── /evidence/:evidenceId            custody identity, eligible analyses
├── /cases                           private case list
│   └── /cases/:caseId               roster, timeline, notes and reports
├── /benchmarks                      dataset registry and benchmark projects
│   ├── /datasets/:datasetId         lineage, rights, labels, preflight
│   ├── /runs/:runId                 run config, progress, metrics, failures
│   ├── /runs/:runId/errors          false positives/negatives and strata
│   └── /runs/:runId/reproduce       manifests/receipts, permitted export
├── /models                          model registry and methods/model cards
├── /methodology                     scientific limitations, score semantics
├── /privacy                         retention, data transfer, deletion
└── /settings                        authentication, resource defaults, admin
```

**Navigation principle:** a first-time user reaches Quick Check in one primary action. Deep technical panels are progressively disclosed; users should never be forced to read scientific caveats before uploading, but warnings travel with results. On mobile, avoid multi-column dense tables; expose model and evidence channels as stacked tabs or cards with true keyboard/touch navigation.

### 4.1 Landing experience

A concise product statement (“Examine images through multiple kinds of evidence”), one obvious upload zone, supported formats, retention/privacy note, visible demo capabilities, no fabricated example scores. Show input upload progress from bytes sent rather than a fake percentage.

### 4.2 Analysis progress

Real job state, stage event stream, cancellable optional stages; model not loaded, awaiting worker, parser unsupported, incomplete C2PA, partial success and rate-limit states. Avoid fake spinner completion percentages. Preserve `trace_id` and human-readable error reference.

### 4.3 Evidence result overview

Main image, file SHA abbreviation/copy with complete accessible value; four independent panels: (i) custody; (ii) provenance; (iii) statistical detector; (iv) technical diagnostics. A prose summary explicitly distinguishes “observed,” “signed assertion,” “predicted,” and “not assessed.” Confidence display uses **named score and threshold**, not unsupported probability. Display method coverage and unsupported states.

### 4.4 Deep Inspection and compare

Sticky image preview and inspection controls, original-versus-derived overlay with labeled transform, cards for model disagreement, JPEG/resize sensitivity matrix, full EXIF/IPTC/XMP fields (personal GPS hidden), C2PA trust status, exportable raw finding JSON when authorized. Never call a saliency overlay a tampering mask.

### 4.5 Cases and provenance graph

Case workspace contains investigator notes separate from tool observations, chronological **OriginScope custody events** plus *claimed* external provenance actions on distinct tracks, evidence references, related assets only when relation is demonstrated (exact hash / explicit user link / signed ingredient / similar-image candidate), revision timeline, read/write permissions.

### 4.6 Benchmark Lab

Wizard: task definition → rights and manifest → identity/source/format audit → frozen models/protocol → stratified smoke → full evaluation → source/generator performance → error atlas → reproducible bundle. Missing ground-truth labels never becomes a binary ROC. For camera-only sets, show authentic FPR/specificity, not imaginary AUROC.

### 4.7 Report builder

Structured preview of all claims, method/version, evidence IDs and original hash. Report can be regenerated only as **new report version**; signed or hashed outputs never silently rewritten. Export PDF + machine-readable JSON + checksums manifest, with allowed findings only and without the original private image by default.

---

## 5. User journeys and complete stage-state specification

### Journey J01 — anonymous Quick Check

1. User selects one still image; client checks obvious format/size but server remains authority.
2. API streams to quarantine with byte cap, SHA-256; validates signature and bounded decoder; returns `evidence_id` and upload receipt.
3. User starts `mode=quick`; API creates `analysis_id` + durable `job_id` and snapshot of model/config and evidence hash.
4. Background workers process file facts, CF-224, metadata, C2PA independently where supported.
5. Each module emits **typed finding** or typed `ERROR/UNSUPPORTED/SKIPPED`; partial success remains visible.
6. A deterministic rules engine generates separate summaries with citation refs to findings; result shows status, coverage and limitations.
7. User may open Deep Inspection or export a signed-by-service *receipt* (not an authoritative truth certificate) while retention token remains valid.

### Journey J02 — Deep Inspection

Existing original reused by SHA, new analysis revision created; user opts into CF-384 or additional qualified model, optional controlled processing stress; queue isolation prevents heavy jobs delaying Quick Check; each transform becomes a derived artifact with exact code/config. The summary does not merge scores from different model families into one probability.

### Journey J03 — provenance conflict

Valid signed claim indicating use of generative software + low synthetic-model score: preserve both facts. Report: “Credential contains a signed assertion of [action], accepted under [trust policy]; the detector did not flag this image at its configured threshold.” No fabricated arbitration. Trust absent, invalid or unsupported remains distinct.

### Journey J04 — manipulation suspicion without localization proof

A full-image detector flags synthetic patterns; there is no mask-trained localization. UI shows “possible synthetic-origin signal” and **no** tampered-region overlay. Optional experimental localizer appears only with source-specific validation and false-positive disclaimer.

### Journey J05 — benchmark scientist

Register dataset with manifest+rights; preflight flags leakage and format-label association; use source-based splits; freeze protocol SHA; evaluate same image IDs across models; compute image/grouped CIs; inspect false positives and domain shift; export reviewer bundle.

### Journey J06 — partial failure and correction

EXIF succeeded, CF checkpoint failed to load: run status `PARTIAL` and model channel `ERROR`. Retry creates a new module attempt with an immutable event; after resolution new run revision is created or original run completed idempotently under a documented retry contract. Never silently replace a prior result with new weight versions.

### Journey J07 — deletion and privacy

Authenticated owner or bearer-token holder requests erase; service checks rights/holds and shared-content references, invalidates temporary links and derived artifacts, records deletion without retaining private metadata in verbose logs; performs secure or provider-supported logical deletion with clear backup timeframes.

### State machine and typed failure taxonomy

```text
Evidence: RECEIVING → VALIDATING → READY | REJECTED | QUARANTINED | DELETED
Analysis: CREATED → QUEUED → RUNNING → COMPLETED | PARTIAL | FAILED | CANCELLED
Module: NOT_RUN → QUEUED → RUNNING → COMPLETED | UNSUPPORTED | SKIPPED | ERROR | CANCELLED
Benchmark: DRAFT → PREFLIGHTING → PREFLIGHT_PASS | BLOCKED → FROZEN → RUNNING → COMPLETED | PARTIAL | FAILED → REVIEWED
Report: REQUESTED → GENERATING → READY | ERROR → SUPERSEDED | WITHDRAWN
```

Example reason codes: `UNSUPPORTED_CONTAINER`, `DECODE_LIMIT_EXCEEDED`, `INVALID_C2PA_BINDING`, `UNTRUSTED_SIGNER`, `C2PA_NOT_PRESENT`, `MODEL_NOT_CONFIGURED`, `MODEL_SCORE_POLARITY_UNVERIFIED`, `MODEL_UNAVAILABLE`, `CALIBRATION_NOT_AVAILABLE`, `EXTERNAL_ROLE_CONTAMINATED`, `BENCHMARK_LABELS_INCOMPATIBLE`, `CHECKSUM_MISMATCH`, `PRIVACY_AUTH_REQUIRED`. Stable structured errors; never expose stack traces or filesystem paths to the client.

---

## 6. Evidence ontology, claim types and evidentiary precedence

### 6.1 Distinguish six levels of assertion

1. **Verified byte identity:** SHA-256 of original bytes observed at ingest versus same stored bytes. Answers “same asset since intake,” not “original camera photo.”
2. **Direct structural observation:** decodable container, width/height, file metadata, JPEG markers, color profile, etc. Observation does not itself attribute origin.
3. **Signed provenance assertion:** C2PA manifest data cryptographically bound to a file, with signer/anchor/trust and assertion content separately reported. Signed statements can still be incomplete or misleading.
4. **Editable self-report:** EXIF/IPTC/XMP date, device, software or digital source type; user-editable and not sufficient to prove claims.
5. **Statistical model estimate:** model output, calibrated *decision policy* if available, training domain, false-positive rates under assessed sources; no universal posterior truth probability.
6. **Experimental forensic diagnostic:** signal changes under controlled JPEG/resizing/patch translation or specialized anomaly statistics; qualified and often confounded.

### 6.2 Required finding schema fields

`finding_id`, `analysis_id`, `evidence_id`, `channel`, `method_id`, `method_version`, `input_original_sha256`, `input_derivative_sha256?`, `observed_at`, `status`, `evidence_level`, `claim_type`, `summary`, `value` (typed), `units?`, `method_configuration_sha256`, `artifact_refs[]`, `support_scope`, `limitations[]`, `provenance_refs[]`, `errors[]`, `review_status`, `trace_id`. Values must never be fabricated for `NOT_RUN`, `ERROR` or `UNSUPPORTED`.

Claim types: `BYTE_INTEGRITY`, `FILE_STRUCTURAL`, `METADATA_DECLARED`, `PROVENANCE_PRESENCE`, `PROVENANCE_SIGNED_ASSERTION`, `SIGNER_TRUST`, `MODEL_ORIGIN_SIGNAL`, `PROCESSING_SENSITIVITY`, `HUMAN_NOTE`, `BENCHMARK_MEASUREMENT`.

### 6.3 C2PA representation (not one Boolean)

Represent **presence** (`ABSENT`, `PRESENT`, `UNKNOWN`); **binding/signature validation** (`VALID`, `INVALID`, `UNSUPPORTED`, `ERROR`, `NOT_APPLICABLE`); **trust** (`TRUSTED_UNDER_POLICY`, `UNTRUSTED`, `UNASSESSED`, `ERROR`); active manifest, signer, issuer, claimed action/ingredient graph and verification policy revision. No manifest ≠ fake; valid signature ≠ factual scene truth. Disable network-based manifest retrieval by default; a later opt-in allowlist may enable it under SSRF controls and retention disclosures.

### 6.4 Headline result: evidence-led, not vote-led

Show separate outcomes:

- **Custody:** `MATCHES_UPLOADED_BYTES` / `INTEGRITY_MISMATCH` / `NOT_VERIFIED`.
- **Provenance:** `SIGNED_CLAIM_TRUSTED`, `SIGNED_CLAIM_VALID_UNTRUSTED`, `INVALID`, `ABSENT`, `UNSUPPORTED`, `ERROR` (with separate binding/trust fields).
- **Model signal:** `SYNTHETIC_SIGNAL_AT_POLICY`, `NO_SYNTHETIC_SIGNAL_AT_POLICY`, `INDETERMINATE`, `MODEL_NOT_RUN`, `MODEL_ERROR`; only name classifier domain and policy threshold where validated.
- **Diagnostics:** individual observations and their level of scientific validity, not a global forgery label.

A plain-English summary can state the strongest qualified observations, contradictory findings and appropriate next steps. Its renderer must cite `finding_id`s and apply deterministic templates; generative language models are not required to produce report conclusions and must never hallucinate evidence.

### 6.5 Example safe assessment

“**The stored file matches the SHA-256 recorded at upload.** No supported Content Credentials were found. The CF-224 model produced an AI-origin signal above its declared threshold in this run; the threshold's operational error rate is not established for this camera/source. EXIF fields indicate editing software, but those fields are editable. **Image origin remains unverified.**”

---

## 7. Comprehensive forensic capability catalog and scientific gates

The inherited v2 capability matrix (`docs/forensic_platform_v2/FORENSIC_CAPABILITY_MATRIX.csv`) defines 32 categories. These gates make the categories implementable without pretending every technique is equally reliable.

| Capability / IDs | Implementation and evidence | Tier | Failure mode / claim boundary |
|---|---|---|---|
| Original SHA, rehash (F01/F02) | Stream SHA-256; finalize unchanged original; rehash verification | P0 | Same bytes, not historical authenticity |
| Signature/container/image facts (F03–F05) | Allowlisted JPEG/PNG/WebP parser, orientation, format, bit depth, frames, dimensions; bounded decode | P0 | Unsupported format not fake; reject risky multi-frame input |
| EXIF camera/software/timing (F06/F07) | ExifTool JSON with normalized categories + raw field export | P1 | Metadata easily modified |
| GPS/privacy (F08) | Redacted-by-default locations, explicit reveal to authorized owner | P1 | Privacy leak risk |
| IPTC digital source/AI descriptors (F09/F10) | IPTC/XMP structured assertions | P1/P2 | Author/publisher declarations not verification |
| XMP/extra container structure (F11) | Marker/chunk metadata, embedded thumbnails, orientation and ICC observations | P1 | Absence/presence not proof of origin |
| C2PA status (F12–F15) | Official Reader, binding, signature trust, active manifest and ingredients | P1/P2 | Valid provenance not guaranteed factual truth |
| CF-224 (F16) | Pinned release, official preprocess + golden output polarity | P1 | Out-of-domain errors; real operating threshold needed |
| CF-384 (F17) | Optional same-family high-resolution comparator | P2 | Correlated errors, higher latency |
| Team ViT (F18) | Own trained checkpoint, model card, source-held evaluation | P2 | Experimental until independently qualified |
| JPEG encoding observations (F19/F20) | Quantization tables/markers as observations; double-JPEG as research-only | P2/P3 | Recompression is normal and can erase traces |
| Blur/exposure/blockiness (F21) | Bounded quality metrics, input-quality caveats | P2 | Quality is not origin |
| JPEG/resize stability (F22/F23) | Deterministic transforms with exact source hash and decode/encode parameters; model score deltas | P2 | Instability is a model diagnostic, not an edit detector |
| Patch-grid phase (F24) | Experimental controls; hold out until causal/external verification | P3 | Prior v8.7.1 phase effect confounded by boundary and exposure |
| Exact duplicates (F25) | SHA-256 in authorized scope | P2 | Same bytes, not same underlying scene across edits |
| Near duplicates (F26) | pHash/embedding candidate search only in permitted case scope | P3 | Similarity is not proven shared ancestry |
| Copy-move anomalies (F27) | Specialist algorithms with real negatives, benchmark | P3 | Repeated texture produces false positives |
| Localization model (F28) | Dedicated segmentation method with mask IoU/F1/AUC and calibration | P3 | Whole-image CF score cannot produce a tamper mask |
| PRNU/camera attribution (F29) | Only with trusted same-camera reference images | Defer | No camera-origin proof without reference |
| Reverse-context search (F30) | Explicit consent and privacy warning | Defer | Public reverse search transmits assets |
| Watermark/issuer verification (F31) | Approved issuer integration and signatures | Defer | Missing watermark is neutral |
| Report receipt (F32) | PDF/JSON output hashes, version, evidence IDs | P1 | Establishes report bytes, not report truth |

**Additional proposed high-value features (distinct from 32 inherited methods):** (A) user-readable evidence lineage graph; (B) benchmark-powered model **coverage cards** showing source/codec limitations; (C) deterministic claim/evidence consistency checker; (D) conflicting-signal explorer; (E) offline reproducibility manifest and independent verification script; (F) dataset health matrix and source-aware error atlas; (G) performance/cost profiler; (H) researcher-defined transformation protocol library. They are software/UX innovations, not novel forensic proof methods.

### 7.1 Forensic modules must declare capabilities

Each analyzer implements a typed plugin protocol with `id/version`, `input_support`, `timeout/memory/CPU budget`, `evidence_level`, `known_limitations`, `method_config_hash`, `output_schema`, `test_fixture_set`, `status`, `required_licenses`. Optional analyzers cannot alter the model or original file. A report builder rejects an unavailable module's absence being described as a negative finding.

---
## 8. Model strategy, ML scientific contract and model lifecycle

### 8.1 Reference-first product, independently trained coursework model

**M0 — `commfor-224`:** production-candidate Quick Check. Resolve official repository code, `OwensLab/commfor-model-224` weight commit SHA, safetensors SHA, label mapping, one-logit orientation, reference resize/crop/normalization, input channel/orientation and inference precision. Verify at least one published/reference score or locally controlled golden score against the *same exact model+processor*, not a different PyTorch implementation. No raw sigmoid labeled “probability real/fake.”

**M0b — `commfor-384`:** optional higher-resolution operating configuration, benchmarked against CF-224 on **identical images and declared policies**. Do not invoke automatically if it does not supply meaningful incremental information per unit resource cost; no pseudo-independent fusion of two related checkpoints.

**M1 — `originscope-vit-v1`:** the team's own task-fine-tuned **Vision Transformer** checkpoint. November 13 shortlist: DINOv3-S/16 if licensed weights and rights permit; EVA02-S/14 as complementary pilot; DeiT-III-S/16 fallback if primary access/fitting fails. Maximum two planned fine-tune backbones; select after **source-aware bounded pilot**, not reputation. One production adapter supports the exported checkpoint. This is an original *team-trained artifact*, **not an original ViT architecture**.

**M2 — research comparison:** historical v8.3–v8.7.1 DINOv3 heads can be imported only with exact model/processor/head checkpoint hashes and exposure statements. These are not assumed valid independent validators or better than CF; don't substitute them for the student fine-tuning requirement.

### 8.2 Typed ModelAdapter (required before implementing model #2)

```python
@dataclass(frozen=True)
class ModelInfo:
    model_id: str
    weights_sha256: str
    source_commit: str
    license_id: str
    input_contract_version: str
    preprocess_sha256: str
    score_direction: Literal['higher_is_synthetic', 'higher_is_authentic']
    threshold_policy_id: str | None
    benchmark_coverage_revision: str | None

class ModelAdapter(Protocol):
    def describe(self) -> ModelInfo: ...
    def predict_batch(self, rasters: Sequence[CanonicalRaster],
                      context: InferenceContext) -> Sequence[ModelRawResult]: ...
```

`ModelRawResult` includes raw logit, transformed score with named direction, inference/processor versions, timestamp, deterministic transform ID, warnings, pre/postprocess/model latency, device and precision. A separate versioned `DecisionPolicy` maps valid scores to policy-supported/unsupported/indeterminate with **calibration provenance**. Runtime load failures return errors, never 0.5 or an invented benign label. Registries permit only **administrator-pinned, hash-verified weights**, never arbitrary model URLs in user requests.

### 8.3 Correct model comparison

- Predefine same eligible image identities and labels; each model uses its **authored** native preprocessing, not forcibly identical pixel tensors.
- Evaluate AUROC, standardized pAUC5, TPR at predeclared real-image FPR, authentic FPR, unknown-generator recall, source-held stratification, calibration applicability, and wall-clock/VRAM cost.
- Run same-image paired comparisons; no claim of independence for CF224 vs CF384.
- Model disagreement is an observation (“models differ”), not evidence that the image is definitely edited.
- If the student underperforms, show it as an experimental option with model card; keep CF as default. Never hide failed external generalization.
- No fusion unless training, calibration, and confirmatory evaluation of fusion are explicitly conducted. A future learned fusion requires an unseen combination evaluation and transparent failure analysis.

### 8.4 Data and training release gates

1. Build data asset ledger: licensed source, generator/parent/image IDs, acquisition method, format and rights; no blanket inference from repository license to embedded images.
2. Train/dev/real-only threshold-calibration/external-development/locked-comparative/final-confirmation are distinct roles.
3. Avoid cross-role exact/decoded/near duplicates, prompt-sibling leakage, scene/parent overlap, source groups, known upstream pretrained exposure; record **unknown** if not provable.
4. Match acquisition/codec/resize and class composition intentionally; report format-only and source-only probes. DATA-002 is **development-exposed and format-confounded**, not sole scientific validation.
5. In Kaggle, execute 100–500 image technical smoke → bounded 2k–5k pilot → scale only when rights/source gates pass. No speculative multi-architecture sweep.
6. Export own task head/checkpoint in safetensors, model card, training recipe, optimizer history, calibration policy, input preprocessor ID, golden inference cases, exact revision/hashes.
7. Never serve Kaggle notebook process as live API; import only checked model artifacts into standalone inference worker.

---

## 9. Multi-dimensional assessment engine — executable rules and trust boundaries

### 9.1 Design structure

```text
Independent tool observations
   ├─ SHA+container scanner: ground-truth byte/structure facts
   ├─ ExifTool: untrusted editable metadata
   ├─ C2PA Reader: signed assertions + validation/trust
   ├─ CF ModelAdapter: statistical origin signal + operating coverage
   └─ Diagnostics: processing/quality/sensitivity observations
                ↓
Typed FindingStore (append-only analysis revisions)
                ↓
Deterministic AssessmentPolicy vN (claims + finding citations)
                ↓
Evidence Synopsis + Contradiction Flags + Coverage + Warnings
                ↓
UI / PDF / JSON / Bench result provenance
```

**No cross-channel “total authenticity score.”** The optional product-level summary has `assessment_status=EVIDENCE_PRESENT|MIXED_EVIDENCE|INSUFFICIENT_EVIDENCE|ERROR` and a list of *scoped statements*, not `real_probability`. `MIXED_EVIDENCE` means channels disagree or have different scopes, **not that an algorithm determined an adversarial forgery**.

### 9.2 Explicit deterministic rules (examples)

| Condition | Output | Forbidden inference |
|---|---|---|
| SHA stored==ingest | “Original bytes preserved since upload” | “Original camera shot” |
| EXIF `Make=Nikon` | “Editable metadata declares Nikon” | “Taken by Nikon” |
| No C2PA manifest | “No supported credentials found” | “AI generated” |
| Signed binding valid, trust unknown | “Signed claim validates; signer not verified under our policy” | “Trusted origin” |
| Signed claim indicates generative action | “Credential asserts [action] by [signer]” | “Every pixel synthetic” |
| Model policy signals synthetic | “[model/version] flags synthetic patterns under [threshold]; coverage [known/unknown]” | “Proven fake” |
| Model no signal | “Model did not flag under tested policy” | “Proven real” |
| JPEG transform changes score | “Model decision changed under bounded processing” | “User manipulated image” |
| C2PA parser fails | “Credential inspection failed/unsupported” | “Manifest absent” |
| Evidence channels conflict | Show both and transparent contradiction note | Force weighted majority vote |

### 9.3 Method and coverage manifest

Policies are versioned signed-off JSON files specifying: which finding kinds are admissible to each summary sentence, allowed certainty verbs, required artifact links, model coverage minima, threshold provenance, support population, fallback text, contradictory conditions and report reproducibility IDs. **Coverage** is `ASSESSED`, `PARTIAL`, `UNSUPPORTED`, `FAILED`, `NOT_REQUESTED`, never a percentage unless denominator/task scope explicitly defined. A UI “evidence completeness” percentage would be misleading if unsupported channels count as negative.

### 9.4 Human review boundary

Case notes may contain human conclusions but are explicitly `HUMAN_NOTE`; they never impersonate a validated model or cryptographic result. Report distinguishes analyst interpretations from automatic evidence. A future large-language-model narrative assistant, if ever used, receives only authorized already-typed findings, must cite them, and is disallowed from generating new scientific or legal conclusions; deterministic template rendering remains canonical.

---

## 10. Proposed final architecture and deployment topology

```mermaid
flowchart TB
    Browser[Next.js / React investigation UI] --> API[FastAPI v1 typed API]
    API --> Auth[Session / anonymous scoped bearer token + rate limits]
    API --> DB[(Relational DB / migrations)]
    API --> Store[(Private content-addressed originals + derived objects)]
    API --> Queue[(Redis / RQ durable jobs)]
    Queue --> Intake[CPU ingest / decode / security worker]
    Queue --> Forensic[CPU ExifTool + C2PA workers]
    Queue --> ML[Persistent warm CF-224 GPU/CPU model worker]
    Queue --> Deep[Optional deep/benchmark worker pool]
    Intake --> Registry[Versioned findings + artifact receipts]
    Forensic --> Registry
    ML --> Registry
    Deep --> Registry
    Registry --> DB
    API --> Report[Sandboxed HTML/PDF renderer + JSON manifest]
    Report --> Store
    Bench[Benchmark Lab orchestration] --> Queue
    Bench --> Registry
    Kaggle[Kaggle research / team-trained ViT] --> Gate[Model artifact QA / registry approval]
    Gate --> ML
```

### 10.1 Monorepo design

```text
originscope/
├── apps/web/                         Next.js App Router; UI states, components, accessibility
├── services/api/                     FastAPI; auth, uploads, analyses, cases, reports, benchmarks
│   ├── app/api/v1/                   routers, request validation, typed responses
│   ├── app/domain/                   evidence, findings, assessments, state machines
│   ├── app/storage/                  private object adapters, refcount/retention
│   ├── app/database/                 SQLAlchemy models, migrations, transactions
│   └── tests/                        pytest unit/integration/security
├── services/worker/                  RQ consumers and idempotent stage tasks
│   ├── intake/                       safe decoding + original byte receipts
│   ├── forensics/                    exiftool, c2pa, container analyzers
│   ├── inference/                    adapter registry, official CF224, CF384
│   ├── diagnostics/                  processing transforms, metric stores
│   ├── benchmarks/                   manifests, splits, evaluators, statistics
│   └── reporting/                    sandboxed HTML→PDF + hash ledger
├── packages/contracts/               generated OpenAPI TypeScript client, JSON schemas
├── packages/ui/                      optional shared design tokens/components
├── ml/                               Kaggle-only training and export recipes; registry manifests
├── tests/fixtures/                   lawful synthetic/consented fixtures, golden scores
├── tests/e2e/                        Playwright real API browser paths
├── docs/                             product plan, ADRs, safety, benchmark, model cards
├── infra/                             Docker Compose, health probes, env examples
├── .github/workflows/                 CI tests, image/secret scans, lockfiles
├── compose.yaml
└── README.md
```

**Evolution rule:** Do not wholesale rewrite the existing starter. Preserve its behavior and tests while migrating into this structure incrementally; keep compatibility for `/v1/evidence` until the typed client migrates. Start with the simpler monorepo layout already present, add modules as milestones warrant. Avoid premature microservices; worker process separation is enough for a semester release.

### 10.2 Runtime responsibilities

**Web:** Server Components for mostly static content, client components only for upload and interactive inspection; lazy-loaded expensive charts/visualizations; mobile-responsive, accessible. No secret model calls in browser. No caching of sensitive bytes in a public CDN.

**API:** Authentication/scoped anonymous capability, upload streaming and quotas, API schema, DB transactions, model registry, durable orchestration, authorized resource access, SSE or bounded polling for progress; never perform heavy model inference inline in an async web worker.

**CPU workers:** decode, metadata, C2PA, sanitization, thumbnail creation, report generation; low-privilege sandbox, network disabled for untrusted assets, memory/CPU/time limits.

**ML workers:** one verified model load per process/device; `torch.inference_mode`, eval mode, deterministic processor; bound GPU memory and queue; compute batches only when beneficial. Independent worker pools/priority queues for Quick and Deep.

**DB:** SQLite + transactions and migrations for simple local private demo if chosen, PostgreSQL for concurrent/public production. Redis is a queue/cache, not the canonical forensic record. Never treat Redis job status as source of truth after crash.

**Object store:** local protected volume for single node, S3-compatible storage in hosted mode; separate quarantine/originals/derived/reports; byte checksum verification. Original file paths must not be public or formed directly from user input.

### 10.3 Host options with gates

- **Developer:** Compose on local/VM with local private volume; only loopback ports for default. GPU container optional.
- **Faculty demo:** single controlled machine/VM with persistent storage, warm CPU/GPU model and stable preloaded weight files; network isolated when possible.
- **Public beta:** HTTPS/auth/quota/abuse controls, PostgreSQL, supported object backend, backups/deletion policy, dedicated inference worker and monitoring; deployment gated on licenses and rights.

Hosting location, budget and GPU have **not** been selected. Do not design the entire stack around assumed cloud credits or an unmeasured T4 latency. No automatic public deployment.

---

## 11. Relational entities, artifact identities and storage invariants

### 11.1 Essential tables

| Table | Required fields / constraints | Notes |
|---|---|---|
| `Tenant/User/AccessGrant` | owner/tenant, role, hashed ephemeral grant, expiry | Support private-demo single-user mode first; enforce authorization on all reads |
| `EvidenceFile` | UUID, owner, original_name (sanitized display), SHA-256, size, detected MIME, byte/orientation facts, storage key, submitted_at, custody status | Unique *logical* evidence ID even if content deduplicated |
| `StoredObject` | object digest, byte length, path, ref_count, storage class, etag, encryption state | Transactionally manage reference count and cleanup |
| `RasterDerivative` | parent evidence/hash, image transform canonical JSON hash, decoder rev, output digest, width/height, created_at | Original never overwritten |
| `AnalysisRun` | UUID, evidence_id, mode, config frozen hash, status, requester, start/end, model selection snapshot | Reanalysis is a new run/revision |
| `StageExecution` | analysis_id, stage_id, attempt, status, failure code, time, worker, idempotency | Replayable and partial without pretending completion |
| `ForensicFinding` | finding_id, source stage, kind, evidence level, typed JSON and schema revision, claim ref IDs, limitations | Preserve both success and unsupported/error |
| `ModelVersion` | model_id, weights SHA, pretrained revision, processor SHA, license, score direction, approved runtime | No missing hashes in real inference |
| `ModelRun` | analysis/run, model version, raw score, threshold policy, decision, warnings, latency, device | No free-floating score divorced from model |
| `ProvenanceRecord` | active manifest label, binding status, signer, trust policy, validation errors, assertions | Keep separate from EXIF and ML |
| `Case`, `CaseEvidence`, `CaseNote` | owner, roster, permissions, analyst notes and references | Never treat a note as automated finding |
| `Report` | version, analysis snapshot SHA, PDF/JSON digest, author, generated_at, status | Detached hash receipt after final bytes |
| `BenchmarkDataset`, `BenchmarkRun`, `BenchmarkPrediction` | manifest SHA, data role/lineage, label/task, model/policy versions, image IDs, raw predictions | No raw private images in public exports |
| `AuditEvent` | timestamp, actor/action, object ID, correlation ID, event digest, previous digest optional | Append-only application trace; not tamper-proof in compromised DB |

### 11.2 Storage and privacy invariants

1. SHA-256 computed **while streaming original bytes** before decoding or orientation changes.
2. Object store writes use random temporary names, fsync, atomic rename (single filesystem), metadata transaction and reconciliation for crash after rename/before DB commit.
3. Duplicate hash objects may be shared **only when tenant authorization and storage policy permit**; requesters never learn that another tenant uploaded same hash.
4. Derived assets have parent digest, exact transform and tool revision; preview thumbnails strip metadata and are separately labeled. Serve previews with authorization, nosniff headers and strict content security.
5. Full originals are never exposed as directly traversable static URLs. Signed/bearer URLs expire, respect case permissions and support revocation.
6. File deletion removes that user's grants and derived references; physical object is purged when refcount reaches zero and no legitimate hold exists. Include backup lifecycle caveat. A “delete” must never silently leave an unrestricted public thumbnail.
7. Report exports may contain personal EXIF/GPS and source images: default redact GPS and optionally omit image thumbnails; user consent for full content export.
8. Sensitive user images never appear in application logs, crash reports, traces, testing fixtures, external analytics, or arbitrary LLM prompts by default.
9. Hashes establish identity and consistency of recorded bytes, not prior chain of custody; preserve scope and clock/time assumptions.

---

## 12. Versioned API contract and error semantics

**Root:** `/v1`; OpenAPI generated from Pydantic models; TypeScript clients auto-generated from the live schema (no independently maintained hand-written drifting DTOs). Every mutation accepts/returns `request_id` / idempotency key when appropriate. Use consistent `application/problem+json` or a documented structured error wrapper with status, `code`, `message`, `trace_id`, `details` (safe), `retryable`.

| Endpoint | Request/response essentials | Access / status |
|---|---|---|
| `POST /v1/evidence` | multipart file; → `evidence_id`, byte hash, detected format, original facts | Scoped anonymous or authenticated; 201/4xx |
| `GET /v1/evidence/{id}` | original facts, eligibility, analysis refs | Authorized |
| `GET /v1/evidence/{id}/preview` | sanitized derived image with protected access | Authorized |
| `GET /v1/evidence/{id}/content` | original bytes for owner; may be disabled in public mode | Authorized and logged |
| `DELETE /v1/evidence/{id}` | tombstone/deletion job and receipt | Owner; idempotent |
| `POST /v1/analyses` | `{evidence_id,mode,model_ids?,diagnostics?,config?}` → `analysis_id,job_id` | 202; mode validation, quotas |
| `GET /v1/analyses/{id}` | module statuses, typed findings, assessment summary, links | Authorized |
| `GET /v1/analyses/{id}/events` | bounded SSE or safe polling, last event ID and server status | Authorized |
| `POST /v1/analyses/{id}/retry` | retry only eligible failed stages; same pinned version or new revision documented | Authorized; idempotent |
| `POST /v1/analyses/{id}/cancel` | best-effort cancel; truthful partial retention | Authorized |
| `GET /v1/models` / `/v1/models/{id}` | availability, actual license, source, revision, processor, coverage | Public non-secret metadata |
| `POST/GET/PATCH /v1/cases` | create/list/update private cases | Auth / private demo only |
| `POST /v1/cases/{id}/evidence` | link authorized evidence and optional analyst note | Auth |
| `POST /v1/reports` | frozen selection of cases/analyses, redaction preferences → report job | 202 |
| `GET /v1/reports/{id}` / `/download` | report manifest, PDF, JSON + hash | Authorized |
| `POST /v1/benchmarks/datasets` | manifest import and declared task/rights | Research role |
| `POST /v1/benchmarks/datasets/{id}/preflight` | async QA results | Research role |
| `POST /v1/benchmarks/runs` | frozen run spec, model and subset | Research role |
| `GET /v1/benchmarks/runs/{id}` | metrics, CI, provenance and status | Authorized |
| `GET /health/live`, `/health/ready` | process liveness / DB/queue/weights readiness, no secrets | Operational |

### 12.1 Analysis response contract (illustrative, **not a real prediction**)

```json
{
  "analysis_id": "uuid", "evidence_id": "uuid", "status": "PARTIAL",
  "original_sha256": "64 lowercase hex chars", "config_sha256": "64 lowercase hex chars",
  "stages": [
    {"name": "file_integrity", "status": "COMPLETED", "finding_ids": ["f1"]},
    {"name": "c2pa", "status": "COMPLETED", "finding_ids": ["f2"]},
    {"name": "cf224", "status": "ERROR", "reason_code": "MODEL_UNAVAILABLE"}
  ],
  "findings": [
    {"finding_id":"f1","claim_type":"BYTE_INTEGRITY","summary":"Stored bytes match the ingested digest","source_method":"sha256"},
    {"finding_id":"f2","claim_type":"PROVENANCE_PRESENCE","value":{"manifest_presence":"ABSENT"},"summary":"No supported Content Credentials manifest found","source_method":"c2pa_reader"}
  ],
  "assessment": {"status":"INSUFFICIENT_EVIDENCE", "claim_refs":["f1"],"warnings":["The model stage was not completed"]}
}
```

**Strict contract rule:** no `prediction` field on failed model stages; no `probability_fake` unless a separately validated calibrated-probability product has been explicitly approved and named. All high-level statements reference findings.

---

## 13. Worker pipeline: exact implementation and fault isolation

1. **Ingress / quarantine:** authenticate or generate scoped token; incrementally enforce file byte limit, stream SHA, write private staging temp, quota check; delete rejected temp and report typed error.
2. **Container validation:** inspect JPEG/PNG/WebP signatures, MIME consistency, dimensions, bit depth, animation/frame policy and unsupported ancillary chunks; enforce parser time/RAM/pixel/dimension caps and treat decompression warnings as errors.
3. **Finalize original:** atomic protected storage by digest; transactional `EvidenceFile` receipt and custody event; reconcile orphan temp/object on restart.
4. **Derivative preparation:** deterministic orientation policy, ICC/color handling, RGB canonicalization for model *without modifying original*; store exact transform/decoder ID, restrict preview to sanitized raster.
5. **Metadata:** ExifTool subprocess in isolated unprivileged worker, no shell interpolation, timeout, output size cap; decode to typed fields, preserve sanitized raw JSON for authorized technical use.
6. **C2PA:** official `c2pa-python.Reader`, trust list version/anchors; distinguish no manifest vs invalid vs parser error; do not fetch remote resources by default; store active manifest/assertions and error conditions with safe rendering.
7. **CF inference:** load once at worker startup; verify pinned weight and processor digests; use official score mapping; persist raw result, device, timing, model/version and threshold interpretation where policy valid.
8. **Derived diagnostics:** quality metrics fast; JPEG/resize stress only on request; record intervention semantics and per-image/model delta, never as direct tamper proof.
9. **Synthesis:** map strictly allowed finding types to statements; contradictions/warnings and coverage; verify each claim's evidence ID resolves.
10. **Persistence:** atomic stage outcome with retry count, artifacts, trace IDs and final job state; `PARTIAL` if meaningful findings remain and a module failed.
11. **Reporting:** render sanitized HTML with no remote fetch; PDF with bounded CPU/RAM; include schema/model/trust-policy versions, dataset applicability, original+report hashes and limitations; version immutable report.
12. **Cleanup:** delete temporary objects, release GPU buffers, enforce TTL/retention; log safe audit metadata only.

### 13.1 Execution contracts

- **At-least-once queue:** workers can restart/retry; stage tasks must be idempotent. For each stage use `(analysis_id,stage_id,method_revision,config_sha256)` unique semantic job key; a repeated delivery must not duplicate findings or overwrite different historical ones.
- **Atomic state and outbox:** persist run intent in DB transaction, ensure queue dispatch recoverable (transactional outbox or documented equivalent). Reconcile jobs after worker death. Redis state not a substitute for DB record.
- **Bounded retries:** transient network/worker errors only; malformed file, unsupported model, invalid policy are terminal. Exponential backoff with caps; dead-letter records; no infinite GPU retries.
- **Separation of failure domains:** C2PA parse failure cannot erase model result; model failure cannot manufacture an authentic verdict; PDF failure cannot delete completed analysis.
- **Cancellation:** checked between stages/batches; may be best effort; state reflects real completion and disk/GPU cleanup.
- **Worker fairness:** Quick Check priority (with starvation guards) over Deep/Bench; semaphore per model/device; backpressure and 429/503 with Retry-After when full.

---

## 14. Benchmark Lab scientific and statistical specification

### 14.1 Benchmark tasks (not interchangeable)

- `FULL_SYNTHETIC_ORIGIN_BINARY`: fully generated vs authentic; labels and acceptance defined. Metrics AUROC, low-FPR pAUC, authentic FPR, synthetic recall, coverage, calibration applicability.
- `MANIPULATION_LOCALIZATION`: spatially edited genuine images; requires GT masks and separate mask metrics; may include binary detection but not collapse into generation task.
- `PROVENANCE_VALIDATION`: C2PA presence/binding/trust/claim correctness on crafted or rights-cleared signed assets; report validation/failure categories, not AI AUROC.
- `IMAGE_STABILITY`: repeated transformed views; group by original asset, compare score/decision changes, not independent samples.
- `DEPLOYMENT_PERFORMANCE`: measured CPU/GPU/p95, throughput/memory/cost on declared configuration; no pseudo accuracy inference.

### 14.2 Dataset registry must store

`dataset_id`, revision, official source URL, acquisition timestamp, license terms, curator, task, format, bytes+count, image_sha256, optional decoded_hash, parent/scene/camera/generator/prompt IDs, source country/site only if permitted, original codec/quality, transformations, valid labels+provenance, split_role, role_exposure, privacy restrictions, known overlaps, immutable selection manifest hash, allowed export class.

### 14.3 Preflight is a hard gate

- **Manifest:** count images vs parent IDs, missing bytes, corrupt decodes, duplicate paths/hashes, inconsistent labels and tasks, one-class subsets, class direction.
- **Class shortcuts:** label × original file format, acquisition channel, dimensions, JPEG history, resampling distribution; baseline nuisance-only predictor on train-side only.
- **Duplicates and ancestry:** exact payload/decoded hash, pHash candidates, high-similarity feature candidates with manual adjudication when needed, same scene/prompt families and upstream pretrained exposure. Similarity alarms indicate *review*, not automatic identical ancestry.
- **Roles:** train, model-selection dev, calibration, external dev exposed, locked comparative, final confirmation; route leaks/role contamination to `BLOCKED`, do not demote silently.
- **Rights:** source license and image rights before hosting, re-exporting or report thumbs; blocked if access/redistribution unknown.
- **Sampling:** stratify source/generator and camera origin, record seed and exact selected IDs; never “first N files” as representative.

### 14.4 Metrics, inference and statistical tests

Let `y=0` authentic and `y=1` fully synthetic under a declared label convention; record this explicitly per dataset and model adapter. For threshold `t`:

\[
\mathrm{FPR}_{auth}(t)= \frac{\#\{i:y_i=0,\ s_i \ge t\}}{\#\{i:y_i=0\}},\qquad
\mathrm{TPR}_{synt}(t)= \frac{\#\{i:y_i=1,\ s_i \ge t\}}{\#\{i:y_i=1\}}.
\]

Metrics to export: **unique image and independent source counts**, raw AUROC, scikit standardized pAUC `max_fpr=0.05` with convention/implementation ID, confusion/threshold, authentic FPR with Wilson or source-cluster bootstrap CI, synthetic recall and per-generator family strata, macro/source-weighted metrics, worst-supported group, paired McNemar/bootstrapped differences, calibration metrics only if probabilities genuinely calibrated, abstention coverage/risk, operational p95 and costs.

**Threshold selection:** frozen on allowed real-only calibration or declared train-side calibration, never test. A policy targeting 5% false positive on calibration does **not** guarantee 5% elsewhere. Report observed external FPR and interval. When `n` is small, interval precision/`INSUFFICIENT_N` matters more than a tiny point estimate. Calibrating a four-view mean requires its own permitted train/calibration population; reusing single-view threshold and claiming the same FPR is invalid.

**Repeated measures:** image/parent/source is the bootstrap unit, not each offset or augmentation. For nonpaired differences, group bootstrap justified by source. Multiple searched periods and modalities need adjusted inference; exploratory frequency scans cannot become confirmatory p-values after the fact. “Not significant” does not prove equivalence; predeclare meaningful non-inferiority/equivalence margins.

### 14.5 Model selection/release and corpus integrity

- Compare all models on the same eligible original image IDs, binary definitions and permitted benchmark role.
- Keep each native preprocessing and model-specific label direction; use correct thresholds with training provenance.
- A model deemed “winner” must have better or acceptable source-held authentic FPR, held-generator recall, uncertainty, and resource cost under a **predeclared composite decision policy**; avoid ranking on AUROC only.
- Lock model hashes, processor hashes, benchmark manifests, inference method and threshold before held evaluation. Store immutable run spec checksum.
- Reviewer export: row-level predictions only if sharing permitted, source and strata metrics, selected IDs/hashes, run spec, code revision, environment, statistics script, artifactual checksums and explicit incomplete/blocked status. No prohibited raw images.
- With only real-camera images, **do not compute binary AUROC or synthetic recall**; show real-only specificity and limitations.

### 14.6 Benchmark Lab core MVP acceptance

One known licensed dataset/manifest or eligible set; preflight UI shows data quality/format-label association and overlap status; real inference for **at least two frozen model configurations** where compatible (CF224 vs CF384 may be framed explicitly as same-family configurations); correct paired metrics with image-level CIs; one false-positive/error explorer; independent recomputation test from saved rows; zipped registry/evidence (source images excluded unless rights permit). External confirmation claims remain blocked if only DATA-002 or repeatedly consulted sources are available.

---

## 15. Performance, scalability, and operational efficiency

**No present SLO is an observed fact.** The following are initial *proposal gates*, to be adjusted after profiling real CF-224 on deployment hardware.

| Path | Proposed measurable target / decision gate | What must be included |
|---|---|---|
| Upload | Stream 20 MiB max initially; 30 MP max; stricter per-dimension and timeout guard; `p95` validation/hash target ≤0.5 s on controlled local hardware for ≤10 MiB after download | Bytes, checksum, validation & storage; network separately |
| Quick warm GPU | Investigate `p95 ≤2 s` per CF224 inference incl. preprocess, batch 1; only claim if measured | Decode, model input transform, forward, score conversion |
| Quick warm CPU | Benchmark and set a hardware-specific SLO; do not promise GPU timings on CPU | Model preload, threads, memory, throttle |
| ExifTool + C2PA | Tentative combined `p95 ≤2 s` local supported simple assets, no uncontrolled remote trust traffic | Parser launch/warm strategy, C2PA/trust list, typed status |
| Deep Inspection | Queued/staged with truthful partial progress; user opt-in and budget per image | CF384/other models + transforms; cancellation |
| PDF report | Tentative warm `p95 ≤5 s` for modest report; rollback if complex | HTML compile, images, renderer, SHA, storage |
| Capacity | Load test 1/5/20/50 clients; quotas/queue depth/rejections, no OOM | CPU/GPU utiliz., p50/95/99, errors, 429 |
| Cold start | Separate checkpoint download, load, first forward from warmed steady-state | artifact sizes and startup readiness |
| Cost | Record per-1k Quick/Deep job costs from actual hosting, inference, idle utilization and storage | **No invented provider price figures** |

### 15.1 High-performance implementation ladder

1. Benchmark correct reference PyTorch path first: same model hash, processor, score direction and golden outputs.
2. Keep model resident in a long-lived worker, request queue and bounded batch; avoid one process per user upload.
3. Bounded decoding and resize; reuse validated canonical raster only for processors whose input contract is equivalent; do not force every model to share a scientifically different preprocessing path.
4. Separate CPU forensics and GPU inference so ExifTool/C2PA/PDF cannot starve model worker.
5. Measure CPU threading, pinned memory, batch=1/2/4/8 and async concurrency on actual target; batch adapt only after benefit.
6. Use `torch.inference_mode`, `eval()`, GPU FP16/BF16 where verified, then optional ONNX Runtime; quantize only after full score-decision and low-FPR parity.
7. Cache computations by original digest + **decoder/processor/weight/threshold/config** revisions; never cache across owner boundaries without safe access design. Time-stamp trust-list validity in C2PA cache: a signer trust change may require revalidation.
8. Limit active GPU models: CF224 stays loaded, CF384 can be warm on demand or staged; measure memory footprints, never allocate GPUs solely because notebook environment had T4 x2.
9. Keep expensive diagnostics out of synchronous API requests. Apply per-module timeout, processing budget and queue fairness.
10. Add OpenTelemetry-compatible traces, structured metrics, safe audit logs and source-level reproducibility receipts before public rollout.

### 15.2 Profile scenarios and bottlenecks

Fixtures: common JPEG 1–10 MB, PNG 10–20 MB, WebP, EXIF-rich C2PA-signed image, malicious chunk content, near-limit 30 MP image, duplicate, 10+ concurrent anonymous users, repeated deep jobs, worker crash mid-analysis, slow storage, temporary GPU OOM. Profile steady-state with 100–300 licensed/consented files (not synthetic files invented to represent all cameras). Record hardware and model revision for each result.

### 15.3 Performance guardrails

- Optimization must pass identical-golden raw score tolerance, threshold/decision parity and source-aware low-FPR non-regression. A faster model that creates extra authentic false accusations at target policy is not automatically an upgrade.
- Never compare `model(tensor)` latency against end-to-end upload+analysis latency; report breakdown.
- Avoid giant GPU tensor caches and repeated transformations when diagnostics are not requested; save only needed artifacts.
- Use admission control if bounded resource capacity is exceeded; return retry policy rather than crashing or silently degrading to fabricated lightweight model output.

---
## 16. Security, privacy, evidence custody and threat modeling

### 16.1 Threat model boundaries

**Assets:** private original images, embedded EXIF/GPS, signed C2PA statements, model weights, analysis results, report PDFs, cases/notes, dataset manifests, account/session tokens, worker/GPU resources. **Adversaries:** malicious anonymous uploader, cross-tenant reader, parser exploit author, oversized-file resource attacker, malicious model/checkpoint source, malicious dataset manifest, report HTML/XSS injector, compromised worker or API token. No claim of court-grade evidence preservation from an ordinary web-app audit log.

| Threat | Required mitigation | Test proof obligation |
|---|---|---|
| Spoofed image/MIME/polyglot | Signature + correct decoder + strict JPEG/PNG/WebP allowlist; extension advisory only | `.jpg` with script/ZIP, mislabeled bytes, truncated and malformed files |
| Decompression bomb / metadata bomb | Input byte/pixel/dimension/chunk caps; treat Pillow bomb warning as error; parser process CPU/memory/time limits | Huge declared pixels, crafted PNG texts, animated WebP; no worker OOM |
| Parser RCE | Unprivileged isolated EXIF/C2PA/decode processes, up-to-date native deps, no shell, `shell=False`, read-only originals, minimal FS, seccomp if supported | Malformed metadata, filename injection, tool timeout and crash |
| Remote manifest SSRF | C2PA external fetch disabled; later only explicit opt-in with domain/IP allowlist, DNS rebinding/redirect checks and network-bound worker | C2PA URI to loopback, metadata IP, redirect, IPv6 |
| Cross-user access / IDOR | Tenant/owner authorization on *every* original, preview, case, report, job and model result endpoint | Two-owner cross-ID read/write, guessable ID attack, deleted-link access |
| Anonymous abuse | Upload/query rate limits, expiring signed/scoped tokens, per-IP/session quotas, queue capacity and cost caps | Burst, repeated deep jobs, large dataset uploads |
| Secret exposure | Secret manager/env config, never in frontend or logs; no unrestricted in-production HF token downloads | Secret and trace scans, malicious log payloads |
| Persistent XSS via EXIF/C2PA | HTML escaping, safe rendering, no raw `innerHTML` from metadata, CSP, zero HTML input in report renderer | XMP with HTML/JS, Unicode bidi, long fields |
| Unsafe preview or active content | Decode/re-encode rasterized preview, nosniff/attachment headers, sandboxed original download | Active SVG/polyglot and cross-origin content |
| Malicious model artifact | Admin-approved revision and safetensors+digest, code execution restricted; never unpickle user model | Tampered digest, unknown repo URI, pickle upload |
| Unauthorized dataset usage | Rights registry, manifest-only by default, export gating and access logs | Restricted raw images excluded from reviewer ZIP |
| Data exfiltration | No third-party raw-image analytics, arbitrary webhook/URL fetch or LLM upload; optional consent-led transfer only | Egress checks and request logs |
| File retention failures | TTL cleanup, refcounts, deletion receipts, documented backup lag; secure logical deletion | Duplicate owner delete, orphan object recovery, report/thumbnail invalidation |
| Log/report leakage | Redact GPS, user filenames and sensitive EXIF; scrub secrets from traces; explicit full-data export choice | Snapshot tests on logs and PDF with private fixture |
| Broken job consistency | DB state authoritative, idempotent tasks, transactions/outbox, recovery reconciler | SIGKILL worker, duplicate delivery, cancelled job, stale queue |

Baseline: OWASP File Upload Cheat Sheet, official Pillow security notes, current C2PA trust semantics and official package docs. This is **security engineering guidance**, not a formal third-party security certification.

### 16.2 Privacy and retention policy (design defaults, requires deployment approval)

- Anonymous Quick Check stores only for a bounded, configurable TTL (propose 24 hours *as a starting choice*, not a previously promised rule); short-lived read token scoped to one evidence/session; obvious delete action.
- Persistent cases require authenticated/private-demo owner access. Content is private by default; never publicly indexed.
- EXIF location data withheld from initial UI and ordinary report exports; explicit analyst reveal recorded as action.
- Raw image never sent to external image search or cloud AI inference without explicit user-authorized transfer and visible provider details.
- Reports include generated at timestamp, evidence and model hashes, disclosure of method limits and retention policy; note uploading data does not grant automated factual truth determination.
- For hosted public deployment, privacy notice, regional hosting/data transfer obligations and image retention rules require appropriate legal and security review; do not assert jurisdiction-specific legal compliance without review.

### 16.3 Chain-of-custody wording

Use “**application evidence-handling log and cryptographic byte receipt**” rather than “forensically certified chain of custody.” Record server receipt timestamp, SHA-256, actor/session, processing start/end, derived file digests, parser/model revisions, who accessed/downloaded exported evidence. Optional hash chaining supports accidental tamper detection, **not** proof against a privileged malicious administrator or altered system time.

---

## 17. Accessibility, visual design system and data visualization quality

### 17.1 Art direction

A calm premium forensic instrument—not a cyberpunk “fake detector.” Default dark graphite/ink with disciplined indigo/cyan accent and semantically grounded warning colors; provide good light mode if time allows. Typography legible at small technical sizes (variable sans + optional mono for IDs), generous whitespace, subtle dividers, clear hierarchy, restrained animation, and export-friendly print stylesheet. The system must feel trustworthy without using “digital evidence” visual theater as proof.

**Proposed tokens (subject to WCAG contrast audit):** background `#0B111A`, surface `#131D29`, elevated `#1A2836`, primary text `#EEF2F5`, muted `#B0C0CE`, accent `#69BBD2`, accent indigo `#889BEE`; success/warning/danger only for *states* and accessible with text/icons. Do not rely solely on hue. Spacing 4px base scale; 8/12/16/24/32/48px; radii 8–16; focus visible; skeleton only where real loading exists.

### 17.2 Component inventory

`AppShell`, `PrimaryNav`, `UploadDropzone`, `FileIntakeReceipt`, `AnalysisStageTimeline`, `EvidenceChannelCard`, `FindingDetailDrawer`, `ModelScorePanel`, `OperatingPolicyTooltip`, `EvidenceGraph`, `C2PAManifestTree`, `MetadataExplorer`, `TechnicalFactsTable`, `ImageCompareViewport`, `ProcessingStabilityPlot`, `ContradictionBanner`, `EvidenceSourceChip`, `ModelCoverageCard`, `CaseTimeline`, `BenchmarkPreflightGrid`, `MetricWithCI`, `ErrorAtlas`, `ExportPreview`, `PermissionDialog`, `ErrorBoundary`, `RetryPanel`, `EmptyState`.

Every component supports disabled/blocked, real loading, success, partial, error, no-permission, no-data, mobile and keyboard states. Graph and chart interactions must have accessible text/table alternatives. Large image viewport should lazily load safely downsampled preview; no exposure of private original from CDN.

### 17.3 Design constraints and E2E acceptance

- Target WCAG 2.2 AA basics: keyboard navigation, logical focus, contrast, accessible naming, reduced-motion option, touch target sizes and screen-reader status announcements.
- Use responsive layouts (360, 390, 768, 1024, 1440 desktop) checked for overflow, dense metadata lists and long hashes.
- Never use red/green certainty iconography for origin verdicts; reserve red for **operational/security failure** or clearly established cryptographic invalidity, not “AI fake.”
- Draw actual latency/progress from job events; do not invent 95% “Analyzing…” animations.
- Every chart label contains model, population/transform and denominator. User can open source metric table/CSV; percentages preserve sample sizes and CI.
- Tests include Playwright and accessibility audit, screenshot review; no claim of premium quality on source code alone.

---

## 18. Documentation and report output standard

### 18.1 Human-readable report structure

1. Cover: OriginScope, title, report ID, generated timestamp/time zone, analysis status, scope and prominent noncertification language.
2. Executive evidence summary: independent channels and qualified findings, conflict flags, unsupported/failed modules, high-level limitations.
3. Evidence identity: ingested byte digest, byte length, detected format, orientation/raster derivative and checksum revalidation.
4. Observed container facts: codec, dimensions, color profile, markers and unsupported fields.
5. EXIF/IPTC/XMP: editable declarations, privacy redaction status, provenance of extracted keys.
6. C2PA: manifest presence, hard binding/signature validation, trust policy revision, signer, asserted history, specific errors and limitations.
7. AI models: raw scores, score direction, threshold/calibration policy, per-model status, preprocessing and checkpoint fingerprints; domain coverage warnings.
8. Processing diagnostics: exact JPEG/resize recipes, score changes with uncertainty, no tampering attribution.
9. Case references (if authorized): linked evidence and human notes clearly labeled separately.
10. Methods, tool versions, cryptographic and model hashes, environment, analysis/protocol revisions.
11. Reproducibility: artifact index and allowed JSON findings/manifest, report PDF hash, optional independently runnable rehash script.
12. Limitations, assumptions, omitted channels, privacy notes, references and user-rights disclosure.

### 18.2 Report integrity invariants

- A report assertion has at least one existing `finding_id` or is a static scope/limitation statement from an approved policy.
- Final PDF SHA-256 calculated **after rendering** and stored in a detached report manifest/receipt; do **not** insert the PDF's own final hash inside its bytes as a self-referential impossible invariant. A footer may contain the *analysis manifest* digest instead.
- Report revisions cannot silently change historical included model scores; new analysis produces new report version.
- A report generator with missing model predictions prints “not run/error,” not 0%. Unsupported C2PA ≠ invalid provenance.
- Report render tests use legal fixtures, explicit redaction snapshots, non-ASCII filenames and malicious metadata strings.

### 18.3 Machine-readable reviewer bundle

`analysis.json`, `findings.json`, `artifact_manifest.json`, `model_registry_snapshot.json`, `policy_snapshot.json`, `execution_receipt.json`, `checksums.sha256`, human report PDF, README verification. Includes only allowed/pseudonymized values; raw private originals excluded by default. Bundle verifies ZIP CRC and every recorded SHA; entries have stable schema versions.

---

## 19. Evaluation and product-quality program

### 19.1 Test taxonomy (automated)

| Test tier | Test groups | Required exit evidence |
|---|---|---|
| Static/type | Ruff/Black or equivalent, mypy/pyright where feasible, TypeScript typecheck, lint, OpenAPI schema generation | CI logs, no untyped external boundary |
| Unit | stream SHA, sniffers, limits, output converters, rules engine, C2PA outcome mapping, report linter, metric math | deterministic fixtures, status assertions |
| API/integration | upload→store→read/delete, queue→stage, duplicate/refcount, EXIF process, signed credentials, inference adapter | actual service/container tests |
| Model golden parity | official CF same-image score, orientation, polarity, processor, weights and version SHA; CPU/GPU tolerance | raw reference outputs, threshold mapping |
| Security | polyglot/zip bomb/crafted chunks, malicious metadata, auth/IDOR, SSRF/redirect, replay, token expiry, report XSS | rejection and no leakage |
| End-to-end | genuine browser upload → job → score/provenance → report; partial error; case and benchmark wizard | Playwright traces/screenshots |
| Benchmark scientific | duplicate/ancestry flags, source holdout, format-label, predefined threshold, paired CI, wrong labels/mismatched IDs rejection | row-level recomputation, `BLOCKED` negatives |
| Performance | cold/warm model, full path p50/95/99, GPU/CPU memory, queue throughput, 1/5/20/50 clients | hardware/version-tagged measurements |
| Reliability | worker crash, Redis outage, DB locked, object-store fail, retry, cancel, corruption, partial output, migration rollback | fail-safe state, no data loss or false completion |
| Accessibility/UX | screen reader/keyboard, color, reduced motion, responsive, all states | axe/Playwright and reviewed screenshots |
| Publication/claim QA | banned unsupported certainty, all summary claims linked, conflicts retained, missing channels not called negative | deterministic report snapshots |

### 19.2 Golden forensic fixture set

- Consent-cleared JPEG with EXIF camera declared, expected hash; JPEG with orientation 6; simple PNG without credentials; WebP with supported pixels.
- C2PA-signed valid and verified/trusted under test policy; valid signature but **untrusted signer**; tampered/invalid binding; manifest missing; SDK parser failure; intentionally network-referencing manifest with network disabled.
- Synthetic generated image with disclosed origin; genuine camera image with consent; compressed and resized variants; image where one model misses or produces an authentic false positive.
- Oversized bytes, huge dimensions, decompression bomb, corrupted file and mislabeled extension, malicious XMP string, duplicate upload, Unicode filename and bad token.
- Dataset manifest with group leakage, class-format separation, only one label, source overlap, locked-test exposure, and restricted export.

Never claim an image is ground-truth synthetic or camera authentic solely from CF predictions. Legal rights to fixture redistribution must be documented.

### 19.3 Release-quality standards

Tests must run in clean checkout and containers; no assumed `/mnt/data` path, Kaggle mount, local model cache or secret. Use test-local temp and mock external services where appropriate, with **additional real integration tests** running when weights/SDK and fixtures are actually available. Skipped model tests are explicit `BLOCKED` and cannot become a “real inference verified” success badge.

Acceptance reports distinguish: `SOURCE_COMPILED`, `UNIT_TESTED`, `INTEGRATED_WITH_REAL_CF`, `FORENSIC_SDK_VERIFIED`, `BENCHMARK_MEASURED`, `EXTERNALLY_CONFIRMED`, `DEPLOYED`—separate fields, not a single generic green test.

---

## 20. Eight-week work plan, dependencies and parallel ownership

**Timing:** eight weeks are an engineering planning template, **not** confirmation of the course deadline; compress by removing P3 and some P2 before eliminating security, correct labels, student ViT or verifiable results. Three parallel roles may change, but contracts do not.

| Window | Backend/security/forensics lane | Frontend/product lane | ML/benchmark lane | Combined exit gate |
|---|---|---|---|---|
| **Week 0: kickoff / 48h** | Audit starter; locked deps; uploads, storage/idempotency, DB migration, OpenAPI, CI | Design tokens, upload/analysis skeleton, real API integration | CF official code/weights/revisions/rights preflight; student data gate | First real upload→hash→evidence page; explicit CF blocker if missing |
| **Week 1: first vertical slice** | Queue+worker; CF224 adapter and golden score, stage model; bounded CPU parsers | Real progress and result with partial states | CF224 smoke/golden parity; rights+lineage ledger | **Real CF224** scored on image, persisted, displayed without fabricated probability |
| **Week 2: evidence completeness** | EXIF, C2PA validation, trust config, findings rules, source labels | Separate forensic channel panels and C2PA/metadata drilldowns | Student ViT pilot (DINOv3/EVA02 conditional) 100–500 then 2k–5k | Quick Check multi-channel end-to-end + C2PA trusted/untrusted fixtures |
| **Week 3: reporting + integrity** | Audit/versioned report, PDF, deletion/refcount/reconciliation | Report preview, metadata privacy, loading/error polish | Candidate selection dev metrics, preprocessing/score parity | Reproducible PDF/JSON, hash receipt, security review |
| **Week 4: Deep Inspection** | CF384 conditional, transform diagnostics, multi-run versions and resource budgets | Compare viewer, quality/stability tabs, model coverage cards | CF224/384 and student matched evaluation; source-aware metrics | Functional optional deep stage with honest score comparison |
| **Week 5: cases and benchmarks** | Case permissions and notes; dataset manifest validator; benchmark engine | Case workspace, benchmark data-health and results views | Source-held benchmark, duplicate/format probes, row-level evaluation | One complete case + **real** small benchmark with recomputed metrics |
| **Week 6: robustness and production** | Concurrency, queue fault recovery, backups/retention, hardening, dependency lock | Accessibility, mobile, E2E failures, report readability | Train/export selected ViT, model card, inference parity and external if eligible | Full coursework demo and trained ViT evidence |
| **Week 7: final validation/buffer** | Load/latency/cost, 100–300 fixture profile, deployment runbook, CI release | Responsive visual review, documentation, screenshots and demo script | Statistical uncertainty and held confirmation where legitimately available | All blockers cleared or marked *not in release*; no false certification |

**Ownership suggestion:** ML/data lead: model/data/benchmark design and output; backend/forensics lead: API, queue, storage, EXIF/C2PA, reports/security; frontend/product lead: UX, visualization, cases, browser/E2E. Everyone owns integration and final demonstrations. Coding agents assist work in bounded pull requests and must not silently declare scientific results.

### 20.1 Dependency graph

`Safe Upload + DB identity` → `Derivatives` → (`EXIF`,`C2PA`,`CF224`) → `Typed Findings` → `Assessment` → `Results UI` → `PDF`.  
`Queue + ModelAdapter` → `CF384` / `Student ViT` / `Stability Diagnostics`.  
`Dataset Registry + Preflight + Model Registry` → `Benchmark Runs` → `Error Atlas + Coverage Cards`.  
`Cases + Authorized Evidence` → `Reports + Provenance Graph`.  
**No dependency** from exploratory v8.7.1 patch-causality paper to usable basic product.

---

## 21. Implementation backlog with objective acceptance tests

| ID | P | Deliverable | Acceptance tests / exit condition |
|---|---|---|---|
| OS-001 | 0 | Repo audit, lock dependencies, CI, env and Compose | Fresh checkout API+web builds where dependencies available; no secrets; clear statuses |
| OS-002 | 0 | Secure original-byte intake and custody receipt | SHA matches original; malicious/huge/unsupported rejected; temp cleanup, atomic write |
| OS-003 | 0 | Relational migrations, auth scope and object refcounts | Parallel same-hash uploads safe; cross-user read denied; deletion respects refcounts |
| OS-004 | 0 | Versioned typed findings + policy engine | No unsupported evidence claim; partial/error statuses correct; JSON schema validated |
| OS-005 | 0 | Durable jobs, worker recovery and progress | Kill worker mid-job, retry idempotently, display partial, no fake result |
| OS-006 | 0 | Real CF224 adapter and golden inference QA | Official score parity/polarity, pinned artifact digest, real PyTorch run persisted |
| OS-007 | 0 | Quick Check real UI and progress | Playwright upload→analysis→results, keyboard, 360px/1440px |
| OS-008 | 1 | Isolated ExifTool with privacy redaction | Editable claims labelled, crafted metadata safe, GPS hidden |
| OS-009 | 1 | Official C2PA read/verify/trust | Fixtures absent/valid-untrusted/valid-trusted/invalid/error match semantics |
| OS-010 | 1 | Deterministic synthesis and contradictions | Every prose statement cites allowed finding IDs; contradictions preserved |
| OS-011 | 1 | PDF/JSON reporting and checksum verifier | Hash after rendering; audit/version preserved; redaction tested |
| OS-012 | 1 | Deep Inspection + conditional CF384 | Same-image comparison, independent run versions; compute budget |
| OS-013 | 1 | Stability laboratory JPEG/resize | Exact derived transform manifest; unique-image units; no tampering claim |
| OS-014 | 1 | Benchmark dataset intake/preflight | Format/label, duplicate/source overlap, license and role gates; lock bypass impossible |
| OS-015 | 1 | Benchmark inference + paired statistics | Real row-level predictions, independent metric recomputation, source groups + CI |
| OS-016 | 2 | Error atlas and model coverage cards | Authentic FPR, generators, transformations, denominators and exposure visible |
| OS-017 | 2 | Cases, notes, permissioned evidence links | Owner roles, versioned notes, case PDF, delete tests |
| OS-018 | 2 | Team-trained ViT export and adapter | Real Kaggle checkpoint+model card+test, source-held eval, deterministic inference |
| OS-019 | 2 | Production ops and security hardening | Full threat suite, worker outage, profiling, ready health, backups/retention |
| OS-020 | 3 | Evidence lineage visualization | Signed versus human versus app-derived edge types cannot be conflated |
| OS-021 | 3 | Near-duplicate/forgery localization research | Rights, external false-positive/mask GT benchmarks, explicit experimental labeling |
| OS-022 | 3 | External contextual search | User opt-in/provider privacy; no automatic private-image egress |

**First release cut:** OS-001–011 plus a minimal benchmark preflight demonstration if time permits; complete coursework cut adds OS-012–019, with student ViT non-negotiable per teacher mandate. P3 is not a release blocker.

---

## 22. Stage gates, measurable definition of done and stop conditions

### Gate G0 — repo reproducible

Clean source archive, package lockfiles, documented env vars, `docker compose config` and backend tests. No absolute dev-only paths. Existing starter upload works and is not regressed. If npm/network unavailable: mark build `BLOCKED` and preserve exact commands, not a fake successful build.

### Gate G1 — secure ingestion

JPEG/PNG/WebP valid fixtures pass; raw original hash stable; 20MiB/30MP guard or configured equivalent; rejects malformed/mislabeled/bomb input; deletion, duplicate and concurrent uploads safe; cross-owner reads rejected for hosted mode.

### Gate G2 — real CF-224 parity

Pinned official weights, processor, label direction, golden reference samples; real hardware inference and expected output limits verified. Correct runtime code path and monitor included. This gate requires model weights and execution—not pure mocked tests.

### Gate G3 — multi-channel forensics

EXIF/IPTC/XMP and C2PA validated against trusted/untrusted/invalid/no manifest fixtures; every finding has IDs/hashes; missing/unsupported never treated as fake. Run failure independent from other channels.

### Gate G4 — report and privacy

Actual analysis can export a PDF/JSON report with correct model, original and report digests, privacy redaction, claim source links and explicit limitations. Re-analysis creates new version. Authorized deletion tested.

### Gate G5 — Benchmark Lab and science

One real admitted dataset with source/role/rights audit, real model predictions, frozen threshold, unique-image denominators, CI and independent recomputation. No unvalidated “independent external” report. For team-trained ViT: checkpoint+train logs+model card+qualified evaluation exists.

### Gate G6 — product release

CI green in fresh checkout; docs and demo fixtures legally redistributable; UX/accessibility/security/queue-failure suite pass; measured cold/warm p95 and resource limits on target hardware; deployment licensing/privacy gates approved. Report `READY_PRIVATE_DEMO`, `READY_PUBLIC_BETA`, or `BLOCKED`, never one ambiguous universal green badge.

### Stop/deferral triggers

- Official CF golden parity or polarity cannot be verified → model not exposed as working; build forensics and benchmark UI without fabrication.
- C2PA validation cannot distinguish invalid from untrusted → ship C2PA module as blocked, not Boolean “verified.”
- Dataset source/format shortcut severe and no independent controls → stop high-generalization claims; continue product engineering.
- Public hosted storage without safe owner rights/rate limits/retention → remain private localhost demo.
- Student ViT license/data gate fails → change eligible source/model or report academic blocker, never substitute an untrained preset as “our model.”
- Heavy advanced method not empirically beneficial → exclude rather than keep for visual appeal.

---

## 23. Risks, dependencies, and decisions pending external confirmation

| Risk/unknown | Probability/impact concept | Mitigation | Decision owner / deadline |
|---|---|---|---|
| Actual university deadline and scope | High effect on sequencing | Replan by G1–G6 priority; defer P3 | Team/supervisor before Week 0 |
| Hosting GPU, CPU, VRAM, budget | Could block real-time Quick | Profile CF224 and choose job-based UX; cold/warm cost | Engineering before G2 |
| CF weights/processor drift | Silent score mismatch | Pin commit and SHA, goldens, fail load | ML/worker before G2 |
| Model domain shift and real false alarms | High scientific/reputational | Conservative UI, source-aware coverage, measured FPR | ML before public claim |
| C2PA trust-anchor operations | Misleading “valid/trusted” badge | Pin policy/list version, test real SDK, disable remote fetch | Forensics before G3 |
| Dataset licensing and parent overlap | Invalid benchmark/training | Per-source rights manifest and QA; no cross-role ancestry | ML before G5 |
| Upload/parser security | Arbitrary code/DoS/data leak | Sandbox, limits, patching and threat tests | Backend before G1/G6 |
| Anonymous upload abuse | Cost and privacy harm | Cap, rate limit, TTL, token isolation | Backend before public beta |
| Unrealistic feature count | Delayed usable product | Three milestone cuts and strict P3 deferral | Product owner weekly |
| Report legal interpretation | Overclaiming | Per-claim evidence and disclaimers; human reviewer note | Product before G4 |
| Existing project migration risk | Regression | Incremental refactor, retain endpoint golden tests | Engineering every PR |
| External source not accessible | No independent paper claim | Truthful `EXTERNAL_BLOCKED`; separate acquisition workflow | ML before G5 |

### 23.1 Open policy choices requiring product-owner confirmation, without blocking private MVP

- First deployment: local private single-user or controlled authenticated pilot; choose before enabling shared cases.
- Demo hardware/GPU and cost ceiling; measure before deciding CPU-only Quick Check policy.
- Anonymous retention TTL, export GPS permission, backup purge expectation and third-party egress policies.
- Actual academic deadline and instructor definition of *train our own ViT* (transfer learning vs random init).
- Benchmark dataset provenance, legal redistribution, source annotations and upload limits.
- Domain, hosting and licensing for any public launch; current default remains private educational demo.

---

## 24. Product launch, storytelling and demonstration plan

### 24.1 Demonstration with honesty and technical impact

A strong recorded demonstration follows one **consented** image through all stages: upload and checksum → real CF inference → independently extracted EXIF → C2PA absent/valid/trusted scenario → method-linked qualified assessment → optional transformation revealing model instability → versioned case → PDF/JSON plus independent rehash. Then use Benchmark Lab to show the **same model** behaves differently on legitimate source groups and why an AUROC headline is not enough.

Second demo shows deliberately invalid/missing C2PA, model worker outage and malicious file rejection, proving the platform fails safely rather than presenting fiction. Third demo explains the team-trained ViT, own checkpoint lineage and where it loses or wins against CF on valid held sets.

### 24.2 Commercial and community positioning (future, not guaranteed)

Possible audiences: university/research labs, forensic educators, newsrooms, digital-content verification teams. Differentiate on methodological disclosure, case traceability, and validated error reporting rather than claiming “best detection accuracy.” Do not infer market share, enterprise demand or commercial rights from benchmark results. Only plan public beta after privacy, legal, license, data use and security readiness.

### 24.3 Documentation and outputs for submission

`README.md`, install/deploy runbook, feature completion matrix, threat model, data/model licenses, model cards and calibration scopes, benchmark datasheets, source-identity ledger, QA/e2e test outputs, screenshots and diagrams, sample private-safe reports, team contributions/commits, and demo video. A screenshot of UI without real API/model calls is not evidence of completion.

---

## 25. Agent execution protocol and review discipline

1. **Inspect actual repository state** before editing. List existing routes, tests, dependencies, configs and generated API contract; preserve working code.
2. Freeze and checksum model/source artifacts; no attempts to retrain just to improve demo.
3. Implement bounded vertical slices, not giant rewrites; each stage includes code, tests, docs, browser states and acceptance receipt.
4. When tool/network/data unavailable, build safe fallback architecture but set that capability `NOT_IMPLEMENTED/BLOCKED`; never use a hidden simulated score in a real result.
5. Run full test/build/lint suite after each milestone and record **exact command and exit code**. Store reports under `docs/implementation_reports/`.
6. Include adversarial review: source-label polarity, C2PA trust, user privacy, cross-tenant auth, hash correctness, incomplete scientific experiment, false-positive presentation and model caching.
7. Do not invent empirical AUROC, independent benchmark figures, latency, trust chain, model access or licensed rights.
8. Produce honest `IMPLEMENTED`, `TESTED`, `VERIFIED_REAL`, `BLOCKED`, `DEFERRED` feature matrix, plus reproducible handoff for next tranche.
9. Keep new facts out of older archived result files; corrections use additive receipt/ADR, not silent rewrite.
10. Do not auto-deploy to public URL or alter external repos/cloud resources without explicit authorized user instruction.

### 25.1 Quality review rubric

Score 0–5 with observed supporting evidence for **functional completeness**, **scientific semantics**, **forensic provenance correctness**, **security/privacy**, **backend reliability**, **model parity**, **performance**, **UX/accessibility**, **benchmark validity**, **reproducibility/documentation**. A score is a review aid, not a validated quality certification. Any P0 security or misleading-authenticity-claim failure blocks public readiness regardless of average.

---

## 26. Out-of-scope roadmap after reliable coursework release

Potential user-request-driven upgrades: browser-based evidence relationship graph, explainable but properly validated localization specialist, multi-model error-triage routing by measured source coverage, camera-reference validation (PRNU only with proper reference and consent), certificate/issuer watermark integrations, opt-in context verification, long-lived collaborative case audit, cloud-scaled batch benchmarking, research API, federated/private deployment. Each has individual data-rights, performance, security and scientific validation gates. **Do not implement as cosmetic placeholders in the first release.**

---

## 27. Build start: first two implementation sprints, exact outputs

### Sprint A — foundation and first real model (the next immediate Codex run)

**Required outputs:** repo inventory, pinned dependency/Compose readiness, generated client, migrations/DB identity migration for starter, safe upload retained, stage/analysis schema, worker queue, official CF224 adapter with correct model/processor hash, real execution/golden parity if assets accessible, deterministic simulation fixtures **clearly labeled fixture-only** otherwise, new Quick Check UI with real status, tests and report. Stop after this coherent slice if broader work would sacrifice correctness.

**First command policy:** run baseline pytest; inspect `services/api/app/main.py`, `apps/web/app/*`, `compose.yaml` and v2 docs. Avoid breaking `/v1/evidence`. Record `npm` missing/network limitations explicitly. No use of Kaggle as serving infrastructure.

### Sprint B — provenance and report

**Required outputs:** EXIF sandbox and normalization, official C2PA Reader/trust mapping, rules engine+claim-to-evidence IDs, typed findings and contradiction states, report HTML→PDF+JSON and detached receipt, privacy redaction, full UI channels, valid/absent/invalid/trusted fixture tests, end-to-end integration.

**Next:** Sprint C Deep/Benchmark; Sprint D cases/student/model finalization; Sprint E security+release. Each deliverable is a complete usable vertical slice, not a screen mockup.

---

## 28. Traceability matrix: source decision → implementable component → acceptance evidence

| Source requirement | Component | Proof before release |
|---|---|---|
| University proposal: image authenticity workbench | Quick Check + analysis pipeline | Real image upload, CF score, result, report |
| University proposal: own trained model | `ml/` Kaggle ViT, exported adapter | Own checkpoint SHA, train/held metrics, model card |
| November 13 model arsenal: DINOv3/EVA02 conditional | ML training ladder | Eligibility/rights ledger, bounded pilot, model selection receipt |
| v2 evidence philosophy | FindingStore / AssessmentPolicy | Automated claim-evidence linter, C2PA conflict fixture |
| v8.3–v8.7.1 failures: codec/generator tradeoff | Stability Lab + Benchmark source/error atlas | Source-held and transformed metrics at fixed thresholds |
| Original bytes preservation | EvidenceFile/StoredObject | Streaming SHA/rehash/atomic DB test |
| PDF auditability | Report/Artifact ledger | Immutable revision + detached SHA verifier |
| Multi-model extensibility | ModelAdapter + registry | Adding new test adapter without changing UI/business rules |
| High performance | Warm isolated model worker + queue | Hardware-tagged cold/warm p95 and memory profile |
| Production security/privacy | Auth, isolated parsers, retention | OWASP fixture suite, cross-owner and delete tests |
| Benchmark scientific fidelity | BenchmarkDataset/Run schemas | Contamination flags, independent metrics from rows, no false badge |
| Premium UX | Responsive components + status system | Screenshots and browser E2E at multiple breakpoints |

---

## 29. Primary-source verification and inherited planning references

**Research review performed November 15, 2026.** Official pages below provide technical facts and direct implementation guidance; they do **not** imply the corresponding integration has executed in this repository. Historical decisions derive from the local OriginScope documents described earlier. Any uncertain/changed API must be verified against the installed exact version before use.

1. Original project proposal and frozen context: `docs/PRODUCT_MASTER_SPEC.md`; `docs/SOURCE_RECONCILIATION.md`; `docs/forensic_platform_v2/00_EXECUTIVE_PRODUCT_BLUEPRINT.md` through `09_RESEARCH_TO_PRODUCT_EVIDENCE_BRIDGE.md`.
2. November 13 latest ML decision: `OriginScope_ViT_Arsenal_Selection_Audit_2026-11-13.md`; `OriginScope_MASTER_HANDOFF_New_Chat_2026-11-13.md` (library/previous conversation), superseding earlier DeiT-only and MobileNetV4 choices.
3. Historical experiment and forensics review: `OriginScope_v83_v85_Forensic_Audit/`; `OriginScope_v871_Deep_Forensics/` and evidence archives. These are prior exposed internal studies, not current product qualification.
4. Community Forensics official model and code: https://huggingface.co/OwensLab/commfor-model-224 ; https://huggingface.co/OwensLab/commfor-model-384 ; https://github.com/JeongsooP/Community-Forensics ; https://jespark.net/projects/2024/community_forensics/download_dataset.html . Model card lists 224 model MIT, safetensors, ~21.7M params. Check precise weight and code commits at integration.
5. Community Forensics datasets and source/license cautions: https://huggingface.co/datasets/OwensLab/CommunityForensics ; https://huggingface.co/datasets/OwensLab/CommunityForensics-Small ; https://huggingface.co/datasets/OwensLab/CommunityForensics-Eval . Data redistribution/use rights differ from model license and individual generator assets.
6. C2PA standard and truth limitation: https://spec.c2pa.org/specifications/specifications/2.4/specs/C2PA_Specification.html ; https://c2pa.org/specifications/specifications/2.2/explainer/Explainer.html . Signed provenance does not settle factual accuracy of a depicted scene.
7. `c2pa-python` official SDK: https://github.com/contentauth/c2pa-python ; https://github.com/contentauth/c2pa-python/blob/main/docs/usage.md ; https://github.com/contentauth/c2pa-python/blob/main/docs/context-settings.md ; `Reader`, `Context`, `Settings`, trust anchors and validation results must be checked for the locked dependency version. `remote_manifest_fetch` should default false.
8. OWASP file upload defense: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html ; defense-in-depth and private storage.
9. Pillow input security: https://pillow.readthedocs.io/en/stable/handbook/security.html ; pixel caps, parser isolation and treating decompression warnings as errors.
10. FastAPI heavy background execution guidance: https://fastapi.tiangolo.com/tutorial/background-tasks/ ; durable external queue preferred for heavyweight GPU tasks.
11. Next.js App Router: https://nextjs.org/docs/app ; versioned current guidance for server/client components.
12. IMDL-BenCo benchmark: https://github.com/scu-zjz/IMDLBenCo ; https://proceedings.nips.cc/paper_files/paper/2024/hash/f280a398c243b5fdaa09f57ece880fc9-Abstract-Datasets_and_Benchmarks_Track.html . Different task from whole-image synthetic generation.
13. Best practices for digital evidence documentation: https://www.swgde.org/wp-content/uploads/2025/07/2025-06-30-Best-Practices-for-Digital-Evidence-Collection-18-F-002-2.0.pdf ; application logs are not a substitute for legal chain-of-custody procedures.
14. Historical user project sources linked in `docs/forensic_platform_v2/06_PRODUCT_COMPARATIVE_RESEARCH_AND_SOURCES.md` including IPTC metadata, TruFor, ForensicHub, C2PA and investigative tools. Reconfirm changing versions/licensing before incorporation.

---

## 30. Final explicit decision

**GO for implementation.** OriginScope will be an honest, elegant and fast multidisciplinary image-forensics workbench with a benchmark-powered model reliability layer. **CF-224 first; no need to await a novel research detector.** Train the own ViT in parallel under proper rights/splits; later add CF-384 and qualified models using a typed registry. The product succeeds by providing verified *scoped evidence* and excellent engineering, not by claiming absolute image truth or superficial certainty.

**Next action:** Use [`CODEX_ORIGINSCOPE_MASTER_BUILD_DIRECTIVE.md`](./CODEX_ORIGINSCOPE_MASTER_BUILD_DIRECTIVE.md) against the actual project repository, in an environment with internet/packages and authorized model access. Implement vertical slices in order, run tests, and emit honest evidence of what executed.
