"""The beat sheet for "Everyone Wants It Done. Nobody Wants to Do It." in the yellow collage look (theme "collage").

Signal's templates on a yellow canvas: ink cards near-black, cream paper, one hot red; every picture printed as a
black-and-white halftone with reds kept. The video's own device is DOTS: ten ink dots, one turns red and steps out
whenever someone pays the cost. Every beat is pinned to the phrase it sits under (reports/narration.json).

    .venv/bin/python projects/the-volunteers-dilemma/tools/visuals_collage.py
"""
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[1] / "src"))
import reckoning_pipeline.templates.bank as bank  # noqa: E402
from reckoning_pipeline.templates.bank import (_sig_mark, _sig_pic, _sig_rule, _sig_stamp, signal_plate,  # noqa: E402
                                               signal_window)
from reckoning_pipeline.templates.kit import shape, text  # noqa: E402
from reckoning_pipeline.templates.signal_sheet import SignalSheet, is_clip  # noqa: E402

TOTAL = 8
bank._sig_rule.__defaults__ = (None, TOTAL, False)   # eight chapters on the Ledger Rule, not six
INDEX = {"s02-dilemma": 1, "s03-streetlight": 2, "s04-maths": 3, "s05-nature": 4, "s06-internet": 5,
         "s07-why-volunteer": 6, "s08-not-apathy": 7, "s09-steps-forward": 8}
sheet = SignalSheet(P, index=INDEX, lead=0.2)
plan, at, beat, F, card, montage, swap, ink = (sheet.plan, sheet.at, sheet.beat, sheet.F, sheet.card, sheet.montage,
                                               sheet.swap, sheet.ink)
FREE = "free footage, Pexels"


# --- the DOTS device and other drawn pieces ---------------------------------------------------------------------------
def dot(x, y, start, color="ink", s=0.06, **kw):
    """One round dot centred at (x, y); ``s`` is the box width as a fraction of frame width."""
    kw.setdefault("fade_in", 0.25)
    kw.setdefault("enter", "none")
    return shape("dotgrid", x, y, s, s * 16 / 9, start, grid=(1, 1), color=color, **kw)


def row(start, n=10, y=0.5, x0=0.2, x1=0.8, color="ink", skip=(), stagger=0.0, **kw):
    step = (x1 - x0) / max(n - 1, 1)
    return [dot(x0 + i * step, y, start + i * stagger, color, **kw) for i in range(n) if i not in skip]


def rowx(i, n=10, x0=0.2, x1=0.8):
    return x0 + i * (x1 - x0) / max(n - 1, 1)


def steps_out(i, at_, y=0.5, rise=0.14, n=10, hold_from=None):
    """Dot ``i`` turns red at ``at_`` and steps up out of the row."""
    x = rowx(i, n)
    return [dot(x, y, hold_from if hold_from is not None else 0.0, "ink", end=at_, fade_out=0.0),
            dot(x, y, at_, "accent", fade_in=0.1, drift_y=-rise, motion_start=at_, motion_end=at_ + 0.6,
                motion_ease=True)]


def label(t_, x, y, start, **kw):
    kw.setdefault("align", "left")
    return text(t_, "label", x, y, 0.5, start, **kw)


def ink_bg(start):
    return shape("block", 0.5, 0.5, 1.2, 1.3, start, color="ink", fade_in=0.0, enter="none")


def red_bar(t_, x, y, w, start, scale=1.0, **kw):
    """A hot-red strip with cream heading type on it (the collage's 'red block')."""
    return [shape("block", x, y, w, 0.15 * scale, start, color="accent", fade_in=0.15, enter="none", **kw),
            text(t_, "heading", x, y + 0.005, w * 0.95, start + 0.05, color="paper",
                 text_scale=bank._sig_fit(t_, "heading", w * 0.95, scale), fade_in=0.15)]   # never wraps off the bar


def plate_drawn(t, n, title, sub, extra=()):
    return [ink_bg(t)] + _sig_rule(t, n, dark=True) + [
        text(f"CHAPTER {n:02d}", "label", bank.SIG_L + 0.2, 0.47, 0.4, t + 0.3, align="left", color="accent"),
        text(title, "heading", bank.SIG_L + 0.42, 0.62, 0.84, t + 0.5, align="left", color="paper", text_scale=1.5),
        text(sub, "statement", bank.SIG_L + 0.4, 0.76, 0.8, t + 0.9, align="left", color="paper")] + list(extra)


def plate(S, asset, n, title, sub, stamp):
    # Pexels needs no on-screen credit: it goes in the description (owner, 2026-12-04); archive credits stay.
    stamp = None if stamp == FREE else stamp
    beat(S, None, f"Chapter {n:02d}", lambda t: signal_plate(t, asset, n, title, sub, stamp, total=TOTAL,
                                                             clip=is_clip(asset)))


# --- footage behind a card (more visuals, owner 2026-12-04) ------------------------------------------------------------
def bg(asset, t, opacity=0.42):
    """Faint halftone footage moving behind a yellow card, so the page is never fully still."""
    return _sig_pic(asset, t, clip=is_clip(asset), opacity=opacity, zoom=(1.0, 1.05))


