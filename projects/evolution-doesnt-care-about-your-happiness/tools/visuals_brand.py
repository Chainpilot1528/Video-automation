"""The brand re-cut of "Evolution Doesn't Care About Your Happiness" (editorial theme; research/brand/treatment.md).

Warm paper and ink, one coral accent; real clips and public-domain paintings full-bleed or as prints on the desk,
annotated by hand; one diagram per mechanism; dry asides kept away from the serious lines. Same narration, same
assets as the Descent cut (tools/visuals.py). Every beat is pinned to the phrase it sits under:

    .venv/bin/python projects/evolution-doesnt-care-about-your-happiness/tools/visuals_brand.py
"""
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[1] / "src"))
from reckoning_pipeline.templates import Plan  # noqa: E402
from reckoning_pipeline.templates.editorial import (arrow, caption, full, head, journey, journey_mark, label,  # noqa: E402
                                                    level_card, line_card, loop, name_card, print_, serif)
from reckoning_pipeline.templates.kit import shape, text  # noqa: E402

CLIPS = {"clip-key-door", "clip-keys-table", "clip-phone-dark", "clip-unboxing", "clip-scroll-feed", "clip-campfire",
         "clip-delivery", "clip-crowd", "clip-photos-phone", "clip-promotion", "clip-bank", "clip-couple", "clip-toast",
         "clip-chart", "clip-emptyflat", "clip-payslip", "clip-bags", "clip-trophy", "clip-gymtread", "clip-notify",
         "clip-sugar", "clip-reviews", "clip-pocket", "clip-emptywallet", "clip-emptychair", "clip-phoneoff",
         "clip-campfire2", "clip-groupfire", "clip-binge", "clip-neonstore", "clip-piano", "clip-woodwork", "clip-pottery"}
plan = Plan(P)
LEAD = 0.25

STOPS = [("Today", "the finish line moves"), ("Inside your head", "wanting vs liking"),
         ("Tens of millennia ago", "a world that didn't care"), ("Then × now", "ancient mind, modern feed"),
         ("The bottom", "two kinds of happiness")]


def at(scene, phrase, nth=0):
    return max(plan.at(scene, phrase, nth) - LEAD, 0.0)


def beat(scene, phrase, takeaway, build, nth=0):
    t = 0.0 if phrase is None else at(scene, phrase, nth)
    plan.add(scene, t, takeaway, build(t))


def F(scene, phrase, asset, takeaway=None, **kw):
    """Full-bleed footage or painting."""
    beat(scene, phrase, takeaway or asset, lambda t: full(asset, t, clip=asset in CLIPS, **kw))


def pr(asset, t, x, y, w, h, tilt=0.0, **kw):
    return print_(asset, t, x, y, w, h, tilt=tilt, clip=asset in CLIPS, **kw)


def keyline(scene, phrase, asset, line, highlight="", said=None, style="statement", **kw):
    """Footage with the key line on a paper strip, set when it is said."""
    def build(t):
        when = at(scene, said) if said else t + 0.3
        return full(asset, t, clip=asset in CLIPS, **kw) + line_card(line, when, highlight=highlight, style=style)
    beat(scene, phrase, line, build)


def question(scene, phrase, line, highlight, kicker="The question", said=None):
    """A question on paper, big, in the grotesque."""
    def build(t):
        when = at(scene, said) if said else t + 0.2
        return [label(kicker, 0.5, 0.36, 0.6, when), text(line, "heading", 0.5, 0.52, 0.8, when + 0.25, highlight=highlight)]
    beat(scene, phrase, line, build)


def thought(scene, phrase, lines, takeaway=None):
    """Reflective lines in the serif on paper: ``lines`` [(text, highlight, said)] stacked down the middle."""
    def build(t):
        out, n = [], len(lines)
        for i, (line, hl, said) in enumerate(lines):
            when = at(scene, said) if said else t + 0.2
            out.append(serif(line, 0.5, 0.5 + (i - (n - 1) / 2) * 0.13, 0.8, when, highlight=hl))
        return out
    beat(scene, phrase, takeaway or lines[0][0], build)


def level(scene, number, title, kicker, highlight=""):
    beat(scene, None, f"Level {number}: {title}", lambda t: level_card(t, number, title, kicker, STOPS, highlight=highlight))


# --- cold open ---------------------------------------------------------------------------------
S = "s01-cold-open"
beat(S, None, "five years", lambda t: pr("art-dehooch-visit", t, 0.5, 0.5, 0.46, 0.62, -1.5)
     + [label("Five years of wanting", 0.5, 0.1, 0.6, t + 0.6), caption("…and today, you finally get it.", 0.5, 0.9, 0.6, at(S, "And today"))])
F(S, "Maybe it's the promotion", "clip-promotion")
F(S, "A number in your bank account", "clip-bank")
F(S, "The apartment you've pictured", "clip-key-door")
F(S, "The relationship you hoped for", "clip-couple")
F(S, "And for a little while", "art-dehooch-visit", crop=(0.35, 0.1, 0.95, 0.9), zoom=(1.0, 1.1))
F(S, "You tell people about it.", "clip-toast")
beat(S, "You look at what you've built", "built", lambda t: pr("art-moneychanger", t, 0.42, 0.5, 0.5, 0.7, 2.0)
     + [caption("how far you've come", 0.8, 0.5, 0.3, t + 0.8, highlight="how far")])
