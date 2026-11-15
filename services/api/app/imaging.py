"""Runs in a spawned child so malformed decoders cannot block an API worker forever.

This is timeout isolation, not a complete OS security sandbox. Public hosting remains gated.
"""

import io
import warnings
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}


def inspect_image(path: str, max_pixels: int, max_dimension: int) -> tuple[dict, bytes]:
    Image.MAX_IMAGE_PIXELS = max_pixels
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        try:
            with Image.open(path) as image:
                if image.format not in FORMATS:
                    raise ValueError("UNSUPPORTED_CONTAINER")
                width, height = image.size
                if width * height > max_pixels or max(width, height) > max_dimension:
                    raise ValueError("PIXEL_LIMIT")
                if getattr(image, "n_frames", 1) != 1:
                    raise ValueError("ANIMATED_IMAGE_UNSUPPORTED")
                facts = {"media_type": FORMATS[image.format], "width": width, "height": height}
                image.verify()
            with Image.open(path) as image:
                image.load()
                raster = ImageOps.exif_transpose(image).convert("RGB")
                raster.thumbnail((1280, 1280))
                # New raster excludes all user EXIF/XMP/ICC data.
                clean = Image.new("RGB", raster.size)
                clean.paste(raster)
                output = io.BytesIO()
                clean.save(output, format="JPEG", quality=85)
            return facts, output.getvalue()
        except (UnidentifiedImageError, OSError, SyntaxError) as exc:
            raise ValueError("INVALID_IMAGE") from exc
        except (Image.DecompressionBombWarning, Image.DecompressionBombError) as exc:
            raise ValueError("PIXEL_LIMIT") from exc


def main():
    import json
    import sys

    try:
        facts, preview = inspect_image(sys.argv[1], int(sys.argv[3]), int(sys.argv[4]))
        Path(sys.argv[2]).write_bytes(preview)
        print(json.dumps(facts))
    except ValueError as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)


if __name__ == "__main__":
    main()
