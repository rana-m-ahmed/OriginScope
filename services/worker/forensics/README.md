# services/worker/forensics/

Bounded, read-only forensic analyzers. Originals are never modified.

## File Index

### Core Quick-Check Analyzers
| File | Stage / Role |
|---|---|
| `container.py` | File signature and bounded container structure inventory |
| `metadata.py` | Allowlisted ExifTool extraction (excludes GPS, serials, owner PII) & dimension consistency |
| `generator_traces.py` | Metadata-only scan for AI generator recipes/names/labels (**never echoes matched raw text**) |
| `provenance.py` | Offline C2PA reader child process (presence, binding, signature, trust kept separate; no remote/OCSP fetch) |
| `technical.py` | Descriptive raster/JPEG quantization/chroma/luminance statistics (no invented AI thresholds) |

### Deep Inspection & Spatial Context
| File | Stage / Role |
|---|---|
| `deep_cpu.py` | Optional pinned dependency availability probe (`requirements.forensics.txt`) |
| `engine_cpu.py` | CLI dispatcher for opt-in deep CPU methods (`jpeg_coefficients`, `copy_move`) |
| `compression.py` | JPEG coefficient & aligned requantization hypothesis measurements |
| `grid_evidence.py` | Block-grid phase and alignment evidence |
| `copy_move.py` | Region correspondence / repeated-region checks |
| `local_matches.py` | Local geometric feature matching helpers |
| `multiscale.py` | Versioned Haar detail context & geometric model crop coverage |
| `regions.py` | Regional luminance detail sampling |
| `spatial.py` | Spatial statistics helpers |
| `stability.py` | Opt-in bounded processing-sensitivity probes (JPEG90/JPEG70/resize/WebP views of one source image) |

## Rules
- Every analyzer must be deterministic, bounded in CPU/memory/time, and executed via `run_bounded` when touching untrusted image bytes.
- Descriptive measurements never emit origin labels or calibrated probabilities.
