"""Forensics robustness, privacy, malformed-container, proxy-validation, and DINOv3 preprocessing tests."""

import json
import math
import zlib

import pytest
from PIL import Image
from PIL.PngImagePlugin import PngInfo

from services.api.app.imaging import inspect_image
from services.worker.forensics.container import inspect as inspect_container
from services.worker.forensics.generator_traces import scan as scan_traces
from services.worker.inference.dinov3_lora import _exif_grid_offset, _to_rgb_array, crops_of, tta_boxes
from services.worker.inference.isolated_base import validate_model_result


def _png_bytes(size=(16, 16), mode="RGB"):
    import io

    buf = io.BytesIO()
    Image.new(mode, size).save(buf, "PNG")
    return buf.getvalue()


def test_generator_traces_tracks_corrupt_zlib_and_truncated_chunks_without_leaking(tmp_path):
    raw = _png_bytes()
    # Corrupt zTXt stream inside valid PNG chunk framing
    bad_body = b"Comment\0\0not-valid-zlib-secret-prompt"
    chunk = len(bad_body).to_bytes(4, "big") + b"zTXt" + bad_body + zlib.crc32(b"zTXt" + bad_body).to_bytes(4, "big")
    corrupt_png = tmp_path / "corrupt-ztxt.png"
    corrupt_png.write_bytes(raw[:33] + chunk + raw[33:])
    result = scan_traces(corrupt_png)
    assert result["corrupt_chunks"] == 1
    assert "secret-prompt" not in json.dumps(result)

    # Truncated PNG chunk length
    trunc_png = tmp_path / "trunc.png"
    trunc_png.write_bytes(raw[:33] + b"\x7f\xff\xff\xfftEXt")
    assert scan_traces(trunc_png)["corrupt_chunks"] == 1

    # Truncated JPEG segment length
    trunc_jpg = tmp_path / "trunc.jpg"
    trunc_jpg.write_bytes(b"\xff\xd8\xff\xe1\x00\x20short")
    assert scan_traces(trunc_jpg)["corrupt_chunks"] == 1

    # Truncated WebP chunk
    trunc_webp = tmp_path / "trunc.webp"
    trunc_webp.write_bytes(b"RIFF\x40\x00\x00\x00WEBPXMP \x30\x00\x00\x00abc")
    assert scan_traces(trunc_webp)["corrupt_chunks"] == 1


def test_generator_traces_detects_json_escaped_aigc_and_withholds_matched_text(tmp_path):
    info = PngInfo()
    info.add_text("XML:com.adobe.xmp", r'{\"AIGC\":{\"Label\":\"1\",\"ContentProducer\":\"secret-vendor\"}}')
    info.add_text("parameters", "private prompt canary-token-99\nSteps: 20, Sampler: Euler, Seed: 7")
    path = tmp_path / "escaped.png"
    Image.new("RGB", (32, 32)).save(path, pnginfo=info)
    result = scan_traces(path)
    rules = {row["rule"] for row in result["traces"]}
    assert "aigc-implicit-label" in rules
    assert "a1111-parameters" in rules
    serialized = json.dumps(result)
    assert "secret-vendor" not in serialized
    assert "canary-token-99" not in serialized


def test_container_and_imaging_reject_malformed_and_truncated_files(tmp_path):
    # Valid GIF (unsupported container)
    bad = tmp_path / "bad.gif"
    Image.new("RGB", (4, 4)).save(bad, "GIF")
    with pytest.raises(ValueError, match="UNKNOWN_FILE_SIGNATURE"):
        inspect_container(bad)
    with pytest.raises(ValueError, match="UNSUPPORTED_CONTAINER"):
        inspect_image(str(bad), 1_000_000, 2000)

    # Corrupt RIFF extent in WebP (declared extent 10 < header 12)
    bad_webp = tmp_path / "bad.webp"
    bad_webp.write_bytes(b"RIFF\x02\x00\x00\x00WEBP")
    assert inspect_container(bad_webp)["state"] == "RIFF_EXTENT_INVALID"

    # Truncated JPEG marker
    bad_jpg = tmp_path / "bad.jpg"
    bad_jpg.write_bytes(b"\xff\xd8\xff\xe1\x01\x00abc")
    assert inspect_container(bad_jpg)["state"] == "JPEG_SEGMENT_EXTENT_INVALID"

    # Valid PNG missing IEND
    raw = _png_bytes()
    no_iend = tmp_path / "no-iend.png"
    no_iend.write_bytes(raw[:-12])
    assert inspect_container(no_iend)["state"] == "MISSING_IEND"


def test_dinov3_preprocessing_helpers_cover_orientations_modes_and_small_images():
    np = pytest.importorskip("numpy")

    # All 8 EXIF orientations return bounded non-negative modulo offsets
    for orient in range(1, 9):
        ox, oy = _exif_grid_offset(orient, 1003, 757, 16)
        assert 0 <= ox < 16 and 0 <= oy < 16
    assert _exif_grid_offset(None, 1003, 757, 16) == (0, 0)
    assert _exif_grid_offset(1, 1003, 757, 16) == (0, 0)
    assert _exif_grid_offset(3, 1003, 757, 16) == (1003 % 16, 757 % 16)

    # Crop alignment & uniqueness
    boxes = tta_boxes(1024, 768, size=256, k=5, align=8)
    assert len(boxes) == 5 and len(set(boxes)) == 5
    for y, x in boxes:
        assert y % 8 == 0 and x % 8 == 0
        assert 0 <= y <= 1024 - 256 and 0 <= x <= 768 - 256

    # Tiny 1x1 reflect pad -> exact 256x256 crops
    tiny = np.full((1, 1, 3), 127, dtype=np.uint8)
    out = crops_of(tiny, size=256, k=5)
    assert out.shape == (1, 256, 256, 3) and out.dtype == np.uint8

    # Image mode conversions
    for mode in ("RGB", "RGBA", "L", "LA", "CMYK", "I;16"):
        img = Image.new(mode, (8, 8))
        arr = _to_rgb_array(img)
        assert arr.shape == (8, 8, 3) and arr.dtype == np.uint8

    pal = Image.new("P", (8, 8))
    pal.info["transparency"] = 0
    assert _to_rgb_array(pal).shape == (8, 8, 3)

    # Float32 images are rejected explicitly
    with pytest.raises(ValueError, match="MODEL_INPUT_INVALID"):
        _to_rgb_array(Image.new("F", (8, 8)))


def test_isolated_detector_result_validation_rejects_bad_payloads():
    logit = 1.25
    score = 1 / (1 + math.exp(-logit))
    valid = {
        "raw_logit": logit,
        "sigmoid_score": score,
        "latency_seconds": 0.12,
        "device": "cpu",
        "precision": "float32",
    }
    assert validate_model_result(valid).sigmoid_score == pytest.approx(score)

    for bad in (
        {**valid, "raw_logit": float("nan")},
        {**valid, "raw_logit": float("inf")},
        {**valid, "sigmoid_score": 0.1},  # inconsistent with logit
        {**valid, "sigmoid_score": 1.2},
        {**valid, "latency_seconds": -0.5},
        {**valid, "device": "cuda"},
        {**valid, "precision": "float16"},
    ):
        with pytest.raises(ValueError):
            validate_model_result(bad)