F(S, "Then, slowly, something shifts.", "art-hammershoi-strandgade", zoom=(1.12, 1.0))


def day1_day400(t):
    keys = at(S, "The apartment becomes")
    return (pr("clip-promotion", t, 0.3, 0.42, 0.44, 0.46, 2.5) + [label("Day 1", 0.15, 0.12, 0.2, t + 0.3, highlight="Day 1")]
            + pr("clip-keys-table", keys, 0.7, 0.5, 0.38, 0.42, -3.0) + [label("Day 400", 0.82, 0.2, 0.2, keys + 0.2)]
            + [loop(0.71, 0.55, 0.2, 0.22, keys + 1.0, seed=3),
               caption("same keys. same flat.", 0.7, 0.82, 0.4, keys + 1.6),
               caption("somehow less exciting.", 0.7, 0.88, 0.4, keys + 2.2, highlight="somehow less exciting.")])


beat(S, "The promotion becomes your job.", "day 1, day 400", day1_day400)
keyline(S, "The money becomes a number", "clip-chart", "The number grew. The feeling didn't.", "The feeling didn't.",
        said="a number you want to grow")
F(S, "And the relationship becomes", "clip-phone-dark")
thought(S, "Nothing went wrong.", [("Nothing went wrong.", "", None), ("You didn't lose a thing.", "lose a thing.", "You didn't lose")])
keyline(S, "But the feeling you imagined", "art-hammershoi-dust", "But the feeling you imagined doesn't stay.", "doesn't stay.")
question(S, "So why does wanting", "Why does wanting last longer than having?", "than having?")
keyline(S, "Maybe because we're using", "art-wanderer", "A biological system… used for a purpose it was never designed to serve.",
        "never designed to serve.", said="for a purpose")


def staircase(t):
    """The five levels as a journey back in time: today at the top, the oldest reason further down."""
    out = [label("Five levels down", 0.28, 0.3, 0.46, t + 0.2, align="left", highlight="Five levels"),
           text("Each level down, the reason gets older… and stranger.", "statement", 0.28, 0.46, 0.46, at(S, "Each level down"),
                align="left", highlight="older… and stranger.")]
    first, oldest = at(S, "We start with what you can feel"), at(S, "We end tens of thousands")
    return out + journey(STOPS, t + 0.4, step=0.25) + journey_mark(0, first, STOPS, 2) + journey_mark(2, oldest, STOPS, 4)


beat(S, "The answer sits at the bottom", "five levels", staircase)

# --- level 1: the finish line that moves --------------------------------------------------------
S = "s02-finish-line"
level(S, 1, "The finish line that moves", "today", highlight="moves")
F(S, "Think about the first week", "art-hammershoi-strandgade", crop=(0.0, 0.1, 0.6, 1.0))
F(S, "You notice everything.", "art-friedrich-window", crop=(0.2, 0.2, 0.8, 0.95))
F(S, "You walk from room to room", "clip-emptyflat")
beat(S, "Then three weeks pass.", "week 3", lambda t: full("clip-unboxing", t, clip=True)
     + line_card("Week 3", t + 0.3, style="label", x=0.14, y=0.1, width=0.2))


def adaptation(t):
    """How a good change feels over time: a jump, then a slow slide back to the old baseline."""
    hard = at(S, "Something that hits you hard")
    pts = [(0, 0.22), (0.18, 0.22), (0.2, 0.92), (0.3, 0.8), (0.45, 0.55), (0.62, 0.38), (0.8, 0.28), (1.0, 0.25)]
    return [label("How a good change feels, over time", 0.5, 0.08, 0.7, t + 0.2),
            text("Hedonic adaptation", "heading", 0.5, 0.18, 0.7, at(S, "hedonic adaptation"), highlight="adaptation"),
            shape("line", 0.5, 0.82, 0.76, 0.006, t + 0.3, color="ink", fade_in=0.5, enter="none"),
            caption("time", 0.86, 0.87, 0.1, t + 0.5),
            curve_layer(pts, hard),
            caption("the new thing", 0.3, 0.3, 0.2, hard + 0.6, highlight="the new thing"),
            caption("the new normal", 0.78, 0.56, 0.24, hard + 3.2)]


def curve_layer(pts, start, color="accent", dur=3.0, box=(0.5, 0.55, 0.76, 0.5)):
    x, y, w, h = box
    return shape("curve", x, y, w, h, start, points=[(round(a, 3), round(b, 3)) for a, b in pts], color=color,
                 reveal="draw", fade_in=dur, enter="none")


beat(S, "Psychologists call this", "adaptation curve", adaptation)


