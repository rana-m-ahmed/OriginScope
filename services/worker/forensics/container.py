"""Bounded structural inventory for the three admitted still-image formats."""

import json
import sys
from collections import Counter
from pathlib import Path

RECIPE = "encoded-container-v1"
LIMIT = 2048


def chunks(stream, start, end, *, png):
    tags = Counter()
    position = start
    for _ in range(LIMIT):
        if position == end:
            return tags, "MISSING_IEND" if png else "COMPLETE", position
        if position + 8 > end:
            return tags, "TRUNCATED_CHUNK_HEADER", position
        stream.seek(position)
        header = stream.read(8)
        name = header[4:] if png else header[:4]
        size = int.from_bytes(header[:4], "big") if png else int.from_bytes(header[4:], "little")
        extent = position + 8 + size + (4 if png else size % 2)
        if extent > end:
            return tags, "CHUNK_EXTENT_EXCEEDS_CONTAINER", position
        if any(byte < 32 or byte > 126 for byte in name):
            return tags, "NONPRINTABLE_CHUNK_TYPE", position
        tags[name.decode("ascii")] += 1
        position = extent
        if png and name == b"IEND":
            return tags, "COMPLETE" if size == 0 else "UNEXPECTED_IEND_SIZE", position
    return tags, "INVENTORY_LIMIT", position


def jpeg_headers(stream, end):
    tags = Counter()
    for _ in range(LIMIT):
        if stream.read(1) != b"\xff":
            return tags, "MARKER_BOUNDARY_UNEXPECTED", stream.tell()
        marker = stream.read(1)
        if marker == b"\xff":
            stream.seek(-1, 1)
            continue
        if not marker:
            return tags, "TRUNCATED_MARKER", stream.tell()
        tags[marker.hex().upper()] += 1
        if marker == b"\xd9":
            return tags, "EOI_BEFORE_SCAN", stream.tell()
        if marker in (b"\x00", b"\x01") or 0xD0 <= marker[0] <= 0xD8:
            return tags, "UNEXPECTED_STANDALONE_MARKER", stream.tell()
        raw_length = stream.read(2)
        if len(raw_length) != 2:
            return tags, "TRUNCATED_SEGMENT_LENGTH", stream.tell()
        length = int.from_bytes(raw_length, "big")
        if length < 2 or stream.tell() + length - 2 > end:
            return tags, "JPEG_SEGMENT_EXTENT_INVALID", stream.tell()
        stream.seek(length - 2, 1)
        if marker == b"\xda":
            return tags, "FIRST_SCAN_REACHED", stream.tell()
    return tags, "INVENTORY_LIMIT", stream.tell()


def inspect(path):
    size = path.stat().st_size
    with path.open("rb") as stream:
        header = stream.read(12)
        if header[:8] == b"\x89PNG\r\n\x1a\n":
            kind = "PNG"
            rows, state, stop = chunks(stream, 8, size, png=True)
        elif header[:4] == b"RIFF" and header[8:12] == b"WEBP":
            kind = "WEBP"
            end = 8 + int.from_bytes(header[4:8], "little")
            if not 12 <= end <= size:
                rows, state, stop = {}, "RIFF_EXTENT_INVALID", 12
            else:
                rows, state, stop = chunks(stream, 12, end, png=False)
        elif header[:2] == b"\xff\xd8":
            kind = "JPEG"
            stream.seek(2)
            rows, state, stop = jpeg_headers(stream, size)
        else:
            raise ValueError("UNKNOWN_FILE_SIGNATURE")
    return {
        "format": kind,
        "entries": dict(rows),
        "state": state,
        "scanned_through_byte": stop,
        "trailing_bytes": size - stop if state == "COMPLETE" else None,
        "scope": "Bounded PNG/WebP chunk headers or JPEG markers through the first scan. No embedded payload extraction.",
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1]))))
