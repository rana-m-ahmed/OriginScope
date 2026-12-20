# services/api/tests/

Pytest suite covering API contracts, storage integrity, forensics, verdicts, dual detectors, reports, and sessions.

## Test Index

### Core API, Storage & Runtime
| File | Covers |
|---|---|
| `conftest.py` | Shared fixtures (`app`, `client`, `upload`, `image_bytes`, `authorization`) |
| `forensic_fixtures.py` | Shared synthetic image/forensic helper builders |
| `test_evidence.py` | Binary upload streaming, byte/pixel limits, SHA-256 receipts, expiry, deletion |
| `test_analysis.py` | Analysis intent, idempotency, cancellation, stage progression |
| `test_recovery.py` | Worker lease recovery, retry exhaustion, fenced outcomes |
| `test_resident_runtime.py` | Resident model child deadlines, transport bounds, restart cleanup |
| `test_gateway.py` | Optional `TrustedGateway` boundary, retired route 404 checks, clean DB schema verification |
| `test_worker_resilience.py` | Heartbeat/audit pruning, throttled `reconcile()`, `/health/ready` checks & queue counts, qualification cache invalidation |

### Forensics & Diagnostics
| File | Covers |
|---|---|
| `test_forensics.py` | ExifTool allowlist metadata & C2PA validation/trust separation |
| `test_generator_traces.py` | Bounded metadata-only generator trace scanning (never echoes matched text) |
| `test_diagnostics.py` | Bounded raster/container diagnostics |
| `test_spatial_context.py` | Multiscale Haar detail context & crop coverage |
| `test_forensic_processing_controls.py` | Controlled resize/WebP processing probes |
| `test_forensic_reliability.py` | Forensic reliability invariants |
| `test_engine_completion.py` | End-to-end deep CPU diagnostic integration |
| `test_workbench_cpu.py` | JPEG coefficient & repeated-region CPU diagnostics |
| `test_independent_forensic_qa.py` | Regression tests from independent CPU workbench QA |
| `test_forensics_robustness.py` | Malformed-container/zlib-bomb checks, `generator_traces` privacy & JSON-escaped AIGC, `dinov3_lora` preprocessing math, `isolated_base` validation |

### Models, Verdicts & Interpretation
| File | Covers |
|---|---|
| `test_model.py` | CF-224 (`commfor-224`) and FVT-639 (`dinov3l-lora`) qualification, fail-closed checks, opt-in real-ML parity |
| `test_dual_detectors.py` | Paired `CF-224` + `FVT-639` verdict/interpretation/report tests & opt-in real-ML end-to-end check |
| `test_verdict.py` | Legacy `origin-verdict-v1` frozen semantics |
| `test_verdict_v2.py` | `origin-verdict-v2` hierarchy, bands, conflicts, camera-EXIF caution |
| `test_custody_verdict.py` | Custody vs origin verdict separation |
| `test_detection_hardening.py` | Input policy raster bounds & hardening regressions |
| `test_interpretation.py` | Scoped evidence panels, finding/reference link validation |

### Reports & Reader Document
| File | Covers |
|---|---|
| `test_reports.py` | Immutable report queuing, snapshots, checksums, bundles, auth |
| `test_compact_reports.py` | Two-page compact consumer PDF layout |
| `test_visual_report.py` | Versioned consumer visual PDFs & embedded preview checks |
| `test_reader_document.py` | Shared web/PDF `ReaderDocument` projection, `report-v14`/`reader-v10`, tamper checks |

## Verify
```powershell
# Standard suite (no ML weights required)
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp .data/pytest-run

# Real-ML dual-detector verification (requires .venv-ml + .data/models/*/qualification.json)
$env:ORIGINSCOPE_TEST_REAL_ML='1'
.\.venv-ml\Scripts\python.exe -m pytest -vv -p no:cacheprovider --basetemp .data/pytest-ml services/api/tests/test_dual_detectors.py
```