def backed(asset, register, opacity=0.42):
    """Run one sheet call (card, swap, beat…) with ``asset`` playing faintly underneath it."""
    orig = sheet.beat
    sheet.beat = lambda scene, phrase, takeaway, build: orig(scene, phrase, takeaway,
                                                               lambda t: [bg(asset, t, opacity)] + build(t))
    try:
        register()
    finally:
        sheet.beat = orig


def ink_over(asset, lines, dim=0.62):
    """An ink card with real footage showing through it (the dark ending)."""
    def build(t):
        out = [_sig_pic(asset, t, clip=is_clip(asset), zoom=(1.0, 1.05)),
               shape("block", 0.5, 0.5, 1.2, 1.3, t, color="ink", opacity=dim, fade_in=0.0, enter="none")]
        n = len(lines)
        for i, (line, when, hl) in enumerate(lines):
            out.append(text(line, "statement", 0.5, 0.48 + (i - (n - 1) / 2) * 0.13, 0.78, when(t), highlight=hl,
                            color="paper", fade_in=0.35))
        return out
    return build


# --- 00 · cold open ---------------------------------------------------------------------------------------------------
S = "s01-cold-open"


def smoke_room(t):
    return [_sig_pic("arc-exam-1960s", t, zoom=(1.0, 1.06)),
            _sig_pic("clip-smoke", t + 1.0, clip=True, opacity=0.55, fade_in=2.0, zoom=(1.0, 1.0)),
            text("COLUMBIA UNIVERSITY, 1968", "label", 0.5, 0.86, 0.6, t + 0.6, card=True, text_scale=1.3)]


beat(S, None, "smoke pumped into a room of students", smoke_room)
F(S, "The students were filling", "clip-writing-form", "the smoke kept coming", "kept coming", said="The smoke kept coming")


def alone_vs_strangers(t):
    sat = at(S, "and most of them just sat")
    out = _sig_rule(t) + [shape("block", 0.5, 0.56, 0.004, 0.62, t, color="ink", fade_in=0.2, enter="none"),
                          text("ALONE", "heading", 0.27, 0.27, 0.4, t + 0.1),
                          text("WITH TWO STRANGERS", "heading", 0.73, 0.27, 0.45, at(S, "But put a student"))]
    out += [dot(0.27, 0.6, t + 0.3, "ink", end=t + 1.6, fade_out=0.0),
            dot(0.27, 0.6, t + 1.6, "accent", drift_y=-0.16, motion_start=t + 1.6, motion_end=t + 2.2, motion_ease=True,
                fade_in=0.1),
            text("got up and reported it", "statement", 0.27, 0.82, 0.4, t + 1.8)]
    for x in (0.63, 0.73, 0.83):
        out.append(dot(x, 0.6, at(S, "next to two strangers"), "ink"))
    out += [text("just sat there", "statement", 0.73, 0.82, 0.4, sat, highlight="sat there")]
    return out


beat(S, "Students who were alone", "alone: got up · with strangers: sat", alone_vs_strangers)
swap(S, "Coughing.", "", [("COUGHING.", "Coughing"), ("RUBBING THEIR EYES.", "Rubbing"), ("WRITING.", "Writing.")])
card(S, "Nobody wanted to be in", [("nobody wanted to be in a burning building.", None),
                                   ("nobody wanted to be the one who made a", "Nobody wanted to be the one")],
     ("FUSS", "made a fuss"), rule=False, mark="circle")


def title_drop(t):
    # one shared size that keeps each line on one line (at 1.35 the red line wrapped, owner 2026-12-04)
    s = min(bank._sig_fit("EVERYONE WANTS IT DONE.", "heading", 0.9, 1.35),
            bank._sig_fit("NOBODY WANTS TO DO IT.", "heading", 0.86 * 0.95, 1.35))
    return [text("EVERYONE WANTS IT DONE.", "heading", 0.5, 0.38, 0.9, t + 0.1, text_scale=s)] + \
        red_bar("NOBODY WANTS TO DO IT.", 0.5, 0.6, 0.86, at(S, "Nobody wants to do it"), scale=s)


beat(S, "Everyone wants it done", "title", title_drop)
montage(S, "It's the shared fridge", [("clip-fridge", "THE SHARED FRIDGE.", None),
                                      ("clip-group-project", "THE GROUP PROJECT.", "The group project"),
                                      ("clip-street-dusk", "THE BROKEN LIGHT.", "The broken light"),
                                      ("clip-terminal", "A HALF-SECOND DELAY.", "a half-second delay")])
card(S, "By the end", [("by the end: a group can fail without a single", None)], ("LAZY PERSON", "lazy person"),
     rule=False, mark="strike")
card(S, "And why the fix", [("and the fix has almost nothing to do with being a", None)], ("BETTER PERSON", "better person"),
     rule=False, mark="circle")
ink(S, "But first, a place", [("But first, a place you've definitely been:", None, ""),
                              ("the group chat.", "the group chat", "group chat")])

# --- 01 · the volunteer's dilemma ---------------------------------------------------------------------------------------
S = "s02-dilemma"
plate(S, "arc-crowd-yonge", 1, "THE DILEMMA", "the volunteer's dilemma: everyone waits",
      "Yonge Street crowd, Toronto, 1900 (public domain)")


