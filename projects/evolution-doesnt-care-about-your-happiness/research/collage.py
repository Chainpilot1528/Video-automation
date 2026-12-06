"""The visual plan as a collage: every painting and clip idea, level by level (16:9 frames, as they'd fill the screen)."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

C = Path(__file__).resolve().parent / "candidates"
GEORGIA = "/System/Library/Fonts/Supplemental/Georgia.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
CLIP = "clip"   # a real video clip, chosen from Pexels/Pixabay after approval

# (section title, [(image name or CLIP, centre x, centre y, line it sits under, template)])
PLAN = [
    ("COLD OPEN  0:00-1:05", [
        ("dehooch", .5, .5, "You finally get what you wanted", "descent_open"),
        (CLIP, 0, 0, "clip: a key turning in a new front door", "footage"),
        ("moneychanger", .5, .55, "A number in your bank account", "descent_double"),
        (CLIP, 0, 0, "clip: keys dropped on a kitchen table", "footage"),
        (CLIP, 0, 0, "clip: a phone lighting up in a dark room", "footage"),
        ("wanderer", .5, .45, "Each level down… older and stranger", "descent_keyline"),
    ]),
    ("LEVEL 1  The finish line that moves", [
        ("hammershoi", .5, .5, "LEVEL 1 card + the first week in a new home", "descent_level"),
        ("hammershoi2", .5, .5, "You stop seeing the light", "descent_double"),
        ("friedrich_w", .5, .45, "Hedonic adaptation", "descent_keyline"),
        ("treadmill", .5, .5, "The hedonic treadmill (a real 1800s prison treadmill)", "descent_burst"),
        (CLIP, 0, 0, "clip: unboxing, then the box in the bin", "footage"),
    ]),
    ("LEVEL 2  Wanting is not liking", [
        ("tantalus", .5, .4, "LEVEL 2 card: Tantalus, always reaching", "descent_level"),
        ("vermeer_ltr", .5, .45, "Waiting for the message", "descent_open"),
        ("vermeer_lute", .55, .45, "Then it arrived…", "descent_double"),
        ("tantalus", .3, .3, "Berridge & Robinson (name card, no photo)", "descent_thinker"),
        ("keys", .45, .55, "Rats still enjoyed the taste of sugar (still life)", "descent_keyline"),
        (CLIP, 0, 0, "clip: thumb scrolling a feed", "footage"),
    ]),
    ("LEVEL 3  A world that didn't care if you were happy", [
        ("cole_savage", .5, .5, "LEVEL 3 card: tens of thousands of years ago", "descent_level"),
        ("piero_hunt", .5, .5, "Food has to be found", "descent_open"),
        ("stubbs_lion", .5, .5, "Predators have to be avoided", "descent_keyline"),
        ("darwin", .5, .35, "Natural selection (Darwin portrait card)", "descent_thinker"),
        (CLIP, 0, 0, "clip: campfire at night, sparks rising", "footage"),
    ]),
    ("LEVEL 4  The ancient mind in a modern feed", [
        ("cole_consum", .5, .5, "LEVEL 4 card: the world of plenty", "descent_level"),
        ("frith_rail", .5, .5, "Crowds: the comparison group is the world", "descent_double"),
        ("hogarth", .5, .5, "Status", "descent_keyline"),
        (CLIP, 0, 0, "clips: food delivery, shopping, city crowds (burst)", "descent_burst"),
        (CLIP, 0, 0, "clip: holiday photos flicking past on a phone", "footage"),
    ]),
    ("LEVEL 5  Two kinds of happiness", [
        ("fragonard", .5, .45, "LEVEL 5 card + hedonic: pleasure", "descent_level"),
        ("millet_glean", .5, .55, "Eudaimonic: meaning, work", "descent_double"),
        ("cassatt", .5, .45, "Caring for someone", "descent_keyline"),
        ("wright_acad", .5, .5, "Learning a difficult skill", "descent_keyline"),
    ]),
    ("THE BOTTOM  The question worth asking", [
        ("cole_desol", .5, .5, "Back to the person at the beginning", "descent_open"),
        ("wanderer", .5, .4, "That part is yours. (comment question)", "descent_keyline"),
    ]),
]

TW, TH, PAD, CAP = 300, 169, 14, 64
COLS = 6
font = ImageFont.truetype(GEORGIA, 14)
bold = ImageFont.truetype(BOLD, 15)
head = ImageFont.truetype(BOLD, 22)
rows = sum((len(items) + COLS - 1) // COLS for _, items in PLAN)
H = 70 + len(PLAN) * 40 + rows * (TH + CAP + PAD)
sheet = Image.new("RGB", (COLS * (TW + PAD) + PAD, H), (14, 12, 11))
d = ImageDraw.Draw(sheet)
d.text((PAD, 18), "Evolution Doesn't Care About Your Happiness: visual plan (The Descent, paintings + real clips)",
       font=ImageFont.truetype(BOLD, 24), fill=(240, 228, 205))
y = 70


def tile(name, cx, cy):
    if name == CLIP:
        t = Image.new("RGB", (TW, TH), (32, 38, 44))
        dd = ImageDraw.Draw(t)
        dd.rectangle((0, 0, TW - 1, TH - 1), outline=(120, 160, 180), width=2)
        dd.polygon([(TW / 2 - 18, TH / 2 - 22), (TW / 2 - 18, TH / 2 + 22), (TW / 2 + 22, TH / 2)], fill=(150, 190, 205))
        dd.text((10, 8), "REAL CLIP", font=bold, fill=(150, 190, 205))
        return t
    im = Image.open(C / f"{name}.jpg").convert("RGB")
    iw, ih = im.size
    w, h = (iw, iw * 9 / 16) if iw / ih < 16 / 9 else (ih * 16 / 9, ih)
    x0 = min(max(cx * iw - w / 2, 0), iw - w)
    y0 = min(max(cy * ih - h / 2, 0), ih - h)
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((TW, TH), Image.LANCZOS)


def wrap(text, n=40):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


for title, items in PLAN:
    d.text((PAD, y + 8), title, font=head, fill=(232, 190, 110))
    y += 40
    for k, (name, cx, cy, words, tpl) in enumerate(items):
        r, c = divmod(k, COLS)
        X, Y = PAD + c * (TW + PAD), y + r * (TH + CAP + PAD)
        sheet.paste(tile(name, cx, cy), (X, Y))
        yy = Y + TH + 4
        for line in wrap(words)[:2]:
            d.text((X, yy), line, font=font, fill=(225, 220, 210))
            yy += 17
        d.text((X, yy + 2), tpl, font=font, fill=(140, 135, 125))
    y += ((len(items) + COLS - 1) // COLS) * (TH + CAP + PAD)
sheet.save(Path(__file__).resolve().parent / "visual-plan.jpg", quality=88)
