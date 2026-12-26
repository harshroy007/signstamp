"""Extract a signature from a photo of ink on paper -> transparent PNG."""
from PIL import Image
import numpy as np


def extract_signature(src, dst, threshold=20, rotate=0):
    """Blue or black ink on white/lined/brown paper.

    Ink = blue-dominant pixels (blue pen) OR very dark pixels (black pen).
    Background (paper, ruled lines, shadow) becomes transparent.
    threshold: how strongly blue must dominate red (lower = keep more).
    """
    im = Image.open(src).convert("RGB")
    if rotate:
        im = im.rotate(rotate, expand=True)
    a = np.asarray(im).astype(np.int16)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]

    blue_score = (b - r) * 2 + (b - g)
    blue_alpha = np.clip((blue_score - threshold * 2) * 4, 0, 255)
    blue_alpha[r > 170] = 0  # bright paper/shadow is not ink

    dark = 110 - np.maximum(np.maximum(r, g), b)  # black pen
    dark_alpha = np.clip(dark * 5, 0, 255)
    # dark pixels that are clearly blue-ish paper shadow: require near-neutral
    neutral = (np.abs(b - r) < 25)
    dark_alpha[~neutral] = 0

    alpha = np.maximum(blue_alpha, dark_alpha).astype(np.uint8)

    # Trim stray specks: keep rows/cols with meaningful ink density
    strong = alpha > 120
    if strong.sum() < 50:
        raise ValueError("No signature ink found. Try a darker pen, "
                         "better light, or lower --threshold.")
    rows = np.where(strong.sum(axis=1) >= 3)[0]
    cols = np.where(strong.sum(axis=0) >= 3)[0]
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    pad = 8
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(a.shape[0], y1 + pad), min(a.shape[1], x1 + pad)

    out = np.zeros((y1 - y0, x1 - x0, 4), dtype=np.uint8)
    crop = a[y0:y1, x0:x1]
    # Keep ink colour, deepened slightly for print clarity
    out[:, :, 0] = np.clip(crop[:, :, 0] * 0.7, 0, 255)
    out[:, :, 1] = np.clip(crop[:, :, 1] * 0.7, 0, 255)
    out[:, :, 2] = np.clip(crop[:, :, 2] * 0.9 + 20, 0, 255)
    out[:, :, 3] = alpha[y0:y1, x0:x1]
    img = Image.fromarray(out, "RGBA")
    img.save(dst)
    return dst, img.size