def group_chat(t):
    later = max(at(S, "Three days later"), t + 2.0)
    bubbles = [("yes!!", "l", t + 0.4), ("so in", "r", t + 0.9), ("whoever books, I'm in", "l", t + 1.5),
               ("+1", "l", later), ("+1", "r", later + 0.4), ("same", "l", later + 0.8)]
    out = [bg("clip-texting", t)] + _sig_rule(t, 1) + [shape("block", 0.3, 0.56, 0.27, 0.8, t, color="ink", fade_in=0.2, enter="settle"),
                             shape("block", 0.3, 0.55, 0.245, 0.72, t, color="paper", fade_in=0.2, enter="settle")]
    for i, (msg, side, when) in enumerate(bubbles):
        w = min(0.05 + 0.0095 * len(msg), 0.235)
        x = 0.19 + w / 2 if side == "l" else 0.41 - w / 2
        y = 0.25 + i * 0.1
        out += [shape("block", x, y, w, 0.075, when, color="yellow" if side == "l" else "ink", fade_in=0.15, enter="none"),
                text(msg, "label", x, y, w, when + 0.05, color="paper" if side == "r" else "ink", fade_in=0.15)]
    for i, (num, word, phrase, hot) in enumerate([("47", "MESSAGES", "forty-seven", False), ("9", "THUMBS-UP", "nine thumbs", False),
                                                  ("0", "BOOKINGS", "zero bookings", True)]):
        w = at(S, phrase)
        out += [text(num, "title", 0.6, 0.3 + i * 0.22, 0.16, w, color="accent" if hot else "ink", text_scale=0.55),
                text(word, "heading", 0.79, 0.3 + i * 0.22, 0.3, w + 0.1, align="left", text_scale=0.8)]
        if hot:
            out.append(_sig_mark("circle", 0.6, 0.74, 0.1, 0.2, w + 0.3))
    return out


F(S, "Someone needs to book", "clip-empty-restaurant", "someone needs to book the table", "book the table")
beat(S, "Three days later", "the group chat: 47 · 9 · 0", group_chat)
card(S, "Everybody wants the dinner", [("everybody wants the dinner. everybody assumes", None)],
     ("SOMEONE WILL BOOK IT", "someone will book it"))


def ten_people(t):
    ten = at(S, "Picture ten people")
    return (_sig_rule(t, 1) + row(t, n=14, y=0.48, x0=0.12, x1=0.88, end=ten, fade_out=0.3, stagger=0.04)
            + row(ten + 0.2, y=0.48, stagger=0.05)
            + [text("it only takes one", "statement", 0.5, 0.72, 0.7, at(S, "it only takes one"), highlight="one")])


beat(S, "This has a name", "fourteen dots to ten", ten_people)


def flicker(t):
    out = _sig_rule(t, 1) + row(t, y=0.42, skip=(6,), fade_in=0.0)
    x = rowx(6)
    out += [dot(x, 0.42, t, "ink", fade_in=0.0, end=t + 0.6, fade_out=0.0),
            dot(x, 0.42, t + 0.6, "accent", fade_in=0.1, end=t + 2.2, fade_out=0.3),
            dot(x, 0.42, t + 2.2, "ink", fade_in=0.3)]
    for i, (w, p) in enumerate([("TIME.", "Time,"), ("EFFORT.", "effort"), ("MONEY.", "money"), ("RISK.", "a little risk"),
                                ("GOING FIRST.", "awkwardness")]):
        out.append(text(w, "heading", 0.14 + i * 0.18, 0.7, 0.2, at(S, p), text_scale=0.75,
                        color="accent" if i == 4 else "ink"))
    return out


beat(S, "But that one action costs", "one dot flickers: the cost", flicker)
F(S, "So each person waits", "clip-clock", "so each person waits", "waits")
card(S, "In 1985, the sociologist", [("in 1985, the sociologist andreas diekmann called this the", None)],
     ("VOLUNTEER'S DILEMMA", "the Volunteer's Dilemma"), mark=None,
     stamp="Andreas Diekmann, Journal of Conflict Resolution, 1985")
card(S, "The cruel part", [("the group doesn't need everyone.", "The group doesn't"), ("it needs", "It needs one")],
     ("ONE PERSON", "one person"), mark="circle")
ink(S, "And that's exactly why", [("And that's exactly why nobody goes.", None, "nobody goes"),
                                 ("So what does that look like on your own street?", "So what does that", "your own street")])

# --- 02 · the streetlight -----------------------------------------------------------------------------------------------
S = "s03-streetlight"
plate(S, "clip-house-window", 2, "THE STREETLIGHT", "one call that nobody makes", FREE)
F(S, "A streetlight goes out", "clip-street-lamp", "every family notices", "notices", said="Every family")
backed("clip-calendar", lambda: swap(
    S, "Every one of them wants", "every one of them wants it fixed, and is sure a neighbour",
    [("DAY 1", "quietly sure"), ("DAY 4", "a neighbour"), ("DAY 9", "already called")], ("has already called.", "already called")))
card(S, "Nobody is against", [("nobody is against the streetlight.", None), ("no argument, no villain, no", "There's no argument")],
     ("CONFLICT", "conflict at all"), mark="strike")
F(S, "It just stays dark", "clip-dark-street", "it just stays dark", "dark")
backed("clip-phone-down", lambda: card(
    S, "And here's the strange part", [("if it needed the whole street, someone would organise a meeting.", None),
                                       ("because it only needs", "Because it only needs")],
    ("ONE CALL", "one call, nobody"), mark="circle"))
