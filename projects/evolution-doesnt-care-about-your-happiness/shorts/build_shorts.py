"""Five vertical Reels/Shorts (1080x1920) cut from "Evolution Doesn't Care About Your Happiness", in the brand look
(paper, ink, one coral accent), following the owner's Shorts and Reels plan: a "Built to Want" series, a one-line hit,
a mind question and a mini story. The voice is the approved master narration, cut by its measured phrase timings and
never re-voiced; the piano bed sits quietly underneath.

    voice-cloner/.venv/bin/python projects/evolution-doesnt-care-about-your-happiness/shorts/build_shorts.py [name ...]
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
PAPER, SOFT, INK, GREY = (246, 242, 233), (255, 253, 248), (32, 33, 36), (102, 106, 112)
CORAL, COBALT, MIST = (232, 93, 79), (49, 87, 200), (230, 226, 217)
GAP = 0.45            # silence between lines that weren't next to each other in the long video
END_CARD = 3.0        # the closing question / follow prompt, after the last word

# ---------------------------------------------------------------- the five videos
# lines: (scene, phrase index) in the order spoken. shots/heads key on the line they start with.
SHORTS = {
    "1-built-to-want-part-1": dict(
        lines=[("s02", i) for i in (1, 2, 3, 5, 6, 7, 8, 23)],
        label="BUILT TO WANT  ·  PART 1",
        hook=("Why your dream home stops feeling special", "stops feeling special"),
        shots={("s02", 1): ("print", "art-hammershoi-strandgade", dict(focus=(0.35, 0.55), tilt=-2)),
               ("s02", 2): ("full", "art-friedrich-window", dict(focus=(0.5, 0.3))),
               ("s02", 3): ("full", "clip-emptyflat", {}),
               ("s02", 5): ("print", "clip-unboxing", dict(tilt=2)),
               ("s02", 6): ("full", "art-hammershoi-dust", dict(focus=(0.5, 0.5))),
               ("s02", 7): ("print", "clip-keys-table", dict(tilt=-2)),
               ("s02", 8): ("curve", None, {})},
        heads={("s02", 5): ("Three weeks later…", "later…"),
               ("s02", 8): ("It has a name: hedonic adaptation.", "hedonic adaptation."),
               ("s02", 23): ("The extraordinary becomes ordinary.", "ordinary.")},
        end=("PART 2 NEXT", "Your ancestors couldn't afford to feel satisfied.", "Follow so you don't miss it."),
    ),
    "2-reference-point": dict(
        lines=[("s05", i) for i in (17, 18, 19, 20)],
        label="",
        hook=("Your life didn't get worse. Your comparison group got bigger.", "got bigger."),
        shots={("s05", 17): ("print", "art-hammershoi-strandgade", dict(focus=(0.35, 0.55), tilt=-2)),
               ("s05", 18): ("pile", None, dict(items=[("clip-photos-phone", "someone's perfect holiday", 0.0),
                                                       ("clip-promotion", "someone's promotion", 0.47),
                                                       ("clip-couple", "someone's flawless relationship", 0.66)])),
               ("s05", 19): ("print", "art-hammershoi-strandgade", dict(focus=(0.35, 0.55), tilt=-2)),
               ("s05", 20): ("reference", None, {})},
        heads={("s05", 18): ("Within a minute:", "a minute:"),
               ("s05", 19): ("Your life hasn't changed.", ""),
               ("s05", 20): ("Your reference point has.", "reference point")},
        loop=True,
    ),
    "3-stopped-noticing": dict(
        lines=[("s01", i) for i in (11, 12, 14, 15, 17)] + [("s02", 8)],
        label="YOUR TURN",
        hook=("What did you want for years… then stop noticing?", "stop noticing?"),
        shots={("s01", 11): ("print", "clip-promotion", dict(tilt=-2)),
               ("s01", 12): ("print", "clip-keys-table", dict(tilt=2)),
               ("s01", 14): ("full", "clip-couple", {}),
               ("s01", 15): ("full", "clip-phone-dark", {}),
               ("s01", 17): ("full", "art-hammershoi-dust", dict(focus=(0.5, 0.5))),
               ("s02", 8): ("curve", None, {})},
        heads={("s01", 17): ("The feeling doesn't stay.", "doesn't stay."),
               ("s02", 8): ("It has a name: hedonic adaptation.", "hedonic adaptation.")},
        end=("YOUR TURN", "What's the one thing you stopped noticing?", "Tell me in the comments."),
    ),
    "4-rats-dopamine": dict(
        lines=[("s03", i) for i in (14, 15, 2, 12, 13, 24, 25, 26, 27)],
        label="BERRIDGE & ROBINSON  ·  1998",
        hook=("Scientists took away rats' dopamine. They still loved sugar.", "still loved sugar."),
        shots={("s03", 14): ("print", "clip-sugar", dict(tilt=-2)),
               ("s03", 15): ("bars", None, {}),
               ("s03", 12): ("print", "clip-notify", dict(tilt=2)),
               ("s03", 13): ("print", "art-vermeer-lute", dict(tilt=-2, focus=(0.5, 0.45))),
               ("s03", 24): ("full", "clip-scroll-feed", {}),
               ("s03", 26): ("full", "clip-phone-dark", {})},
        heads={("s03", 15): ("They just stopped going to get it.", "stopped going"),
               ("s03", 2): ("Wanting is not liking.", "not"),
               ("s03", 24): ("Same thing, every day.", "every day."),
               ("s03", 26): ("Wanted: a lot. Enjoyed: barely.", "Enjoyed: barely.")},
        end=("YOUR TURN", "Where do you see this in your life?", "Tell me in the comments."),
    ),
    "5-built-to-want-part-2": dict(
        lines=[("s04", i) for i in (1, 9, 10, 11, 22, 23, 24, 25, 30, 31)],
        label="",  # owner removed the series label, 2026-11-24
        hook=("Your ancestors couldn't afford to feel satisfied.", "feel satisfied."),
        shots={("s04", 1): ("full", "art-cole-savage", dict(focus=(0.4, 0.55))),
               ("s04", 9): ("print", "art-bruegel-hunters", dict(tilt=-2, focus=(0.3, 0.5))),
               ("s04", 10): ("print", "art-bruegel-harvest", dict(tilt=2, focus=(0.6, 0.6))),
               ("s04", 11): ("full", "art-stubbs-lion", dict(focus=(0.5, 0.5))),
               ("s04", 22): ("print", "art-piero-hunt", dict(tilt=-2, focus=(0.4, 0.35))),
               ("s04", 24): ("print", "art-turner-storm", dict(tilt=2, focus=(0.5, 0.5))),
               ("s04", 30): ("full", "art-homer-gulf", dict(focus=(0.45, 0.5))),
               ("s04", 31): ("print", "art-darwin-tree", dict(tilt=-2, focus=(0.5, 0.35)))},
        heads={("s04", 9): ("Staying content too long was dangerous.", "dangerous."),
               ("s04", 22): ("Hunger: unpleasant. Gets you fed.", "Gets you fed."),
               ("s04", 24): ("Fear: uncomfortable. Keeps you alive.", "Keeps you alive."),
               ("s04", 30): ("These feelings aren't flaws.", "aren't flaws."),
               ("s04", 31): ("They are the system.", "the system.")},
        end=("PART 3 NEXT", "Two kinds of happiness, and the one that lasts.", "Follow so you don't miss it."),
    ),
    # Part 3 (owner asked for a 30 s reel, 2026-11-24): opens on the contrast, a new shot on every line.
    "6-two-kinds-part-3": dict(
        lines=[("s06", 16), ("s06", 17), ("s06", 18), ("s06", 8), ("s06", 11), ("s06", 13),
               ("s06", 14), ("s06", 22)],
        label="",
        hook=("Two kinds of happiness. Only one lasts.", "Only one lasts."),
        shots={("s06", 16): ("full", "clip-binge", {}),
               ("s06", 17): ("full", "clip-woodwork", {}),
               ("s06", 18): ("print", "art-millet-gleaners", dict(tilt=-2, focus=(0.5, 0.6))),
               ("s06", 8): ("full", "art-wanderer", dict(focus=(0.5, 0.4))),
               ("s06", 11): ("print", "art-fragonard-swing", dict(tilt=2, focus=(0.5, 0.45))),
               ("s06", 13): ("print", "art-vermeer-lacemaker", dict(tilt=-2, focus=(0.5, 0.5))),
               ("s06", 14): ("full", "clip-pottery", {}),
               ("s06", 22): ("full", "art-millet-angelus", dict(focus=(0.5, 0.55)))},
        heads={("s06", 17): ("Hard. Tiring. Worth it.", "Worth it."),
               ("s06", 8): ("Happiness isn't one feeling.", "one feeling."),
               ("s06", 11): ("1. Hedonic: feels good now.", "feels good now."),
               ("s06", 13): ("2. Eudaimonic: means something.", "means something."),
               ("s06", 22): ("Deeper than pleasure.", "Deeper")},
        end=("YOUR TURN", "Which one are you chasing right now?", "Tell me in the comments."),
        end_card=2.2,
    ),
}

# ---------------------------------------------------------------- fonts and text


def font(kind, size):
    if kind == "head":
        f = ImageFont.truetype(str(FONTS / "SpaceGrotesk[wght].ttf"), size)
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
    """An RGBA image of wrapped text; words inside ``highlight`` are coral."""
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
            col = CORAL if word in hl else color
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
    frame.alpha_composite(sh, (x - 60, y - 60))
    frame.alpha_composite(card, (x, y))


# ---------------------------------------------------------------- diagrams (drawn in the print zone)


def curve(frame, t, dur):
    """The feeling jumps when you get it, then slides back to where it was."""
    d = ImageDraw.Draw(frame)
    x0, x1, base, rise = 110, 970, 1260, 560
    d.line((x0, base + 30, x1, base + 30), fill=MIST, width=5)
    peak = 380
    reveal = x0 + (x1 - x0) * ease(t / max(dur * 0.8, 0.1))
    pts = []
    for x in range(x0, int(reveal) + 1, 3):
        u = x - peak
        v = 0 if u < 0 else (rise * u / 18 if u < 18 else rise * math.exp(-(u - 18) / 160))
        pts.append((x, base - v))
    if len(pts) > 1:
        d.line(pts, fill=COBALT, width=12, joint="curve")
    if reveal > peak + 18:
        d.ellipse((peak + 18 - 20, base - rise - 20, peak + 18 + 20, base - rise + 20), fill=CORAL)
        paste_center(frame, text_layer("YOU GET IT", "mono", 38, 500, color=CORAL, track=0.12), peak + 230, base - rise - 26,
                     alpha=ease((reveal - peak - 18) / 80))
    if reveal > 820:
        paste_center(frame, text_layer("WEEKS LATER", "mono", 38, 500, color=GREY, track=0.12), 790, base - 100,
                     alpha=ease((reveal - 820) / 80))


def bars(frame, t, dur):
    """Rats with almost no dopamine: liking stays full, wanting drops away."""
    d = ImageDraw.Draw(frame)
    base, full = 1250, 520
    want = 1 - 0.9 * ease((t - 0.4) / 1.4)
    for i, (name, val, col) in enumerate((("LIKING", 0.95, CORAL), ("WANTING", want, COBALT))):
        x = 220 + i * 380
        d.rectangle((x, base - full, x + 260, base), fill=MIST)
        d.rectangle((x, base - full * val, x + 260, base), fill=col)
        paste_center(frame, text_layer(name, "mono", 36, 400, color=INK, track=0.12), x + 130, base + 24)
    d.line((160, base, 920, base), fill=INK, width=5)


def reference(frame, t, dur):
    """Your life stays flat; the reference point climbs."""
    d = ImageDraw.Draw(frame)
    x0, x1 = 130, 950
    life_y = 1200
    d.line((x0, life_y, x1, life_y), fill=INK, width=10)
    paste_center(frame, text_layer("YOUR LIFE", "mono", 38, 500, color=INK, track=0.12), 260, life_y + 24)
    up = ease(t / max(dur * 0.7, 0.1))
    ref_y = life_y - 40 - 460 * up
    d.line((x0, ref_y, x1, ref_y), fill=CORAL, width=10)
    paste_center(frame, text_layer("WHAT YOU COMPARE IT TO", "mono", 38, 800, color=CORAL, track=0.12), 470, ref_y - 62)


DIAGRAMS = {"curve": curve, "bars": bars, "reference": reference}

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
    piano, prate = sf.read(str(ART / "music-piano.wav"), dtype="float32", always_2d=True)
    piano = piano.mean(axis=1)
    if prate != sr:
        piano = np.interp(np.arange(0, len(piano), prate / sr), np.arange(len(piano)), piano)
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
                DIAGRAMS[kind](frame, t - s0, s1 - s0)
        # top: label + headline
        if in_end:
            lab, line, sub = spec["end"]
            te = t - (voice_end + 0.3)
            paste_center(frame, text_layer(lab, "mono", 40, 900, color=CORAL, track=0.14), W / 2, 700, alpha=ease(te / 0.3))
            paste_center(frame, text_layer(line, "head", 96, 900, highlight=" ".join(line.split()[-3:])), W / 2, 780,
                         alpha=ease((te - 0.15) / 0.35), dy=(1 - ease((te - 0.15) / 0.35)) * 30)
            paste_center(frame, text_layer(sub, "cap", 50, 900, color=GREY), W / 2, 1240, alpha=ease((te - 0.6) / 0.4))
            return frame
        h0, (htext, hl) = head_for(heads, t)
        if loop_tail:
            h0, (htext, hl) = 0.0, spec["hook"]
        ht = 9.0 if h0 == 0.0 else t - h0
        if spec["label"]:
            paste_center(frame, text_layer(spec["label"], "mono", 34, 900, color=CORAL, card=full_bleed, track=0.14),
                         W / 2, 250)
        hsize = 84 if len(wrap(htext, font("head", 84), 920)) <= 2 else 70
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
