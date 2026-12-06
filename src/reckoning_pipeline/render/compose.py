"""Compositions: layered images and text animated on a dark canvas (the "archival" look).

Two stages, both plain FFmpeg:

1. Each layer is prepared once as a transparent PNG: an image fitted into its box
   and masked (feathered edges, oval or circle), or text drawn from SVG with an
   accent-coloured highlight. Prepared at the layer's largest zoom, so motion only
   ever scales down (no blur).
2. One pass animates every layer over the canvas: per-layer fade in/out (alpha),
   linear drift and zoom over the layer's lifetime. The result is a silent clip
   that the scene renderer uses like any video segment.

Everything here builds argument arrays or SVG text; nothing is interpolated into
a filtergraph except numbers and simple relative file names.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
from html import escape
from pathlib import Path

from ..schemas.timeline import RenderProfile, TimelineLayer, layers_key  # noqa: F401  (re-exported)
from .commands import fps_arg

CANVAS = "0x0b0b0d"            # near-black, a touch warm
INK = "#ece6da"                # parchment white for text
GLOW_RED = "#ff2a1f"           # the halo behind a glowing highlight
BOLD_RED = "#ff3b30"           # highlights in the bold style: bright enough to read over footage
ACCENT = "#b3261e"             # muted red for highlighted words
DIM = "#9b9488"                # citations and small captions
SERIF = "'Cormorant Garamond', Georgia, 'Times New Roman', serif"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"   # the "bold" style: punchy lines over footage
FONT_DIR = Path(__file__).resolve().parent / "fonts"   # Cormorant Garamond, SIL Open Font License (OFL.txt)
SYSTEM_FONT_CONFS = ("/opt/local/etc/fonts/fonts.conf", "/opt/homebrew/etc/fonts/fonts.conf",
                     "/usr/local/etc/fonts/fonts.conf", "/etc/fonts/fonts.conf")
MANY_LAYERS = 60               # compositions with more layers than this run with capped filter threads
PHRASE_WORDS = 4              # a word reveal steps through phrases of at most this many words
PHRASE_FADE = 0.45             # each phrase fades in over this long
_PHRASE_END = (",", ".", ";", ":", "!", "?", "—", "–", "…", "”")
FEATHER = 0.09                 # feathered edge, as a fraction of the layer's shorter side
ROUNDED = 0.04                 # rounded window corners, as a fraction of the shorter side (~24 px on a 600 px window)
_INK_LIFT = (0.106, 0.094, 0.082)   # the grade's black point: Ink #1B1815
_PAPER_TOP = (0.945, 0.945, 0.925)  # its white point: Paper 2 #F1F1EC
OVAL_SOFTNESS = 0.05           # softness of oval/circle edges, in normalized radius
RING = "#a8946a"               # medallion ring: muted brass
RING_RADIUS = 0.965            # ring centre line, as a fraction of the oval's radius
RING_WIDTH = 0.012             # ring thickness, same units
RING_INNER = 0.925             # the portrait fades out just inside the ring, leaving a dark gap
CHAR_WIDTH = {"quote": 0.42, "label": 0.82, "caption": 0.46, "heading": 0.46, "statement": 0.44, "title": 0.78,
              "chapter": 0.74, "bold": 0.56}  # average advance / font size (Cormorant; bold: Helvetica Neue)
BOLD_CAPS_WIDTH = 0.7   # bold text set all in capitals (the Descent's typed lines)
SIZE = {"quote": 1 / 19, "label": 1 / 38, "caption": 1 / 30, "heading": 1 / 12, "statement": 1 / 21, "title": 1 / 13,
        "chapter": 1 / 19, "bold": 1 / 15}  # font size as a fraction of frame height
# The editorial theme: the brand's warm paper, deep ink and coral, set in its own typefaces (all SIL OFL, bundled).
EDITORIAL = {"canvas": "0xF6F2E9", "ink": "#202124", "accent": "#E85D4F", "dim": "#666A70", "card": "#FFFDF8"}
ED_FONT = {   # style -> (family, weight)
    "bold": ("'Space Grotesk', 'Helvetica Neue', Arial, sans-serif", 700),
    "heading": ("'Space Grotesk', 'Helvetica Neue', Arial, sans-serif", 700),
    "title": ("'Space Grotesk', 'Helvetica Neue', Arial, sans-serif", 700),
    "chapter": ("'Space Grotesk', 'Helvetica Neue', Arial, sans-serif", 700),
    "statement": ("'DM Serif Display', Georgia, serif", 400),
    "quote": ("'DM Serif Display', Georgia, serif", 400),
    "caption": ("Inter, 'Helvetica Neue', Arial, sans-serif", 500),
    "label": ("'IBM Plex Mono', Menlo, monospace", 500),
}
ED_CHAR_WIDTH = {"quote": 0.47, "label": 0.62, "caption": 0.52, "heading": 0.56, "statement": 0.47, "title": 0.64,
                 "chapter": 0.6, "bold": 0.58}
ED_TRACK = {"label": 0.1, "title": 0.03}
ED_SIZE = {"statement": 1 / 17, "quote": 1 / 17, "caption": 1 / 26, "label": 1 / 34}   # larger on open paper
# The signal theme: "Paper & Signal" from the Video Editing Bible (Vol. 01). Paper 2, Ink, one signal red; Big Shoulders
# Display for words that must land, Source Serif 4 italic for connectors and reflective lines (both SIL OFL, bundled).
SIGNAL = {"canvas": "0xF1F1EC", "ink": "#1B1815", "accent": "#AD2012", "dim": "#6E6656", "card": "#FFFFFF",
          "line": "#D9D4C4"}
_BS = "'Big Shoulders Display', 'Arial Narrow', sans-serif"
_SS = "'Source Serif 4', Georgia, serif"
SIG_FONT = {   # style -> (family, weight); statement and quote are italic
    "title": (_BS, 900), "heading": (_BS, 800), "chapter": (_BS, 700), "bold": (_BS, 700), "caption": (_BS, 600),
    "label": (_BS, 700), "statement": (_SS, 400), "quote": (_SS, 400),
}
SIG_ITALIC = ("statement", "quote")
SIG_CHAR_WIDTH = {"title": 0.44, "heading": 0.42, "chapter": 0.38, "bold": 0.37, "caption": 0.35, "label": 0.39,
                  "statement": 0.4, "quote": 0.4}
SIG_TRACK = {"label": 0.08, "chapter": 0.04}
# sizes at 1080p from the bible's type table: keyword slam ~220 px, headline ~120, kinetic caption ~72, connectors ~58,
# labels and stamps ~40 (nothing a viewer must read goes under 48 px except labels)
SIG_SIZE = {"title": 1 / 4.9, "heading": 1 / 9, "chapter": 1 / 19, "bold": 1 / 15, "caption": 1 / 21, "label": 1 / 27,
            "statement": 1 / 18.5, "quote": 1 / 17}
# The collage theme: the channel's yellow / red / black thumbnail look (Assets/thumbnails/collage.html), first used for
# a whole video in "Everyone Wants It Done. Nobody Wants to Do It." (2026-12). Signal's type and templates on a yellow
# canvas; ink cards are near-black, paper cards cream, one hot red; footage goes black-and-white halftone with reds kept.
COLLAGE = {"canvas": "0xF4C20D", "ink": "#111111", "accent": "#E2261C", "dim": "#4A3F12", "card": "#F3EBDD",
           "line": "#C99F00"}
_IN, _PM = "Inter, 'Helvetica Neue', Arial, sans-serif", "'IBM Plex Mono', Menlo, monospace"
COL_FONT = {**SIG_FONT, "statement": (_IN, 600), "quote": (_IN, 600), "caption": (_PM, 500)}   # upright, no serif
COL_CHAR_WIDTH = {**SIG_CHAR_WIDTH, "statement": 0.53, "quote": 0.53, "caption": 0.6}
# The vellum theme: "The Vellum", first used for "You Might Not Be Who You Think You Are" (2026-11). Translucent sheets
# on deep indigo, fine gold line work, cream type in Cormorant Garamond (SIL OFL, bundled), one colour per layer of the
# self: ochre (physical), rose (astral), gold (mental), sky (causal).
VELLUM = {"canvas": "0x12142A", "ink": "#F3EBD8", "accent": "#CDAC62", "dim": "#B3A88F", "card": "#1E2140",
          "line": "#8C784E"}
_CG = "'Cormorant Garamond', Georgia, serif"
VEL_FONT = {"title": (_CG, 600), "heading": (_CG, 600), "chapter": (_CG, 700), "bold": (_CG, 600), "caption": (_CG, 500),
            "label": (_CG, 700), "statement": (_CG, 500), "quote": (_CG, 500)}
VEL_ITALIC = ("statement", "quote", "caption")
VEL_CHAR_WIDTH = {"title": 0.5, "heading": 0.5, "chapter": 0.62, "bold": 0.45, "caption": 0.4, "label": 0.62,
                  "statement": 0.4, "quote": 0.4}
VEL_TRACK = {"label": 0.22, "chapter": 0.16}
VEL_SIZE = {"title": 1 / 3.6, "heading": 1 / 11, "chapter": 1 / 24, "bold": 1 / 15, "caption": 1 / 26, "label": 1 / 40,
            "statement": 1 / 19, "quote": 1 / 17}
VEL_TINTS = {"ochre": "#BE8C50", "rose": "#C8788C", "gold": "#DABC60", "sky": "#80A8CC"}   # the four layers of the self
# The light Vellum: the same sheets and rings on warm paper, indigo type, deeper gold and deeper layer colours.
VELLUM_LIGHT = {"canvas": "0xF2EDE2", "ink": "#1E2240", "accent": "#9A7A34", "dim": "#6C6553", "card": "#FFFFFF",
                "line": "#B9A57A"}
VEL_LIGHT_TINTS = {"ochre": "#9C6A2E", "rose": "#A8506A", "gold": "#9A7A34", "sky": "#3F6E99"}
VEL_THEMES = ("vellum", "vellum_light")
# per theme: fonts, sizes, character widths, tracking, italic styles (paper and serif themes set their own type)
TYPE = {"signal": (SIG_FONT, SIG_SIZE, SIG_CHAR_WIDTH, SIG_TRACK, SIG_ITALIC),
        "collage": (COL_FONT, SIG_SIZE, COL_CHAR_WIDTH, SIG_TRACK, ()),
        "vellum": (VEL_FONT, VEL_SIZE, VEL_CHAR_WIDTH, VEL_TRACK, VEL_ITALIC),
        "vellum_light": (VEL_FONT, VEL_SIZE, VEL_CHAR_WIDTH, VEL_TRACK, VEL_ITALIC)}
PAPER_THEMES = {"editorial": EDITORIAL, "signal": SIGNAL, "collage": COLLAGE, "vellum": VELLUM, "vellum_light": VELLUM_LIGHT}   # themes with their own palette


def paper_theme(profile: RenderProfile) -> dict | None:
    """The palette of a themed look (editorial, signal or vellum), or None for the dark descent look."""
    return PAPER_THEMES.get(profile.theme)


LINE = {"quote": 1.45, "label": 1.3, "caption": 1.35, "heading": 1.2, "statement": 1.4, "title": 1.25, "chapter": 1.2,
        "bold": 1.15}


def _even(v: float) -> int:
    return max(int(v) // 2 * 2, 2)


def box_px(layer: TimelineLayer, profile: RenderProfile) -> tuple[int, int]:
    """The layer's box in pixels at its largest zoom."""
    z = max(layer.zoom_from, layer.zoom_to)
    return _even(profile.width * layer.width * z), _even(profile.height * layer.max_height * z)