ink(S, "To see why waiting", [("To see why waiting feels so sensible,", None, ""),
                              ("let's play the game.", "let's play the game", "the game")])

# --- 03 · the maths of waiting --------------------------------------------------------------------------------------------
S = "s04-maths"


def you_and_them(t):
    return (
        _sig_rule(t, 3) + [text("THE MATHS OF WAITING", "label", 0.5, 0.22, 0.6, t + 0.1, color="accent", text_scale=1.2),
                           dot(0.38, 0.5, t + 0.3, s=0.1), dot(0.62, 0.5, t + 0.6, s=0.1),
                           text("YOU", "heading", 0.38, 0.75, 0.2, t + 0.4), text("THEM", "heading", 0.62, 0.75, 0.2, t + 0.7),
                           text("something needs doing", "statement", 0.5, 0.88, 0.6, at(S, "Something needs doing"))])


F(S, None, "clip-sidewalk-pass", "you and a stranger.", "a stranger")
beat(S, "Something needs doing", "you: something needs doing", you_and_them)


def points(t):
    out = _sig_rule(t, 3)
    for i, (v, lab, p, hot) in enumerate([("+10", "if it gets done: each of you", "worth ten points", False),
                                          ("−3", "for whoever does it", "three points", False),
                                          ("−8", "each, if nobody does", "you each lose eight", True)]):
        w = at(S, p)
        out += [text(v, "title", 0.22 + i * 0.28, 0.48, 0.25, w, color="accent" if hot else "ink", text_scale=0.75),
                text(lab, "statement", 0.22 + i * 0.28, 0.72, 0.25, w + 0.2)]  # centred under the number
        if hot:
            out.append(_sig_mark("circle", 0.78, 0.48, 0.2, 0.3, w + 0.3))
    out.append(text("illustrative points", "label", 0.5, 0.9, 0.4, t + 0.5, color="dim"))
    return out


beat(S, "If it gets done", "+10 / −3 / −8", points)


def act_or_wait(t):
    d = at(S, "Decide now")
    out = _sig_rule(t, 3) + [text("ACT", "title", 0.3, 0.45, 0.35, t + 0.2, pulse=1.2),
                             text("or", "statement", 0.5, 0.47, 0.1, t + 0.5),
                             text("WAIT?", "title", 0.7, 0.45, 0.4, t + 0.6, color="accent", pulse=1.2)]
    for k, n in enumerate("321"):
        out.append(text(n, "heading", 0.88, 0.82, 0.1, d + k * 1.0, end=d + k * 1.0 + 0.95, fade_out=0.05, fade_in=0.05,
                        color="accent"))
    out.append(text("decide now", "label", 0.75, 0.82, 0.2, d, align="left"))
    return out


backed("clip-hourglass", lambda: beat(S, "So. Do you act", "act or wait? decide now", act_or_wait))

GX, GY, CW, CH = 0.62, 0.53, 0.2, 0.26   # the 2x2 grid's centre and cell size


def grid(t, fills, glow=(), labels_at=None):
    """``fills``: [(row, col, TEXT, time, colour)] cells of the payoff grid."""
    la = labels_at if labels_at is not None else t
    out = _sig_rule(t, 3) + [text("THEY ACT", "label", GX - CW / 2, GY - CH - 0.04, 0.2, la),
                             text("THEY WAIT", "label", GX + CW / 2, GY - CH - 0.04, 0.2, la),
                             text("YOU ACT", "label", GX - CW - 0.07, GY - CH / 2, 0.12, la),
                             text("YOU WAIT", "label", GX - CW - 0.07, GY + CH / 2, 0.12, la)]
    for r in (0, 1):
        for c in (0, 1):
            out.append(shape("frame", GX + (c - 0.5) * CW, GY + (r - 0.5) * CH, CW * 0.96, CH * 0.94, la, color="ink",
                             fade_in=0.2, enter="none"))
    for r, c, txt, when, colour in fills:
        x, y = GX + (c - 0.5) * CW, GY + (r - 0.5) * CH
        bg = {"ink": "ink", "accent": "accent", "paper": "paper"}[colour]
        out += [shape("block", x, y, CW * 0.96, CH * 0.94, when, color=bg, fade_in=0.15, enter="none",
                      glow=(r, c) in glow),
                text(txt, "heading", x, y, CW * 0.95, when + 0.05, color="ink" if colour == "paper" else "paper",
                     fade_in=0.15, text_scale=0.75 if len(txt) > 6 else 1.0)]
    out.append(text("illustrative points", "label", GX + CW * 0.6, GY + CH + 0.06, 0.25, la, color="dim"))
    return out


def payoffs(t):
    return grid(t, [(0, 0, "7 · 7", at(S, "you each end up with seven"), "paper"),
                    (0, 1, "7 · 10", at(S, "If only you act"), "ink"),
                    (1, 0, "10 · 7", at(S, "the stranger who did nothing"), "ink"),
                    (1, 1, "−8 · −8", at(S, "you both get minus eight"), "accent")]) + [
        text("act or wait?", "statement", 0.17, 0.5, 0.26, t + 0.2, align="left"),
        _sig_mark("circle", GX + CW / 2, GY + CH / 2, CW * 1.1, CH * 1.1, at(S, "you both get minus eight") + 0.4)]


