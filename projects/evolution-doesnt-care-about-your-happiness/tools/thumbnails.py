"""Thumbnail options (1280x720): a dark public-domain painting, bold caps, one red word.

Run with a Python that has Pillow:  voice-cloner/.venv/bin/python tools/thumbnails.py
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = Path(__file__).resolve().parent.parent
ART = HERE / "assets" / "originals"
OUT = HERE / "youtube" / "thumbnails"
W, H = 1280, 720
BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
RED, WHITE = (224, 36, 36), (245, 242, 235)


def cover(img, focus_x=0.5, focus_y=0.5, zoom=1.0):
    s = max(W / img.width, H / img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = round((img.width - W) * focus_x); y = round((img.height - H) * focus_y)
    return img.crop((x, y, x + W, y + H))


def panel(img, zoom=1.0, focus_y=0.5, right=0):
    """A tall painting sits on the right; the left is dark space for the words."""
    s = H * zoom / img.height
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    y = round((img.height - H) * focus_y)
    img = img.crop((0, y, img.width, y + H))
    bg = Image.new("RGB", (W, H), (10, 8, 7))
    bg.paste(img, (W - img.width - right, 0))
    edge = Image.new("L", (W, 1))
    x0 = W - img.width - right
    for x in range(W):  # fade the painting's left edge into the dark
        edge.putpixel((x, 0), 255 if x < x0 else int(255 * max(0.0, 1 - (x - x0) / 220)))
    bg.paste(Image.new("RGB", (W, H), (10, 8, 7)), (0, 0), edge.resize((W, H)))
    return bg


def shade(img, side, strength=0.85, brightness=0.8):
    img = ImageEnhance.Brightness(img).enhance(brightness).convert("RGBA")
    grad = Image.new("L", (W, 1))
    for x in range(W):
        t = x / (W - 1)
        t = t if side == "left" else 1 - t  # 0 at the text side
        grad.putpixel((x, 0), int(255 * strength * max(0.0, 1 - t * 1.5)))
    mask = grad.resize((W, H))
    dark = Image.new("RGBA", (W, H), (8, 6, 5, 255))
    img.paste(dark, (0, 0), mask)
    return img


def text_block(img, lines, x, y, size, align="left"):
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(BLACK, size)
    for words in lines:  # each line: list of (text, colour)
        widths = [d.textlength(t + " ", font=font) for t, _ in words]
        total = sum(widths) - d.textlength(" ", font=font)
        cx = x - total if align == "right" else x
        for (t, colour), w in zip(words, widths):
            shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(shadow).text((cx, y + 4), t, font=font, fill=(0, 0, 0, 200))
            img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6)))
            d.text((cx, y), t, font=font, fill=colour)
            cx += w
        y += int(size * 1.08)
    return img


def option(name, art, lines, side, size, focus=(0.5, 0.5), zoom=1.0, y=None, tall=False, strength=0.85):
    src = Image.open(ART / art).convert("RGB")
    base = panel(src, zoom, focus[1]) if tall else cover(src, *focus, zoom=zoom)
    img = shade(base, side, strength=strength, brightness=0.9 if tall else 0.8)
    block_h = int(size * 1.08) * len(lines)
    y = (H - block_h) // 2 if y is None else y
    x = 70 if side == "left" else W - 70
    text_block(img, lines, x, y, size, align="left" if side == "left" else "right")
    img.convert("RGB").save(OUT / f"{name}.jpg", quality=92)
    return OUT / f"{name}.jpg"


OUT.mkdir(parents=True, exist_ok=True)
option("final-built-to-want", "art-wanderer.jpg",
       [[("BUILT", WHITE)], [("TO", WHITE), ("WANT", RED)]], "left", 140, focus=(0.5, 0.2), zoom=1.15,
       tall=True, strength=0.0)
option("A-window-never-enough", "art-friedrich-window.jpg",
       [[("NEVER", WHITE)], [("ENOUGH", RED)]], "left", 130, focus=(0.5, 0.35), zoom=1.25, tall=True,
       strength=0.0)
option("B-wanderer-built-to-want", "art-wanderer.jpg",
       [[("BUILT", WHITE)], [("TO", WHITE), ("WANT", RED)]], "left", 140, focus=(0.5, 0.2), zoom=1.15,
       tall=True, strength=0.0)
option("C-treadmill-why-it-fades", "art-prison-treadmill.jpg",
       [[("WHY", WHITE), ("IT", WHITE)], [("FADES", RED)]], "right", 140, focus=(0.0, 0.3), zoom=1.15,
       strength=1.0)
print("ok")