# --- stage 1: prepare each layer as a transparent PNG -------------------------------

def mask_expr(edge: str, feather: float = FEATHER) -> str | None:
    """Alpha expression for geq (X, Y, W, H are the image's pixel coords and size), 0..255.

    It multiplies the image's own alpha, so a cut-out keeps its shape inside the mask.
    """
    if edge == "feather":
        f = f"(min(W,H)*{feather:.4f})"
        d = "min(min(X,W-1-X),min(Y,H-1-Y))"
        return f"alpha(X,Y)*pow(clip({d}/{f},0,1),1.5)"
    if edge in ("oval", "circle"):
        r = "(pow((X-W/2)/(W/2),2)+pow((Y-H/2)/(H/2),2))"
        return f"alpha(X,Y)*clip((1-{r})/{_oval_softness(feather):.4f},0,1)"
    if edge == "rounded":   # a window on paper: rounded corners, 1 px anti-aliased
        r = f"(min(W,H)*{ROUNDED:.4f})"
        dx, dy = f"max(max({r}-X,X-(W-1-{r})),0)", f"max(max({r}-Y,Y-(H-1-{r})),0)"
        return f"alpha(X,Y)*clip({r}-hypot({dx},{dy})+0.5,0,1)"
    return None


def look_filters(layer: TimelineLayer, profile: RenderProfile | None = None) -> list[str]:
    """The bible's footage looks (§9, §7.7): the base grade (saturation down, blacks lifted to Ink, whites warmed
    toward Paper 2), or the Signal Pass (black and white with only the reds kept, then the same grade)."""
    if layer.look == "none":
        return []
    if profile is not None and profile.theme == "collage" and layer.look in ("grade", "signal"):
        layer = layer.model_copy(update={"look": "halftone"})   # the collage prints every picture the same way
    grade = ["eq=saturation=0.85", f"curves=r='0/{_INK_LIFT[0]} 1/{_PAPER_TOP[0]}':g='0/{_INK_LIFT[1]} 1/{_PAPER_TOP[1]}':"
                                   f"b='0/{_INK_LIFT[2]} 1/{_PAPER_TOP[2]}'"]
    if layer.look == "signal":
        return ["format=rgb24", "colorhold=color=0xB4281E:similarity=0.30:blend=0.15"] + grade
    if layer.look == "halftone":   # collage: hard black-and-white print, reds kept, blacks to Ink, whites to cream
        return ["format=rgb24", "colorhold=color=0xB4281E:similarity=0.30:blend=0.15", "eq=contrast=1.45:brightness=0.03",
                "curves=r='0/0.067 1/0.953':g='0/0.067 1/0.922':b='0/0.067 1/0.867'"]
    if layer.look == "duotone":   # The Vellum: an archive picture printed in two inks, indigo shadows and cream lights
        return ["format=gray", "format=rgb24", "curves=r='0/0.07 1/0.95':g='0/0.078 1/0.92':b='0/0.157 1/0.85'"]
    if layer.look == "goldline" and profile is not None and profile.theme == "vellum_light":   # gold ink on paper
        return ["format=gray", "format=rgb24", "curves=r='0/0.60 1/0.95':g='0/0.48 1/0.93':b='0/0.20 1/0.886'"]
    if layer.look == "goldline":  # The Vellum: a black-on-white drawing turned to gold lines on indigo
        return ["format=gray", "negate", "format=rgb24", "curves=r='0/0.07 1/0.80':g='0/0.078 1/0.675':b='0/0.157 1/0.384'"]
    if layer.look == "night":     # The Vellum: footage cooled and quietened, blacks lifted to indigo, whites to cream
        return ["eq=saturation=0.6:contrast=0.95", "curves=r='0/0.07 1/0.93':g='0/0.078 1/0.9':b='0/0.157 1/0.86'"]
    return grade


def _oval_softness(feather: float) -> float:
    return max(feather * OVAL_SOFTNESS / FEATHER, 0.005)


def ring_exprs(feather: float = FEATHER) -> dict[str, str]:
    """geq expressions (r, g, b, a) for a medallion: the portrait inside RING_INNER of the oval,
    then a thin anti-aliased ring at RING_RADIUS, transparent beyond."""
    q = "sqrt(pow((X-W/2)/(W/2),2)+pow((Y-H/2)/(H/2),2))"
    half = f"max({RING_WIDTH / 2:.4f},1.2/min(W,H))"          # at least ~1 px each side of the centre line
    ring = f"clip(({half}-abs({q}-{RING_RADIUS:.4f}))*min(W,H)/2+0.5,0,1)"   # 1 px anti-aliasing
    photo = f"clip(({RING_INNER:.4f}-{q})/{_oval_softness(feather) / 2:.4f},0,1)"
    red, green, blue = (int(RING[i:i + 2], 16) for i in (1, 3, 5))
    return {"r": f"{red}*{ring}+r(X,Y)*(1-{ring})", "g": f"{green}*{ring}+g(X,Y)*(1-{ring})",
            "b": f"{blue}*{ring}+b(X,Y)*(1-{ring})", "a": f"max(alpha(X,Y)*{photo},255*{ring})"}


def border_px(bw: int, bh: int) -> int:
    return max(round(min(bw, bh) * 0.03), 3)


def image_prepare_command(ffmpeg: str, src: str, layer: TimelineLayer, profile: RenderProfile,
                          out: str) -> list[str]:
    bw, bh = box_px(layer, profile)
    chain = []
    if layer.crop is not None:
        left, top, right, bottom = layer.crop
        chain.append(f"crop=iw*{right - left:.4f}:ih*{bottom - top:.4f}:iw*{left:.4f}:ih*{top:.4f}")
    if layer.edge == "circle":  # centre square crop first
        chain.append("crop='min(iw,ih)':'min(iw,ih)'")
    if layer.fit == "cover":   # fill the box edge to edge, cropping what overflows (a painting as full-frame footage)
        chain.append(f"scale={bw}:{bh}:force_original_aspect_ratio=increase:flags=lanczos,crop={bw}:{bh}")
    else:
        chain.append(f"scale={bw}:{bh}:force_original_aspect_ratio=decrease:flags=lanczos")
    chain += look_filters(layer, profile)
    chain.append("format=rgba")
    if layer.border:   # a white print border: the picture as a photograph on the desk
        b = border_px(bw, bh)
        chain.append(f"pad=iw+{2 * b}:ih+{2 * b}:{b}:{b}:color={(paper_theme(profile) or EDITORIAL)['card']}")
    if layer.ring:
        e = ring_exprs(layer.feather)
        chain.append(f"geq=r='{e['r']}':g='{e['g']}':b='{e['b']}':a='{e['a']}'")
    elif alpha := mask_expr(layer.edge, layer.feather):
        chain.append(f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alpha}'")
    return [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-vf", ",".join(chain),
            "-frames:v", "1", "-update", "1", out]


def _wrap(words: list[tuple[str, bool]], max_chars: int) -> list[list[tuple[str, bool]]]:
    lines: list[list[tuple[str, bool]]] = [[]]
    used = 0
    for word, hl in words:
        extra = len(word) + (1 if lines[-1] else 0)
        if lines[-1] and used + extra > max_chars:
            lines.append([])
            used, extra = 0, len(word)
        lines[-1].append((word, hl))
        used += extra
    return [line for line in lines if line]


def _marked_words(text: str, highlight: str) -> list[tuple[str, bool]]:
    """Words of ``text`` with a flag for those inside the (first) highlighted span."""
    start = text.find(highlight) if highlight else -1
    end = start + len(highlight)
    out, pos = [], 0
    for word in text.split():
        i = text.find(word, pos)
        pos = i + len(word)
        out.append((word, start >= 0 and i < end and pos > start))
    return out