def four_prints(t, items, said):
    """Pictures dropping onto the desk in a loose 2x2, each with a mono label, each when it is said."""
    spots = [(0.27, 0.3, -2.0), (0.71, 0.29, 1.5), (0.29, 0.73, 1.0), (0.72, 0.72, -1.5)]
    out = []
    for (asset, name), (x, y, tilt), phrase in zip(items, spots, said):
        s = at(S, phrase) if phrase else t
        out += pr(asset, s, x, y, 0.34, 0.33, tilt) + [label(name, x, y + 0.215, 0.3, s + 0.2)]
    return out


beat(S, "It happens with homes.", "homes, salaries, possessions, achievements",
     lambda t: four_prints(t, [("clip-key-door", "homes"), ("clip-payslip", "salaries"), ("clip-bags", "possessions"),
                               ("clip-trophy", "achievements")], [None, "With salaries.", "With possessions.", "With achievements."]))
keyline(S, "And the goal that once looked", "clip-trophy", "…becomes the starting line for the next goal.", "starting line",
        said="becomes the starting line", zoom=(1.15, 1.0))


def treadmill(t):
    """The loop: chase, rise, adjust, chase again, each step lit as it is said."""
    ring = (0.5, 0.58, 0.26, 0.46)
    steps = [("chase", 0.5, 0.35, 0.5, 0.29, "You chase an improvement."), ("feel the rise", 0.63, 0.58, 0.76, 0.58, "You feel the rise."),
             ("adjust", 0.5, 0.81, 0.5, 0.88, "You adjust."), ("chase again", 0.37, 0.58, 0.24, 0.58, "And you start chasing again.")]
    out = [text("The hedonic treadmill", "heading", 0.5, 0.12, 0.7, at(S, "the hedonic treadmill"), highlight="treadmill"),
           shape("ring", *ring, t + 0.5, color="mist", dashed=True, fade_in=0.6, enter="none"),
           shape("icon", 0.5, 0.56, 0.06, 0.1, t + 0.6, icon="loop", color="dim", reveal="draw", fade_in=1.0, enter="none")]
    for name, x, y, lx, ly, phrase in steps:
        s = at(S, phrase)
        out += [shape("circle", x, y, 0.016, 0.028, s, color="accent", fade_in=0.25, enter="none"),
                text(name, "bold", lx, ly, 0.22, s + 0.1, fade_in=0.3)]
    return out


beat(S, "Some people call this", "treadmill loop", treadmill)
beat(S, "But don't take the treadmill", "caveat", lambda t: pr("art-prison-treadmill", t, 0.36, 0.5, 0.5, 0.62, -1.5)
     + [label("A caveat", 0.8, 0.34, 0.3, t + 0.4, highlight="A caveat"),
        caption("people adapt at different speeds", 0.8, 0.44, 0.3, at(S, "People adapt at different speeds")),
        caption("not every change fades the same way", 0.8, 0.52, 0.3, at(S, "Not every change fades"))])
F(S, "Health, money worries", "art-fildes-doctor", zoom=(1.0, 1.12))
F(S, "real loss", "art-israels-alone", zoom=(1.0, 1.12))
thought(S, "Still, the pattern", [("The extraordinary becomes ordinary.", "ordinary.", "The extraordinary")])
keyline(S, "And that's why the next milestone", "art-frith-railway", "You're also chasing the feeling you imagine will come with it.",
        "the feeling", said="But you're also chasing", crop=(0.1, 0.1, 0.7, 0.9))
question(S, "So why does the chase", "Why does the chase feel stronger than the prize?", "than the prize?")

# --- level 2: wanting is not liking -------------------------------------------------------------
S = "s03-wanting"
level(S, 2, "Wanting is not liking.", "inside your head", highlight="not liking.")
beat(S, "In the 1990s", "Berridge and Robinson",
     lambda t: name_card(t, "Kent Berridge & Terry Robinson", "Neuroscientists  ·  the 1990s"))
beat(S, "Wanting something.", "wanting / liking", lambda t: [
    label("Two things we treat as one", 0.5, 0.3, 0.6, t + 0.2),
    text("Wanting.", "heading", 0.33, 0.5, 0.4, t + 0.3),
    text("≠", "heading", 0.5, 0.5, 0.1, at(S, "And liking it.") - 0.2),
    text("Liking.", "heading", 0.67, 0.5, 0.4, at(S, "And liking it."), highlight="Liking.")])
F(S, "Think about the last time", "clip-notify")
F(S, "You waited for the buzz.", "art-vermeer-letter", crop=(0.15, 0.1, 0.85, 0.8))
F(S, "You imagined what it would say.", "art-vermeer-lacemaker", crop=(0.2, 0.1, 0.9, 0.8))
F(S, "Then it arrived.", "art-vermeer-lute", drift=(-0.02, 0))


def wait_vs_have(t):
    have = t + 2.4
    return [label("Two different experiences", 0.5, 0.22, 0.6, t + 0.2, highlight="different"),
            text("the waiting", "bold", 0.16, 0.42, 0.26, t + 0.4),
            shape("block", 0.6, 0.42, 0.6, 0.07, t + 0.6, color="cobalt", reveal="draw", fade_in=1.8, enter="none"),
            text("the having", "bold", 0.16, 0.6, 0.26, have),
            shape("block", 0.355, 0.6, 0.11, 0.07, have + 0.2, color="accent", reveal="draw", fade_in=0.4, enter="none"),
            caption("(a few seconds later… you were checking something else)", 0.5, 0.8, 0.8, have + 0.9)]


