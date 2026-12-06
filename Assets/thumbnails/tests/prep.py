"""Pictures for the Test & Compare thumbnails (tests.html): black-and-white, high contrast, reds kept.
All sources are public domain (Wikimedia Commons) or Pexels frames already in the projects' asset folders.

    voice-cloner/.venv/bin/python Assets/thumbnails/tests/prep.py
"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "img"
P = ROOT / "projects"
VD = P / "the-volunteers-dilemma/youtube/thumbnail/img"
EV = P / "evolution-doesnt-care-about-your-happiness/assets/originals"
WH = P / "you-might-not-be-who-you-think-you-are/assets/originals"


def frame(clip: Path, t: float, out: Path) -> Path:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(clip), "-frames:v", "1", str(out)], check=True)
    return out


def mono(src: Path, out: str, crop=None, contrast=1.5, bright=1.0) -> None:
    im = Image.open(src).convert("L")
    if crop:  # fractions (l, t, r, b)
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    im = ImageEnhance.Brightness(im).enhance(bright)
    ImageEnhance.Contrast(im).enhance(contrast).save(OUT / out, quality=92)


def keep_red(src: Path, out: str) -> None:
    rgb = np.asarray(Image.open(src).convert("RGB")).astype(float) / 255
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    grey = np.clip((0.3 * r + 0.59 * g + 0.11 * b - 0.5) * 1.5 + 0.55, 0, 1)
    redness = np.clip((r - np.maximum(g, b) - 0.3) * 4, 0, 1)
    red = np.array([0xE2, 0x26, 0x1C]) / 255 * (0.55 + 0.45 * grey[..., None])
    mix = grey[..., None] * (1 - redness[..., None]) + red * redness[..., None]
    Image.fromarray((mix * 255).astype(np.uint8)).save(OUT / out, quality=92)


OUT.mkdir(exist_ok=True)
tmp = OUT / "_tmp"
tmp.mkdir(exist_ok=True)
mono(VD / "arc-exam-1960s.jpg", "exam.jpg")
ImageOps.autocontrast(Image.open(VD / "clip-smoke-1.jpg").convert("L"), cutoff=(0, 0.5)).point(lambda x: int(255 * (x / 255) ** 0.6)).save(OUT / "smoke.jpg", quality=92)
mono(VD / "arc-crowd-yonge.jpg", "crowd.jpg")
mono(EV / "art-tantalus.jpg", "tantalus.jpg", crop=(0, 0, 1, 0.42), contrast=1.3, bright=1.6)  # face, hand and fruit only
mono(EV / "art-prison-treadmill.jpg", "treadmill.jpg", crop=(0, 0, 1, 0.86))  # drop the caption
keep_red(frame(EV / "clip-trophy.mp4", 2, tmp / "trophy.jpg"), "trophy.jpg")
mono(frame(WH / "clip-mirrors.mp4", 2, tmp / "mirrors.jpg"), "mirrors.jpg")
mono(WH / "pic-lebrun-passion.jpg", "lebrun.jpg")
mono(WH / "pic-xray-hand.jpg", "xray.jpg", contrast=1.8)
for f in tmp.iterdir():
    f.unlink()
tmp.rmdir()
print("ok")