def font_env(work: Path) -> dict[str, str]:
    """Environment that lets the SVG renderer see the bundled fonts, without installing them system-wide."""
    base = next((c for c in SYSTEM_FONT_CONFS if Path(c).is_file()), None)
    include = f'<include ignore_missing="yes">{base}</include>' if base else ""
    conf = work / "fonts.conf"
    conf.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd">\n'
                    f"<fontconfig>{include}<dir>{escape(str(FONT_DIR))}</dir>"
                    f"<cachedir>{escape(str(work / '.fontcache'))}</cachedir></fontconfig>\n", encoding="utf-8")
    return {"FONTCONFIG_FILE": str(conf), "PANGOCAIRO_BACKEND": "fc"}


def expand_reveals(layers: list[TimelineLayer]) -> list[TimelineLayer]:
    """Turn each word-reveal layer into phrase steps. Each step draws only its own words, but in the
    full quote's layout and on the full layer's motion clock, so the phrases line up exactly."""
    out: list[TimelineLayer] = []
    for layer in layers:
        words = layer.text.split()
        if layer.kind != "text" or layer.reveal != "words" or len(layer.word_times) != len(words) or not words:
            out.append(layer)
            continue
        groups: list[list[int]] = [[]]
        for i, word in enumerate(words):
            groups[-1].append(i)
            if len(groups[-1]) >= PHRASE_WORDS or word.endswith(_PHRASE_END):
                groups.append([])
        groups = [g for g in groups if g]
        end = layer.end
        for g in groups:
            start = layer.word_times[g[0]]
            if end is not None:
                start = min(start, end - 0.1)
            out.append(layer.model_copy(update={
                "visible_words": g, "start": round(start, 3), "fade_in": PHRASE_FADE,
                "motion_start": layer.motion_start if layer.motion_start is not None else layer.start,
                "motion_end": layer.motion_end if layer.motion_end is not None else layer.end, "word_times": []}))
    return out


def text_svg(layer: TimelineLayer, profile: RenderProfile) -> str:
    """Transparent SVG for a text layer. Labels are set in letter-spaced capitals (a small-caps look).
    With ``visible_words``, the other words are laid out but transparent, so positions never shift."""
    style = layer.text_style
    pal = paper_theme(profile)
    if profile.theme in VEL_THEMES and layer.on_dark:   # a beat dropped to indigo: the dark Vellum's colours
        pal = VELLUM
    ed, sig = pal is not None, profile.theme in TYPE
    t_font, t_size, t_width, t_track, t_italic = TYPE.get(profile.theme, TYPE["signal"])
    bw = _even(profile.width * layer.width * max(layer.zoom_from, layer.zoom_to))
    frac = t_size[style] if sig else (ED_SIZE.get(style, SIZE[style]) if ed else SIZE[style])
    size = max(round(profile.height * frac * layer.text_scale * max(layer.zoom_from, layer.zoom_to)), 8)
    caps = style in ("label", "title", "chapter") or (profile.theme in ("signal", "collage") and style == "heading")
    text = layer.text.upper() if caps else layer.text
    highlight = layer.highlight.upper() if caps else layer.highlight
    advance = (t_width if sig else ED_CHAR_WIDTH if ed else CHAR_WIDTH)[style]
    if style == "bold" and text == text.upper() and not ed:
        advance = BOLD_CAPS_WIDTH     # capitals run wider; the mixed-case average would wrap too late and clip
    track = (t_track if sig else ED_TRACK if ed else {"label": 0.18, "title": 0.12, "chapter": 0.06}).get(style)
    card_pad = size * 0.55 if layer.card else 0.0
    max_chars = max(int((bw - 2 * card_pad) / (size * (advance + (track or 0)))), 4)
    lines = _wrap(_marked_words(text, highlight), max_chars)
    line_h = size * LINE[style]
    glow = style == "title" and not ed
    pad = size * 0.5 if glow else card_pad     # room for the glow to spread, or the paper card's margin
    bh = _even(line_h * len(lines) + size * 0.6 + 2 * pad)
    italic = ' font-style="italic"' if (style == "quote" and not ed) or (sig and style in t_italic) else ""
    spacing = f' letter-spacing="{size * track:.1f}"' if track else ""
    if ed:
        family, w8 = (t_font if sig else ED_FONT)[style]
        weight = f' font-weight="{w8}"'
        edge = ""
    else:
        weight = ' font-weight="600"' if style in ("title", "chapter") else (' font-weight="700"' if style == "bold" else "")
        family = SANS if style == "bold" else SERIF
        edge = (f' stroke="#000000" stroke-opacity="0.45" stroke-width="{size * 0.07:.1f}" paint-order="stroke"'
                if style == "bold" else "")
    left = layer.align == "left"
    x0, anchor = (size * 0.1 + card_pad, "start") if left else (bw / 2, "middle")
    effect = ' filter="url(#glow)"' if glow else ""
    ink, dim = (pal["ink"], pal["dim"]) if ed else (INK, DIM)
    vel = profile.theme in VEL_THEMES
    on_dark = ed and layer.color == "paper" and not vel   # paper themes: light text on an Ink card or over dark footage
    if on_dark:
        ink, dim = pal["card"], "#CFC8BA"
    base_fill = dim if style in ("caption", "label") and ed else (DIM if style == "caption" else ink)
    if ed and layer.color == "dim":   # quieter copy: the Limit Beat (Ink 60)
        base_fill = dim
    tint = ((VEL_LIGHT_TINTS if profile.theme == "vellum_light" and not layer.on_dark else VEL_TINTS).get(layer.color) or (pal["accent"] if layer.color == "accent" else None)) if vel else None
    if tint and not layer.highlight:   # vellum: a layer's colour sets the whole line (PHYSICAL in ochre, the gold I)
        base_fill = tint
    rows, grows = [], []
    visible = set(layer.visible_words) if layer.visible_words is not None else None
    index = 0
    for n, line in enumerate(lines):
        spans, gspans = [], []
        for k, (word, hl) in enumerate(line):
            hot = ("#C8281A" if sig else "#F07A6E") if on_dark else (tint or (pal["accent"] if ed else None))   # Signal (screen) on Ink
            fill = (hot if ed else (BOLD_RED if style == "bold" else ACCENT)) if hl else base_fill
            hidden = ' fill-opacity="0"' if visible is not None and index not in visible else ""
            sp = " " if k < len(line) - 1 else ""
            spans.append(f'<tspan fill="{fill}"{hidden}>{escape(word)}{sp}</tspan>')
            gspans.append(f'<tspan fill="{GLOW_RED if hl else fill}"{hidden if hl else " fill-opacity=\"0\""}>{escape(word)}{sp}</tspan>')
            index += 1
        y = pad + size * 1.05 + n * line_h
        attrs = (f'x="{x0:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{family}"{edge} '
                 f'font-size="{size}"{italic}{spacing}{weight}')
        rows.append(f'<text {attrs}{effect} xml:space="preserve">{"".join(spans)}</text>')
        if layer.glow and not ed and any(h for _, h in line):   # no halos on paper
            grows.append(f'<text {attrs} filter="url(#hglow)" xml:space="preserve">{"".join(gspans)}</text>')
    if grows:
        rows = grows + rows
    defs = (f'<defs><filter id="glow" x="-10%" y="-60%" width="120%" height="220%">'
            f'<feGaussianBlur stdDeviation="{size * 0.09:.1f}" result="b"/>'
            f'<feColorMatrix in="b" values="1 0 0 0 0.06  0 0.9 0 0 0.03  0 0 0.7 0 0  0 0 0 0.8 0" result="w"/>'
            f'<feMerge><feMergeNode in="w"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>') if glow else ""
    if grows:
        defs += glow_defs(size * 0.16, "hglow")
    if layer.card:   # a paper strip behind the words, as wide as the longest line (estimated)
        widest = max(sum(len(w) for w, _ in line) + len(line) - 1 for line in lines)
        cw = min(bw, widest * size * (advance + (track or 0)) + 2 * card_pad)
        cx = card_pad * 0 if left else (bw - cw) / 2
        defs += (f'<rect x="{cx:.1f}" y="0" width="{cw:.1f}" height="{bh}" fill="{pal["card"] if ed else EDITORIAL["card"]}" '
                 f'fill-opacity="0.97"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{bw}" height="{bh}" viewBox="0 0 {bw} {bh}">\n'
            + defs + "\n".join(rows) + "\n</svg>\n")



