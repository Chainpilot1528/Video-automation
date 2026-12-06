"""Style frames for "Who Do Institutions Really Serve?" in the Paper & Signal look (Video Editing Bible, Vol. 01).

Still mock-ups only, made before any renderer work. One frame per module the video will use.
    voice-cloner/.venv/bin/python projects/who-do-institutions-really-serve/prototype/frames.py
Writes prototype/frames/NN-name.png (1920x1080) and frames/sheet.jpg.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART = HERE.parent / "assets" / "originals"   # new public-domain pictures for this video (assets/sources.json)
FONTS = ROOT / "src" / "reckoning_pipeline" / "render" / "fonts"
OUT = HERE / "frames"
W, H = 1920, 1080

PAPER, PAPER2, INK, INK60, LINE = "#FFFFFF", "#F1F1EC", "#1B1815", "#6E6656", "#D9D4C4"
SIGNAL, SIGNAL_SCREEN = "#AD2012", "#C8281A"
M = 134          # side margin
TOTAL = 6        # plates


# --- type -------------------------------------------------------------------------------------
def bs(size, weight=900):
    f = ImageFont.truetype(str(FONTS / "BigShouldersDisplay[wght].ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def ss(size, weight=400, italic=True):
    f = ImageFont.truetype(str(FONTS / ("SourceSerif4-Italic[opsz,wght].ttf" if italic else "SourceSerif4[opsz,wght].ttf")), size)
    f.set_variation_by_axes([weight, min(60, max(8, size * 0.75))])
    return f


def rgb(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def line_runs(img, y, runs, x=None, align="center"):
    """One line of (text, font, colour) runs on a shared baseline ``y``. Returns each run's box."""
    d = ImageDraw.Draw(img)
    width = sum(f.getlength(t) for t, f, _ in runs)
    cx = (W - width) / 2 if align == "center" else x if align == "left" else x - width
    boxes = []
    for t, f, col in runs:
        d.text((cx, y), t, font=f, fill=col, anchor="ls")
        boxes.append(d.textbbox((cx, y), t, font=f, anchor="ls"))
        cx += f.getlength(t)
    return boxes


def tracked(img, xy, t, f, fill, track=0.08, anchor="l"):
    d = ImageDraw.Draw(img)
    widths = [f.getlength(c) + f.size * track for c in t]
    x, y = xy
    if anchor == "r":
        x -= sum(widths) - f.size * track
    elif anchor == "m":
        x -= (sum(widths) - f.size * track) / 2
    for c, w in zip(t, widths):
        d.text((x, y), c, font=f, fill=fill, anchor="ls")
        x += w


# --- surfaces ---------------------------------------------------------------------------------
def grain(img, amount=6.0, seed=3):
    """Fine film grain (about 2-3%) over everything, cards included, to glue sources together."""
    import numpy as np
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    n = np.random.default_rng(seed).normal(0, amount, (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8)).convert("RGBA")


def card(bg=PAPER2):
    return Image.new("RGBA", (W, H), rgb(bg))


def ledger(img, index=None, on_dark=False):
    """The Ledger Rule: a thin rule with ticks, the wordmark top-left, the plate index top-right."""
    d = ImageDraw.Draw(img)
    col = rgb("#4a443c") if on_dark else rgb(LINE)
    d.rectangle([M, 119, W - M, 120], fill=col)
    for x in range(M, W - M + 1, 96):
        d.rectangle([x, 114, x + 1, 120], fill=col)
    ink = rgb(PAPER, 178) if on_dark else rgb(INK, 178)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    tracked(layer, (M, 100), "RECKONING SELF", bs(28, 700), ink)
    if index:
        tracked(layer, (W - M, 100), f"{index:02d} / {TOTAL:02d}", bs(28, 700), ink, anchor="r")
    img.alpha_composite(layer)


def stamp(img, name, rest, x=M, y=965, on_dark=False):
    """The Source Stamp: Name (600) + rest (italic) with a small red tick, lower third."""
    d = ImageDraw.Draw(img)
    ink, soft = (PAPER, "#CFC8BA") if on_dark else (INK, INK60)
    d.line([(x, y - 14), (x + 8, y - 4), (x + 24, y - 30)], fill=SIGNAL_SCREEN if on_dark else SIGNAL, width=4, joint="curve")
    f1, f2 = ss(40, 600, italic=False), ss(40, 400)
    d.text((x + 40, y), name, font=f1, fill=ink, anchor="ls")
    d.text((x + 40 + f1.getlength(name) + 12, y), rest, font=f2, fill=soft, anchor="ls")


def pill(img, t="SOURCES IN THE DESCRIPTION"):
    f = bs(28, 600)
    w = tracked_len = f.getlength(t) + len(t) * 2 + 56
    x1, y0 = W - M, 150
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x1 - w, y0, x1, y0 + 52], radius=26, fill=INK)
    tracked(img, (x1 - w / 2, y0 + 36), t, f, PAPER, track=0.06, anchor="m")
    return tracked_len