beat(S, "The waiting and the having", "waiting vs having", wait_vs_have)


def two_systems(t):
    one, other = at(S, "One drives you"), at(S, "The other produces")
    return [label("Two systems, one brain", 0.5, 0.2, 0.6, t + 0.2),
            shape("frame", 0.3, 0.52, 0.34, 0.4, one, color="cobalt", fade_in=0.4, enter="none"),
            text("Wanting", "heading", 0.3, 0.45, 0.3, one + 0.2),
            caption("drives you to go and get it", 0.3, 0.6, 0.28, one + 0.5),
            shape("frame", 0.7, 0.52, 0.34, 0.4, other, color="accent", fade_in=0.4, enter="none"),
            text("Liking", "heading", 0.7, 0.45, 0.3, other + 0.2, highlight="Liking"),
            caption("the pleasure when you get it", 0.7, 0.6, 0.28, other + 0.5)]


beat(S, "Berridge's work suggests", "two systems", two_systems)


def rats(t):
    """Berridge & Robinson: rats with almost no dopamine still liked sugar but stopped going to get it."""
    like, lost = at(S, "still showed normal pleasure"), at(S, "What they lost")
    return [label("Berridge & Robinson  ·  1998", 0.5, 0.12, 0.6, t + 0.2, highlight="1998"),
            text("Rats with almost no dopamine", "bold", 0.5, 0.22, 0.8, t + 0.4),
            *pr("clip-sugar", t + 0.6, 0.82, 0.62, 0.22, 0.26, 3.0),
            text("liking", "label", 0.14, 0.45, 0.14, like),
            shape("block", 0.42, 0.45, 0.42, 0.08, like + 0.2, color="accent", reveal="draw", fade_in=1.0, enter="none"),
            caption("sugar still tastes great", 0.42, 0.53, 0.42, like + 1.0),
            text("wanting", "label", 0.14, 0.68, 0.14, lost),
            shape("block", 0.235, 0.68, 0.05, 0.08, lost + 0.2, color="cobalt", reveal="draw", fade_in=0.3, enter="none"),
            caption("can't be bothered to fetch it", 0.42, 0.76, 0.42, lost + 0.8, highlight="can't be bothered")]


beat(S, "In his experiments", "rats", rats)
F(S, "Most of the time", "clip-bags", zoom=(1.12, 1.0))


def want_vs_enjoy(t):
    enjoy = at(S, "and enjoy it far less")
    return [label("They can come apart", 0.5, 0.2, 0.6, t + 0.2),
            text("how badly you wanted it", "caption", 0.5, 0.36, 0.6, t + 0.6),
            shape("block", 0.5, 0.43, 0.7, 0.07, t + 0.8, color="cobalt", reveal="draw", fade_in=1.4, enter="none"),
            text("how much you enjoyed it", "caption", 0.5, 0.58, 0.6, enjoy),
            shape("block", 0.325, 0.65, 0.35, 0.07, enjoy + 0.2, color="accent", reveal="draw", fade_in=0.8, enter="none")]


beat(S, "But they can come apart.", "want vs enjoy", want_vs_enjoy)
F(S, "You spend weeks researching", "clip-reviews")
beat(S, "Then, a month later", "pocket", lambda t: pr("clip-pocket", t, 0.42, 0.5, 0.52, 0.56, -2.0)
     + [caption("just another object", 0.82, 0.5, 0.28, t + 1.2, highlight="just another")])
F(S, "You open an app", "clip-scroll-feed")
keyline(S, "None of this proves", "clip-phone-dark", "How badly you want something doesn't tell you how much you'll enjoy having it.",
        "how much you'll enjoy", said="How badly you want")
question(S, "Which raises an odd question.", "Why would a brain want more than it enjoys?", "more than it enjoys?")

# --- level 3: a world that didn't care -----------------------------------------------------------
S = "s04-ancestors"
level(S, 3, "A world that didn't care if you were happy", "tens of millennia ago", highlight="didn't care")
F(S, "Picture one of your ancestors", "art-cole-savage", crop=(0.1, 0.2, 0.7, 0.9))


def no_list(t):
    out = []
    for i, (asset, name, phrase) in enumerate([("clip-emptywallet", "No salary.", "No salary."),
                                                ("clip-emptychair", "No promotion.", "No promotion."),
                                                ("clip-phoneoff", "No feed.", "No feed to compare")]):
        s = at(S, phrase) if i else t + 0.1
        x = 0.2 + i * 0.3
        out += pr(asset, s, x, 0.45, 0.25, 0.36, (-2, 1.5, -1)[i]) + [text(name, "bold", x, 0.75, 0.28, s + 0.2, highlight=name)]
    return out


