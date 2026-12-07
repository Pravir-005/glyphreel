import numpy as np

from glyphreel.config import RAMPS
from glyphreel.converter import build_atlas, fit_grid, frame_to_image, rotate_frame


def _frame(v=None):
    if v is None:
        x = np.tile(np.linspace(0, 255, 160, dtype=np.uint8), (90, 1))
        return np.dstack([x, x[::-1], np.full_like(x, 120)])
    return np.full((90, 160, 3), v, np.uint8)


def test_fit_grid_keeps_aspect_and_bounds():
    cols, rows = fit_grid(1920, 1080, 1000, 700, 6, 10)
    assert cols * 6 <= 1000 and rows * 10 <= 700
    assert abs((cols * 6) / (rows * 10) - 16 / 9) < 0.15


def test_image_shape_and_dtype():
    a = build_atlas(RAMPS["Classic"], 12)
    img = frame_to_image(_frame(), 40, 12, a)
    assert img.shape == (12 * a.cell_h, 40 * a.cell_w, 3) and img.dtype == np.uint8


def test_single_colour_theme_only_uses_that_colour():
    a = build_atlas(RAMPS["Classic"], 12)
    img = frame_to_image(_frame(), 30, 10, a, color_rgb=(0, 255, 0))
    assert img[..., 0].max() == 0 and img[..., 2].max() == 0 and img[..., 1].max() > 0


def test_bright_frame_has_more_ink_than_dark_and_invert_flips():
    a = build_atlas(RAMPS["Classic"], 12)
    dark = frame_to_image(_frame(20), 30, 10, a, (255, 255, 255)).sum()
    bright = frame_to_image(_frame(240), 30, 10, a, (255, 255, 255)).sum()
    inv = frame_to_image(_frame(240), 30, 10, a, (255, 255, 255), invert=True).sum()
    assert bright > dark and inv < bright


def test_rotate_frame_swaps_dimensions_and_wraps():
    f = _frame()  # 90 x 160
    assert rotate_frame(f, 90).shape[:2] == (160, 90)
    assert rotate_frame(f, 270).shape[:2] == (160, 90)
    assert rotate_frame(f, 180).shape == f.shape
    assert rotate_frame(f, 0) is f and rotate_frame(f, 360) is f
    assert np.array_equal(rotate_frame(rotate_frame(f, 90), 270), f)
