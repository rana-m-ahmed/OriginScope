"""Bounded scan of metadata containers for generator recipes, names and AI-source labels.

Only metadata segments are read: PNG text/eXIf/XMP chunks, JPEG APPn/COM segments before the first
scan, and WebP EXIF/XMP chunks. Pixel data is never searched. Matched text is never echoed; findings
carry rule identifiers and container locations only, so prompts and captions stay private.
Every trace is an editable declaration. It can be removed, copied or forged.
"""

import json
import re
import sys
import zlib
from pathlib import Path

RECIPE = "generator-traces-v1"
CHUNK_LIMIT = 4096
SEGMENT_BYTES = 1 << 20
TOTAL_BYTES = 8 << 20
INFLATE_BYTES = 1 << 20

IPTC = rb"cv\.iptc\.org/newscodes/digitalsourcetype/"

# Structured generation recipes written by generator front ends. Cameras and editors do not emit these.
RECIPES = (
    ("a1111-parameters", "Stable Diffusion WebUI generation parameters",
     lambda key, text: key == "parameters" and b"Steps:" in text and (b"Sampler:" in text or b"Seed:" in text)),
    ("comfyui-graph", "ComfyUI generation graph",
     lambda key, text: (key in ("prompt", "workflow") and b"class_type" in text)
     or (key == "workflow" and b'"nodes"' in text and b'"links"' in text)),
    ("invokeai-metadata", "InvokeAI generation metadata",
     lambda key, text: key in ("invokeai_metadata", "invokeai_graph", "sd-metadata", "Dream")),
    ("novelai-parameters", "NovelAI generation parameters",
     lambda key, text: key == "Comment" and b'"sampler"' in text and b'"steps"' in text),
    ("fooocus-parameters", "Fooocus generation parameters",
     lambda key, text: key == "fooocus_scheme" or (key == "parameters" and b'"base_model"' in text)),
)

# Named generator software. Word-bounded, case-insensitive, and limited to unambiguous product names.
NAMES = (
    ("midjourney", rb"midjourney"),
    ("dall-e", rb"dall(?:-|\xc2\xb7|\xb7|\s)?e"),
    ("stable-diffusion", rb"stable[\s_-]?diffusion"),
    ("comfyui", rb"comfyui"),
    ("automatic1111", rb"automatic1111"),
    ("novelai", rb"novelai"),
    ("invokeai", rb"invokeai"),
    ("adobe-firefly", rb"adobe\s?firefly"),
    ("leonardo-ai", rb"leonardo\.ai"),
    ("ideogram", rb"ideogram(?:\.ai)?"),
    ("google-ai", rb"made with google ai"),
    ("openai", rb"openai|chatgpt"),
    ("bing-image-creator", rb"bing image creator"),
    ("microsoft-designer", rb"microsoft designer"),
    ("flux", rb"flux\.1|black forest labs"),
    ("dreamstudio", rb"dreamstudio"),
    ("nightcafe", rb"nightcafe"),
    ("playground-ai", rb"playground\s?ai"),
    ("fooocus", rb"fooocus"),
)
NAME_PATTERNS = [(rule, re.compile(rb"(?<![a-z0-9])(?:" + pattern + rb")(?![a-z0-9])", re.IGNORECASE)) for rule, pattern in NAMES]
AIGC = re.compile(rb"AIGC[\\>\"':=\s]{1,10}[^<]{0,64}Label[\\]?[\"']?\s*[:=]\s*[\\]?[\"']?1", re.DOTALL)


def inflate(data, stats=None):
    try:
        engine = zlib.decompressobj()
        return engine.decompress(data, INFLATE_BYTES)
    except zlib.error:
        if stats is not None:
            stats["corrupt_chunks"] += 1
        return b""


def png_segments(stream, size, stats=None):
    position = 8
    for _ in range(CHUNK_LIMIT):
        if position + 8 > size:
            return
        stream.seek(position)
        header = stream.read(8)
        length, name = int.from_bytes(header[:4], "big"), header[4:]
        if position + 12 + length > size:
            if stats is not None:
                stats["corrupt_chunks"] += 1
            return
        if name in (b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"caBX"):
            data = stream.read(min(length, SEGMENT_BYTES))
            if name == b"eXIf":
                yield "PNG eXIf", "", data
            elif name == b"caBX":
                yield "PNG caBX", "", data
            else:
                keyword, _, rest = data.partition(b"\0")
                key = keyword.decode("latin-1")[:79]
                if name == b"zTXt":
                    rest = inflate(rest[1:], stats)
                elif name == b"iTXt" and len(rest) >= 2:
                    compressed, body = rest[0], rest[2:]
                    body = body.split(b"\0", 2)[-1]
                    rest = inflate(body, stats) if compressed else body
                yield f"PNG {name.decode()}:{key}", key, rest
        if name == b"IEND":
            return
        position += 12 + length