# --- the Reckoning Mark -------------------------------------------------------------------------
def _stroke(img, pts, width=7, color=SIGNAL, seed=1):
    """A marker-pen stroke: two slightly offset passes, uneven like a real pen."""
    rnd = random.Random(seed)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k in range(2):
        jit = [(x + rnd.uniform(-1.2, 1.2), y + rnd.uniform(-1.2, 1.2) + k * 1.5) for x, y in pts]
        d.line(jit, fill=rgb(color, 235 if k == 0 else 150), width=width - k * 2, joint="curve")
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.6)))


def underline(img, x0, x1, y, seed=1, color=SIGNAL, width=7):
    rnd = random.Random(seed)
    n = 24
    pts = [(x0 + (x1 - x0) * i / n, y + 5 * math.sin(i / n * math.pi) * 0.6 - 4 * i / n + rnd.uniform(-1, 1)) for i in range(n + 1)]
    _stroke(img, pts, width, color, seed)


def circle(img, box, seed=2, color=SIGNAL, width=7):
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    rnd = random.Random(seed)
    pts = []
    for i in range(0, 61):          # a little over a full turn, the start and end not quite meeting
        a = math.radians(-160 + i * 6.3)
        wob = 1 + 0.04 * math.sin(i / 4) + rnd.uniform(-0.01, 0.01)
        pts.append((cx + rx * wob * math.cos(a), cy + ry * wob * math.sin(a) - 0.25 * i))
    _stroke(img, pts, width, color, seed)


def strike(img, x0, x1, y, seed=3, color=SIGNAL, width=9):
    pts = [(x0 + (x1 - x0) * i / 12, y + 6 - 12 * i / 12) for i in range(13)]
    _stroke(img, pts, width, color, seed)


# --- pictures -----------------------------------------------------------------------------------
TRIM = {  # scanned borders, captions and damaged edges to cut off: (left, top, right, bottom) fractions
    "arc-hospital-waiting-1946.jpg": (0.04, 0.05, 0.04, 0.08), "arc-dispensary-waiting-1946.jpg": (0.03, 0.04, 0.04, 0.04),
    "arc-savings-bank-1924.jpg": (0.01, 0.03, 0.01, 0.08), "arc-senate-reading-room.jpg": (0.03, 0.03, 0.03, 0.04),
    "arc-hearing-1919.jpg": (0.06, 0.38, 0.06, 0.05), "arc-writers-building-1920s.jpg": (0.03, 0.06, 0.03, 0.03),
    "arc-breadline-1932.jpg": (0.0, 0.0, 0.0, 0.0), "arc-dead-letter-office.jpg": (0.03, 0.03, 0.03, 0.06), "arc-va-hospital-1940.jpg": (0.0, 0.1, 0.0, 0.0),
    "art-rowlandson-bow-street-1808": (0.21, 0.17, 0.21, 0.27), "art-gardner-armory-ward-1863.jpg": (0.06, 0.06, 0.06, 0.08),
    "art-rowlandson-bow-street-1808.jpg": (0.21, 0.17, 0.21, 0.27), "art-dak-runner-1850.jpg": (0.04, 0.04, 0.04, 0.1),
    "arc-bombay-gpo-frith.jpg": (0.06, 0.34, 0.06, 0.06), "arc-writers-building-frith.jpg": (0.06, 0.38, 0.06, 0.08),
    "arc-house-post-office-committee-1913.jpg": (0.03, 0.03, 0.03, 0.04), "arc-press-room-1899.jpg": (0.03, 0.03, 0.03, 0.03),
}