beat(S, "No salary.", "no salary, no promotion, no feed", no_list)
F(S, "But plenty of problems.", "art-bruegel-hunters", zoom=(1.0, 1.15))
F(S, "Food has to be found.", "art-piero-hunt", drift=(0.03, 0))
F(S, "Predators have to be avoided.", "art-stubbs-lion", zoom=(1.0, 1.15))
F(S, "The group has to be kept", "clip-groupfire")
F(S, "And the weather can turn", "art-turner-storm", zoom=(1.0, 1.12))
keyline(S, "In that world, staying content", "art-bruegel-hunters", "Staying content for too long could be dangerous.", "dangerous.",
        crop=(0.4, 0.3, 1.0, 1.0))
F(S, "Someone who stops looking", "art-bruegel-harvest", crop=(0.3, 0.3, 0.9, 1.0))
F(S, "Someone who feels too comfortable", "art-stubbs-lion", crop=(0.2, 0.1, 0.9, 0.9), zoom=(1.0, 1.15))
F(S, "Someone who loses interest", "clip-campfire2", zoom=(1.1, 1.0))
thought(S, "Feeling satisfied mattered.", [("Feeling satisfied mattered.", "", None),
                                          ("But so did feeling dissatisfied again.", "dissatisfied again.", "But so did")])
beat(S, "This is where evolution", "Darwin", lambda t: pr("art-darwin-tree", t, 0.34, 0.48, 0.4, 0.66, -2.0)
     + pr("art-darwin-cameron", t + 0.8, 0.74, 0.5, 0.26, 0.5, 2.5)
     + [label("Darwin's notebook  ·  1837", 0.34, 0.9, 0.4, t + 0.5), label("Charles Darwin  ·  c. 1868", 0.74, 0.86, 0.4, t + 1.1)])


def job_description(t):
    """Natural selection's job description, read line by line: what it doesn't do, and the one thing it does."""
    rows = [("plan ahead", "doesn't plan", False), ("set goals", "It sets no goals", False),
            ("make anyone happy", "It never asks what would make", False),
            ("make traits that leave descendants more common", "Traits simply become", True)]
    out = [label("Natural selection  ·  job description", 0.5, 0.15, 0.7, t + 0.1, highlight="job description")]
    for i, (what, phrase, yes) in enumerate(rows):
        s = at(S, phrase)
        y = 0.32 + i * 0.13
        out += [shape("icon", 0.2, y, 0.035, 0.06, s, icon="check" if yes else "cross", color="ink" if yes else "accent",
                      reveal="draw", fade_in=0.4, enter="none"),
                text(what, "bold" if yes else "statement", 0.55, y, 0.66, s + 0.1, align="left", highlight=what if yes else "")]
    return out


beat(S, "Natural selection doesn't plan.", "job description", job_description)


def venn(t):
    over, apart = at(S, "Sometimes those overlap."), at(S, "Sometimes they don't.")
    return [label("What evolution favours", 0.5, 0.12, 0.6, t + 0.1),
            shape("circle", 0.4, 0.5, 0.36, 0.64, t + 0.3, color="accent", opacity=0.28, fade_in=0.5, enter="none"),
            text("feels the best", "bold", 0.33, 0.5, 0.18, t + 0.5),
            shape("circle", 0.6, 0.5, 0.36, 0.64, at(S, "It favours whatever"), color="cobalt", opacity=0.28, fade_in=0.5, enter="none"),
            text("leaves children behind", "bold", 0.68, 0.5, 0.2, at(S, "It favours whatever") + 0.2),
            caption("sometimes these overlap", 0.5, 0.87, 0.4, over), caption("sometimes they don't", 0.5, 0.93, 0.4, apart, highlight="don't")]


beat(S, "Evolution doesn't favour", "feels best vs leaves descendants", venn)


def costs(t):
    """Each bad feeling and what it buys: read row by row."""
    rows = [("Hunger", "unpleasant", "gets you fed", "Hunger is unpleasant"), ("Fear", "uncomfortable", "keeps you alive", "Fear is uncomfortable"),
            ("Desire", "distracting", "leads to children", "Desire is distracting"),
            ("Belonging", "exhausting", "was survival", "The need to belong")]
    out = [label("How it feels", 0.45, 0.13, 0.3, t + 0.1), label("What it does", 0.75, 0.13, 0.3, t + 0.1, highlight="What it does")]
    for i, (name, feels, does, phrase) in enumerate(rows):
        s = at(S, phrase)
        y = 0.28 + i * 0.17
        out += [text(name, "bold", 0.17, y, 0.22, s), text(feels, "caption", 0.45, y, 0.26, s + 0.3),
                arrow((0.55, y), (0.63, y), s + 0.8), text(does, "statement", 0.77, y, 0.3, s + 1.1, highlight=does)]
    return out


beat(S, "Hunger is unpleasant", "costs and what they buy", costs)
keyline(S, "These feelings aren't flaws", "art-homer-gulf", "These feelings aren't flaws in the system.", "flaws", crop=(0.2, 0.2, 0.8, 0.9))
keyline(S, "They are the system.", "art-fildes-casual", "They are the system.", "the system.", crop=(0.3, 0.1, 0.9, 0.8), style="bold")
question(S, "So what happens when a system", "What happens when a system built for motivation is asked for permanent satisfaction?",
         "permanent satisfaction?")
