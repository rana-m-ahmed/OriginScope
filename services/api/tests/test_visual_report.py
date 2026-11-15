import base64
import hashlib
import io

import pytest
from PIL import Image

from services.api.app.interpretation import review
from services.worker.reporting.reader import flags, picture

from .test_interpretation import finding


def test_reader_flags_do_not_invent_contrast_or_model_thresholds():
    observations = [
        finding("MODEL_ORIGIN_SIGNAL", {"raw_logit": 100, "sigmoid_score": 1.0}),
        finding("IMAGE_STRUCTURE", {"sample_statistics": {"luminance_stddev": 0}}, identifier="contrast"),
        finding("METADATA_DECLARED", {"fields": {}}, identifier="metadata"),
    ]
    assert flags({}, review(observations, [])) == []


@pytest.mark.parametrize("validation,expected", [("VALID", "RED"), ("INVALID", None)])
def test_reader_red_flag_requires_valid_signed_generative_assertion(validation, expected):
    value = {
        "presence": "PRESENT",
        "validation": validation,
        "trust": "UNTRUSTED",
        "assertions": [
            {
                "actions": [
                    {
                        "digitalSourceType": "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"
                    }
                ]
            }
        ],
    }
    observations = [finding("PROVENANCE_PRESENCE", value)]
    result = flags({"findings": observations}, review(observations, []))
    assert ([r["color"] for r in result]) == ([expected] if expected else [])
    if result:
        assert "untrusted" in result[0]["detail"].lower()


def test_embedded_report_picture_is_hashed_bounded_and_never_a_url():
    stream = io.BytesIO()
    Image.new("RGB", (20, 10), "navy").save(stream, format="JPEG")
    raw = stream.getvalue()
    value = {
        "encoding": "base64-jpeg",
        "data": base64.b64encode(raw).decode(),
        "sha256": hashlib.sha256(raw).hexdigest(),
    }
    assert picture({"display_image": value}).size == (20, 10)
    with pytest.raises(ValueError, match="HASH_MISMATCH"):
        picture({"display_image": {**value, "sha256": "0" * 64}})
    with pytest.raises(ValueError, match="INVALID_REPORT_IMAGE"):
        picture({"display_image": {"encoding": "https", "data": "https://example.com/image.jpg"}})
    assert picture({}) is None
