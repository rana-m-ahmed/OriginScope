"""Independent metric cross-check and shareable, image-free campaign report.

Run with .venv-ml Python (NumPy and scikit-learn). Never fits a production threshold.
"""

import csv
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import sklearn
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sklearn.metrics import roc_auc_score

ROOT = Path(".data/rigorous-campaign-20261116")
OUT = Path("docs/implementation_reports/image-evaluation-20261116")
NAMES = {
    "native_rgb_png": "Native RGB PNG",
    "matched512_png": "512 PNG",
    "matched512_jpeg90": "512 JPEG Q90",
    "matched512_jpeg70": "512 JPEG Q70",
    "matched256_jpeg70": "256 JPEG Q70",
    "matched512_webp80": "512 WebP Q80",
}


def load(name):
    return json.loads((ROOT / name).read_bytes())


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2), encoding="utf-8", newline="\n")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    result, probes, recovery = (
        load("results.json"),
        load("adversarial-results.json"),
        load("recovery-results.json"),
    )
    rows = result["observations"]
    conditions = list(NAMES)
    summaries, comparisons = [], []
    for condition in conditions:
        selected = [r for r in rows if r["condition"] == condition]
        assert len(selected) == 16 and all(r["raw_logit"] is not None for r in selected)
        labels = np.array([r["label"] for r in selected])
        scores = np.array([r["sigmoid_score"] for r in selected])
        auc = float(roc_auc_score(labels, scores))
        pauc = float(roc_auc_score(labels, scores, max_fpr=0.05))
        exported = result["benchmarks"][condition]["metrics"]
        comparisons.append(
            {
                "condition": condition,
                "auroc_absolute_error": abs(auc - exported["auroc"]),
                "pauc_absolute_error": abs(pauc - exported["standardized_pauc_5pct"]),
            }
        )
        positive, negative = scores[labels == 1], scores[labels == 0]
        rng = np.random.default_rng(1729)
        pos = positive[rng.integers(0, 8, (2000, 8))]
        neg = negative[rng.integers(0, 8, (2000, 8))]
        boot = ((pos[:, :, None] > neg[:, None, :]) + 0.5 * (pos[:, :, None] == neg[:, None, :])).mean(
            axis=(1, 2)
        )
        diagnostic = result["diagnostic_thresholds"][condition]["0.5"]
        summaries.append(
            {
                "condition": condition,
                "auroc": auc,
                "standardized_pauc_5pct": pauc,
                "stratified_parent_bootstrap_auroc_95": np.quantile(boot, [0.025, 0.975]).tolist(),
                "ai_detected_at_diagnostic_0_5": diagnostic["synthetic_true_positives"],
                "ai_missed_at_diagnostic_0_5": 8 - diagnostic["synthetic_true_positives"],
                "camera_false_flags_at_diagnostic_0_5": diagnostic["authentic_false_positives"],
                "camera_fpr_wilson_95": diagnostic["authentic_fpr_wilson_95"],
                "camera_score_range": [float(negative.min()), float(negative.max())],
                "ai_score_range": [float(positive.min()), float(positive.max())],
                "mean_inference_seconds": exported["inference_seconds"]["mean"],
            }
        )
    max_error = max(max(c["auroc_absolute_error"], c["pauc_absolute_error"]) for c in comparisons)
    assert max_error < 1e-12
    by_key = {(r["parent_id"], r["condition"]): r for r in rows}
    parents = sorted({r["parent_id"] for r in rows})
    native_deltas = [
        abs(by_key[p, "preserved_source"]["raw_logit"] - by_key[p, "native_rgb_png"]["raw_logit"])
        for p in parents
    ]
    assert max(native_deltas) <= 1e-5
    deep = []
    for parent in parents:
        analysis = load("analyses/" + parent + "__native_rgb_png.json")
        sensitivity = next(
            f["value"] for f in analysis["findings"] if f["claim_type"] == "PROCESSING_SENSITIVITY"
        )
        baseline = sensitivity["rows"][0]["sigmoid_score"] >= 0.5
        deep.append(
            {
                "parent_id": parent,
                "max_absolute_logit_delta": sensitivity["max_absolute_raw_logit_delta"],
                "diagnostic_0_5_flip_views": sum(
                    (r["sigmoid_score"] >= 0.5) != baseline for r in sensitivity["rows"][1:]
                ),
                "rows": sensitivity["rows"],
            }
        )
    baseline_verdicts = dict(
        Counter(r["verdict"]["code"] for r in rows if r["condition"] != "preserved_source")
    )
    original_verdicts = dict(
        Counter(r["verdict"]["code"] for r in rows if r["condition"] == "preserved_source")
    )
    validation = {
        "software_checks": {
            "passed": sum(c["passed"] for c in result["checks"]),
            "failed": sum(not c["passed"] for c in result["checks"]),
        },
        "adversarial_checks": {"passed": probes["software_passed"], "failed": probes["software_failed"]},
        "recovery_checks": {
            "passed": sum(c["passed"] for c in recovery["checks"]),
            "failed": sum(not c["passed"] for c in recovery["checks"]),
        },
        "sklearn_version": sklearn.__version__,
        "metric_crosscheck": comparisons,
        "max_absolute_metric_error": max_error,
        "preserved_vs_metadata_stripped_max_absolute_logit_delta": max(native_deltas),
        "normalized_verdicts": baseline_verdicts,
        "preserved_verdicts": original_verdicts,
    }
    regression = load("regression-results.json")
    cleanup = load("cleanup-results.json")
    validation["regressions"] = regression
    validation["cleanup"] = {"passed": cleanup["passed"], "failed": cleanup["failed"]}
    # Strengthen the original renderer check: verify every sampled PDF excludes both disposable keys.
    from pypdf import PdfReader

    private = load("private-state.json")
    pdfs = sorted((ROOT / "reports").glob("*/report.pdf"))
    assert len(pdfs) == 13
    for pdf in pdfs:
        text = "\n".join(page.extract_text() for page in PdfReader(pdf).pages)
        assert all(private[name]["token"] not in text for name in ("owner", "other"))
    validation["consumer_pdfs_token_exclusion"] = {"passed": len(pdfs), "failed": 0}
    write(
        "summary.json",
        {
            "scope": result["scope"],
            "plan_sha256": result["plan_sha256"],
            "prepared_sha256": result["prepared_sha256"],
            "model": result["model_card"],
            "conditions": summaries,
            "validation": validation,
            "deep_sensitivity": deep,
        },
    )
    write("observations.json", rows)
    write("diagnostic-thresholds.json", result["diagnostic_thresholds"])
    write("adversarial-results.json", probes)
    write("recovery-results.json", recovery)
    write("software-checks.json", result["checks"])
    write("regression-results.json", regression)
    write("cleanup-results.json", cleanup)
    shutil.copyfile(ROOT / "plan.json", OUT / "frozen-plan.json")
    source_records = [{k: v for k, v in r.items() if k != "path"} for r in load("camera-sources.json")]
    generation = [{k: v for k, v in r.items() if k != "path"} for r in load("generation-receipts.json")]
    write("source-ledger.json", {"camera": source_records, "generation": generation})
    for file in (ROOT / "benchmarks").glob("*.json"):
        target = OUT / "benchmarks" / file.name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(file, target)
    with (OUT / "scores.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "image_id",
                "parent_id",
                "label",
                "condition",
                "sha256",
                "status",
                "raw_logit",
                "sigmoid_score",
            ],
        )
        writer.writeheader()
        writer.writerows({k: r[k] for k in writer.fieldnames} for r in rows)

    lines = [
        "# OriginScope real-model evaluation - 16 November 2026",
        "",
        "The application completed this local campaign without failed software checks. CF-224 did not demonstrate reliable AI-versus-camera classification under common recompression. Do not release a binary origin claim from this detector.",
        "",
        "Eight newly generated AI images and eight documented camera photographs were frozen before scoring. Six processing conditions give 96 repeated observations; 16 untouched source files give 112 total analyses. There are only 16 parent images, not 112 independent samples. Six real checkpoint benchmark runs produced 96 predictions; 16 Deep analyses added three diagnostic views each. No training, model changes or fitted thresholds occurred.",
        "",
        "## Detector results",
        "",
        "Threshold 0.5 below is predeclared, uncalibrated and diagnostic only. It is not the production verdict policy. Higher sigmoid response means a stronger synthetic model response, not probability of AI origin.",
        "",
        "| Processing | AUROC | pAUC at 5% FPR | AI detected / 8 | AI missed / 8 | Camera false flags / 8 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for s in summaries:
        lines.append(
            f"| {NAMES[s['condition']]} | {s['auroc']:.3f} | {s['standardized_pauc_5pct']:.3f} | {s['ai_detected_at_diagnostic_0_5']} | {s['ai_missed_at_diagnostic_0_5']} | {s['camera_false_flags_at_diagnostic_0_5']} |"
        )
    lines += [
        "",
        "AUROC measures ranking: 0.5 is chance ranking and 1.0 is perfect ranking on this set. Standardized partial AUROC uses the McClish/sklearn convention. With eight cameras the empirical FPR step is 12.5%, so a 5% FPR region is interpolation, not an observed operating point. Zero observed false flags still has a Wilson 95% upper bound of 32.4%. Parent bootstrap intervals in summary.json are descriptive and do not repair selection bias or possible training overlap.",
        "",
        "## Actual product verdicts",
        "",
        f"Normalized inputs: {baseline_verdicts}. Preserved source files: {original_verdicts}. All 96 normalized inputs were inconclusive. The eight preserved generated files carried signed generative declarations. These are credential-based statements, not successful threshold classifications by CF-224. Stripping metadata preserved raw logits within {max(native_deltas):.2g} but removed those declarations.",
        "",
        "The adversarial camera photo with a valid, untrusted, false AI declaration received AI_GENERATION_DECLARED with signer trust UNTRUSTED. That behavior matches the scoped policy, but demonstrates why a signed declaration must never be marketed as independently verified image origin. Editable AI metadata remains unverified; invalid signatures do not qualify as valid declarations.",
        "",
        "## Software and reports",
        "",
        f"Main campaign: {validation['software_checks']}. Adversarial probes: {validation['adversarial_checks']}. OS-killed claimant recovery with real replacement-model inference: {validation['recovery_checks']}. Independent scikit-learn {sklearn.__version__} metric replay maximum difference: {max_error:.3g}. All 96 per-image/benchmark raw logits agreed within 1e-5. All 112 originals were re-downloaded and hash-checked after analysis. Twelve fixed consumer report bundles passed hash/reference/structure checks; a thirteenth shows the misleading signed-camera declaration. All 13 PDFs exclude disposable campaign keys.",
        "",
        "Adversarial coverage includes malformed, truncated, oversized, decompression-bomb and animated inputs; concurrent idempotency; capability and owner isolation; rejected dataset leakage/confounds; cancellation; editable declarations; false signed declarations; signature tampering and revoked keys. Individual checks and outcomes are exported; these counts are not detection accuracy.",
        "",
        "The recovery probe initially misconfigured its replacement lease to one second; model startup correctly outlived the lease and its result was fenced. The corrected probe uses the normal 120-second replacement lease. The original incomplete isolated run is retained locally; this is not counted as a successful model run.",
        "",
        "## Limits and release decision",
        "",
        "One generator tool with undisclosed model version, eight images per class, convenience camera samples and possible detector-training exposure prevent any independent generalization or certified accuracy claim. Processing variants and Deep views share parents. Historical photo documentation supports test labels, not independent sensor attestation. Latencies describe this local CPU campaign, not production p95, concurrent load or cross-machine reproducibility. AUC bootstrap intervals are conditional on this sample. No calibration dataset, sealed independent holdout or supported production decision threshold exists.",
        "",
        "Keep the evidence workbench and human-readable, scoped findings. Binary AI/not-AI detection remains unqualified. Before promotion, obtain a licensed, multi-generator, camera-diverse dataset with parent-level sealed splits; predeclare operating costs and thresholds; validate external generators and editing chains; test subgroup FPR/recall with adequate sample sizes. Do not fit decisions to this campaign.",
        "",
        "## Sources and reproducibility",
        "",
        "[Camera documentation and rights](https://scikit-image.org/docs/stable/api/skimage.data.html), [frozen upstream registry](https://github.com/scikit-image/scikit-image/blob/v0.26.0/src/skimage/data/_registry.py), [official CF-224 checkpoint](https://huggingface.co/OwensLab/commfor-model-224), [scikit-learn AUROC convention](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html). Exact camera URLs/hashes/rights, controlled generation receipts and prompts are in source-ledger.json and frozen-plan.json. AI generation was authorized through the built-in image generator; eight first valid outputs were retained without aesthetic culling. Generation cannot be reproduced bit-for-bit; preserve the original bytes and receipts locally.",
        "",
        f"Frozen plan SHA-256: `{result['plan_sha256']}`. Prepared manifest SHA-256: `{result['prepared_sha256']}`. Checkpoint SHA-256: `{result['model_card']['weights_sha256']}`.",
        "",
        "Run scripts.image_campaign_plan, scripts.image_campaign_assets download/prepare, scripts.image_campaign_run, scripts.image_campaign_probes, scripts.image_campaign_recovery, then scripts.image_campaign_report with appropriate local environments. Generation is a separate tool step between download and prepare. Plan/prepare refuse overwrites; the live campaign resumes only while its disposable keys remain valid. Start a fresh ignored campaign directory for a new run. Replay exported benchmarks using `python -m scripts.recompute_benchmark <export.json>`. Raw images, capability keys, embedded-image report JSON and image-bearing consumer PDFs stay under ignored .data; the shareable evaluation PDF contains vector charts and text only.",
    ]
    lines += [
        "",
        "## Final regression and cleanup receipt",
        "",
        "Full opt-in real-model backend: 94 passed, no skips (114.58s). Browser workflows at four viewport widths with EXPECT_CF224=1: 8 passed (42.3s). Ruff, OpenAPI export, TypeScript regeneration/typecheck and both environment pip checks passed. No production/UI code changed; production build was not repeated for evaluation-only scripts and receipts. Initial backend run had 90 passes and four opt-in skips; initial browser run had eight incorrect no-model expectation failures. These configuration failures are preserved in regression-results.json, separate from corrected runs. Starlette/httpx and pytest-asyncio deprecation warnings remain.",
        "",
        f"Campaign cleanup: {cleanup['passed']} passed, {cleanup['failed']} failed. Disposable API dataset/case/image grants removed and only campaign owner keys revoked; local source bytes and downloaded consumer reports retained under ignored .data. Shared-object physical erasure is not claimed. Four evaluation PDF pages and two representative consumer cover pages were visually inspected; all 13 consumer PDFs were checked for campaign-key exclusion.",
    ]
    (OUT / "EVALUATION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    styles = getSampleStyleSheet()
    styles["BodyText"].fontSize = 9
    styles["BodyText"].leading = 13
    story = []

    def para(text, style="BodyText"):
        story.append(Paragraph(escape(text), styles[style]))
        story.append(Spacer(1, 7))

    def table(data, widths=None):
        value = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
        value.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17354b")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eff4f7"), colors.white]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        story.append(value)
        story.append(Spacer(1, 10))

    para("OriginScope | Real-model evaluation", "Title")
    para("16 November 2026 - Local development challenge", "Heading2")
    para(
        "VERDICT: software checks passed; reliable binary image-origin detection is not established.",
        "Heading2",
    )
    para(
        "The real, pinned CF-224 checkpoint ran on newly generated images and documented photographs. JPEG recompression substantially weakened its ranking and caused it to miss most or all AI samples at a diagnostic cutoff. The app correctly keeps an uncalibrated detector response separate from origin verdicts."
    )
    para(
        "16 parents: 8 generated + 8 camera. Six processing conditions, 112 full analyses, 96 benchmark predictions and 16 Deep analyses. Repeated views are not independent samples."
    )
    table(
        [["Condition", "AUROC", "AI missed / 8", "Camera flags / 8"]]
        + [
            [
                NAMES[s["condition"]],
                f"{s['auroc']:.3f}",
                str(s["ai_missed_at_diagnostic_0_5"]),
                str(s["camera_false_flags_at_diagnostic_0_5"]),
            ]
            for s in summaries
        ],
        [155, 65, 105, 115],
    )
    para(
        "Misses and false flags use the frozen 0.5 diagnostic cutoff, not a released decision threshold. A sigmoid score is not an AI probability. AUROC 0.5 means chance ranking; 1.0 means perfect ranking on these samples."
    )
    para(
        "Practical example: matched 512px JPEG Q90 missed all 8 generated images at this cutoff. A low detector response therefore cannot safely be presented as 'real photo'."
    )
    para(
        "Small-sample warning: zero false flags among eight photographs still allows a Wilson 95% upper FPR bound of 32.4%. This set cannot establish a low false-positive operating point."
    )
    story.append(PageBreak())
    para("How processing changed each image", "Title")
    para(
        "Each row is one parent. Cells show the model's sigmoid response (0 to 1). Blue intensity encodes response magnitude only; it does not mean a correct verdict. PNG0 is native RGB; all other labels give target size and encoding. No production AI/camera bands are implied."
    )
    drawing = Drawing(470, 375)
    short = ["PNG0", "PNG512", "J90/512", "J70/512", "J70/256", "WP80/512"]
    for col, label in enumerate(short):
        drawing.add(String(137 + 51 * col, 354, label, fontSize=8))
    for index, parent in enumerate(parents):
        y = 331 - index * 20
        drawing.add(String(0, y + 5, parent, fontSize=8))
        for col, condition in enumerate(conditions):
            score = by_key[parent, condition]["sigmoid_score"]
            drawing.add(
                Rect(
                    132 + 51 * col,
                    y,
                    49,
                    18,
                    fillColor=colors.Color(0.92 - score * 0.65, 0.96 - score * 0.48, 1 - score * 0.22),
                    strokeColor=colors.white,
                )
            )
            drawing.add(
                String(
                    140 + 51 * col,
                    y + 5,
                    f"{score:.3f}",
                    fontSize=8,
                    fillColor=colors.white if score > 0.65 else colors.black,
                )
            )
    story.append(drawing)
    para(
        f"Deep diagnostics: {sum(r['diagnostic_0_5_flip_views'] for r in deep)} transformed views crossed diagnostic 0.5 relative to their parent. Each parent has only three derived views. This measures processing sensitivity, not three new votes about origin."
    )
    para(
        "Raw logits, scores, source hashes and parent IDs are available in scores.csv and observations.json. Exact Deep recipes and per-view measurements are in summary.json."
    )
    story.append(PageBreak())
    para("Verdicts, references and trust", "Title")
    para(
        f"All 96 normalized inputs: INCONCLUSIVE. Preserved originals: {original_verdicts}. The eight AI declarations came from embedded signed metadata in generated originals; they were not model classifications."
    )
    para(
        "Viewpoint 1 - the investigator: the model can prioritize a review, but does not establish camera capture or AI generation. Preserved and metadata-stripped sources had matching raw logits within 1e-5 while credential verdicts changed."
    )
    para(
        "Viewpoint 2 - the lay reader: 'AI generation declared' means that a signer made that statement. It is a scoped credential result. A signed statement from an untrusted source can be false."
    )
    para(
        "Controlled counterexample: we signed a documented camera photograph with an intentionally false generative declaration. Its signature was valid but its signer untrusted. The app reported AI_GENERATION_DECLARED and UNTRUSTED. Do not reinterpret this as proof that the camera photograph was generated."
    )
    para(
        "Viewpoint 3 - the engineer: all six benchmark metric exports matched independent scikit-learn calculations within 1e-12. Same-input per-image and benchmark model outputs matched within 1e-5. Such consistency establishes implementation agreement, not real-world accuracy."
    )
    table(
        [
            ["Validation", "Passed", "Failed"],
            [
                "Campaign checks",
                str(validation["software_checks"]["passed"]),
                str(validation["software_checks"]["failed"]),
            ],
            ["Adversarial checks", str(probes["software_passed"]), str(probes["software_failed"])],
            [
                "Actual killed-claimant recovery",
                str(validation["recovery_checks"]["passed"]),
                str(validation["recovery_checks"]["failed"]),
            ],
            ["Consumer PDF token exclusion", "13", "0"],
        ],
        [280, 70, 70],
    )
    para(
        "Coverage: input rejection, concurrent idempotency, owner/capability isolation, immutable originals, dataset QA rejection, cancellation, malformed signatures, editable declarations, revoked keys, report bundles and actual worker lease recovery. Consumer report files remain local because they embed test photographs."
    )
    para(
        "Recovery harness correction: an initial one-second replacement lease expired during model startup. Its fenced incomplete result was not counted as a pass. The corrected replacement used the normal 120-second lease and real model inference."
    )
    para(
        "Full real-model backend: 94 tests passed, no skips. Browser: 8 workflows passed at four widths. Ruff, contracts, TypeScript and both dependency checks passed. Initial regression runs used incorrect opt-in flags; corrected results and warnings are preserved separately. Disposable campaign cleanup: 235 checks passed."
    )
    story.append(PageBreak())
    para("Scope and reproducibility", "Title")
    para("Release recommendation", "Heading2")
    para(
        "Retain the evidence workbench with scoped, human-readable findings. Keep binary detector verdicts unqualified until licensed external data, sealed parent-level splits and predeclared operating thresholds pass adequate FPR/recall validation. Do not tune to these 16 parents."
    )
    para(
        "Limits: one generation tool with undisclosed model version; eight images per class; convenience historical camera samples that may overlap detector training; no independent sensor attestation; correlated processing variants; local CPU timing only. This is a development challenge, not certification or representative accuracy."
    )
    para("Source ledger", "Heading2")
    for source in source_records:
        para(source["id"] + ": " + source["rights"])
    para("Primary references", "Heading2")
    for ref in [
        "Camera documentation: https://scikit-image.org/docs/stable/api/skimage.data.html",
        "Frozen registry: github.com/scikit-image/scikit-image (v0.26.0, src/skimage/data/_registry.py)",
        "Checkpoint: https://huggingface.co/OwensLab/commfor-model-224",
        "Metric convention: scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html",
    ]:
        para(ref)
    para(
        "See EVALUATION.md for the frozen plan and checkpoint hashes, replay commands, independent metric checks and complete limits. source-ledger.json records rights and generation receipts; summary.json records confidence intervals. No raw images, keys or checkpoint bytes are embedded in this evaluation document."
    )

    def footer(canvas, doc):
        canvas.setFont("Helvetica", 8)
        canvas.drawString(43, 28, "OriginScope | Development-only evaluation | 16 parents")
        canvas.drawRightString(565, 28, str(doc.page))

    SimpleDocTemplate(
        str(OUT / "EVALUATION.pdf"),
        pagesize=(612, 792),
        rightMargin=43,
        leftMargin=43,
        topMargin=40,
        bottomMargin=43,
    ).build(story, onFirstPage=footer, onLaterPages=footer)
    # Git stores LF text. Freeze the same bytes on Windows before computing the receipt.
    for artifact in OUT.rglob("*"):
        if artifact.is_file() and artifact.suffix in (".json", ".csv", ".md"):
            artifact.write_bytes(artifact.read_bytes().replace(b"\r\n", b"\n"))
    # Receipt covers final artifact bytes; never includes private state or raw pictures.
    write(
        "artifact-hashes.json",
        {
            str(p.relative_to(OUT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in OUT.rglob("*")
            if p.is_file() and p.name != "artifact-hashes.json"
        },
    )
    print(
        json.dumps(
            {
                "conditions": summaries,
                "validation": validation,
                "pdf_pages": len(PdfReader(OUT / "EVALUATION.pdf").pages),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    run()
