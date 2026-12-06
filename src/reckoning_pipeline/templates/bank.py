"""The template bank: reusable scene designs in the house look.

Each template is a function returning layer dicts. Its first argument ``t`` is the beat's start on
the scene clock; every other time it takes (``*_time``, items' times) is also scene seconds,
usually from ``Plan.at(scene, phrase)``. Positions follow a 1920x1080 frame.

Every template is registered with a name, a category, a one-line summary and an example, so
``pipeline templates list`` can show it and ``pipeline templates preview`` can render it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

from .kit import (baseline, bars, big, bold, cap, curve, dot, firewall, footage, fr, icon, image, lab, lines, mover, mover_shape,
                  moving, on_circle, on_slope, orbit, person, quote, ring_at, ripple, rise, sagging, say, shape, sigm,
                  silhouette, silhouette_width, spin, spoke, text, tilted_line, vline)
from . import editorial as E


@dataclass(frozen=True)
class Template:
    name: str
    title: str
    category: str
    summary: str
    build: Callable[..., list[dict]]
    example: Callable[[], list[dict]]
    duration: float = 9.0
    assets: tuple[str, ...] = ()       # placeholder assets the example needs: "footage", "footage-b", "document"
    theme: str = "descent"             # the project theme it is drawn for ("editorial" for The Desk)


TEMPLATES: dict[str, Template] = {}
CATEGORIES = ("people", "curves", "data", "metaphors", "shadows", "lists", "text", "story", "structure", "descent", "desk", "signal", "vellum")


def template(name: str, title: str, category: str, summary: str, *, duration: float = 9.0, assets: tuple[str, ...] = (),
             theme: str = "descent"):
    """Register a template; the decorated function's ``example`` attribute is set right after."""
    def wrap(fn):
        def attach(example):
            TEMPLATES[name] = Template(name, title, category, summary, fn, example, duration, assets, theme)
            return example
        fn.example = attach
        return fn
    return wrap


# =============================================================================================
# people
# =============================================================================================

@template("two_figures", "Two figures, same start", "people", "Two figures on one line, with labels that appear as spoken.")
def two_figures(t, labels=(), ground_label="day one"):
    out = [baseline(0.5, 0.64, 0.5, t + 0.3), person(0.41, 0.5, t + 0.3), person(0.59, 0.5, t + 0.5),
           lab(ground_label, 0.5, 0.72, 0.4, t + 1.0)]
    out += [lab(txt, 0.5, 0.16 + i * 0.06, 0.7, at) for i, (txt, at) in enumerate(labels)]
    return out


two_figures.example(lambda: two_figures(0, labels=[("similar ambitions", 1.5), ("similar intelligence", 3.0),
                                                   ("the same willingness to work", 4.5)]))


@template("crowd_audience", "Crowd audience", "people", "Two equal figures; one gains a big audience, the other a couple of people.",
          duration=10.0)
def crowd_audience(t, hot_label=("popular playlist", 1.0), crowd_time=2.0, cold_time=5.0, cold_caption=("just as talented", 6.0)):
    return [person(0.28, 0.4, t + 0.2), person(0.72, 0.4, t + 0.4), baseline(0.5, 0.56, 0.8, t + 0.3),
            lab(hot_label[0], 0.28, 0.14, 0.3, hot_label[1]),
            shape("crowd", 0.28, 0.76, 0.34, 0.26, crowd_time, grid=(9, 3), marked=list(range(27)), fade_in=2.5),
            shape("crowd", 0.72, 0.68, 0.07, 0.12, cold_time, grid=(2, 1), marked=[0, 1], fade_in=1.0),
            cap(cold_caption[0], 0.72, 0.16, 0.3, cold_caption[1])]


crowd_audience.example(lambda: crowd_audience(0))


@template("survivor_crowd", "Survivor crowd", "people", "A crowd of outlines; only a few light up: the ones we hear about.")
def survivor_crowd(t, reveal_time, top="the ones who won", bottom=None, survivors=(3, 14, 27, 38, 45)):
    out = [shape("crowd", 0.5, 0.55, 0.5, 0.45, t + 0.2, grid=(10, 5), color="dim", fade_in=1.5),
           shape("crowd", 0.5, 0.55, 0.5, 0.45, reveal_time, grid=(10, 5), marked=list(survivors), only_marked=True, fade_in=0.8),
           cap(top, 0.5, 0.18, 0.4, reveal_time)]
    if bottom:
        out.append(cap(bottom[0], 0.5, 0.9, 0.6, bottom[1]))
    return out


survivor_crowd.example(lambda: survivor_crowd(0, 2.5, bottom=("everyone else, we hear far less from", 5.0)))


@template("head_thoughts", "Head with thoughts", "people", "A head in profile with inner-voice lines drifting inside it; one glows red.",
          duration=10.0)
def head_thoughts(t, thoughts, hot=1, caption=None):
    out = [icon("head", 0.47, 0.5, 0.46, 0.84, t + 0.2, dur=1.6)]
    n = max(len(thoughts), 1)
    for i, (txt, at) in enumerate(thoughts):   # inside the skull: centred about (0.52, 0.42), lines spread down it
        x = 0.52 + ((i * 37) % 5 - 2) * 0.008
        y = 0.27 + 0.3 * i / max(n - 1, 1)
        kw = dict(highlight=txt) if i == hot else {}
        out.append(text(txt, "caption", x, y, 0.2, at, drift_x=0.006 * (1 if i % 2 else -1), drift_y=-0.008, **kw))
    if caption:
        out.append(say(caption[0], 0.5, 0.93, 0.8, caption[1]))
    return out


head_thoughts.example(lambda: head_thoughts(0, [("what will they think?", 1.2), ("not good enough", 2.2), ("just luck", 3.2),
                                                ("start tomorrow", 4.2), ("they're ahead of me", 5.2)],
                                            caption=("From the inside, it feels like logic.", 6.8)))


@template("system_rings", "System rings and arrows", "people", "A figure inside dashed rings; effort arrows hit the outer ring.",
          duration=8.0)
def system_rings(t, line=("Effort operates inside a system.", 4.0, "inside a system."), label="the system"):
    cx, cy = 960, 520
    out = [person(0.5, 0.56, t + 0.2)]
    for i, r in enumerate((150, 260, 370)):
        out.append(ring_at(cx, cy, r, t + 0.5 + i * 0.35, color="dim", dashed=True, fade_in=1.0, enter="none"))
    for k, ang in enumerate((-150, -90, -30, 30, 90, 150)):
        st = t + 0.9 + k * 0.2
        rad = math.radians(ang)
        out.append(shape("arrow", *fr(cx + math.cos(rad) * 210, cy + math.sin(rad) * 210), round(240 / 1920, 4), 0.03, st,
                         color="ink", reveal="draw", fade_in=1.0, enter="none", rotate_from=ang, rotate_to=ang))
        out.append(ripple(cx + math.cos(rad) * 340, cy + math.sin(rad) * 340, 70, st + 1.0, dur=1.2))
    out += [lab(label, 0.5, 0.075, 0.2, t + 1.2), say(line[0], 0.5, 0.92, 0.7, line[1], highlight=line[2])]
    return out


system_rings.example(lambda: system_rings(0))


@template("control_rings", "Control rings", "people", "A figure at the centre of three rings (control, influence, none), with labelled nodes.",
          duration=12.0)
def control_rings(t, nodes, captions):
    """``nodes``: [(name, ring 0-2, angle deg, label (px, py), time)]; ``captions``: [(text, ring, time)]."""
    cx, cy = 960, 540
    rings = [(150, "ink", False), (300, "ink", True), (430, "dim", True)]
    out = [person(0.5, 0.56, t + 0.2)]
    for i, (r, col, dashed) in enumerate(rings):
        out.append(ring_at(cx, cy, r, t + 0.5 + i * 0.5, color=col, dashed=dashed, fade_in=1.0, enter="none"))
    for name, ri, ang, lp, at in nodes:
        a = math.radians(ang)
        nx, ny = cx + math.cos(a) * rings[ri][0], cy + math.sin(a) * rings[ri][0]
        edge = (lp[0] + (150 if lp[0] < cx else -150), lp[1])
        out += [dot(nx, ny, 23, at), tilted_line((nx, ny), edge, at + 0.1, "dim", 0.7), lab(name, *fr(*lp), 0.22, at + 0.1)]
    for name, ri, at in captions:
        hot = ri == 2
        out += [say(name, 0.5, 0.94, 0.7, at, highlight=name if hot else "", end=round(at + 2.2, 2), fade_out=0.3),
                ring_at(cx, cy, rings[ri][0], at, color="accent", dashed=rings[ri][2], fade_in=0.4, fade_out=0.8,
                        end=round(at + 2.2, 2), enter="none")]
    return out


control_rings.example(lambda: control_rings(0, nodes=[("your choices", 0, -150, (330, 330), 1.5), ("your abilities", 0, -30, (1590, 330), 2.3),
                                                      ("your circumstances", 1, 150, (330, 800), 3.1),
                                                      ("the systems around you", 2, 30, (1590, 860), 3.9)],
                                            captions=[("responsible for some", 0, 5.0), ("can influence others", 1, 7.4),
                                                      ("some you cannot control", 2, 9.8)]))


@template("end_card", "End card", "structure", "A figure walks into frame and stops; the channel name and a closing line appear.",
          duration=8.0)
def end_card(t, title="Reckoning Self", line="Field studies in the psychology of being human.", prompt="subscribe for the next study"):
    out = [baseline(0.5, 0.7, 0.6, t + 0.2)]
    out += moving(mover_shape("person", 0.035, 0.15), [(t + 0.3, 0), (t + 3.0, 1)], lambda k: (560 + 360 * k, 675), first_fade=0.5)
    out += [text(title, "title", 0.5, 0.3, 0.8, t + 2.4), cap(line, 0.5, 0.4, 0.7, t + 3.4),
            lab(prompt, 0.5, 0.8, 0.5, t + 4.4, highlight=prompt)]
    return out


end_card.example(lambda: end_card(0))


# =============================================================================================
# curves
# =============================================================================================

def _split(x, y, w, h, start, dur, flat_color="accent"):
    return [baseline(x, y + h / 2 + 0.03, w + 0.06, start), curve(sigm(41, 0.28, 0.92), x, y, w, h, start + 0.2, dur),
            curve(sagging(41, 0.28, 0.1), x, y, w, h, start + 0.2, dur, color=flat_color)]


@template("diverging_paths", "Diverging paths", "curves", "Two lines start together and split: one rises, one sags (red).")
def diverging_paths(t, dur=2.6, start_label="day one", end_label="five years later", top=None, bottom=None):
    out = _split(0.5, 0.45, 0.7, 0.5, t, dur)
    if start_label:
        out.append(lab(start_label, 0.19, 0.76, 0.2, t + 0.2))
    if end_label:
        out.append(lab(end_label, 0.81, 0.76, 0.22, t + 0.2))
    if top:
        out.append(cap(top[0], 0.8, 0.2, 0.32, top[1]))
    if bottom:
        out.append(cap(bottom[0], 0.78, 0.69, 0.36, bottom[1]))
    return out


diverging_paths.example(lambda: diverging_paths(0, top=("everywhere", 2.6), bottom=("still trying to get noticed", 3.6)))


@template("compounding_curve", "Compounding curve", "curves", "An exponential curve draws on, with a big number for where it ends.")
def compounding_curve(t, rate=1.01, periods=365, label="1.01 ^ 365", value_text="37.8×", value_time=None, dur=4.2):
    top = rate ** periods
    pts = [(i / 48, 0.06 + 0.94 * rate ** (i / 48 * periods) / top) for i in range(49)]
    return [baseline(0.5, 0.78, 0.76, t + 0.2), curve(pts, 0.5, 0.48, 0.7, 0.55, t + 0.5, dur), lab(label, 0.2, 0.18, 0.3, t + 0.5),
            big(value_text, 0.78, 0.2, 0.3, value_time if value_time is not None else t + dur)]


compounding_curve.example(lambda: compounding_curve(0))


@template("up_vs_down", "Up vs down curves", "curves", "The same small rate up and down: one curve soars, the red one decays.")
def up_vs_down(t, up_rate=1.01, down_rate=0.99, periods=365, label="0.99 ^ 365", value_text="2.6%", value_time=None, note=None):
    top = up_rate ** periods
    up = [(i / 48, 0.06 + 0.94 * up_rate ** (i / 48 * periods) / top) for i in range(49)]
    dn = [(i / 48, 0.06 + 0.94 * down_rate ** (i / 48 * periods) / top) for i in range(49)]
    out = [baseline(0.5, 0.78, 0.76, t), curve(up, 0.5, 0.48, 0.7, 0.55, t, 0.3),
           curve(dn, 0.5, 0.48, 0.7, 0.55, t + 0.3, 3.2, color="accent"), lab(label, 0.2, 0.18, 0.3, t + 0.3),
           big(value_text, 0.78, 0.66, 0.3, value_time if value_time is not None else t + 3.0, highlight=value_text)]
    if note:
        out.append(cap(note[0], 0.5, 0.9, 0.7, note[1]))
    return out


up_vs_down.example(lambda: up_vs_down(0, note=("an arithmetic illustration, not data about real people", 4.5)))


@template("effort_gap", "Effort vs reward gap", "curves", "Effort climbs steadily while reward (red) stays flat, then jumps late.")
def effort_gap(t, start_label="start", end_label=("meaningful feedback", 2.5)):
    gap = [(i / 40, 0.12 + 0.02 * (i / 40)) for i in range(31)] + [(0.75 + (i / 10) * 0.25, 0.14 + 0.8 * (i / 10) ** 2) for i in range(1, 11)]
    return [baseline(0.5, 0.74, 0.76, t + 0.2), curve(rise(41, 0.12, 0.7, 1.0), 0.5, 0.48, 0.7, 0.5, t + 0.4, 3.0),
            curve(gap, 0.5, 0.48, 0.7, 0.5, t + 0.4, 3.0, color="accent"),
            lab(start_label, 0.17, 0.8, 0.15, t + 0.4), lab(end_label[0], 0.82, 0.8, 0.3, end_label[1]),
            cap("effort", 0.3, 0.32, 0.2, t + 1.6), cap("reward", 0.5, 0.715, 0.2, t + 2.0)]


effort_gap.example(lambda: effort_gap(0))


@template("fork_curves", "Slow start or dead end", "curves", "Two lines identical at first; one finally rises, one never does. Which is yours?")
def fork_curves(t, top=("a slow start", 3.0), bottom=("a genuinely poor strategy", 2.0), question=("Which one is it?", 4.0)):
    flat = [(i / 40, 0.12 + 0.01 * (i / 40)) for i in range(41)]
    slow = flat[:26] + [(0.65 + (i / 15) * 0.35, 0.13 + 0.75 * (i / 15) ** 2) for i in range(1, 16)]
    return [baseline(0.5, 0.74, 0.76, t + 0.2), curve(slow, 0.5, 0.5, 0.7, 0.5, t + 0.4, 3.4),
            curve(flat, 0.5, 0.5, 0.7, 0.5, t + 0.4, 3.4, color="accent"),
            cap(bottom[0], 0.78, 0.6, 0.36, bottom[1]), cap(top[0], 0.78, 0.2, 0.3, top[1]),
            say(question[0], 0.3, 0.25, 0.4, question[1], highlight=question[0].split()[0])]


fork_curves.example(lambda: fork_curves(0))


@template("staircase", "Staircase of good moves", "curves", "Bars rise step by step; the last one is red.")
def staircase(t, steps=8, caption=("each good move gives the next a better chance", 4.0, "a better chance"), dur=5.0):
    return [bars([round(1 + i * 0.9, 2) for i in range(steps)], 0.5, 0.45, 0.5, 0.38, t + 0.3, dur, marked=[steps - 1]),
            say(caption[0], 0.5, 0.82, 0.85, caption[1], highlight=caption[2])]


staircase.example(lambda: staircase(0))


# =============================================================================================
# data
# =============================================================================================

BELL = [round(math.exp(-((i - 10) / 4.2) ** 2), 3) for i in range(21)]
POWER = [round(100 / (i + 1) ** 1.15, 3) for i in range(21)]


@template("bell_curve", "Bell curve bars", "data", "A bell curve of bars, with captions under its tails and middle.")
def bell_curve(t, title="a bell curve", captions=()):
    out = [bars(BELL, 0.5, 0.48, 0.5, 0.45, t + 0.2, 3.0), lab(title, 0.5, 0.16, 0.4, t + 0.2)]
    out += [cap(txt, x, 0.8, 0.32, at) for (txt, at), x in zip(captions, (0.3, 0.5, 0.72))]
    return out


bell_curve.example(lambda: bell_curve(0, captions=[("a few perform poorly", 2.5), ("most sit in the middle", 3.5),
                                                   ("a few perform exceptionally well", 4.5)]))


@template("bell_vs_power", "Bell vs power law", "data", "Effort as a bell curve beside reward as a power law with a red top bar.")
def bell_vs_power(t, left="effort", right="reward", title=None, caption=None):
    out = [bars(BELL, 0.28, 0.5, 0.36, 0.4, t, 0.3), lab(left, 0.28, 0.76, 0.2, t),
           bars(POWER, 0.72, 0.5, 0.36, 0.4, t + 0.3, 3.0, marked=[0]), lab(right, 0.72, 0.76, 0.2, t + 0.3)]
    if title:
        out.append(say(title[0], 0.5, 0.12, 0.4, title[1], highlight=title[2]))
    if caption:
        out.append(cap(caption[0], 0.5, 0.88, 0.8, caption[1]))
    return out


bell_vs_power.example(lambda: bell_vs_power(0, title=("a power law", 2.5, "power law"), caption=("a few take most of the reward", 4.0)))


@template("dot_grid", "X out of 100", "data", "100 dots; a share of them light up red while a counter counts up.")
def dot_grid(t, count=37, total=100, label="out of 100", caption=None, dur=4.0):
    cols = 10
    rows = math.ceil(total / cols)
    out = [shape("dotgrid", 0.37, 0.48, 0.34, 0.62, t + 0.1, grid=(cols, rows), color="dim", fade_in=0.8, enter="none")]
    batches = 8
    for b in range(batches):
        lit = list(range(round(count * b / batches), round(count * (b + 1) / batches)))
        if lit:
            out.append(shape("dotgrid", 0.37, 0.48, 0.34, 0.62, round(t + 0.6 + dur * b / batches, 2), grid=(cols, rows),
                             marked=lit, only_marked=True, color="accent", fade_in=0.3, enter="none"))
    steps = 6
    for k in range(1, steps + 1):
        n = round(count * k / steps)
        a = round(t + 0.6 + dur * (k - 1) / steps, 2)
        kw = {"end": round(t + 0.6 + dur * k / steps, 2), "fade_out": 0.05} if k < steps else {}
        out.append(big(str(n), 0.76, 0.42, 0.2, a, fade_in=0.1, highlight=str(n), **kw))
    out.append(lab(label, 0.76, 0.56, 0.25, t + 0.6))
    if caption:
        out.append(say(caption[0], 0.5, 0.92, 0.8, caption[1]))
    return out


dot_grid.example(lambda: dot_grid(0, caption=("Thirty-seven people in every hundred.", 5.5)))


@template("funnel", "Funnel", "data", "A funnel narrowing from many to one; the last one glows red. Survivorship and selection.",
          duration=10.0)
def funnel(t, stages=(("1,000", 1.0), ("100", 2.6), ("10", 4.2), ("1", 5.8)), final=("the one we hear about", 7.0)):
    top_y, bot_y, cx = 200, 820, 960
    out = [tilted_line((cx - 420, top_y), (cx + 420, top_y), t + 0.2, "ink", 0.8),
           tilted_line((cx - 420, top_y), (cx - 90, bot_y), t + 0.3, "ink", 1.0),
           tilted_line((cx + 420, top_y), (cx + 90, bot_y), t + 0.3, "ink", 1.0)]
    n = len(stages)
    for i, (label, at) in enumerate(stages):
        y = top_y + 60 + (bot_y - top_y - 60) * i / max(n - 1, 1)
        half = 420 - (330 * (y - top_y) / (bot_y - top_y)) - 30
        last = i == n - 1
        if not last:
            out.append(tilted_line((cx - half, y), (cx + half, y), at - 0.3, "dim", 0.5))
            out.append(shape("stars", *fr(cx, y - 32), round(2 * half / 1920, 4), round(48 / 1080, 4), at, seed=31 + i,
                             fade_in=0.5, enter="none"))
        else:
            out += [dot(cx, y - 20, 30, at, color="accent"), ripple(cx, y - 20, 90, at + 0.2)]
        out.append(text(label, "heading" if last else "statement", *fr(cx + half + 150, y - 10), 0.14, at, fade_in=0.4,
                        **({"highlight": label} if last else {})))
    out.append(say(final[0], 0.5, 0.94, 0.7, final[1]))
    return out


funnel.example(lambda: funnel(0))


@template("big_number", "Big number counter", "data", "One large figure counting up, with a label under it.", duration=7.0)
def big_number(t, value=1000, label="rejections before the first yes", suffix="+", dur=3.0, steps=8, caption=None):
    out = []
    for k in range(1, steps + 1):
        n = round(value * (k / steps) ** 2)
        a = round(t + 0.4 + dur * (k - 1) / steps, 2)
        shown = f"{n:,}{suffix if k == steps else ''}"
        kw = {"end": round(t + 0.4 + dur * k / steps, 2), "fade_out": 0.05} if k < steps else {"highlight": shown}
        out.append(text(shown, "title", 0.5, 0.44, 0.6, a, fade_in=0.08, **kw))
    out.append(lab(label, 0.5, 0.58, 0.6, t + 0.6))
    if caption:
        out.append(cap(caption[0], 0.5, 0.88, 0.7, caption[1]))
    return out


big_number.example(lambda: big_number(0))


@template("scatter", "Scatter plot", "data", "Dots for two measures against each other; one stands out in red.")
def scatter(t, points=None, highlight=None, x_label="talent", y_label="outcome", caption=None):
    pts = points or [(0.1 + (i * 0.37) % 0.8, 0.12 + ((i * 0.53) % 0.6) * (0.3 + 0.7 * ((i * 0.37) % 0.8))) for i in range(26)]
    hi = highlight if highlight is not None else (0.55, 0.92)
    x0, y0, w, h = 520, 830, 880, 600
    out = [tilted_line((x0, y0), (x0 + w, y0), t + 0.2, "ink", 0.8), vline(x0, y0 - h, y0, t + 0.2, "ink"),
           lab(x_label, *fr(x0 + w / 2, y0 + 55), 0.3, t + 0.6), lab(y_label, *fr(x0 - 90, y0 - h / 2), 0.15, t + 0.6)]
    for i, (px, py) in enumerate(pts):
        out.append(dot(x0 + px * w, y0 - py * h, 16, round(t + 1.0 + i * 0.08, 2)))
    out += [dot(x0 + hi[0] * w, y0 - hi[1] * h, 26, t + 3.4, color="accent"), ripple(x0 + hi[0] * w, y0 - hi[1] * h, 80, t + 3.5)]
    if caption:
        out.append(say(caption[0], 0.5, 0.1, 0.8, caption[1]))
    return out