def cover(name, w, h, focus=(0.5, 0.5)):
    im = Image.open(ART / name).convert("RGB")
    l, t, r, b = TRIM.get(name, (0, 0, 0, 0))
    im = im.crop((round(im.width * l), round(im.height * t), round(im.width * (1 - r)), round(im.height * (1 - b))))
    s = max(w / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    ox, oy = round((im.width - w) * focus[0]), round((im.height - h) * focus[1])
    return im.crop((ox, oy, ox + w, oy + h))


def grade(im):
    """The Reckoning base look: saturation down, shadows lifted to Ink, a warm lift in the highlights."""
    im = ImageEnhance.Color(im).enhance(0.85)
    r, g, b = im.split()
    r = r.point(lambda v: round(27 + v * (238 - 27) / 255))
    g = g.point(lambda v: round(24 + v * (236 - 24) / 255))
    b = b.point(lambda v: round(21 + v * (226 - 21) / 255))
    return Image.merge("RGB", (r, g, b))


def signal_pass(im):
    """Black and white, with only the reds left in colour."""
    hsv = im.convert("HSV")
    h, s, v = hsv.split()
    mask = Image.merge("RGB", (h, s, v)).point(lambda x: x)
    hm = h.point(lambda x: 255 if (x < 14 or x > 240) else 0)
    sm = s.point(lambda x: 255 if x > 70 else 0)
    keep = Image.composite(hm, Image.new("L", im.size, 0), sm).filter(ImageFilter.GaussianBlur(2))
    grey = ImageEnhance.Contrast(im.convert("L")).enhance(1.1).convert("RGB")
    return Image.composite(im, grey, keep)


def window(img, picture, box, radius=24):
    """M8: footage in a rounded window on paper, with a 1 px Line border and a soft shadow."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 8, x1, y1 + 8], radius=radius, fill=rgb(INK, 51))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(15)))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    img.paste(picture.resize((w, h)) if picture.size != (w, h) else picture, (x0, y0), mask)
    ImageDraw.Draw(img).rounded_rectangle([x0, y0, x1, y1], radius=radius, outline=LINE, width=2)


def scrim(img, amount=0.42):
    img.alpha_composite(Image.new("RGBA", img.size, rgb(INK, round(255 * amount))))


def vignette(img, strength=150):
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse([-W * 0.15, -H * 0.25, W * 1.15, H * 1.25], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(120)).point(lambda x: round((255 - x) * strength / 255))
    img.alpha_composite(Image.composite(Image.new("RGBA", img.size, rgb(INK)), Image.new("RGBA", img.size, (0, 0, 0, 0)), v))


def note(img, t):
    """A small prototype note in the corner (not part of the design)."""
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONTS / "IBMPlexMono-Medium.ttf"), 22)
    w = f.getlength(t) + 28
    d.rounded_rectangle([W - 24 - w, H - 64, W - 24, H - 24], radius=8, fill=(255, 236, 140, 235))
    d.text((W - 24 - w + 14, H - 36), t, font=f, fill="#3a3000", anchor="ls")


def save(img, name, proto=None):
    OUT.mkdir(parents=True, exist_ok=True)
    img = grain(img)
    if proto:
        note(img, proto)
    img.convert("RGB").save(OUT / f"{name}.png")
    return OUT / f"{name}.png"


frames = []

# 01 · Cold open (M1, no Ledger Rule): the closing question, asked first.
img = card()
line_runs(img, 360, [("if this institution disappeared tomorrow,", ss(60), INK60)])
line_runs(img, 450, [("what would we actually", ss(64, 500), INK)])
b = line_runs(img, 780, [("LOSE?", bs(300, 900), INK)])[0]
underline(img, b[0] - 6, b[2] - 40, 822, seed=4, width=9)
frames.append(save(img, "01-cold-open", "M1 cold open · words blur in on the voice"))

# 02 · Ident (M0)
img = card()
d = ImageDraw.Draw(img)
d.rectangle([M, 600, W - M, 601], fill=LINE)
for x in range(M, W - M + 1, 96):
    d.rectangle([x, 594, x + 1, 601], fill=LINE)
tracked(img, (W / 2, 560), "RECKONING SELF", bs(120, 700), INK, track=0.08, anchor="m")
frames.append(save(img, "02-ident", "M0 ident · 2.5 s, rule draws left to right"))

# 03 · Plate title over graded footage
img = Image.new("RGBA", (W, H))
img.paste(grade(cover("arc-hospital-waiting-1946.jpg", W, H, (0.5, 0.4))))
scrim(img, 0.5)
low = Image.new("L", (W, H), 0)
ImageDraw.Draw(low).rectangle([0, 480, 1500, H], fill=150)
img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgb(INK)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), low.filter(ImageFilter.GaussianBlur(140))))
ledger(img, 1, on_dark=True)
tracked(img, (M, 560), "PLATE 01", bs(46, 800), SIGNAL_SCREEN, track=0.1)
line_runs(img, 760, [("THE WAITING ROOM", bs(210, 900), PAPER)], x=M - 6, align="left")
line_runs(img, 840, [("where the patient becomes an afterthought", ss(56), "#E4DDCF")], x=M, align="left")
stamp(img, "Russell Lee,", "hospital waiting room, Kentucky, 1946 (US National Archives)", y=985, on_dark=True)
frames.append(save(img, "03-plate-title", "Plate title · public-domain archive photo, graded"))

# 04 · Paper Card (M1) with the Ledger Rule: connector words small, one huge keyword, one mark.
img = card()
ledger(img, 1)
line_runs(img, 360, [("somewhere in all that activity,", ss(60), INK60)])
line_runs(img, 445, [("the patient became an", ss(64, 500), INK)])
b = line_runs(img, 720, [("AFTERTHOUGHT", bs(250, 900), INK)])[0]
underline(img, b[0], b[2], 760, seed=7, width=9)
frames.append(save(img, "04-paper-card", "M1 paper card · drift 100→103%"))

# 05 · Window on Paper (M8): a painting in a rounded window, the maze of counters beside it.
img = card()
ledger(img, 1)
window(img, grade(cover("arc-dispensary-waiting-1946.jpg", 980, 640, (0.5, 0.5))), (M, 240, M + 980, 880))
f = bs(92, 700)
for i, (t, col) in enumerate([("REGISTRATION.", INK), ("APPROVALS.", INK), ("FORMS.", INK), ("ANOTHER DEPARTMENT.", INK)]):
    line_runs(img, 360 + i * 118, [(t, f, col)], x=M + 1040, align="left")
line_runs(img, 860, [("everyone following a procedure", ss(54), INK60)], x=M + 1044, align="left")
b = ImageDraw.Draw(img).textbbox((M + 1040, 360 + 3 * 118), "ANOTHER DEPARTMENT.", font=f, anchor="ls")
strike(img, b[0] - 6, b[2] + 6, (b[1] + b[3]) / 2 + 4, seed=5)
frames.append(save(img, "05-window-on-paper", "M8 window · words land one per beat"))

# 06 · Diagram Build (M7): new duties stacked on an old foundation that was never redesigned.
img = card()
ledger(img, 2)
tracked(img, (M, 230), "PLATE 02  ·  THE OLD MACHINE", bs(36, 700), INK60, track=0.08)
d = ImageDraw.Draw(img)
cx, base_y, bw, bh = 900, 700, 820, 120
d.rectangle([cx - bw / 2, base_y, cx + bw / 2, base_y + bh], outline=INK, width=4)
ImageDraw.Draw(img).text((cx, base_y + 82), "REVENUE  ·  ORDER  ·  CONTROL", font=bs(64, 700), fill=INK, anchor="ms")
line_runs(img, base_y + bh + 80, [("the district machinery, built under colonial rule", ss(38), INK60)], x=cx, align="center") if False else ImageDraw.Draw(img).text((cx, base_y + bh + 84), "the district machinery, built under colonial rule", font=ss(38), fill=INK60, anchor="ms")
layers = ["EDUCATION", "HEALTHCARE", "WELFARE", "DEVELOPMENT"]
for i, t in enumerate(layers):
    y1 = base_y - 16 - i * 104
    off = (-1) ** i * (18 + i * 6)
    d.rectangle([cx - 320 + off, y1 - 92, cx + 320 + off, y1], outline=LINE, width=4, fill="#F7F6F1")
    line_runs(img, y1 - 26, [(t, bs(50, 600), INK60)], x=cx + off, align="center") if False else None
    d.text((cx + off, y1 - 26), t, font=bs(58, 600), fill=INK60, anchor="ms")
line_runs(img, 330, [("added after 1947", ss(44), INK60)], x=cx + 380, align="left")
circle(img, (cx - bw / 2 - 34, base_y - 26, cx + bw / 2 + 34, base_y + bh + 26), seed=8)
line_runs(img, 775, [("never", ss(52, 500), SIGNAL), (" redesigned", ss(52), INK)], x=cx + bw / 2 + 60, align="left")
stamp(img, "Rashmi Sharma,", "Organisation Through Neglect · Centre for Policy Research, 2023")
frames.append(save(img, "06-diagram", "M7 diagram · layers draw on as they are named"))

# 07 · Paper Proof (M14): the study's title page on a tilted sheet, a highlighter drawing on.
img = card("#E9E7DF")
ledger(img, 2)
sheet = Image.new("RGBA", (900, 1160), rgb(PAPER))
sd = ImageDraw.Draw(sheet)
sd.text((80, 150), "Organisation Through Neglect", font=ss(58, 600, italic=False), fill=INK, anchor="ls")
sd.text((80, 210), "Rashmi Sharma  ·  Centre for Policy Research  ·  2023", font=ss(28), fill=INK60, anchor="ls")
sd.rectangle([80, 240, 820, 242], fill=LINE)
rnd = random.Random(9)
for i in range(22):
    y = 300 + i * 36
    w = 740 if i % 6 != 5 else rnd.randint(300, 600)
    sd.rectangle([80, y, 80 + w, y + 12], fill="#CFCAC0")
hl = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
ImageDraw.Draw(hl).rectangle([70, 300 + 8 * 36 - 10, 820, 300 + 9 * 36 + 22], fill=rgb(SIGNAL, 70))
sheet.alpha_composite(hl)
sheet = sheet.rotate(-9, expand=True, resample=Image.BICUBIC)
sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
sh.paste((27, 24, 21, 60), (620, 170), sheet.split()[3])
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
img.alpha_composite(sheet, (590, 120))
stamp(img, "Rashmi Sharma,", "Centre for Policy Research, 2023")
frames.append(save(img, "07-paper-proof", "M14 · real title page goes here (grey = stand-in)"))

# 08 · Numeral Slam (M6) on an Ink card (a heavy line: wrongful convictions).
img = card(INK)
ledger(img, 3, on_dark=True)
tracked(img, (M, 230), "PLATE 03  ·  THE SYSTEM CAN'T BE WRONG", bs(36, 700), "#9A9284", track=0.08)
b = line_runs(img, 640, [("700+", bs(320, 900), PAPER)])[0]
circle(img, (b[0] - 70, b[1] - 50, b[2] + 70, b[3] + 40), seed=11, color=SIGNAL_SCREEN, width=8)
line_runs(img, 770, [("sub-postmasters prosecuted on Horizon evidence", ss(56), "#E4DDCF")])
stamp(img, "Criminal Cases Review Commission:", "the largest series of wrongful convictions in UK legal history",
      on_dark=True)
frames.append(save(img, "08-numeral-slam", "M6 · counts up 0→700, circle 6 frames after"))

# 09 · Split comparison (M13): what the system said / what the people said.
img = card()
ledger(img, 3)
line_runs(img, 250, [("who had to ", ss(64), INK60), ("prove it", ss(64, 500), SIGNAL), ("?", ss(64), INK60)])
left = grade(cover("arc-savings-bank-1924.jpg", 760, 520, (0.5, 0.5)))
window(img, left, (M + 20, 330, M + 780, 850))
d = ImageDraw.Draw(img)
d.rounded_rectangle([W - M - 780, 330, W - M - 20, 850], radius=24, fill=INK)
line_runs(img, 560, [("THE SYSTEM", bs(96, 900), PAPER)], x=W - M - 400, align="center") if False else None
for t, y, f, c in [("THE SYSTEM", 540, bs(110, 900), PAPER), ("IS WRONG.", 660, bs(110, 900), PAPER)]:
    tw = f.getlength(t)
    d.text((W - M - 400 - tw / 2, y), t, font=f, fill=c, anchor="ls")
d.text((W - M - 400 - ss(40).getlength("what they kept saying, for years") / 2, 760), "what they kept saying, for years",
       font=ss(40), fill="#CFC8BA", anchor="ls")
stamp(img, "Horizon,", "Post Office accounts (Fujitsu)", x=M + 20, y=915)
stamp(img, "Sub-postmasters,", "concerns public from 2009", x=W - M - 780, y=915)
frames.append(save(img, "09-split", "M13 split · labels in Source Stamp style"))

# 10 · Diagram Build (M7): the reported wait stays flat; the real wait climbs.
img = card()
ledger(img, 4)
pill(img)
tracked(img, (M, 230), "PLATE 04  ·  PHOENIX, 2014", bs(36, 700), INK60, track=0.08)
line_runs(img, 330, [("the number that replaced the ", ss(60), INK), ("patient", ss(60, 500), SIGNAL)], x=M, align="left")
d = ImageDraw.Draw(img)
x0, x1, y0, yb = M + 60, W - M - 380, 420, 860
d.line([(x0, yb), (x1, yb)], fill=INK, width=4)
d.line([(x0, y0), (x0, yb)], fill=LINE, width=3)
for i in range(1, 5):
    d.line([(x0, yb - i * 100), (x1, yb - i * 100)], fill="#E4E0D3", width=2)
rep = [(x0, yb - 170), (x1, yb - 180)]
act = [(x0 + (x1 - x0) * t, yb - 170 - 300 * t ** 1.6) for t in [i / 40 for i in range(41)]]
gap = Image.new("RGBA", img.size, (0, 0, 0, 0))
ImageDraw.Draw(gap).polygon(act + [rep[1], rep[0]], fill=rgb(SIGNAL, 26))
img.alpha_composite(gap)
d.line(rep, fill=INK, width=5)
d.line(act, fill=SIGNAL, width=6, joint="curve")
d.text((x1 + 24, rep[1][1] + 12), "reported wait", font=ss(42), fill=INK, anchor="ls")
d.text((x1 + 24, act[-1][1] + 14), "actual wait", font=ss(42, 500), fill=SIGNAL, anchor="ls")
d.text((x1 + 24, (act[-1][1] + rep[1][1]) / 2 + 14), "the difference\nyou live in", font=ss(36), fill=INK60)
d.text((x0, yb + 50), "time on the list  →", font=ss(34), fill=INK60, anchor="ls")
stamp(img, "VA Office of Inspector General,", "Phoenix review, 2014")
frames.append(save(img, "10-chart", "M7 · illustrative shape, not data · pill top-right"))

# 11 · Word Swap (M11): Goodhart's law, one changing word.
img = card()
ledger(img, 4)
line_runs(img, 360, [("when a measure becomes a target,", ss(60), INK60)])
f = bs(220, 900)
ghost = Image.new("RGBA", img.size, (0, 0, 0, 0))
ImageDraw.Draw(ghost).text((W / 2 - 40, 610), "EXAM SCORES", font=f, fill=rgb(INK, 60), anchor="ms")
b = line_runs(img, 620, [("WAITING TIMES", f, INK)])[0]
underline(img, b[0], b[2], 655, seed=12, width=9)
line_runs(img, 760, [("stop telling you the truth.", ss(64, 500), INK)])
stamp(img, "Charles Goodhart,", "1975 (as commonly stated)")
frames.append(save(img, "11-word-swap", "M11 · exam scores → tasks done → waiting times"))

# 12 · The Reading Room (M3): a public-domain interior with a framed screen; archival footage plays on it.
img = Image.new("RGBA", (W, H))
room = grade(cover("arc-senate-reading-room.jpg", W, H, (0.5, 0.45)))
img.paste(room)
sx0, sy0, sx1, sy1 = 1010, 250, 1560, 560
glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
ImageDraw.Draw(glow).rectangle([sx0 - 30, sy0 - 30, sx1 + 30, sy1 + 30], fill=(255, 240, 210, 46))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(img)
d.rectangle([sx0 - 18, sy0 - 18, sx1 + 18, sy1 + 18], fill="#2a2018")
screen = ImageEnhance.Brightness(grade(cover("arc-hearing-1919.jpg", sx1 - sx0, sy1 - sy0, (0.5, 0.6)))).enhance(1.12)
img.paste(screen, (sx0, sy0))
refl = Image.new("RGBA", (sx1 - sx0, sy1 - sy0), (255, 255, 255, 0))
ImageDraw.Draw(refl).polygon([(0, 0), (180, 0), (60, sy1 - sy0), (0, sy1 - sy0)], fill=(255, 255, 255, 14))
img.alpha_composite(refl, (sx0, sy0))
cap = "a hearing, 1919: the institution answers questions"
f = bs(56, 600)
cw = f.getlength(cap) + 64
pl = Image.new("RGBA", img.size, (0, 0, 0, 0))
ImageDraw.Draw(pl).rounded_rectangle([(sx0 + sx1) / 2 - cw / 2, 640, (sx0 + sx1) / 2 + cw / 2, 724], radius=16, fill=rgb(INK, 178))
img.alpha_composite(pl)
ImageDraw.Draw(img).text(((sx0 + sx1) / 2, 700), cap, font=f, fill=PAPER, anchor="ms")
frames.append(save(img, "12-reading-room", "M3 · Senate Reading Room, LoC c.1900 + screen in code"))

# 13 · Signal Pass: black and white, reds kept (or a mark added when there is no red).
img = Image.new("RGBA", (W, H))
pic = signal_pass(cover("arc-post-office-1809.jpg", W, H, (0.5, 0.5)))
img.paste(grade(pic))
vignette(img, 120)
band = Image.new("L", (W, H), 0)
ImageDraw.Draw(band).rectangle([0, 760, W, H], fill=170)
img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgb(INK)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), band.filter(ImageFilter.GaussianBlur(90))))
line_runs(img, 900, [("the machinery keeps ", bs(76, 600), PAPER), ("running", ss(76, 500), "#E8604F")])
frames.append(save(img, "13-signal-pass", "Signal Pass · 6-frame drop to B&W, hold 2-4 s"))

# 14 · The Limit Beat (M5): the honest part. No Ledger Rule, generous space.
img = card()
tracked(img, (M, 200), "THE HONEST PART", bs(32, 700), INK60, track=0.1)
line_runs(img, 470, [("Three stories aren't proof that every institution fails.", ss(62), INK60)], x=M, align="left")
line_runs(img, 560, [("Many work. Many people inside them care.", ss(62), INK60)], x=M, align="left")
line_runs(img, 650, [("The pattern is the incentive, not the person.", ss(62), INK60)], x=M, align="left")
fb = ss(62)
x_a = M + fb.getlength("Three stories ")
underline(img, x_a, x_a + fb.getlength("aren't proof"), 488, seed=15)
frames.append(save(img, "14-limit-beat", "M5 · music drops 4-6 dB, 4-6 s holds"))

# 15 · End card (M15): the closing question, the wordmark, two areas left for YouTube's end screen.
img = Image.new("RGBA", (W, H))
bg = grade(cover("arc-senate-reading-room.jpg", W, H, (0.5, 0.5)))
img.paste(Image.blend(Image.new("RGB", (W, H), PAPER2), bg, 0.2))
ledger(img, 6)
line_runs(img, 330, [("If this institution disappeared tomorrow,", ss(60), INK)], x=M, align="left")
line_runs(img, 410, [("what would society actually ", ss(60), INK), ("lose", ss(60, 500), SIGNAL), ("?", ss(60), INK)],
          x=M, align="left")
line_runs(img, 480, [("tell us in the comments", ss(40), INK60)], x=M, align="left")
d = ImageDraw.Draw(img)
for box in [(M, 600, M + 640, 960), (M + 720, 600, M + 1080, 960)]:
    for k in range(0, 2 * (box[2] - box[0] + box[3] - box[1]), 24):
        pass
    d.rounded_rectangle(box, radius=12, outline="#B9B3A3", width=2)
d.text((M + 320, 790), "next video", font=ss(34), fill="#8F887A", anchor="mm")
d.text((M + 900, 790), "subscribe", font=ss(34), fill="#8F887A", anchor="mm")
tracked(img, (W - M, 960), "RECKONING SELF", bs(44, 700), INK, track=0.08, anchor="r")
frames.append(save(img, "15-end-card", "M15 · boxes = YouTube end-screen areas, 15-20 s"))

# 16 · Thumbnail (T3 · The Strike): graded painting, the belief struck in red, a one-word correction.
th = Image.new("RGBA", (W, H))
th.paste(grade(cover("arc-breadline-1932.jpg", W, H, (0.5, 0.3))))
scrim(th, 0.35)
vignette(th, 140)
f = bs(330, 900)
b = line_runs(th, 470, [("SERVE", f, PAPER)], x=M, align="left")[0]
strike(th, b[0] - 20, b[2] + 20, (b[1] + b[3]) / 2 + 10, seed=16, color=SIGNAL_SCREEN, width=28)
line_runs(th, 860, [("SURVIVE", f, PAPER)], x=M, align="left")
frames.append(save(th, "16-thumbnail", "T3 thumbnail · title: Who Do Institutions Really Serve?"))

# 17 · Plate title for India: the Writers' Building, Calcutta, seat of the colonial administration.
img = Image.new("RGBA", (W, H))
img.paste(grade(cover("arc-writers-building-1920s.jpg", W, H, (0.5, 0.4))))
scrim(img, 0.5)
low = Image.new("L", (W, H), 0)
ImageDraw.Draw(low).rectangle([0, 480, 1500, H], fill=150)
img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgb(INK)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), low.filter(ImageFilter.GaussianBlur(140))))
ledger(img, 2, on_dark=True)
tracked(img, (M, 560), "PLATE 02", bs(46, 800), SIGNAL_SCREEN, track=0.1)
line_runs(img, 760, [("THE OLD MACHINE", bs(210, 900), PAPER)], x=M - 6, align="left")
line_runs(img, 840, [("built to collect revenue, asked to deliver welfare", ss(56), "#E4DDCF")], x=M, align="left")
stamp(img, "Writers' Building,", "Calcutta, c. 1920s: the seat of colonial administration", y=985, on_dark=True)
frames.append(save(img, "17-plate-02", "Plate title · archive photo, graded"))

# 18 · The tree (Plate 05): a painting held long, with the metaphor in the serif on an Ink scrim.
img = Image.new("RGBA", (W, H))
img.paste(grade(cover("art-dahl-oak-winter.jpg", W, H, (0.6, 0.4))))
vignette(img, 150)
band = Image.new("L", (W, H), 0)
ImageDraw.Draw(band).rectangle([0, 0, 900, H], fill=190)
img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgb(INK)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), band.filter(ImageFilter.GaussianBlur(120))))
line_runs(img, 430, [("a tree's purpose", ss(60), "#E4DDCF")], x=M, align="left")
line_runs(img, 520, [("isn't to protect", ss(60), "#E4DDCF")], x=M, align="left")
b = line_runs(img, 690, [("ITS BRANCHES", bs(170, 900), PAPER)], x=M - 4, align="left")[0]
underline(img, b[0], b[2], 728, seed=18, color=SIGNAL_SCREEN, width=9)
stamp(img, "J. C. Dahl,", "Oak Tree by the Elbe in Winter, 1853", y=985, on_dark=True)
frames.append(save(img, "18-tree", "Plate 05 · held painting, drift 100→104%"))

# 19 · Signal Pass on the VA postcard: only the red flowers stay in colour.
img = Image.new("RGBA", (W, H))
img.paste(grade(signal_pass(cover("arc-va-hospital-1940.jpg", W, H, (0.5, 0.55)))))
vignette(img, 110)
band = Image.new("L", (W, H), 0)
ImageDraw.Draw(band).rectangle([0, 0, W, 300], fill=170)
img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgb(INK)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), band.filter(ImageFilter.GaussianBlur(90))))
line_runs(img, 200, [("the building looked fine. ", bs(80, 600), PAPER), ("the list didn't", ss(80, 500), "#E8604F"), (".", bs(80, 600), PAPER)])
frames.append(save(img, "19-signal-pass-va", "Signal Pass · VA hospital postcard, 1940"))

# 20 · Archival montage (M4): a burst of 1 s shots cut on the stressed words, one word each, centre screen.
img = card(INK)
shots = [("arc-file-cabinet-1892.jpg", "FILES."), ("arc-dead-letter-office.jpg", "COUNTERS."), ("arc-savings-bank-1924.jpg", "LEDGERS."),
         ("art-rowlandson-bow-street-1808.jpg", "HEARINGS."), ("arc-house-post-office-committee-1913.jpg", "COMMITTEES.")]
tw, th_, gap = 340, 520, 18
x = (W - (5 * tw + 4 * gap)) / 2
for i, (name, word) in enumerate(shots):
    tile = Image.new("RGBA", (tw, th_))
    tile.paste(grade(cover(name, tw, th_, (0.5, 0.45))))
    shade = Image.new("RGBA", (tw, th_), (0, 0, 0, 0))
    ImageDraw.Draw(shade).rectangle([0, th_ - 170, tw, th_], fill=rgb(INK, 150))
    tile.alpha_composite(shade.filter(ImageFilter.GaussianBlur(30)))
    ImageDraw.Draw(tile).text((tw / 2, th_ - 50), word, font=bs(58, 600), fill=PAPER, anchor="ms")
    img.alpha_composite(tile, (round(x + i * (tw + gap)), 250))
    ImageDraw.Draw(img).text((x + i * (tw + gap), 820), f"0:0{i}.0  ·  1.0 s", font=bs(30, 700), fill="#8A8273")
line_runs(img, 180, [("the machinery: one picture per stressed word", ss(48), "#CFC8BA")])
line_runs(img, 920, [("ends on a held shot with a slow push (2-4 s)", ss(40), "#8A8273")])
frames.append(save(img, "20-montage", "M4 burst · 4-8 shots at ~1 s, shown as a strip"))

# 21 · Cut-out collage (M9): India's old machinery as prints on Paper 2, tilted no more than 3 degrees.
img = card()
ledger(img, 2)
def paper_print(name, box, tilt, focus=(0.5, 0.5)):
    x0, y0, w, h = box
    pic = grade(cover(name, w, h, focus)).convert("RGBA")
    framed = Image.new("RGBA", (w + 24, h + 24), rgb(PAPER))
    framed.alpha_composite(pic, (12, 12))
    framed = framed.rotate(tilt, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.paste((27, 24, 21, 64), (x0 + 6, y0 + 14), framed.split()[3])
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(framed, (x0, y0))
paper_print("arc-writers-building-frith.jpg", (M, 250, 760, 330), -2.0)
paper_print("art-dak-runner-1850.jpg", (M + 40, 590, 520, 400), 2.5, (0.5, 0.4))
paper_print("arc-bombay-gpo-frith.jpg", (M + 820, 300, 520, 420), 1.5, (0.5, 0.6))
line_runs(img, 820, [("revenue,", ss(56), INK60), (" order,", ss(56), INK60), (" control", ss(56, 500), SIGNAL)], x=M + 640, align="left")
line_runs(img, 890, [("the jobs it was built for", ss(44), INK60)], x=M + 640, align="left")
tracked(img, (W - M, 300), "CALCUTTA", bs(30, 700), INK60, track=0.1, anchor="r")
tracked(img, (W - M, 345), "BOMBAY", bs(30, 700), INK60, track=0.1, anchor="r")
tracked(img, (W - M, 390), "c. 1850-1870", bs(30, 700), INK60, track=0.1, anchor="r")
frames.append(save(img, "21-collage-india", "M9 collage · Frith photos + a c.1850 painting"))

# 22 · Plate 04 title over a Civil War soldiers' ward: the oldest promise to veterans.
img = Image.new("RGBA", (W, H))
img.paste(grade(cover("art-gardner-armory-ward-1863.jpg", W, H, (0.5, 0.5))))
scrim(img, 0.45)
low = Image.new("L", (W, H), 0)
ImageDraw.Draw(low).rectangle([0, 480, 1500, H], fill=150)
img.alpha_composite(Image.composite(Image.new("RGBA", (W, H), rgb(INK)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), low.filter(ImageFilter.GaussianBlur(140))))
ledger(img, 4, on_dark=True)
tracked(img, (M, 560), "PLATE 04", bs(46, 800), SIGNAL_SCREEN, track=0.1)
line_runs(img, 760, [("THE NUMBER GAME", bs(210, 900), PAPER)], x=M - 6, align="left")
line_runs(img, 840, [("when the waiting list becomes the thing to manage", ss(56), "#E4DDCF")], x=M, align="left")
stamp(img, "Alexander Gardner,", "Armory Square Hospital, Ward K, c. 1863 (The Met)", y=985, on_dark=True)
frames.append(save(img, "22-plate-04", "Plate title · Civil War hospital ward, The Met"))

# Contact sheet: 4 x 6 at 480 px wide.
sheet = Image.new("RGB", (4 * 480 + 5 * 12, 6 * 270 + 7 * 12), "#8a8a8a")
for i, p in enumerate(frames):
    im = Image.open(p).resize((480, 270), Image.LANCZOS)
    sheet.paste(im, (12 + (i % 4) * 492, 12 + (i // 4) * 282))
sheet.save(OUT / "sheet.jpg", quality=90)
print(len(frames), "frames")