# Line-art icons on a 100x100 grid, drawn with the layer's colour (stroke 3.6). "f:" parts are filled.
ICONS = {
    "bars": ["M10 88H90", "M16 88V70H30V88", "M38 88V54H52V88", "M60 88V38H74V88", "M80 88V20"],
    "door": ["M30 88V14H70V88", "M22 88H78", "M30 14L54 22V84L30 88", "f:M46 54a3 3 0 1 0 .1 0"],
    "clock": ["M50 12a38 38 0 1 0 .1 0Z", "M50 50V26", "M50 50L67 59", "M50 14V20M86 50H80M50 86V80M14 50H20"],
    "loop": ["M80 42A31 31 0 1 0 72 70", "M82 20V42H60"],
    "dots": ["f:M20 30a5 5 0 1 0 .1 0", "f:M46 66a5 5 0 1 0 .1 0", "f:M74 28a5 5 0 1 0 .1 0", "f:M30 78a4 4 0 1 0 .1 0",
             "f:M62 44a4 4 0 1 0 .1 0", "f:M84 70a4 4 0 1 0 .1 0", "f:M54 18a3 3 0 1 0 .1 0", "f:M14 56a3 3 0 1 0 .1 0"],
    "die": ["M26 12H74Q88 12 88 26V74Q88 88 74 88H26Q12 88 12 74V26Q12 12 26 12Z",
            "f:M32 32a5 5 0 1 0 .1 0", "f:M68 32a5 5 0 1 0 .1 0", "f:M50 50a5 5 0 1 0 .1 0", "f:M32 68a5 5 0 1 0 .1 0",
            "f:M68 68a5 5 0 1 0 .1 0"],
    "network": ["M50 22L20 62M50 22L80 62M20 62H80M50 22L88 30M20 62L50 84M80 62L50 84",
                "f:M50 22m-8 0a8 8 0 1 0 16 0a8 8 0 1 0-16 0", "f:M20 62m-7 0a7 7 0 1 0 14 0a7 7 0 1 0-14 0",
                "f:M80 62m-7 0a7 7 0 1 0 14 0a7 7 0 1 0-14 0", "f:M50 84m-6 0a6 6 0 1 0 12 0a6 6 0 1 0-12 0",
                "f:M88 30m-5 0a5 5 0 1 0 10 0a5 5 0 1 0-10 0"],
    "worker": ["M34 26m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0", "M20 88L23 52Q34 42 45 52L48 88Z",
               "M60 88V68M72 88V52M84 88V34", "M56 88H90"],
    "plant": ["M50 90V46", "M50 64C28 64 22 46 22 36C40 36 50 48 50 64Z", "M50 54C68 54 76 42 76 30C60 30 50 40 50 54Z", "M28 90H72"],
    "umbrella": ["M10 54C10 28 30 12 50 12S90 28 90 54Z", "M50 54V80A9 9 0 0 1 32 80", "M30 54Q40 38 50 54Q60 38 70 54"],
    "gauge": ["M12 72A38 38 0 0 1 88 72", "M50 72L70 42", "f:M50 72m-5 0a5 5 0 1 0 10 0a5 5 0 1 0-10 0",
              "M18 50L24 54M50 30V37M82 50L76 54"],
    "landscape": ["M8 84L34 40L52 66L66 46L92 84Z", "M8 84H92", "M72 28m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0"],
    "target": ["M50 12a38 38 0 1 0 .1 0Z", "M50 26a24 24 0 1 0 .1 0Z", "f:M50 42a8 8 0 1 0 .1 0", "M50 50L86 14", "M86 14V28M86 14H72"],
    "trend": ["M10 86H90", "M14 70L38 46L54 58L84 24", "M66 24H84V42"],
    "megaphone": ["M14 40H32L70 20V80L32 60H14Z", "M26 60L32 84", "M78 38A16 16 0 0 1 78 62", "M86 28A28 28 0 0 1 86 72"],
    "key": ["M30 36a16 16 0 1 0 .1 0Z", "M46 50H90", "M78 50V64M66 50V60"],
    "compass": ["M50 12a38 38 0 1 0 .1 0Z", "M50 20L58 50L50 80L42 50Z", "f:M50 50m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0"],
    "bulb": ["M50 10A26 26 0 0 0 36 58V68H64V58A26 26 0 0 0 50 10Z", "M40 78H60M44 88H56", "M50 30V44M44 38H56"],
    "scale": ["M50 14V84", "M24 86H76", "M16 28H84", "M16 28L6 56H26Z", "M84 28L74 56H94Z", "M6 56Q16 66 26 56M74 56Q84 66 94 56"],
    "bomber": ["M50 5Q57 18 55 68L53 92H47L45 68Q43 18 50 5Z", "M55 34L96 44L95 57L55 52", "M45 34L4 44L5 57L45 52",
               "M54 84L72 90V96L52 94", "M46 84L28 90V96L48 94", "M22 49m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0",
               "M36 46m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0", "M64 46m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0",
               "M78 49m-4 0a4 4 0 1 0 8 0a4 4 0 1 0-8 0", "M50 18m-3 0a3 3 0 1 0 6 0a3 3 0 1 0-6 0"],
    "pan": ["M50 5L14 70M50 5L86 70", "M8 70Q50 98 92 70Z"],
    "boulder": ["M50 4a46 46 0 1 0 .1 0Z", "M16 38Q36 22 62 30", "M34 52Q56 44 84 58", "M22 72Q44 62 58 76", "M62 14L58 34M70 78L76 92"],
    "pusher": ["M34 16m-8 0a8 8 0 1 0 16 0a8 8 0 1 0-16 0", "M37 26L50 58", "M42 33L74 44M47 44L72 54", "M50 58L38 92M50 58L66 88"],
    "flag": ["M30 94V8", "M30 10L82 27L30 44Z"],
    "dial": ["M6 50A44 44 0 0 1 94 50", "M6 50H14M94 50H86M50 6V14M19 19L25 25M81 19L75 25"],
    "needle": ["M50 50V10", "f:M50 50m-6 0a6 6 0 1 0 12 0a6 6 0 1 0-12 0"],
    "gate": ["M18 92V12H82V92", "M10 92H90", "M18 24H82"],
    "doorclosed": ["M26 92V10H74V92", "M16 92H84", "f:M62 52a3.5 3.5 0 1 0 .1 0"],
    "head": ["M40 96V80C26 74 20 60 22 46C24 24 40 10 60 10C76 10 86 22 86 36C86 42 88 46 92 52L86 56C86 64 84 70 76 72H64V96"],
    "check": ["M20 54L42 74L82 28"],
    "cross": ["M26 26L74 74M74 26L26 74"],
    "seal": ["M50 10a40 40 0 1 0 .1 0Z", "M50 20a30 30 0 1 0 .1 0Z", "M50 30L55 44H70L58 53L63 67L50 58L37 67L42 53L30 44H45Z"],
    # Plato's cave: a seated prisoner facing right, chained at the neck to the ground; the fire; the feed
    "prisoner": ["M44 20m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0", "M42 30Q34 48 36 68", "M36 68H66L70 90H80", "M41 40L64 62",
                 "M37 33m-6 0a6 4 0 1 0 12 0a6 4 0 1 0-12 0", "M30 42m-4 0a4 6 0 1 0 8 0a4 6 0 1 0-8 0",
                 "M24 53m-4 0a4 6 0 1 0 8 0a4 6 0 1 0-8 0", "M18 64m-4 0a4 6 0 1 0 8 0a4 6 0 1 0-8 0",
                 "M12 75m-4 0a4 6 0 1 0 8 0a4 6 0 1 0-8 0", "M8 86m-4 0a4 6 0 1 0 8 0a4 6 0 1 0-8 0", "M2 92H18"],
    "flame": ["M50 6C60 24 80 36 80 60A30 30 0 0 1 20 60C20 46 30 38 34 24C40 34 44 38 48 42C52 30 52 18 50 6Z",
              "M50 84A12 12 0 0 1 38 72C38 62 46 56 50 48C54 56 62 62 62 72A12 12 0 0 1 50 84Z", "M22 94L78 86M22 86L78 94"],
    "phone": ["M30 4H70Q78 4 78 12V88Q78 96 70 96H30Q22 96 22 88V12Q22 4 30 4Z", "M44 10H56"],
    "post": ["M8 28H92Q96 28 96 32V68Q96 72 92 72H8Q4 72 4 68V32Q4 28 8 28Z", "f:M22 42m-7 0a7 7 0 1 0 14 0a7 7 0 1 0-14 0",
             "f:M10 66Q12 54 22 54Q32 54 34 66Z", "M44 40H86", "M44 50H80", "M44 60H66"],
    "heart": ["M50 84C20 64 8 50 8 34C8 20 18 12 30 12C40 12 46 18 50 26C54 18 60 12 70 12C82 12 92 20 92 34C92 50 80 64 50 84Z"],
    "link": ["M24 32H76A18 18 0 0 1 76 68H24A18 18 0 0 1 24 32Z", "M30 44H70A6 6 0 0 1 70 56H30A6 6 0 0 1 30 44Z"],
}


# Soft shadows for the firelit wall: name -> (viewBox width, height, parts). Parts are filled; "s<width>:" parts are
# stroked at that width (an arm, a chain link). Drawn blurred, in the layer's colour (usually "shadow").
_PERSON = ("M31,52 Q50,44 69,52 Q76,56 77,66 L82,134 Q82,140 76,140 L71,82 L68,148 L68,252 Q68,258 61,258 L55,258 L52,160 "
           "L48,160 L45,258 L39,258 Q32,258 32,252 L32,148 L29,82 L24,140 Q18,140 18,134 L23,66 Q24,56 31,52 Z")
_HEAD = "M50 10m-17 0a17 17 0 1 0 34 0a17 17 0 1 0-34 0"


def _placed(path: str, dx: float, dy: float, k: float) -> str:
    """An absolute-coordinate path (M, Q, L, Z only) scaled by ``k`` and moved by (dx, dy)."""
    nums = iter(float(n) for n in re.findall(r"-?[\d.]+", path))
    return re.sub(r"-?[\d.]+,-?[\d.]+|-?[\d.]+ -?[\d.]+",
                  lambda m: f"{next(nums) * k + dx:.1f},{next(nums) * k + dy:.1f}", path)


def _figure_at(dx: float, dy: float, k: float) -> list[str]:
    return [f"M{50 * k + dx:.1f} {27 * k + dy:.1f}m-{17 * k:.1f} 0a{17 * k:.1f} {17 * k:.1f} 0 1 0 {34 * k:.1f} 0"
            f"a{17 * k:.1f} {17 * k:.1f} 0 1 0-{34 * k:.1f} 0", _placed(_PERSON, dx, dy, k)]


