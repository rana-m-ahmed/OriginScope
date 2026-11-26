"""Run optional CPU measurements in the same bounded child mechanism as other parsers."""

import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

METHODS = {
    "jpeg_coefficients": ("jpeglib", "1.0.2", "jpeg-coefficients-v4"),
    "copy_move": ("opencv-python-headless", "5.1.0.95", "geometric-correspondence-v3"),
}


LEGACY_RECIPES = {
    "jpeg_coefficients": ("jpeg-coefficients-v2", "jpeg-coefficients-v3"),
    "copy_move": ("geometric-correspondence-v1", "geometric-correspondence-v2"),
}


def supports(name, recipe):
    return recipe in (METHODS[name][2], *LEGACY_RECIPES[name])


def installed(distribution, expected):
    try:
        return version(distribution) == expected
    except PackageNotFoundError:
        return False


def main():
    name, path, *requested = sys.argv[1:]
    recipe = requested[0] if requested else METHODS[name][2]
    if not supports(name, recipe):
        raise ValueError("Unknown CPU research recipe")
    if name == "jpeg_coefficients":
        from .compression import inspect
    elif name == "copy_move":
        from .copy_move import inspect
    else:
        raise ValueError("Unknown CPU research method")
    result = inspect(
        Path(path), legacy=recipe == LEGACY_RECIPES[name][0], reliability=recipe == METHODS[name][2]
    )
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
