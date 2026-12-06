"""Eight vertical Reels/Shorts (1080x1920) cut from "You Might Not Be Who You Think You Are", in the light Vellum look
(warm paper, indigo type, deep gold, translucent sheets). Weeks 3 and 4 of the posting plan: every short opens on a
hook and closes on a teaser for the next one, so the series pulls viewers from one day to the next; the last one
points to the full video. The voice is the approved master narration (1.09), cut by its measured phrase timings and
never re-voiced; the glass bed sits quietly underneath. Built on the engine of the Evolution shorts.

    voice-cloner/.venv/bin/python projects/you-might-not-be-who-you-think-you-are/shorts/build_shorts.py [name ...]
    voice-cloner/.venv/bin/python .../shorts/build_shorts.py --sheet      # first frame + a frame per shot, no render

Writes shorts/render/<name>.mp4 (and <name>.srt). Runs under the voice-cloner Python, the one with Pillow and numpy.
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = Path(__file__).resolve().parent
P = S.parent
ROOT = P.parents[1]
ART = P / "assets" / "originals"
FONTS = ROOT / "src" / "reckoning_pipeline" / "render" / "fonts"
OUT = S / "render"
FFMPEG = "/opt/local/bin/ffmpeg"
W, H, FPS = 1080, 1920, 30
# the light Vellum (render/compose.py VELLUM_LIGHT): paper, white sheets, indigo ink, deep gold
PAPER, SOFT, INK, GREY = (242, 237, 226), (255, 255, 255), (30, 34, 64), (108, 101, 83)
GOLD, MIST = (154, 122, 52), (224, 216, 198)
TINT = {"ochre": (156, 106, 46), "rose": (168, 80, 106), "gold": (154, 122, 52), "sky": (63, 110, 153)}
MUSIC = "music-glass.wav"
GAP = 0.45            # silence between lines that weren't next to each other in the long video
END_CARD = 2.6        # the teaser for the next short, after the last word

NEXT = "Follow so you don't miss it."

# ---------------------------------------------------------------- the eight videos
# lines: (scene, phrase index) in the order spoken. shots/heads key on the line they start with.
# Every picture and clip is used once across all eight.
SHORTS = {
    # Week 3
    "w3-1-one-small-word": dict(
        lines=[("s01", i) for i in (0, 1, 2, 3, 4, 5, 11, 12)],
        label="",
        hook=("You say “I” all day. Which one do you mean?", "Which one"),
        shots={("s01", 0): ("print", "pic-lebrun-anger-fear", dict(tilt=-2, focus=(0.5, 0.45))),
               ("s01", 1): ("print", "pic-fludd-oculus", dict(tilt=2, focus=(0.5, 0.45))),
               ("s01", 2): ("bigI", None, {}),
               ("s01", 5): ("full", "clip-star-trails", {}),
               ("s01", 11): ("full", "clip-old-photos", {}),
               ("s01", 12): ("print", "pic-photo-child", dict(tilt=-2, focus=(0.5, 0.4)))},
        heads={("s01", 2): ("One small word.", "word."),
               ("s01", 5): ("You might not be who you think you are.", "who you think you are."),
               ("s01", 12): ("You know that child is you. How?", "How?")},
        end=("NEXT", "A 1921 diagram says you're made of four bodies.", NEXT),
        music_at=0,
    ),
    "w3-2-four-bodies": dict(
        lines=[("s01", 18), ("s01", 21), ("s01", 22), ("s02", 2), ("s02", 3), ("s02", 4)],
        label="",
        hook=("A 1921 diagram says you're four bodies.", "four bodies."),
        shots={("s01", 18): ("print", "pic-adyar-library", dict(tilt=-2, focus=(0.5, 0.5))),
               ("s01", 21): ("full", "clip-mountain-clouds", {}),
               ("s01", 22): ("full", "clip-curtain-light", {}),
               ("s02", 2): ("rings", None, dict(at=(0.12, 0.33, 0.45, 0.62)))},
        heads={("s01", 21): ("Not one thing. A set of layers.", "layers."),
               ("s01", 22): ("“Me” might be only the outer layer.", "outer layer."),
               ("s02", 2): ("The Vehicles of the Soul", "Soul")},
        end=("NEXT", "Touch something hot. What happens next isn't physical.", NEXT),
        music_at=90,
    ),
    "w3-3-same-event": dict(
        lines=[("s03", i) for i in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12)],
        label="",
        hook=("Touch something hot. What happens next isn't physical.", "isn't physical."),
        shots={("s03", 3): ("full", "clip-kettle-steam", {}),
               ("s03", 7): ("print", "pic-lebrun-fear", dict(tilt=-2, focus=(0.5, 0.45))),
               ("s03", 8): ("print", "pic-xray-hand", dict(tilt=2, focus=(0.5, 0.45))),
               ("s03", 9): ("print", "pic-lebrun-passion", dict(tilt=-1.5, focus=(0.5, 0.4))),
               ("s03", 11): ("print", "pic-tf-plate-0007", dict(tilt=2, focus=(0.5, 0.3)))},
        heads={("s03", 7): ("Fear. Curiosity. A memory.", "A memory."),
               ("s03", 9): ("Same event. Different experience.", "Different experience.")},
        end=("NEXT", "The mistake almost everyone makes with their feelings.", NEXT),
        music_at=180,
    ),
    "w3-4-feelings-facts": dict(
        lines=[("s04", i) for i in (12, 13, 14, 15, 16, 17)],
        label="",
        hook=("The mistake almost everyone makes with feelings.", "everyone makes"),
        shots={("s04", 12): ("print", "pic-tf-selfish-affection", dict(tilt=-2, focus=(0.5, 0.5))),
               ("s04", 13): ("full", "clip-phone-message", {}),
               ("s04", 14): ("print", "pic-tf-sudden-fright", dict(tilt=-2, focus=(0.5, 0.5))),
               ("s04", 15): ("print", "pic-tf-form25", dict(tilt=2, focus=(0.5, 0.5))),
               ("s04", 16): ("print", "pic-tf-colour-chart", dict(tilt=-1.5, focus=(0.5, 0.35)))},
        heads={("s04", 13): ("A feeling is not a fact.", "not a fact."),
               ("s04", 16): ("The emotion is real. The story might not be.", "might not be.")},
        end=("NEXT", "Your brain can be fooled into owning a rubber hand.", NEXT),
        music_at=270,
    ),
    "w3-5-rubber-hand": dict(
        lines=[("s08", i) for i in (7, 9, 10, 11, 12)],
        label="BOTVINICK & COHEN · 1998",
        hook=("Your brain can be fooled into owning a rubber hand.", "a rubber hand."),
        shots={("s08", 7): ("print", "pic-cajal-cerebellum", dict(tilt=-2, focus=(0.5, 0.5))),
               ("s08", 9): ("rubberhand", None, {}),
               ("s08", 12): ("print", "pic-cajal-purkinje", dict(tilt=2, focus=(0.5, 0.45)))},
        heads={("s08", 9): ("The rubber hand illusion.", "illusion."),
               ("s08", 11): ("“That hand is mine.”", "mine."),
               ("s08", 12): ("Your sense of “my body” is built by your brain.", "built by your brain.")},
        end=("NEXT", "Same hardship. One becomes bitter, one kinder. Why?", NEXT),
        music_at=360,
    ),
    # Week 4
    "w4-1-bitter-or-kinder": dict(
        lines=[("s06", i) for i in (0, 2, 3, 4, 5, 9, 10, 11)],
        label="",
        hook=("Same hardship. One becomes bitter. One becomes kinder.", "One becomes kinder."),
        shots={("s06", 0): ("print", "pic-klint-old-age", dict(tilt=-2, focus=(0.5, 0.45))),
               ("s06", 2): ("print", "pic-tf-form30", dict(tilt=2, focus=(0.5, 0.5))),
               ("s06", 4): ("full", "clip-candle", {}),
               ("s06", 9): ("print", "pic-klint-evolution", dict(tilt=-2, focus=(0.5, 0.45)))},
        heads={("s06", 2): ("Two people. Same hardship.", "Same hardship."),
               ("s06", 4): ("The event didn't decide.", "didn't decide."),
               ("s06", 10): ("What happens to you… or what you become?", "what you become?")},
        end=("NEXT", "When anger rises, you become the anger. Unless…", NEXT),
        music_at=450,
    ),
    "w4-2-watch-it": dict(
        lines=[("s09", i) for i in (10, 11, 12, 13, 14, 15, 16, 17)],
        label="",
        hook=("When anger rises, you become the anger. Unless…", "Unless…"),
        shots={("s09", 10): ("print", "pic-tf-music-gounod", dict(tilt=-2, focus=(0.5, 0.5))),
               ("s09", 11): ("print", "pic-tf-street-accident", dict(tilt=2, focus=(0.5, 0.5))),
               ("s09", 13): ("full", "clip-mirrors", {}),
               ("s09", 17): ("full", "clip-breathing", {})},
        heads={("s09", 11): ("You become the pain. You become the anger.", "the anger."),
               ("s09", 13): ("And yet… you can watch it.", "watch it."),
               ("s09", 17): ("Have the feeling. Don't become it.", "Don't become it.")},
        end=("NEXT", "The one question nobody has answered yet.", NEXT),
        music_at=540,
    ),
    "w4-3-what-knows": dict(
        lines=[("s01", i) for i in (6, 7, 8, 9)] + [("s09", 3), ("s09", 26), ("s09", 27), ("s09", 28)],
        label="",
        hook=("Everything about you changes. So what stays?", "what stays?"),
        shots={("s01", 6): ("print", "pic-klint-childhood", dict(tilt=-2, focus=(0.5, 0.45))),
               ("s01", 8): ("print", "pic-klint-youth", dict(tilt=2, focus=(0.5, 0.45))),
               ("s01", 9): ("print", "pic-klint-adulthood", dict(tilt=-2, focus=(0.5, 0.45))),
               ("s09", 3): ("full", "clip-waking", {}),
               ("s09", 26): ("print", "pic-tf-vague-religious", dict(tilt=1.5, focus=(0.5, 0.5)))},
        heads={("s09", 3): ("And yet you wake up… still you.", "still you."),
               ("s09", 26): ("What knows it's changing?", "knows")},
        end=("YOUR TURN", "Which layer do you think you are?", "The full video is on the channel."),
        music_at=630,
    ),
}

# ---------------------------------------------------------------- fonts and text


def font(kind, size):
    if kind in ("head", "serif"):
        f = ImageFont.truetype(str(FONTS / "CormorantGaramond[wght].ttf"), size)
        f.set_variation_by_axes([700 if kind == "head" else 600])
    elif kind == "italic":
        f = ImageFont.truetype(str(FONTS / "CormorantGaramond-Italic[wght].ttf"), size)
        f.set_variation_by_axes([600])
    elif kind == "label":
        f = ImageFont.truetype(str(FONTS / "CormorantGaramond[wght].ttf"), size)
        f.set_variation_by_axes([700])
    elif kind == "cap":
        f = ImageFont.truetype(str(FONTS / "Inter[opsz,wght].ttf"), size)
        f.set_variation_by_axes([32, 560])
    else:
        f = ImageFont.truetype(str(FONTS / "IBMPlexMono-Medium.ttf"), size)
    return f


_probe = ImageDraw.Draw(Image.new("L", (1, 1)))


def wrap(text, f, width):
    lines, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if _probe.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


_text_cache = {}


def text_layer(text, kind, size, width, highlight="", color=INK, card=False, track=0.0, align="center"):
    """An RGBA image of wrapped text; words inside ``highlight`` are gold."""
    key = (text, kind, size, width, highlight, color, card, track, align)
    if key in _text_cache:
        return _text_cache[key]
    f = font(kind, size)
    lines = wrap(text, f, width)
    hl = set(highlight.split()) if highlight else set()
    lead = int(size * (1.12 if kind == "head" else 1.3))
    widths = [_probe.textlength(l, font=f) + track * size * len(l) for l in lines]
    pad = 34 if card else 6
    lw, lh = int(max(widths)) + 2 * pad, lead * len(lines) + 2 * pad - (lead - size) + 10
    im = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if card:
        d.rectangle((0, 0, lw, lh), fill=SOFT + (250,))
    for k, (line, lwid) in enumerate(zip(lines, widths)):
        x = pad + ((lw - 2 * pad - lwid) / 2 if align == "center" else 0)
        y = pad + k * lead
        for word in line.split(" "):
            col = GOLD if word in hl else color
            if track:
                for ch in word:
                    d.text((x, y), ch, font=f, fill=col)
                    x += _probe.textlength(ch, font=f) + track * size
                x += _probe.textlength(" ", font=f) + track * size
            else:
                d.text((x, y), word, font=f, fill=col)
                x += _probe.textlength(word + " ", font=f)
    _text_cache[key] = im
    return im


def paste_center(frame, layer, cx, top, alpha=1.0, dy=0.0):
    if alpha <= 0:
        return
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(layer, (int(round(cx - layer.width / 2)), int(round(top + dy))))


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- paper and pictures


def make_paper():
    img = Image.new("RGB", (W, H), PAPER)
    rnd = random.Random(4)
    g = Image.new("L", (W // 2, H // 2))
    g.putdata([128 + rnd.randint(-9, 9) for _ in range(W * H // 4)])
    g = g.resize((W, H)).filter(ImageFilter.GaussianBlur(0.6))
    tint = Image.new("RGB", (W, H), (217, 207, 189))
    return Image.composite(tint, img, g.point(lambda v: max(0, v - 118) * 3)).convert("RGBA")


PAPER_IMG = None
_stills = {}


def asset_path(asset):
    return next(ART.glob(asset + ".*"))


def still(asset):
    if asset not in _stills:
        _stills[asset] = Image.open(asset_path(asset)).convert("RGB")
    return _stills[asset]


def cover_box(iw, ih, w, h, focus, zoom):
    """The source rectangle that fills a w x h box at ``zoom`` (1 = just covers), centred on ``focus``."""
    s = max(w / iw, h / ih) * zoom
    bw, bh = min(w / s, iw), min(h / s, ih)
    x = min(max(focus[0] * iw - bw / 2, 0), iw - bw)
    y = min(max(focus[1] * ih - bh / 2, 0), ih - bh)
    return x, y, x + bw, y + bh


class Picture:
    """Frames of a still (slow sub-pixel push) or a clip (its own motion plus a slight push), at a fixed size."""

    def __init__(self, asset, w, h, n, focus=(0.5, 0.5), zoom=(1.0, 1.07)):
        self.w, self.h, self.n, self.focus, self.zoom = w, h, n, focus, zoom
        self.clip = asset.startswith("clip-")
        self.k = 0
        if self.clip:
            src = asset_path(asset)
            sw, sh = (int(v) for v in subprocess.run(
                ["/opt/local/bin/ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=width,height", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.split(",")[:2])
            s = max(w / sw, h / sh)
            self.cw, self.ch = math.ceil(sw * s / 2) * 2, math.ceil(sh * s / 2) * 2
            self.proc = subprocess.Popen(
                [FFMPEG, "-v", "error", "-stream_loop", "-1", "-ss", "0.5", "-i", str(src), "-frames:v", str(n),
                 "-vf", f"fps={FPS},scale={self.cw}:{self.ch}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24",
                 "-"], stdout=subprocess.PIPE)
        else:
            self.im = still(asset)

    def next(self):
        t = ease(self.k / max(self.n - 1, 1))
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * t
        self.k += 1
        if self.clip:
            raw = self.proc.stdout.read(self.cw * self.ch * 3)
            if len(raw) < self.cw * self.ch * 3:
                raw = getattr(self, "_last", raw)
            self._last = raw
            fr = Image.frombuffer("RGB", (self.cw, self.ch), raw)
            box = cover_box(self.cw, self.ch, self.w, self.h, self.focus, z)
            return fr.resize((self.w, self.h), Image.BICUBIC, box=box)
        return self.im.resize((self.w, self.h), Image.BICUBIC,
                              box=cover_box(self.im.width, self.im.height, self.w, self.h, self.focus, z))

    def close(self):
        if self.clip:
            self.proc.stdout.close()
            self.proc.wait()


PRINT_W, PRINT_H, PRINT_CY, BORDER = 820, 620, 1000, 18
_shadows = {}


def print_card(pic, tilt):
    card = Image.new("RGBA", (pic.width + 2 * BORDER, pic.height + 2 * BORDER), SOFT + (255,))
    card.paste(pic, (BORDER, BORDER))
    return card.rotate(tilt, expand=True, resample=Image.BICUBIC) if tilt else card


def shadow_for(card):
    key = card.size
    if key not in _shadows:
        sh = Image.new("RGBA", (card.width + 120, card.height + 120), (0, 0, 0, 0))
        sh.paste((32, 24, 16, 80), (60, 76), card.getchannel("A"))
        _shadows[key] = sh.filter(ImageFilter.GaussianBlur(20))
    return _shadows[key]


def place_print(frame, pic, tilt, cx, cy, t_in, scale=1.0):
    """A print sliding up into place over 0.45 s, then lying still."""
    p = ease(t_in / 0.45)
    if p <= 0:
        return
    if scale != 1.0:
        pic = pic.resize((round(pic.width * scale), round(pic.height * scale)), Image.BICUBIC)
    card = print_card(pic, tilt)
    dy = (1 - p) * 70
    sh = shadow_for(card)
    a = p
    if a < 1:
        sh = sh.copy(); sh.putalpha(sh.getchannel("A").point(lambda v: int(v * a)))
        card = card.copy(); card.putalpha(card.getchannel("A").point(lambda v: int(v * a)))
    x, y = int(cx - card.width / 2), int(cy - card.height / 2 + dy)
    for k, (ox, oy, tl) in enumerate(((-46, -40, -tilt - 2.5), (34, 30, -tilt + 1.5))):
        _sheet(frame, cx + ox * a, cy + oy * a + dy, card.width - 20, card.height - 20, a * 0.9, tilt=tl)
    frame.alpha_composite(sh, (x - 60, y - 60))
    frame.alpha_composite(card, (x, y))


# ---------------------------------------------------------------- diagrams (drawn in the print zone)


def _sheet(frame, cx, cy, w, h, alpha, tilt=0.0):
    """A translucent vellum sheet with a soft shadow."""
    a = int(255 * alpha)
    sh = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((60, 72, 60 + w, 72 + h), fill=(40, 34, 20, int(46 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    sheet = Image.new("RGBA", (w, h), SOFT + (int(a * 0.62),))
    ImageDraw.Draw(sheet).rectangle((0, 0, w - 1, h - 1), outline=MIST + (a,), width=2)
    if tilt:
        sh = sh.rotate(tilt, expand=True, resample=Image.BICUBIC)
        sheet = sheet.rotate(tilt, expand=True, resample=Image.BICUBIC)
    frame.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2)))
    frame.alpha_composite(sheet, (int(cx - sheet.width / 2), int(cy - sheet.height / 2)))


def big_i(frame, t, dur, opts):
    """Stacked vellum sheets, one gold I appearing through them."""
    for k in range(4):
        p = ease((t - k * 0.18) / 0.4)
        if p > 0:
            _sheet(frame, W / 2 - 60 + k * 40, 1000 - 60 + k * 40 + (1 - p) * 40, 620, 560, p, tilt=(-2, 1, -1, 2)[k])
    p = ease((t - 0.7) / 0.6)
    if p > 0:
        f = font("serif", 460)
        layer = Image.new("RGBA", (400, 560), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((200, 280), "I", font=f, fill=GOLD + (int(255 * p),), anchor="mm")
        frame.alpha_composite(layer, (int(W / 2 - 200 + 60), int(1000 - 280 + 60)))


def rings(frame, t, dur, opts):
    """The 1921 diagram, redrawn: four nested rings, named as they are said."""
    names = (("PHYSICAL", "acts", "ochre"), ("ASTRAL", "feels", "rose"), ("MENTAL", "thinks", "gold"),
             ("CAUSAL", "lasts", "sky"))
    cx, cy = W / 2, 960
    d = ImageDraw.Draw(frame)
    for k, ((name, verb, col), at) in enumerate(zip(names, opts["at"])):
        p = ease((t - at * dur) / 0.5)
        if p <= 0:
            continue
        r = 430 - k * 100
        c = TINT[col]
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (int(34 * p),),
                                      outline=c + (int(255 * p),), width=6)
        frame.alpha_composite(layer)
        if k == 3:
            paste_center(frame, text_layer(name, "label", 38, 600, color=c, track=0.16), cx, cy - 62, alpha=p)
            paste_center(frame, text_layer(verb, "italic", 60, 600, color=c), cx, cy - 12, alpha=p)
        else:
            paste_center(frame, text_layer(f"{name} \u00b7 {verb}", "label", 36, 700, color=c, track=0.12), cx,
                         cy - r + 26, alpha=p)
    # honest framing, as in the long video's stamp
    paste_center(frame, text_layer("A SPIRITUAL TRADITION, NOT SCIENCE", "label", 30, 900, color=GREY, track=0.14),
                 cx, cy + 452, alpha=ease((t - opts["at"][3] * dur - 0.6) / 0.5))


def rubber_hand(frame, t, dur, opts):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _rubber_hand(layer, t, dur)
    s = 1.4
    big = layer.resize((int(W * s), int(H * s)), Image.BICUBIC)
    # keep the table line where it was, centred across
    frame.alpha_composite(big.crop((int((W * s - W) / 2), int(1000 * s - 1000), int((W * s - W) / 2) + W,
                                    int(1000 * s - 1000) + H)))


def _rubber_hand(frame, t, dur):
    """The 1998 illusion: real hand hidden behind a screen, a rubber hand in view, both brushed together."""
    d = ImageDraw.Draw(frame)
    table_y = 1180
    # the table
    d.rectangle((90, table_y, 990, table_y + 14), fill=MIST)

    def hand(x, col, alpha):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g = ImageDraw.Draw(layer)
        a = int(255 * alpha)
        g.rounded_rectangle((x - 70, table_y - 120, x + 70, table_y - 10), 40, fill=col + (a,))
        for j in range(4):
            fx = x - 62 + j * 38
            g.rounded_rectangle((fx, table_y - 290 + abs(j - 1.5) * 26, fx + 30, table_y - 100), 15, fill=col + (a,))
        g.rounded_rectangle((x + 54, table_y - 190, x + 120, table_y - 70), 28, fill=col + (a,))
        frame.alpha_composite(layer)

    p_in = ease(t / 0.6)
    hand(330, (214, 180, 150), p_in)                    # the rubber hand, in view
    hand(760, (196, 160, 132), p_in)                    # your real hand
    # the screen hides your real hand
    p_scr = ease((t - 0.8) / 0.5)
    if p_scr > 0:
        _sheet(frame, 760, table_y - 170, 300, 420, p_scr)
        scr = Image.new("RGBA", (300, 420), INK + (int(235 * p_scr),))
        frame.alpha_composite(scr, (610, table_y - 380))
        paste_center(frame, text_layer("YOUR HAND", "label", 34, 280, color=SOFT, track=0.14), 760, table_y - 200,
                     alpha=p_scr)
    paste_center(frame, text_layer("RUBBER HAND", "label", 34, 400, color=INK, track=0.14), 330, table_y + 40,
                 alpha=p_in)
    # two brushes, stroking in time
    if t > 1.6:
        s = (math.sin((t - 1.6) * 3.4) + 1) / 2
        for x in (330, 760):
            bx, by = x - 40 + 80 * s, table_y - 330
            col = GOLD if x == 330 else (150, 150, 160)
            d.line((bx, by - 150, bx, by), fill=col, width=12)
            d.polygon(((bx - 22, by), (bx + 22, by), (bx + 10, by + 60), (bx - 10, by + 60)), fill=col)
    # it starts to feel like yours
    glow = ease((t - dur * 0.72) / 0.8)
    if glow > 0:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).ellipse((150, table_y - 380, 510, table_y + 20), outline=GOLD + (int(255 * glow),),
                                      width=8)
        frame.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1)))


DIAGRAMS = {"bigI": big_i, "rings": rings, "rubberhand": rubber_hand}

# ---------------------------------------------------------------- timing


def timing():
    t = json.load(open(P / "reports" / "timeline-master_16x9.json"))
    out = {}
    for s in t["scenes"]:
        wav = Path(s["narration"]["path"])
        out[s["scene_id"][:3]] = (wav, json.load(open(wav.with_suffix(".timing.json"))))
    return out


def chunks(text, start, end, limit=34):
    """Split a phrase into caption pieces of at most ``limit`` characters, timed in proportion to their length."""
    words, pieces, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > limit:
            pieces.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    pieces.append(cur)
    total = sum(len(p) for p in pieces)
    out, t = [], start
    for p in pieces:
        d = (end - start) * len(p) / total
        out.append((t, t + d, p))
        t += d
    return out


def build_audio(spec, name, tm):
    """Cut the spoken lines from the master narration, join them, lay the piano under, return line times."""
    sr = None
    parts, line_times, t = [], {}, 0.0
    prev = None
    for key in spec["lines"]:
        scene, idx = key
        wav, phrases = tm[scene]
        audio, rate = sf.read(str(wav), dtype="float32", always_2d=True)
        sr = sr or rate
        ph = phrases[idx]
        if prev and prev[0] == scene and prev[1] == idx - 1:
            gap = max(0.12, ph["start"] - phrases[idx - 1]["end"])
        else:
            gap = GAP if prev else 0.12
        t += gap
        parts.append(np.zeros((int(gap * sr), audio.shape[1]), np.float32))
        a, b = int(max(0, ph["start"] - 0.04) * sr), int((ph["end"] + 0.10) * sr)
        seg = audio[a:b].copy()
        f = int(0.03 * sr)
        seg[:f] *= np.linspace(0, 1, f)[:, None]
        seg[-f:] *= np.linspace(1, 0, f)[:, None]
        line_times[key] = (t + 0.04, t + 0.04 + ph["end"] - ph["start"], ph["text"])
        parts.append(seg)
        t += len(seg) / sr
        prev = key
    voice_end = t
    total = voice_end + (0.9 if spec.get("loop") else spec.get("end_card", END_CARD) + 0.4)
    voice = np.concatenate(parts)[:, 0]
    voice = np.pad(voice, (0, int(total * sr) - len(voice)))
    piano, prate = sf.read(str(ART / MUSIC), dtype="float32", always_2d=True)
    piano = piano.mean(axis=1)
    if prate != sr:
        piano = np.interp(np.arange(0, len(piano), prate / sr), np.arange(len(piano)), piano)
    piano = np.roll(piano, -int(spec.get("music_at", 0) * sr))
    piano = np.tile(piano, 2)[:len(voice)]
    env = np.full(len(voice), 0.16, np.float32)
    e0 = int(voice_end * sr)
    env[e0:] = np.linspace(0.16, 0.42, len(env) - e0) if not spec.get("loop") else 0.16
    fade = int(0.6 * sr)
    env[:fade] *= np.linspace(0, 1, fade)
    env[-fade:] *= np.linspace(1, 0, fade)
    mix = voice + piano * env
    raw = OUT / f"{name}.raw.wav"
    sf.write(str(raw), mix, sr)
    return raw, line_times, voice_end, total


# ---------------------------------------------------------------- frames


def plan(spec, line_times, voice_end, total):
    keys = spec["lines"]
    starts = {k: line_times[k][0] for k in keys}
    shot_keys = [k for k in keys if k in spec["shots"]]
    shots = []
    for i, k in enumerate(shot_keys):
        s = 0.0 if i == 0 else starts[k] - 0.1
        e = (starts[shot_keys[i + 1]] - 0.1) if i + 1 < len(shot_keys) else voice_end + 0.3
        shots.append((s, e, spec["shots"][k]))
    heads = [(0.0, spec["hook"])]
    for k in keys:
        if k in spec["heads"]:
            heads.append((starts[k] - 0.05, spec["heads"][k]))
    caps = []
    for k in keys:
        s, e, text = line_times[k]
        caps += chunks(text, s, e)
    return shots, heads, caps


def head_for(heads, t):
    cur = heads[0]
    for h in heads:
        if h[0] <= t:
            cur = h
    return cur


def render(name, sheet=False):
    global PAPER_IMG
    PAPER_IMG = PAPER_IMG or make_paper()
    spec = SHORTS[name]
    OUT.mkdir(parents=True, exist_ok=True)
    tm = timing()
    raw, line_times, voice_end, total = build_audio(spec, name, tm)
    shots, heads, caps = plan(spec, line_times, voice_end, total)
    n_total = int(round(total * FPS))
    pictures = {}

    def picture(i, kind, asset, opts, n):
        if i not in pictures:
            if kind == "print":
                pictures[i] = Picture(asset, PRINT_W, PRINT_H, n, focus=opts.get("focus", (0.5, 0.5)), zoom=(1.0, 1.06))
            elif kind == "full":
                pictures[i] = Picture(asset, W, H, n, focus=opts.get("focus", (0.5, 0.5)), zoom=(1.0, 1.08))
            elif kind == "pile":
                pictures[i] = [Picture(a, 560, 360, n, zoom=(1.0, 1.05)) for a, _, _ in opts["items"]]
        return pictures[i]

    def frame_at(f):
        t = f / FPS
        frame = PAPER_IMG.copy()
        in_end = t >= voice_end + 0.3 and not spec.get("loop")
        loop_tail = spec.get("loop") and t >= voice_end + 0.3
        full_bleed = False
        if not in_end:
            idx = 0 if loop_tail else max(i for i, s in enumerate(shots) if s[0] <= t)
            s0, s1, (kind, asset, opts) = shots[idx]
            n = int(round((s1 - s0) * FPS)) + 2
            if loop_tail:
                # the opening frame again, so the video loops cleanly
                pic = Picture(asset, PRINT_W, PRINT_H, 1, focus=opts.get("focus", (0.5, 0.5)), zoom=(1.0, 1.06)).next()
                place_print(frame, pic, opts.get("tilt", 0), W / 2, PRINT_CY, 9.0)
            elif kind == "print":
                pic = picture(idx, kind, asset, opts, n).next()
                place_print(frame, pic, opts.get("tilt", 0), W / 2, PRINT_CY, (t - s0) if idx else 9.0)
            elif kind == "full":
                frame.paste(picture(idx, kind, asset, opts, n).next(), (0, 0))
                full_bleed = True
            elif kind == "pile":
                pics = picture(idx, kind, asset, opts, n)
                for j, (pp, (a, lab, at)) in enumerate(zip(pics, opts["items"])):
                    tj = t - s0 - at * (s1 - s0)
                    img = pp.next()
                    if tj > 0:
                        cy = 790 + j * 230
                        place_print(frame, img, (-3, 2.5, -1.5)[j], W / 2 + (-110, 110, -40)[j], cy, tj)
            else:
                DIAGRAMS[kind](frame, t - s0, s1 - s0, opts)
        # top: label + headline
        if in_end:
            lab, line, sub = spec["end"]
            te = t - (voice_end + 0.3)
            paste_center(frame, text_layer(lab, "label", 44, 900, color=GOLD, track=0.14), W / 2, 700, alpha=ease(te / 0.3))
            paste_center(frame, text_layer(line, "head", 104, 900, highlight=" ".join(line.split()[-3:])), W / 2, 780,
                         alpha=ease((te - 0.15) / 0.35), dy=(1 - ease((te - 0.15) / 0.35)) * 30)
            paste_center(frame, text_layer(sub, "cap", 50, 900, color=GREY), W / 2, 1240, alpha=ease((te - 0.6) / 0.4))
            return frame
        h0, (htext, hl) = head_for(heads, t)
        if loop_tail:
            h0, (htext, hl) = 0.0, spec["hook"]
        ht = 9.0 if h0 == 0.0 else t - h0
        if spec["label"]:
            paste_center(frame, text_layer(spec["label"], "label", 36, 900, color=GOLD, card=full_bleed, track=0.14),
                         W / 2, 250)
        hsize = 96 if len(wrap(htext, font("head", 96), 920)) <= 2 else 80
        paste_center(frame, text_layer(htext, "head", hsize, 940, highlight=hl, card=full_bleed), W / 2, 330,
                     alpha=ease(ht / 0.3), dy=(1 - ease(ht / 0.3)) * 24)
        # bottom: the words being spoken
        for s, e, c in caps:
            if s - 0.05 <= t < e + 0.05:
                paste_center(frame, text_layer(c, "cap", 54, 820, card=True), W / 2, 1390)
                break
        return frame

    if sheet:
        times = [0.0] + [(s + e) / 2 for s, e, _ in shots] + ([voice_end + 2.0] if not spec.get("loop") else [total - 0.1])
        thumbs = []
        for tt in times:
            f = int(tt * FPS)
            # fast-forward the pictures this shot uses
            frame = None
            for g in range(max(0, f - 2), f + 1):
                frame = frame_at(g)
            thumbs.append(frame.convert("RGB").resize((270, 480)))
            for p in list(pictures.values()):
                for q in (p if isinstance(p, list) else [p]):
                    q.close()
            pictures.clear()
        sheet_im = Image.new("RGB", (280 * len(thumbs), 490), "white")
        for i, th in enumerate(thumbs):
            sheet_im.paste(th, (i * 280 + 5, 5))
        sheet_im.save(OUT / f"{name}-sheet.jpg", quality=88)
        return OUT / f"{name}-sheet.jpg"

    mp4 = OUT / f"{name}.mp4"
    stats = json.loads(subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True).stderr.split("}")[-2].split("{")[-1].join("{}"))
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
          f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:"
          "linear=true")
    enc = subprocess.Popen(
        [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(raw), "-af", ln + ",aresample=48000", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-shortest", str(mp4)],
        stdin=subprocess.PIPE)
    for f in range(n_total):
        enc.stdin.write(frame_at(f).convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    for p in pictures.values():
        for q in (p if isinstance(p, list) else [p]):
            q.close()
    raw.unlink()
    with open(OUT / f"{name}.srt", "w") as fh:
        def ts(x):
            return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"
        for i, (s, e, c) in enumerate(caps, 1):
            fh.write(f"{i}\n{ts(s)} --> {ts(e)}\n{c}\n\n")
    return mp4


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = [n for n in SHORTS if not args or any(n.startswith(a) for a in args)]
    for n in names:
        print(n, render(n, sheet="--sheet" in sys.argv), flush=True)
