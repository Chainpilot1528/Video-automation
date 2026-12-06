"""Pictures for the thumbnail options in the collage look: black-and-white with high contrast, keeping only the reds
(the same treatment the video gives its footage). Pictures are public domain (Wikimedia Commons) or Pexels frames.

    voice-cloner/.venv/bin/python projects/the-volunteers-dilemma/youtube/thumbnail/prep.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

IMG = Path(__file__).resolve().parent / "img"


def keep_red(src: str, out: str) -> None:
    rgb = np.asarray(Image.open(IMG / src).convert("RGB")).astype(float) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    grey = 0.3 * r + 0.59 * g + 0.11 * b
    grey = np.clip((grey - 0.5) * 1.5 + 0.55, 0, 1)                    # contrast, a touch bright
    redness = np.clip((r - np.maximum(g, b) - 0.3) * 4, 0, 1)          # strong reds/oranges only
    hot = np.array([0xE2, 0x26, 0x1C]) / 255
    red = hot * (0.55 + 0.45 * grey[..., None])                         # the channel's red, keeping shading
    mix = grey[..., None] * (1 - redness[..., None]) + red * redness[..., None]
    Image.fromarray((mix * 255).astype(np.uint8)).save(IMG / out, quality=92)


def mono(src: str, out: str) -> None:
    im = Image.open(IMG / src).convert("L")
    ImageEnhance.Contrast(im).enhance(1.5).save(IMG / out, quality=92)


keep_red("clip-red-coat-3.jpg", "red-coat.jpg")
mono("arc-crowd-yonge.jpg", "crowd.jpg")
print("ok")