def jpeg_segments(stream, size, stats=None):
    stream.seek(2)
    for _ in range(CHUNK_LIMIT):
        if stream.read(1) != b"\xff":
            return
        marker = stream.read(1)
        while marker == b"\xff":
            marker = stream.read(1)
        if not marker or marker in (b"\xd9", b"\xda"):
            return
        if 0xD0 <= marker[0] <= 0xD8 or marker == b"\x01":
            continue
        raw = stream.read(2)
        if len(raw) != 2:
            if stats is not None:
                stats["corrupt_chunks"] += 1
            return
        length = int.from_bytes(raw, "big")
        if length < 2 or stream.tell() + length - 2 > size:
            if stats is not None:
                stats["corrupt_chunks"] += 1
            return
        start = stream.tell()
        if 0xE0 <= marker[0] <= 0xEF or marker == b"\xfe":
            data = stream.read(min(length - 2, SEGMENT_BYTES))
            label = "COM" if marker == b"\xfe" else f"APP{marker[0] - 0xE0}"
            yield f"JPEG {label}", "", data
        stream.seek(start + length - 2)


def webp_segments(stream, size, stats=None):
    end = min(size, 8 + int.from_bytes(stream.read(4), "little"))
    position = 12
    for _ in range(CHUNK_LIMIT):
        if position + 8 > end:
            return
        stream.seek(position)
        header = stream.read(8)
        name, length = header[:4], int.from_bytes(header[4:], "little")
        if position + 8 + length > end:
            if stats is not None:
                stats["corrupt_chunks"] += 1
            return
        if name in (b"EXIF", b"XMP ", b"C2PA"):
            yield f"WEBP {name.decode().strip()}", "", stream.read(min(length, SEGMENT_BYTES))
        position += 8 + length + (length % 2)


def scan(path: Path) -> dict:
    size = path.stat().st_size
    traces, seen, scanned, credentials = [], set(), 0, False
    stats = {"corrupt_chunks": 0}

    def add(kind, rule, label, location):
        if (rule, location) not in seen:
            seen.add((rule, location))
            traces.append({"kind": kind, "rule": rule, "label": label, "location": location})

    with path.open("rb") as stream:
        header = stream.read(12)
        if header[:8] == b"\x89PNG\r\n\x1a\n":
            kind, segments = "PNG", png_segments(stream, size, stats)
        elif header[:4] == b"RIFF" and header[8:12] == b"WEBP":
            stream.seek(4)
            kind, segments = "WEBP", webp_segments(stream, size, stats)
        elif header[:2] == b"\xff\xd8":
            kind, segments = "JPEG", jpeg_segments(stream, size, stats)
        else:
            raise ValueError("UNKNOWN_FILE_SIGNATURE")
        for location, key, data in segments:
            scanned += len(data)
            if scanned > TOTAL_BYTES:
                break
            if b"c2pa" in data[:4096] and (b"jumb" in data[:4096] or location in ("PNG caBX", "WEBP C2PA")):
                credentials = True
            for rule, label, test in RECIPES:
                if test(key, data):
                    add("GENERATION_RECIPE", rule, label, location)
            for rule, pattern in NAME_PATTERNS:
                if pattern.search(data):
                    add("GENERATOR_NAME", rule, "Named AI image generator in metadata", location)
            for match in re.finditer(IPTC + rb"(compositeWithTrainedAlgorithmicMedia|trainedAlgorithmicMedia)\b", data):
                composite = match.group(1).startswith(b"composite")
                add("AI_EDITING_LABEL" if composite else "AI_SOURCE_LABEL",
                    "iptc-" + match.group(1).decode(),
                    "IPTC digital source type: " + ("edited with generative AI" if composite else "generative AI"),
                    location)
            if AIGC.search(data):
                add("AI_SOURCE_LABEL", "aigc-implicit-label", "AIGC implicit content label (GB 45438-2025)", location)
    generation = [t for t in traces if t["kind"] in ("GENERATION_RECIPE", "GENERATOR_NAME", "AI_SOURCE_LABEL")]
    return {
        "recipe": RECIPE,
        "format": kind,
        "traces": traces,
        "generation_traces": len(generation),
        "editing_traces": sum(t["kind"] == "AI_EDITING_LABEL" for t in traces),
        "structured_recipe": any(t["kind"] == "GENERATION_RECIPE" for t in traces),
        "credential_container_present": credentials,
        "corrupt_chunks": stats["corrupt_chunks"],
        "scanned_metadata_bytes": min(scanned, TOTAL_BYTES),
        "scope": "Metadata containers only; pixel data is not searched. Matched text is withheld for privacy.",
    }


if __name__ == "__main__":
    print(json.dumps(scan(Path(sys.argv[1]))))
