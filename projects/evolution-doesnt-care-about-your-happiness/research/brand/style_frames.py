"""Style frames for the brand re-cut: what the new look would be, before any renderer work.

Run with a Python that has Pillow:  voice-cloner/.venv/bin/python research/brand/style_frames.py
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
ART = PROJECT / "assets" / "originals"
FONTS = PROJECT.parent.parent / "src" / "reckoning_pipeline" / "render" / "fonts"
W, H = 1920, 1080

PAPER, SOFT, INK, GREY = "#F6F2E9", "#FFFDF8", "#202124", "#666A70"
CORAL, COBALT, YELLOW, MIST = "#E85D4F", "#3157C8", "#F2C94C", "#E6E2D9"


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_axes([weight] if "Space" in name else [14 if size < 40 else 32, weight])
        except Exception:
            pass
    return f


GROT = lambda s, w=700: font("SpaceGrotesk[wght].ttf", s, w)
INTER = lambda s, w=450: font("Inter[opsz,wght].ttf", s, w)
SERIF = lambda s: font("DMSerifDisplay-Regular.ttf", s)
MONO = lambda s: font("IBMPlexMono-Medium.ttf", s)


def paper():
    """Warm paper with a faint grain, so it never looks like a flat slide."""
    img = Image.new("RGB", (W, H), PAPER)
    rnd = random.Random(4)
    grain = Image.new("L", (W // 2, H // 2))
    grain.putdata([128 + rnd.randint(-9, 9) for _ in range(W * H // 4)])
    grain = grain.resize((W, H)).filter(ImageFilter.GaussianBlur(0.6))
    tint = Image.new("RGB", (W, H), "#d9cfbd")
    return Image.composite(tint, img, grain.point(lambda v: max(0, v - 118) * 3))


def photo(base, path, box, tilt=0.0, border=18, crop=None):
    """A real still placed like a print on the desk: white border, soft shadow, slight tilt."""
    x, y, w, h = box
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop([int(c * s) for c, s in zip(crop, (im.width, im.height, im.width, im.height))])
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - w) // 2, (im.height - h) // 2, (im.width - w) // 2 + w, (im.height - h) // 2 + h))
    card = Image.new("RGBA", (w + 2 * border, h + 2 * border), SOFT)
    card.paste(im, (border, border))
    card = card.rotate(tilt, expand=True, resample=Image.BICUBIC)
    shadow = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
    shadow.paste((32, 24, 16, 70), (40, 52), card.split()[3])
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(shadow, (x - 40, y - 40))
    base.alpha_composite(card, (x, y))


def scribble_circle(d, cx, cy, rx, ry, color=CORAL, width=7, turns=1.15, seed=1):
    """A hand-drawn annotation loop: slightly uneven, overshooting its start."""
    rnd = random.Random(seed)
    pts = []
    for i in range(140):
        a = -0.6 + turns * 2 * math.pi * i / 139
        wob = 1 + 0.035 * math.sin(3 * a + seed) + rnd.uniform(-0.006, 0.006)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a) * (1 + 0.05 * i / 139)))
    d.line(pts, fill=color, width=width, joint="curve")


def arrow(d, a, b, color=CORAL, width=6):
    d.line([a, b], fill=color, width=width)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (2.6, -2.6):
        d.line([b, (b[0] + 28 * math.cos(ang + s), b[1] + 28 * math.sin(ang + s))], fill=color, width=width)


def tracked(d, xy, text, f, fill, track=0.12):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + f.size * track


def save(img, name):
    img.convert("RGB").save(HERE / f"{name}.jpg", quality=90)


# 1 · Cold open: real footage as prints on the desk, annotated by hand.
img = paper().convert("RGBA")
d = ImageDraw.Draw(img)
photo(img, HERE / "clip-promotion.jpg", (150, 190, 860, 520), tilt=2.5)
photo(img, HERE / "clip-keys-table.jpg", (1000, 300, 700, 440), tilt=-3)
d = ImageDraw.Draw(img)
tracked(d, (170, 120), "DAY 1", MONO(34), CORAL)
tracked(d, (1420, 222), "DAY 400", MONO(34), GREY)
scribble_circle(d, 1360, 560, 190, 120, seed=3)
d.text((1130, 840), "same keys. same flat.", font=INTER(40, 500), fill=INK)
d.text((1130, 892), "somehow less exciting.", font=INTER(40, 500), fill=CORAL)
save(img, "1-cold-open")

# 2 · Level card: the staircase down through time, not into darkness.
img = paper().convert("RGBA")
d = ImageDraw.Draw(img)
tracked(d, (160, 300), "LEVEL 2  ·  THE BRAIN", MONO(36), CORAL)
d.text((150, 360), "Wanting is", font=GROT(140), fill=INK)
d.text((150, 510), "not liking.", font=GROT(140), fill=INK)
d.line([(160, 700), (560, 700)], fill=CORAL, width=10)
sz_when, sz_what = 30, 40
steps = [("TODAY", "the finish line moves"), ("INSIDE YOUR HEAD", "wanting vs liking"),
         ("TENS OF THOUSANDS OF YEARS AGO", "our ancestors"), ("THEN × NOW", "the mismatch"),
         ("THE BOTTOM", "two kinds of happiness")]
x0, y0 = 1060, 170
for i, (when, what) in enumerate(steps):
    x, y = x0 + i * 60, y0 + i * 150
    on = i == 1
    d.rectangle([x, y + 60, x + 470, y + 64], fill=INK if on else MIST)
    d.ellipse([x - 14, y + 48, x + 14, y + 76], fill=CORAL if on else PAPER, outline=INK if on else GREY, width=4)
    tracked(d, (x + 34, y + 4), when, MONO(sz_when), CORAL if on else GREY)
    d.text((x + 34, y + 76), what, font=INTER(sz_what, 600 if on else 400), fill=INK if on else GREY)
save(img, "2-level-card")

# 3 · Mechanism diagram: the rat result as two bars, with one dry line.
img = paper().convert("RGBA")
d = ImageDraw.Draw(img)
tracked(d, (160, 120), "BERRIDGE & ROBINSON  ·  1998", MONO(30), COBALT)
d.text((150, 170), "Rats with almost no dopamine", font=GROT(76), fill=INK)
base_y, bh = 860, 520
for i, (label, val, col, note) in enumerate([("LIKING", 0.95, CORAL, "sugar still tastes great"),
                                              ("WANTING", 0.08, COBALT, "can't be bothered to fetch it")]):
    x = 300 + i * 620
    d.rectangle([x, base_y - bh, x + 300, base_y], fill=MIST)
    d.rectangle([x, base_y - bh * val, x + 300, base_y], fill=col)
    tracked(d, (x, base_y + 30), label, MONO(34), INK)
    d.text((x, base_y + 84), note, font=INTER(34, 450), fill=GREY)
d.line([(240, base_y), (1300, base_y)], fill=INK, width=4)
arrow(d, (1520, 560), (1000, 800), color=CORAL)
d.text((1440, 380), "the part", font=SERIF(64), fill=INK)
d.text((1440, 450), "that broke", font=SERIF(64), fill=CORAL)
save(img, "3-diagram")

# 4 · Archival moment: a painting full-bleed, a reflective line on a paper strip.
img = Image.open(ART / "art-bruegel-wedding.jpg").convert("RGB")
s = max(W / img.width, H / img.height)
img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS).crop((0, 0, W, H)).convert("RGBA")
d = ImageDraw.Draw(img)
strip = Image.new("RGBA", (1240, 290), PAPER)
img.alpha_composite(strip.rotate(-1.2, expand=True, resample=Image.BICUBIC), (110, 740))
d = ImageDraw.Draw(img)
d.text((160, 775), "Evolution doesn't favour the creature", font=SERIF(58), fill=INK)
d.text((160, 853), "that feels best. It favours the one", font=SERIF(58), fill=INK)
d.text((160, 931), "that leaves ", font=SERIF(58), fill=INK)
d.text((160 + d.textlength("that leaves ", font=SERIF(58)), 931), "children behind.", font=SERIF(58), fill=CORAL)
tracked(d, (1500, 60), "BRUEGEL · c. 1567", MONO(26), SOFT)
save(img, "4-archival")

# 5 · Mismatch: the comparison group, then and now.
img = paper().convert("RGBA")
d = ImageDraw.Draw(img)
tracked(d, (160, 110), "LEVEL 4  ·  YOUR COMPARISON GROUP", MONO(30), CORAL)
d.text((150, 170), "Then: a few dozen people.", font=GROT(64), fill=INK)
d.text((1010, 170), "Now: everyone.", font=GROT(64), fill=CORAL)
for i in range(40):
    cx, cy = 260 + (i % 8) * 70, 400 + (i // 8) * 80
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=INK)
rnd = random.Random(7)
for i in range(2600):
    cx, cy = 1000 + rnd.random() * 780, 330 + rnd.random() * 520
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GREY if rnd.random() > 0.05 else CORAL)
d.line([(900, 320), (900, 880)], fill=MIST, width=4)
d.text((160, 900), "a few dozen people you actually knew", font=INTER(36, 500), fill=GREY)
d.text((1000, 900), "a feed of everyone's best day", font=INTER(36, 500), fill=GREY)
save(img, "5-mismatch")

# 6 · The close: the question, in the comments' own voice.
img = paper().convert("RGBA")
d = ImageDraw.Draw(img)
photo(img, ART / "art-friedrich-window.jpg", (1240, 150, 480, 700), tilt=-2)
d = ImageDraw.Draw(img)
tracked(d, (160, 300), "YOUR TURN", MONO(34), CORAL)
d.text((150, 360), "What did you want", font=SERIF(96), fill=INK)
d.text((150, 470), "for years…", font=SERIF(96), fill=INK)
d.text((150, 600), "and then stop noticing?", font=SERIF(96), fill=CORAL)
d.text((160, 790), "tell us in the comments", font=INTER(38, 500), fill=GREY)
save(img, "6-close")

# Contact sheet
sheet = Image.new("RGB", (W, H), "#ffffff")
for i, n in enumerate(["1-cold-open", "2-level-card", "3-diagram", "4-archival", "5-mismatch", "6-close"]):
    im = Image.open(HERE / f"{n}.jpg").resize((W // 3 - 8, H // 3 - 8))
    sheet.paste(im, ((i % 3) * W // 3 + 4, (i // 3) * H // 3 + 4 + H // 6))
sheet.save(HERE / "style-frames.jpg", quality=88)
print("ok")
