"""Three still frames of the proposed reel look, for the owner's approval before anything is rendered.

    voice-cloner/.venv/bin/python projects/everyday-psychology-reels/reels/style/style_frames.py

The look: real footage full-bleed; a two-line hook (setup in white, twist in coral) in the top third; a paper
"evidence slip" for the study; one giant number when the study has one; the spoken caption low in the frame.
Brand colours and fonts from the brand bible (warm paper, deep ink, signal coral; Space Grotesk, Inter,
IBM Plex Mono, DM Serif Display).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = Path(__file__).resolve().parent
ROOT = S.parents[3]
FONTS = ROOT / "src" / "reckoning_pipeline" / "render" / "fonts"
W, H = 1080, 1920
PAPER, INK, CORAL, WHITE = (246, 242, 233), (32, 33, 36), (232, 93, 79), (255, 255, 255)


def font(name, size, weight=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight:
        try:
            f.set_variation_by_axes([weight] if "Inter" not in name else [size if size < 32 else 32, weight])
        except Exception:
            pass
    return f


HEAD = lambda s: font("SpaceGrotesk[wght].ttf", s, 700)
BODY = lambda s: font("Inter[opsz,wght].ttf", s, 650)
MONO = lambda s: font("IBMPlexMono-Medium.ttf", s)
SERIF = lambda s: font("DMSerifDisplay-Regular.ttf", s)


def base(src, darken_top=True):
    im = Image.open(S / src).convert("RGB").resize((W, H))
    if darken_top:
        g = Image.new("L", (1, H))
        for y in range(H):
            top = max(0.0, 1 - y / 760) * 200          # dark at the top, for the hook
            bot = max(0.0, (y - 1300) / 620) * 170     # dark at the bottom, for the caption
            g.putpixel((0, y), int(min(220, top + bot)))
        shade = Image.new("RGB", (W, H), (12, 12, 14))
        im = Image.composite(shade, im, g.resize((W, H)))
    return im


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def hook(im, setup, twist, size=96, y=190):
    """The two-line hook. Full size on the first frame; it then stays, smaller, at the top for late arrivals."""
    d = ImageDraw.Draw(im)
    for text, color in ((setup, WHITE), (twist, CORAL)):
        f = HEAD(size)
        for line in wrap(d, text, f, W - 140):
            d.text((70, y), line, font=f, fill=color, stroke_width=max(1, size // 40), stroke_fill=color)
            y += int(size * 1.08)
        y += 14
    return y


def caption(im, text, hot):
    """The spoken line, low in the frame; the current word in coral on a paper chip."""
    d = ImageDraw.Draw(im)
    f = BODY(54)
    lines = wrap(d, text, f, W - 200)
    y = 1500
    for line in lines:
        x = (W - d.textlength(line, font=f)) / 2
        for word in line.split():
            ww = d.textlength(word, font=f)
            if word.strip(".,?") == hot:
                d.rounded_rectangle((x - 10, y - 4, x + ww + 10, y + 66), 10, fill=CORAL)
            d.text((x, y), word, font=f, fill=WHITE, stroke_width=0 if word.strip(".,?") == hot else 3,
                   stroke_fill=(0, 0, 0))
            x += ww + d.textlength(" ", font=f)
        y += 74


def slip(im, label, line1, line2, tilt=-3):
    """The evidence slip: a paper card with the study's name, as if clipped to the footage."""
    card = Image.new("RGBA", (860, 470), PAPER + (255,))
    d = ImageDraw.Draw(card)
    d.rectangle((0, 0, 860, 70), fill=INK)
    d.text((34, 18), label, font=MONO(30), fill=PAPER)
    d.text((34, 110), line1, font=SERIF(64), fill=INK)
    y = 210
    for line in wrap(d, line2, BODY(40), 790):
        d.text((34, y), line, font=BODY(40), fill=(70, 70, 74))
        y += 54
    d.rectangle((34, 420, 160, 428), fill=CORAL)
    card = card.rotate(tilt, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), mask=card.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    x, y = (W - card.width) // 2, 760
    im.paste(sh, (x + 10, y + 24), sh)
    im.paste(card, (x, y), card)


def big_number(im):
    """One giant comparison: 2.99 vs 3.00, the left digit circled in coral."""
    ov = Image.new("RGBA", (W, H), (20, 20, 22, 170))
    im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    f = HEAD(250)
    for i, (num, y) in enumerate((("2.99", 560), ("3.00", 900))):
        x = (W - d.textlength(num, font=f)) / 2
        d.text((x, y), num, font=f, fill=WHITE)
        dw = d.textlength(num[0], font=f)
        d.ellipse((x - 26, y + 20, x + dw + 26, y + 300), outline=CORAL, width=12)
    d.text((W / 2, 1260), "ONE CENT APART", font=MONO(40), fill=PAPER, anchor="mm")


one = base("src-price-tag.jpg")
hook(one, "₹999 looked cheap?", "Your brain got fooled by ₹1.")
caption(one, "₹999 feels a lot cheaper than ₹1,000.", "cheaper")
one.save(S / "style-1-hook.jpg", quality=92)

two = base("src-supermarket.jpg")
hook(two, "₹999 looked cheap?", "Your brain got fooled by ₹1.", size=52, y=150)
slip(two, "THOMAS & MORWITZ · 2005", "The left-digit effect", "People judged 2.99 far cheaper than 3.00, and barely noticed 4.00 against 4.01.")
caption(two, "In 2005, two researchers tested why.", "2005,")
two.save(S / "style-2-evidence.jpg", quality=92)

three = base("src-supermarket.jpg", darken_top=False)
big_number(three)
hook(three, "₹999 looked cheap?", "Your brain got fooled by ₹1.", size=52, y=150)
caption(three, "When the first digit changed, people saw a big gap.", "first")
three.save(S / "style-3-number.jpg", quality=92)

sheet = Image.new("RGB", (W * 3 + 80, H + 40), (30, 30, 30))
for i, im in enumerate((one, two, three)):
    sheet.paste(im, (20 + i * (W + 20), 20))
sheet.resize((sheet.width // 2, sheet.height // 2)).save(S / "style-sheet.jpg", quality=88)
print("wrote", S / "style-sheet.jpg")
