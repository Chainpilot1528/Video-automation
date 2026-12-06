"""Building blocks for visual-plan layers: text, shapes, motion helpers.

Every helper returns a plain layer dict (the ``visuals.json`` shape). Times are seconds on the
*scene* clock; ``Plan.add`` turns them into beat-relative times. Positions are frame fractions
unless a helper says pixels, where the frame is 1920x1080 (``fr`` converts).
"""

from __future__ import annotations

import math
from typing import Callable

W, H = 1920, 1080


# --- text -------------------------------------------------------------------------------------

def text(t: str, style: str, x: float, y: float, width: float, start: float, **kw) -> dict:
    return {"kind": "text", "text": t, "text_style": style, "x": x, "y": y, "width": width, "start": start, **kw}


def say(t, x, y, width, start, **kw):
    """A spoken key line: upright serif, mid-size."""
    return text(t, "statement", x, y, width, start, fade_in=kw.pop("fade_in", 0.45), **kw)


def cap(t, x, y, width, start, **kw):
    """A small, dim caption."""
    return text(t, "caption", x, y, width, start, **kw)


def lab(t, x, y, width, start, **kw):
    """Spaced small capitals."""
    return text(t, "label", x, y, width, start, **kw)


def big(t, x, y, width, start, **kw):
    """Large figures and numbers."""
    return text(t, "heading", x, y, width, start, fade_in=kw.pop("fade_in", 0.6), **kw)


def bold(t, x, y, width, start, **kw):
    """A punchy sans-serif line, for text over footage."""
    return text(t, "bold", x, y, width, start, fade_in=kw.pop("fade_in", 0.35), **kw)


def quote(t, highlight, claim_id, start, *, x=0.5, y=0.45, width=0.62):
    """A ledger quotation, revealed word by word as it is read."""
    return text(t, "quote", x, y, width, start, highlight=highlight, reveal="words", claim_id=claim_id, fade_in=0.45)


def lines(items: list[tuple[str, float]], x: float, ys: list[float], width: float, style: str = "say", **kw) -> list[dict]:
    """Several short lines stacked, each appearing at its own time: ``items`` is [(text, start)]."""
    make = {"say": say, "cap": cap, "lab": lab, "bold": bold}[style]
    return [make(t, x, y, width, s, **kw) for (t, s), y in zip(items, ys)]


# --- shapes -----------------------------------------------------------------------------------

def shape(kind: str, x: float, y: float, width: float, max_height: float, start: float = 0.0, **kw) -> dict:
    return {"kind": "shape", "shape": kind, "x": x, "y": y, "width": width, "max_height": max_height, "start": start, **kw}


def stars(seed: int = 11) -> dict:
    """The twinkling star field behind every graphic beat."""
    return shape("stars", 0.5, 0.5, 1.0, 1.0, 0.0, seed=seed, pulse=4.1, fade_in=1.0)


def person(x, y, start, *, height=0.3, **kw):
    """A paper-cutout figure standing with its feet at ``y + height / 2``."""
    return shape("person", x, y, round(height * 0.233, 4), height, start, fade_in=kw.pop("fade_in", 0.8), **kw)


def icon(name, x, y, w, h, start, color="ink", dur=1.2, **kw):
    """A line-art icon that draws itself on."""
    return shape("icon", x, y, w, h, start, icon=name, color=color, reveal="draw", fade_in=dur, enter="none", **kw)


def curve(pts, x, y, w, h, start, dur, color="ink", **kw):
    """A line through ``pts`` ((x, y) in 0-1 of its box, y up), drawing itself on over ``dur``."""
    return shape("curve", x, y, w, h, start, points=[(round(a, 4), round(b, 4)) for a, b in pts], color=color,
                 reveal="draw", fade_in=dur, enter="none", **kw)


def baseline(x, y, w, start, dur=1.0, color="dim"):
    return shape("line", x, y, w, 0.02, start, color=color, reveal="draw", fade_in=dur, enter="none")


def bars(values, x, y, w, h, start, dur, **kw):
    return shape("bars", x, y, w, h, start, values=values, reveal="draw", fade_in=dur, enter="none", **kw)


def footage(asset_id: str, start: float = 0.0, *, x=0.5, y=0.5, width=1.0, height=1.0, push=True, scrim=True) -> list[dict]:
    """A clip filling its box with a slow push, and (by default) a dark band at the bottom for bold text."""
    clip = {"kind": "video", "asset_id": asset_id, "x": x, "y": y, "width": width, "max_height": height, "start": start,
            "fade_in": 0.25, "enter": "none", **({"zoom_from": 1.0, "zoom_to": 1.06} if push else {})}
    band = shape("scrim", x, y + height * 0.28, width, height * 0.44, start, fade_in=0.25, enter="none")
    return [clip, band] if scrim else [clip]


def image(asset_id: str, x, y, width, height, start, **kw) -> dict:
    kw.setdefault("edge", "feather")
    kw.setdefault("fade_in", 1.2)
    return {"kind": "image", "asset_id": asset_id, "x": x, "y": y, "width": width, "max_height": height, "start": start, **kw}


