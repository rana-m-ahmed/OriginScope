"""Guard the measurement gates and preserve frozen historical method dispatch."""

import json
import sys

import pytest
from PIL import Image

from services.worker.forensics import engine_cpu


def windows(x, y):
    def scores(offset):
        values = [0] * 8
        values[offset] = 0.05
        return values

    return [{"x": scores(x), "y": scores(y)} for _ in range(4)]


def center(x, y):
    return {
        "grid": [
            {"offset_x": i, "offset_y": j, "mean_fractional_lattice_distances": [int((i, j) != (x, y))]}
            for i in range(8)
            for j in range(8)
        ]
    }


def test_corroboration_requires_agreement_on_both_axes_and_with_the_center():
    pytest.importorskip("numpy")
    from services.worker.forensics import grid_evidence as grid

    boundary_phase, corroborate = grid.boundary_phase, grid.corroborate
    old = {"phase": None, "status": "INCONCLUSIVE"}
    sample = windows(5, 3)
    sample[0] = windows(2, 1)[0]
    assert boundary_phase(sample) == [5, 3]
    assert corroborate(old, center(5, 3), sample)["reason"] == "BOUNDARY_AND_DCT_AGREE"
    assert corroborate(old, center(3, 5), sample) == old
    assert corroborate(old, {"grid": []}, sample) == old
    sample[1] = sample[0]
    assert boundary_phase(sample) is None
    assert boundary_phase(windows(0, 0)) is None


def test_existing_phase_takes_priority_over_other_measurements():
    pytest.importorskip("numpy")
    from services.worker.forensics import grid_evidence as grid

    accepted = {"phase": [7, 2], "status": "SHIFT_CANDIDATE"}
    assert grid.corroborate(accepted, center(5, 3), windows(5, 3)) == accepted


def test_local_warp_verification_requires_four_textured_quadrants_and_complete_support():
    np = pytest.importorskip("numpy")
    pytest.importorskip("cv2")
    from services.worker.forensics.local_matches import photometric_support

    gray = np.random.default_rng(45).integers(0, 256, (150, 150), dtype=np.uint8)
    a, b = np.array([28, 28]), np.array([105, 105])
    gray[93:118, 93:118] = gray[16:41, 16:41]
    assert min(photometric_support(gray, a, b, np.eye(2))[2]) > 0.99
    gray[93:105, 93:105] = 127
    assert photometric_support(gray, a, b, np.eye(2)) is None
    assert photometric_support(gray, [4, 4], b, np.eye(2)) is None


def test_explicit_prior_recipe_preserves_historical_fields(tmp_path, monkeypatch, capsys):
    pytest.importorskip("cv2")
    path = tmp_path / "oriented.jpg"
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (145, 192), "#888888").save(path, exif=exif)
    for version in (3, 4):
        monkeypatch.setattr(
            sys, "argv", ["engine_cpu", "copy_move", str(path), f"geometric-correspondence-v{version}"]
        )
        engine_cpu.main()
        observed = json.loads(capsys.readouterr().out)
        assert observed["shape"] == [145, 192]
        if version == 4:
            assert observed["exif_orientation"] == 6 and observed["warped_patch_status"] == "MEASURED"
        else:
            assert "exif_orientation" not in observed
    assert not engine_cpu.supports("copy_move", "geometric-correspondence-v100")