beat(S, "And what happens when you take it", "then / now", lambda t: pr("art-piero-hunt", t, 0.3, 0.48, 0.4, 0.5, -2.0)
     + [label("built here", 0.3, 0.82, 0.3, t + 0.3)]
     + pr("clip-neonstore", t + 1.2, 0.72, 0.5, 0.38, 0.48, 2.0)
     + [label("running here", 0.72, 0.84, 0.3, t + 1.4, highlight="running here")])

# --- level 4: the ancient mind in a modern feed ---------------------------------------------------
S = "s05-mismatch"
level(S, 4, "The ancient mind in a modern feed", "then × now", highlight="modern feed")
F(S, "For almost all of human history", "art-bruegel-harvest", zoom=(1.1, 1.0))
F(S, "Food took effort.", "art-millet-gleaners", drift=(0.03, 0))


def few_dozen(t):
    return [label("Your circle, then", 0.3, 0.18, 0.4, t + 0.1),
            shape("dotgrid", 0.3, 0.5, 0.3, 0.42, t + 0.3, grid=(8, 5), color="ink", fade_in=0.8, enter="none"),
            caption("a few dozen people you actually knew", 0.3, 0.8, 0.4, at(S, "people you actually knew"), highlight="actually knew")]


beat(S, "Your circle was a few dozen", "a few dozen", few_dozen)
F(S, "Now look at where that same mind", "art-cole-consummation", drift=(-0.03, 0))
F(S, "Food arrives in minutes.", "clip-delivery")
F(S, "Entertainment never stops.", "clip-binge")
keyline(S, "The shop never closes.", "clip-neonstore", "Open 24/7. So is the wanting.", "So is the wanting.", style="bold")
F(S, "And your phone shows you", "clip-photos-phone")
keyline(S, "There is always something else", "clip-scroll-feed", "Always something else to see, buy, watch, compare or chase.",
        "compare or chase.")
F(S, "Our hunger for novelty", "art-frith-railway", crop=(0.1, 0.1, 0.7, 0.9))


def mismatch(t):
    return (pr("art-piero-hunt", t, 0.25, 0.52, 0.34, 0.44, -2.0) + [label("shaped here", 0.25, 0.82, 0.3, t + 0.3)]
            + pr("clip-scroll-feed", t + 0.8, 0.75, 0.52, 0.3, 0.44, 2.0) + [label("running here", 0.75, 0.82, 0.3, t + 1.0, highlight="running here")]
            + [arrow((0.45, 0.52), (0.57, 0.52), t + 1.4),
               text("An evolutionary mismatch", "heading", 0.5, 0.14, 0.8, at(S, "An evolutionary mismatch"), highlight="mismatch")])


beat(S, "Evolutionary researchers have a name", "mismatch", mismatch)
F(S, "Take status.", "art-hogarth-tete", drift=(0.03, 0))
F(S, "who would share food with you", "art-steen-feast", zoom=(1.0, 1.12))
F(S, "Paying attention to how others", "art-hogarth-beer", zoom=(1.0, 1.12))


def everyone(t):
    marked = [i for i in range(56 * 24) if (i * 7919) % 37 == 0]
    return [label("Your comparison group", 0.5, 0.1, 0.6, t + 0.1),
            text("Then: a few dozen.", "bold", 0.25, 0.2, 0.4, t + 0.2),
            shape("dotgrid", 0.25, 0.52, 0.26, 0.36, t + 0.3, grid=(8, 5), color="ink", fade_in=0.5, enter="none"),
            text("Now: everyone.", "bold", 0.7, 0.2, 0.4, t + 1.6, highlight="everyone."),
            shape("dotgrid", 0.7, 0.53, 0.46, 0.56, t + 1.8, grid=(56, 24), color="dim", fade_in=1.6, enter="none"),
            shape("dotgrid", 0.7, 0.53, 0.46, 0.56, t + 3.0, grid=(56, 24), color="accent", marked=marked, only_marked=True,
                  fade_in=1.0, enter="none"),
            caption("everyone's best day, every day", 0.7, 0.88, 0.46, t + 3.4)]


beat(S, "But now the comparison group", "everyone", everyone)
F(S, "You wake up in an ordinary room.", "clip-binge", zoom=(1.12, 1.0))
F(S, "You open your phone.", "clip-photos-phone", zoom=(1.12, 1.0))


def reference_point(t):
    ref, small = at(S, "Your reference point has."), at(S, "And a life that felt fine")
    return [label("Same life, new yardstick", 0.5, 0.12, 0.6, t + 0.1),
            shape("line", 0.5, 0.62, 0.76, 0.008, t + 0.3, color="ink", reveal="draw", fade_in=1.0, enter="none"),
            text("your life", "bold", 0.2, 0.68, 0.2, t + 0.6),
            curve_layer([(0, 0.25), (0.3, 0.3), (0.55, 0.55), (0.8, 0.8), (1.0, 0.92)], ref, dur=2.0, box=(0.5, 0.42, 0.76, 0.44)),
            text("your reference point", "bold", 0.78, 0.18, 0.34, ref + 1.4, highlight="reference point"),
            caption("fine yesterday… small today", 0.5, 0.86, 0.5, small, highlight="small today")]