# --- the firelit wall (shadow play) -----------------------------------------------------------

def firewall(start: float = 0.0, *, flicker: bool = True, **kw) -> list[dict]:
    """The cave wall filling the frame, lit from below; two warm lights breathing at odd rates make it flicker.

    ``kw`` (a zoom and its motion window, an end) moves the wall; the flicker is diffuse light and stays put.
    """
    kw.setdefault("enter", "none")
    out = [shape("firewall", 0.5, 0.5, 1.0, 1.0, start, fade_in=kw.pop("fade_in", 0.5), **kw)]   # quick: beats dissolve wall to wall
    if flicker:
        for period, seed, w, h in ((0.43, 3, 1.1, 0.9), (0.71, 47, 0.7, 0.6)):   # firelight from below, a little red
            out.append(shape("glow", 0.5, 0.8, w, h, start, color="accent", pulse=period, seed=seed, fade_in=out[0]["fade_in"],
                             enter="none", **({"end": kw["end"]} if "end" in kw else {})))
    return out


def silhouette_width(figure: str, height: float) -> float:
    """The box width (frame fraction) that fits ``figure`` at ``height``, blur margin included."""
    from ..render.compose import SILHOUETTES
    vw, vh, _ = SILHOUETTES[figure]
    m = max(vw, vh) * 0.048                      # the blur margin silhouette_body adds on every side
    return round(height * (vw + 2 * m) / (vh + 2 * m) * H / W, 4)


def silhouette(figure: str, x: float, y: float, height: float, start: float, *, color: str = "shadow", grow: float = 1.035,
               **kw) -> dict:
    """A soft shadow on the wall, ``height`` a fraction of the frame; it grows slightly over its life, as if its
    subject were edging toward the fire (``grow=1`` keeps it still)."""
    width = silhouette_width(figure, height)
    if grow != 1:
        kw.setdefault("zoom_from", 1.0)
        kw.setdefault("zoom_to", grow)
    return shape("silhouette", x, y, width, height, start, figure=figure, color=color, fade_in=kw.pop("fade_in", 0.9),
                 enter=kw.pop("enter", "none"), **kw)


# --- geometry in pixels -----------------------------------------------------------------------

def fr(px: float, py: float) -> tuple[float, float]:
    """Pixel position on the 1920x1080 frame -> frame fractions."""
    return round(px / W, 4), round(py / H, 4)


def ring_at(px, py, radius_px, start, **kw) -> dict:
    """A circle outline of ``radius_px`` centred on a pixel point."""
    return shape("ring", *fr(px, py), round(2 * radius_px / W, 4), round(2 * radius_px / H, 4), start, **kw)


def dot(px, py, diameter_px, start, color="ink", **kw) -> dict:
    return shape("circle", *fr(px, py), round(diameter_px / W, 4), round(diameter_px / H, 4), start, color=color,
                 fade_in=kw.pop("fade_in", 0.3), enter="none", **kw)


def tilted_line(a, b, start, color="dim", dur=1.2):
    """A straight line between two pixel points, drawn on (a steep one just fades in)."""
    (x0, y0), (x1, y1) = a, b
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    length = math.hypot(x1 - x0, y1 - y0)
    steep = abs(ang) >= 60 and abs(ang) <= 120
    return shape("line", *fr((x0 + x1) / 2, (y0 + y1) / 2), round(length / W, 4), 0.02, start, color=color, fade_in=dur,
                 enter="none", rotate_from=round(ang, 2), rotate_to=round(ang, 2), **({} if steep else {"reveal": "draw"}))


def vline(px, y0, y1, start, color="dim", dur=1.0):
    """A vertical line from pixel y0 down to y1, at pixel x."""
    return curve([(0.5, 1), (0.5, 0)], *fr(px, (y0 + y1) / 2), 0.02, round(abs(y1 - y0) / H, 4), start, dur, color=color)


def ripple(px, py, size_px, start, color="accent", dur=1.8) -> dict:
    """A ring that expands and fades from a pixel point."""
    return shape("ring", *fr(px, py), round(size_px / W, 4), round(size_px / H, 4), start, color=color, fade_in=0.15,
                 fade_out=dur * 0.8, end=round(start + dur, 2), zoom_from=0.25, zoom_to=2.2, motion_start=round(start, 2),
                 motion_end=round(start + dur, 2), motion_ease=True, enter="none")


def spoke(x0, y0, x1, y1, start, color="ink", dur=1.0, bend=0.05):
    """A gently curved line from (x0, y0) to (x1, y1) in frame fractions, drawing from its start end."""
    left = x1 < x0
    xmin, xmax = min(x0, x1), max(x0, x1)
    ymin, ymax = min(y0, y1) - bend, max(y0, y1)
    w, h = max(xmax - xmin, 0.02), max(ymax - ymin, 0.02)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + bend
    pts = []
    for i in range(31):
        u = i / 30
        px = (1 - u) ** 2 * x0 + 2 * (1 - u) * u * cx + u * u * x1
        py = (1 - u) ** 2 * y0 + 2 * (1 - u) * u * cy + u * u * y1
        fx = (px - xmin) / w
        pts.append((1 - fx if left else fx, 1 - (py - ymin) / h))
    return curve(pts, (xmin + xmax) / 2, (ymin + ymax) / 2, w, h, start, dur, color=color, flip=left)


