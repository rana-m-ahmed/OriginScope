# Consumer visual report revision — 16 November 2026

The user rejected the earlier document's structure and asked for a report written for a layperson, with visible
test flags, interpretable comparisons, pictures and references. This revision changes the generated product report,
not merely the project documentation. Earlier sample reports and immutable server revisions remain unchanged.

## Reader flow

The new six-page Deep sample contains:

1. Submitted-image preview, plain-language result, short test summary and color legend.
2. Findings: scoped AI-use declaration flags, detector-response graphic, image history and file checks.
3. Brightness, contrast and tonal-variety charts; this image / camera / AI comparison table; an explanatory example.
4. Preview / additional compression / amplified-difference images, followed by actual original-based Deep rerun scores.
5. Practical next steps, completed/unavailable checks in plain language and optional unverified human notes.
6. Primary references and the compact technical file receipt. Full original findings/recipes stay in JSON.

The preview compression example uses a 240 × 180 center fit, JPEG quality 35 / 4:2:0, with differences brightened
eight times. Its caption distinguishes it from model measurements: those run on original-derived JPEG quality 90,
JPEG quality 70 and resized copies using the existing frozen Deep recipe. Difference pictures are not tampering maps.

Red means a valid signed history declaration says AI was used; signer trust is stated separately. Editable
declarations are amber. Green means only the named technical check passed. Uncalibrated scores and brightness,
contrast or entropy cannot produce a red AI-origin flag. The camera/AI table explicitly marks empirical reference
bands unavailable: no source-matched admitted distribution exists. Chart limits are mathematical scale endpoints,
not invented camera/AI norms. No new probability, trained detector, benchmark accuracy or origin threshold is claimed.

## Privacy and implementation

`reports.py` freezes the sanitized preview and digest into report-v3 JSON. Missing/corrupt previews block new reports
with typed errors. The renderer accepts only bounded hashed embedded JPEG bytes, not dynamic paths, URLs or user HTML.
Text remains escaped and PDFs have no active annotations/links. The original file is excluded, but **visible picture
content is now included**; both report text and browser download description disclose this. Existing case/evidence
authorization and cascading report deletion apply to the embedded preview too.

`reader.py` owns scoped flags/image validation; `visuals.py` owns charts and safe raster flowables;
`visual_report.py` owns layout; `render.py` is the bounded child-process entry point. Old snapshots without a picture
remain supported and explain that no preview is available.

## Verification and artifact

- Full actual-CPU-model backend suite: **75 passed in 94.70 seconds**. Tests include red-flag scope, extreme model
  scores/contrast without invented classifications, corrupted/missing preview handling, embedded-image hash validation,
  no external image URLs, escaped hostile text, immutable receipts and private case access. One existing upstream
  Starlette/httpx deprecation warning remains.
- Browser upload → real worker → visual PDF download → deletion: **4 passed in 32.6 seconds** at 360/768/1024/1440 px.
- Ruff, TypeScript and production web build passed.
- Live Deep smoke: seven completed stages, READY PDF, PDF/JSON checksum verification and successful deletion of the
  uploaded fixture/server reports. Detached bundle byte/reference verification passed.
- The sample has six pages, four embedded pictures, no active PDF annotations and no sparse overflow page.
  All six pages were visually inspected; the final contrast page was rendered and checked again after wording edits.

Open `sample-consumer-report/report.pdf`. Its `report.json`, `receipt.json`, `reviewer-bundle.zip` and
`verification.json` provide the structured snapshot and receipts. The sample is owned procedural artwork with a
deliberately illustrative signed AI-use declaration from an untrusted test signer. It demonstrates layout and
declaration handling, not detector accuracy or the ability to distinguish real-world image populations.

Reproduce with:

```powershell
.venv\Scripts\python.exe -m scripts.backend_smoke --mode deep --visual-fixture --output docs/implementation_reports/sample-consumer-report
```

The command requires running local API/worker services and overwrites only that generated sample folder.