SILHOUETTES = {
    "figure": (100, 260, [_HEAD.replace("M50 10", "M50 27"), _PERSON]),
    "figure_phone": (112, 260, [_HEAD.replace("M50 10", "M50 27"),
                                _PERSON.replace("Q76,56 77,66 L82,134 Q82,140 76,140 L71,82", "Q76,56 76,64 L71,82"),
                                "s17:M68 60L94 80L92 34", "M92 46m-9 0a9 9 0 1 0 18 0a9 9 0 1 0-18 0", "M82 2H106Q110 2 110 6V38Q110 42 106 42H82Q78 42 78 38V6Q78 2 82 2Z"]),
    "crowd": (320, 190, [part for i, (x, h) in enumerate(((40, 0), (100, 14), (160, -4), (220, 10), (280, 2)))
                         for part in (f"M{x} {62 + h}m-17 0a17 17 0 1 0 34 0a17 17 0 1 0-34 0",
                                      f"M{x - 28} 190Q{x - 30} {112 + h} {x} {98 + h}Q{x + 30} {112 + h} {x + 28} 190Z")]),
    "heart": (100, 100, ["M50 84C20 64 8 50 8 34C8 20 18 12 30 12C40 12 46 18 50 26C54 18 60 12 70 12C82 12 92 20 92 34"
                         "C92 50 80 64 50 84Z"]),
    "phone": (60, 110, ["M9 0H51Q60 0 60 9V101Q60 110 51 110H9Q0 110 0 101V9Q0 0 9 0Z"]),
    "prisoners": (380, 170, [part for x in (70, 190, 310)
                             for part in (f"M{x} {52}m-26 0a26 26 0 1 0 52 0a26 26 0 1 0-52 0",
                                          f"M{x - 56} 170Q{x - 58} 104 {x} 88Q{x + 58} 104 {x + 56} 170Z")]
                 + [f"s8:M{x - 10} 128a10 6 0 1 0 20 0a10 6 0 1 0-20 0" for x in range(14, 380, 18)]),
    "head": (100, 100, ["M40 96V80C26 74 20 60 22 46C24 24 40 10 60 10C76 10 86 22 86 36C86 42 88 46 92 52L86 56C86 64 84 70 "
                        "76 72H64V96Z"]),
    "family": (270, 260, _figure_at(0, 0, 1.0) + _figure_at(84, 8, 0.97) + _figure_at(172, 104, 0.6)),
    "chain": (320, 44, [f"s7:M{x - 17} 22a17 {11 if i % 2 == 0 else 4} 0 1 0 34 0a17 {11 if i % 2 == 0 else 4} 0 1 0-34 0"
                        for i, x in enumerate(range(20, 320, 28))]),
}


