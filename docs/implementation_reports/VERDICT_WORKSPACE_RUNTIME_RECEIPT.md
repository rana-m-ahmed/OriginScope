# Verdict, workspace and runtime delivery — 16 November 2026

This tranche completes the private browser case/benchmark workflows and adds an explicit, evidence-linked verdict
to the app, API and report. It also isolates native inference, verifies served image bytes and reduces avoidable
artifact/manifest reads. Development remains local in virtual environments; Docker is not required.

## Verdict and report accuracy

`OriginVerdict` has a versioned policy and typed outcomes: pending; AI generation declared; AI editing declared;
editable AI-use declaration unverified; trusted camera capture declared; and inconclusive. Every positive declaration
verdict points to completed findings and primary references. Invalid/unavailable credentials cannot decide origin.
Generative editing takes precedence over a capture declaration without labeling every pixel synthetic. A trusted
camera-capture declaration does not exclude later AI edits or prove scene truth. Unknown signer trust is preserved.

Uncalibrated model scores, missing tags, contrast and compression cannot create an AI/not-AI classifier verdict.
The machine-readable model decision remains NOT_CALIBRATED. This is an explicit abstention boundary, not a hidden
0.5 threshold. A source-matched, rights-cleared calibration/evaluation program is still needed for statistically
validated AI-vs-camera decisions on ordinary unsigned images. No accuracy rate or universal probability is invented.

The PDF starts with VERDICT, a plain-language reason, short finding labels and references. Supporting measured
charts, image comparisons and limitations follow. Verdict finding/reference links are checked by the bundle
verifier. New samples retain six pages; both AI-declaration and inconclusive cases were checked for sparse overflow.
Exact findings/recipes stay in JSON. Earlier immutable artifacts remain unchanged.

## Completed browser workflows

`/workspace` accepts a local owner key into tab memory only. Reload or lock clears it. The workspace provides case
create/list/edit/delete; consented upload/retention; checked previews and original downloads; retention changes;
detach/erase; scoped human notes, optimistic note revisions and history; analysis creation, cancellation and recovery;
verdict display; explicit inclusion of human notes in private reports; saved analysis/report history and downloads.

Benchmark Lab supports case-derived performance manifests without invented origin labels, imported JSON manifests,
rights/retention declarations, admission issue display, preflight recheck, exact bounded selections, optional declared
binary thresholds, queue/cancel/poll, run history, row/error coverage, verified exports and dataset deletion.
Dataset registration is capped at 100 per owner. Rights/labels/ancestry remain declarations and admission is
development-only. No sealed calibration/confirmation roles have been silently admitted.

Upload, case/note creation, report generation and benchmark intent retry keys survive uncertain responses within
the current tab. Case creation now retains its original request digest, so retrying after a later title edit resolves
to the same case. UI case/note edits preserve the loaded optimistic version. History endpoints enforce ownership
and live evidence access; reports/dataset summaries avoid loading PDF BLOBs or decoding complete manifests merely
to display status. Original/preview responses validate their stored SHA-256 before serving bytes and expose a digest
for browser verification. Missing/corrupt bytes fail explicitly.

## Native runtime hardening

The official CF224 adapter, weights and native preprocessing remain unchanged. The worker uses a persistent child
with a 60-second initialization deadline, 30-second request deadline, 16 KiB response cap, 8 KiB stderr cap, serial
request IDs and strict finite output checks. The resident child reuses the loaded model. It accepts only controlled
original/quarantine image paths under its private data root. Timeouts, crashes, malformed/stale responses and output
overflow kill the child; subsequent requests can start a fresh one. Garbage collection/worker exit cleans up the
process, and parent-pipe EOF stops the loaded child even during inference. Initialization before the input-reader
thread is necessary on the tested Windows numerical runtime; real-model regressions verified the corrected order.

Worker heartbeat is maintained during model startup/inference; queue leases remain separately fenced. New analysis
and benchmark specs freeze the runtime policy. This is failure isolation, not a complete OS memory/security sandbox.
Memory quotas, multi-host execution and public identity/abuse controls remain future release gates.

## Verification

- Full backend with the real CPU checkpoint and isolated runtime: **94 passed in 126.25 seconds**.
- Final wording/report regression after the complete run: **16 passed in 16.13 seconds**.
- Dedicated native model/Deep/benchmark parity regression: **25 passed in 54.73 seconds**.
- Process safety probes: **6 passed**, covering hang termination, residency, restart, stale/malformed/oversized
  responses and cleanup. Probe scripts exercise transport, not simulated production forensic predictions.
- Full browser Quick Check plus private workspace suite: **8 passed in 59.4 seconds** across 360/768/1024/1440 px.
  Additional preview/original/retention checks on mobile and desktop: **2 passed in 18.0 seconds**.
- Real SDK trusted computational-capture verdict plus original/preview corruption guards: **3 passed**.
- Ruff, TypeScript, generated contracts, production build and both venv dependency checks passed.
- Live seven-stage Deep sample: READY report, checksum/reference verification and uploaded QA/server-report cleanup.
  The verdict-first cover was rendered and visually inspected. Browser inconclusive PDFs also have six pages with
  no sparse overflow. Sample: `sample-verdict-report/`.
- Prior GitHub foundation CI passed. The new pushed workflow is checked separately after publication.
  The first new run passed backend/lint/build/contracts and 7 of 8 browser scenarios; one mobile note assertion
  ambiguously matched its paragraph and hidden edit textarea. Its selector was narrowed to the displayed paragraph
  and the workflow rerun. This does not change app behavior or relax the required assertion.

The sole backend warning is the existing Starlette/httpx deprecation. The initial browser reload assertion matched
both a note paragraph and textarea; a specific paragraph selector corrected it. Initial native isolation exposed a
Windows import/reader ordering stall; the failing real-model run was superseded by the passing corrected runs above.

## Local use and remaining scope

Open http://127.0.0.1:3000/workspace. An ignored local `.data/private-owner.json` was prepared for this machine;
its raw key was not printed or committed. It defaults to 30-day access. Fresh checkouts must bootstrap an owner.
Locking the browser clears its in-memory copy, not the server data. CLI revocation is separate from erasure.

Remaining: independent rights-cleared calibration/evaluation data, additional qualified detectors and validated
forensic methods, a genuinely team-trained model after data/split/resource gates, hosted identity/quotas and full
OS isolation/deployment gates. There is no public deployment, new training or independent detector-accuracy claim.
