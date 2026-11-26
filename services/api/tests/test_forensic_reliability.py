"""Regression checks for versioned experimental image evidence."""

import io

import pytest
from PIL import Image, ImageDraw

from services.worker.forensics.compression import FREQUENCIES, assess_shifted_grid
from services.worker.forensics.copy_move import inspect as correspondence
from services.worker.forensics.deep_cpu import supports


def test_compact_native_patches_localize_two_copies_with_the_same_displacement(tmp_path):
    pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    random = np.random.default_rng(932)
    image = Image.fromarray(random.integers(0, 256, (440, 600), dtype=np.uint8))
    for x, y in ((45, 62), (155, 175)):
        image.paste(image.crop((x, y, x + 42, y + 42)), (x + 300, y + 170))
    path = tmp_path / "two-patches.png"
    image.save(path)
    output = correspondence(path, reliability=True)
    assert output["native_patch_status"] == "MEASURED"
    assert len(output["region_pairs"]) == 2
    for pair, (x, y) in zip(
        sorted(output["region_pairs"], key=lambda row: row["region_a"][0]),
        ((45, 62), (155, 175)),
        strict=True,
    ):
        assert pair["support_method"] == "EXACT_NATIVE_LUMA_PATCHES"
        assert pair["a_to_b_affine"] == [[1, 0, 300], [0, 1, 170]]
        a, b, width, height = pair["region_a"]
        assert x <= a <= x + 6 and y <= b <= y + 6
        assert width * height >= 0.75 * 42 * 42


def test_exact_repeated_lattice_does_not_become_a_high_support_candidate(tmp_path):
    pytest.importorskip("cv2")
    image = Image.new("L", (340, 340), 25)
    draw = ImageDraw.Draw(image)
    for y in range(10, 320, 24):
        for x in range(10, 320, 24):
            draw.rectangle((x, y, x + 14, y + 14), fill=220)
    path = tmp_path / "lattice.png"
    image.save(path)
    assert correspondence(path, reliability=True)["region_pairs"] == []


def phase_fixture():
    np = pytest.importorskip("numpy")
    random = np.random.default_rng(333)
    basis = np.cos(np.pi * np.arange(8)[:, None] * (2 * np.arange(8) + 1) / 16) * 0.5
    basis[0] /= np.sqrt(2)
    coefficients = np.zeros((48, 54, 8, 8))
    for y, x in FREQUENCIES:
        coefficients[:, :, y, x] = random.integers(-4, 5, (48, 54)) * 12
    coefficients[:, :, 0, 0] = random.integers(-4, 5, (48, 54)) * 16
    tiles = basis.T @ coefficients @ basis
    decoded = np.rint(tiles.transpose(0, 2, 1, 3).reshape(384, 432) + 128)
    return Image.fromarray(decoded.clip(0, 255).astype(np.uint8))


def test_shift_report_requires_separated_nonzero_agreement_across_windows(tmp_path):
    original = phase_fixture()
    path = tmp_path / "original-grid.jpg"
    original.save(path, quality=95)
    aligned = assess_shifted_grid(path)
    assert aligned["status"] == "INCONCLUSIVE"
    assert aligned["phase"] is None
    stream = io.BytesIO()
    original.save(stream, format="JPEG", quality=55)
    stream.seek(0)
    with Image.open(stream) as image:
        image.crop((3, 5, *image.size)).save(path, quality=95)
    shifted = assess_shifted_grid(path)
    assert shifted["status"] == "SHIFT_CANDIDATE"
    assert shifted["phase"] == [5, 3]
    assert len(shifted["windows"]) == 4
    assert all(window["phase"] == [5, 3] and window["margin"] > 0 for window in shifted["windows"])


@pytest.mark.parametrize(
    ("size", "reason"),
    [((144, 144), "FOUR_DISJOINT_WINDOWS_REQUIRED"), ((256, 256), "INSUFFICIENT_ACTIVE_COEFFICIENTS")],
)
def test_unsupported_phase_is_distinct_from_an_inconclusive_measurement(tmp_path, size, reason):
    pytest.importorskip("numpy")
    path = tmp_path / "flat.jpg"
    Image.new("L", size, 125).save(path)
    result = assess_shifted_grid(path)
    assert result["status"] == "UNSUPPORTED"
    assert result["reason"] == reason
    assert result["phase"] is None


def test_previous_frozen_cpu_recipes_remain_dispatchable():
    assert all(supports("jpeg_coefficients", f"jpeg-coefficients-v{version}") for version in (2, 3, 4))
    assert all(supports("copy_move", f"geometric-correspondence-v{version}") for version in (1, 2, 3))
