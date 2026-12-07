"""Frame -> ASCII image. Pure numpy/OpenCV/Pillow, no GUI code (easy to test)."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_FONTS = ["DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc", "Consolas.ttf", "cour.ttf"]


def _load_font(size: int):
    for name in _FONTS:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


@dataclass(frozen=True)
class Atlas:
    """Pre-rendered glyph bitmaps so a whole frame is composed with one numpy index."""
    ramp: str
    cell_w: int
    cell_h: int
    masks: np.ndarray  # (len(ramp), cell_h, cell_w) uint8


@lru_cache(maxsize=32)
def build_atlas(ramp: str, cell_h: int) -> Atlas:
    em = max(6, int(cell_h / 1.17))
    cell_w = max(3, round(em * 0.602))
    font = _load_font(em)
    masks = np.zeros((len(ramp), cell_h, cell_w), np.uint8)
    for i, ch in enumerate(ramp):
        img = Image.new("L", (cell_w, cell_h), 0)
        ImageDraw.Draw(img).text((0, 0), ch, fill=255, font=font)
        masks[i] = np.asarray(img)
    return Atlas(ramp, cell_w, cell_h, masks)


def rotate_frame(frame, degrees: int):
    """Rotate a frame clockwise by 0/90/180/270 degrees."""
    code = {90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}.get(degrees % 360)
    return frame if code is None else cv2.rotate(frame, code)


def fit_grid(video_w: int, video_h: int, avail_w: int, avail_h: int, cell_w: int, cell_h: int):
    """Largest (cols, rows) glyph grid that fits the area and keeps the video's aspect."""
    max_cols, max_rows = max(1, avail_w // cell_w), max(1, avail_h // cell_h)
    cols = max_cols
    rows = round(cols * cell_w * video_h / (video_w * cell_h))
    if rows > max_rows:
        rows = max_rows
        cols = round(rows * cell_h * video_w / (video_h * cell_w))
    return max(1, cols), max(1, rows)


def frame_to_image(frame_bgr, cols: int, rows: int, atlas: Atlas, color_rgb=None, invert=False):
    """Return an RGB uint8 image of shape (rows*cell_h, cols*cell_w, 3) drawn with glyphs."""
    small = cv2.resize(frame_bgr, (cols, rows), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    if invert:
        gray = 255 - gray
    n = len(atlas.ramp)
    idx = (gray.astype(np.int32) * (n - 1) + 127) // 255
    ch, cw = atlas.cell_h, atlas.cell_w
    mask = atlas.masks[idx].transpose(0, 2, 1, 3).reshape(rows * ch, cols * cw)

    if color_rgb is None:
        rgb = small[:, :, ::-1].astype(np.float32)
        peak = np.maximum(rgb.max(axis=2, keepdims=True), 1.0)
        rgb = (rgb * (255.0 / peak)).astype(np.uint8)  # keep hue, full brightness
        colour = np.repeat(np.repeat(rgb, ch, axis=0), cw, axis=1)
    else:
        colour = np.array(color_rgb, np.uint8)
    out = colour.astype(np.uint16) * mask[..., None].astype(np.uint16) // 255
    return out.astype(np.uint8)
