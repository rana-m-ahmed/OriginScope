"""Dispatch frozen CPU methods and the current bounded research recipes."""

import json
import sys
from pathlib import Path

from PIL import Image

from . import deep_cpu

METHODS = {
    name: (*base[:2], recipe)
    for (name, recipe), base in (
        (("jpeg_coefficients", "jpeg-coefficients-v5"), deep_cpu.METHODS["jpeg_coefficients"]),
        (("copy_move", "geometric-correspondence-v4"), deep_cpu.METHODS["copy_move"]),
    )
}


def supports(name, recipe):
    return recipe == METHODS[name][2] or deep_cpu.supports(name, recipe)


def jpeg_observation(path):
    from .compression import inspect
    from .grid_evidence import corroborate, local_grids

    result = inspect(path, reliability=True)
    if "unavailable_reason" in result:
        return result
    windows = local_grids(path)
    result["shifted_grid_assessment"] = corroborate(
        result["shifted_grid_assessment"], result["shifted_grid_probe"], windows
    )
    result["boundary_measurements"] = windows
    result["historical_claims"] = {
        "current_encoding": "JPEG",
        "aligned_double_compression": "HYPOTHESIS_MEASUREMENTS_ONLY",
        "nonaligned_double_compression": "INCONCLUSIVE",
        "local_grid_inconsistency": "UNQUALIFIED",
        "absolute_crop_distance": "REFERENCE_REQUIRED",
        "local_manipulation": "UNDETERMINED",
    }
    return result


def copy_observation(path):
    from .copy_move import inspect, same_region_pair

    result = inspect(path, reliability=True)
    with Image.open(path) as image:
        result["exif_orientation"] = image.getexif().get(274, 1)
        if len(result["region_pairs"]) >= 3:
            status = "CANDIDATE_LIMIT_REACHED"
        elif max(image.size) > 1200 or image.width * image.height > 1_000_000:
            status = "NATIVE_WARP_SIZE_LIMIT"
        else:
            import numpy as np

            from .local_matches import bounded_matches

            status = "MEASURED"
            extra = bounded_matches(np.asarray(image.convert("L")))
            suppressed = 0
            for candidate in extra:
                if any(same_region_pair(candidate, p) for p in result["region_pairs"]):
                    suppressed += 1
                    continue
                result["region_pairs"].append(candidate)
                if len(result["region_pairs"]) == 3:
                    break
            result["overlapping_patch_candidates_suppressed"] = suppressed
    result["warped_patch_status"] = status
    if result["region_pairs"]:
        result["status"] = "REGION_PAIRS_MEASURED"
    return result


def main():
    name, path, *requested = sys.argv[1:]
    recipe = requested[0] if requested else METHODS[name][2]
    if recipe != METHODS[name][2]:
        return deep_cpu.main()
    function = jpeg_observation if name == "jpeg_coefficients" else copy_observation
    print(json.dumps(function(Path(path)), allow_nan=False))


if __name__ == "__main__":
    main()
