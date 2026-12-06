"""Prototype frames for "You Might Not Be Who You Think You Are" in a proposed new look, "The Vellum":
translucent tracing-paper sheets stacked on deep indigo, fine gold line work, one colour per layer of the self.

    voice-cloner/.venv/bin/python -I projects/you-might-not-be-who-you-think-you-are/prototype/frames.py

Pictures: research/picture-downloads/ (public domain / CC0; the palm leaf is CC BY-SA 4.0, credited on screen).
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[1]
PICS = P / "research" / "picture-downloads"
OUT = P / "prototype"
FONTS = ROOT / "src" / "reckoning_pipeline" / "render" / "fonts"
W, H = 1920, 1080

INDIGO, INDIGO_2 = (18, 20, 40), (30, 33, 62)
GOLD, GOLD_DIM = (205, 172, 98), (140, 120, 78)
CREAM = (243, 235, 216)
LAYER = {"physical": (190, 140, 80), "astral": (200, 120, 140), "mental": (218, 188, 96), "causal": (128, 168, 204)}


def font(size, italic=False, weight=500):
    f = ImageFont.truetype(str(FONTS / ("CormorantGaramond-Italic[wght].ttf" if italic else "CormorantGaramond[wght].ttf")),
                           size)
    f.set_variation_by_axes([weight])
    return f


def canvas():
    """Indigo with a soft vignette and faint paper grain."""
    im = Image.new("RGB", (W, H), INDIGO)
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.15, H * 0.05, W * 0.85, H * 0.95), fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    im = Image.composite(Image.new("RGB", (W, H), INDIGO_2), im, glow)
    noise = Image.effect_noise((W, H), 18).convert("RGB")
    return Image.blend(im, ImageChops.multiply(im, noise.point(lambda v: 200 + v // 5)), 0.35)


def duotone(path, dark, light, size, contrast=1.0):
    im = ImageOps.grayscale(Image.open(path).convert("RGB"))
    im = ImageOps.autocontrast(im, cutoff=1)
    if contrast != 1.0:
        im = im.point(lambda v: max(0, min(255, int((v - 128) * contrast + 128))))
    im = ImageOps.colorize(im, dark, light)
    im.thumbnail(size)
    return im


def sheet(base, box, tint=CREAM, alpha=46, edge=GOLD, peel=None, shadow=True):
    """A translucent vellum sheet: a soft shadow, a milky fill, a fine gold edge; ``peel`` lifts one corner."""
    x0, y0, x1, y1 = box
    if shadow:
        sh = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sh).rectangle((x0 + 14, y0 + 18, x1 + 14, y1 + 18), fill=80)
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        base.paste(Image.new("RGB", (W, H), (6, 6, 14)), (0, 0), sh)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if peel:
        k = peel
        pts = [(x0, y0), (x1 - k, y0), (x1, y0 + k), (x1, y1), (x0, y1)]
    d.polygon(pts, fill=tint + (alpha,))
    d.line(pts + [pts[0]], fill=edge + (150,), width=2)
    if peel:   # the folded-back corner
        d.polygon([(x1 - k, y0), (x1 - k, y0 + k), (x1, y0 + k)], fill=CREAM + (120,))
        d.line([(x1 - k, y0), (x1 - k, y0 + k), (x1, y0 + k)], fill=edge + (200,), width=2)
    base.paste(layer, (0, 0), layer)


def paste(base, im, xy, alpha=255, edge=True):
    m = Image.new("L", im.size, alpha)
    base.paste(im, xy, m)
    if edge:
        ImageDraw.Draw(base).rectangle((xy[0], xy[1], xy[0] + im.width, xy[1] + im.height), outline=GOLD_DIM, width=1)


def text(base, xy, s, size, color=CREAM, italic=False, weight=500, anchor="la", spacing=0):
    d = ImageDraw.Draw(base)
    f = font(size, italic, weight)
    if spacing:   # letter-spaced capitals
        x, y = xy
        total = sum(f.getlength(c) + spacing for c in s) - spacing
        if anchor[0] == "m":
            x -= total / 2
        for c in s:
            d.text((x, y), c, font=f, fill=color, anchor="l" + anchor[1])
            x += f.getlength(c) + spacing
        return
    d.text(xy, s, font=f, fill=color, anchor=anchor)


def rule(base, y, x0=120, x1=W - 120, color=GOLD_DIM):
    d = ImageDraw.Draw(base)
    d.line((x0, y, x1, y), fill=color, width=1)
    for x in range(x0, x1 + 1, 96):
        d.line((x, y - 5, x, y + 5), fill=color, width=1)


def chrome(base, chapter, n):
    """The frame furniture: wordmark, chapter, a gold rule with ticks."""
    text(base, (120, 70), "RECKONING SELF", 22, GOLD, weight=600, anchor="ls", spacing=5)
    text(base, (W - 120, 70), f"{chapter}  ·  {n:02d}", 22, GOLD, weight=600, anchor="rs", spacing=0)
    rule(base, 92)


def stamp(base, line, y=H - 70, colour=GOLD):
    d = ImageDraw.Draw(base)
    d.line((120, y - 6, 128, y + 2, 142, y - 14), fill=colour, width=3)
    text(base, (156, y), line, 26, CREAM, italic=True, anchor="ls")


def caveat(base, x, y):
    """The honesty mark: a small boxed stamp whenever a claim comes from a tradition, not from evidence."""
    f = font(22, weight=700)
    s = "TRADITION, NOT EVIDENCE"
    w = sum(f.getlength(c) + 4 for c in s) + 36
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x, y, x + w, y + 44), radius=4, outline=GOLD, width=2)
    text(base, (x + 18, y + 30), s, 22, GOLD, weight=700, anchor="ls", spacing=4)


def frame_i():
    im = canvas()
    lines = ["I am tired.", "I am angry.", "I am thinking.", "I am growing older."]
    for k, line in enumerate(lines):
        dx, dy = (k - 1.5) * 70, (k - 1.5) * 48
        box = (420 + dx, 250 + dy, 1220 + dx, 830 + dy)
        sheet(im, box, tint=(250, 238, 212), alpha=20 + k * 5)
        text(im, (box[0] + 40, box[1] + 70), line, 40, CREAM, italic=True)
    text(im, (1540, H / 2 + 40), "I", 600, GOLD, weight=600, anchor="mm")
    text(im, (W / 2, H - 120), "the same small word, for a body, a feeling, a thought, a life", 34, CREAM, italic=True,
         anchor="ms")
    return im


def frame_diagram():
    im = canvas()
    chrome(im, "THE VEHICLES OF THE SOUL", 1)
    cx, cy = W / 2 - 160, 590
    rows = [("physical", "PHYSICAL", "to act", "sensations · actions"), ("astral", "ASTRAL", "to feel", "emotions · desires"),
            ("mental", "MENTAL", "to think", "concrete thought · abstract ideals"),
            ("causal", "CAUSAL", "to endure", "the permanent vehicle, it says")]
    for k, (key, name, verb, note) in enumerate(rows):
        rx, ry = 560 - k * 118, 380 - k * 80
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=LAYER[key] + (34,),
                                   outline=LAYER[key] + (220,), width=3)
        im.paste(ov, (0, 0), ov)
        ty = cy - ry + 46
        text(im, (cx, ty), name, 34, LAYER[key], weight=700, anchor="ms", spacing=8)
        d = ImageDraw.Draw(im)
        lx = cx + rx * 0.55
        d.line((lx, ty - 12, 1420, 250 + k * 150), fill=LAYER[key], width=1)
        text(im, (1440, 250 + k * 150), verb, 46, LAYER[key], italic=True, anchor="ls")
        text(im, (1440, 290 + k * 150), note, 26, CREAM, italic=True, anchor="ls")
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=GOLD)
    caveat(im, 1440, 860)
    stamp(im, "after C. Jinarajadasa, First Principles of Theosophy, 1921 (redrawn)")
    return im


def frame_physical():
    im = canvas()
    chrome(im, "THE PHYSICAL BODY", 2)
    under = duotone(PICS / "tf-sudden-fright.jpg", (40, 12, 30), LAYER["astral"], (760, 560))
    paste(im, under, (900, 190), 200)
    sheet(im, (200, 160, 1060, 950), tint=LAYER["physical"], alpha=40, peel=170)
    xr = duotone(PICS / "xray-hand.jpg", INDIGO, (238, 214, 170), (620, 720), 1.25)
    paste(im, xr, (300, 200))
    text(im, (1140, 760), "PHYSICAL", 64, LAYER["physical"], weight=700, spacing=10)
    text(im, (1140, 820), "the vehicle to act", 44, CREAM, italic=True)
    text(im, (1140, 900), "underneath, the next sheet: what the touch made you feel", 26, LAYER["astral"], italic=True)
    stamp(im, "Wilhelm Röntgen, Hand mit Ringen, 1895")
    return im


def frame_astral():
    im = canvas()
    chrome(im, "THE ASTRAL BODY", 3)
    sheet(im, (140, 160, 1780, 960), tint=LAYER["astral"], alpha=26)
    face = duotone(PICS / "lebrun-passion.jpg", (30, 18, 36), (240, 222, 214), (520, 740))
    paste(im, face, (200, 200))
    a = duotone(PICS / "tf-sudden-fright.jpg", (16, 10, 26), LAYER["astral"], (560, 380))
    b = Image.open(PICS / "tf-vague-religious.jpg").convert("RGB")
    b.thumbnail((380, 480))
    paste(im, a, (800, 200), 235)
    paste(im, b, (1390, 200), 235)
    text(im, (1080, 620), "sudden fright", 30, LAYER["astral"], italic=True, anchor="ms")
    text(im, (1580, 720), "vague longing", 30, (150, 190, 230), italic=True, anchor="ms")
    text(im, (800, 820), "the same message.", 58, CREAM, italic=True)
    text(im, (800, 890), "a different feeling.", 58, LAYER["astral"], italic=True)
    stamp(im, "Charles Le Brun, Expressions des passions (MET, CC0)  ·  Besant & Leadbeater, Thought-Forms, 1901")
    return im


def frame_mental():
    im = canvas()
    chrome(im, "THE MENTAL BODY", 4)
    sheet(im, (120, 170, 1800, 950), tint=LAYER["mental"], alpha=22)
    fl = duotone(PICS / "fludd-oculus.jpg", (24, 22, 40), (236, 220, 170), (1100, 760))
    paste(im, fl, (170, 230))
    d = ImageDraw.Draw(im)
    text(im, (1340, 300), "LOWER MENTAL", 30, LAYER["mental"], weight=700, spacing=6)
    for k, w in enumerate(["calculate", "compare", "plan", "what did they mean?"]):
        text(im, (1340, 360 + k * 50), w, 38, CREAM, italic=True)
    d.line((1340, 580, 1740, 580), fill=GOLD_DIM, width=1)
    text(im, (1340, 640), "HIGHER MENTAL", 30, LAYER["causal"], weight=700, spacing=6)
    for k, w in enumerate(["justice", "freedom", "truth", "infinity"]):
        text(im, (1340, 700 + k * 50), w, 38, LAYER["causal"], italic=True)
    stamp(im, "Robert Fludd, Oculus imaginationis, 1617")
    return im


def frame_koshas():
    im = canvas()
    chrome(im, "THE FIVE SHEATHS", 6)
    leaf = Image.open(PICS / "taittiriya-palm-leaf.jpg").convert("RGB")
    leaf = leaf.resize((1680, int(leaf.height * 1680 / leaf.width)))
    paste(im, leaf, (120, 150))
    cx, cy = W / 2 - 120, 640
    names = [("annamaya", "food · the body"), ("pranamaya", "breath · vitality"), ("manomaya", "mind"),
             ("vijnanamaya", "discernment"), ("anandamaya", "bliss")]
    cols = [LAYER["physical"], (200, 150, 110), LAYER["astral"], LAYER["mental"], LAYER["causal"]]
    for k, ((n, gloss), c) in enumerate(zip(names, cols)):
        r = 330 - k * 62
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).ellipse((cx - r * 1.5, cy - r, cx + r * 1.5, cy + r), fill=c + (22,), outline=c + (230,),
                                   width=2)
        im.paste(ov, (0, 0), ov)
        text(im, (cx, cy - r + 34), n, 30, c, italic=True, anchor="ms")
        text(im, (1540, 420 + k * 70), n, 30, c, italic=True, anchor="ls")
        text(im, (1540, 450 + k * 70), gloss, 22, CREAM, italic=True, anchor="ls")
    ImageDraw.Draw(im).ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=GOLD)
    text(im, (cx, cy + 50), "Atman: not any one sheath", 26, GOLD, italic=True, anchor="ms")
    stamp(im, "Taittiriya Upanishad  ·  palm leaf: Whish collection, Kahle-Austin Foundation, CC BY-SA 4.0")
    return im


def frame_science():
    im = canvas()
    chrome(im, "WHAT SCIENCE SAYS", 7)
    cj = Image.open(PICS / "cajal-purkinje.png").convert("L")
    cj = ImageOps.invert(cj)
    cj = ImageOps.colorize(cj, INDIGO, GOLD)
    cj = cj.resize((int(cj.width * 1.42), int(cj.height * 1.42)))
    paste(im, cj, (180, 200), edge=False)
    tabs = [("BODY OWNERSHIP", "this body is mine"), ("SELF-LOCATION", "I am here"),
            ("AGENCY", "I moved that"), ("FIRST-PERSON VIEW", "seen from here")]
    for k, (t, g) in enumerate(tabs):
        y = 200 + k * 170
        sheet(im, (900, y, 1780, y + 140), tint=CREAM, alpha=30 + k * 8)
        text(im, (940, y + 62), t, 34, GOLD, weight=700, spacing=6)
        text(im, (940, y + 112), g, 32, CREAM, italic=True)
    stamp(im, "Santiago Ramón y Cajal, Purkinje cell, 1899  ·  bodily self-consciousness: Frontiers, 2023")
    return im


def frame_end():
    im = canvas()
    for k, key in enumerate(["physical", "astral", "mental", "causal"]):
        dx, dy = (k - 1.5) * 46, (k - 1.5) * 34
        sheet(im, (420 + dx, 230 + dy, 1500 + dx, 850 + dy), tint=LAYER[key], alpha=30)
    text(im, (W / 2, 470), "if everything about you is constantly changing,", 52, CREAM, italic=True, anchor="ms")
    text(im, (W / 2, 560), "what is the part of you", 64, CREAM, italic=True, anchor="ms")
    text(im, (W / 2, 650), "that knows it is changing?", 64, GOLD, italic=True, weight=600, anchor="ms")
    text(im, (W / 2, H - 90), "RECKONING SELF", 24, GOLD, weight=600, anchor="ms", spacing=8)
    return im


FRAMES = [("01-the-word-i", frame_i), ("02-vehicles-diagram", frame_diagram), ("03-physical-peel", frame_physical),
          ("04-astral", frame_astral), ("05-mental", frame_mental), ("06-five-sheaths", frame_koshas),
          ("07-science", frame_science), ("08-end-question", frame_end)]

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    done = []
    for name, fn in FRAMES:
        f = OUT / f"{name}.png"
        fn().save(f)
        done.append(f)
    sheet_im = Image.new("RGB", (W, H), (0, 0, 0))
    for k, f in enumerate(done):
        t = Image.open(f).resize((W // 3, H // 3))
        sheet_im.paste(t, ((k % 3) * W // 3, (k // 3) * H // 3))
    sheet_im.save(OUT / "vellum-sheet.png")
    print(len(done), "frames in", OUT, file=sys.stderr)