beat(S, "If you both act", "the payoff grid", payoffs)
card(S, "Notice what just happened", [("you probably thought: i'd act,", None)],
     ("UNLESS THEY DO", "unless they're going"), mark="underline")


def equilibria(t):
    fills = [(0, 0, "7 · 7", t, "paper"), (0, 1, "7 · 10", t, "ink"), (1, 0, "10 · 7", t, "ink"), (1, 1, "−8 · −8", t, "accent")]
    e = at(S, "equilibria")
    return grid(t, fills, glow={(0, 1), (1, 0)}, labels_at=t) + [
        _sig_mark("circle", GX + CW / 2, GY - CH / 2, CW * 1.05, CH * 1.05, t + 0.6),
        _sig_mark("circle", GX - CW / 2, GY + CH / 2, CW * 1.05, CH * 1.05, t + 1.0),
        text("exactly one acts", "statement", 0.17, 0.42, 0.26, t + 0.4, align="left", highlight="one"),
        text("EQUILIBRIA", "heading", 0.17, 0.58, 0.26, e, align="left", color="accent", text_scale=0.8)]


beat(S, "That's the trap", "two equilibria: exactly one acts", equilibria)
backed("clip-bus-stop", lambda: card(
    S, "Everyone agrees someone", [("everyone agrees someone should act. the game just doesn't say", None)],
    ("WHO", "doesn't say who"), mark="circle"))


def bigger_group(t):
    ten, hundred = t + 1.2, at(S, "In the standard model")
    real = hundred + 1.6          # the hundred dots dissolve into a real crowd seen from above
    line = "the bigger the group, the more likely nobody acts"
    return (_sig_rule(t, 3) + [dot(0.45, 0.5, t, end=ten, fade_out=0.2), dot(0.55, 0.5, t, end=ten, fade_out=0.2)]
            + row(ten, y=0.5, end=hundred, fade_out=0.3, stagger=0.03)
            + [shape("dotgrid", 0.5, 0.5, 0.7, 0.5, hundred, grid=(20, 5), color="ink", fade_in=0.6, enter="none",
                     end=real + 0.8, fade_out=0.8),
               text(line, "statement", 0.5, 0.86, 0.8, t + 0.3, highlight="nobody acts", end=real, fade_out=0.4),
               _sig_pic("clip-crossing-overhead", real, clip=True, fade_in=1.0, zoom=(1.0, 1.06)),
               shape("scrim", 0.5, 0.8, 1.0, 0.4, real, fade_in=0.6, enter="none"),
               text(line, "statement", 0.5, 0.86, 0.8, real + 0.2, highlight="nobody acts", color="paper")])


beat(S, "And the bigger the group", "two dots to ten to a hundred", bigger_group)
ink(S, "Humans clearly struggle", [("Humans clearly struggle with this.", None, ""),
                                   ("So how do animals manage it without group chats?", "So how do animals", "animals")])

# --- 04 · nature's version -----------------------------------------------------------------------------------------------
S = "s05-nature"
plate(S, "clip-meerkat-guard", 4, "NATURE'S VERSION", "the volunteer's dilemma, with fur", FREE)
F(S, "While the rest of the group", "clip-meerkats-dig", "the rest dig. one keeps watch.", "one keeps watch")
F(S, "If one appears", "art-audubon-goshawk", "one bark, and everyone runs", "everyone runs")
card(S, "One animal pays", [("one animal pays. everyone benefits.", None), ("the volunteer's dilemma,", "The Volunteer's Dilemma")],
     ("WITH FUR", "with fur"))
F(S, "Biologists use the same", "arc-bacteria-sem", "even microbes play the same game", "microbes", said="and even for microbes")
ink(S, "But don't hand", [("But don't hand the meerkat a medal yet.", None, "a medal")])
card(S, "Researchers found", [("the guards tend to be the ones who've", None)], ("ALREADY EATEN", "already eaten"))
F(S, "And the guard on the high perch", "clip-meerkat-burrow", "first to see danger… first down the hole",
  "first down the hole", said="the first one down")
card(S, "So nature doesn't", [("so nature doesn't run on pure sacrifice.", None),
                              ("somebody volunteers when it costs them", "Somebody volunteers")],
     ("A LITTLE LESS", "a little less"))
ink(S, "Now give the same problem", [("Now give the same problem to billions of people.", None, "billions"),
                                    ("Remember that half-second delay?", "Remember that", "half-second")])

# --- 05 · the internet's version ------------------------------------------------------------------------------------------
S = "s06-internet"
plate(S, "clip-phone-scroll", 5, "THE INTERNET'S VERSION", "what billions quietly depend on", FREE)


def tower(t):
    few = at(S, "a handful of people")
    out = _sig_rule(t, 5) + [shape("block", 0.5, 0.86, 0.16, 0.08, few, color="accent", fade_in=0.2, enter="settle"),
                             text("VOLUNTEERS", "label", 0.5, 0.86, 0.15, few + 0.1, color="paper")]
    widths = [0.4, 0.45, 0.38, 0.48, 0.35]   # narrow enough to clear the side labels (2026-12-04)
    for i, w in enumerate(widths):
        out.append(shape("block", 0.5, 0.76 - i * 0.1, w, 0.085, t + 0.3 + i * 0.35, color="ink", fade_in=0.2,
                         enter="settle"))
    out += [text("THE MODERN INTERNET", "heading", 0.5, 0.26, 0.6, t + 0.3, text_scale=0.8),
            text("millions of companies", "statement", 0.86, 0.5, 0.22, at(S, "Millions of companies")),
            text("a handful of people", "statement", 0.86, 0.86, 0.22, few, highlight="handful")]
    return out


