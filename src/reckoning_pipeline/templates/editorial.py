"""Building blocks for the editorial theme (project.json ``"theme": "editorial"``): the Reckoning Self brand look.

Warm paper, deep ink, one coral accent; real footage and paintings either full-bleed or as prints on the desk,
annotated by hand. Every helper returns layer dicts on the scene clock (``Plan.add`` makes them beat-relative).
Text styles map to the brand faces in this theme: bold/heading -> Space Grotesk, statement/quote -> DM Serif Display,
caption -> Inter, label -> IBM Plex Mono.
"""

from __future__ import annotations

import math

from .kit import shape, text

INK_FILL = "ink"


def full(asset_id, start, *, clip=False, zoom=(1.0, 1.08), drift=(0.0, 0.0), crop=None, end=None, fade_in=0.35):
    """A clip or painting filling the frame, always moving a little."""
    kw = {"x": 0.5, "y": 0.5, "width": 1.0, "max_height": 1.0, "start": start, "fade_in": fade_in, "enter": "none",
          "zoom_from": zoom[0], "zoom_to": zoom[1], "drift_x": drift[0], "drift_y": drift[1]}
    if end is not None:
        kw["end"] = end
    if clip:
        return [{"kind": "video", "asset_id": asset_id, **kw}]
    layer = {"kind": "image", "asset_id": asset_id, "edge": "none", "fit": "cover", **kw}
    if crop:
        layer["crop"] = crop
    return [layer]


def print_(asset_id, start, x, y, w, h, *, tilt=0.0, clip=False, crop=None, end=None, slide=0.02, land=0.6):
    """A picture as a photograph on the desk: white border, a soft shadow under it, a slight tilt. It slides in
    quickly (``land`` seconds, eased) and then lies still, like a real print: a slow drift would step a pixel at a
    time and read as a shake. ``w``/``h`` are the picture's box (frame fractions)."""
    common = {"start": start, "rotate_from": tilt, "rotate_to": tilt, "enter": "none", "fade_in": 0.4,
              "drift_y": -slide, "motion_ease": True, "motion_start": start, "motion_end": round(start + land, 3)}
    if end is not None:
        common["end"] = end
    shadow = shape("shadowbox", x + 0.004, y + 0.012, round(w * 1.14, 4), round(h * 1.2, 4), **common)
    pic = {"kind": "video" if clip else "image", "asset_id": asset_id, "x": x, "y": y, "width": w, "max_height": h,
           "border": True, "zoom_from": 1.0, "zoom_to": 1.0, **common}
    if not clip:
        pic.update(edge="none", fit="cover")
        if crop:
            pic["crop"] = crop
    return [shadow, pic]


def grain(start=0.0):
    """The faint paper texture (Plan adds it under graphic beats; add it yourself over a paper-coloured block)."""
    return shape("grain", 0.5, 0.5, 1.0, 1.0, start, seed=5, fade_in=0.0, enter="none")


def paper(start, *, end=None, fade_in=0.4):
    """A sheet of paper laid over whatever is beneath (footage), with its grain."""
    kw = {"end": end} if end is not None else {}
    return [shape("block", 0.5, 0.5, 1.2, 1.3, start, color="paper", fade_in=fade_in, enter="none", **kw),
            {**grain(start), "fade_in": fade_in, **kw}]


def label(t, x, y, width, start, highlight="", **kw):
    """IBM Plex Mono capitals: dates, sources, case labels."""
    return text(t, "label", x, y, width, start, highlight=highlight, fade_in=kw.pop("fade_in", 0.35), **kw)


def caption(t, x, y, width, start, highlight="", **kw):
    """Inter, small and grey: a note beside a picture or a diagram."""
    return text(t, "caption", x, y, width, start, highlight=highlight, fade_in=kw.pop("fade_in", 0.35), **kw)


def head(t, x, y, width, start, highlight="", **kw):
    """Space Grotesk, bold: a headline or a diagram title."""
    return text(t, "bold", x, y, width, start, highlight=highlight, fade_in=kw.pop("fade_in", 0.35), **kw)


def serif(t, x, y, width, start, highlight="", **kw):
    """DM Serif Display: a reflective line."""
    return text(t, "statement", x, y, width, start, highlight=highlight, fade_in=kw.pop("fade_in", 0.45), **kw)


def loop(x, y, w, h, start, color="accent", seed=3, dur=0.7):
    """A hand-drawn loop around something, drawn on."""
    return shape("scribble", x, y, w, h, start, color=color, seed=seed, reveal="draw", fade_in=dur, enter="none")


