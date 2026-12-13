import io
import json
import zlib

import pytest
from PIL import Image
from PIL.PngImagePlugin import PngInfo

from services.worker.forensics.generator_traces import scan

IPTC = "http://cv.iptc.org/newscodes/digitalsourcetype/"
A1111 = "zebrafinch lighthouse\nNegative prompt: blurry\nSteps: 30, Sampler: DPM++ 2M, CFG scale: 7, Seed: 42, Size: 512x512"


def png(path, **text):
    info = PngInfo()
    for key, value in text.items():
        info.add_text(key, value)
    Image.new("RGB", (64, 64), (90, 120, 150)).save(path, pnginfo=info)
    return path


def jpeg_with_segment(path, marker, payload):
    buffer = io.BytesIO()
    Image.new("RGB", (64, 64), (10, 20, 30)).save(buffer, "JPEG", quality=90)
    data = buffer.getvalue()
    segment = b"\xff" + marker + (len(payload) + 2).to_bytes(2, "big") + payload
    path.write_bytes(data[:2] + segment + data[2:])
    return path


def rules(value):
    return {t["rule"] for t in value["traces"]}


def test_stable_diffusion_parameters_are_a_structured_recipe(tmp_path):
    value = scan(png(tmp_path / "a.png", parameters=A1111))
    assert value["format"] == "PNG" and value["structured_recipe"]
    assert "a1111-parameters" in rules(value) and value["generation_traces"] >= 1
    # Prompt text never enters the finding.
    assert "zebrafinch" not in json.dumps(value) and "Seed: 42" not in json.dumps(value)


def test_comfyui_graph_and_compressed_text_are_detected(tmp_path):
    graph = json.dumps({"3": {"class_type": "KSampler", "inputs": {"seed": 1}}})
    value = scan(png(tmp_path / "c.png", prompt=graph))
    assert "comfyui-graph" in rules(value)
    info = PngInfo()
    info.add_text("Software", "Made with Midjourney v7", zip=True)
    Image.new("RGB", (32, 32)).save(tmp_path / "z.png", pnginfo=info)
    value = scan(tmp_path / "z.png")
    assert "midjourney" in rules(value)
    assert value["traces"][0]["location"] == "PNG zTXt:Software"


def test_named_generators_in_jpeg_xmp_and_comment(tmp_path):
    xmp = b"http://ns.adobe.com/xap/1.0/\0<x:xmpmeta><xmp:CreatorTool>Adobe Firefly</xmp:CreatorTool></x:xmpmeta>"
    value = scan(jpeg_with_segment(tmp_path / "x.jpg", b"\xe1", xmp))
    assert value["format"] == "JPEG" and "adobe-firefly" in rules(value)
    value = scan(jpeg_with_segment(tmp_path / "d.jpg", b"\xfe", b"Created with DALL\xc2\xb7E 3"))
    assert "dall-e" in rules(value)


def test_iptc_source_types_separate_generation_from_editing(tmp_path):
    made = scan(png(tmp_path / "g.png", **{"XML:com.adobe.xmp": f"<Iptc4xmpExt:DigitalSourceType>{IPTC}trainedAlgorithmicMedia"}))
    assert made["generation_traces"] == 1 and made["editing_traces"] == 0
    edited = scan(png(tmp_path / "e.png", **{"XML:com.adobe.xmp": f"{IPTC}compositeWithTrainedAlgorithmicMedia"}))
    assert edited["generation_traces"] == 0 and edited["editing_traces"] == 1


def test_aigc_implicit_label(tmp_path):
    label = '<TC260:AIGC>{"Label":"1","ContentProducer":"x"}</TC260:AIGC>'
    value = scan(png(tmp_path / "l.png", **{"XML:com.adobe.xmp": label}))
    assert "aigc-implicit-label" in rules(value)
    clear = scan(png(tmp_path / "n.png", **{"XML:com.adobe.xmp": '<TC260:AIGC>{"Label":"0"}</TC260:AIGC>'}))
    assert clear["generation_traces"] == 0


def test_webp_xmp_chunk(tmp_path):
    path = tmp_path / "w.webp"
    Image.new("RGB", (32, 32)).save(path, "WEBP", xmp=b"<xmp>Stable Diffusion XL</xmp>")
    value = scan(path)
    assert value["format"] == "WEBP" and "stable-diffusion" in rules(value)


@pytest.mark.parametrize(
    "text",
    ["Canon EOS R5 firmware 1.8", "Shot on the runway", "Imagen de la playa", "Adobe Photoshop 26.0",
     "Steps: 30 (but no parameters keyword)", "dallas evening", "Mid journey notes"],
)
def test_camera_and_editor_text_do_not_trigger(tmp_path, text):
    value = scan(png(tmp_path / "p.png", Software=text, Comment=text))
    assert value["traces"] == [] and value["generation_traces"] == 0


def test_pixel_data_is_never_searched(tmp_path):
    # A plain image whose compressed pixels cannot carry metadata strings.
    path = tmp_path / "plain.jpg"
    Image.new("RGB", (64, 64), (1, 2, 3)).save(path, "JPEG")
    data = path.read_bytes()
    path.write_bytes(data[:-2] + b"midjourney" + data[-2:])
    assert scan(path)["traces"] == []


def test_bounded_inflate_and_malformed_chunks(tmp_path):
    bomb = zlib.compress(b"A" * (8 << 20))
    raw = (tmp_path / "base.png")
    Image.new("RGB", (8, 8)).save(raw)
    data = raw.read_bytes()
    body = b"Comment\0\0" + bomb
    chunk = len(body).to_bytes(4, "big") + b"zTXt" + body + zlib.crc32(b"zTXt" + body).to_bytes(4, "big")
    (tmp_path / "bomb.png").write_bytes(data[:33] + chunk + data[33:])
    value = scan(tmp_path / "bomb.png")
    assert value["scanned_metadata_bytes"] <= 8 << 20
    (tmp_path / "trunc.png").write_bytes(data[:33] + b"\x7f\xff\xff\xfftEXt")
    assert scan(tmp_path / "trunc.png")["traces"] == []
    (tmp_path / "bad.bin").write_bytes(b"not an image")
    with pytest.raises(ValueError):
        scan(tmp_path / "bad.bin")