backed("clip-server-rack", lambda: beat(S, "Both are built", "a tower resting on volunteers", tower), opacity=0.4)
card(S, "One of those pieces", [("one of those pieces: a small compression tool called", None)], ("XZ UTILS", "xz Utils"),
     mark=None, stamp="xz Utils, maintained by Lasse Collin")
card(S, "For years, one man", [("for years, one man looked after it, as an", None)], ("UNPAID HOBBY PROJECT", "unpaid hobby"))
beat(S, "In 2021, a helpful", "patches, complaints, pressure",
     lambda t: signal_window(t, "arc-typist-1959", [("PATCHES.", at(S, "sending in")), ("COMPLAINTS.", at(S, "began complaining")),
                                                    ("“TOO SLOW.”", at(S, "too slow")), ("“HAND IT OVER.”", at(S, "hand over control"))],
                             note=("other accounts, probably fakes", at(S, "probably fakes")), strike_last=False, index=5))
F(S, "The maintainer wrote back", "clip-desk-lamp", "his capacity was limited", "limited", said="his capacity")
card(S, "By the end of 2022", [("by the end of 2022, “jia tan” was", None)], ("TRUSTED WITH THE CODE", "trusted with the code"))
F(S, "In 2024, a backdoor", "clip-terminal", "2024: a backdoor, built to break into servers", "backdoor")
card(S, "It was caught by one", [("caught by one engineer, andres freund: his logins used too much", None)],
     ("PROCESSING POWER", "processing power"), mark="underline", stamp="Andres Freund, oss-security mailing list, 29 March 2024")


def half_second(t):
    return (_sig_rule(t, 5)
            + [shape("shadowbox", 0.3, 0.54, 0.46, 0.64, t, fade_in=0.3, enter="none"),
               _sig_pic("clip-stopwatch", t, clip=True, x=0.3, y=0.52, width=0.4, height=0.54, edge="rounded", fade_in=0.3),
               text("0.5", "title", 0.7, 0.45, 0.4, t + 0.3, color="accent", text_scale=0.9),
               text("SECONDS SLOW", "heading", 0.7, 0.66, 0.4, t + 0.6, text_scale=0.8),
               _sig_mark("circle", 0.7, 0.45, 0.24, 0.32, t + 0.8)])


beat(S, "When he timed them", "0.5 seconds slow", half_second)
card(S, "So he went digging", [("he went digging, and found it before most people had ever", None)], ("INSTALLED IT", "installed it"))


def two_ones(t):
    c = at(S, "and one curious one")
    return (_sig_rule(t, 5) + [dot(0.35, 0.45, t + 0.3, "accent", s=0.11), dot(0.65, 0.45, c, "ink", s=0.11),
                               text("one tired volunteer", "statement", 0.35, 0.7, 0.3, t + 0.5, highlight="tired"),
                               text("one curious one", "statement", 0.65, 0.7, 0.3, c + 0.1, highlight="curious"),
                               text("a huge part of the internet's security came down to", "statement", 0.5, 0.22, 0.8,
                                    t + 0.1, color="dim")])


beat(S, "A huge part of the internet", "one tired, one curious", two_ones)


def heartbleed(t):
    return (_sig_rule(t, 5)
            + [_sig_pic("arc-heartbleed-logo", at(S, "the Heartbleed bug"), look="none", x=0.27, y=0.52, width=0.32,
                        height=0.5, zoom=(1.0, 1.0), fade_in=0.3),
               text("and it wasn't the first time", "statement", 0.5, 0.2, 0.7, t + 0.1, color="dim"),
               text("HEARTBLEED · 2014", "heading", 0.71, 0.36, 0.5, at(S, "the Heartbleed bug"), text_scale=0.75),
               text("inside OpenSSL, for two years", "statement", 0.71, 0.5, 0.5, at(S, "hiding there"),
                    highlight="two years"),
               text("4", "title", 0.62, 0.72, 0.1, at(S, "four core developers"), color="accent", text_scale=0.6),
               text("core developers", "heading", 0.8, 0.72, 0.3, at(S, "four core developers") + 0.1, text_scale=0.6),
               _sig_mark("circle", 0.62, 0.72, 0.08, 0.2, at(S, "four core developers") + 0.3)]
            + _sig_stamp("Heartbleed logo: Leena Snidate / Codenomicon, CC0", t + 1.0))


beat(S, "And it wasn't the first", "Heartbleed: four core developers", heartbleed)
montage(S, "The benefit is spread", [("clip-copier", "SHARED BY EVERYONE.", None),
                                     ("clip-park-bench", "PAID FOR BY A FEW.", "The cost lands")])
ink(S, "So if waiting is this", [("So if waiting is this rational…", None, "rational"),
                                 ("why does anyone ever step up?", "why does anyone", "step up")])

# --- 06 · why anyone volunteers --------------------------------------------------------------------------------------------
S = "s07-why-volunteer"
plate(S, "arc-fire-company-1901", 6, "WHY STEP UP?", "change the game, not the people",
      "Allentown Fire Company, Pennsylvania, 1901 (public domain)")