scatter.example(lambda: scatter(0, caption=("Talent and outcome are only loosely linked.", 4.5)))


@template("dials", "Dials", "data", "A row of gauges whose needles swing to different levels; a red one keeps jittering.",
          duration=12.0)
def dials(t, end, items, title="five forces"):
    """``items``: [(name, value 0-1, time, hot)]."""
    n = len(items)
    xs = [960 + (i - (n - 1) / 2) * 355 for i in range(n)]
    dy = 540
    out = [lab(title, 0.5, 0.14, 0.4, t + 0.2)]
    for i, (name, value, at, hot) in enumerate(items):
        ti = at - 0.3
        col = "accent" if hot else "ink"
        target = -90 + 180 * value
        keys = [(ti + 0.4, -90), (ti + 1.2, target + 9), (ti + 1.6, target - 3), (ti + 2.0, target)]
        k = 0
        while hot and keys[-1][0] + 0.4 < end - 0.3:
            keys.append((keys[-1][0] + 0.4, target + (math.sin(k * 12.9898) * 43758.5453 % 1 - 0.5) * 46))
            k += 1
        if hot:
            keys.append((min(keys[-1][0] + 0.4, end - 0.2), target))
        out += [shape("icon", *fr(xs[i], dy), 0.12, 0.2133, ti, icon="dial", color=col, reveal="draw", fade_in=0.8, enter="none")]
        out += moving(mover("needle", 0.12, 0.2133, col), keys, lambda a, x=xs[i]: (x, dy), rot=lambda a: a)
        out += [lab(name, xs[i] / 1920, (dy + 150) / 1080, 0.18, ti + 0.6, **({"highlight": name} if hot else {}))]
    return out


dials.example(lambda: dials(0, 12.0, [("starting conditions", 0.78, 1.0, False), ("rewarded behaviours", 0.3, 2.2, False),
                                       ("concentrated markets", 0.88, 3.4, False), ("compounding advantages", 0.62, 4.6, False),
                                       ("random events", 0.5, 5.8, True)]))


# =============================================================================================
# metaphors
# =============================================================================================

@template("snowball", "Snowball", "metaphors", "A small ball rolls down a slope, grows and spins, then turns red with a ripple.",
          duration=12.0)
def snowball(t, end, roll_end=None, title=("cumulative advantage", "advantage"), sub=None, name=None, credit=None):
    a, b = (250, 330), (1650, 690)
    r0, r1 = 24, 88
    t0 = t + 1.0
    t1 = roll_end if roll_end is not None else end - 2.2
    ball = lambda k: on_slope(a, b, r0 + (r1 - r0) * k)(0.06 + 0.88 * k)
    roll = lambda k: spin(a, b, 50)(0.88 * k)
    out = [tilted_line(a, b, t + 0.2, "dim", 1.5),
           *moving(mover("boulder", 0.1, 0.1778), [(t0, 0), (t1, 1)], ball, rot=roll, zoom=lambda k: (r0 + (r1 - r0) * k) / r1),
           shape("icon", *fr(*ball(1)), 0.1, 0.1778, t1 - 0.3, icon="boulder", color="accent", fade_in=1.4, enter="none",
                 rotate_from=round(roll(1) % 360, 2), rotate_to=round(roll(1) % 360, 2)),
           ripple(*ball(1), 190, t1), say(title[0], 0.5, 0.1, 0.7, t + 0.2, highlight=title[1])]
    if sub:
        out.append(cap(sub[0], 0.5, 0.18, 0.7, sub[1]))
    if name:
        out.append(say(name[0], 0.5, 0.84, 0.6, name[1], highlight=name[2]))
    if credit:
        out.append(cap(credit[0], 0.5, 0.92, 0.8, credit[1]))
    return out


snowball.example(lambda: snowball(0, 12.0, sub=("an early advantage makes the next one easier", 2.0),
                                  name=("The Matthew effect", 6.0, "Matthew effect")))


@template("luck_scales", "Luck scales", "metaphors", "A balance tips one way, then the other, then settles level with a ripple.",
          duration=12.0)
def luck_scales(t, end, tips, left="entirely earned", right="entirely chance",
                headlines=("all effort…", "…or all luck?", "Both are convenient. Neither is useful."),
                closing=("the truth sits in the middle", "in the middle")):
    """``tips``: (time it tips left, time it tips right, time it settles)."""
    pv, half = (960, 430), 400
    a0 = max(tips[0] - 0.3, t + 1.5)
    a1 = a0 + 1.3
    b0 = max(tips[1] - 0.3, a1 + 0.4)
    b1 = b0 + 2.0
    c0 = max(tips[2], b1 + 0.3)
    c1 = min(c0 + 1.8, end - 0.4)
    keys = [(t + 0.2, 0), (a0, 0), (a1, -11), (b0, -11), (b1, 11), (c0, 11), (c1, 0)]
    lend = lambda a: (pv[0] - half * math.cos(math.radians(a)), pv[1] - half * math.sin(math.radians(a)))
    rend = lambda a: (pv[0] + half * math.cos(math.radians(a)), pv[1] + half * math.sin(math.radians(a)))
    below = lambda f, dy: (lambda a: (f(a)[0], f(a)[1] + dy))
    return [vline(pv[0], pv[1], pv[1] + 330, t + 0.2),
            tilted_line((pv[0] - 130, pv[1] + 330), (pv[0] + 130, pv[1] + 330), t + 0.4, "dim", 0.8),
            *moving(mover_shape("line", round(2 * half / 1920, 4), 0.02, color="ink"), keys, lambda a: pv, rot=lambda a: a),
            *moving(mover("pan", 0.104, 0.185), keys, below(lend, 100)),
            *moving(mover("pan", 0.104, 0.185), keys, below(rend, 100)),
            *moving(mover_shape("person", 0.035, 0.13), keys, below(lend, 70)),
            *moving(mover("die", 0.05, 0.089, "accent"), keys, below(rend, 103)),
            dot(*pv, 23, t + 0.3, fade_in=0.6),
            lab(left, 0.295, 0.82, 0.3, a0 + 0.3), lab(right, 0.705, 0.82, 0.3, b0 + 0.3, highlight=right),
            say(headlines[0], 0.5, 0.1, 0.7, a0, end=round(b0 + 0.3, 2), fade_out=0.4),
            say(headlines[1], 0.5, 0.1, 0.7, b0, end=round(c0 + 0.1, 2), fade_out=0.4),
            say(headlines[2], 0.5, 0.1, 0.9, c0), ripple(*pv, 220, c1),
            say(closing[0], 0.5, 0.92, 0.7, c1 - 0.2, highlight=closing[1])]


luck_scales.example(lambda: luck_scales(0, 12.0, (1.6, 4.0, 6.6)))


BOMBER_HITS = [(8, 50), (92, 49), (14, 47), (84, 48), (30, 93), (70, 93), (50, 64), (53, 76), (47, 40), (40, 58), (62, 56), (20, 52), (80, 51)]


def _hits(center, scale, start, gap, fade=0.25):
    return [dot(center[0] + (gx - 50) * scale, center[1] + (gy - 50) * scale, 26, round(start + i * gap, 2), color="accent",
                fade_in=fade) for i, (gx, gy) in enumerate(BOMBER_HITS)]


@template("bomber_hits", "Survivorship bomber", "metaphors", "A bomber draws itself; red hits appear where returning planes were struck.",
          duration=8.0)
def bomber_hits(t, title=("survivorship bias", 0.6, "bias"), caption="the planes that came back"):
    c = (960, 560)
    return [shape("icon", *fr(*c), 0.27, 0.48, t + 0.2, icon="bomber", color="ink", reveal="draw", fade_in=2.0, enter="none"),
            *_hits(c, 5.18, t + 2.0, 0.26), say(title[0], 0.5, 0.09, 0.7, title[1], highlight=title[2]),
            cap(caption, 0.5, 0.94, 0.5, t + 2.0)]


bomber_hits.example(lambda: bomber_hits(0))


@template("bomber_unseen", "Bomber: the missing planes", "metaphors", "The hit bomber beside a statement; dashed red rings mark where the lost planes were hit.",
          duration=8.0)
def bomber_unseen(t, statement=("Looking only at winners makes the strategy look more reliable than it was.", "more reliable than it was."),
                  caption="no holes here: those planes never came back"):
    c, s = (520, 560), 3.84
    out = [shape("icon", *fr(*c), 0.2, 0.3556, t, icon="bomber", color="ink", fade_in=0.4, enter="none"), *_hits(c, s, t, 0.0, fade=0.4)]
    for i, (gx, gy) in enumerate([(22, 49), (78, 49), (50, 18)]):
        out.append(shape("ring", *fr(c[0] + (gx - 50) * s, c[1] + (gy - 50) * s), 0.085, 0.1511, round(t + 1.0 + i * 0.4, 2),
                         color="accent", dashed=True, fade_in=0.9, enter="none"))
    out += [say(statement[0], 0.72, 0.42, 0.42, t + 0.2, highlight=statement[1]), cap(caption, 0.27, 0.9, 0.5, t + 2.4)]
    return out


bomber_unseen.example(lambda: bomber_unseen(0))


@template("sisyphus", "Sisyphus boulder", "metaphors", "A figure pushes a boulder up a slope; it rolls back; he tries again.",
          duration=9.0)
def sisyphus(t, end, title=("Persistence is not automatically virtuous.", "not automatically virtuous."), caption=None):
    a, b, rb = (380, 900), (1380, 330), 71
    d = end - t
    u = lambda f: round(t + d * f, 2)
    kb = [(u(.04), .08), (u(.36), .9), (u(.5), .08), (u(.52), .08), (u(.74), .55), (u(.86), .08)]
    kp = [(u(.04), .08), (u(.36), .9), (u(.40), .9), (u(.52), .08), (u(.74), .55), (u(.86), .55)]
    out = [tilted_line(a, b, t + 0.2, "dim", 1.2),
           *moving(mover("pusher", 0.07, 0.15), kp, on_slope(a, b, 85, off=175)),
           *moving(mover("boulder", 0.08, 0.1426), kb, on_slope(a, b, rb), rot=spin(a, b, rb)),
           say(title[0], 0.5, 0.1, 0.85, t + 0.2, highlight=title[1])]
    if caption:
        out.append(cap(caption[0], 0.5, 0.94, 0.8, caption[1]))
    return out


sisyphus.example(lambda: sisyphus(0, 9.0, caption=("continuing what isn't working can be a very expensive mistake", 3.0)))


@template("new_route", "New route, ramp and flag", "metaphors", "A gentler red ramp draws on; figure and boulder climb it to a flag.",
          duration=11.0)
