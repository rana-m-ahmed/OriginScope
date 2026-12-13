"""Reader wording and display-space locations for the fifth saved reader format."""

import math


def preview_pair(value):
    """Map the first measured pair from encoded pixels to the oriented display copy."""
    orientation = value.get("exif_orientation")
    pairs = value.get("region_pairs", [])
    if orientation not in range(1, 9) or not pairs:
        return None
    width, height = value["shape"]
    if width <= 0 or height <= 0:
        return None
    boxes = []
    for name in ("region_a", "region_b"):
        x, y, w, h = pairs[0][name]
        if not all(math.isfinite(n) for n in (x, y, w, h)) or not (
            0 <= x < x + w <= width and 0 <= y < y + h <= height
        ):
            return None
        u, v, a, b = x / width, y / height, w / width, h / height
        if orientation in (2, 3, 7, 8):
            u = max(0, 1 - u - a)
        if orientation in (3, 4, 6, 7):
            v = max(0, 1 - v - b)
        if orientation >= 5:
            u, v, a, b = v, u, b, a
        boxes.append({"x": u, "y": v, "width": a, "height": b})
    return boxes


def format_findings(evidence, by_claim):
    priority = {
        "source-record": 0,
        "generator-traces": 1,
        "editable-tags": 3,
        "correspondences": 2,
        "jpeg-coefficients": 2,
        "original-integrity": 4,
    }
    for row in evidence:
        key = row["evidence_key"]
        if key == "source-record":
            if by_claim["PROVENANCE_PRESENCE"]["value"].get("presence") == "ABSENT":
                row.update(
                    status="No signed history attached",
                    interpretation="Sharing an image can remove its source history.",
                )
        elif key == "editable-tags":
            row["title"] = "Camera and software details"
            if row["status"] == "No selected tags found":
                row.update(
                    status="No camera or software details found in the inspected fields",
                    interpretation="These details can disappear when someone saves or shares a copy.",
                )
            elif row["status"] == "AI use declared in a tag":
                priority[key] = 1
                row["interpretation"] = (
                    "An editable label mentions AI. The label alone cannot verify how the image was made."
                )
            else:
                row["interpretation"] = "These details can help trace a file, but anyone can change them."
        elif key == "original-integrity":
            row.update(
                title="Uploaded file",
                status="The stored file matches your upload",
                interpretation="This confirms the file has stayed the same since upload.",
            )
        elif key == "jpeg-coefficients":
            grid = by_claim["JPEG_COEFFICIENT_CONTEXT"]["value"].get("shifted_grid_assessment", {})
            row["title"] = "JPEG compression"
            if grid.get("status") == "SHIFT_CANDIDATE" and grid.get("phase") is not None:
                priority[key] = 1
                row["status"] = "Possible trace of an earlier JPEG save"
                x, y = grid["phase"]
                row["observation"] = (
                    f"Possible earlier grid at ({x}, {y}) on a repeating 8-pixel grid. Absolute crop distance is unknown."
                )
                row["interpretation"] = (
                    "JPEG files store pixels in small blocks. A second block pattern can survive when someone crops and saves a photo."
                )
            elif grid.get("status") == "UNSUPPORTED":
                row.update(
                    status="Too little detail to read an earlier pattern",
                    interpretation="The file uses JPEG. Its earlier save history is unknown.",
                )
            else:
                row.update(
                    status="Earlier saves could not be established",
                    interpretation="Ordinary photo editing and sharing can change compression patterns.",
                )
        elif key == "correspondences":
            value = by_claim["REGION_CORRESPONDENCE"]["value"]
            count = len(value["region_pairs"])
            row["title"] = "Repeated areas"
            row["status"] = (
                f"{count} possible matching {'pair' if count == 1 else 'pairs'}"
                if count
                else "No matching areas found by this check"
            )
            if count:
                priority[key] = 1
                row["preview_pair"] = preview_pair(value)
                row["interpretation"] = (
                    "Parts of this image look alike. Copying and natural repetition can both produce a match."
                )
            else:
                row["interpretation"] = "Small, smooth or rotated edits can escape this check."
    evidence.sort(key=lambda row: priority.get(row["evidence_key"], 3))