card(S, "It's a better game", [("the answer isn't better people. it's a", None)], ("BETTER GAME", "better game"), mark="circle")


def lever(n, headline, asset=None, sub=None):
    def build(t):
        out = _sig_rule(t, 6) + [text(str(n), "title", 0.13, 0.5, 0.14, t, color="accent", text_scale=0.9),
                                 # beside a picture the headline gets 0.33 of width and smaller type, so it
                                 # wraps clear of the photo instead of running under it (2026-12-04 review)
                                 text(headline, "heading", 0.24 + (0.165 if asset else 0.35), 0.42 if sub else 0.5,
                                      0.33 if asset else 0.7, t + 0.2, align="left", text_scale=0.75 if asset else 0.85)]
        if sub:
            out.append(text(sub[0], "statement", 0.24 + (0.17 if asset else 0.35), 0.64, 0.34 if asset else 0.7, at(S, sub[1]), align="left",
                            highlight=sub[2]))
        if asset:
            out += [shape("shadowbox", 0.78, 0.52, 0.38, 0.6, t, fade_in=0.3, enter="none"),
                    _sig_pic(asset, t + 0.2, clip=is_clip(asset), x=0.78, y=0.5, width=0.34, height=0.5, edge="rounded",
                             fade_in=0.3)]
        return out
    return build


beat(S, "One: make the cost", "1 · make doing nothing costly",
     lever(1, "MAKE DOING NOTHING VISIBLE", "clip-warning-sign", ("see what you lose, and you act", "When everyone can see", "you act")))
beat(S, "Two: talk", "2 · talk", lever(2, "TALK", "clip-team-talk", ("agree out loud who's doing it", "agrees out loud", "who's doing it")))
beat(S, "Three: name the person", "3 · name the person", lever(3, "NAME THE PERSON", "arc-first-aid-class",
                                                                ("not “someone call an ambulance”", "Don't shout", "someone")))


def red_jacket(t):
    return [_sig_pic("clip-red-coat", t, clip=True, zoom=(1.0, 1.06)),
            shape("block", 0.5, 0.5, 1.2, 1.3, t, color="ink", opacity=0.5, fade_in=0.0, enter="none"),
            text("point at one person:", "statement", 0.5, 0.3, 0.7, t + 0.1, color="paper"),
            text("“YOU, IN THE RED JACKET.", "heading", 0.5, 0.48, 0.86, t + 0.4, color="paper", highlight="RED JACKET"),
            text("CALL.”", "title", 0.5, 0.7, 0.4, at(S, "Call."), color="accent", text_scale=0.8)]


beat(S, "Point at one person", "you, in the red jacket: call", red_jacket)
backed("clip-applause", lambda: swap(
    S, "Four: make it count", "4 · make it count:", [("THANKS", "Thanks"), ("REPUTATION", "reputation"), ("A REWARD", "a reward")],
    ("going first, a little less lonely.", "a little less lonely")))
card(S, "Notice what none", [("none of them ask anyone to be a better person. they change the", "None of them ask")],
     ("GAME", "They change the game"), mark="circle")
ink(S, "So when a group fails", [("So when a group fails,", None, ""),
                                 ("have we been blaming the wrong thing?", "have we been", "the wrong thing")])

# --- 07 · it isn't that nobody cares ------------------------------------------------------------------------------------------
S = "s08-not-apathy"
plate(S, "clip-litter", 7, "NOBODY CARES?", "the easy answer, and a better question", FREE)
backed("clip-couch", lambda: swap(S, "We usually reach", "the easy answer:", [("LAZY.", "People are lazy"), ("SELFISH.", "selfish"),
                                                                            ("NOBODY CARES.", "Nobody cares")]))


def weights(t):
    heights = [0.06, 0.22, 0.1, 0.04, 0.3, 0.14, 0.08, 0.18, 0.05, 0.12]
    out = _sig_rule(t, 7) + row(t, y=0.66, stagger=0.04)
    for i, h in enumerate(heights):
        out.append(shape("block", rowx(i), 0.56 - h / 2, 0.03, h, t + 0.6 + i * 0.08, color="accent" if h == max(heights) else "ink",
                         fade_in=0.2, enter="settle"))
    out.append(text("what made waiting the sensible choice for each person?", "statement", 0.5, 0.86, 0.8, t + 0.4,
                    highlight="sensible choice"))
    return out


beat(S, "Game theory asks", "ten dots, ten different costs", weights)
montage(S, "That doesn't let anyone", [("clip-parent-kids", None, None), ("clip-night-shift", None, "It just shows"),
                                        ("clip-laptop-night", "NEVER SHARED EVENLY.", "almost never")])


def not_same(t):
    return [text("WANTING THE SAME OUTCOME", "heading", 0.5, 0.4, 0.9, t + 0.1, text_scale=1.1)] + \
        red_bar("≠ THE SAME REASON TO ACT", 0.5, 0.6, 0.8, at(S, "the same reason"), scale=1.1)


beat(S, "Wanting the same outcome", "same outcome ≠ same reason", not_same)


def back_to_ten(t):
    return _sig_rule(t, 7) + row(t, y=0.5, stagger=0.05) + [
        text("…and the one who finally stands up", "statement", 0.5, 0.75, 0.7, at(S, "and the one who finally"),
             highlight="stands up")]


