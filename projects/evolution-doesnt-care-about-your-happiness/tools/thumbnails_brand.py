"""Thumbnail options in the brand look (paper, ink, one coral word), to match the 2K editorial master.

Run with a Python that has Pillow:  voice-cloner/.venv/bin/python tools/thumbnails_brand.py
Writes youtube/thumbnails/brand-*.jpg (1280x720) and brand-sheet.jpg (all options, plus a phone-size row).
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent.parent
ART = HERE / "assets" / "originals"
OUT = HERE / "youtube" / "thumbnails"
FONTS = HERE.parent.parent / "src" / "reckoning_pipeline" / "render" / "fonts"
W, H = 1280, 720
PAPER, SOFT, INK, GREY = "#F6F2E9", "#FFFDF8", "#202124", "#666A70"
CORAL, COBALT, MIST = "#E85D4F", "#3157C8", "#E6E2D9"


def grot(size, weight=700):
    f = ImageFont.truetype(str(FONTS / "SpaceGrotesk[wght].ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def mono(size):
    return ImageFont.truetype(str(FONTS / "IBMPlexMono-Medium.ttf"), size)


def paper():
    img = Image.new("RGB", (W, H), PAPER)
    rnd = random.Random(4)
    g = Image.new("L", (W // 2, H // 2))
    g.putdata([128 + rnd.randint(-9, 9) for _ in range(W * H // 4)])
    g = g.resize((W, H)).filter(ImageFilter.GaussianBlur(0.6))
    return Image.composite(Image.new("RGB", (W, H), "#d9cfbd"), img, g.point(lambda v: max(0, v - 118) * 3)).convert("RGBA")


def photo(base, name, box, tilt=0.0, border=14, focus=(0.5, 0.5)):
    """A painting as a print on the desk: white border, soft shadow, slight tilt."""
    x, y, w, h = box
    im = Image.open(ART / name).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    ox, oy = round((im.width - w) * focus[0]), round((im.height - h) * focus[1])
    im = im.crop((ox, oy, ox + w, oy + h))
    card = Image.new("RGBA", (w + 2 * border, h + 2 * border), SOFT)
    card.paste(im, (border, border))
    card = card.rotate(tilt, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    sh.paste((32, 24, 16, 90), (40, 54), card.split()[3])
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (x - 40, y - 40))
    base.alpha_composite(card, (x, y))


def marker(base, x0, x1, y, h=34, seed=1):
    """A coral highlighter stroke behind a word."""
    rnd = random.Random(seed)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    top = [(x0 + (x1 - x0) * i / 20, y - h / 2 + rnd.uniform(-3, 3)) for i in range(21)]
    bot = [(x1 - (x1 - x0) * i / 20, y + h / 2 + rnd.uniform(-3, 3)) for i in range(21)]
    d.polygon(top + bot, fill=(232, 93, 79, 95))
    d.ellipse([x0 - h / 2, y - h / 2, x0 + h / 2, y + h / 2], fill=(232, 93, 79, 95))
    base.alpha_composite(layer)


def words(base, lines, x, y, size, gap=1.0):
    """Lines of (text, colour) runs in Space Grotesk Bold; returns each run's box for annotations."""
    d = ImageDraw.Draw(base)
    f = grot(size)
    boxes = {}
    for runs in lines:
        cx = x
        for t, col in runs:
            d.text((cx, y), t, font=f, fill=col)
            boxes[t.strip()] = d.textbbox((cx, y), t.strip(), font=f)
            cx += d.textlength(t, font=f)
        y += int(size * gap)
    return boxes


def tracked(base, xy, t, size, fill, track=0.14):
    d = ImageDraw.Draw(base)
    f = mono(size)
    x, y = xy
    for ch in t:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + size * track


def save(img, name):
    OUT.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT / f"{name}.jpg", quality=92)
    return OUT / f"{name}.jpg"


# A · BUILT TO WANT: the Wanderer as a print, the chosen words, WANT marked in coral.
img = paper()
photo(img, "art-wanderer.jpg", (800, 58, 400, 560), tilt=-3, focus=(0.5, 0.15))
boxes = words(img, [[("BUILT", INK)], [("TO ", INK), ("WANT", CORAL)]], 70, 170, 160, gap=1.02)
x0, _, x1, y1 = boxes["WANT"]
ImageDraw.Draw(img).line([(x0 + 4, y1 + 26), (x1 - 4, y1 + 22)], fill=CORAL, width=12, joint="curve")
a = save(img, "brand-A-built-to-want")

# B · NEVER ENOUGH: the adaptation curve itself, the feeling jumping and sliding back, twice.
img = paper()
d = ImageDraw.Draw(img)
words(img, [[("NEVER", INK)], [("ENOUGH", CORAL)]], 70, 50, 140, gap=1.0)
base_y, rise = 630, 250
d.line([(70, base_y + 26), (1210, base_y + 26)], fill=MIST, width=4)
pts = []
for i in range(0, 1141):
    x = 70 + i
    v = 0.0
    for peak in (700, 1010):
        if x >= peak:
            v += rise * math.exp(-(x - peak) / 60) if x - peak > 12 else rise * (x - peak) / 12
    pts.append((x, base_y - v))
d.line(pts, fill=COBALT, width=10, joint="curve")
for peak in (712, 1022):
    d.ellipse([peak - 16, base_y - rise - 16, peak + 16, base_y - rise + 16], fill=CORAL)
tracked(img, (740, base_y - rise - 14), "GOT IT", 26, CORAL)
tracked(img, (1050, base_y - rise - 14), "NEXT", 26, CORAL)
b = save(img, "brand-B-never-enough")

# C · ALWAYS ONE MORE: the woman at Friedrich's window as a print, looking out at what's next.
img = paper()
photo(img, "art-friedrich-window.jpg", (90, 50, 420, 590), tilt=2.5, focus=(0.5, 0.25))
boxes = words(img, [[("ALWAYS", INK)], [("ONE", INK)], [("MORE", CORAL)]], 660, 110, 150, gap=1.0)
x0, _, x1, y1 = boxes["MORE"]
ImageDraw.Draw(img).line([(x0 + 4, y1 + 24), (x1 - 4, y1 + 20)], fill=CORAL, width=12)
c = save(img, "brand-C-always-one-more")

# Contact sheet: the three at full size, then at phone size (about 168 px wide, as in a search result).
sheet = Image.new("RGB", (1280 * 3 + 40, 720 + 260), "#ffffff")
for i, p in enumerate((a, b, c)):
    im = Image.open(p)
    sheet.paste(im, (i * 1300, 0))
    sheet.paste(im.resize((336, 189), Image.LANCZOS), (i * 1300, 750))
sheet.resize((sheet.width // 2, sheet.height // 2), Image.LANCZOS).save(OUT / "brand-sheet.jpg", quality=88)
print("ok")