beat(S, "Your life hasn't changed.", "reference point", reference_point)
beat(S, "In 2025, the philosopher", "Höffken", lambda t: name_card(t, "Ole Höffken", "Journal of Happiness Studies  ·  2025"))


def argument(t):
    return [label("Evolutionary Conditions of Happiness", 0.5, 0.2, 0.8, t + 0.1),
            serif("Our feelings are part of a biological motivation system.", 0.5, 0.42, 0.78, t + 0.4, highlight="motivation system."),
            serif("Modern life creates mismatches with the world we evolved in.", 0.5, 0.62, 0.78, at(S, "and it argues"),
                  highlight="mismatches")]


beat(S, "It describes our feelings", "the argument", argument)
keyline(S, "It's a new line of research", "art-steen-feast", "Nobody claims it explains all modern unhappiness.", "all modern unhappiness.",
        crop=(0.2, 0.2, 0.8, 0.9), said="nobody claims")
F(S, "We've built a world", "clip-crowd")


def two_questions(t):
    second = at(S, "It's whether we can still tell")
    return [label("So the question isn't only…", 0.5, 0.22, 0.7, t + 0.1),
            text("Can we get what we want?", "heading", 0.5, 0.38, 0.8, t + 0.3, highlight="what we want?"),
            label("…it's", 0.5, 0.55, 0.3, second),
            text("Can we still tell when enough is enough?", "heading", 0.5, 0.7, 0.84, second + 0.2, highlight="enough is enough?")]


beat(S, "So the question isn't only", "two questions", two_questions)
F(S, "And this deep down", "clip-phoneoff")

# --- level 5: two kinds of happiness --------------------------------------------------------------
S = "s06-two-happiness"
level(S, 5, "Two kinds of happiness", "the bottom", highlight="Two kinds")


def recap(t):
    rows = [("Level 3", "evolution rewards descendants, not happiness", "If evolution rewards"),
            ("Level 2", "wanting can outlast liking", "if wanting can outlast"),
            ("Level 1", "every good feeling fades", "and if every good feeling")]
    out = [label("So far", 0.5, 0.18, 0.4, t + 0.1)]
    for i, (lv, what, phrase) in enumerate(rows):
        s = at(S, phrase)
        y = 0.36 + i * 0.15
        out += [text(lv, "label", 0.22, y, 0.18, s, highlight=lv), text(what, "bold", 0.58, y, 0.6, s + 0.2, align="left")]
    return out


beat(S, "If evolution rewards", "recap", recap)
keyline(S, "were we simply never meant", "art-friedrich-window", "Were we simply never meant to be happy?", "to be happy?", style="bold")
thought(S, "No. That would be", [("No.", "", None), ("That would be one more mistake.", "one more mistake.", "That would be")])
F(S, "Evolution not aiming", "art-cassatt-mother")
F(S, "Safety, good relationships", "clip-couple", zoom=(1.12, 1.0))
F(S, "The key is that happiness", "clip-groupfire", zoom=(1.12, 1.0))
beat(S, "In 2001, the psychologists", "Ryan and Deci", lambda t: name_card(t, "Richard Ryan & Edward Deci", "Psychologists  ·  2001"))


def two_columns(t):
    second = at(S, "The second is eudaimonic")
    return [text("Hedonic", "heading", 0.28, 0.3, 0.4, t + 0.1, highlight="Hedonic"),
            shape("line", 0.28, 0.4, 0.2, 0.006, t + 0.3, color="accent", reveal="draw", fade_in=0.5, enter="none"),
            serif("pleasure", 0.28, 0.5, 0.3, at(S, "Pleasure")), serif("enjoyment", 0.28, 0.6, 0.3, at(S, "enjoyment")),
            serif("avoiding pain", 0.28, 0.7, 0.3, at(S, "avoiding pain")),
            text("Eudaimonic", "heading", 0.72, 0.3, 0.44, second),
            shape("line", 0.72, 0.4, 0.2, 0.006, second + 0.2, color="cobalt", reveal="draw", fade_in=0.5, enter="none"),
            serif("meaning", 0.72, 0.5, 0.3, at(S, "Meaning, growth")), serif("growth", 0.72, 0.6, 0.3, at(S, "growth, living")),
            serif("living fully as the person you are", 0.72, 0.74, 0.4, at(S, "living fully"))]


beat(S, "The first is hedonic", "hedonic / eudaimonic", two_columns)


def overlap(t):
    return [shape("circle", 0.42, 0.5, 0.3, 0.53, t, color="accent", opacity=0.3, fade_in=0.5, enter="none"),
            shape("circle", 0.58, 0.5, 0.3, 0.53, t + 0.3, color="cobalt", opacity=0.3, fade_in=0.5, enter="none"),
            text("pleasure", "bold", 0.36, 0.5, 0.18, t + 0.4), text("meaning", "bold", 0.64, 0.5, 0.18, t + 0.6),
            caption("they overlap. they aren't the same.", 0.5, 0.88, 0.6, at(S, "But they aren't the same."), highlight="aren't the same.")]


