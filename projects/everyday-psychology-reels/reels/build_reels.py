"""Vertical reels (1080x1920) in the "Pocket" look: real footage full-bleed, a two-line hook (setup in white, twist in
coral) that opens big and then stays small at the top, a paper evidence slip for each study, one big number per
idea, and the spoken caption low in the frame with the current word on a coral chip. The brand appears only on the
last line. The voice is the owner's cloned narration (tools/narrate.py), never re-voiced here; an original pad sits
quietly underneath.

    voice-cloner/.venv/bin/python projects/everyday-psychology-reels/reels/build_reels.py r01            # render
    voice-cloner/.venv/bin/python projects/everyday-psychology-reels/reels/build_reels.py r01 --sheet    # stills only

Writes reels/render/<reel>.mp4 and .srt. Runs under the voice-cloner Python (Pillow, numpy, soundfile).
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = Path(__file__).resolve().parent
P = R.parent
ROOT = P.parents[1]
ART = P / "assets" / "originals"
MUSIC = P / "assets" / "music" / "music-pad-reels.wav"
FONTS = ROOT / "src" / "reckoning_pipeline" / "render" / "fonts"
OUT = R / "render"
FFMPEG, FFPROBE = "/opt/local/bin/ffmpeg", "/opt/local/bin/ffprobe"
W, H, FPS = 1080, 1920, 30
PAPER, INK, CORAL, WHITE, MIST = (246, 242, 233), (32, 33, 36), (232, 93, 79), (255, 255, 255), (200, 196, 188)
TAIL = 0.7            # seconds after the last word (the reel ends on the ask)
LEAD = 0.25           # silence before the first word

# ---------------------------------------------------------------- the reels
# shots: (text the line starts with, [fraction into that line], shot). A shot runs until the next one starts.
# shot = (clip, {focus, ss, dim, slip, num, stamp})
REELS = {
    "r01-left-digit": dict(
        hook=("₹999 looked cheap?", "Your brain got fooled by ₹1."),
        # the narration speaks numbers as words; the captions show them as written
        display=[("Nine ninety-nine rupees", "₹999"), ("than a thousand.", "than ₹1,000."), ("a four-dollar pen", "a $4 pen"),
                 ("two ninety-nine", "2.99"), ("three dollars", "3.00"), ("three fifty-nine", "3.59"),
                 ("three sixty", "3.60"), ("every nine ninety-nine", "every 999"), ("exactly a thousand", "exactly ₹1,000")],
        shots=[
            ("₹999 feels", 0, ("clip-r01-price-tag", dict(focus=(0.45, 0.55)))),
            ("₹999 feels", 0.55, ("clip-r01-bags", {})),
            ("The difference is one rupee", 0, ("clip-r01-coins", dict(stamp="₹1"))),
            ("In 2005", 0, ("clip-r01-supermarket", dict(slip=("THOMAS & MORWITZ · 2005", "The left-digit effect",
                                                                 "Journal of Consumer Research")))),
            ("tested why", 0, ("clip-r01-timelapse", {})),
            ("They asked people", 0, ("clip-r01-pens", dict(focus=(0.4, 0.6)))),
            ("A pen at 2.99", 0, ("clip-r01-grocery", dict(num=[("2.99", True), ("3.00", True)], note="MUCH CHEAPER"))),
            ("felt much cheaper", 0, ("clip-r01-potatoes", dict(num=[("2.99", True), ("3.00", True)], note="MUCH CHEAPER",
                                                                   steady=True))),
            ("But 3.59", 0, ("clip-r01-shopper", dict(num=[("3.59", False), ("3.60", False)], note="NO DIFFERENCE"))),
            ("Same one-cent gap", 0, ("clip-r01-market", dict(focus=(0.6, 0.6)))),
            ("Only one of them", 0, ("clip-r01-cart", {})),
            ("Your brain reads", 0, ("clip-r01-eye", dict(ss=3.0))),
            ("Your brain reads", 0.55, ("clip-r01-mini-carts", dict(stamp="₹999", sweep=True))),
            ("That's why almost nothing", 0, ("clip-r01-rupee", {})),
            ("Send this", 0, ("clip-r01-friends", dict(sign=True))),
        ],
    ),
}

sys.path.insert(0, str(R))
from specs import SPECS  # noqa: E402  the ten essay reels
REELS.update(SPECS)
SPOKEN = json.loads((R / "spoken.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- type


def _font(name, size, axes=None):
    f = ImageFont.truetype(str(FONTS / name), size)
    if axes:
        f.set_variation_by_axes(axes)
    return f


def font(kind, size):
    if kind == "head":
        return _font("SpaceGrotesk[wght].ttf", size, [700])
    if kind == "cap":
        return _font("Inter[opsz,wght].ttf", size, [32, 700])
    if kind == "body":
        return _font("Inter[opsz,wght].ttf", size, [32, 500])
    if kind == "serif":
        return _font("DMSerifDisplay-Regular.ttf", size)
    return _font("IBMPlexMono-Medium.ttf", size)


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


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def fade(layer, alpha):
    if alpha >= 1:
        return layer
    layer = layer.copy()
    layer.putalpha(layer.getchannel("A").point(lambda v: int(v * max(alpha, 0))))
    return layer


_cache = {}


def cached(key, make):
    if key not in _cache:
        _cache[key] = make()
    return _cache[key]


def hook_layer(setup, twist, size):
    # the big hook shrinks until it fits in three lines, so it never runs into a drawn move
    while size > 80 and len(wrap(setup, font("head", size), W - 150)) + len(wrap(twist, font("head", size), W - 150)) > 3:
        size -= 4

    def make():
        lines = [(l, WHITE) for l in wrap(setup, font("head", size), W - 150)] + \
                [(l, CORAL) for l in wrap(twist, font("head", size), W - 150)]
        lead = int(size * 1.1)
        im = Image.new("RGBA", (W, lead * len(lines) + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f = font("head", size)
        sw = max(1, size // 40)
        for k, (l, c) in enumerate(lines):
            # a soft dark halo keeps white type readable on bright footage
            d.text((72, k * lead + 4), l, font=f, fill=(0, 0, 0, 150), stroke_width=sw + 6, stroke_fill=(0, 0, 0, 110))
        im = im.filter(ImageFilter.GaussianBlur(6))
        d = ImageDraw.Draw(im)
        for k, (l, c) in enumerate(lines):
            d.text((70, k * lead), l, font=f, fill=c, stroke_width=sw, stroke_fill=c)
        return im
    return cached(("hook", setup, twist, size), make)


def shade_layer():
    """Dark at the top (the hook) and the bottom (the caption), clear in the middle."""
    def make():
        a = np.zeros((H, 1), np.float32)
        y = np.arange(H, dtype=np.float32)[:, None]
        a = np.maximum(0, 1 - y / 720) * 190 + np.maximum(0, (y - 1280) / 640) * 175
        a = np.clip(a, 0, 215).astype(np.uint8)
        alpha = Image.fromarray(np.repeat(a, W, axis=1), "L")
        im = Image.new("RGBA", (W, H), (10, 10, 12, 255))
        im.putalpha(alpha)
        return im
    return cached("shade", make)


def dim_layer(alpha):
    return cached(("dim", alpha), lambda: Image.new("RGBA", (W, H), (16, 16, 18, alpha)))


def slip_layer(label, title, body):
    def make():
        card = Image.new("RGBA", (860, 380), PAPER + (255,))
        d = ImageDraw.Draw(card)
        d.rectangle((0, 0, 860, 72), fill=INK)
        d.text((34, 18), label, font=font("mono", 32), fill=PAPER)
        ts = 70
        while ts > 44 and d.textlength(title, font=font("serif", ts)) > 790:
            ts -= 2
        d.text((34, 110 + (70 - ts) // 2), title, font=font("serif", ts), fill=INK)
        d.text((34, 222), body, font=font("body", 38), fill=(90, 90, 94))
        d.rectangle((34, 320, 170, 330), fill=CORAL)
        card = card.rotate(-2.5, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", (card.width + 80, card.height + 80), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 130), (40, 60), card.getchannel("A"))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        sh.alpha_composite(card, (40, 40))
        return sh
    return cached(("slip", label, title, body), make)


def num_layer(nums, note):
    def make():
        im = Image.new("RGBA", (W, 900), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f = font("head", 260)
        for k, (n, circle) in enumerate(nums):
            y = 40 + k * 330
            x = (W - d.textlength(n, font=f)) / 2
            d.text((x, y), n, font=f, fill=WHITE if circle else MIST)
            if circle:
                dw = d.textlength(n[0], font=f)
                d.ellipse((x - 28, y + 30, x + dw + 28, y + 300), outline=CORAL, width=13)
        if not nums[0][1]:
            d.text((W / 2, 370), "=", font=font("head", 120), fill=CORAL, anchor="mm")
        if note:
            d.text((W / 2, 760), note, font=font("mono", 44), fill=CORAL if nums[0][1] else PAPER, anchor="mm")
        return im
    return cached(("num", tuple(nums), note), make)


def stamp_layer(text):
    def make():
        f = font("head", 300 if len(text) <= 5 else (150 if len(text) <= 9 else 76))
        tw = int(_probe.textlength(text, font=f))
        hgt = int(f.size * 1.2) + 60
        im = Image.new("RGBA", (tw + 120, hgt + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 40, tw + 120, hgt + 40), 36, fill=CORAL + (235,))
        d.text((60, 40 + (hgt - f.size * 1.2) / 2), text, font=f, fill=WHITE)
        return im.rotate(-4, expand=True, resample=Image.BICUBIC)
    return cached(("stamp", text), make)


def sign_layer(full=False):
    def make():
        im = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        txt = "RECKONING SELF · FULL VIDEO ON THE CHANNEL" if full else "RECKONING SELF"
        f = font("mono", 34)
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle(((W - tw) / 2 - 26, 10, (W + tw) / 2 + 26, 80), 12, fill=PAPER)
        d.text((W / 2, 45), txt, font=f, fill=INK, anchor="mm")
        return im
    return cached(("sign", full), make)


def caption_layer(words, hot):
    """One caption chunk, centred; the word being spoken sits on a coral chip."""
    def make():
        f = font("cap", 58)
        lines = wrap(" ".join(words), f, W - 200)
        im = Image.new("RGBA", (W, 84 * len(lines) + 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        k = 0
        for li, line in enumerate(lines):
            x = (W - d.textlength(line, font=f)) / 2
            y = li * 84
            for wd in line.split():
                ww = d.textlength(wd, font=f)
                if k == hot:
                    d.rounded_rectangle((x - 12, y - 2, x + ww + 12, y + 74), 12, fill=CORAL)
                    d.text((x, y), wd, font=f, fill=WHITE)
                else:
                    d.text((x, y), wd, font=f, fill=WHITE, stroke_width=4, stroke_fill=(0, 0, 0))
                x += ww + d.textlength(" ", font=f)
                k += 1
        return im
    return cached(("cap", tuple(words), hot), make)


# ---------------------------------------------------------------- footage


def cover_box(iw, ih, w, h, focus, zoom):
    s = max(w / iw, h / ih) * zoom
    bw, bh = min(w / s, iw), min(h / s, ih)
    x = min(max(focus[0] * iw - bw / 2, 0), iw - bw)
    y = min(max(focus[1] * ih - bh / 2, 0), ih - bh)
    return x, y, x + bw, y + bh


class Clip:
    """A footage clip decoded at the frame size, with a slow push-in on top of its own motion."""

    def __init__(self, asset, n, focus=(0.5, 0.5), ss=0.5, zoom=(1.0, 1.08)):
        src = next(ART.glob(asset + ".*"))
        # decode at the size ffmpeg will output: a clip tagged with a rotation is turned upright first
        st = json.loads(subprocess.run(
            [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data",
             "-of", "json", str(src)], capture_output=True, text=True).stdout)["streams"][0]
        sw, sh = st["width"], st["height"]
        if any(abs(d.get("rotation", 0)) in (90, 270) for d in st.get("side_data_list", [])):
            sw, sh = sh, sw
        s = max(W / sw, H / sh)
        self.cw, self.ch = math.ceil(sw * s / 2) * 2, math.ceil(sh * s / 2) * 2
        self.n, self.k, self.focus, self.zoom = n, 0, focus, zoom
        self.proc = subprocess.Popen(
            [FFMPEG, "-v", "error", "-stream_loop", "-1", "-ss", str(ss), "-i", str(src), "-frames:v", str(n), "-vf",
             f"fps={FPS},scale={self.cw}:{self.ch}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
            stdout=subprocess.PIPE)
        self.last = None

    def next(self):
        t = ease(self.k / max(self.n - 1, 1))
        self.k += 1
        raw = self.proc.stdout.read(self.cw * self.ch * 3)
        if len(raw) == self.cw * self.ch * 3:
            self.last = raw
        fr = Image.frombuffer("RGB", (self.cw, self.ch), self.last)
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * t
        return fr.resize((W, H), Image.BICUBIC, box=cover_box(self.cw, self.ch, W, H, self.focus, z))

    def close(self):
        self.proc.stdout.close()
        self.proc.wait()


class Still:
    """A museum picture as a print on a blurred, darkened copy of itself, with a slow push."""

    def __init__(self, asset, n, focus=(0.5, 0.5), zoom=(1.0, 1.07)):
        src = next(ART.glob(asset + ".*"))
        self.im = Image.open(src).convert("RGB")
        self.n, self.k, self.focus, self.zoom = n, 0, focus, zoom
        bg = self.im.resize((W, H), Image.BICUBIC, box=cover_box(self.im.width, self.im.height, W, H, focus, 1.0))
        self.bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(40)), Image.new("RGB", (W, H), (14, 14, 16)), 0.45)
        r = min((W - 120) / self.im.width, 1080 / self.im.height)
        self.pw, self.ph = int(self.im.width * r), int(self.im.height * r)

    def next(self):
        t = ease(self.k / max(self.n - 1, 1))
        self.k += 1
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * t
        frame = self.bg.copy()
        w, h = int(self.pw * z), int(self.ph * z)
        pic = self.im.resize((w, h), Image.BICUBIC)
        card = Image.new("RGB", (w + 28, h + 28), PAPER)
        card.paste(pic, (14, 14))
        frame.paste(card, ((W - card.width) // 2, 880 - card.height // 2))
        return frame

    def close(self):
        pass


# ---------------------------------------------------------------- drawn moves


def move_timer(frame, lt, dur, o):
    """A coral countdown ring with its label: o = (seconds shown, label)."""
    secs, label = o
    cx, cy, r = W // 2, 900, 230
    d = ImageDraw.Draw(frame)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 90), width=18)
    a = min(lt / max(dur, 0.1), 1.0)
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * a, fill=CORAL, width=18)
    d.text((cx, cy - 10), label, font=font("head", 120), fill=WHITE, anchor="mm")


def move_dots(frame, lt, dur, o):
    """n dots, the first k coral: o = (k, n, caption)."""
    k, n, cap = o
    cols = 5 if n <= 10 else 6
    size, gap = (92, 34) if n <= 10 else (64, 26)
    rows = math.ceil(n / cols)
    x0 = (W - (cols * size + (cols - 1) * gap)) // 2
    y0 = 900 - (rows * (size + gap)) // 2
    d = ImageDraw.Draw(frame)
    shown = min(n, int(n * ease(lt / 0.8)) + 1)
    for i in range(shown):
        x, y = x0 + (i % cols) * (size + gap), y0 + (i // cols) * (size + gap)
        d.ellipse((x, y, x + size, y + size), fill=CORAL if i < k else (235, 232, 225))
    d.text((W // 2, y0 + rows * (size + gap) + 50), cap, font=font("mono", 46), fill=PAPER, anchor="mm")


def move_split(frame, lt, dur, o):
    """Two words side by side, the second in coral: o = (left, right)."""
    left, right = o
    d = ImageDraw.Draw(frame)
    d.text((W * 0.27, 900), left, font=font("head", 200), fill=MIST, anchor="mm")
    d.line((W // 2, 760, W // 2, 1040), fill=PAPER, width=4)
    if lt > 0.4:
        d.text((W * 0.73, 900), right, font=font("head", 150), fill=CORAL, anchor="mm")


def move_chart(frame, lt, dur, o):
    """Two lines: what people expect to change (flat) vs what people say they changed (steep)."""
    d = ImageDraw.Draw(frame)
    x0, x1, y0 = 140, 940, 1150
    d.line((x0, y0, x1, y0), fill=PAPER, width=4)
    d.line((x0, y0, x0, 650), fill=PAPER, width=4)
    a = ease(lt / 1.0)
    d.line((x0, y0 - 40, x0 + (x1 - x0) * a, y0 - 40 - 60 * a), fill=MIST, width=12)
    d.text((x0 + 20, y0 - 150), "EXPECTED: NEXT 10 YEARS", font=font("mono", 34), fill=MIST)
    if o == "both":
        d.line((x0, y0 - 40, x0 + (x1 - x0) * a, y0 - 40 - 420 * a), fill=CORAL, width=14)
        d.text((x0 + 20, 640), "REPORTED: LAST 10 YEARS", font=font("mono", 34), fill=CORAL)


def move_toss(frame, lt, dur, o):
    """Three players tossing a ball; with o == 'out' the third is left out and fades."""
    d = ImageDraw.Draw(frame)
    pts = [(260, 1050), (820, 1050), (540, 700)]
    out = o == "out"
    for i, (x, y) in enumerate(pts):
        faded = out and i == 2
        col = (120, 118, 112) if faded else PAPER
        d.ellipse((x - 70, y - 70, x + 70, y + 70), outline=col, width=10)
        d.text((x, y + 120), ("A", "B", "YOU")[i], font=font("mono", 40), fill=CORAL if i == 2 else col, anchor="mm")
    seq = [0, 1] if out else [0, 1, 2]
    hop = 0.8
    k = int(lt / hop)
    a, b = pts[seq[k % len(seq)]], pts[seq[(k + 1) % len(seq)]]
    f = (lt % hop) / hop
    x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - 180 * math.sin(math.pi * f)
    d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=CORAL)


def move_rings(frame, lt, dur, o):
    """Our own drawing of the four vehicles as nested rings; o = how many rings are lit (1-4)."""
    d = ImageDraw.Draw(frame)
    names = ["PHYSICAL · ACTS", "ASTRAL · FEELS", "MENTAL · THINKS", "CAUSAL · LASTS"]
    cx, cy = W // 2, 900
    for i in range(4):
        r = 420 - i * 95
        lit = i < o
        col = CORAL if lit and i == o - 1 else (PAPER if lit else (110, 108, 104))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=8 if lit else 4)
        d.text((cx, cy - r + 40), names[i], font=font("mono", 28), fill=col, anchor="mm")


MOVES = {"timer": move_timer, "dots": move_dots, "split": move_split, "chart": move_chart, "toss": move_toss,
         "rings": move_rings}


# ---------------------------------------------------------------- timing and audio


def narration(name):
    """The built (normalised) narration for a reel and its sentence timings, with the text as it should be shown."""
    rep = json.loads((P / "reports" / "narration.json").read_text(encoding="utf-8"))
    c = next(c for c in rep["chunks"] if c["scene_id"] == name)
    wav = P / c["path"]
    timings = json.loads(wav.with_suffix(".timing.json").read_text(encoding="utf-8"))
    for ph in timings:
        pairs = REELS[name].get("display", []) + [(said, shown) for shown, said in SPOKEN.get(name, [])]
        for said, shown in pairs:
            ph["text"] = ph["text"].replace(said, shown)
    return wav, timings


def build_audio(name, wav):
    voice, sr = sf.read(str(wav), dtype="float32", always_2d=True)
    voice = voice.mean(axis=1)
    voice = np.concatenate([np.zeros(int(LEAD * sr), np.float32), voice])
    bed, br = sf.read(str(MUSIC), dtype="float32", always_2d=True)
    bed = bed.mean(axis=1)
    if br != sr:
        bed = np.interp(np.arange(0, len(bed), br / sr), np.arange(len(bed)), bed).astype(np.float32)
    bed = np.tile(bed, 3)[:len(voice)]
    env = np.full(len(voice), 0.13, np.float32)
    f = int(0.4 * sr)
    env[-f:] *= np.linspace(1, 0, f)
    raw = OUT / f"{name}.raw.wav"
    sf.write(str(raw), voice + bed * env, sr)
    return raw


def word_times(timings):
    """Every spoken word with a start and end, spread through its sentence by length (the clone has no word clock)."""
    out = []
    for ph in timings:
        words = ph["text"].split()
        total = sum(len(w) + 1 for w in words)
        t = ph["start"] + LEAD
        for w in words:
            d = (ph["end"] - ph["start"]) * (len(w) + 1) / total
            out.append((t, t + d, w))
            t += d
    return out


def caption_chunks(timings, limit=26):
    """Short caption pieces (a few words each), never across a sentence."""
    chunks = []
    for ph in timings:
        ws = word_times([ph])
        cur = []
        for w in ws:
            if cur and len(" ".join(x[2] for x in cur + [w])) > limit:
                chunks.append(cur)
                cur = []
            cur.append(w)
        if cur:
            chunks.append(cur)
    return chunks


def plan_shots(spec, timings, end):
    starts = []
    for prefix, frac, shot in spec["shots"]:
        # the words may start mid-sentence: place the cut by their share of the sentence's characters
        ph = next(p for p in timings if prefix in p["text"])
        at = ph["text"].index(prefix) / len(ph["text"])
        s = ph["start"] + LEAD + (at + frac * (1 - at)) * (ph["end"] - ph["start"])
        starts.append((max(0.0, s - 0.08) if starts else 0.0, shot))
    return [(s, starts[i + 1][0] if i + 1 < len(starts) else end, shot) for i, (s, shot) in enumerate(starts)]


# ---------------------------------------------------------------- frames


def speech_end(wav):
    """Where the voice really stops: some takes carry silence after the last word."""
    v, sr = sf.read(str(wav), dtype="float32", always_2d=True)
    v = np.abs(v.mean(axis=1))
    hop = int(0.1 * sr)   # a 0.1 s window, so a click in the last frame doesn't count as speech
    rms = np.sqrt(np.convolve(v ** 2, np.ones(hop) / hop, mode="valid"))
    loud = np.nonzero(rms > 10 ** (-36 / 20))[0] + hop // 2
    return (loud[-1] / sr + 0.08) if len(loud) else len(v) / sr


def render(name, sheet=False):
    spec = REELS[name]
    OUT.mkdir(parents=True, exist_ok=True)
    wav, timings = narration(name)
    voice_end = min(timings[-1]["end"], speech_end(wav)) + LEAD
    total = voice_end + TAIL
    shots = plan_shots(spec, timings, total)
    chunks = caption_chunks(timings)
    n_total = int(round(total * FPS))
    clips = {}

    def clip_for(i):
        if i not in clips:
            s0, s1, (asset, o) = shots[i]
            n = int((s1 - s0) * FPS) + 3
            clips[i] = Still(asset, n, o.get("focus", (0.5, 0.5))) if asset.startswith("pic-") else \
                Clip(asset, n, o.get("focus", (0.5, 0.5)), o.get("ss", 0.5))
        return clips[i]

    def frame_at(f):
        t = f / FPS
        i = max(k for k, s in enumerate(shots) if s[0] <= t)
        s0, s1, (asset, o) = shots[i]
        lt = t - s0
        frame = clip_for(i).next().convert("RGBA")
        # a long hold gets punch-in cuts: the same shot reframed tighter, a fresh beat with no new footage
        parts = math.ceil((s1 - s0) / 3.4)
        if parts > 1:
            k = min(int(lt / ((s1 - s0) / parts)), parts - 1)
            if k % 2:
                fx, fy = o.get("focus", (0.5, 0.5))
                z = 1.22
                cw, ch = W / z, H / z
                x0 = min(max(fx * W - cw / 2, 0), W - cw)
                y0 = min(max((fy * 0.6 + 0.2) * H - ch / 2, 0), H - ch)
                frame = frame.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        frame.alpha_composite(shade_layer())
        if o.get("num") or o.get("move") or (o.get("stamp") and not o.get("sweep")):
            frame.alpha_composite(dim_layer(130 if o.get("move") else 110))
        if o.get("move"):
            kind, arg = o["move"]
            MOVES[kind](frame, lt, s1 - s0, arg)
        if o.get("slip"):
            a = ease(lt / 0.35)
            sl = fade(slip_layer(*o["slip"]), a)
            frame.alpha_composite(sl, ((W - sl.width) // 2, int(720 + (1 - a) * 60)))
        if o.get("num"):
            a = 1.0 if o.get("steady") else ease(lt / 0.3)
            frame.alpha_composite(fade(num_layer(o["num"], o.get("note")), a), (0, int(560 + (1 - a) * 40)))
        if o.get("stamp"):
            a = ease(lt / 0.25)
            st = stamp_layer(o["stamp"])
            sc = 1.25 - 0.25 * a
            st = st.resize((int(st.width * sc), int(st.height * sc)), Image.BICUBIC)
            frame.alpha_composite(fade(st, a), ((W - st.width) // 2, 820 - st.height // 2 + 120))
        # the hook: big on the first shot, then small at the top
        setup, twist = spec["hook"]
        if i <= 1:
            frame.alpha_composite(hook_layer(setup, twist, 104), (0, 170))
        else:
            a = ease((t - shots[2][0]) / 0.3)
            frame.alpha_composite(fade(hook_layer(setup, twist, 54), a), (0, 120))
        if o.get("sign"):
            frame.alpha_composite(fade(sign_layer(o["sign"] == "full"), ease(lt / 0.4)), (0, 1300))
        # the caption
        for ch in chunks:
            if ch[0][0] - 0.05 <= t < ch[-1][1] + 0.12:
                hot = max([k for k, w in enumerate(ch) if w[0] <= t] or [0])
                cap = caption_layer([w[2] for w in ch], hot)
                frame.alpha_composite(cap, (0, 1460))
                break
        return frame.convert("RGB")

    if sheet:
        times = [0.3] + [(s + e) / 2 for s, e, _ in shots[1:]]
        thumbs = []
        for tt in times:
            f = int(tt * FPS)
            i = max(k for k, s in enumerate(shots) if s[0] <= tt)
            for k in range(int(shots[i][0] * FPS), f):
                clip_for(i).next()
            thumbs.append(frame_at(f).resize((270, 480)))
            for c in clips.values():
                c.close()
            clips.clear()
        im = Image.new("RGB", (280 * 6, 490 * math.ceil(len(thumbs) / 6)), "white")
        for k, th in enumerate(thumbs):
            im.paste(th, ((k % 6) * 280 + 5, (k // 6) * 490 + 5))
        im.save(OUT / f"{name}-sheet.jpg", quality=88)
        return OUT / f"{name}-sheet.jpg"

    raw = build_audio(name, wav)
    stats = json.loads("{" + subprocess.run(
        [FFMPEG, "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null",
         "-"], capture_output=True, text=True).stderr.split("{")[-1].split("}")[0] + "}")
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
          f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:"
          "linear=true")
    mp4 = OUT / f"{name}.mp4"
    enc = subprocess.Popen(
        [FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(raw), "-af", ln + ",aresample=48000,alimiter=limit=0.79:level=false", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}",
         str(mp4)], stdin=subprocess.PIPE)
    for f in range(n_total):
        enc.stdin.write(frame_at(f).tobytes())
    enc.stdin.close()
    enc.wait()
    for c in clips.values():
        c.close()
    raw.unlink()

    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x % 1 * 1000)) % 1000:03d}"
    with open(OUT / f"{name}.srt", "w", encoding="utf-8") as fh:
        for k, ph in enumerate(timings, 1):
            fh.write(f"{k}\n{ts(ph['start'] + LEAD)} --> {ts(ph['end'] + LEAD)}\n{ph['text']}\n\n")
    return mp4


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for n in [n for n in REELS if not args or any(n.startswith(a) for a in args)]:
        print(n, render(n, sheet="--sheet" in sys.argv), flush=True)