def new_route(t, end, lead="the useful skill: separate the goal from the current method", line=None, quote_=None):
    """``line``: (text, time, highlight) in the statement style, or ``quote_``: (text, highlight, claim_id, time)."""
    a, b = (420, 960), (1560, 520)
    c0, c1 = t + 2.8, min(t + 9.0, end - 2.2)
    out = [curve([(0, 0), (1, 1)], *fr((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), round((b[0] - a[0]) / 1920, 4),
                 round((a[1] - b[1]) / 1080, 4), t + 1.6, 2.0, color="accent"),
           *moving(mover("pusher", 0.07, 0.15), [(c0, .06), (c1, .9)], on_slope(a, b, 85, off=175)),
           *moving(mover("boulder", 0.08, 0.1426), [(c0, .06), (c1, .9)], on_slope(a, b, 71), rot=spin(a, b, 71)),
           shape("icon", *fr(b[0] + 40, b[1] - 80), 0.05, 0.0889, c1 - 0.4, icon="flag", color="accent", reveal="draw", fade_in=1.0,
                 enter="none"),
           ripple(b[0] + 40, b[1] - 40, 160, c1 + 0.2), cap(lead, 0.5, 0.06, 0.85, t + 0.2)]
    if quote_:
        out.append(text(quote_[0], "quote", 0.5, 0.2, 0.8, quote_[3], highlight=quote_[1], reveal="words", claim_id=quote_[2],
                        fade_in=0.45))
    elif line:
        out.append(say(line[0], 0.5, 0.2, 0.8, line[1], highlight=line[2]))
    return out


new_route.example(lambda: new_route(0, 11.0, line=("Keep the goal. Change the method.", 1.0, "Change the method.")))


@template("four_gates", "Gates with a spark", "metaphors", "A red spark (talent) waits at each gate until it opens, then reaches the reward.",
          duration=11.0)
def four_gates(t, end, gates, title="The market doesn't reward talent alone.", start_label="talent", end_label="reward",
               closing=("It rewards talent combined with all four.", "all four.")):
    """``gates``: [(name, time it opens)], 2-5 of them."""
    n = len(gates)
    gx = [480 + (960 / max(n - 1, 1)) * i for i in range(n)] if n > 1 else [960]
    gy, sx0, sx1 = 585, 190, 1740
    keys, cur = [(t + 0.6, (sx0, 1.0))], t + 0.6
    for (name, at), x in zip(gates, gx):
        arrive = max(cur + 0.15, at - 0.4)
        hold = max(at + 0.1, arrive + 0.1)
        keys.append((arrive, (x - 115, 1.0)))
        if hold > arrive + 0.4:
            keys += [(arrive + 0.15, (x - 115, 1.35)), (arrive + 0.3, (x - 115, 1.0))]
        keys.append((hold, (x - 115, 1.0)))
        cur = hold + 0.35
        keys.append((cur, (x + 115, 1.0)))
    cur = min(cur + 0.9, end - 0.8)
    keys.append((cur, (sx1, 1.0)))
    pos = lambda st: (st[0], gy)
    out = [say(title, 0.5, 0.1, 0.85, t + 0.2), tilted_line((140, gy), (1780, gy), t + 0.2, "dim", 1.2),
           lab(start_label, 0.1, 0.47, 0.12, t + 0.4, highlight=start_label)]
    for i, ((name, at), x) in enumerate(zip(gates, gx)):
        out += [shape("icon", *fr(x, gy - 7), 0.09, 0.17, t + 0.3 + i * 0.2, icon="gate", color="ink", reveal="draw", fade_in=0.8,
                      enter="none")]
        for side in (-1, 1):
            out.append(shape("block", *fr(x + side * 27, gy + 8), 0.026, 0.1157, t + 0.3 + i * 0.2, color="stone", fade_in=0.8,
                             enter="none", drift_x=round(side * 58 / 1920, 4), motion_start=round(at, 2),
                             motion_end=round(at + 0.7, 2), motion_ease=True))
        out.append(lab(name, x / 1920, 0.33, 0.16, at - 0.6))
    for delay, w, h in ((0.11, 0.02, 0.0356), (0.22, 0.014, 0.0249), (0.33, 0.009, 0.016)):
        out += moving(mover_shape("circle", w, h, color="accent", glow=True), [(k + delay, st) for k, st in keys], pos, first_fade=0.3)
    out += moving(mover_shape("circle", 0.028, 0.0498, color="accent", glow=True), keys, pos, zoom=lambda st: st[1], first_fade=0.3)
    out += [ripple(sx1, gy, 150, cur, dur=0.8), lab(end_label, sx1 / 1920, 0.7, 0.12, cur),
            say(closing[0], 0.5, 0.88, 0.85, cur - 0.2, highlight=closing[1])]
    return out


four_gates.example(lambda: four_gates(0, 11.0, [("discovery", 2.4), ("demand", 3.6), ("timing", 4.8), ("distribution", 6.0)]))


@template("progress_door", "Progress bars and door", "metaphors", "Progress bars fill past an 'enough' line; the result's door stays shut with a red ?",
          duration=11.0)
def progress_door(t, rows, title=("Do enough, and the result appears?", "appears?"), door_label="the result appears"):
    """``rows``: up to three [(label, time)]."""
    left, width = 630, 780
    enough = left + 624
    out = [say(title[0], 0.5, 0.1, 0.85, t + 0.2, highlight=title[1]), vline(enough, 270, 760, t + 0.6),
           lab("enough", enough / 1920, 0.2, 0.12, t + 0.6)]
    fill_end = t
    for i, (label, at) in enumerate(rows):
        y = 375 + i * 150
        st = at - 0.2
        dur = 3.0 - i * 0.4
        fill_end = max(fill_end, st + 0.4 + dur)
        out += [say(label, 0.213, y / 1080, 0.28, st, align="left"),
                shape("frame", *fr(left + width / 2, y), width / 1920, 44 / 1080, st, color="ink", fade_in=0.4, enter="none"),
                shape("block", *fr(left + 316, y), 616 / 1920, 34 / 1080, st + 0.4, color="ink", reveal="draw", fade_in=dur, enter="none"),
                shape("block", *fr(enough + 78, y), 150 / 1920, 34 / 1080, st + 0.4 + dur, color="dim", reveal="draw", fade_in=1.6,
                      enter="none")]
        marks = [(0.0, 3), (0.3, 18), (0.6, 47), (0.85, 96), (1.0, 150)]
        for k, (f, n) in enumerate(marks):
            a = st + 0.4 + dur * f
            b = (st + 0.4 + dur * marks[k + 1][0]) if k + 1 < len(marks) else None
            out.append(say(str(n), 1530 / 1920, y / 1080, 0.07, a, fade_in=0.15, fade_out=0.1, **({"end": round(b, 2)} if b else {})))
    door = fill_end - 0.8
    shake = [(door + 1.0 + k * 0.1, dx) for k, dx in enumerate([0, 7, -7, 6, -6, 4, -4, 0])]
    out += moving(mover("doorclosed", 0.08, 0.2315), [(door, 0)] + shake, lambda dx: (1700 + dx, 560))
    out += [lab(door_label, 1700 / 1920, 0.74, 0.22, door + 0.4), text("?", "heading", 1700 / 1920, 0.52, 0.06, door + 1.0, highlight="?",
                                                                         fade_in=0.4), ripple(1700, 560, 220, door + 1.0)]
    return out


progress_door.example(lambda: progress_door(0, [("publish enough posts", 1.2), ("apply for enough jobs", 2.4), ("build enough products", 3.6)]))


@template("whole_story_ring", "Whole-story ring", "metaphors", "Small icons shrink to the top while a dashed circle draws around 'the whole story'.",
          duration=7.0)
def whole_story_ring(t, icons=("worker", "clock", "network", "die"), ring_time=None, inner=("the whole story", "whole story"),
                     line=("Sometimes those explanations are right.", None), punch=("But not the whole story.", "whole story.")):
    rt = ring_time if ring_time is not None else t + 1.5
    out = [icon(ic, [0.34, 0.45, 0.55, 0.66][i % 4], 0.14, 0.06, 0.12, t, color="dim", dur=0.3) for i, ic in enumerate(icons[:4])]
    out += [shape("ring", 0.5, 0.5, 0.28, 0.5, rt, color="ink", dashed=True, fade_in=2.0),
            say(inner[0], 0.5, 0.47, 0.2, rt + 0.3, highlight=inner[1]),
            say(line[0], 0.5, 0.84, 0.8, line[1] if line[1] is not None else t + 0.2),
            say(punch[0], 0.5, 0.92, 0.7, rt, highlight=punch[1])]
    return out


whole_story_ring.example(lambda: whole_story_ring(0))


@template("cycle_loop", "Cycle loop", "metaphors", "Steps on a ring; a red spark circles them, faster each lap. Feedback loops, habits, spirals.",
          duration=10.0)
def cycle_loop(t, end, steps=("effort", "feedback", "audience", "better work"), laps=3.0, caption=None):
    cx, cy, r = 960, 520, 260
    n = len(steps)
    out = [ring_at(cx, cy, r, t + 0.2, color="dim", fade_in=1.0, enter="none")]
    for i, name in enumerate(steps):
        ang = -90 + 360 * i / n
        px, py = on_circle(cx, cy, r)(ang)
        at = t + 0.5 + i * 0.4
        out.append(dot(px, py, 34, at, color="ink"))
        lx, ly = on_circle(cx, cy, r + 110)(ang)
        out.append(lab(name, *fr(lx, ly), 0.2, at + 0.1))
        mid = ang + 180 / n
        mx, my = on_circle(cx, cy, r)(mid)
        out.append(shape("arrow", *fr(mx, my), 0.03, 0.03, at + 0.3, color="dim", rotate_from=round(mid + 90, 1),
                         rotate_to=round(mid + 90, 1), fade_in=0.5, enter="none"))
    spark_end = (end - 1.0) if caption is None else min(end - 1.0, caption[1])
    keys = orbit(cx, cy, r, t + 2.4, spark_end, laps=laps, accel=1.8)
    out += moving(mover_shape("circle", 0.016, 0.0284, color="accent", glow=True), keys, on_circle(cx, cy, r), first_fade=0.3)
    if caption:
        out.append(say(caption[0], 0.5, 0.93, 0.8, caption[1]))
    return out


cycle_loop.example(lambda: cycle_loop(0, 10.0, caption=("Each lap is faster than the last.", 8.0)))


# --- Plato's cave -----------------------------------------------------------------------------

def _shadows(t, end, x0, x1, y, height=0.26, every=2.6, travel=4.2):
    """Stone silhouettes gliding across a lit wall from pixel x0 to x1, one every ``every`` seconds until ``end``."""
    out, k, at = [], 0, t
    while at < end - 1.0:
        h = height * (1.0 if k % 2 == 0 else 0.86)
        sx, ex = (x0, x1) if k % 3 != 1 else (x1, x0)
        out.append(shape("person", *fr(sx, y + (height - h) * 540), round(h * 0.233, 4), h, round(at, 2), color="stone",
                         end=round(at + travel, 2), fade_in=0.9, fade_out=0.9, drift_x=round((ex - sx) / 1920, 4), enter="none"))
        k, at = k + 1, at + every
    return out


def _lit_wall(px, py, w_px, h_px, start, pulse=0.0, seed=0):
    """A patch of wall lit by firelight: three soft light layers stacked, so stone shadows read dark against it."""
    return [shape("glow", *fr(px, py), round(w_px / 1920, 4), round(h_px / 1080, 4), round(start + 0.3 * k, 2), color="ink",
                  pulse=pulse if k == 0 else 0.0, seed=seed, fade_in=1.6, enter="none") for k in range(3)]


def _fire(px, py, size_px, start):
    """A flickering fire: the flame icon over two warm glows breathing at different rates."""
    return [shape("glow", *fr(px, py - size_px * 0.2), round(size_px * 3.2 / 1920, 4), round(size_px * 2.6 / 1080, 4), start,
                  color="accent", pulse=0.53, seed=40, fade_in=1.2, enter="none"),
            shape("glow", *fr(px, py), round(size_px * 1.6 / 1920, 4), round(size_px * 1.6 / 1080, 4), start + 0.2,
                  color="accent", pulse=0.37, seed=170, fade_in=1.0, enter="none"),
            icon("flame", *fr(px, py), round(size_px / 1920, 4), round(size_px / 1080, 4), start, color="accent", dur=1.0,
                 pulse=0.45, seed=90)]


def _prisoners(xs, ground_px, size_px, start, color="ink", flip=False):
    """Seated prisoners in a row on the ground line, chained at the neck, facing right (or left with ``flip``)."""
    cy = ground_px - size_px * 0.42
    return [icon("prisoner", *fr(x, cy), round(size_px / 1920, 4), round(size_px / 1080, 4), round(start + i * 0.25, 2),
                 color=color, flip=flip) for i, x in enumerate(xs)]


@template("cave_wall", "Plato's cave", "metaphors", "The cave in section: a fire, chained prisoners, shadows gliding across the lit wall.",
          duration=11.0)
def cave_wall(t, end, fire_label=("the fire", 2.0), prisoners_label=("the prisoners", 3.0), wall_label=("the wall", 4.0), line=None):
    """``*_label``: (text, time) or None; ``line``: (text, time, highlight), set above the cave."""
    arch = [(i / 40, math.sin(math.pi * i / 40) ** 0.55) for i in range(41)]
    out = [curve(arch, 0.5, 0.5, 0.92, 0.68, t + 0.1, 1.6, color="dim"), baseline(0.5, 0.835, 0.9, t + 0.1),
           *_lit_wall(1390, 610, 1100, 900, t + 0.8, pulse=0.9, seed=300),
           *_shadows(t + 1.6, end, 1270, 1510, 620, height=0.22),
           *_fire(380, 800, 170, t + 0.6),
           *_prisoners((800, 950, 1100), 900, 210, t + 1.0)]
    for label, (lx, ly) in ((fire_label, (380, 965)), (prisoners_label, (950, 965)), (wall_label, (1390, 390))):
        if label:
            out.append(lab(label[0], *fr(lx, ly), 0.2, label[1]))
    if line:
        out.append(say(line[0], 0.5, 0.07, 0.85, line[1], highlight=line[2]))
    return out


cave_wall.example(lambda: cave_wall(0, 11.0, line=("They mistake the shadows for reality.", 6.0, "shadows")))


@template("feed_wall", "Feed as the cave wall", "metaphors", "A phone glows like a fire; posts scroll up its screen and one turns red.",
          duration=11.0)
def feed_wall(t, end, hot=3, step=1.4, title=None, notes=(), caption=None):
    """``title``/``caption``: (text, time, highlight); ``notes``: [(text, time)], set either side of the phone."""
    slots = {k: 750 - 230 * k for k in (0, 1, 2, 3)}
    scroll = lambda j: round(t + 0.6 + j * step, 2)
    out = [shape("glow", 0.5, 0.48, 0.75, 1.2, t, color="stone", pulse=2.4, seed=12, fade_in=1.5, enter="none"),
           shape("glow", 0.5, 0.48, 0.6, 1.0, t + 0.3, color="stone", fade_in=1.5, enter="none"),
           icon("phone", 0.5, 0.48, 0.4479, 0.7963, t + 0.1, dur=1.2)]
    i = 0
    while scroll(i) < end - 0.8:
        keys = [(scroll(i) + 0.3, 0)]                                # fades in once the slot is clear
        for k in (1, 2):
            keys += [(scroll(i + k), k - 1), (scroll(i + k) + 0.5, k)]
        keys += [(scroll(i + 3), 2), (scroll(i + 3) + 0.5, 3)]       # leaves a full slot ahead of the next, fading
        layers = moving(mover("post", 0.2292, 0.4074, "accent" if i == hot else "ink"), keys, lambda s: (960, slots[s]),
                        first_fade=0.4)
        layers[-1].update(end=round(scroll(i + 3) + 0.2, 2), fade_out=0.2)
        kept = [la for la in layers if la["start"] < end]   # a post still on screen at the end just stays where it is
        if len(kept) < len(layers):
            kept[-1].pop("end", None)
        out += kept
        i += 1
    for k, (txt, at) in enumerate(notes):
        out.append(lab(txt, 0.19 if k % 2 == 0 else 0.81, 0.36 + 0.1 * (k // 2), 0.26, at))
    if title:
        out.append(say(title[0], 0.5, 0.06, 0.85, title[1], highlight=title[2]))
    if caption:
        out.append(say(caption[0], 0.5, 0.94, 0.85, caption[1], highlight=caption[2]))
    return out


feed_wall.example(lambda: feed_wall(0, 11.0, notes=[("ranked", 2.0), ("recommended", 3.0), ("selected", 4.0)],
                                    caption=("A selection, not a window.", 7.0, "selection,")))


@template("liked_shadow", "A shadow gathering likes", "metaphors", "One shadow on the lit wall gathers hearts as a like counter climbs.",
          duration=10.0)
def liked_shadow(t, count=48000, label="likes", line=("Popularity is not proof.", 6.5, "not proof."), dur=4.0, hearts=12):
    out = [*_lit_wall(660, 500, 1000, 1500, t + 0.1, pulse=1.1, seed=55),
           shape("person", *fr(660, 500), round(0.46 * 0.233, 4), 0.46, t + 0.5, color="stone", fade_in=1.2, enter="none")]
    for k in range(hearts):
        at = round(t + 1.0 + dur * (k / hearts) ** 0.7, 2)
        hx, hy = 660 + ((k * 137) % 360 - 180), 330 + ((k * 89) % 300)
        size = 90 + (k * 23) % 50
        out.append(shape("icon", *fr(hx, hy), round(size / 1920, 4), round(size / 1080, 4), at, icon="heart", color="accent",
                         end=round(at + 1.8, 2), fade_in=0.25, fade_out=0.9, drift_y=-0.07, enter="none"))
    steps = 9
    for k in range(1, steps + 1):
        n = round(count * (k / steps) ** 2)
        a = round(t + 1.0 + dur * (k - 1) / steps, 2)
        shown = f"{n:,}"
        kw = {"end": round(t + 1.0 + dur * k / steps, 2), "fade_out": 0.05} if k < steps else {"highlight": shown}
        out.append(text(shown, "title", 0.71, 0.42, 0.4, a, fade_in=0.08, **kw))
    out.append(lab(label, 0.71, 0.54, 0.3, t + 1.2))
    if line:
        out.append(say(line[0], 0.5, 0.9, 0.8, line[1], highlight=line[2]))
    return out


liked_shadow.example(lambda: liked_shadow(0))


def _cave_mouth(t, light_time, light_dur):
    """The cave in section opening on the right: back wall with a shadow, prisoners facing it, a fire, daylight beyond the mouth."""
    # the roof runs from the back wall to the mouth's lip, then up the outer rock face and off the top of the frame
    roof = [(0, 0.7), (0.3, 0.7), (0.5, 0.68), (0.62, 0.62), (0.72, 0.48), (0.78, 0.33), (0.81, 0.23), (0.83, 0.38),
            (0.85, 0.68), (0.87, 1.0)]
    light = [shape("glow", *fr(1680, 560), 0.55, 1.1, light_time + 0.4 * k, color="ink", fade_in=light_dur, zoom_from=0.45,
                   zoom_to=1.0, motion_start=round(light_time, 2), motion_end=round(light_time + light_dur, 2), motion_ease=True,
                   enter="none") for k in range(2)]
    return [baseline(0.5, 0.8, 0.92, t + 0.1), vline(140, 140, 864, t + 0.1),
            curve(roof, *fr(780, 250), round(1280 / 1920, 4), round(560 / 1080, 4), t + 0.2, 1.4, color="dim"),
            *light, *_lit_wall(250, 470, 420, 640, t + 0.4, pulse=1.3, seed=21),
            shape("person", *fr(250, 470), round(0.22 * 0.233, 4), 0.22, t + 0.6, color="stone", fade_in=1.2, enter="none"),
            *_prisoners((380, 510), 864, 180, t + 0.4, color="dim", flip=True),
            *_fire(720, 800, 120, t + 0.5)]


@template("leave_cave", "Leaving the cave", "metaphors", "A figure walks from the prisoners to the cave mouth; the daylight beyond slowly grows.",
          duration=11.0)
def leave_cave(t, end, lead=None, line=None):
    """``lead``: (text, time) as a small caption; ``line``: (text, time, highlight). The light comes up as the figure reaches the mouth."""
    d = end - t
    arrive, step_out = t + d * 0.42, t + d * 0.72
    out = _cave_mouth(t, arrive - 0.6, d * 0.45)
    out += moving(mover_shape("person", 0.035, 0.15), [(t + 0.8, 0.0), (arrive, 1.0), (step_out, 1.0), (step_out + 1.6, 1.3)],
                  lambda k: (620 + 620 * k, 783), first_fade=0.6)
    if lead:
        out.append(cap(lead[0], 0.36, 0.07, 0.5, lead[1]))
    if line:
        out.append(say(line[0], 0.5, 0.93, 0.85, line[1], highlight=line[2]))
    return out


leave_cave.example(lambda: leave_cave(0, 11.0, lead=("leaving is not as simple as deleting an app", 0.5),
                                      line=("His eyes need time to adjust.", 5.0, "time")))


@template("return_to_cave", "Return to the cave", "metaphors", "The freed figure walks back in from the light; the prisoners keep facing the wall.",
          duration=11.0)
def return_to_cave(t, end, reply=None, line=None):
    """``reply``: (text, time), what the prisoners answer, set in red above them; ``line``: (text, time, highlight)."""
    d = end - t
    arrive = t + d * 0.5
    out = _cave_mouth(t, t, 1.2)
    out += moving(mover_shape("person", 0.035, 0.15), [(t + 0.6, 1.3), (arrive, 0.0)], lambda k: (640 + 640 * k, 783),
                  first_fade=0.6)
    if reply:
        out += [cap(reply[0], *fr(445, 655), 0.3, reply[1], highlight=reply[0]), ripple(445, 790, 280, reply[1] + 0.2)]
    if line:
        out.append(say(line[0], 0.5, 0.93, 0.85, line[1], highlight=line[2]))
    return out


return_to_cave.example(lambda: return_to_cave(0, 11.0, reply=("they don't believe him", 6.0),
                                              line=("It threatens the world they know.", 7.5, "threatens")))


@template("chain_links", "Named chain links", "metaphors", "A chain draws across the frame, one named link at a time; the last glows red.",
          duration=11.0)
def chain_links(t, links, title=None, closing=None):
    """``links``: [(name, time, hot)]; ``title``/``closing``: (text, time, highlight)."""
    n = len(links)
    gap = min(300, 1640 / max(n, 1))
    size = gap * 1.02
    out = []
    for i, (name, at, hot) in enumerate(links):
        x = 960 + (i - (n - 1) / 2) * gap
        out.append(icon("link", *fr(x, 520), round(size / 1920, 4), round(size / 1080, 4), at, color="accent" if hot else "ink", dur=0.8))
        if i:
            out.append(shape("frame", *fr(x - gap / 2, 520), round(gap * 0.26 / 1920, 4), round(gap * 0.13 / 1080, 4), at,
                             color="accent" if hot else "ink", fade_in=0.4, enter="none"))
        out.append(lab(name, *fr(x, 520 + gap * 0.36), round(gap * 0.95 / 1920, 4), at + 0.2, highlight=name if hot else ""))
        if hot:
            out.append(ripple(x, 520, gap * 0.9, at + 0.4))
    if title:
        out.append(say(title[0], 0.5, 0.2, 0.85, title[1], highlight=title[2]))
    if closing:
        out.append(say(closing[0], 0.5, 0.84, 0.85, closing[1], highlight=closing[2]))
    return out


chain_links.example(lambda: chain_links(0, [("the algorithm", 1.2, False), ("ego", 2.2, False), ("upbringing", 3.2, False),
                                            ("the wish to belong", 4.2, False), ("I already see clearly", 5.6, True)],
                                        title=("Same cave. Different chains.", 0.3, "Different chains."),
                                        closing=("The first step out: admit your view is incomplete.", 7.5, "incomplete.")))


# =============================================================================================
# shadows: the firelit cave wall, with soft shadows moving across it
# =============================================================================================

def _wall_caption(line, y=0.9):
    """A spoken line at the foot of the wall, over a dark band so it reads against the firelight."""
    return [shape("scrim", 0.5, 0.86, 1.0, 0.3, line[1] - 0.3, fade_in=0.6, enter="none"),
            say(line[0], 0.5, y, 0.85, line[1], highlight=line[2])]


def _rising_hearts(x, y, start, count, every=0.45):
    """Heart-shaped shadows floating up from a point and fading: likes arriving."""
    out = []
    for k in range(count):
        at = round(start + every * k, 2)
        dx = ((k * 53) % 7 - 3) * 0.012
        out.append(silhouette("heart", round(x + dx, 4), y, 0.07 + 0.02 * (k % 3), at, grow=1, end=round(at + 2.6, 2),
                              fade_in=0.4, fade_out=1.2, drift_x=round(dx * 1.5, 4), drift_y=-0.22))
    return out


@template("shadow_scene", "Shadow play", "shadows", "Soft shadows on a flickering, firelit cave wall, with a line at its foot.",
          duration=10.0)
def shadow_scene(t, shadows, line=None, hearts=None):
    """``shadows``: layers from ``kit.silhouette`` (their own times); ``line``: (text, time, highlight);
    ``hearts``: (x, y, start, count), heart shadows rising from a point."""
    out = [*firewall(t), *shadows]
    if hearts:
        out += _rising_hearts(*hearts)
    if line:
        out += _wall_caption(line)
    return out


shadow_scene.example(lambda: shadow_scene(
    0, [silhouette("figure", 0.3, 0.47, 0.7, 0.4), silhouette("figure_phone", 0.52, 0.47, 0.74, 1.4),
        silhouette("figure", 0.72, 0.5, 0.62, 2.4, drift_x=-0.02)],
    line=("Your feed doesn't show everyone. It shows a version of everyone.", 4.0, "a version")))


@template("shadow_likes", "Shadow with likes", "shadows", "A shadow lifts a phone; heart-shaped shadows float up from it.",
          duration=10.0)
def shadow_likes(t, line=("The most convincing shadow is the one you already believe.", 5.6, "already believe."), hearts=7,
                 hearts_time=None):
    at = hearts_time if hearts_time is not None else t + 2.0
    return shadow_scene(t, [silhouette("figure_phone", 0.42, 0.47, 0.78, t + 0.4, drift_x=0.02)], line=line,
                        hearts=(0.53, 0.2, at, hearts))


shadow_likes.example(lambda: shadow_likes(0))


def _bobbing(figure, x, y, height, t0, t1, every=0.6, lift=0.008, color="shadow"):
    """A shadow bobbing gently up and down from t0 to t1, like a crowd applauding."""
    keys, k, at = [], 0, t0
    while at < t1:
        keys.append((round(at, 2), k % 2))
        k, at = k + 1, at + every
    make = mover_shape("silhouette", silhouette_width(figure, height), height, figure=figure, color=color)
    return moving(make, keys, lambda s: (x * 1920, (y - lift * s) * 1080), first_fade=1.2)


@template("shadow_crowd", "Shadow crowd applauding", "shadows", "One shadow with a phone; a crowd rises beside it, bobbing, sending up hearts.",
          duration=10.0)
def shadow_crowd(t, end, crowd_time=None, line=("Popularity is not proof.", 6.0, "not proof.")):
    at = crowd_time if crowd_time is not None else t + 1.6
    shadows = [silhouette("figure_phone", 0.27, 0.47, 0.74, t + 0.3), *_bobbing("crowd", 0.66, 0.55, 0.5, at, end)]
    return shadow_scene(t, shadows, line=line, hearts=(0.66, 0.3, at + 1.0, 9))


shadow_crowd.example(lambda: shadow_crowd(0, 10.0))


@template("shadow_chains", "Chains settle on a shadow", "shadows",
          "Chain shadows settle across a figure one by one, each named below; the last is red.", duration=11.0)
def shadow_chains(t, chains, title=("Same cave. Different chains.", None, "Different chains."), line=None):
    """``chains``: [(name, time, hot)], each chain dropping onto the figure as it is named (the name shows at the foot
    until the next one); ``line``: (text, time, highlight), after the last name."""
    out = [*firewall(t), silhouette("figure", 0.5, 0.46, 0.72, t + 0.3, grow=1)]
    n = len(chains)
    band = shape("scrim", 0.5, 0.86, 1.0, 0.3, min(at for _, at, _ in chains) - 0.3, fade_in=0.6, enter="none") if chains else None
    if band:
        out.append(band)
    for i, (name, at, hot) in enumerate(chains):
        y = 0.3 + 0.38 * i / max(n - 1, 1)
        tilt = -7 if i % 2 == 0 else 6
        h = 0.1
        out.append(shape("silhouette", 0.5, round(y - 0.16, 4), silhouette_width("chain", h), h, at, figure="chain",
                         color="accent" if hot else "shadow", fade_in=0.4, enter="none", drift_y=0.16,
                         motion_start=round(at, 2), motion_end=round(at + 0.7, 2), motion_ease=True, rotate_from=tilt * 2,
                         rotate_to=tilt))
        nxt = chains[i + 1][1] if i < n - 1 else (line[1] if line else None)
        until = {"end": round(nxt, 2), "fade_out": 0.3} if nxt is not None else {}
        out.append(say(name, 0.5, 0.91, 0.7, at + 0.2, highlight=name if hot else "", **until))
    if title:
        out.append(say(title[0], 0.5, 0.08, 0.85, title[1] if title[1] is not None else t + 0.6, highlight=title[2]))
    if line:
        out.append(say(line[0], 0.5, 0.91, 0.85, line[1] + 0.2, highlight=line[2]))
    return out


shadow_chains.example(lambda: shadow_chains(0, [("the algorithm", 1.8, False), ("ego", 3.0, False), ("upbringing", 4.2, False),
                                                ("the wish to belong", 5.4, False), ("I already see clearly", 6.8, True)]))


@template("shadow_title", "Lines on the wall", "shadows", "One to three key lines in the dark centre of the firelit wall.",
          duration=8.0)
def shadow_title(t, items, gap=0.1):
    """``items``: [(text, time, highlight)], stacked ``gap`` apart in the middle of the wall over a pool of shadow."""
    out = [*firewall(t), *(shape("glow", 0.5, 0.5, 0.9, 0.7, t + 0.2, color="shadow", fade_in=1.2, enter="none") for _ in range(2))]
    n = len(items)
    for i, (txt, at, hl) in enumerate(items):
        out.append(say(txt, 0.5, round(0.5 + (i - (n - 1) / 2) * gap, 4), 0.8, at, highlight=hl))
    return out


shadow_title.example(lambda: shadow_title(0, [("Same cave.", 0.8, ""), ("Different chains.", 2.0, "chains."),
                                              ("New shadows.", 3.2, "shadows.")]))


@template("shadow_reveal", "Feed to shadow (reveal)", "shadows",
          "The feed fills the screen, becomes a phone-shaped shadow, and the camera pulls back to the cave and its prisoners.",
          duration=12.0)
def shadow_reveal(t, end, cut=None, line=("It was a shadow all along.", None, "shadow"), pull=3.8, zoom=2.4):
    """The feed scrolls until ``cut``; then the screen is a shadow on the wall and the camera pulls back over ``pull`` s."""
    from ..render.compose import SILHOUETTES
    cut = cut if cut is not None else round(t + (end - t) * 0.35, 2)
    vw, vh, _ = SILHOUETTES["phone"]
    ph = 0.46                                            # the phone shadow's height on the wall, pulled back
    body_h = ph * vh / (vh + 2 * max(vw, vh) * 0.048)    # the phone itself, inside the blur margin
    body_w = body_h * vw / vh * 1080 / 1920
    out = [shape("frame", 0.5, 0.5, round(body_w * zoom, 4), round(body_h * zoom, 4), t, color="ink", fade_in=0.6,
                 end=round(cut + 0.35, 2), fade_out=0.35, enter="none")]
    for k in range(5):                                   # posts drifting up the screen
        out.append(shape("icon", 0.5, round(0.18 + 0.3 * k, 4), round(body_w * zoom * 0.84, 4), round(body_w * zoom * 0.84 * 16 / 9, 4),
                         t, icon="post", color="accent" if k == 2 else "ink", fade_in=0.6, end=round(cut + 0.35, 2),
                         fade_out=0.35, drift_y=-0.3, enter="none"))
    move = dict(zoom_from=zoom, zoom_to=1.0, motion_start=round(cut + 0.5, 2), motion_end=round(cut + 0.5 + pull, 2), motion_ease=True)
    out += firewall(cut, fade_in=0.5, **move)
    out.append(silhouette("phone", 0.5, 0.5, ph, cut, fade_in=0.5, grow=1, **move))
    arrive = cut + 0.5 + pull
    out.append(silhouette("prisoners", 0.5, 1.0, 0.4, round(arrive - 1.2, 2), grow=1, fade_in=1.2, drift_y=-0.1,
                          motion_start=round(arrive - 1.2, 2), motion_end=round(arrive + 0.4, 2), motion_ease=True))
    if line:
        at = line[1] if line[1] is not None else round(arrive + 0.6, 2)
        out.append(say(line[0], 0.5, 0.09, 0.85, at, highlight=line[2]))   # the wall's top edge is dark enough to read on
    return out


shadow_reveal.example(lambda: shadow_reveal(0, 12.0))


# =============================================================================================
# lists
# =============================================================================================

@template("icon_row", "Icon row", "lists", "A heading, then a row of icons with labels, each drawn as it's named.")
def icon_row(t, items, title=None):
    """``items``: [(label, icon, time, hot)], up to five."""
    n = len(items)
    xs = [0.5 + (i - (n - 1) / 2) * 0.2 for i in range(n)]
    out = [say(title, 0.5, 0.15, 0.8, t + 0.2)] if title else []
    for (label, ic, at, hot), x in zip(items, xs):
        out += [icon(ic, x, 0.46, 0.12, 0.24, at, color="accent" if hot else "ink"),
                lab(label, x, 0.66, 0.24, at + 0.3, **({"highlight": label} if hot else {}))]
    return out


icon_row.example(lambda: icon_row(0, [("worked harder", "worker", 1.0, False), ("more disciplined", "clock", 2.2, False),
                                      ("better connections", "network", 3.4, False), ("got lucky", "die", 4.6, True)],
                                  title="We usually have an explanation ready."))


@template("icon_columns", "Icons with captions", "lists", "Up to four columns: an icon, a name and a short caption each.")
def icon_columns(t, items):
    """``items``: [(name, icon, caption, time)]."""
    n = len(items)
    xs = [0.5 + (i - (n - 1) / 2) * 0.2 for i in range(n)]
    out = []
    for (name, ic, caption, at), x in zip(items, xs):
        out += [icon(ic, x, 0.42, 0.12, 0.24, at), say(name, x, 0.64, 0.22, at + 0.2), cap(caption, x, 0.74, 0.17, at + 0.7)]
    return out


icon_columns.example(lambda: icon_columns(0, [("knowledge", "bulb", "one idea helps you understand the next", 1.0),
                                              ("a network", "network", "one relationship introduces another", 2.2),
                                              ("judgment", "scale", "experience improves your decisions", 3.4),
                                              ("reputation", "seal", "your last work earns trust for your next", 4.6)]))


@template("hub_and_spokes", "Hub and spokes", "lists", "A figure with curved spokes out to icon badges (forces); a red one for chance.",
          duration=10.0)
def hub_and_spokes(t, items, title=("Success isn't simply a reward for effort.", "effort.")):
    """``items``: up to five [(label, icon, time, hot)], placed on an arc above the figure."""
    spots = [(0.13, 0.62), (0.31, 0.46), (0.5, 0.40), (0.69, 0.46), (0.87, 0.62)]
    if len(items) < 5:
        spots = spots[(5 - len(items)) // 2:][:len(items)]
    out = [say(title[0], 0.5, 0.1, 0.8, t + 0.2, highlight=title[1]), person(0.5, 0.76, t + 0.3)]
    for (label, ic, at, hot), (fx, fy) in zip(items, spots):
        out += [spoke(0.5, 0.62, fx, fy + 0.09, at - 0.6, color="accent" if hot else "dim", dur=0.9),
                icon(ic, fx, fy, 0.095, 0.17, at - 0.1, color="accent" if hot else "ink"),
                lab(label, fx, fy - 0.12, 0.24, at + 0.2, **({"highlight": label} if hot else {}))]
    return out


hub_and_spokes.example(lambda: hub_and_spokes(0, [("accumulated advantages", "bars", 1.5, False), ("access", "door", 2.7, False),
                                                  ("timing", "clock", 3.9, False), ("feedback", "loop", 5.1, False),
                                                  ("randomness", "dots", 6.3, True)]))


@template("icon_questions", "Icon question list", "lists", "A stack of questions, each with an icon on its left.", duration=10.0)
def icon_questions(t, items):
    """``items``: up to five [(question, icon, time)]."""
    out = []
    for i, (q, ic, at) in enumerate(items):
        y = 0.22 + i * 0.13
        out += [icon(ic, 0.22, y + 0.01, 0.07, 0.11, at), say(q, 0.6, y, 0.55, at + 0.2)]
    return out


icon_questions.example(lambda: icon_questions(0, [("Is the problem important to anyone?", "target", 0.8), ("Is demand growing?", "trend", 2.2),
                                                  ("Can I reach the people who value it?", "megaphone", 3.6),
                                                  ("Does the work create future opportunities?", "key", 5.0),
                                                  ("A strategy that works, or one that feels familiar?", "compass", 6.4)]))


@template("arrow_rows", "Arrow rows (reframe)", "lists", "Old questions on the left, arrows, and better ones on the right.", duration=10.0)
def arrow_rows(t, rows):
    """``rows``: up to three [(old, new, old time, new time)]."""
    out = []
    for i, (a, b, ta, tb) in enumerate(rows):
        y = 0.28 + i * 0.2
        out += [cap(a, 0.26, y, 0.4, ta), shape("arrow", 0.48, y + 0.012, 0.06, 0.03, tb - 0.3, color="dim", reveal="draw", fade_in=0.5,
                                               enter="none"), say(b, 0.72, y, 0.42, tb)]
    return out


arrow_rows.example(lambda: arrow_rows(0, [("how hard to work", "what builds lasting advantages", 0.6, 1.6),
                                          ("why someone else is ahead", "the conditions that helped them", 3.0, 4.0),
                                          ("every setback as proof you're inadequate", "strategy, timing, environment", 5.4, 6.4)]))


@template("feedback_list", "Feedback loop list", "lists", "A figure in a ring beside a growing list of what feeds back, ending in a red line.",
          duration=10.0)
def feedback_list(t, items, ring_time=None, closing=("…which reaches even more people.", None, "even more people.")):
    out = [person(0.22, 0.52, t + 0.1), shape("ring", 0.22, 0.52, 0.2, 0.5, ring_time if ring_time is not None else t + 0.8,
                                              color="dim", fade_in=1.0)]
    out += lines(items, 0.62, [0.26, 0.38, 0.5, 0.62], 0.4)
    last = items[-1][1] if items else t
    out.append(say(closing[0], 0.62, 0.78, 0.5, closing[1] if closing[1] is not None else last + 1.0, highlight=closing[2]))
    return out


feedback_list.example(lambda: feedback_list(0, [("feedback", 1.0), ("new readers", 2.2), ("collaborations", 3.4), ("a better next piece", 4.6)]))


@template("checklist", "Checklist", "lists", "Items tick (or cross) themselves as they're read.", duration=9.0)
def checklist(t, items, title=None):
    """``items``: up to five [(text, time, ok)]; ``ok`` False gives a red cross."""
    out = [say(title[0], 0.5, 0.14, 0.8, t + 0.2, highlight=title[1])] if title else []
    for i, (txt, at, ok) in enumerate(items):
        y = 0.3 + i * 0.12
        out += [shape("frame", 0.3, y, 0.03, 0.053, at - 0.2, color="dim", fade_in=0.3, enter="none"),
                icon("check" if ok else "cross", 0.3, y, 0.034, 0.06, at + 0.4, color="ink" if ok else "accent", dur=0.4),
                say(txt, 0.56, y, 0.44, at, align="left")]
    return out


checklist.example(lambda: checklist(0, [("worked hard", 0.8, True), ("talented", 2.0, True), ("parents had money", 3.2, False),
                                        ("someone famous put them on", 4.4, False)], title=("Self-made?", "Self-made?")))


@template("principle_tiles", "Principle tiles", "lists", "Up to four numbered tiles, each with its own small animation.", duration=14.0)
def principle_tiles(t, end, tiles):
    """``tiles``: [(ordinal, text, kind, time)] with ``kind`` one of coins, mountain, umbrella, bars."""
    n = len(tiles)
    xs = [960 + (i - (n - 1) / 2) * 450 for i in range(n)]
    out = []
    for (ordinal, txt, kind, at), x in zip(tiles, xs):
        out += [lab(ordinal, x / 1920, 0.2, 0.2, at), say(txt, x / 1920, 0.83, 0.2, at + 0.3)]
        st = at + 0.1
        if kind == "coins":
            out.append(shape("icon", *fr(x - 30, 520), 0.1, 0.18, st, icon="plant", color="ink", reveal="draw", fade_in=1.4, enter="none"))
            out += [dot(x + 130, 700 - k * 38, 38, round(st + 1.2 + k * 0.5, 2), color="accent" if k == 5 else "ink", fade_in=0.4)
                    for k in range(6)]
        elif kind == "mountain":
            out += [shape("icon", *fr(x, 500), 0.14, 0.25, st, icon="landscape", color="ink", reveal="draw", fade_in=1.4, enter="none"),
                    tilted_line((x - 200, 700), (x + 200, 700), st + 0.2, "dim", 0.8)]
            out += moving(mover_shape("person", 0.028, 0.115), [(st + 1.0, 0), (st + 5.0, 1)], lambda k, x=x: (x - 170 + 150 * k, 638),
                          first_fade=0.5)
        elif kind == "umbrella":
            uy = 560
            out += [shape("icon", *fr(x, uy), 0.12, 0.213, st, icon="umbrella", color="ink", reveal="draw", fade_in=1.2, enter="none"),
                    shape("ring", *fr(x, uy - 10), 0.2, 0.3556, st + 1.0, color="accent", dashed=True, pulse=3.0, fade_in=1.0, enter="none")]
            for d in range(12):
                dx = -170 + d * 31 + (d % 3) * 7
                hit = uy - 92 + (abs(dx) / 100) ** 2 * 80 if abs(dx) < 100 else 720
                fall = (hit - 330) / 430
                for rep in range(5):
                    t0 = st + 1.0 + d * 0.13 + rep * 1.45
                    if t0 + fall > end - 0.2:
                        continue
                    out.append(shape("block", *fr(x + dx, 346), 0.0026, 0.03, round(t0, 2), color="ink", fade_in=0.05, fade_out=0.05,
                                     end=round(t0 + fall, 2), enter="none", drift_y=round((hit - 330) / 1080, 4),
                                     motion_start=round(t0, 2), motion_end=round(t0 + fall, 2)))
        else:  # bars
            out += [shape("bars", *fr(x, 520), 0.13, 0.26, st, values=[0.55, 0.85, 0.4], marked=[1], reveal="draw", fade_in=2.2, enter="none"),
                    tilted_line((x - 140, 550), (x + 140, 550), st + 2.0, "dim", 0.8)]
    return out


principle_tiles.example(lambda: principle_tiles(0, 14.0, [("first", "build things that accumulate value", "coins", 0.5),
                                                          ("second", "choose your environment carefully", "mountain", 2.5),
                                                          ("third", "make room for uncertainty", "umbrella", 4.5),
                                                          ("finally", "measure more than immediate rewards", "bars", 6.5)]))


@template("progress_vignettes", "Progress vignettes", "lists", "Three small scenes: a tower being built, a jar filling, a path hitting a wall.",
          duration=12.0)
def progress_vignettes(t, items, lead="Sometimes you are…", closing=None):
    """``items``: three [(caption, time)] for: building an asset, gathering information, a strategy that fails."""
    px = [480, 960, 1440]
    times = [at for _, at in items]
    out = [say(lead, 0.5, 0.1, 0.7, t + 0.2)]
    for x, (caption, at) in zip(px, items):
        out += [tilted_line((x - 190, 760), (x + 190, 760), at - 0.2, "dim", 0.6), cap(caption, x / 1920, 0.8, 0.3, at + 0.4)]
    for k in range(6):
        w = 250 - k * 16
        top = k == 5
        y = 760 - 18 - k * 38
        st = round(times[0] + k * 0.45, 2)
        out.append(shape("block" if top else "frame", *fr(px[0], y - 38), w / 1920, 34 / 1080, st, fade_in=0.3, enter="none",
                         drift_y=round(38 / 1080, 4), motion_start=st, motion_end=round(st + 0.4, 2), motion_ease=True,
                         color="accent" if top else "ink"))
    jar = (px[1], 560)
    out.append(ring_at(*jar, 160, times[1], color="ink", fade_in=0.8, enter="none"))
    for d in range(10):
        ang = d * 2.4
        tx, ty = jar[0] + math.cos(ang) * (30 + (d % 4) * 22), jar[1] + 110 - (d // 3) * 36 - (d % 3) * 8
        sx, sy = jar[0] + math.sin(d * 7.7) * 340, jar[1] - 330 - (d % 3) * 40
        t0 = times[1] + 0.3 + d * 0.55
        out += moving(mover_shape("circle", 0.011, 0.0196, color="ink"), [(t0, 0), (t0 + 0.7, 1)],
                      lambda k, sx=sx, sy=sy, tx=tx, ty=ty: (sx + (tx - sx) * k, sy + (ty - sy) * k), first_fade=0.2)
    wx = px[2]
    out += [tilted_line((wx - 190, 740), (wx + 20, 540), times[2], "ink", 1.2),
            shape("block", *fr(wx + 40, 520), 0.011, 0.2, times[2] + 1.0, color="stone", fade_in=0.4, enter="none"),
            tilted_line((wx - 40, 470), (wx + 100, 570), times[2] + 1.4, "accent", 0.4),
            tilted_line((wx + 100, 470), (wx - 40, 570), times[2] + 1.6, "accent", 0.4),
            tilted_line((wx - 190, 740), (wx + 190, 740), times[2] + 2.6, "ink", 1.2),
            lab("a new route", (wx + 120) / 1920, 0.645, 0.2, times[2] + 3.4)]
    if closing:
        out.append(say(closing[0], 0.5, 0.9, 0.9, closing[1], highlight=closing[2]))
    return out


progress_vignettes.example(lambda: progress_vignettes(0, [("building an asset", 1.0), ("gathering information", 3.0),
                                                          ("finding out a strategy doesn't work", 5.5)],
                                                      closing=("Knowing which is happening is part of the work.", 9.5, "the work.")))


@template("decision_tree", "Decision tree", "lists", "One choice splits into branches; the path taken glows red.", duration=9.0)
def decision_tree(t, root=("I want to do this", 0.5), branches=(("try it", 2.0), ("wait", 2.0)),
                  leaves=(("learn fast", 4.0), ("fail cheap", 4.0), ("still waiting", 5.5), ("still waiting", 5.5)), chosen=(0, 0)):
    rx, ry = 960, 260
    bx = [600, 1320]
    out = [say(root[0], *fr(rx, ry - 70), 0.5, root[1]), dot(rx, ry, 26, root[1] + 0.2)]
    for i, (label, at) in enumerate(branches):
        hot = i == chosen[0]
        out += [tilted_line((rx, ry), (bx[i], 520), at - 0.4, "accent" if hot else "dim", 0.6), dot(bx[i], 520, 22, at,
                                                                                                   color="accent" if hot else "ink"),
                lab(label, *fr(bx[i] + (110 if i else -110), 500), 0.2, at, **({"highlight": label} if hot else {}))]
        for j in range(2):
            leaf = leaves[i * 2 + j]
            lx = bx[i] + (-160 if j == 0 else 160)
            on = hot and j == chosen[1]
            out += [tilted_line((bx[i], 520), (lx, 760), leaf[1] - 0.4, "accent" if on else "dim", 0.6),
                    dot(lx, 760, 18, leaf[1], color="accent" if on else "ink"),
                    cap(leaf[0], *fr(lx, 830), 0.16, leaf[1], **({"highlight": leaf[0]} if on else {}))]
    return out


decision_tree.example(lambda: decision_tree(0))


@template("life_timeline", "Life timeline", "lists", "A line of years; moments pop up above and below it, the key one in red.", duration=10.0)
def life_timeline(t, events):
    """``events``: up to six [(year, text, time, hot)]."""
    n = len(events)
    out = [tilted_line((200, 560), (1720, 560), t + 0.2, "ink", 1.5)]
    for i, (year, txt, at, hot) in enumerate(events):
        x = 260 + 1400 * i / max(n - 1, 1)
        up = i % 2 == 0
        out += [dot(x, 560, 22, at, color="accent" if hot else "ink"), lab(year, *fr(x, 610 if up else 510), 0.12, at),
                say(txt, *fr(x, 450 if up else 670), 0.18, at + 0.2, **({"highlight": txt} if hot else {}))]
        if hot:
            out.append(ripple(x, 560, 90, at + 0.2))
    return out


life_timeline.example(lambda: life_timeline(0, [("1995", "first job", 0.8, False), ("2001", "first business", 2.0, False),
                                                ("2003", "it fails", 3.2, False), ("2006", "tries again", 4.4, False),
                                                ("2009", "the breakthrough", 5.6, True), ("2015", "the story we hear", 6.8, False)]))


# =============================================================================================
# text
# =============================================================================================

@template("statement_stack", "Statement lines", "text", "One to four key lines stacked in the centre, each appearing when spoken.", duration=7.0)
def statement_stack(t, items, y0=0.36):
    """``items``: [(text, time, highlight)]."""
    gap = 0.12
    return [say(txt, 0.5, y0 + i * gap, 0.85, at, highlight=hl) for i, (txt, at, hl) in enumerate(items)]


statement_stack.example(lambda: statement_stack(0, [("More demanding.", 0.6, ""), ("More useful.", 2.0, "useful.")]))


@template("quote_reveal", "Key quote", "text", "A ledger quotation revealed phrase by phrase as it is read, with a small lead-in line.",
          duration=8.0)
def quote_reveal(t, quote_text, highlight, claim_id, start=None, lead=None, y=0.5):
    out = []
    if lead:
        out.append(cap(lead[0], 0.5, y - 0.24, 0.7, lead[1]))
    out.append(quote(quote_text, highlight, claim_id, start if start is not None else t + 0.2, y=y))
    return out


quote_reveal.example(lambda: [cap("not: how much effort am I putting in?", 0.5, 0.26, 0.7, 0.2),
                              text("What does my effort leave behind that makes the next attempt easier?", "quote", 0.5, 0.5,
                                   0.62, 1.0, highlight="leave behind", fade_in=1.2)])


@template("myth_vs_fact", "Myth vs fact", "text", "A claim is struck through in red; the truth writes in underneath.")
def myth_vs_fact(t, myth, fact, strike_time=None, fact_time=None, fact_highlight=""):
    st = strike_time if strike_time is not None else t + 1.8
    ft = fact_time if fact_time is not None else st + 1.0
    # statement style, not "quote": that style is reserved for real ledger quotations
    return [lab("myth", 0.5, 0.3, 0.2, t + 0.2), say(myth, 0.5, 0.4, 0.7, t + 0.4, end=round(st + 0.6, 2), fade_out=0.6),
            text(myth, "caption", 0.5, 0.405, 0.7, st + 0.3),
            shape("line", 0.5, 0.405, 0.42, 0.02, st, color="accent", reveal="draw", fade_in=0.5, enter="none"),
            lab("fact", 0.5, 0.56, 0.2, ft - 0.2, highlight="fact"),
            say(fact, 0.5, 0.66, 0.8, ft, highlight=fact_highlight, fade_in=0.8)]


myth_vs_fact.example(lambda: myth_vs_fact(0, "Hard work alone wins.", "Effort is one variable among many.", fact_highlight="one variable"))


@template("definition_card", "Definition card", "text", "A term set like a dictionary entry: word, part of speech, definition.", duration=8.0)
def definition_card(t, term, definition, part="noun", def_time=None, example=None):
    dt = def_time if def_time is not None else t + 1.4
    out = [text(term, "title", 0.5, 0.34, 0.8, t + 0.2), cap(part, 0.5, 0.43, 0.3, t + 0.8),
           baseline(0.5, 0.49, 0.3, t + 0.9), say(definition, 0.5, 0.58, 0.7, dt)]
    if example:
        out.append(cap(example[0], 0.5, 0.74, 0.7, example[1]))
    return out


definition_card.example(lambda: definition_card(0, "Survivorship bias", "Judging by the winners we can see, and forgetting the ones we can't.",
                                                example=("e.g. studying only the companies that survived", 3.6)))


@template("venn", "Venn diagram", "text", "Two circles slide together; the overlap is named in red.")
def venn(t, left=("talent", 0.6), right=("luck", 1.0), overlap=("success", 3.0), merge_time=None):
    mt = merge_time if merge_time is not None else t + 1.6
    out = []
    for (label, at), side in ((left, -1), (right, 1)):
        out += [ring_at(960 + side * 330, 540, 250, at, color="ink", fade_in=0.8, enter="none", drift_x=round(-side * 150 / 1920, 4),
                        motion_start=round(mt, 2), motion_end=round(mt + 1.2, 2), motion_ease=True),
                lab(label, *fr(960 + side * 440, 230), 0.2, at + 0.2, drift_x=round(-side * 110 / 1920, 4), motion_start=round(mt, 2),
                    motion_end=round(mt + 1.2, 2), motion_ease=True)]
    out += [text(overlap[0], "statement", 0.5, 0.5, 0.2, overlap[1], highlight=overlap[0]), ripple(960, 540, 160, overlap[1])]
    return out


venn.example(lambda: venn(0))


# =============================================================================================
# story (footage and archive)
# =============================================================================================

@template("footage_caption", "Footage with bold text", "story", "A clip fills the frame with a slow push; bold captions with a red highlight.",
          duration=7.0, assets=("footage",))
def footage_caption(t, asset_id, line, second=None):
    """``line`` and ``second``: (text, time, highlight)."""
    out = footage(asset_id, t) + [bold(line[0], 0.5, 0.84 if not second else 0.78, 0.85, line[1], highlight=line[2])]
    if second:
        out.append(bold(second[0], 0.5, 0.88, 0.85, second[1], highlight=second[2]))
    return out


footage_caption.example(lambda: footage_caption(0, "footage", ("One lands on a popular playlist.", 0.6, "popular playlist.")))


@template("split_screen", "Split screen", "story", "Two clips side by side, labelled, each with its own bold caption.", duration=8.0,
          assets=("footage", "footage-b"))
def split_screen(t, left_asset, right_asset, left=("a", ("Launched in a boom.", 1.0, "")), right=("b", ("Launched in a bust.", 2.5, "bust."))):
    out = footage(left_asset, t, x=0.249, width=0.497) + footage(right_asset, t, x=0.751, width=0.497)
    for (label, (line, at, hl)), x in ((left, 0.249), (right, 0.751)):
        out += [lab(label, x, 0.07, 0.1, t + 0.4), bold(line, x, 0.86, 0.45, at, highlight=hl)]
    return out


split_screen.example(lambda: split_screen(0, "footage", "footage-b"))


@template("document_zoom", "Archive page zoom", "story", "The camera drifts across an archive page; a red frame marks the key line; a bold caption follows.",
          duration=8.0, assets=("document",))
def document_zoom(t, asset_id, box=(0.5, 0.3, 0.6, 0.12), line=("Rejected. Nine times.", 4.5, "Nine times."), source=None):
    """``box``: (x, y, w, h) of the key line on the page, in frame fractions after the zoom settles."""
    out = [image(asset_id, 0.5, 0.5, 0.86, 0.9, t, edge="feather", feather=0.04, zoom_from=1.0, zoom_to=1.25, drift_x=-0.04,
                 motion_ease=True, fade_in=0.8),
           shape("frame", box[0] - 0.02, box[1] - 0.02, box[2], box[3], t + 2.4, color="accent", reveal="draw", fade_in=0.8, enter="none"),
           shape("scrim", 0.5, 0.78, 1.0, 0.44, t, fade_in=0.4, enter="none"),
           bold(line[0], 0.5, 0.86, 0.85, line[1], highlight=line[2])]
    if source:
        out.append(cap(source, 0.5, 0.95, 0.8, t + 1.0))
    return out


document_zoom.example(lambda: document_zoom(0, "document", source="placeholder page (a real video uses a genuine, credited archive scan)"))


# =============================================================================================
# structure
# =============================================================================================

@template("hook_question", "Cold-open question", "structure", "A single question on black, with a red word and a slow pulse behind it.",
          duration=6.0)
def hook_question(t, question="Why do most people never make it?", highlight="never make it?"):
    return [shape("glow", 0.5, 0.48, 0.7, 0.6, t, color="accent", pulse=3.0, fade_in=1.5), say(question, 0.5, 0.48, 0.85, t + 0.4,
                                                                                               highlight=highlight)]


hook_question.example(lambda: hook_question(0))


@template("chapter_marker", "Chapter marker", "structure", "A small, quiet chapter number and name in the corner, drawn on a short rule.",
          duration=6.0)
def chapter_marker(t, number="03", name="the problem of luck", end=None):
    kw = {"end": end} if end else {}
    return [lab(number, 0.08, 0.08, 0.06, t + 0.2, highlight=number, **kw), baseline(0.16, 0.105, 0.1, t + 0.4),
            lab(name, 0.2, 0.08, 0.24, t + 0.6, **kw)]


chapter_marker.example(lambda: chapter_marker(0) + [say("…and the chapter carries on underneath.", 0.5, 0.5, 0.8, 1.5)])


# =============================================================================================
# descent: "The Descent", the levels style (paintings + real clips, no presenter on camera)
# =============================================================================================
# A long video told as a descent through levels, each stranger than the last. Pictures fill the frame and keep
# moving; key lines type on in small bold capitals; levels get a full-frame card; named thinkers get a gold-framed
# portrait; turning points get a burst of fast cuts. Every picture is a painting (an image asset) or a real clip (a
# video asset): pass ``clip=True``, or ``(asset_id, "clip")`` in a burst, for clips.

def _picture(asset_id, start, *, clip=False, zoom=(1.0, 1.1), drift=(0.0, 0.0), opacity=1.0, end=None, fade_in=0.35,
             rotate=None, cut=False):
    """A painting or clip filling the frame, always moving (a push and a drift)."""
    kw = {"x": 0.5, "y": 0.5, "width": 1.0, "max_height": 1.0, "start": start, "fade_in": fade_in, "enter": "none",
          "zoom_from": zoom[0], "zoom_to": zoom[1], "drift_x": drift[0], "drift_y": drift[1]}
    if opacity < 1:
        kw["opacity"] = opacity
    if end is not None:
        kw["end"] = end
    if cut:                    # a hard cut out, for bursts
        kw["fade_out"] = 0.0
    if rotate:
        kw["rotate_from"], kw["rotate_to"] = rotate
    if clip:
        return {"kind": "video", "asset_id": asset_id, **kw}
    return {"kind": "image", "asset_id": asset_id, "edge": "none", "fit": "cover", **kw}


def _leak(start, *, x=0.84, y=0.18, color="accent", opacity=0.5, drift=-0.12, end=None):
    """A warm light leak drifting across a corner of the frame."""
    kw = {"end": end} if end is not None else {}
    return shape("glow", x, y, 0.9, 0.9, start, color=color, pulse=5.0, opacity=opacity, drift_x=drift, fade_in=1.2,
                 enter="none", **kw)


def _dim(start, amount=0.5):
    """Darken everything under it (a solid block, oversized so its rounded corners sit off-frame)."""
    return shape("block", 0.5, 0.5, 1.2, 1.3, start, color="shadow", opacity=amount, fade_in=0.5, enter="none")


def _typed(line, y=0.5, width=0.7, start=0.0, highlight=""):
    """A key line in small bold capitals, typed on word by word."""
    return bold(line.upper(), 0.5, y, width, start, highlight=highlight.upper(), reveal="words")


@template("descent_open", "Descent: cold open", "descent",
          "A moving painting or clip, a warm light leak, and one line typed on in small bold capitals.", duration=7.0,
          assets=("painting",))
def descent_open(t, asset_id, line=("Every night, something extraordinary happens.", 1.0, ""), clip=False):
    """``line``: (text, time, highlight)."""
    return [_picture(asset_id, t, clip=clip, zoom=(1.0, 1.14), drift=(-0.02, 0.0), fade_in=0.0),
            shape("scrim", 0.5, 0.7, 1.0, 0.6, t, enter="none", fade_in=0.0), _leak(t + 0.4),
            _typed(line[0], 0.5, 0.62, line[1], line[2])]


descent_open.example(lambda: descent_open(0, "painting"))


@template("descent_level", "Descent: level card", "descent",
          "A full-frame level card: LEVEL N above a big title, over a painting slowly turning and sinking away.",
          duration=6.0, assets=("painting",))
def descent_level(t, asset_id, number=1, title="the first level", sub=None, clip=False):
    gap = 0.06 if len(title) > 24 else 0.0      # a title that wraps to two lines pushes the label up and the sub down
    out = [_picture(asset_id, t, clip=clip, zoom=(1.25, 1.6), rotate=(0, 8), opacity=0.5, fade_in=0.6), _dim(t, 0.55),
           shape("glow", 0.5, 0.5, 0.8, 0.8, t, color="accent", pulse=4.0, opacity=0.6, fade_in=1.0, enter="none"),
           bold(f"LEVEL {number}", 0.5, 0.4 - gap, 0.3, t + 0.4, highlight=f"LEVEL {number}"),
           text(title.upper(), "title", 0.5, 0.5, 0.9, t + 0.8, fade_in=0.8)]
    if sub:
        out.append(lab(sub, 0.5, 0.6 + gap, 0.6, t + 1.4))
    return out


descent_level.example(lambda: descent_level(0, "painting", 1, "the stories we tell", sub="where every excuse begins"))


@template("descent_keyline", "Descent: key line", "descent",
          "A painting or clip pushed back into the dark, with the line that matters typed on in the middle.",
          duration=6.0, assets=("painting",))
def descent_keyline(t, asset_id, line=("It doesn't feel like an excuse. It feels like logic.", 0.6, "logic."), clip=False):
    return [_picture(asset_id, t, clip=clip, zoom=(1.08, 1.0), drift=(0.02, 0.0), opacity=0.55),
            _leak(t + 0.2, x=0.12, y=0.85, drift=0.1, opacity=0.35), _typed(line[0], 0.5, 0.7, line[1], line[2])]


descent_keyline.example(lambda: descent_keyline(0, "painting"))


@template("descent_thinker", "Descent: thinker card", "descent",
          "A gold-framed portrait slides in over the moving background, with the thinker's name in capitals.",
          duration=7.0, assets=("painting", "portrait"))
def descent_thinker(t, background_id, portrait_id, name="Leon Festinger", note=None, clip=False):
    """``note``: (text, time), a small line under the name (a year, a book)."""
    slide = {"drift_x": 0.08, "motion_start": t + 0.3, "motion_end": t + 1.1, "motion_ease": True}
    out = [_picture(background_id, t, clip=clip, zoom=(1.0, 1.08), drift=(-0.03, 0.0)),
           _dim(t, 0.5),
           image(portrait_id, 0.22, 0.5, 0.25, 0.7, t + 0.3, edge="none", fit="cover", fade_in=0.5, enter="none",
                 **slide),
           shape("frame", 0.22, 0.5, 0.275, 0.76, t + 0.3, color="gold", fade_in=0.5, enter="none", **slide),
           bold(name.upper(), 0.66, 0.5, 0.5, t + 1.2)]
    if note:
        out.append(lab(note[0], 0.66, 0.58, 0.5, note[1]))
    return out


descent_thinker.example(lambda: descent_thinker(0, "painting", "portrait", note=("a theory of cognitive dissonance, 1957", 2.0)))


@template("descent_double", "Descent: double exposure", "descent",
          "Two pictures over each other, drifting opposite ways, with a light leak: a dreamlike in-between.",
          duration=7.0, assets=("painting", "painting-b"))
def descent_double(t, first_id, second_id, line=None, first_clip=False, second_clip=False):
    """``line``: (text, time, highlight), optional."""
    out = [_picture(first_id, t, clip=first_clip, zoom=(1.0, 1.12), drift=(0.03, 0.0)),
           _picture(second_id, t + 0.3, clip=second_clip, zoom=(1.15, 1.0), drift=(-0.04, 0.0), opacity=0.45, fade_in=1.2),
           _leak(t + 0.6)]
    if line:
        out.append(_typed(line[0], 0.5, 0.7, line[1], line[2]))
    return out


descent_double.example(lambda: descent_double(0, "painting", "painting-b", line=("Same mind. A different story.", 2.0, "story.")))


@template("descent_burst", "Descent: burst", "descent",
          "A burst of fast cuts, a new picture every fraction of a second, for a turning point or a level change.",
          duration=5.0, assets=("painting", "painting-b", "footage"))
def descent_burst(t, items, every=0.22, line=None):
    """``items``: asset ids, or (asset_id, "clip") for clips; each holds ``every`` seconds, pushing in or out.

    The last one stays to the end of the beat, so the frame never goes black after the run; with a typed ``line``
    it is dimmed so the words read.
    """
    out = []
    for i, item in enumerate(items):
        asset_id, clip = (item[0], item[1] == "clip") if isinstance(item, tuple) else (item, False)
        a = t + i * every
        last = i == len(items) - 1
        out.append(_picture(asset_id, a, clip=clip, zoom=(1.0, 1.1) if i % 2 else (1.12, 1.02),
                            end=None if last else a + every, fade_in=0.0, cut=True))
    if line:
        out.append(_dim(t + len(items) * every, 0.45))
        out.append(_typed(line[0], 0.5, 0.5, line[1], line[2]))
    return out


descent_burst.example(lambda: descent_burst(0, ["painting", "painting-b", ("footage", "clip")] * 6,
                                            line=("The deeper you go, the stranger it gets.", 1.5, "stranger")))


# =============================================================================================
# desk: "The Desk", the editorial brand look (paper, ink, one coral word), from "Why Getting What You Want
# Never Feels Like Enough" (2026-11)
# =============================================================================================
# Warm paper and deep ink with one coral accent (cobalt as the second colour in diagrams). Real clips and public-domain
# paintings either fill the frame with a slow push, or lie on the desk as prints with a white border and a soft shadow,
# labelled in mono capitals and annotated by hand (loops, arrows, highlighter). Key lines sit on a paper strip over
# footage; reflective lines are in the serif; one diagram per idea. Needs ``"theme": "editorial"`` in project.json.
# Times after ``t`` are scene seconds (usually ``Plan.at``); pass ``clip=True`` for a video asset.

def _desk_print(asset_id, start, x, y, w, h, tilt=0.0, clip=False, **kw):
    return E.print_(asset_id, start, x, y, w, h, tilt=tilt, clip=clip, **kw)


def _desk_curve(points, start, color="accent", dur=3.0, box=(0.5, 0.55, 0.76, 0.5)):
    x, y, w, h = box
    return shape("curve", x, y, w, h, start, points=[(round(a, 3), round(b, 3)) for a, b in points], color=color,
                 reveal="draw", fade_in=dur, enter="none")


@template("desk_full", "Desk: full-bleed picture", "desk",
          "A clip or painting filling the frame with a slow push; the everyday beat between graphics.",
          duration=6.0, assets=("footage",), theme="editorial")
def desk_full(t, asset_id, clip=False, zoom=(1.0, 1.08), drift=(0.0, 0.0), crop=None):
    """``crop``: (x0, y0, x1, y1) fractions of a painting, to frame a detail."""
    return E.full(asset_id, t, clip=clip, zoom=zoom, drift=drift, crop=crop)


desk_full.example(lambda: desk_full(0, "footage", clip=True))


@template("desk_keyline", "Desk: key line on a paper strip", "desk",
          "Footage or a painting full-bleed, with the line that matters set on a paper strip when it is said.",
          duration=6.0, assets=("painting",), theme="editorial")
def desk_keyline(t, asset_id, line=("The number grew. The feeling didn't.", 0.6, "The feeling didn't."), style="statement",
                 clip=False, zoom=(1.0, 1.08), crop=None):
    """``line``: (text, time, highlight). ``style``: statement (serif), bold (grotesque) or label (mono, a small tag)."""
    return E.full(asset_id, t, clip=clip, zoom=zoom, crop=crop) + E.line_card(line[0], line[1], highlight=line[2], style=style)


desk_keyline.example(lambda: desk_keyline(0, "painting"))


@template("desk_print", "Desk: one print", "desk",
          "A picture dropped on the desk as a print, a mono label above it and a caption under it: the cold open.",
          duration=6.0, assets=("painting",), theme="editorial")
def desk_print(t, asset_id, kicker=("Five years of wanting", 0.6), note=("…and today, you finally get it.", 2.0),
               tilt=-1.5, clip=False):
    """``kicker`` and ``note``: (text, time); either can be None."""
    out = _desk_print(asset_id, t, 0.5, 0.5, 0.46, 0.62, tilt, clip)
    if kicker:
        out.append(E.label(kicker[0], 0.5, 0.1, 0.6, kicker[1]))
    if note:
        out.append(E.caption(note[0], 0.5, 0.9, 0.6, note[1]))
    return out


desk_print.example(lambda: desk_print(0, "painting"))


@template("desk_print_notes", "Desk: print with notes", "desk",
          "A print on the left, a mono tag and short notes beside it, each when it is said: a caveat or an aside.",
          duration=7.0, assets=("painting",), theme="editorial")
def desk_print_notes(t, asset_id, tag=("A caveat", 0.4), notes=(("people adapt at different speeds", 1.5, ""),
                                                                 ("not every change fades the same way", 3.0, "")),
                     tilt=-1.5, clip=False):
    """``notes``: [(text, time, highlight)], up to four."""
    out = _desk_print(asset_id, t, 0.36, 0.5, 0.5, 0.62, tilt, clip)
    if tag:
        out.append(E.label(tag[0], 0.8, 0.34, 0.3, tag[1], highlight=tag[0]))
    out += [E.caption(txt, 0.8, 0.45 + i * 0.12, 0.32, at, highlight=hl) for i, (txt, at, hl) in enumerate(notes)]
    return out


desk_print_notes.example(lambda: desk_print_notes(0, "painting"))


@template("desk_compare", "Desk: before and after", "desk",
          "Two prints, each with its tag (Day 1, Day 400); a hand-drawn loop circles the second and notes follow.",
          duration=8.0, assets=("footage", "painting"), theme="editorial")
def desk_compare(t, first_id, second_id, second_time, tags=("Day 1", "Day 400"),
                 notes=(("same keys. same flat.", 4.0, ""), ("somehow less exciting.", 4.6, "somehow less exciting.")),
                 first_clip=False, second_clip=False):
    """``notes``: [(text, time, highlight)] under the second print."""
    out = (_desk_print(first_id, t, 0.3, 0.42, 0.44, 0.46, 2.5, first_clip)
           + [E.label(tags[0], 0.15, 0.12, 0.2, t + 0.3, highlight=tags[0])]
           + _desk_print(second_id, second_time, 0.7, 0.5, 0.38, 0.42, -3.0, second_clip)
           + [E.label(tags[1], 0.82, 0.2, 0.2, second_time + 0.2), E.loop(0.71, 0.55, 0.2, 0.22, second_time + 1.0, seed=3)])
    out += [E.caption(txt, 0.7, 0.82 + i * 0.06, 0.4, at, highlight=hl) for i, (txt, at, hl) in enumerate(notes)]
    return out


desk_compare.example(lambda: desk_compare(0, "footage", "painting", 1.8, first_clip=True))


@template("desk_then_now", "Desk: then and now", "desk",
          "Two prints side by side with mono tags and a coral arrow between them, under a headline: a mismatch.",
          duration=7.0, assets=("painting", "footage"), theme="editorial")
def desk_then_now(t, first_id, second_id, tags=("shaped here", "running here"),
                  title=("An evolutionary mismatch", 2.4, "mismatch"), first_clip=False, second_clip=False):
    """``title``: (text, time, highlight), or None."""
    out = (_desk_print(first_id, t, 0.25, 0.52, 0.34, 0.44, -2.0, first_clip) + [E.label(tags[0], 0.25, 0.82, 0.3, t + 0.3)]
           + _desk_print(second_id, t + 0.8, 0.75, 0.52, 0.3, 0.44, 2.0, second_clip)
           + [E.label(tags[1], 0.75, 0.82, 0.3, t + 1.0, highlight=tags[1]), E.arrow((0.45, 0.52), (0.57, 0.52), t + 1.4)])
    if title:
        out.append(text(title[0], "heading", 0.5, 0.14, 0.8, title[1], highlight=title[2]))
    return out


desk_then_now.example(lambda: desk_then_now(0, "painting", "footage", second_clip=True))


@template("desk_prints_grid", "Desk: four prints", "desk",
          "Up to four pictures dropping onto the desk in a loose 2x2, each with a mono label, each as it is named.",
          duration=7.0, assets=("footage", "painting", "footage-b", "painting-b"), theme="editorial")
def desk_prints_grid(t, items, clips=()):
    """``items``: [(asset_id, label, time)]; ``clips``: the asset ids that are video."""
    spots = [(0.27, 0.3, -2.0), (0.71, 0.29, 1.5), (0.29, 0.73, 1.0), (0.72, 0.72, -1.5)]
    out = []
    for (asset, name, at), (x, y, tilt) in zip(items, spots):
        out += _desk_print(asset, at, x, y, 0.34, 0.33, tilt, asset in clips) + [E.label(name, x, y + 0.215, 0.3, at + 0.2)]
    return out


desk_prints_grid.example(lambda: desk_prints_grid(0, [("footage", "homes", 0.0), ("painting", "salaries", 1.0),
                                                       ("footage-b", "possessions", 2.0), ("painting-b", "achievements", 3.0)],
                                                   clips=("footage", "footage-b")))


@template("desk_level", "Desk: level card", "desk",
          "A level opener on paper: LEVEL N in coral mono, the title large, and every level down the right with this one marked.",
          duration=6.0, theme="editorial")
def desk_level(t, number=1, title="The finish line that moves", kicker="today", stops=None, highlight="moves"):
    """``stops``: [(when, what)] for every level, in order."""
    stops = stops or [("Today", "the finish line moves"), ("Inside your head", "wanting vs liking"),
                      ("Tens of millennia ago", "a world that didn't care"), ("Then × now", "ancient mind, modern feed"),
                      ("The bottom", "two kinds of happiness")]
    return E.level_card(t, number, title, kicker, stops, highlight=highlight)


desk_level.example(lambda: desk_level(0))


@template("desk_map", "Desk: the map of levels", "desk",
          "The promise beat: a line on the left, every level listed down the right, the first and last marked as they're said.",
          duration=8.0, theme="editorial")
def desk_map(t, stops=None, tag="Five levels down", line=("Each level down, the reason gets older… and stranger.", 1.2,
                                                          "older… and stranger."), marks=((0, 3.0), (2, 4.5))):
    """``marks``: [(level index, time)] to light up; ``line``: (text, time, highlight)."""
    stops = stops or [("Today", "the finish line moves"), ("Inside your head", "wanting vs liking"),
                      ("Tens of millennia ago", "a world that didn't care"), ("Then × now", "ancient mind, modern feed"),
                      ("The bottom", "two kinds of happiness")]
    out = [E.label(tag, 0.28, 0.3, 0.46, t + 0.2, align="left", highlight=tag.split()[0] + " " + tag.split()[1]),
           text(line[0], "statement", 0.28, 0.46, 0.46, line[1], align="left", highlight=line[2])]
    out += E.journey(stops, t + 0.4, step=0.25)
    for k, (i, at) in enumerate(marks):
        out += E.journey_mark(i, at, stops, 2 + 2 * k)
    return out


desk_map.example(lambda: desk_map(0))


@template("desk_question", "Desk: the question", "desk",
          "A question on paper, big, in the grotesque, with a mono tag above; the open loop that carries a level.",
          duration=5.0, theme="editorial")
def desk_question(t, line="Why does wanting last longer than having?", highlight="than having?", kicker="The question"):
    return [E.label(kicker, 0.5, 0.36, 0.6, t + 0.2), text(line, "heading", 0.5, 0.52, 0.8, t + 0.45, highlight=highlight)]


desk_question.example(lambda: desk_question(0))


@template("desk_thought", "Desk: reflective lines", "desk",
          "One to three quiet lines in the serif, stacked down the middle of the paper, each as it is said.",
          duration=5.0, theme="editorial")
def desk_thought(t, lines=(("Nothing went wrong.", "", 0.2), ("You didn't lose a thing.", "lose a thing.", 1.6))):
    """``lines``: [(text, highlight, time)]."""
    n = len(lines)
    return [E.serif(txt, 0.5, 0.5 + (i - (n - 1) / 2) * 0.13, 0.8, at, highlight=hl) for i, (txt, hl, at) in enumerate(lines)]


desk_thought.example(lambda: desk_thought(0))


@template("desk_name_card", "Desk: name card", "desk",
          "A living researcher: their name large with a mono note and a coral rule. Never a photo.",
          duration=5.0, theme="editorial")
def desk_name_card(t, name="Kent Berridge & Terry Robinson", note="Neuroscientists  ·  the 1990s"):
    return E.name_card(t, name, note)


desk_name_card.example(lambda: desk_name_card(0))


@template("desk_curve", "Desk: curve diagram", "desk",
          "A coral curve draws on over an ink baseline, with a mono tag, a named headline and two notes on the curve.",
          duration=8.0, theme="editorial")
def desk_curve(t, tag="How a good change feels, over time", title=("Hedonic adaptation", 0.8, "adaptation"), draw_time=1.4,
               points=((0, 0.22), (0.18, 0.22), (0.2, 0.92), (0.3, 0.8), (0.45, 0.55), (0.62, 0.38), (0.8, 0.28), (1.0, 0.25)),
               notes=(("the new thing", 0.3, 0.3, 0.6, "the new thing"), ("the new normal", 0.78, 0.56, 3.2, "")), axis="time"):
    """``points``: (x, y) in 0-1 across the plot; ``notes``: [(text, x, y, seconds after the draw starts, highlight)]."""
    out = [E.label(tag, 0.5, 0.08, 0.7, t + 0.2),
           shape("line", 0.5, 0.82, 0.76, 0.006, t + 0.3, color="ink", fade_in=0.5, enter="none"),
           E.caption(axis, 0.86, 0.87, 0.1, t + 0.5), _desk_curve(points, draw_time)]
    if title:
        out.append(text(title[0], "heading", 0.5, 0.18, 0.7, title[1], highlight=title[2]))
    out += [E.caption(txt, x, y, 0.24, draw_time + after, highlight=hl) for txt, x, y, after, hl in notes]
    return out


desk_curve.example(lambda: desk_curve(0))


@template("desk_bars", "Desk: two bars", "desk",
          "Two labelled bars draw on, one long in cobalt, one short in coral: how badly you wanted it vs how much you enjoyed it.",
          duration=6.0, theme="editorial")
def desk_bars(t, tag="Two different experiences", rows=(("the waiting", 1.0, "cobalt", 0.4), ("the having", 0.18, "accent", 2.4)),
              note=("(a few seconds later… you were checking something else)", 3.3)):
    """``rows``: [(label, length 0-1, colour, time)]; ``note``: (text, time) or None."""
    out = [E.label(tag, 0.5, 0.22, 0.6, t + 0.2, highlight=tag.split()[-1] if len(tag.split()) > 1 else "")]
    for i, (name, frac, color, at) in enumerate(rows):
        y = 0.42 + i * 0.18
        w = round(0.6 * frac, 4)
        out += [text(name, "bold", 0.16, y, 0.26, at),
                shape("block", round(0.3 + w / 2, 4), y, w, 0.07, at + 0.2, color=color, reveal="draw",
                      fade_in=round(0.4 + 1.4 * frac, 2), enter="none")]
    if note:
        out.append(E.caption(note[0], 0.5, 0.8, 0.8, note[1]))
    return out


desk_bars.example(lambda: desk_bars(0))


@template("desk_two_boxes", "Desk: two systems", "desk",
          "Two framed boxes, cobalt and coral, each a name in the grotesque and a short note: two things we treat as one.",
          duration=6.0, theme="editorial")
def desk_two_boxes(t, tag="Two systems, one brain", left=("Wanting", "drives you to go and get it", 0.6),
                   right=("Liking", "the pleasure when you get it", 2.4)):
    """``left``/``right``: (name, note, time); the right one is the coral one."""
    out = [E.label(tag, 0.5, 0.2, 0.6, t + 0.2)]
    for x, (name, note, at), color in ((0.3, left, "cobalt"), (0.7, right, "accent")):
        out += [shape("frame", x, 0.52, 0.34, 0.4, at, color=color, fade_in=0.4, enter="none"),
                text(name, "heading", x, 0.45, 0.3, at + 0.2, highlight=name if color == "accent" else ""),
                E.caption(note, x, 0.6, 0.28, at + 0.5)]
    return out


desk_two_boxes.example(lambda: desk_two_boxes(0))


@template("desk_venn", "Desk: overlap", "desk",
          "Two soft circles, coral and cobalt, each named; captions say where they overlap and where they don't.",
          duration=6.0, theme="editorial")
def desk_venn(t, tag="What evolution favours", left=("feels the best", 0.5), right=("leaves children behind", 1.8),
              notes=(("sometimes these overlap", 3.0, ""), ("sometimes they don't", 4.0, "don't"))):
    """``left``/``right``: (name, time); ``notes``: [(text, time, highlight)], up to two."""
    out = [E.label(tag, 0.5, 0.12, 0.6, t + 0.1) if tag else None,
           shape("circle", 0.4, 0.5, 0.36, 0.64, left[1] - 0.2, color="accent", opacity=0.28, fade_in=0.5, enter="none"),
           text(left[0], "bold", 0.33, 0.5, 0.18, left[1]),
           shape("circle", 0.6, 0.5, 0.36, 0.64, right[1], color="cobalt", opacity=0.28, fade_in=0.5, enter="none"),
           text(right[0], "bold", 0.68, 0.5, 0.2, right[1] + 0.2)]
    out += [E.caption(txt, 0.5, 0.87 + i * 0.06, 0.4, at, highlight=hl) for i, (txt, at, hl) in enumerate(notes)]
    return [la for la in out if la]


desk_venn.example(lambda: desk_venn(0))


@template("desk_loop", "Desk: the loop", "desk",
          "Steps round a dashed ring, each lit with a coral dot as it is said, under a headline: a treadmill, a habit.",
          duration=8.0, theme="editorial")
def desk_loop(t, title=("The hedonic treadmill", 0.3, "treadmill"),
              steps=(("chase", 1.0), ("feel the rise", 2.2), ("adjust", 3.4), ("chase again", 4.6))):
    """``steps``: [(label, time)], clockwise from the top (three to six read best)."""
    out = [shape("ring", 0.5, 0.58, 0.26, 0.46, t + 0.5, color="mist", dashed=True, fade_in=0.6, enter="none"),
           shape("icon", 0.5, 0.56, 0.06, 0.1, t + 0.6, icon="loop", color="dim", reveal="draw", fade_in=1.0, enter="none")]
    if title:
        out.append(text(title[0], "heading", 0.5, 0.12, 0.7, title[1], highlight=title[2]))
    n = len(steps)
    for i, (name, at) in enumerate(steps):
        a = math.radians(-90 + i * 360 / n)
        x, y = 0.5 + 0.13 * math.cos(a), 0.58 + 0.23 * math.sin(a)
        lx, ly = 0.5 + 0.26 * math.cos(a), 0.58 + 0.3 * math.sin(a)
        out += [shape("circle", round(x, 4), round(y, 4), 0.016, 0.028, at, color="accent", fade_in=0.25, enter="none"),
                text(name, "bold", round(lx, 4), round(ly, 4), 0.22, at + 0.1, fade_in=0.3)]
    return out


desk_loop.example(lambda: desk_loop(0))


@template("desk_verdicts", "Desk: does / doesn't", "desk",
          "A job description read line by line: coral crosses for what it doesn't do, an ink tick for the one thing it does.",
          duration=8.0, theme="editorial")
def desk_verdicts(t, tag="Natural selection  ·  job description",
                  rows=(("plan ahead", False, 0.6), ("set goals", False, 1.8), ("make anyone happy", False, 3.0),
                        ("make traits that leave descendants more common", True, 4.4))):
    """``rows``: [(text, yes, time)]; up to five."""
    out = [E.label(tag, 0.5, 0.15, 0.7, t + 0.1, highlight=tag.split("·")[-1].strip())]
    for i, (what, yes, at) in enumerate(rows):
        y = 0.32 + i * 0.13
        out += [shape("icon", 0.2, y, 0.035, 0.06, at, icon="check" if yes else "cross", color="ink" if yes else "accent",
                      reveal="draw", fade_in=0.4, enter="none"),
                text(what, "bold" if yes else "statement", 0.55, y, 0.66, at + 0.1, align="left", highlight=what if yes else "")]
    return out


desk_verdicts.example(lambda: desk_verdicts(0))


@template("desk_cost_rows", "Desk: what it costs, what it buys", "desk",
          "Rows read one by one: a name, how it feels in grey, a coral arrow, and what it does in the serif.",
          duration=9.0, theme="editorial")
def desk_cost_rows(t, heads=("How it feels", "What it does"),
                   rows=(("Hunger", "unpleasant", "gets you fed", 0.5), ("Fear", "uncomfortable", "keeps you alive", 2.3),
                         ("Desire", "distracting", "leads to children", 4.1), ("Belonging", "exhausting", "was survival", 5.9))):
    """``rows``: [(name, how it feels, what it does, time)], up to four."""
    out = [E.label(heads[0], 0.45, 0.13, 0.3, t + 0.1), E.label(heads[1], 0.75, 0.13, 0.3, t + 0.1, highlight=heads[1])]
    for i, (name, feels, does, at) in enumerate(rows):
        y = 0.28 + i * 0.17
        out += [text(name, "bold", 0.17, y, 0.22, at), E.caption(feels, 0.45, y, 0.26, at + 0.3),
                E.arrow((0.55, y), (0.63, y), at + 0.8), text(does, "statement", 0.77, y, 0.3, at + 1.1, highlight=does)]
    return out


desk_cost_rows.example(lambda: desk_cost_rows(0))


@template("desk_crowds", "Desk: then a few, now everyone", "desk",
          "A small grid of ink dots beside a huge grey one where scattered dots turn coral: your comparison group, then and now.",
          duration=7.0, theme="editorial")
def desk_crowds(t, tag="Your comparison group", then=("Then: a few dozen.", 0.2), now=("Now: everyone.", 1.6, "everyone."),
                note=("everyone's best day, every day", 3.4)):
    """``then``: (text, time); ``now``: (text, time, highlight); ``note``: (text, time) or None."""
    marked = [i for i in range(56 * 24) if (i * 7919) % 37 == 0]
    out = [E.label(tag, 0.5, 0.1, 0.6, t + 0.1),
           text(then[0], "bold", 0.25, 0.2, 0.4, then[1]),
           shape("dotgrid", 0.25, 0.52, 0.26, 0.36, then[1] + 0.1, grid=(8, 5), color="ink", fade_in=0.5, enter="none"),
           text(now[0], "bold", 0.7, 0.2, 0.4, now[1], highlight=now[2]),
           shape("dotgrid", 0.7, 0.53, 0.46, 0.56, now[1] + 0.2, grid=(56, 24), color="dim", fade_in=1.6, enter="none"),
           shape("dotgrid", 0.7, 0.53, 0.46, 0.56, now[1] + 1.4, grid=(56, 24), color="accent", marked=marked, only_marked=True,
                 fade_in=1.0, enter="none")]
    if note:
        out.append(E.caption(note[0], 0.7, 0.88, 0.46, note[1]))
    return out


desk_crowds.example(lambda: desk_crowds(0))


@template("desk_stack", "Desk: stacked words", "desk",
          "A mono tag, then short lines in the grotesque stacked one under another as they're said; one marked in coral.",
          duration=7.0, theme="editorial")
def desk_stack(t, tag="One of the oldest features of being human",
               lines=(("to adapt.", 0.5), ("to want.", 1.6), ("to chase.", 2.6), ("to see new possibilities.", 3.6)), hot=1):
    """``lines``: [(text, time)], up to four; ``hot``: the index of the coral one (or None)."""
    out = [E.label(tag, 0.5, 0.2, 0.8, t + 0.1)]
    out += [text(w, "heading", 0.5, 0.36 + i * 0.13, 0.8, at, highlight=w if i == hot else "") for i, (w, at) in enumerate(lines)]
    return out


desk_stack.example(lambda: desk_stack(0))


@template("desk_columns", "Desk: three columns", "desk",
          "Up to three columns, each a mono tag over a line in the serif, as they're said: learning to tell things apart.",
          duration=7.0, theme="editorial")
def desk_columns(t, tag="Learning to tell the difference between",
                 cols=(("wanting", "what pulls at you", 0.6), ("liking", "what truly brings you joy", 2.0),
                       ("meaning", "what gives your life meaning", 3.4)), hot=2):
    """``cols``: [(tag, line, time)]; ``hot``: the index whose tag is coral (or None)."""
    out = [E.label(tag, 0.5, 0.2, 0.8, t + 0.2)]
    n = len(cols)
    for i, (name, line, at) in enumerate(cols):
        x = 0.5 + (i - (n - 1) / 2) * 0.3
        out += [text(name, "label", x, 0.4, 0.26, at, highlight=name if i == hot else ""), text(line, "statement", x, 0.55, 0.27, at + 0.2)]
    return out


desk_columns.example(lambda: desk_columns(0))


@template("desk_end", "Desk: your turn", "desk",
          "The closing question in the serif on the left, a print on the right, and a nudge to comment; holds under the end screen.",
          duration=9.0, assets=("painting",), theme="editorial")
def desk_end(t, asset_id, lines=(("What's one thing you wanted for years…", 0.6, ""),
                                 ("and then stopped noticing once you had it?", 2.2, "stopped noticing")),
             tag="Your turn", nudge="tell us in the comments", clip=False):
    """``lines``: [(text, time, highlight)], one or two; the nudge follows the first line."""
    out = _desk_print(asset_id, t, 0.78, 0.48, 0.26, 0.66, -2.0, clip) + [E.label(tag, 0.3, 0.26, 0.5, t + 0.2, align="left", highlight=tag)]
    out += [E.serif(txt, 0.33, 0.42 + i * 0.16, 0.56, at, align="left", highlight=hl) for i, (txt, at, hl) in enumerate(lines)]
    if nudge:
        out.append(E.caption(nudge, 0.3, 0.76, 0.5, lines[0][1] + 1.5, align="left"))
    return out


desk_end.example(lambda: desk_end(0, "painting"))


# =============================================================================================
# signal: "Paper & Signal", the look of the Video Editing Bible (Vol. 01), first used for "Who Do Institutions Really
# Serve?" (2026-11)
# =============================================================================================
# Paper 2 cards with the Ledger Rule across the top, Ink type in Big Shoulders Display (the words that must land) and
# Source Serif 4 italic (connectors, reflective lines), one signal red used only for the Reckoning Mark and one accent
# per card. Footage is graded (look="grade") and, at each plate's key moment, drops to black and white with only its reds
# kept (look="signal"). Every study or figure gets a Source Stamp. Needs ``"theme": "signal"`` in project.json.
# Times after ``t`` are scene seconds; pass ``clip=True`` for a video asset.

SIG_L = 0.07          # the 7% side margin (134 px at 1080p)
SIG_RULE_Y = 0.111    # the Ledger Rule at y = 120 px


def _sig_rule(t, index=None, total=6, dark=False):
    """The Ledger Rule: a thin rule with ticks, the wordmark top-left and the plate index top-right."""
    tone = "paper" if dark else "ink"
    out = [shape("ledger", 0.5, SIG_RULE_Y, 0.86, 0.03, t, color="dim" if dark else "stone", reveal="draw", fade_in=0.5,
                 enter="none"),
           text("RECKONING SELF", "label", SIG_L + 0.15, 0.082, 0.3, t + 0.1, align="left", text_scale=0.78, color=tone,
                fade_in=0.4, enter="none")]
    if index:
        out.append(text(f"{index:02d} / {total:02d}", "label", 0.89, 0.082, 0.1, t + 0.1, text_scale=0.78, color=tone,
                        fade_in=0.4, enter="none"))
    return out


def _sig_stamp(line, start, *, x=SIG_L, y=0.9, dark=False, width=0.8):
    """The Source Stamp: a small red tick, then 'Name, year…' in Source Serif italic, in the lower third."""
    return [shape("pen", x + 0.008, y - 0.004, 0.016, 0.03, start, mark="tick", color="accent", reveal="draw",
                  fade_in=0.3, enter="none"),
            text(line, "statement", x + 0.026 + width / 2, y, width, start + 0.15, align="left", text_scale=0.66,
                 color="paper" if dark else "ink", fade_in=0.35, enter="none")]


def _sig_pic(asset_id, start, *, clip=False, look="grade", zoom=(1.0, 1.04), drift=(0.0, 0.0), end=None, fade_in=0.0,
             motion=None, x=0.5, y=0.5, width=1.0, height=1.0, edge="none", opacity=1.0):
    """A picture or clip in its box with the bible's grade and a slow push (held footage: 100% -> 104%)."""
    kw = {"x": x, "y": y, "width": width, "max_height": height, "start": start, "fade_in": fade_in, "enter": "none",
          "zoom_from": zoom[0], "zoom_to": zoom[1], "drift_x": drift[0], "drift_y": drift[1], "look": look}
    if end is not None:
        kw["end"] = end
    if motion:
        kw["motion_start"], kw["motion_end"] = motion
    if opacity < 1:
        kw["opacity"] = opacity
    if clip:
        return {"kind": "video", "asset_id": asset_id, **kw}
    return {"kind": "image", "asset_id": asset_id, "edge": edge, "fit": "cover", **kw}


def _sig_mark(kind, x, y, w, h, start, *, color="accent", seed=4):
    """The Reckoning Mark: one marker-pen stroke drawn on in about 0.45 s, 0.2 s after the word lands."""
    return shape("pen", x, y, w, h, start + 0.2, mark=kind, color=color, seed=seed, reveal="draw", fade_in=0.45,
                 enter="none")


# Big Shoulders Display at weight 900 (the keyword slam): advance widths in em, measured from the bundled font.
_BS900 = {'A': .478, 'B': .473, 'C': .49, 'D': .495, 'E': .408, 'F': .406, 'G': .493, 'H': .485, 'I': .23, 'J': .452,
          'K': .497, 'L': .402, 'M': .745, 'N': .543, 'O': .497, 'P': .471, 'Q': .497, 'R': .477, 'S': .474, 'T': .419,
          'U': .487, 'V': .494, 'W': .8, 'X': .471, 'Y': .465, 'Z': .418, '0': .507, '1': .274, '2': .49, '3': .504,
          '4': .511, '5': .515, '6': .499, '7': .485, '8': .501, '9': .499, ' ': .22, '?': .48, '!': .25, '.': .25,
          ',': .251, "'": .203, '+': .536, '%': .682, '-': .446, ':': .25}
_BS_RENDER = 1.07     # rendered keyword vs the font's advance (measured on the 2026-11-20 preview, after its 1.03 push)
_BS_CAP = 0.86        # cap height of the slam, in ems (measured)
_BS_CAP_MID = 0.27    # the caps' centre sits this many ems above the text layer's y (measured)


def _sig_ring(word, x, y, start, *, scale=1.0, color="accent", seed=4):
    """The Reckoning Mark circled round a keyword set in the "title" style at (x, y): centred on the capitals (not
    the text box) and sized from the real letter widths so the loop clears every corner instead of cutting the word."""
    size = SIG_TITLE * scale                                         # font size as a fraction of frame height
    half_w = sum(_BS900.get(c, 0.48) for c in word.upper()) * size * _BS_RENDER * 9 / 16 / 2   # frame-width fraction
    half_h = _BS_CAP * size / 2 + 0.012
    rx = min(half_w * 1.18 + 0.03, max(0.42, half_w + 0.03))   # long words: taller, not off the frame
    ry = half_h / math.sqrt(1 - (half_w / rx) ** 2)                  # the ellipse passes outside the word's corners
    return _sig_mark("circle", x, round(y - _BS_CAP_MID * size, 4), round(2 * rx + 0.02, 4),
                     round(2 * ry + 0.02, 4), start, color=color, seed=seed)


SIG_TITLE = 1 / 4.9


_SIG_EM = {"title": 1 / 4.9, "heading": 1 / 9, "bold": 1 / 15}     # font size as a fraction of frame height
_SIG_ADV = {"title": 0.44, "heading": 0.42, "bold": 0.37}          # the renderer's wrap estimate, em per character


def _sig_true_width(line, style="title", scale=1.0):
    """How wide ``line`` really sets in Big Shoulders, as a frame-width fraction (from the measured letter widths)."""
    return sum(_BS900.get(c, 0.48) for c in line.upper()) * _SIG_EM[style] * scale * _BS_RENDER * 9 / 16


def _sig_fit(line, style="title", width=0.9, scale=1.0):
    """The largest text_scale (at most ``scale``) that keeps ``line`` on one line inside ``width``: it must both look
    narrower than the box and pass the renderer's own wrap estimate."""
    by_wrap = width * 16 / 9 / (_SIG_EM[style] * _SIG_ADV[style] * max(len(line), 1)) * 0.98
    by_eye = width * 0.97 / max(_sig_true_width(line, style), 1e-6)
    return round(min(scale, by_wrap, by_eye), 3)


def _sig_word_width(word, style="title", scale=1.0):
    """Roughly how wide ``word`` sets, as a frame fraction (Big Shoulders at the signal theme's sizes)."""
    size = {"title": 1 / 4.9, "heading": 1 / 9, "bold": 1 / 15}[style] * 1080 * scale
    adv = {"title": 0.44, "heading": 0.42, "bold": 0.37}[style]
    return len(word) * size * adv / 1920


@template("signal_ident", "Signal: ident", "signal",
          "The wordmark on Paper 2 while the Ledger Rule draws in under it: 2.5 s, identical in every video.",
          duration=3.0, theme="signal")
def signal_ident(t):
    return [shape("ledger", 0.5, 0.555, 0.86, 0.03, t, color="stone", reveal="draw", fade_in=0.5, enter="none"),
            text("RECKONING SELF", "label", 0.5, 0.49, 0.8, t + 0.15, text_scale=2.8, fade_in=0.5, enter="none")]


signal_ident.example(lambda: signal_ident(0))


@template("signal_card", "Signal: paper card", "signal",
          "M1: small connector words in the serif, then one huge keyword in Big Shoulders, with the Reckoning Mark under it.",
          duration=6.0, theme="signal")
def signal_card(t, connectors=(("somewhere in all that activity,", 0.3), ("the patient became an", 1.2)),
                keyword=("AFTERTHOUGHT", 2.0), mark="underline", index=1, rule=True, accent=""):
    """``connectors``: [(text, time)], up to two; ``keyword``: (TEXT, time); ``mark``: underline, circle, strike or None;
    ``accent``: one connector word to set in red instead of marking the keyword."""
    out = _sig_rule(t, index) if rule else []
    n = len(connectors)
    for i, (line, at) in enumerate(connectors):
        out.append(text(line, "statement", 0.5, 0.33 + i * 0.085 - (n - 1) * 0.04, 0.84, at, highlight=accent,
                        color="dim" if i == 0 and n > 1 else "ink", fade_in=0.3))
    word, at = keyword
    # A keyword too long for one line is set smaller instead of wrapping: a second line would grow up into the
    # connectors and leave the underline cutting through it (2026-12-04 review).
    s = _sig_fit(word, "title", 0.9)
    out.append(text(word, "title", 0.5, 0.6, 0.9, at, fade_in=0.25, zoom_from=1.0, zoom_to=1.03, text_scale=s))
    if mark:
        w = min(_sig_true_width(word, "title", s), 0.86)
        if mark == "circle":
            out.append(_sig_ring(word, 0.5, 0.6, at, scale=s))
        elif mark == "underline":
            out.append(_sig_mark(mark, 0.5, round(0.6 + 0.135 * s, 4), w, 0.05, at))
        else:   # strike: through the middle of the capitals, not the text box
            out.append(_sig_mark(mark, 0.5, round(0.6 - _BS_CAP_MID * SIG_TITLE * s, 4), w * 1.04, 0.06, at))
    return out


signal_card.example(lambda: signal_card(0))


@template("signal_ink_card", "Signal: ink card", "signal",
          "M2: the paper card inverted, for heavier lines (loss, risk, fear): Paper type on Ink, the mark in brighter red.",
          duration=6.0, theme="signal")
def signal_ink_card(t, lines=(("Because then it isn't only failing its purpose.", 0.3, ""),
                              ("It may be protecting itself from the very people it was created to serve.", 1.8,
                               "protecting itself")), index=6):
    """``lines``: [(text, time, highlight)] in the serif, centred."""
    out = [shape("block", 0.5, 0.5, 1.2, 1.3, t, color="ink", fade_in=0.0, enter="none")] + _sig_rule(t, index, dark=True)
    n = len(lines)
    for i, (line, at, hl) in enumerate(lines):
        out.append(text(line, "statement", 0.5, 0.48 + (i - (n - 1) / 2) * 0.13, 0.78, at, highlight=hl, color="paper",
                        fade_in=0.35))
    return out


signal_ink_card.example(lambda: signal_ink_card(0))


@template("signal_plate", "Signal: plate title", "signal",
          "A chapter opens: graded archive footage, PLATE NN in red, the plate's name huge in Paper, a serif line, a stamp.",
          duration=6.0, assets=("painting",), theme="signal")
def signal_plate(t, asset_id, number=1, title="THE WAITING ROOM", sub="where the patient becomes an afterthought",
                 stamp="Russell Lee, hospital waiting room, Kentucky, 1946", total=6, clip=False):
    out = [_sig_pic(asset_id, t, clip=clip, zoom=(1.0, 1.05)),
           shape("block", 0.5, 0.5, 1.2, 1.3, t, color="ink", opacity=0.45, fade_in=0.0, enter="none"),
           shape("shade", 0.35, 0.72, 0.9, 0.7, t, fade_in=0.0, enter="none")]
    out += _sig_rule(t, number, total, dark=True)
    out += [text(f"PLATE {number:02d}", "label", SIG_L + 0.2, 0.47, 0.4, t + 0.3, align="left", highlight=f"PLATE {number:02d}",
                 color="paper", text_scale=1.5),
            text(title, "heading", SIG_L + 0.42, 0.635, 0.84, t + 0.5, align="left", color="paper",
                 text_scale=_sig_fit(title, "heading", 0.84, 1.5)),
            text(sub, "statement", SIG_L + 0.4, 0.76, 0.8, t + 0.9, align="left", color="paper")]
    if stamp:
        out += _sig_stamp(stamp, t + 1.2, dark=True)
    return out


signal_plate.example(lambda: signal_plate(0, "painting"))


@template("signal_window", "Signal: window on paper", "signal",
          "M8: footage in a rounded window on Paper 2, with short words landing one per beat beside it; the last struck out.",
          duration=7.0, assets=("footage",), theme="signal")
def signal_window(t, asset_id, words=(("REGISTRATION.", 0.6), ("APPROVALS.", 1.4), ("FORMS.", 2.2),
                                      ("ANOTHER DEPARTMENT.", 3.0)), note=("everyone following a procedure", 4.0),
                  strike_last=True, index=1, clip=False):
    """``words``: [(TEXT, time)], up to four; ``note``: (text, time) or None."""
    out = _sig_rule(t, index)
    out += [shape("shadowbox", 0.33, 0.54, 0.6, 0.72, t, fade_in=0.3, enter="none"),
            _sig_pic(asset_id, t, clip=clip, x=0.33, y=0.52, width=0.51, height=0.59, edge="rounded", fade_in=0.3,
                     zoom=(0.94, 1.0), motion=(t, t + 0.4)) | {"motion_ease": True}]
    for i, (w, at) in enumerate(words):
        out.append(text(w, "bold", 0.62 + 0.18, 0.33 + i * 0.11, 0.36, at, align="left", text_scale=1.15, fade_in=0.2))
    if strike_last and words:
        w, at = words[-1]
        ww = _sig_word_width(w, "bold", 1.15)
        out.append(_sig_mark("strike", 0.62 + ww / 2 + 0.005, 0.33 + (len(words) - 1) * 0.11, ww + 0.02, 0.05, at + 0.5))
    if note:
        out.append(text(note[0], "statement", 0.62 + 0.17, 0.8, 0.34, note[1], align="left", color="dim"))
    return out


signal_window.example(lambda: signal_window(0, "footage", clip=True))


@template("signal_numeral", "Signal: numeral slam", "signal",
          "M6: one number counts up and settles, a serif label under it, a red circle drawn round it, and its Source Stamp.",
          duration=6.0, theme="signal")
def signal_numeral(t, value=700, suffix="+", label="sub-postmasters prosecuted on Horizon evidence",
                   stamp="Criminal Cases Review Commission", dark=True, index=3, steps=9, count=0.6):
    """Counts from 0 to ``value`` over ``count`` seconds (eased), then holds. ``dark``: on an Ink card."""
    out = ([shape("block", 0.5, 0.5, 1.2, 1.3, t, color="ink", fade_in=0.0, enter="none")] if dark else [])
    out += _sig_rule(t, index, dark=dark)
    tone = "paper" if dark else "ink"
    for k in range(1, steps + 1):
        f = k / steps
        v = round(value * (1 - (1 - f) ** 3))
        a = t + 0.3 + count * (k - 1) / steps
        last = k == steps
        out.append(text(f"{v:,}{suffix if last else ''}", "title", 0.5, 0.47, 0.8, a, color=tone, fade_in=0.0, enter="none",
                        **({} if last else {"end": round(a + count / steps, 3), "fade_out": 0.0}),
                        **({"zoom_from": 1.08, "zoom_to": 1.0, "motion_start": a, "motion_end": a + 0.16} if last else {})))
    land = t + 0.3 + count
    out.append(_sig_ring(f"{value:,}{suffix}", 0.5, 0.47, land + 0.04))
    out.append(text(label, "statement", 0.5, 0.68, 0.8, land + 0.2, color=tone))
    if stamp:
        out += _sig_stamp(stamp, land + 0.6, dark=dark)
    return out


signal_numeral.example(lambda: signal_numeral(0))


@template("signal_word_swap", "Signal: word swap", "signal",
          "M11: a fixed line with one changing word; each new word slides in as the last slides out.",
          duration=7.0, theme="signal")
def signal_word_swap(t, before=("when a measure becomes a target,", 0.2),
                     words=(("EXAM SCORES", 1.2), ("TASKS DONE", 2.6), ("WAITING TIMES", 4.0)),
                     after=("stop telling you the truth.", 5.0), stamp="Goodhart, 1975 · wording by Marilyn Strathern, 1997",
                     index=4):
    out = _sig_rule(t, index)
    if before:
        out.append(text(before[0], "statement", 0.5, 0.32, 0.84, before[1], color="dim"))
    for i, (w, at) in enumerate(words):
        last = i == len(words) - 1
        kw = {} if last else {"end": words[i + 1][1], "fade_out": 0.2}
        out.append(text(w, "heading", 0.5, 0.52, 0.9, at, text_scale=1.4, enter="slide_left", fade_in=0.25, **kw))
    if words:
        w, at = words[-1]
        out.append(_sig_mark("underline", 0.5, 0.62, _sig_word_width(w, "heading", 1.4), 0.04, at + 0.3))
    if after:
        out.append(text(after[0], "statement", 0.5, 0.72, 0.84, after[1]))
    if stamp:
        out += _sig_stamp(stamp, t + 0.6)
    return out


signal_word_swap.example(lambda: signal_word_swap(0))


@template("signal_split", "Signal: split comparison", "signal",
          "M13: a window of footage beside an Ink panel with the other side's words; each side labelled like a Source Stamp.",
          duration=7.0, assets=("painting",), theme="signal")
def signal_split(t, asset_id, question=("who had to prove it?", 0.2, "prove it"), right=("THE SYSTEM IS WRONG.", 1.6),
                 right_note="what they kept saying, for years", left_stamp="Horizon, Post Office accounts (Fujitsu)",
                 right_stamp="Sub-postmasters, concerns public from 2009", index=3, clip=False):
    out = _sig_rule(t, index)
    out.append(text(question[0], "statement", 0.5, 0.21, 0.8, question[1], highlight=question[2], color="dim"))
    out += [shape("shadowbox", 0.28, 0.54, 0.46, 0.6, t + 0.3, fade_in=0.3, enter="none"),
            _sig_pic(asset_id, t + 0.3, clip=clip, x=0.28, y=0.52, width=0.4, height=0.48, edge="rounded", fade_in=0.3),
            shape("block", 0.72, 0.52, 0.4, 0.48, right[1], color="ink", fade_in=0.3, enter="none"),
            text(right[0], "heading", 0.72, 0.5, 0.34, right[1] + 0.2, color="paper", text_scale=1.1),
            text(right_note, "statement", 0.72, 0.66, 0.34, right[1] + 0.6, color="paper", text_scale=0.75)]
    out += _sig_stamp(left_stamp, t + 0.8, x=0.08, y=0.84, width=0.4)
    out += _sig_stamp(right_stamp, right[1] + 0.8, x=0.52, y=0.84, width=0.44)
    return out


signal_split.example(lambda: signal_split(0, "painting"))


@template("signal_limit", "Signal: the honest part", "signal",
          "M5: what the evidence can't show. No Ledger Rule, generous space, quiet serif lines, one bracket mark.",
          duration=7.0, theme="signal")
def signal_limit(t, lines=(("Three stories aren't proof that every institution fails.", 0.5),
                           ("Many work. Many people inside them care.", 2.2),
                           ("What these cases show is a pattern of incentives, not a law of nature.", 4.0))):
    out = [text("THE HONEST PART", "label", SIG_L + 0.15, 0.2, 0.3, t + 0.1, align="left", color="dim")]
    n = len(lines)
    for i, (line, at) in enumerate(lines):
        out.append(text(line, "statement", SIG_L + 0.44, 0.4 + i * 0.16, 0.86, at, align="left", color="dim",
                        text_scale=1.05))
    out.append(_sig_mark("bracket", SIG_L - 0.012, 0.4 + (n - 1) * 0.08, 0.016, 0.08 + n * 0.16, lines[-1][1]))
    return out


signal_limit.example(lambda: signal_limit(0))


@template("signal_pass", "Signal: signal pass", "signal",
          "At a plate's key moment the footage drops to black and white over 6 frames and only its reds stay in colour.",
          duration=6.0, assets=("painting",), theme="signal")
def signal_pass(t, asset_id, drop=1.2, line=("the machinery keeps running", 2.0, "running"), clip=False, hold=6.0):
    """``drop``: seconds into the beat when the colour drains; ``line``: (text, time, highlight) or None."""
    motion = (t, t + hold)
    out = [_sig_pic(asset_id, t, clip=clip, look="grade", motion=motion),
           _sig_pic(asset_id, t + drop, clip=clip, look="signal", motion=motion, fade_in=0.24)]
    if line:
        out += [shape("scrim", 0.5, 0.8, 1.0, 0.4, t + drop, fade_in=0.3, enter="none"),
                text(line[0], "bold", 0.5, 0.86, 0.8, line[1], highlight=line[2], color="paper", text_scale=1.1)]
    return out


signal_pass.example(lambda: signal_pass(0, "painting"))


@template("signal_reading_room", "Signal: the Reading Room", "signal",
          "M3: the channel's study, a framed screen on its wall playing archival footage, a caption pill under the screen.",
          duration=8.0, assets=("painting", "footage"), theme="signal")
def signal_reading_room(t, room_id, screen_id, screen=(0.5, 0.4, 0.27, 0.27), caption=("a hearing, 1919", 1.0),
                        screen_clip=True, framing=1.0):
    """``screen``: (x, y, width, height) of the screen in the room (frame fractions at ``framing`` = 1); ``framing``:
    1 for the wide shot, 1.6 for medium on the screen, 2.4 close: the room is enlarged about the screen."""
    x, y, w, h = screen
    k = framing
    rx, ry = 0.5 + (0.5 - x) * (k - 1), 0.5 + (0.5 - y) * (k - 1)   # keep the screen centred as the room grows
    out = [_sig_pic(room_id, t, x=rx, y=ry, width=k, height=k, zoom=(1.0, 1.0)),
           shape("glow", 0.5 if k > 1 else x, 0.5 if k > 1 else y, w * k * 1.6, h * k * 1.6, t, color="ink",
                 opacity=0.35, fade_in=0.0, enter="none"),
           shape("block", 0.5 if k > 1 else x, 0.5 if k > 1 else y, w * k * 1.07, h * k * 1.1, t, color="ink",
                 fade_in=0.0, enter="none"),
           _sig_pic(screen_id, t, clip=screen_clip, x=0.5 if k > 1 else x, y=0.5 if k > 1 else y, width=w * k,
                    height=h * k, zoom=(1.0, 1.04))]
    if caption:
        cy = (0.5 if k > 1 else y) + h * k / 2 + 0.09
        out += [shape("block", 0.5 if k > 1 else x, cy, min(0.8, len(caption[0]) * 0.016 + 0.06), 0.085, caption[1],
                      color="ink", opacity=0.7, fade_in=0.25, enter="none"),
                text(caption[0], "caption", 0.5 if k > 1 else x, cy, 0.8, caption[1] + 0.05, color="paper", text_scale=1.2,
                     fade_in=0.25, enter="none")]
    return out


signal_reading_room.example(lambda: signal_reading_room(0, "painting", "footage"))


@template("signal_proof", "Signal: paper proof", "signal",
          "M14: a study's real title page on a tilted sheet, slowly drifting, with a red highlighter drawing over the key line.",
          duration=7.0, assets=("document",), theme="signal")
def signal_proof(t, page_id, line_y=0.52, stamp="Rashmi Sharma, Organisation Through Neglect · CPR, 2023", index=2):
    """``line_y``: where the key line sits on the frame (the highlighter's centre)."""
    out = _sig_rule(t, index)
    out += [shape("shadowbox", 0.6, 0.55, 0.42, 0.95, t, rotate_from=-8, rotate_to=-8, fade_in=0.3, enter="none"),
            {"kind": "image", "asset_id": page_id, "x": 0.6, "y": 0.53, "width": 0.36, "max_height": 0.86, "start": t,
             "fit": "contain", "edge": "none", "border": True, "rotate_from": -9, "rotate_to": -8, "drift_y": -0.01,
             "fade_in": 0.3, "enter": "none"},
            shape("marker", 0.6, line_y, 0.32, 0.045, t + 1.2, color="accent", opacity=0.3, rotate_from=-8, rotate_to=-8,
                  reveal="draw", fade_in=0.6, enter="none")]
    if stamp:
        out += _sig_stamp(stamp, t + 0.8, width=0.5)
    return out


signal_proof.example(lambda: signal_proof(0, "document"))


@template("signal_montage", "Signal: archival montage", "signal",
          "M4: a burst of graded shots about a second each, cut on the stressed words, one word each; the last one holds.",
          duration=7.0, assets=("painting", "painting-b", "footage"), theme="signal")
def signal_montage(t, items, hold=2.5):
    """``items``: [(asset_id, WORD, time, clip)]; each shot lasts until the next, the last for ``hold`` seconds."""
    out = []
    for i, (asset, word, at, clip) in enumerate(items):
        last = i == len(items) - 1
        end = None if last else items[i + 1][2]
        pic = _sig_pic(asset, at, clip=clip, zoom=(1.0, 1.04) if i % 2 else (1.04, 1.0), end=end)
        if not last:
            pic["fade_out"] = 0.0
        out.append(pic)
        if word:
            out.append(shape("scrim", 0.5, 0.72, 1.0, 0.56, at, fade_in=0.0, enter="none", **({"end": end} if end else {})))
            out.append(text(word, "bold", 0.5, 0.82, 0.8, at + 0.05, color="paper", text_scale=1.4, fade_in=0.15,
                            enter="none", **({"end": end, "fade_out": 0.0} if end else {})))
    return out


signal_montage.example(lambda: signal_montage(0, [("painting", "FILES.", 0.0, False), ("painting-b", "COUNTERS.", 1.0, False),
                                                  ("footage", "HEARINGS.", 2.0, True), ("painting", "COMMITTEES.", 3.0, False)]))


@template("signal_layers", "Signal: layers diagram", "signal",
          "M7: an old base in Ink with a red circle, newer layers stacking on top as they are named: built for one job, asked for another.",
          duration=8.0, theme="signal")
def signal_layers(t, base=("REVENUE · ORDER · CONTROL", "the district machinery, built under colonial rule", 0.4),
                  layers=(("EDUCATION", 2.0), ("HEALTHCARE", 2.6), ("WELFARE", 3.2), ("DEVELOPMENT", 3.8)),
                  added="added after 1947", verdict=("never redesigned", 5.0), index=2,
                  stamp="Rashmi Sharma, The India Forum, 2022"):
    cx = 0.43     # the stack sits left of centre, leaving room for the verdict beside the circled base
    out = _sig_rule(t, index)
    name, note, at = base
    out += [shape("frame", cx, 0.7, 0.44, 0.12, at, color="ink", fade_in=0.3, enter="none"),
            text(name, "bold", cx, 0.7, 0.42, at + 0.1, fade_in=0.3),
            text(note, "statement", cx, 0.84, 0.6, at + 0.4, color="dim", text_scale=0.7)]
    for i, (w, wat) in enumerate(layers):
        off = (-1) ** i * (0.01 + 0.004 * i)
        y = 0.6 - i * 0.095
        out += [shape("frame", cx + off, y, 0.34, 0.08, wat, color="stone", fade_in=0.25),
                text(w, "caption", cx + off, y, 0.32, wat + 0.05, color="dim", fade_in=0.25)]
    if added and layers:
        out.append(text(added, "statement", 0.76, 0.3, 0.3, layers[0][1], color="dim", text_scale=0.75))
    if verdict:
        out += [_sig_mark("circle", cx, 0.7, 0.62, 0.18, verdict[1]),   # wide and flat: clears the frame, not the layer above
                text(verdict[0], "statement", 0.86, 0.7, 0.24, verdict[1] + 0.2, highlight="never")]
    if stamp:
        out += _sig_stamp(stamp, t + 1.0)
    return out


signal_layers.example(lambda: signal_layers(0))


@template("signal_bars", "Signal: reported vs found", "signal",
          "M7: two figures as bars drawing on: what was reported in Ink, what was found in red, with the gap named.",
          duration=7.0, theme="signal")
def signal_bars(t, title=("the number that replaced the patient", 0.2, "patient"),
                rows=(("reported", 24, "days", 1.0), ("found", 115, "days", 2.4)), gap=("the gap you live in", 3.6),
                stamp="VA Office of Inspector General, interim report, May 2014, p. 5", index=4, pill=True):
    """``rows``: [(label, value, unit, time)]; the last row is the red one. Bars scale to the largest value."""
    out = _sig_rule(t, index)
    out.append(text(title[0], "statement", SIG_L + 0.4, 0.24, 0.8, title[1], highlight=title[2], align="left"))
    top = max(v for _, v, _, _ in rows) or 1
    for i, (label, v, unit, at) in enumerate(rows):
        last = i == len(rows) - 1
        y = 0.42 + i * 0.17
        wbar = 0.46 * v / top
        out += [text(label, "caption", SIG_L + 0.08, y, 0.16, at, align="left", color="dim"),
                shape("block", 0.24 + wbar / 2, y, wbar, 0.08, at + 0.1, color="accent" if last else "ink", reveal="draw",
                      fade_in=0.4 + 1.2 * v / top, enter="none"),
                text(f"{v} {unit}", "heading", 0.24 + wbar + 0.17, y, 0.32, at + 0.3 + 1.2 * v / top, align="left",
                     highlight=f"{v} {unit}" if last else "")]
    if gap:
        out.append(text(gap[0], "statement", 0.5, 0.78, 0.6, gap[1], color="dim"))
    if pill:
        out += [shape("block", 0.82, 0.18, 0.2, 0.05, t + 0.5, color="ink", fade_in=0.2, enter="none", end=t + 4.5),
                text("SOURCES IN THE DESCRIPTION", "label", 0.82, 0.18, 0.2, t + 0.55, color="paper", text_scale=0.62,
                     fade_in=0.2, enter="none", end=t + 4.5)]
    if stamp:
        out += _sig_stamp(stamp, t + 0.8)
    return out


signal_bars.example(lambda: signal_bars(0))


@template("signal_end", "Signal: end card", "signal",
          "M15: the closing question in the serif, the wordmark, the Reading Room faint behind, and room left for the end screen.",
          duration=9.0, assets=("painting",), theme="signal")
def signal_end(t, bg_id, lines=(("If this institution disappeared tomorrow,", 0.4, ""),
                                ("what would society actually lose?", 1.4, "lose")),
               nudge=("leave a comment", 3.0), total=6):
    out = [_sig_pic(bg_id, t, opacity=0.2, zoom=(1.0, 1.03))] + _sig_rule(t, total, total)
    for i, (line, at, hl) in enumerate(lines):
        out.append(text(line, "statement", SIG_L + 0.42, 0.28 + i * 0.08, 0.84, at, highlight=hl, align="left"))
    if nudge:
        out.append(text(nudge[0], "statement", SIG_L + 0.42, 0.28 + len(lines) * 0.08 + 0.02, 0.84, nudge[1], align="left",
                        color="dim", text_scale=0.75))
    out.append(text("RECKONING SELF", "label", 0.82, 0.9, 0.3, t + 0.6, text_scale=1.3))
    return out


signal_end.example(lambda: signal_end(0, "painting"))



# =============================================================================================
# vellum: "The Vellum", first used for "You Might Not Be Who You Think You Are" (2026-11). Translucent sheets of
# tracing paper on deep indigo, fine gold line work, cream Cormorant Garamond, one colour per layer of the self
# (ochre physical, rose astral, gold mental, sky causal). Archive pictures are printed as a duotone (look="duotone"),
# footage is cooled (look="night"), line drawings turn to gold (look="goldline"). Its signature moves: the stacked
# sheets, the peel (a sheet folds back to show the layer beneath), the nested rings, the gold "I", and the honesty
# stamp "TRADITION, NOT EVIDENCE". Needs ``"theme": "vellum"`` (indigo) or ``"vellum_light"`` (warm paper) in project.json.
# =============================================================================================

VEL_L = 0.0625   # left margin (120 px at 1080p)
VEL_LAYERS = {"physical": "ochre", "astral": "rose", "mental": "gold", "causal": "sky"}


def _vel_chrome(t, chapter="", index=None):
    """Frame furniture: the wordmark top-left, the chapter top-right, a gold rule with ticks."""
    out = [shape("ledger", 0.5, 0.085, 0.875, 0.02, t, color="stone", reveal="draw", fade_in=0.5, enter="none"),
           text("RECKONING SELF", "label", VEL_L + 0.15, 0.062, 0.3, t + 0.1, align="left", color="accent",
                fade_in=0.4, enter="none")]
    if chapter:
        right = chapter.upper() + (f"  ·  {index:02d}" if index is not None else "")
        out.append(text(right, "label", 0.75, 0.062, 0.375, t + 0.1, color="accent", fade_in=0.4, enter="none",
                        text_scale=0.95))
    return out


def _vel_credit(line, start, *, x=VEL_L, y=0.935, width=0.86):
    """A source line: a small gold tick, then the credit in the italic."""
    return [shape("pen", x + 0.006, y - 0.004, 0.012, 0.024, start, mark="tick", color="accent", reveal="draw",
                  fade_in=0.3, enter="none"),
            text(line, "caption", x + 0.02 + width / 2, y, width, start + 0.15, align="left", fade_in=0.35, enter="none")]


def _vel_stamp(start, *, x=0.76, y=0.8, line="TRADITION, NOT EVIDENCE"):
    """The honesty mark, boxed in gold, whenever a claim comes from a tradition rather than from evidence."""
    w = len(line) * 0.0175 + 0.05
    return [shape("frame", x, y, w, 0.06, start, color="accent", fade_in=0.3, enter="none"),
            text(line, "label", x, y + 0.005, w + 0.1, start + 0.1, color="accent", fade_in=0.3, enter="none",
                 text_scale=1.35)]


def _vel_sheet(x, y, w, h, start, *, color="paper", peel=0.0, end=None, fade_in=0.45, **kw):
    """A sheet of vellum (the shadow sits inside the box's right and bottom edge)."""
    out = shape("sheet", x, y, w, h, start, color=color, peel=peel, fade_in=fade_in, enter="none", **kw)
    if end is not None:
        out["end"] = end
    return out


def _vel_pic(asset_id, start, *, clip=False, look=None, x=0.5, y=0.5, width=1.0, height=1.0, fit="contain",
             zoom=(1.0, 1.04), fade_in=0.4, end=None, **kw):
    """A picture (duotone) or clip (night) in its box, with a slow push."""
    look = look or ("night" if clip else "duotone")
    layer = {"kind": "video" if clip else "image", "asset_id": asset_id, "x": x, "y": y, "width": width,
             "max_height": height, "start": start, "fade_in": fade_in, "enter": "none", "zoom_from": zoom[0],
             "zoom_to": zoom[1], "look": look, **kw}
    if not clip:
        layer.update(fit=fit, edge="none")
    if end is not None:
        layer["end"] = end
    return layer


def _vel_dark(layers, t):
    """Drop a beat to indigo on the light Vellum: an indigo ground, and every layer drawn in the dark palette."""
    return ([shape("block", 0.5, 0.5, 1.2, 1.3, t, color="night", fade_in=0.4, enter="none", on_dark=True)]
            + [{**la, "on_dark": True} for la in layers])


@template("vellum_ident", "Vellum: ident", "vellum",
          "The wordmark in gold on indigo while a gold rule draws in under it: 2.5 s, the same in every video.",
          duration=3.0, theme="vellum")
def vellum_ident(t):
    return [shape("ledger", 0.5, 0.555, 0.6, 0.02, t, color="stone", reveal="draw", fade_in=0.5, enter="none"),
            text("RECKONING SELF", "label", 0.5, 0.49, 0.8, t + 0.15, color="accent", text_scale=2.6, fade_in=0.5,
                 enter="none")]


vellum_ident.example(lambda: vellum_ident(0))


@template("vellum_word_i", "Vellum: the word I", "vellum",
          "Sheets stack one per spoken line ('I am tired', 'I am angry'...), each half covering the last, then one gold I.",
          duration=8.0, theme="vellum")
def vellum_word_i(t, lines=(("I am tired.", 0.3), ("I am angry.", 1.1), ("I am thinking.", 1.9), ("I am growing older.", 2.7)),
                  i_at=3.6, subtitle=("the same small word, for a body, a feeling, a thought, a life", 4.4), dark=False):
    # Each sheet steps down by a full line, so every line sits in its own strip along the top of its sheet, above the
    # next sheet's edge: no sheet edge ever crosses a word.
    out, n = [], len(lines)
    step_x, step_y = 0.05, 0.085
    for k, (line, at) in enumerate(lines):
        dx, dy = (k - (n - 1) / 2) * step_x, (k - (n - 1) / 2) * step_y
        cx, cy, w, h = 0.427 + dx, 0.48 + dy, 0.417, 0.42
        out += [_vel_sheet(cx, cy, w, h, at - 0.15, color="paper", opacity=0.55 + 0.1 * k),
                text(line, "statement", cx - w / 2 + 0.2, cy - h / 2 + step_y / 2, 0.36, at, align="left",
                     fade_in=0.3)]
    if i_at is not None:
        out.append(text("I", "title", 0.8, 0.52, 0.2, i_at, color="accent", text_scale=1.9, fade_in=0.5,
                        zoom_from=1.04, zoom_to=1.0))
    if subtitle:
        out.append(text(subtitle[0], "statement", 0.5, 0.9, 0.8, subtitle[1], fade_in=0.4, text_scale=0.8))
    return _vel_dark(out, t) if dark else out


vellum_word_i.example(lambda: vellum_word_i(0))


@template("vellum_rings", "Vellum: nested rings", "vellum",
          "A layered model drawn as nested rings, one named per beat in its colour, each glossed in a column on the right.",
          duration=9.0, theme="vellum")
def vellum_rings(t, rings=(("PHYSICAL", "to act", "sensations · actions", "ochre", 0.4),
                           ("ASTRAL", "to feel", "emotions · desires", "rose", 1.4),
                           ("MENTAL", "to think", "concrete thought · abstract ideals", "gold", 2.4),
                           ("CAUSAL", "to evolve", "the permanent vehicle, it says", "sky", 3.4)),
                 centre=("", 4.2), chapter="The Vehicles of the Soul", index=1, stamp=4.6,
                 credit="after C. Jinarajadasa, First Principles of Theosophy, 1921, Fig. 28 (redrawn)"):
    """``rings``: outermost first, (NAME, verb, note, colour, time); verb or note may be empty."""
    out = _vel_chrome(t, chapter, index)
    n = len(rings)
    cx, cy, rx0, ry0 = 0.4, 0.55, 0.3, 0.355
    step_x, step_y = (rx0 - 0.06) / n, (ry0 - 0.07) / n
    for k, (name, verb, note, color, at) in enumerate(rings):
        rx, ry = rx0 - k * step_x, ry0 - k * step_y
        out += [shape("oval", cx, cy, 2 * rx, 2 * ry, at, color=color, fade_in=0.5, enter="none"),
                text(name, "label", cx, cy - ry + 0.035, 0.3, at + 0.1, color=color, text_scale=1.2, fade_in=0.4)]
        gy = 0.2 + k * (0.58 / max(n - 1, 1)) if n > 1 else 0.5
        if verb:
            out.append(text(verb, "statement", 0.76 + 0.11, gy, 0.22, at + 0.2, align="left", color=color, fade_in=0.4))
        if note:
            out.append(text(note, "caption", 0.76 + 0.11, gy + 0.062, 0.22, at + 0.3, align="left", fade_in=0.4))
    out.append(shape("circle", cx, cy, 0.012, 0.0213, rings[-1][4] + 0.4, color="accent", fade_in=0.3, enter="none"))
    if centre and centre[0]:
        out.append(text(centre[0], "caption", cx, cy + 0.05, 0.3, centre[1], color="accent", fade_in=0.4))
    if stamp is not None:
        out += _vel_stamp(t + stamp, x=0.4, y=0.135)
    if credit:
        out += _vel_credit(credit, t + 0.8)
    return out


vellum_rings.example(lambda: vellum_rings(0))


@template("vellum_peel", "Vellum: the peel", "vellum",
          "A picture on a tinted sheet; its corner folds back to show the next layer underneath. The layer's name lands.",
          duration=8.0, assets=("painting", "painting-b"), theme="vellum")
def vellum_peel(t, asset_id, under_id, name="PHYSICAL", verb="the vehicle to act", note="", color="ochre", peel_at=2.5,
                chapter="The Physical Body", index=2, clip=False, under_clip=False, under_look=None, credit=""):
    out = _vel_chrome(t, chapter, index)
    out += [_vel_pic(under_id, t, clip=under_clip, look=under_look, x=0.667, y=0.435, width=0.396, height=0.52,
                     opacity=0.8),
            _vel_sheet(0.328, 0.512, 0.448, 0.73, t, color=color, end=t + peel_at, fade_out=0.15),
            _vel_sheet(0.328, 0.512, 0.448, 0.73, t + peel_at, color=color, peel=0.22, fade_in=0.15),
            _vel_pic(asset_id, t + 0.1, clip=clip, x=0.318, y=0.505, width=0.36, height=0.64),
            text(name, "heading", 0.594 + 0.15, 0.7, 0.3, t + 0.6, align="left", color=color, fade_in=0.4),
            text(verb, "statement", 0.594 + 0.15, 0.775, 0.3, t + 0.9, align="left", fade_in=0.4)]
    if note:
        out.append(text(note, "caption", 0.594 + 0.17, 0.855, 0.34, t + peel_at + 0.3, align="left",
                        color=VEL_LAYERS.get("astral") if color == "ochre" else "accent", fade_in=0.4))
    if credit:
        out += _vel_credit(credit, t + 0.8)
    return out


vellum_peel.example(lambda: vellum_peel(0, "painting", "painting-b", note="underneath, the next sheet: what the touch made you feel"))


@template("vellum_chapter", "Vellum: chapter card", "vellum",
          "A layer's title card: a big tinted sheet, the chapter number, the name in its colour, its verb in the italic.",
          duration=5.0, theme="vellum")
def vellum_chapter(t, number=3, name="ASTRAL", verb="the vehicle to feel", color="rose", dark=False):
    out = [_vel_sheet(0.52, 0.53, 0.62, 0.56, t, color=color, fade_in=0.4),
           text(f"{number:02d}", "label", 0.5, 0.34, 0.3, t + 0.2, color="accent", text_scale=1.6, fade_in=0.4),
           text(name, "heading", 0.5, 0.48, 0.6, t + 0.35, color=color, text_scale=1.5, fade_in=0.4),
           text(verb, "statement", 0.5, 0.62, 0.6, t + 0.7, fade_in=0.4)]
    return _vel_dark(out, t) if dark else out


vellum_chapter.example(lambda: vellum_chapter(0))


@template("vellum_picture", "Vellum: picture with a line", "vellum",
          "One picture (duotone) or clip (night): full frame, or on a sheet for tall pictures; a line in the italic when said.",
          duration=6.0, assets=("painting",), theme="vellum")
def vellum_picture(t, asset_id, line="", hl="", said=None, clip=False, framed=False, color="ink", credit="",
                   look=None, zoom=(1.0, 1.04), dark=False):
    """``framed``: set the picture on a sheet (portrait-shaped stills); otherwise it fills the frame."""
    when = said if said is not None else t + 0.3
    if framed:
        out = [_vel_sheet(0.5, 0.47, 0.5, 0.78, t, color="paper" if color == "ink" else color),
               _vel_pic(asset_id, t + 0.1, clip=clip, look=look, x=0.49, y=0.455, width=0.42, height=0.66, zoom=zoom)]
    else:
        out = [_vel_pic(asset_id, t, clip=clip, look=look, fit="cover", zoom=zoom, fade_in=0.0)]
        if line:   # a band of the theme's quiet colour under the line, so it reads on the dark and the light palette
            out.append(shape("block", 0.5, 0.88, 0.9, 0.1, when - 0.1, color="mist", opacity=0.82, fade_in=0.3,
                             enter="none"))
    if line:
        out.append(text(line, "statement", 0.5, 0.88 if not framed else 0.92, 0.84, when, highlight=hl,
                        color=color if color != "ink" else "ink", fade_in=0.35))
    if credit:
        out += _vel_credit(credit, t + 0.8, y=0.965 if not framed else 0.965)
    return _vel_dark(out, t) if dark else out


vellum_picture.example(lambda: vellum_picture(0, "painting", "the same message. a different feeling.", "different"))


@template("vellum_gallery", "Vellum: gallery on a sheet", "vellum",
          "Two or three pictures on one tinted sheet, each captioned, then a two-line thought lands below.",
          duration=8.0, assets=("painting", "painting-b"), theme="vellum")
def vellum_gallery(t, items=(("painting", "sudden fright", 0.3, False), ("painting-b", "vague longing", 1.0, False)),
                   lines=(("the same message.", 2.0, ""), ("a different feeling.", 2.8, "different")), color="rose",
                   chapter="The Astral Body", index=3, credit="", dark=False):
    out = _vel_chrome(t, chapter, index) + [_vel_sheet(0.5, 0.505, 0.86, 0.76, t, color=color)]
    n = len(items)
    w = 0.78 / n
    for k, (asset, cap, at, clip) in enumerate(items):
        x = 0.11 + w * (k + 0.5)
        out.append(_vel_pic(asset, at, clip=clip, x=x, y=0.42, width=w - 0.03, height=0.44))
        if cap:
            out.append(text(cap, "caption", x, 0.675, w - 0.03, at + 0.3, color=color, fade_in=0.3))
    for i, (line, at, hl) in enumerate(lines):
        out.append(text(line, "statement", 0.5, 0.77 + i * 0.07, 0.8, at, highlight=hl, color=color, text_scale=1.15,
                        fade_in=0.4))
    if credit:
        out += _vel_credit(credit, t + 0.8)
    return _vel_dark(out, t) if dark else out


vellum_gallery.example(lambda: vellum_gallery(0))


@template("vellum_lists", "Vellum: picture and two lists", "vellum",
          "A picture on a sheet at left; at right, two word lists (concrete and abstract), each word landing as it is said.",
          duration=8.0, assets=("painting",), theme="vellum")
def vellum_lists(t, asset_id, top=("LOWER MENTAL", ("calculate", "compare", "plan"), "ink", 0.6),
                 bottom=("HIGHER MENTAL", ("justice", "freedom", "truth", "infinity"), "sky", 2.4), color="gold",
                 chapter="The Mental Body", index=4, credit="", step=0.35):
    """``top``/``bottom``: (LABEL, words, colour, time); a word's time may be given as (word, time)."""
    out = _vel_chrome(t, chapter, index) + [_vel_sheet(0.5, 0.505, 0.875, 0.72, t, color=color),
                                            _vel_pic(asset_id, t + 0.1, x=0.33, y=0.5, width=0.52, height=0.6)]
    for (label, words, col, at), y0 in ((top, 0.27), (bottom, 0.58)):
        out.append(text(label, "label", 0.698 + 0.12, y0, 0.24, at, align="left", color="accent" if col == "ink" else col,
                        text_scale=1.1, fade_in=0.3))
        for i, word in enumerate(words):
            w, wat = word if isinstance(word, tuple) else (word, at + 0.2 + i * step)
            out.append(text(w, "statement", 0.698 + 0.12, y0 + 0.06 + i * 0.058, 0.24, wat, align="left", color=col,
                            fade_in=0.3))
    if credit:
        out += _vel_credit(credit, t + 0.8)
    return out


vellum_lists.example(lambda: vellum_lists(0, "painting"))


@template("vellum_tabs", "Vellum: drawing and tabs", "vellum",
          "A line drawing turned to gold at left; at right, a stack of sheet tabs, one named per beat with a short gloss.",
          duration=8.0, assets=("document",), theme="vellum")
def vellum_tabs(t, asset_id, tabs=(("BODY OWNERSHIP", "this body is mine", 0.5), ("SELF-LOCATION", "I am here", 1.3),
                                   ("AGENCY", "I moved that", 2.1), ("FIRST-PERSON VIEW", "seen from here", 2.9)),
                chapter="What Science Says", index=7, credit="", look="goldline"):
    out = _vel_chrome(t, chapter, index) + [_vel_pic(asset_id, t, look=look, x=0.23, y=0.52, width=0.34, height=0.74)]
    n = len(tabs)
    for k, (label, gloss, at) in enumerate(tabs):
        y = 0.25 + k * (0.6 / max(n - 1, 1))
        out += [_vel_sheet(0.71, y, 0.46, 0.13, at - 0.1, color="paper", opacity=0.6 + 0.08 * k),
                text(label, "label", 0.71, y - 0.022, 0.42, at, align="left", color="accent", text_scale=1.25),
                text(gloss, "statement", 0.71, y + 0.028, 0.42, at + 0.25, align="left", text_scale=0.85)]
    if credit:
        out += _vel_credit(credit, t + 0.8)
    return out


vellum_tabs.example(lambda: vellum_tabs(0, "document"))


@template("vellum_stamp", "Vellum: the honest part", "vellum",
          "A reflective line on a quiet sheet, then the boxed gold stamp TRADITION, NOT EVIDENCE.",
          duration=6.0, theme="vellum")
def vellum_stamp(t, lines=(("This is a spiritual tradition,", 0.3, ""), ("not a description of human anatomy.", 1.2, "")),
                 stamp=2.2, label="TRADITION, NOT EVIDENCE", dark=False):
    out = [_vel_sheet(0.51, 0.5, 0.66, 0.5, t, color="paper", opacity=0.7)]
    n = len(lines)
    for i, (line, at, hl) in enumerate(lines):
        out.append(text(line, "statement", 0.5, 0.42 + (i - (n - 1) / 2) * 0.075, 0.6, at, highlight=hl, fade_in=0.4))
    if stamp is not None:
        out += _vel_stamp(t + stamp, x=0.5, y=0.62, line=label)
    return _vel_dark(out, t) if dark else out


vellum_stamp.example(lambda: vellum_stamp(0))


@template("vellum_line", "Vellum: the gold I and a line", "vellum",
          "The gold I small at left, a reflective line or two in the italic beside it. For turns and hand-offs.",
          duration=5.0, theme="vellum")
def vellum_line(t, lines=(("Let's peel them back,", 0.3, ""), ("one at a time.", 1.1, "one at a time")), i_mark=True,
                dark=False):
    out = [text("I", "title", 0.2, 0.52, 0.12, t, color="accent", text_scale=0.9, fade_in=0.5)] if i_mark else []
    n = len(lines)
    for i, (line, at, hl) in enumerate(lines):
        out.append(text(line, "statement", 0.27 + 0.33, 0.48 + (i - (n - 1) / 2) * 0.08, 0.66, at, highlight=hl,
                        align="left", text_scale=1.2, fade_in=0.4))
    return _vel_dark(out, t) if dark else out


vellum_line.example(lambda: vellum_line(0))


@template("vellum_rubber_hand", "Vellum: rubber hand diagram", "vellum",
          "The rubber hand illusion as two sheets: the real hand hidden behind a screen, the rubber hand seen, a brush on "
          "both at once, then 'feels like mine' moves to the rubber hand.",
          duration=8.0, theme="vellum")
def vellum_rubber_hand(t, credit="Botvinick & Cohen, Nature, 1998", stroke=1.2, owned=3.2):
    out = _vel_chrome(t, "What Science Says", 7)
    out += [_vel_sheet(0.3, 0.52, 0.3, 0.42, t, color="mist", opacity=0.9),
            text("REAL HAND", "label", 0.3, 0.42, 0.28, t + 0.2, color="accent", text_scale=1.2),
            text("hidden", "statement", 0.3, 0.6, 0.28, t + 0.3),
            shape("block", 0.5, 0.52, 0.0025, 0.5, t + 0.2, color="accent", fade_in=0.3, enter="none"),
            text("screen", "caption", 0.5, 0.25, 0.1, t + 0.3),
            _vel_sheet(0.7, 0.52, 0.3, 0.42, t + 0.4, color="paper"),
            text("RUBBER HAND", "label", 0.7, 0.42, 0.28, t + 0.5, color="accent", text_scale=1.2),
            text("seen", "statement", 0.7, 0.6, 0.28, t + 0.6),
            shape("pen", 0.3, 0.5, 0.12, 0.04, t + stroke, mark="underline", color="rose", reveal="draw", fade_in=0.5,
                  enter="none"),
            shape("pen", 0.7, 0.5, 0.12, 0.04, t + stroke, mark="underline", color="rose", reveal="draw", fade_in=0.5,
                  enter="none"),
            text("stroked together", "caption", 0.5, 0.82, 0.4, t + stroke + 0.3, color="rose"),
            text("feels like mine", "statement", 0.7, 0.68, 0.3, t + owned, color="accent", fade_in=0.4)]
    if credit:
        out += _vel_credit(credit, t + 0.8)
    return out


vellum_rubber_hand.example(lambda: vellum_rubber_hand(0))


@template("vellum_end", "Vellum: end card", "vellum",
          "The four coloured sheets stacked, the closing question in the italic, the wordmark, room for the end screen.",
          duration=9.0, theme="vellum")
def vellum_end(t, lines=(("if everything about you is constantly changing,", 0.4, ""),
                         ("what is the part of you", 1.4, ""), ("that knows it is changing?", 2.2, "that knows it is changing?")),
               nudge=("leave a comment: which layer do you think you are?", 3.4), dark=False):
    out = []
    for k, col in enumerate(("ochre", "rose", "gold", "sky")):
        dx, dy = (k - 1.5) * 0.024, (k - 1.5) * 0.031
        out.append(_vel_sheet(0.5 + dx, 0.5 + dy, 0.56, 0.58, t + 0.15 * k, color=col, opacity=0.85))
    for i, (line, at, hl) in enumerate(lines):
        out.append(text(line, "statement", 0.5, 0.4 + i * 0.085, 0.52, at, highlight=hl, color="accent" if hl else "ink",
                        text_scale=1.1 if i else 0.9, fade_in=0.4))
    if nudge:
        out.append(text(nudge[0], "caption", 0.5, 0.4 + len(lines) * 0.085 + 0.03, 0.5, nudge[1], fade_in=0.4))
    out.append(text("RECKONING SELF", "label", 0.5, 0.93, 0.4, t + 0.6, color="accent", text_scale=1.3))
    return _vel_dark(out, t) if dark else out


vellum_end.example(lambda: vellum_end(0))

def names() -> list[str]:
    return [name for cat in CATEGORIES for name, tpl in TEMPLATES.items() if tpl.category == cat]
