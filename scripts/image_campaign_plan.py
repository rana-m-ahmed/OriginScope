"""Predeclare the image challenge before observing model scores; raw images stay in ignored storage."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

SCENES = {
    "astronaut": "A candid color portrait of an entirely fictional adult female spaceflight engineer in an orange pressure suit against a simple muted blue backdrop. Natural uneven skin texture, fine hair and fabric detail, ordinary documentary lighting. No identifiable real person, logos or insignia.",
    "camera": "A black-and-white documentary photograph of a fictional adult man outdoors holding a film camera next to a tripod. Trees and a modest building in the background, natural midday light, ordinary imperfect framing and realistic photographic grain.",
    "chelsea": "A close natural color photograph of a brown tabby cat resting on a textured sofa, looking slightly off camera. Fine whiskers and fur, warm ordinary window light, realistic shallow depth of field, no glamorous studio treatment.",
    "clock": "A grayscale photograph of a simple round wall clock taken with a moving handheld camera, slight horizontal motion blur, uneven room illumination and believable wall texture. A mundane casual snapshot rather than a graphic illustration.",
    "coffee": "A natural color close photograph of a white ceramic coffee cup and saucer holding espresso on a worn wooden cafe counter, a metal spoon beside it. Natural window reflections, small imperfect stains and varied wood texture, believable perspective.",
    "eagle": "A natural wildlife photograph of a golden eagle head and upper body, sharp curved beak and layered brown feathers, softly blurred outdoor background, ordinary available daylight. Realistic animal anatomy and fine detail.",
    "grass": "A close overhead black-and-white photographic texture of a dense patch of ordinary uneven grass. Many overlapping narrow blades, some dry pieces and natural shadows. Camera-like depth of field, no repeated geometric pattern, no illustration.",
    "rocket": "A distant color documentary photograph of a generic orbital rocket lifting off near a coastal launchpad at dusk. Realistic exhaust plume, smoke, industrial structures and ordinary atmospheric haze; believable casual telephoto framing. No real-company logos or readable text.",
}


def main():
    root = Path(".data/rigorous-campaign-20261116")
    root.mkdir(parents=True, exist_ok=True)
    prompts = {
        name: "Use case: photorealistic-natural. Generate one new fully AI-created square image for a controlled forensic test. "
        + scene
        + " Single picture, no collage, no border, no captions, no visible watermark or AI-origin labels. Aim for a plausible photograph, not a rendered diagram."
        for name, scene in SCENES.items()
    }
    plan = {
        "schema": "originscope-image-campaign-v1",
        "frozen_at": datetime.now(UTC).isoformat(),
        "role": "DEVELOPMENT",
        "parent_count": 16,
        "class_counts": {"camera": 8, "generated": 8},
        "camera_source": "scikit-image v0.26.0 registry and documented CC0/public-domain camera photographs",
        "camera_names": list(SCENES),
        "ai_prompts": prompts,
        "conditions": [
            "native_rgb_png",
            "matched512_png",
            "matched512_jpeg90",
            "matched512_jpeg70",
            "matched256_jpeg70",
            "matched512_webp80",
        ],
        "normalization": "Encoded raster RGB; no EXIF transpose, matching native detector semantics. Matched conditions use centered Lanczos ImageOps.fit. Metadata omitted from normalized outputs; preserved native files tested separately.",
        "primary_metrics": [
            "AUROC",
            "standardized pAUC at max FPR 0.05",
            "class score distributions",
            "source/parent failure cases",
            "verdict coverage and assertion correctness",
        ],
        "diagnostic_thresholds": [0.1, 0.5, 0.9],
        "threshold_scope": "Test-only sensitivity summaries; never calibration, threshold selection or production verdict changes.",
        "inference": "Actual qualified CF224 via application worker, benchmark API and per-image Quick/Deep analysis; no mocked scores.",
        "report_sampling": "One AI and one camera report per condition; plus an adversarial declaration report. Fixed IDs before score inspection; inspect highest-risk anomalies additionally without treating them as representative.",
        "adversarial_and_system": [
            "wrong/missing/revoked tokens",
            "exact duplicate and cross-role leakage",
            "conflicting labels",
            "unsupported/corrupt/oversized/animated files",
            "misleading editable source tags",
            "valid/untrusted/invalid signed declarations",
            "concurrent uploads and idempotent retries",
            "queued cancellation",
            "partial input disappearance",
            "child timeout/output guards",
            "original/preview custody",
            "PDF/JSON/ZIP reference and hash verification",
            "cross-owner privacy",
            "delete and retention behavior",
        ],
        "limits": [
            "Small, deliberately paired convenience challenge; not a representative independent benchmark",
            "One freshly generated tool family; exact underlying model version not exposed",
            "Common historical camera samples may overlap detector training; ancestry remains unverified",
            "Variants share 16 parents; never count variants as independent images",
            "No training, calibration, threshold fitting or model changes after observing results",
            "No raw images or access keys committed",
        ],
    }
    encoded = json.dumps(plan, indent=2, sort_keys=True).encode()
    with (root / "plan.json").open("xb") as handle:
        handle.write(encoded)
    (root / "plan.sha256").write_text(hashlib.sha256(encoded).hexdigest() + "\n")
    print("Frozen plan", hashlib.sha256(encoded).hexdigest())


if __name__ == "__main__":
    main()