beat(S, "Which brings us back", "the ten dots again", back_to_ten)

# --- 08 · the one who steps forward (dark ending) -------------------------------------------------------------------------------
S = "s09-steps-forward"


def someone_moves(t):
    m = t + 1.0
    return ([ink_bg(t)] + _sig_rule(t, 8, dark=True)
            + [text("THE ONE WHO STEPS FORWARD", "label", 0.5, 0.22, 0.6, t + 0.1, color="accent", text_scale=1.2)]
            + row(t, y=0.55, skip=(6,), color="paper", fade_in=0.0)
            + [dot(rowx(6), 0.55, t, "paper", fade_in=0.0, end=m, fade_out=0.0),
               dot(rowx(6), 0.55, m, "accent", fade_in=0.1, drift_y=-0.15, motion_start=m, motion_end=m + 0.7,
                   motion_ease=True)])


beat(S, None, "someone moves", someone_moves)
ink(S, "Not always the strongest", [("Not always the strongest, or the smartest, or the kindest.", None, ""),
                                    ("Just the one who accepted a cost the others were avoiding.", "Just the one", "accepted a cost")])


def celebrate(t):
    return [_sig_pic("arc-wall-street-crowd", t, zoom=(1.0, 1.1), drift=(0.0, -0.02)),
            shape("ring", 0.53, 0.68, 0.07, 0.15, t + 0.8, color="accent", fade_in=0.3, enter="none"),
            shape("scrim", 0.5, 0.82, 1.0, 0.36, t, fade_in=0.2, enter="none"),
            text("we celebrate people like that", "bold", 0.5, 0.88, 0.82, t + 0.25, highlight="celebrate", color="paper",
                 text_scale=1.15)]


beat(S, "We celebrate people", "one person in a crowd", celebrate)


def quiet_ones(t):
    lines = [("THE COLLEAGUE WHO FIXES THE PRINTER.", "The colleague"), ("THE FRIEND WHO BOOKS THE TABLE.", "The friend"),
             ("THE VOLUNTEER NOBODY HAS THANKED.", "The volunteer nobody")]
    out = [_sig_pic("clip-empty-desk", t, clip=True), shape("scrim", 0.5, 0.75, 1.0, 0.5, t, fade_in=0.2, enter="none"),
           text("groups quietly run on them", "statement", 0.5, 0.7, 0.8, t + 0.2, color="paper", end=at(S, lines[0][1]))]
    for i, (line, p) in enumerate(lines):
        start = at(S, p)
        end = at(S, lines[i + 1][1]) if i < 2 else None
        out.append(text(line, "bold", 0.5, 0.84, 0.86, start, color="paper", text_scale=1.1, fade_in=0.15,
                        **({"end": end, "fade_out": 0.05} if end else {})))
    return out


beat(S, "But look how many groups", "the colleague, the friend, the volunteer", quiet_ones)


def leaves(t):
    gone = t + 1.2
    return ([ink_bg(t)] + row(t, y=0.5, skip=(6,), color="paper", fade_in=0.0, end=gone + 0.8, fade_out=1.5)
            + row(gone + 0.8, y=0.5, skip=(6,), color="dim", fade_in=1.5)
            + [dot(rowx(6), 0.36, t, "accent", fade_in=0.0, end=gone, fade_out=1.0),
               text("everything they were holding up goes with them", "statement", 0.5, 0.76, 0.8, t + 0.4, color="paper",
                    highlight="goes with them")])


beat(S, "And when that person leaves", "the red dot fades; the row goes dark", leaves)
beat(S, "Maybe the greatest weakness", "the greatest weakness: waiting", ink_over("clip-dawn-street", [
    ("Maybe the greatest weakness of a group isn't that nobody cares.", lambda t: t + 0.2, ""),
    ("It's that everyone is waiting for someone else to prove that they do.", lambda t: at(S, "It's that everyone"),
     "waiting for someone else")]))


def end_card(t):
    s = at(S, "Send this")
    return ([_sig_pic("clip-still-in-crowd", t, clip=True, zoom=(1.0, 1.05)),
             shape("block", 0.5, 0.5, 1.2, 1.3, t, color="ink", opacity=0.7, fade_in=0.0, enter="none"),
             text("right now, a lot of people are watching this and thinking of someone.", "statement", 0.5, 0.36,
                             0.8, t + 0.2, color="paper"),
             text("SEND THIS TO THE ONE YOU'RE THINKING OF.", "heading", 0.5, 0.56, 0.86, s, color="paper",
                  highlight="THE ONE")]
            + row(t + 0.5, y=0.86, x0=0.7, x1=0.9, color="paper", s=0.025, skip=(6,))
            + [dot(rowx(6, x0=0.7, x1=0.9), 0.86, t + 0.5, "paper", s=0.025, end=s + 0.6, fade_out=0.0),
               dot(rowx(6, x0=0.7, x1=0.9), 0.86, s + 0.6, "accent", s=0.025, fade_in=0.1, drift_y=-0.04,
                   motion_start=s + 0.6, motion_end=s + 1.1, motion_ease=True)])


beat(S, "Right now, a lot of people", "end card", end_card)

print(plan.save(), len(plan.beats), "beats")