def arrow(a, b, start, color="accent", dur=0.6):
    """A hand-placed straight arrow between two points (frame fractions), drawn on from ``a``."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = (x1 - x0) * 1920, (y1 - y0) * 1080
    length = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx))
    flip = abs(ang) > 90
    if flip:
        ang = ang - 180 if ang > 0 else ang + 180
    return shape("arrow", round((x0 + x1) / 2, 4), round((y0 + y1) / 2, 4), round(length / 1920, 4), 0.05, start,
                 color=color, rotate_from=round(ang, 2), rotate_to=round(ang, 2), flip=flip, reveal="draw",
                 fade_in=dur, enter="none")


def line_card(line, start, *, highlight="", y=0.84, width=0.72, style="statement", x=0.5, end=None):
    """A spoken key line set on a paper strip, so it reads over footage."""
    kw = {"end": end} if end is not None else {}
    return [text(line, style, x, y, width, start, highlight=highlight, card=True, fade_in=0.4, **kw)]


def lines_est(t, style, width):
    """Roughly how many lines ``t`` wraps to in the editorial theme (for spacing what sits around it)."""
    size = {"heading": 1 / 12, "bold": 1 / 15, "statement": 1 / 17}[style] * 1080
    adv = {"heading": 0.56, "bold": 0.58, "statement": 0.47}[style]
    return max(1, math.ceil(len(t) * size * adv / (width * 1920 * 0.97)))


def journey(stops, start, *, current=None, step=0.12):
    """The levels as a path down the right of the frame: (when, what) per level, ``current`` (0-based) marked."""
    out = []
    for i, (when, what) in enumerate(stops):
        on = i == current
        x, y = 0.58 + i * 0.015, 0.13 + i * 0.16
        t = start + i * step
        out += [shape("line", x + 0.17, y + 0.105, 0.3, 0.006, t, color="ink" if on else "mist", fade_in=0.3, enter="none"),
                shape("circle", x, y + 0.03, 0.012, 0.022, t, color="accent" if on else "mist", fade_in=0.3, enter="none"),
                text(when, "label", x + 0.18, y, 0.32, t, align="left", highlight=when if on else "", fade_in=0.3),
                text(what, "caption", x + 0.18, y + 0.055, 0.32, t, align="left", highlight=what if on else "", fade_in=0.3)]
    return out


def marker(x0, y, width, start, *, color="accent", seed=1, dur=0.5):
    """A highlighter stroke from ``x0`` across ``width`` (frame fractions), centred on ``y``, drawn on left to right.
    Put it before the words it marks, so they sit on top of it."""
    return shape("marker", round(x0 + width / 2, 4), y, round(width, 4), 0.045, start, color=color, seed=seed,
                 opacity=0.35, reveal="draw", fade_in=dur, enter="none")


CAPTION_ADVANCE = 1080 / 26 * 0.52 / 1920   # editorial caption: average character width, as a frame fraction


def journey_mark(i, start, stops, seed=2):
    """Mark one stop of ``journey`` later on: the dot turns coral and a highlighter stroke runs under its line,
    which turns coral too."""
    x, y = 0.58 + i * 0.015, 0.13 + i * 0.16
    what = stops[i][1]
    left = x + 0.02 + 0.004
    return [shape("circle", x, y + 0.03, 0.014, 0.026, start, color="accent", fade_in=0.3, enter="none"),
            marker(left - 0.006, y + 0.062, len(what) * CAPTION_ADVANCE + 0.016, start + 0.1, seed=seed),
            text(what, "caption", x + 0.18, y + 0.055, 0.32, start + 0.35, align="left", highlight=what, fade_in=0.3)]


def level_card(start, number, title, kicker, stops, *, highlight=""):
    """A level opener on paper: the level label in coral mono, the title large, and the journey of every level
    down the right side, with this one marked. ``stops``: [(when, what)] for all levels, in order."""
    n = lines_est(title, "heading", 0.46)
    half = n * 0.05
    return ([label(f"Level {number}  ·  {kicker}", 0.3, 0.45 - half - 0.06, 0.5, start + 0.2, highlight=f"Level {number}",
                   align="left"),
             text(title, "heading", 0.3, 0.45, 0.5, start + 0.45, highlight=highlight, align="left", fade_in=0.4),
             shape("line", 0.155, 0.45 + half + 0.05, 0.2, 0.02, start + 0.9, color="accent", reveal="draw", fade_in=0.6,
                   enter="none")]
            + journey(stops, start + 0.3, current=number - 1))


def name_card(start, name, note, *, x=0.5):
    """A living researcher: a name and a mono note on paper, never a photo."""
    return [label(note, x, 0.4, 0.7, start + 0.2),
            text(name, "heading", x, 0.5, 0.86, start + 0.4, fade_in=0.4),
            shape("line", x, 0.6, 0.12, 0.02, start + 0.8, color="accent", reveal="draw", fade_in=0.5, enter="none")]
