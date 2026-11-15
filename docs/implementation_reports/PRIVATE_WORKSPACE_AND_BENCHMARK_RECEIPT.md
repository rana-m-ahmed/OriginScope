# Private workspace and Benchmark Lab backend receipt

Local implementation checkpoint: 16 November 2026. Development remains in `.venv` / `.venv-ml`, with no Docker.
This completes another backend tranche, not the entire product plan. The existing basic browser Quick Check remains
the user interface; the new case and Benchmark Lab workflows are available through the local API explorer.

## Working functionality

- Local administrative owner bootstrap, hashed expiring/revocable keys, owner-scoped cases and dataset/run records.
  There is no HTTP signup, hosted login, organization sharing or public deployment.
- Case create/list/read/update/delete; optimistic version checks; attachments with explicit 1–30 day retention;
  human notes with immutable revision history and optimistic concurrency; safe action events.
  Limits: 100 cases per owner, 100 attachments and 100 notes per case, 100 revisions per note.
  Migration 006 indexes evidence grants, owner lookups, note/event history and queued/expired benchmark jobs.
  Case list responses contain summaries. Detail returns the bounded live attachments and latest notes.
- A new attachment needs its original image capability. An owner with an existing live grant may omit that capability
  when reattaching/renewing access. Expired anonymous keys do not regain access through extended storage retention.
  Granting a case/dataset owner access also authorizes reading, analysis, report export and logical evidence erasure.
  Deleting a case/dataset detaches its grants; it does not erase bytes still retained by another live grant.
- Case reports freeze the case version and, only on explicit request, up to 50 latest applicable human notes.
  Human statements remain unverified, separate from automatic findings. The original anonymous image key cannot
  retrieve a case report. Deleting its case or evidence cascades the server-side report.
- Immutable dataset manifests strip raw capabilities before persistence/hashing. Attached digest/format must match
  server-held original receipts. Source URLs are references only and are never fetched.
- Manifest QA blocks missing rights/license declarations, conflicting duplicate labels, duplicate IDs/payloads,
  declared parent/hash role leakage, sealed/training/calibration roles, incompatible binary labels, missing binary
  parent groups and complete format/class separation. Curator rights, labels and ancestry are declarations;
  admission always remains development-only and does not certify independence or license rights.
- Real, qualified CF-224 CPU evaluation on at most 100 explicitly selected images. Larger manifests require an exact
  ID subset; there is no first-N selection. Model, identities, code hash, threshold policy and metric recipe are frozen
  before queueing. Thresholds are optional user declarations, never fitted on evaluation labels.
- Lease fencing, retries, committed-row reuse, cancellation between rows, explicit input error rows, finite-output
  validation and bounded queue admission. Reports and benchmarks each receive scheduler turns under analysis load.
  Native model calls run in the worker process; cancellation cannot interrupt a hung native call. Full process-level
  ML isolation remains future hardening, as does hosted quota/resource enforcement.
- Binary metrics: tie-aware AUROC, standardized pAUC at 5% FPR, optional frozen-threshold FPR/recall, descriptive
  Wilson intervals, declared-parent bootstrap, sample warnings and source strata. Error coverage stays explicit.
  Performance-only runs never emit origin accuracy metrics. Four transformations of one original remain one image.
- Hashed JSON run exports and separate-process row metric replay with frozen-spec, code and row identity checks.
  Replay uses the same published metric implementation; it is not an independent ground-truth validation.

## Verification

- Full backend suite with `ORIGINSCOPE_TEST_REAL_ML=1`: **70 passed**, 94.03 seconds. One upstream Starlette/httpx
  deprecation warning remains; it does not affect the passing local tests.
- New tests cover owner isolation/revocation, cross-owner denial, retention after anonymous expiry, renewal,
  optimistic note conflicts, frozen private notes, dataset capability removal, content mismatch, admission blockers,
  ranking ties, invalid outputs, real-model queue execution, idempotency, cancellation during inference, interrupted
  row reuse, missing-original partial runs and corrupt frozen specifications. Exhausted retry recovery was also
  added and rechecked in the targeted real-model regression run.
  Final targeted benchmark regression: 13 passed in 16.76 seconds; indexed fresh-migration case regression:
  4 passed in 6.60 seconds. Owner create/revoke command-line smoke also passed without exposing its key.
- AUROC/pAUC compared against scikit-learn 1.9.0 on 250 deterministic generated score arrays including ties:
  maximum absolute difference **1.1102230246251565e-16**. This checks arithmetic, not detector accuracy.
  See `metric-reference-parity.json`. The optional reference script uses the existing host QA installation;
  scikit-learn is not a production dependency.
- Ruff, generated OpenAPI/TypeScript, TypeScript check, production build and both venv dependency checks passed.
- Browser upload → actual worker → findings → JSON → readable PDF → deletion passed at 360/768/1024/1440 px:
  **4 passed**, 19.0 seconds with `EXPECT_CF224=1`. An earlier run used the unavailable-model expectation and
  failed that assertion; rerunning with the documented real-model setting passed.
- Live loopback HTTP smoke: case attachments and a human note, completed seven-stage Deep analysis, READY PDF
  report, four completed real CPU benchmark rows, checksum verification, separate-process metric replay, report
  bundle reference verification and cleanup all passed. Generated inputs have no authentic/synthetic ground truth.
  The disposable owner key was revoked and QA evidence/case/dataset/server reports deleted.
- The new nine-page PDF was checked for extracted text and visually inspected at the opening matrix and private
  case-note section. Notes wrap within the margins and are labeled unverified. Its references, alternative
  viewpoints, hypothetical examples and explicit unavailable-method inventory remain present.

Artifacts: `sample-private-workspace/report.pdf`, `report.json`, `receipt.json`, `reviewer-bundle.zip`,
`benchmark.json`, `verification.json`. Only self-created procedural QA data is represented in these samples.

## Use locally

Run `.venv\Scripts\python.exe -m scripts.create_owner --label "Local analyst"` once. The key is written to ignored
`.data/private-owner.json`; it is not printed. Treat that file as a local secret. Keys default to 30-day expiry.
The local filesystem is not an encrypted secret store; Windows access inherits local filesystem policy.
Use the key as `Authorization: Bearer ...` for `/v1/cases` and `/v1/benchmarks/*`. The API explorer at
`http://127.0.0.1:8000/docs` provides exact generated request contracts. Owner keys cannot be reused as anonymous
upload keys. Upload with a fresh image capability, then attach it explicitly.

Revoke all keys for an exact owner using `.venv\Scripts\python.exe -m scripts.revoke_owner OWNER_ID`.
Revocation denies access; it does not erase retained data early. Delete authorized cases/datasets/evidence before
revocation when early erasure is intended. Anonymous image capabilities retain their own separate lifetime.

Reproduce live QA with `.venv\Scripts\python.exe -m scripts.private_workspace_smoke`. This creates disposable
fixtures and cleans up server data, while replacing only the generated sample-private-workspace artifacts.
Replay an exported run with `.venv\Scripts\python.exe -m scripts.recompute_benchmark PATH_TO_BENCHMARK_JSON`.

## Remaining product work

Case/benchmark browser controls; broader qualified detectors; validated manipulation/localization/sensor/watermark
methods; rights-cleared independent datasets and calibration; a genuine team-trained ViT; hosted identity, quotas,
full parser/native runtime isolation and deployment gates. There is no new training, independent origin accuracy,
calibrated probability, universal forensic completeness, representative p95 latency or public release claim.