def silhouette_body(name: str, colour: str, bw: int, bh: int) -> str:
    """A soft shadow fitted inside the box, with room around it for the blur."""
    vw, vh, parts = SILHOUETTES[name]
    soft = max(vw, vh) * 0.012
    m = soft * 4
    out = []
    for part in parts:
        if part.startswith("s") and ":" in part[:4]:
            width, d = part[1:].split(":", 1)
            out.append(f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            out.append(f'<path d="{part}" fill="{colour}"/>')
    return (f'<svg x="0" y="0" width="{bw}" height="{bh}" viewBox="{-m:.1f} {-m:.1f} {vw + 2 * m:.1f} {vh + 2 * m:.1f}" '
            f'preserveAspectRatio="xMidYMid meet"><defs><filter id="soft" x="-20%" y="-20%" width="140%" height="140%">'
            f'<feGaussianBlur stdDeviation="{soft:.2f}"/></filter></defs><g filter="url(#soft)">{"".join(out)}</g></svg>')


def icon_body(name: str, colour: str, stroke: float) -> str:
    out = []
    for part in ICONS[name]:
        fill = part.startswith("f:")
        d = part[2:] if fill else part
        out.append(f'<path d="{d}" fill="{colour if fill else "none"}" stroke="{colour}" stroke-width="{stroke}" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def glow_defs(std: float, ident: str = "gl", region: tuple[int, int] | None = None) -> str:
    """A halo filter. ``region`` (width, height) fixes the filter area to the whole image, which a perfectly flat
    shape (a straight line) needs: its own bounding box has no height, so a relative region would clip it away."""
    area = (f'filterUnits="userSpaceOnUse" x="0" y="0" width="{region[0]}" height="{region[1]}"' if region
            else 'x="-40%" y="-40%" width="180%" height="180%"')
    return (f'<defs><filter id="{ident}" {area}>'
            f'<feGaussianBlur in="SourceGraphic" stdDeviation="{std:.1f}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')

SHAPE_FILL = {"ink": INK, "dim": DIM, "accent": ACCENT, "stone": "#6f675b", "shadow": "#1a0d06", "gold": "#c9a45c",
              "cobalt": "#7d9be0", "yellow": "#e8c26a", "paper": INK, "mist": "#3a3630",
              "ochre": "#BE8C50", "rose": "#C8788C", "sky": "#80A8CC", "night": "#12142A"}
ED_SHAPE_FILL = {"ink": "#202124", "dim": "#666A70", "accent": "#E85D4F", "stone": "#E6E2D9", "shadow": "#202124",
                 "gold": "#F2C94C", "cobalt": "#3157C8", "yellow": "#F2C94C", "paper": "#FFFDF8", "mist": "#E6E2D9",
                 "ochre": "#B9853F", "rose": "#C0607A", "sky": "#3157C8", "night": "#12142A"}
SIG_SHAPE_FILL = {"ink": "#1B1815", "dim": "#6E6656", "accent": "#AD2012", "stone": "#D9D4C4", "shadow": "#1B1815",
                  "gold": "#AD2012", "cobalt": "#1B1815", "yellow": "#AD2012", "paper": "#F1F1EC", "mist": "#D9D4C4",
                  "ochre": "#AD2012", "rose": "#AD2012", "sky": "#1B1815", "night": "#12142A"}
COL_SHAPE_FILL = {"ink": "#111111", "dim": "#4A3F12", "accent": "#E2261C", "stone": "#C99F00", "shadow": "#111111",
                  "gold": "#E2261C", "cobalt": "#111111", "yellow": "#F4C20D", "paper": "#F3EBDD", "mist": "#E0B10B",
                  "ochre": "#E2261C", "rose": "#E2261C", "sky": "#111111", "night": "#111111"}
VEL_SHAPE_FILL = {"ink": "#F3EBD8", "dim": "#B3A88F", "accent": "#CDAC62", "stone": "#8C784E", "shadow": "#05060F",
                  "gold": "#DABC60", "cobalt": "#80A8CC", "yellow": "#DABC60", "paper": "#F3EBD8", "mist": "#3A3D5C",
                  "night": "#12142A", **VEL_TINTS}
VEL_LIGHT_SHAPE_FILL = {"ink": "#1E2240", "dim": "#6C6553", "accent": "#9A7A34", "stone": "#B9A57A", "shadow": "#3A3020",
                        "gold": "#9A7A34", "cobalt": "#3F6E99", "yellow": "#9A7A34", "paper": "#FFFFFF", "mist": "#D8D0BE",
                        "night": "#12142A", **VEL_LIGHT_TINTS}
PAPER = "#e4d9c3"              # the paper-cutout figures


def _pen_body(layer: TimelineLayer, bw: int, bh: int, colour: str, w8: int) -> str:
    """A marker-pen stroke filling the box: underline, double, strike, circle, tick or bracket. Drawn twice, the
    second pass a little offset and fainter, so it reads as ink from a real pen rather than a vector line."""
    rng = random.Random(layer.seed or 4)
    m = w8 * 1.2
    if layer.mark in ("underline", "double", "strike"):
        rows = (bh * 0.35, bh * 0.75) if layer.mark == "double" else (bh / 2,)
        paths = []
        for k, y0 in enumerate(rows):
            pts = [(m + (bw - 2 * m) * i / 16, y0 + bh * 0.08 * math.sin(math.pi * i / 16) * (1 if k else -1)
                    - (bh * 0.1 * i / 16 if layer.mark == "strike" else 0) + rng.uniform(-0.6, 0.6)) for i in range(17)]
            paths.append(pts)
    elif layer.mark == "circle":
        rx, ry = (bw / 2 - m) / 1.045, (bh / 2 - m) / 1.025   # the wobble below must stay inside the box
        paths = [[(bw / 2 + rx * (1 + 0.035 * math.sin(3 * a + 1) + rng.uniform(-0.005, 0.005)) * math.cos(a),
                   bh / 2 + ry * (0.97 + 0.05 * i / 80) * math.sin(a))
                  for i, a in ((i, -2.6 + 1.1 * 2 * math.pi * i / 80) for i in range(81))]]
    elif layer.mark == "tick":
        paths = [[(m, bh * 0.55), (bw * 0.38, bh - m), (bw - m, m)]]
    else:  # bracket: down the left of a block of text
        paths = [[(bw - m, m), (m, m * 1.3), (m * 1.1, bh - m * 1.3), (bw - m, bh - m)]]
    out = []
    for pts in paths:
        for k, (dy, alpha, w) in enumerate(((0, 0.92, w8), (w8 * 0.25, 0.45, max(w8 - 2, 2)))):
            d = " ".join(f"{x:.1f},{y + dy:.1f}" for x, y in pts)
            out.append(f'<polyline points="{d}" fill="none" stroke="{colour}" stroke-opacity="{alpha}" stroke-width="{w}" '
                       f'stroke-linecap="round" stroke-linejoin="round"/>')
    return "".join(out)


def shape_svg(layer: TimelineLayer, profile: RenderProfile) -> str:
    """Transparent SVG for a shape layer, drawn to fill its box (width x max_height of the frame)."""
    z = max(layer.zoom_from, layer.zoom_to)
    bw, bh = _even(profile.width * layer.width * z), _even(profile.height * layer.max_height * z)
    ed = paper_theme(profile) is not None
    theme = "vellum" if profile.theme in VEL_THEMES and layer.on_dark else profile.theme   # a beat dropped to indigo
    fills = ({"signal": SIG_SHAPE_FILL, "collage": COL_SHAPE_FILL, "vellum": VEL_SHAPE_FILL, "vellum_light": VEL_LIGHT_SHAPE_FILL}.get(theme)
             or (ED_SHAPE_FILL if ed else SHAPE_FILL))
    colour = fills[layer.color]
    hot_fill = fills["accent"] if ed else ACCENT
    stroke = max(round(min(bw, bh) * 0.02), 2) if layer.shape == "ring" else max(round(profile.height * 0.003 * z), 2)
    if layer.shape == "circle":
        r = min(bw, bh) / 2 - 1
        body = f'<circle cx="{bw / 2:.1f}" cy="{bh / 2:.1f}" r="{r:.1f}" fill="{colour}"/>'
    elif layer.shape == "ring":
        r = min(bw, bh) / 2 - stroke
        dash = f' stroke-dasharray="{stroke * 4:.1f} {stroke * 3:.1f}"' if layer.dashed else ""
        body = f'<circle cx="{bw / 2:.1f}" cy="{bh / 2:.1f}" r="{r:.1f}" fill="none" stroke="{colour}" stroke-width="{stroke}"{dash}/>'
    elif layer.shape in ("line", "arrow"):
        y = bh / 2
        head = min(bh / 2, stroke * 5) if layer.shape == "arrow" else 0
        body = f'<line x1="0" y1="{y:.1f}" x2="{bw - head * 0.6:.1f}" y2="{y:.1f}" stroke="{colour}" stroke-width="{stroke}"/>'
        if head:
            body += (f'<path d="M{bw - head * 1.4:.1f},{y - head:.1f} L{bw - 1:.1f},{y:.1f} L{bw - head * 1.4:.1f},{y + head:.1f}" '
                     f'fill="none" stroke="{colour}" stroke-width="{stroke}" stroke-linejoin="round" stroke-linecap="round"/>')
    elif layer.shape == "curve":  # a line through given points (y up), with a dot at its end
        pts = " ".join(f"{x * (bw - 12) + 6:.1f},{(1 - y) * (bh - 12) + 6:.1f}" for x, y in layer.points)
        ex, ey = layer.points[-1]
        body = (f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="{stroke * 1.6:.1f}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>'
                f'<circle cx="{ex * (bw - 12) + 6:.1f}" cy="{(1 - ey) * (bh - 12) + 6:.1f}" r="{stroke * 3.2:.1f}" fill="{colour}"/>')
    elif layer.shape == "bars":  # outlined bars on a baseline; marked bars are filled in the accent colour
        top, n = max(layer.values) or 1.0, len(layer.values)
        slot = bw / n
        rects = []
        for i, v in enumerate(layer.values):
            hh = (bh - 6) * v / top
            hot = i in layer.marked
            rects.append(f'<rect x="{i * slot + slot * 0.15:.1f}" y="{bh - 3 - hh:.1f}" width="{slot * 0.7:.1f}" '
                         f'height="{max(hh, 0.1):.1f}" fill="{hot_fill if hot else "none"}" '
                         f'stroke="{hot_fill if hot else colour}" stroke-width="{stroke}"/>')
        body = "".join(rects) + f'<line x1="0" y1="{bh - 3}" x2="{bw}" y2="{bh - 3}" stroke="{colour}" stroke-width="{stroke}"/>'
    elif layer.shape == "block":  # a solid rectangle filling the box (a progress fill, a door leaf)
        body = f'<rect x="0" y="0" width="{bw}" height="{bh}" rx="{min(bw, bh) * 0.08:.1f}" fill="{colour}"/>'
    elif layer.shape == "frame":  # an outlined rectangle filling the box
        body = (f'<rect x="{stroke}" y="{stroke}" width="{bw - 2 * stroke}" height="{bh - 2 * stroke}" '
                f'rx="{min(bw, bh) * 0.08:.1f}" fill="none" stroke="{colour}" stroke-width="{stroke}"/>')
    elif layer.shape == "icon":  # a line-art icon, fitted inside the box
        body = (f'<svg x="0" y="0" width="{bw}" height="{bh}" viewBox="0 0 100 100" preserveAspectRatio="xMidYMid meet">'
                f'{icon_body(layer.icon, colour, 3.6)}</svg>')
    elif layer.shape == "silhouette":  # a soft shadow cast on the firelit wall
        body = silhouette_body(layer.figure, colour, bw, bh)
    elif layer.shape == "firewall":  # a rock wall lit by a fire below: warm at the centre, dark at the edges, faintly textured
        vw, vh = bw / z, bh / z    # texture in unzoomed units, so it scales with the zoom like everything else
        body = (f'<svg x="0" y="0" width="{bw}" height="{bh}" viewBox="0 0 {vw:.1f} {vh:.1f}" preserveAspectRatio="none">'
                '<defs><radialGradient id="w" cx="0.5" cy="0.58" r="0.72"><stop offset="0" stop-color="#e9b86e"/>'
                '<stop offset="0.32" stop-color="#bb7431"/><stop offset="0.68" stop-color="#4a2410"/>'
                '<stop offset="1" stop-color="#0b0605"/></radialGradient>'
                '<filter id="rock" x="0" y="0" width="100%" height="100%">'
                f'<feTurbulence type="fractalNoise" baseFrequency="{6.0 / max(vw, 1):.5f} {9.0 / max(vh, 1):.5f}" numOctaves="4" seed="7"/>'
                '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.42 -0.04"/></filter></defs>'
                f'<rect width="{vw:.1f}" height="{vh:.1f}" fill="url(#w)"/>'
                f'<rect width="{vw:.1f}" height="{vh:.1f}" filter="url(#rock)"/></svg>')
    elif layer.shape == "dotgrid":  # a grid of dots: plain in the layer's colour, or only the marked ones
        cols, rows = layer.grid
        cw, ch = bw / cols, bh / rows
        r = min(cw, ch) * 0.32
        dots = []
        for i in range(cols * rows):
            if layer.only_marked and i not in layer.marked:
                continue
            row_, col_ = divmod(i, cols)
            dots.append(f'<circle cx="{col_ * cw + cw / 2:.1f}" cy="{row_ * ch + ch / 2:.1f}" r="{r:.1f}" fill="{colour}"/>')
        body = "".join(dots)
    elif layer.shape == "crowd":  # a grid of small figures: outlines, with marked ones filled
        cols, rows = layer.grid
        cw, ch = bw / cols, bh / rows
        figs = []
        for i in range(cols * rows):
            r, c = divmod(i, cols)
            fill = i in layer.marked
            if layer.only_marked and not fill:
                continue
            fig = (f'<g transform="translate({c * cw + cw * 0.5:.1f},{r * ch + ch * 0.92:.1f}) scale({min(cw * 0.7, ch * 0.78) / 40:.3f})">'
                   f'<circle cx="0" cy="-34" r="6" fill="{colour if fill else "none"}" stroke="{colour}" stroke-width="2.2"/>'
                   f'<path d="M-10,0 L-9,-22 Q0,-27 9,-22 L10,0 Z" fill="{colour if fill else "none"}" '
                   f'stroke="{colour}" stroke-width="2.2" stroke-linejoin="round"/></g>')
            figs.append(fig)
        body = "".join(figs)
    elif layer.shape == "glow":  # a soft radial light
        glow = {"accent": "#ff6a2e", "ink": "#f3e6c8", "dim": DIM, "stone": "#a8946a", "shadow": "#1a0d06",
                "gold": "#e8c27a"}.get(layer.color, colour)
        body = (f'<defs><radialGradient id="g"><stop offset="0" stop-color="{glow}" stop-opacity="0.75"/>'
                f'<stop offset="0.45" stop-color="{glow}" stop-opacity="0.28"/>'
                f'<stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient></defs>'
                f'<ellipse cx="{bw / 2:.1f}" cy="{bh / 2:.1f}" rx="{bw / 2:.1f}" ry="{bh / 2:.1f}" fill="url(#g)"/>')
    elif layer.shape == "scrim":  # darkens toward the bottom of its box, so bold text over footage stays readable
        body = ('<defs><linearGradient id="d" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#000000" stop-opacity="0"/>'
                '<stop offset="0.55" stop-color="#000000" stop-opacity="0.55"/>'
                '<stop offset="1" stop-color="#000000" stop-opacity="0.85"/></linearGradient></defs>'
                f'<rect width="{bw}" height="{bh}" fill="url(#d)"/>')
    elif layer.shape == "shade":  # darkens toward the left edge, so text set there stays readable
        body = ('<defs><linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#0b0b0d" stop-opacity="0.85"/>'
                '<stop offset="1" stop-color="#0b0b0d" stop-opacity="0"/></linearGradient></defs>'
                f'<rect width="{bw}" height="{bh}" fill="url(#s)"/>')
    elif layer.shape == "stars":  # a seeded field of small stars
        rng = random.Random(layer.seed)
        dots = []
        for _ in range(int(bw * bh / 9000)):
            r = rng.choice((0.7, 0.9, 1.1, 1.5)) * max(profile.height / 1080, 0.5) * 1.4
            dots.append(f'<circle cx="{rng.uniform(0, bw):.1f}" cy="{rng.uniform(0, bh):.1f}" r="{r:.2f}" '
                        f'fill="#efe9dc" opacity="{rng.uniform(0.35, 0.95):.2f}"/>')
        body = "".join(dots)
    elif layer.shape == "scribble":  # a hand-drawn loop: uneven, overshooting where it started
        rng = random.Random(layer.seed or 3)
        w8 = max(round(min(bw, bh) * 0.035), 3)
        rx, ry = bw / 2 - w8 * 1.5, bh / 2 - w8 * 1.5
        pts = []
        for i in range(97):
            a = -0.6 + 1.15 * 2 * math.pi * i / 96
            wob = 1 + 0.04 * math.sin(3 * a + (layer.seed or 3)) + rng.uniform(-0.006, 0.006)
            pts.append(f"{bw / 2 + rx * wob * math.cos(a):.1f},{bh / 2 + ry * wob * math.sin(a) * (0.96 + 0.06 * i / 96):.1f}")
        body = (f'<polyline points="{" ".join(pts)}" fill="none" stroke="{colour}" stroke-width="{w8}" '
                f'stroke-linecap="round" stroke-linejoin="round"/>')
    elif layer.shape == "marker":  # a highlighter stroke: a fat, slightly uneven band with rounded ends
        rng = random.Random(layer.seed or 1)
        r = bh * 0.42
        top = [(r + (bw - 2 * r) * i / 12, bh / 2 - r * (0.86 + rng.uniform(-0.08, 0.08))) for i in range(13)]
        bot = [(r + (bw - 2 * r) * i / 12, bh / 2 + r * (0.86 + rng.uniform(-0.08, 0.08))) for i in range(12, -1, -1)]
        path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in top)
        path += f" A{r:.1f},{r:.1f} 0 0 1 {bot[0][0]:.1f},{bot[0][1]:.1f} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in bot[1:])
        path += f" A{r:.1f},{r:.1f} 0 0 1 {top[0][0]:.1f},{top[0][1]:.1f} Z"
        body = f'<path d="{path}" fill="{colour}"/>'
    elif layer.shape == "grain" and profile.theme == "collage":   # the collage's printed dot screen (7 px at 720p)
        step = 7 * profile.height / 720
        body = (f'<defs><pattern id="pd" width="{step:.2f}" height="{step:.2f}" patternUnits="userSpaceOnUse">'
                f'<circle cx="{step / 2:.2f}" cy="{step / 2:.2f}" r="{step * 0.17:.2f}" fill="#000" fill-opacity="0.10"/>'
                f'</pattern></defs><rect width="{bw}" height="{bh}" fill="url(#pd)"/>')
    elif layer.shape == "grain":  # faint paper fibres over the whole box
        body = (f'<defs><filter id="pg" x="0" y="0" width="100%" height="100%">'
                f'<feTurbulence type="fractalNoise" baseFrequency="{0.9 * 1080 / max(profile.height, 1):.3f}" numOctaves="2" seed="{layer.seed or 5}"/>'
                + ('<feColorMatrix values="0 0 0 0 0.95  0 0 0 0 0.92  0 0 0 0 0.85  0 0 0 0.10 -0.045"/></filter></defs>'
                   if profile.theme == "vellum" else
                   '<feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.38  0 0 0 0 0.28  0 0 0 0.16 -0.07"/></filter></defs>')
                + f'<rect width="{bw}" height="{bh}" filter="url(#pg)"/>')
    elif layer.shape == "shadowbox":  # the soft shadow a print casts on the desk
        m = min(bw, bh) * 0.08
        body = (f'<defs><filter id="sb" x="-20%" y="-20%" width="140%" height="140%">'
                f'<feGaussianBlur stdDeviation="{min(bw, bh) * 0.025:.1f}"/></filter></defs>'
                f'<rect x="{m:.1f}" y="{m * 1.25:.1f}" width="{bw - 2 * m:.1f}" height="{bh - 2 * m:.1f}" fill="#3a2a18" '
                f'fill-opacity="0.32" filter="url(#sb)"/>')
    elif layer.shape == "pen":  # the Reckoning Mark: one marker-pen stroke, slightly uneven, in the layer's colour
        body = _pen_body(layer, bw, bh, colour, max(round(profile.height * 0.0065 * z), 3))
    elif layer.shape == "sheet":  # a sheet of vellum: a soft shadow, a milky see-through fill, a fine gold edge
        m = min(bw, bh) * 0.04                                  # room on the right and bottom for the shadow
        w0, h0, k = bw - m, bh - m, min(bw, bh) * layer.peel   # the sheet, and its folded-back top-right corner
        lw = max(profile.height * 0.0018 * z, 1.2)
        edge, light = fills["accent"], theme == "vellum_light"
        pts = [(lw, lw), (w0 - k, lw), (w0 - lw, k), (w0 - lw, h0 - lw), (lw, h0 - lw)] if k else \
              [(lw, lw), (w0 - lw, lw), (w0 - lw, h0 - lw), (lw, h0 - lw)]
        poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        ring = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
        shifted = "M" + " L".join(f"{x + m * 0.55:.1f},{y + m * 0.75:.1f}" for x, y in pts) + "Z"
        body = (f'<defs><filter id="vs" x="-10%" y="-10%" width="120%" height="120%">'
                f'<feGaussianBlur stdDeviation="{m * 0.35:.1f}"/></filter>'
                f'<mask id="vm"><rect width="{bw}" height="{bh}" fill="white"/><path d="{ring}" fill="black"/></mask></defs>'
                f'<g mask="url(#vm)"><path d="{shifted}" fill="{fills["shadow"]}" fill-opacity="{0.2 if light else 0.55}" '
                f'filter="url(#vs)"/></g>'
                f'<polygon points="{poly}" fill="{colour}" fill-opacity="{0.6 if light and layer.color == "paper" else 0.2}"/>'
                f'<polygon points="{poly}" fill="none" stroke="{edge}" stroke-opacity="0.62" stroke-width="{lw:.1f}"/>')
        if k:
            fold = f"{w0 - k:.1f},{lw:.1f} {w0 - k:.1f},{k:.1f} {w0 - lw:.1f},{k:.1f}"
            body += (f'<polygon points="{fold}" fill="#F3EBD8" fill-opacity="0.42"/>'
                     f'<polyline points="{fold}" fill="none" stroke="{edge}" stroke-opacity="0.8" stroke-width="{lw:.1f}"/>')
    elif layer.shape == "oval":  # a ring of the diagram: an ellipse filling the box, faintly filled, outlined
        lw = max(profile.height * 0.0028 * z, 1.5)
        body = (f'<ellipse cx="{bw / 2:.1f}" cy="{bh / 2:.1f}" rx="{bw / 2 - lw:.1f}" ry="{bh / 2 - lw:.1f}" '
                f'fill="{colour}" fill-opacity="0.12" stroke="{colour}" stroke-opacity="0.9" stroke-width="{lw:.1f}"/>')
    elif layer.shape == "ledger":  # the Ledger Rule: a thin rule with small ticks every 96 px (at 1080p)
        lw, step, tick = max(round(profile.height * 0.002), 1), profile.height * 96 / 1080, max(profile.height * 6 / 1080, 3)
        y = bh / 2
        ticks = "".join(f'<rect x="{x * step:.1f}" y="{y - tick:.1f}" width="{lw}" height="{tick:.1f}" fill="{colour}"/>'
                        for x in range(int(bw / step) + 1))
        body = f'<rect x="0" y="{y:.1f}" width="{bw}" height="{lw}" fill="{colour}"/>' + ticks
    else:  # person: a flat paper-cutout figure, standing
        colour = PAPER if layer.color == "ink" and not ed else colour
        body = (f'<svg x="0" y="0" width="{bw}" height="{bh}" viewBox="0 0 100 260" preserveAspectRatio="xMidYMid meet">'
                f'<circle cx="50" cy="27" r="17" fill="{colour}"/>'
                f'<path d="M31,52 Q50,44 69,52 Q76,56 77,66 L82,134 Q82,140 76,140 L71,82 L68,148 L68,252 Q68,258 61,258 '
                f'L55,258 L52,160 L48,160 L45,258 L39,258 Q32,258 32,252 L32,148 L29,82 L24,140 Q18,140 18,134 '
                f'L23,66 Q24,56 31,52 Z" fill="{colour}"/></svg>')
    if layer.flip:
        body = f'<g transform="translate({bw},0) scale(-1,1)">{body}</g>'
    defs = ""
    if layer.glow and not ed:
        defs = glow_defs(max(min(bw, bh) * 0.022, 2.0), region=(bw, bh))
        body = f'<g filter="url(#gl)">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{bw}" height="{bh}" viewBox="0 0 {bw} {bh}">\n'
            f"{defs}{body}\n</svg>\n")