def on_slope(a, b, r, off=0.0) -> Callable[[float], tuple[float, float]]:
    """pos(s): the centre of a thing of radius ``r`` sitting on the slope a->b at fraction s (``off`` px back along it)."""
    (x0, y0), (x1, y1) = a, b
    length = math.hypot(x1 - x0, y1 - y0)
    tx, ty = (x1 - x0) / length, (y1 - y0) / length
    nx, ny = ty, -tx
    if ny > 0:
        nx, ny = -nx, -ny
    return lambda s: (x0 + (x1 - x0) * s + nx * r - tx * off, y0 + (y1 - y0) * s + ny * r - ty * off)


def spin(a, b, r) -> Callable[[float], float]:
    """rot(s): degrees a ball of radius r turns while rolling along the slope a->b by fraction s."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    sign = 1 if b[0] >= a[0] else -1
    return lambda s: sign * s * length / r * 57.2958


# --- motion -----------------------------------------------------------------------------------

def moving(make, keys, pos, rot=None, zoom=None, first_fade=0.6) -> list[dict]:
    """A layer that travels: ``keys`` is [(time, state)] and ``pos(state)`` the centre in pixels.

    One layer per move, each starting where the last ended, so it never flickers. ``rot(state)``
    gives degrees and ``zoom(state)`` a scale. ``make(x, y, **kw)`` builds the layer.
    """
    layers = []
    for i in range(len(keys) - 1):
        (t0, a), (t1, b) = keys[i], keys[i + 1]
        if t1 <= t0:
            continue
        x0, y0 = fr(*pos(a))
        x1, y1 = fr(*pos(b))
        kw = dict(start=round(t0, 2), motion_start=round(t0, 2), motion_end=round(t1, 2), drift_x=round(x1 - x0, 4),
                  drift_y=round(y1 - y0, 4), fade_in=first_fade if not layers else 0.0, fade_out=0.0, enter="none")
        if i < len(keys) - 2:
            kw["end"] = round(t1 + 0.04, 2)
        if rot:
            kw.update(rotate_from=round(rot(a), 2), rotate_to=round(rot(b), 2))
        if zoom:
            kw.update(zoom_from=round(zoom(a), 4), zoom_to=round(zoom(b), 4))
        layers.append(make(x0, y0, **kw))
    return layers


def mover(name: str, w: float, h: float, color: str = "ink") -> Callable[..., dict]:
    """A ``make`` for ``moving``: an icon of the given size."""
    return lambda x, y, **kw: shape("icon", x, y, w, h, icon=name, color=color, **kw)


def mover_shape(kind: str, w: float, h: float, **fixed) -> Callable[..., dict]:
    """A ``make`` for ``moving``: any shape of the given size."""
    return lambda x, y, **kw: shape(kind, x, y, w, h, **fixed, **kw)


def orbit(cx, cy, r, t0, t1, laps=1.0, start_deg=-90.0, steps_per_lap=24, accel=1.0) -> list[tuple[float, float]]:
    """Keys for a point travelling round a circle (pixels): [(time, angle_degrees)]; ``accel`` > 1 speeds up."""
    n = max(int(steps_per_lap * laps), 2)
    keys = []
    for i in range(n + 1):
        u = i / n
        timing = u ** (1 / accel) if accel != 1 else u
        keys.append((round(t0 + (t1 - t0) * timing, 3), start_deg + 360 * laps * u))
    return keys


def on_circle(cx, cy, r) -> Callable[[float], tuple[float, float]]:
    return lambda deg: (cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg)))


# --- curve shapes -----------------------------------------------------------------------------

def rise(n, lo, hi, p=2.2):
    return [(i / (n - 1), lo + (hi - lo) * (i / (n - 1)) ** p) for i in range(n)]


def sigm(n, lo, hi):
    return [(i / (n - 1), lo + (hi - lo) * (3 * (i / (n - 1)) ** 2 - 2 * (i / (n - 1)) ** 3)) for i in range(n)]


def sagging(n, lo, drop):
    return [(i / (n - 1), lo - drop * (i / (n - 1)) ** 1.5) for i in range(n)]


# --- finishing --------------------------------------------------------------------------------

GLOWING_SHAPES = ("icon", "curve", "ring", "arrow", "bars", "line", "circle", "dotgrid")


def add_glow(layers: list[dict]) -> list[dict]:
    """The house look: red highlights and red shapes glow."""
    for la in layers:
        if la["kind"] == "text" and la.get("highlight"):
            la.setdefault("glow", True)
        if la["kind"] == "shape" and la.get("color") == "accent" and la["shape"] in GLOWING_SHAPES:
            la.setdefault("glow", True)
    return layers