beat(S, "They overlap.", "overlap", overlap)
F(S, "You can enjoy something", "clip-toast", zoom=(1.12, 1.0))
F(S, "And you can do something hard", "clip-woodwork")
beat(S, "Learning a difficult skill.", "hard things that matter",
     lambda t: four_prints(t, [("clip-piano", "learning a skill"), ("art-chardin-lesson", "caring for someone"),
                               ("clip-woodwork", "building over years"), ("clip-pottery", "a purpose")],
                           [None, "Caring for someone.", "Building something over years.", "Committing to a purpose"]))
F(S, "None of these feel good", "art-cassatt-mother", crop=(0.1, 0.0, 0.9, 0.7))
keyline(S, "And still, they can give you", "clip-pottery", "Something deeper than pleasure.", "deeper", zoom=(1.12, 1.0))
F(S, "Maybe the trouble starts", "clip-notify", zoom=(1.12, 1.0))
keyline(S, "Because when that feeling fades", "art-hammershoi-strandgade", "Sometimes the feeling was never meant to last.",
        "never meant to last.", said="When sometimes")
question(S, "So what does that leave us with?", "So what does that leave us with?", "leave us with?", kicker="Back to the start")

# --- the bottom: the question worth asking ---------------------------------------------------------
S = "s07-bottom"
F(S, None, "art-dehooch-visit", "back to the start", zoom=(1.12, 1.0))
F(S, "They got the thing", "clip-key-door", zoom=(1.12, 1.0))
thought(S, "Maybe nothing is wrong.", [("Maybe nothing is wrong.", "nothing is wrong.", None)])
F(S, "Maybe they've just met", "art-stubbs-lion", drift=(0.03, 0))


def abilities(t):
    words = [("to adapt.", "The ability to adapt."), ("to want.", "To want."), ("to chase.", "To chase."),
             ("to see new possibilities.", "To see new possibilities.")]
    out = [label("One of the oldest features of being human", 0.5, 0.2, 0.8, t + 0.1)]
    for i, (w, phrase) in enumerate(words):
        out.append(text(w, "heading", 0.5, 0.36 + i * 0.13, 0.8, at(S, phrase), highlight=w if i == 1 else ""))
    return out


beat(S, "The ability to adapt.", "abilities", abilities)
F(S, "That ability helped", "art-cole-savage")
F(S, "The answer isn't to kill ambition", "clip-promotion", zoom=(1.12, 1.0))
question(S, "But it might be worth questioning", "Will the next achievement finally settle everything?", "settle everything?",
         kicker="One assumption worth questioning", said="That the next achievement")
beat(S, "Evolution gave us motivations.", "no manual", lambda t: pr("art-darwin-tree", t, 0.4, 0.5, 0.44, 0.7, -2.0)
     + [caption("motivations: included", 0.8, 0.44, 0.3, t + 0.8),
        caption("manual: not included", 0.8, 0.52, 0.3, at(S, "It never gave us a manual"), highlight="not included")])
keyline(S, "It gave us the ability", "art-cole-desolation", "It gave us the ability to want more.", "to want more.")
F(S, "What we do with that ability", "art-bruegel-hunters", crop=(0.0, 0.0, 0.6, 0.7))


def three_things(t):
    cols = [("what pulls at you", "wanting", "what pulls at you"), ("what truly brings you joy", "liking", "what truly brings you joy"),
            ("what gives your life meaning", "meaning", "what gives your life meaning")]
    out = [label("Learning to tell the difference between", 0.5, 0.2, 0.8, t + 0.2)]
    for i, (line, tag, phrase) in enumerate(cols):
        s = at(S, phrase)
        x = 0.2 + i * 0.3
        out += [text(tag, "label", x, 0.4, 0.26, s, highlight=tag if i == 2 else ""), text(line, "statement", x, 0.55, 0.27, s + 0.2)]
    return out


beat(S, "Maybe happiness isn't reaching", "three things", three_things)
F(S, "The next thing you want", "art-millet-gleaners", zoom=(1.0, 1.1))
keyline(S, "Evolution can explain", "art-wanderer", "It can't tell you whether that thing is worth having.", "worth having.",
        said="It can't tell you")
thought(S, "That part is yours.", [("That part is yours.", "yours.", None)])
# the comment question stays up through the 11 s end hold (scenes.json hold_after_seconds): room for YouTube's end screen
beat(S, "So tell me in the comments.", "your turn", lambda t: pr("art-friedrich-window", t, 0.78, 0.48, 0.26, 0.66, -2.0)
     + [label("Your turn", 0.3, 0.26, 0.5, t + 0.2, align="left", highlight="Your turn"),
        serif("What's one thing you wanted for years…", 0.33, 0.42, 0.56, at(S, "What's one thing"), align="left"),
        serif("and then stopped noticing once you had it?", 0.33, 0.58, 0.56, at(S, "and then stopped noticing"), align="left",
              highlight="stopped noticing"),
        caption("tell us in the comments", 0.3, 0.76, 0.5, at(S, "What's one thing") + 1.5, align="left")])

print(plan.save(), len(plan.beats), "beats")