# ffmpeg's SVG decoder hands back premultiplied colour labelled as straight, so a see-through light colour (a 60% white
# sheet) lands as grey. ``straight`` divides the colour back out. Only The Vellum uses it, so older looks stay as approved.
_UNPREMULTIPLY = (
    "geq=r='if(alpha(X,Y),min(255,r(X,Y)*255/alpha(X,Y)),0)':g='if(alpha(X,Y),min(255,g(X,Y)*255/alpha(X,Y)),0)':"
    "b='if(alpha(X,Y),min(255,b(X,Y)*255/alpha(X,Y)),0)':a='alpha(X,Y)'")


def svg_to_png_command(ffmpeg: str, svg: str, out: str, *, straight: bool = False) -> list[str]:
    vf = "format=rgba" + ("," + _UNPREMULTIPLY if straight else "")
    return [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", svg, "-vf", vf,
            "-frames:v", "1", "-update", "1", out]


# --- stage 2: animate the prepared layers on the canvas -----------------------------

def _num(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".") or "0"


def _smooth_fullframe(layer: TimelineLayer) -> bool:
    """A picture filling the frame that moves (a push, a drift): drawn with the sub-pixel warp."""
    moving = layer.zoom_from != layer.zoom_to or layer.drift_x != 0 or layer.drift_y != 0
    return (layer.kind in ("image", "video") and moving and not (layer.rotate_from or layer.rotate_to)
            and layer.width >= 0.999 and layer.max_height >= 0.999 and abs(layer.x - 0.5) < 1e-6
            and abs(layer.y - 0.5) < 1e-6 and layer.edge == "none" and not layer.border)


def composition_command(ffmpeg: str, layers: list[TimelineLayer], pngs: list[str], profile: RenderProfile,
                        duration: float, out: str) -> list[str]:
    """Animate prepared layer PNGs over a dark canvas into a silent H.264 clip of ``duration`` seconds."""
    w, h, fps = profile.width, profile.height, fps_arg(profile.fps)
    d = f"{duration:.3f}"
    args = [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "warning", "-y"]
    if len(layers) > MANY_LAYERS:   # every layer's filters start their own threads; past this, the system runs out
        args += ["-filter_complex_threads", "2", "-filter_threads", "2"]
    canvas = paper_theme(profile)["canvas"] if paper_theme(profile) else CANVAS
    args += ["-f", "lavfi", "-i", f"color=c={canvas}:s={w}x{h}:r={fps}:d={d}"]
    for layer, png in zip(layers, pngs):
        if layer.kind == "video":   # footage plays (looping if short) inside its box
            args += ["-stream_loop", "-1", "-t", d, "-i", png]
        else:   # a still only needs frames until it leaves (a burst picture lives a fraction of a second)
            until = min(layer.end + 2 / profile.fps, duration) if layer.end is not None else duration  # + the exit frame
            args += ["-loop", "1", "-framerate", fps, "-t", f"{max(until, 0.04):.3f}", "-i", png]
    parts, last = [], "[0:v]"
    for i, layer in enumerate(layers, 1):
        start = min(layer.start, duration)
        end = min(layer.end if layer.end is not None else duration, duration)
        life = max(end - start, 0.04)
        # Drift and zoom follow the parent layer's clock (phrase steps of a reveal share it).
        m_start = min(layer.motion_start if layer.motion_start is not None else start, duration)
        m_end = min(layer.motion_end if layer.motion_end is not None else end, duration)
        m_life = max(m_end - m_start, 0.04)
        zmax = max(layer.zoom_from, layer.zoom_to)
        p = f"clip((t-{_num(m_start)})/{_num(m_life)},0,1)"
        if layer.motion_ease:
            p = f"({p})*({p})*(3-2*({p}))"
        z = f"({_num(layer.zoom_from)}+({_num(layer.zoom_to - layer.zoom_from)})*{p})/{_num(zmax)}"
        chain = f"[{i}:v]format=rgba"
        if layer.kind != "video" and start > 0:
            # drop the frames before the layer appears, so its scaling and effects only run while it's on screen
            # (timestamps are kept, so fades and motion stay on the same clock; overlay shows nothing until then)
            chain = f"[{i}:v]trim=start={_num(start)},format=rgba"
        if layer.kind == "video":   # fill the box, and start playing when the layer appears
            bw, bh = box_px(layer, profile)
            looks = "".join(f"{f}," for f in look_filters(layer, profile))
            chain = (f"[{i}:v]scale={bw}:{bh}:force_original_aspect_ratio=increase:flags=lanczos,crop={bw}:{bh},{looks}"
                     f"fps={fps},setpts=PTS-STARTPTS+{_num(start)}/TB,format=rgba")
            if layer.border:
                b = border_px(bw, bh)
                chain += f",pad=iw+{2 * b}:ih+{2 * b}:{b}:{b}:color={(paper_theme(profile) or EDITORIAL)['card']}"
        smooth = _smooth_fullframe(layer)
        if smooth:
            # A full-frame picture moving slowly: warp it with sub-pixel precision every frame, instead of scaling
            # to whole-pixel sizes and placing at whole-pixel positions (which steps a pixel at a time: a visible tick)
            tt = f"({_num(start)}+in/{profile.fps:.6f})"
            q = f"clip(({tt}-{_num(m_start)})/{_num(m_life)},0,1)"
            if layer.motion_ease:
                q = f"({q})*({q})*(3-2*({q}))"
            sc = f"(({_num(layer.zoom_from)}+({_num(layer.zoom_to - layer.zoom_from)})*{q})/{_num(zmax)})"
            ux = f"(({_num(layer.x)}+({_num(layer.drift_x)})*{q})*{w})"
            uy = f"(({_num(layer.y)}+({_num(layer.drift_y)})*{q})*{h})"
            u0, u1 = f"(W/2-{ux}/{sc})", f"(W/2+({w}-{ux})/{sc})"
            v0, v1 = f"(H/2-{uy}/{sc})", f"(H/2+({h}-{uy})/{sc})"
            chain += (f",perspective=x0='{u0}':y0='{v0}':x1='{u1}':y1='{v0}':x2='{u0}':y2='{v1}':x3='{u1}':y3='{v1}'"
                      f":interpolation=cubic:eval=frame,scale={w}:{h}:flags=lanczos")
        elif layer.rotate_from or layer.rotate_to:  # turn about the layer's centre, before any zoom
            big = max(abs(layer.rotate_from), abs(layer.rotate_to))
            ang = (f"({_num(layer.rotate_from)}+({_num(layer.rotate_to - layer.rotate_from)})*{p})*PI/180"
                   if layer.rotate_from != layer.rotate_to else f"{_num(layer.rotate_from)}*PI/180")
            if layer.rotate_from == layer.rotate_to or big < 90:   # room for the corners at the largest angle
                rad = f"{big * 3.14159265 / 180:.5f}"
                size = f"ow=rotw({rad}):oh=roth({rad})"
            else:                                                   # a full spin (a ball): keep the size
                size = "ow=iw:oh=ih"
            chain += f",rotate=a='{ang}':{size}:c=black@0"
        if smooth:
            pass
        elif layer.zoom_from != layer.zoom_to:
            chain += f",scale=w='trunc(iw*{z}/2)*2':h='trunc(ih*{z}/2)*2':eval=frame"
        elif zmax != 1:
            chain += f",scale=w='trunc(iw/{_num(zmax)}/2)*2':h='trunc(ih/{_num(zmax)}/2)*2'"
        fin = min(layer.fade_in, life / 2)
        fout = min(layer.fade_out, life / 2)
        if layer.reveal == "draw":  # a line drawing itself on: an alpha wipe over the fade-in time
            wipe = f"clip((T-{_num(start)})/{_num(max(layer.fade_in, 0.3))},0,1)"
            edge = f"gte(X,W*(1-{wipe}))" if layer.flip else f"lte(X,W*{wipe})"
            chain += f",geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='alpha(X,Y)*{edge}'"
            fin = 0
        if layer.pulse > 0:  # breathe: alpha between 55% and 100% on a slow sine
            phase = (layer.seed % 628) / 100
            chain += (f",geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
                      f"a='alpha(X,Y)*(0.775+0.225*sin(2*PI*T/{_num(layer.pulse)}+{phase:.2f}))'")
        if layer.opacity < 1:   # see-through: a double exposure, a light leak
            chain += f",colorchannelmixer=aa={layer.opacity:.3f}"
        if fin > 0:
            chain += f",fade=t=in:st={_num(start)}:d={_num(fin)}:alpha=1"
        if fout > 0:
            chain += f",fade=t=out:st={_num(end - fout)}:d={_num(fout)}:alpha=1"
        parts.append(chain + f"[l{i}]")
        cx = f"({_num(layer.x)}+({_num(layer.drift_x)})*{p})*{w}" if not smooth else f"{w}/2"
        cy = f"({_num(layer.y)}+({_num(layer.drift_y)})*{p})*{h}" if not smooth else f"{h}/2"
        target = f"[c{i}]"
        parts.append(f"{last}[l{i}]overlay=x='{cx}-w/2':y='{cy}-h/2':eval=frame:format=auto:"
                     f"enable='between(t,{_num(start)},{_num(end)})'{target}")
        last = target
    parts.append(f"{last}format=yuv420p,trim=duration={d},setpts=PTS-STARTPTS[vout]")
    args += ["-filter_complex", ";".join(parts), "-map", "[vout]", "-an",
             "-c:v", "libx264", "-preset", profile.video_preset, "-crf", str(max(profile.crf - 2, 0)),
             *(["-x264-params", profile.x264_params] if profile.x264_params else []),
             "-pix_fmt", "yuv420p", "-r", fps, "-t", d, out]
    return args


_CODE_DIGEST = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:16]


def prepare_layer_files(layers: list[TimelineLayer], profile: RenderProfile,
                        work: Path) -> list[tuple[TimelineLayer, Path]]:
    """Where each layer's prepared PNG goes: named by content, frame size and this module's code, so a changed
    layer, profile or drawing fix never reuses a stale file."""
    out = []
    for layer in layers:
        payload = {"layer": layer.model_dump(mode="json", exclude={"path"}), "size": [profile.width, profile.height],
                   "code": _CODE_DIGEST}
        key = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:12]
        out.append((layer, work / f"layer-{key}.png"))
    return out
