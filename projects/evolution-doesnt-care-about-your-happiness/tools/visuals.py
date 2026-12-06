"""The visual plan for "Evolution Doesn't Care About Your Happiness", in The Descent style (docs/OPERATIONS.md).

Every beat is pinned to the phrase it sits under (``Plan.at``), so run this after the narration is imported:

    .venv/bin/python projects/evolution-doesnt-care-about-your-happiness/tools/visuals.py

The owner approved the paintings (collage, 2026-11-10) and the nine Pexels clips ("Use your picks"); round 2 (owner's notes on
the preview, 2026-11-11): new pictures matched line by line (research/visual-plan-2.jpg), question cards, an 11 s end hold.
Pictures repeat at most a couple of times; the bottom revisits earlier levels on purpose.
"""
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[1] / "src"))
from reckoning_pipeline.templates import TEMPLATES, Plan  # noqa: E402
from reckoning_pipeline.templates.bank import _dim, _leak, _picture  # noqa: E402
from reckoning_pipeline.templates.kit import bold, lab  # noqa: E402

T = {k: v.build for k, v in TEMPLATES.items()}
CLIPS = set(("clip-key-door", "clip-keys-table", "clip-phone-dark", "clip-unboxing", "clip-scroll-feed", "clip-campfire",
                     "clip-delivery", "clip-crowd", "clip-photos-phone", "clip-promotion", "clip-bank", "clip-couple", "clip-toast",
                     "clip-chart", "clip-emptyflat", "clip-payslip", "clip-bags", "clip-trophy", "clip-gymtread", "clip-notify",
                     "clip-sugar", "clip-reviews", "clip-pocket", "clip-emptywallet", "clip-emptychair", "clip-phoneoff",
                     "clip-campfire2", "clip-groupfire", "clip-binge", "clip-neonstore", "clip-piano", "clip-woodwork",
                     "clip-pottery"))
plan = Plan(P)
LEAD = 0.25     # a picture lands a moment before its words


def with_crop(layers, crop):
    """Frame a detail of the first picture: crop = (left, top, right, bottom) fractions of the source."""
    for la in layers:
        if la["kind"] == "image":
            la["crop"] = crop
            break
    return layers


def still(asset, t, crop=None, zoom=(1.0, 1.1), drift=(0.0, 0.0)):
    """A moving picture on its own (paintings get a light leak; clips play as they are)."""
    clip = asset in CLIPS
    out = [_picture(asset, t, clip=clip, zoom=zoom, drift=drift)]
    if not clip:
        out.append(_leak(t + 0.5, opacity=0.3))
    return with_crop(out, crop) if crop else out


def name_card(bg, t, name, note):
    """A living researcher: the name over a darkened painting, never a photo."""
    return [_picture(bg, t, zoom=(1.05, 1.0)), _dim(t, 0.6), bold(name.upper(), 0.5, 0.47, 0.8, t + 0.4),
            lab(note, 0.5, 0.56, 0.6, t + 1.0)]


def at(scene, phrase, nth=0):
    return max(plan.at(scene, phrase, nth) - LEAD, 0.0)


def beat(scene, phrase, takeaway, build, nth=0):
    t = 0.0 if phrase is None else at(scene, phrase, nth)
    plan.add(scene, t, takeaway, build(t))


def keyline(scene, phrase, asset, line, highlight="", crop=None, said=None):
    """A key line typed on over a darkened picture; ``said`` is the phrase the line is typed with (default: phrase)."""
    def build(t):
        typed = at(scene, said) if said else t + 0.3
        layers = T["descent_keyline"](t, asset, (line, typed, highlight), clip=asset in CLIPS)
        return with_crop(layers, crop) if crop else layers
    beat(scene, phrase, line, build)


def level(scene, asset, number, title, sub):
    beat(scene, None, f"Level {number}: {title}", lambda t: T["descent_level"](t, asset, number, title, sub=sub))


def burst(scene, phrase, items, line=None, every=0.22):
    def build(t):
        typed = (line[0], at(scene, line[1]), line[2]) if line else None
        return T["descent_burst"](t, [(i, "clip") if i in CLIPS else i for i in items], every=every, line=typed)
    beat(scene, phrase, "burst", build)


def double(scene, phrase, a, b, line=None):
    def build(t):
        typed = (line[0], at(scene, line[1]), line[2]) if line else None
        return T["descent_double"](t, a, b, line=typed, first_clip=a in CLIPS, second_clip=b in CLIPS)
    beat(scene, phrase, "double exposure", build)


# --- cold open ---------------------------------------------------------------------------------
S = "s01-cold-open"
beat(S, None, "open", lambda t: T["descent_open"](t, "art-dehooch-visit", ("You've wanted it for five years.", 0.4, "five years.")))
beat(S, "Maybe it's the promotion", "promotion", lambda t: still("clip-promotion", t))
beat(S, "A number in your bank account", "bank", lambda t: still("clip-bank", t))
beat(S, "The apartment you've pictured", "key", lambda t: still("clip-key-door", t))
beat(S, "The relationship you hoped for", "relationship", lambda t: still("clip-couple", t))
beat(S, "And for a little while", "glow", lambda t: still("art-dehooch-visit", t, crop=(0.35, 0.1, 0.95, 0.9)))
beat(S, "You tell people about it.", "telling", lambda t: still("clip-toast", t))
beat(S, "You look at what you've built", "built", lambda t: still("art-moneychanger", t, drift=(-0.03, 0)))
beat(S, "Then, slowly, something shifts.", "shift", lambda t: still("art-hammershoi-strandgade", t, zoom=(1.12, 1.0)))
keyline(S, "The promotion becomes your job.", "clip-promotion", "The promotion becomes your job.", "your job.")
keyline(S, "The apartment becomes", "clip-keys-table", "The apartment becomes the place where you leave your keys.", "your keys.")
beat(S, "The money becomes a number", "chart", lambda t: still("clip-chart", t))
beat(S, "And the relationship becomes", "ordinary", lambda t: still("clip-phone-dark", t))
keyline(S, "Nothing went wrong.", "art-moneychanger", "Nothing went wrong.", "wrong.", crop=(0.3, 0.0, 1.0, 0.8))
keyline(S, "But the feeling you imagined", "art-hammershoi-dust", "The feeling you imagined doesn't stay.", "doesn't stay.")
keyline(S, "So why does wanting", "art-israels-alone", "Why does wanting last longer than having?", "than having?")
double(S, "Maybe because we're using", "art-wanderer", "art-cole-savage",
       line=("A system never designed for this.", "a purpose it was never designed", "never designed"))
beat(S, "The answer sits at the bottom", "staircase", lambda t: still("art-friedrich-window", t, zoom=(1.15, 1.0)))
keyline(S, "Each level down", "art-cole-desolation", "Each level down, the reason gets older… and stranger.", "stranger.")
burst(S, "And here's the first level.", ["art-fildes-doctor", "art-vermeer-lacemaker", "art-bruegel-hunters", "art-darwin-tree",
                                           "art-frith-derby", "art-millet-angelus", "art-homer-gulf", "art-turner-storm"],
      every=0.18)

# --- level 1: the finish line that moves --------------------------------------------------------
S = "s02-finish-line"
level(S, "art-hammershoi-dust", 1, "The finish line that moves", "why the best things become ordinary")
beat(S, "Think about the first week", "new home", lambda t: still("art-hammershoi-strandgade", t, crop=(0.0, 0.1, 0.6, 1.0)))
beat(S, "You notice everything.", "light", lambda t: still("art-friedrich-window", t, crop=(0.2, 0.2, 0.8, 0.95)))
beat(S, "You walk from room to room", "rooms", lambda t: still("clip-emptyflat", t))
beat(S, "Then three weeks pass.", "routine", lambda t: still("clip-unboxing", t))
keyline(S, "Psychologists call this", "clip-emptyflat", "Hedonic adaptation.", "adaptation.")
beat(S, "Something that hits you hard", "new normal", lambda t: still("art-chardin-goblet", t, zoom=(1.0, 1.15)))
beat(S, "It happens with homes.", "homes", lambda t: still("clip-key-door", t))
beat(S, "With salaries.", "salaries", lambda t: still("clip-payslip", t))
beat(S, "With possessions.", "possessions", lambda t: still("clip-bags", t))
beat(S, "With achievements.", "achievements", lambda t: still("clip-trophy", t))
beat(S, "And the goal that once looked", "starting line", lambda t: still("clip-trophy", t, zoom=(1.15, 1.0)))
keyline(S, "Some people call this", "art-prison-treadmill", "The hedonic treadmill.", "treadmill.")
beat(S, "You chase an improvement.", "treadmill", lambda t: still("clip-gymtread", t))
beat(S, "But don't take the treadmill", "caveat", lambda t: still("art-prison-treadmill", t, crop=(0.1, 0.2, 0.8, 0.85), zoom=(1.0, 1.2)))
beat(S, "Health, money worries", "health", lambda t: still("art-fildes-doctor", t, zoom=(1.0, 1.12)))
beat(S, "real loss", "loss", lambda t: still("art-israels-alone", t, zoom=(1.0, 1.12)))
keyline(S, "Still, the pattern", "art-chardin-goblet", "The extraordinary becomes ordinary.", "ordinary.", crop=(0.2, 0.1, 0.9, 0.9))
beat(S, "And that's why the next milestone", "far away", lambda t: still("art-frith-railway", t, crop=(0.1, 0.1, 0.7, 0.9)))
keyline(S, "So why does the chase", "art-tantalus", "Why does the chase feel stronger than the prize?", "the prize?")

# --- level 2: wanting is not liking -------------------------------------------------------------
S = "s03-wanting"
level(S, "art-tantalus", 2, "Wanting is not liking", "two systems in one brain")
beat(S, "In the 1990s", "Berridge and Robinson",
     lambda t: name_card("art-vermeer-lacemaker", t, "Kent Berridge & Terry Robinson", "neuroscientists · the 1990s"))
keyline(S, "Wanting something.", "art-vermeer-letter", "Wanting. And liking.", "liking.")
beat(S, "Think about the last time", "checking", lambda t: still("clip-notify", t))
beat(S, "You waited for the buzz.", "waiting", lambda t: still("art-vermeer-letter", t, crop=(0.15, 0.1, 0.85, 0.8)))
beat(S, "You imagined what it would say.", "imagining", lambda t: still("art-vermeer-lacemaker", t, crop=(0.2, 0.1, 0.9, 0.8)))
beat(S, "Then it arrived.", "arrived", lambda t: still("art-vermeer-lute", t, drift=(-0.02, 0)))
keyline(S, "The waiting and the having", "art-vermeer-lute", "The waiting and the having were two different things.",
        "two different things.", crop=(0.3, 0.1, 0.9, 0.8))
beat(S, "Berridge's work suggests", "two systems", lambda t: still("art-wright-academy", t, crop=(0.2, 0.1, 0.8, 0.9)))
beat(S, "In his experiments", "sugar", lambda t: still("clip-sugar", t))
keyline(S, "What they lost", "clip-sugar", "What they lost was the drive to go and get it.", "the drive")
beat(S, "Most of the time", "expecting", lambda t: still("clip-bags", t, zoom=(1.12, 1.0)))
keyline(S, "But they can come apart.", "art-tantalus", "You can want something… and enjoy it far less.", "far less.",
        crop=(0.0, 0.0, 0.7, 0.7))
beat(S, "You spend weeks researching", "reviews", lambda t: still("clip-reviews", t))
beat(S, "Then, a month later", "pocket", lambda t: still("clip-pocket", t))
beat(S, "You open an app", "scroll", lambda t: still("clip-scroll-feed", t))
keyline(S, "None of this proves", "clip-phone-dark", "Wanting it doesn't tell you how much you'll enjoy it.",
        "enjoy it.", said="How badly you want")
keyline(S, "Which raises an odd question.", "art-piero-hunt", "Why would a brain want more than it enjoys?", "more than it enjoys?")

# --- level 3: a world that didn't care (as in the approved prototype) ----------------------------
S = "s04-ancestors"
level(S, "art-cole-savage", 3, "A world that didn't care if you were happy", "tens of thousands of years ago")
beat(S, "Picture one of your ancestors", "ancestor", lambda t: still("art-cole-savage", t, crop=(0.1, 0.2, 0.7, 0.9)))
keyline(S, "No salary.", "clip-emptywallet", "No salary.", "salary.")
keyline(S, "No promotion.", "clip-emptychair", "No promotion.", "promotion.")
keyline(S, "No feed to compare", "clip-phoneoff", "No feed.", "feed.")
beat(S, "But plenty of problems.", "problems", lambda t: still("art-bruegel-hunters", t, zoom=(1.0, 1.15)))
beat(S, "Food has to be found.", "hunt", lambda t: still("art-piero-hunt", t, drift=(0.03, 0)))
beat(S, "Predators have to be avoided.", "predator", lambda t: still("art-stubbs-lion", t, zoom=(1.0, 1.15)))
beat(S, "The group has to be kept", "the group", lambda t: still("clip-groupfire", t))
beat(S, "And the weather can turn", "weather", lambda t: still("art-turner-storm", t, zoom=(1.0, 1.12)))
keyline(S, "In that world, staying content", "art-bruegel-hunters", "Staying content for too long could be dangerous.",
        "dangerous.", crop=(0.4, 0.3, 1.0, 1.0))
beat(S, "Someone who stops looking", "after one meal", lambda t: still("art-bruegel-harvest", t, crop=(0.3, 0.3, 0.9, 1.0)))
beat(S, "Someone who feels too comfortable", "danger",
     lambda t: still("art-stubbs-lion", t, crop=(0.2, 0.1, 0.9, 0.9), zoom=(1.0, 1.15)))
beat(S, "Someone who loses interest", "other people", lambda t: still("clip-campfire2", t, zoom=(1.1, 1.0)))
keyline(S, "Feeling satisfied mattered.", "art-turner-storm", "But so did feeling dissatisfied again.", "dissatisfied",
        crop=(0.2, 0.1, 0.8, 0.9), said="But so did")
beat(S, "This is where evolution", "Darwin",
     lambda t: T["descent_thinker"](t, "art-darwin-tree", "art-darwin-cameron", "Charles Darwin",
                                    note=("natural selection · 1859", t + 1.6)))
beat(S, "Natural selection doesn't plan.", "the tree",
     lambda t: still("art-darwin-tree", t, crop=(0.0, 0.0, 1.0, 0.55), zoom=(1.0, 1.15)))
beat(S, "Traits simply become", "finches", lambda t: still("art-gould-finches", t, zoom=(1.0, 1.12)))
keyline(S, "Evolution doesn't favour", "art-bruegel-wedding", "It favours whatever leaves children behind.", "children behind.",
        said="It favours whatever")
beat(S, "Hunger is unpleasant", "hunger", lambda t: still("art-fildes-casual", t, zoom=(1.0, 1.15)))
beat(S, "Fear is uncomfortable", "fear", lambda t: still("art-homer-gulf", t, drift=(-0.03, 0)))
beat(S, "Desire is distracting", "desire", lambda t: still("art-fragonard-swing", t, zoom=(1.0, 1.12)))
beat(S, "The need to belong", "belonging", lambda t: still("art-bruegel-wedding", t, crop=(0.0, 0.2, 0.7, 1.0)))
keyline(S, "These feelings aren't flaws", "art-homer-gulf", "These feelings aren't flaws.", "flaws.", crop=(0.2, 0.2, 0.8, 0.9))
keyline(S, "They are the system.", "art-fildes-casual", "They are the system.", "the system.", crop=(0.3, 0.1, 0.9, 0.8))
keyline(S, "So what happens when a system", "art-cole-consummation",
        "What happens when a system built for wanting is asked to stay satisfied?", "stay satisfied?")
double(S, "And what happens when you take it", "art-piero-hunt", "clip-neonstore")

# --- level 4: the ancient mind in a modern feed ---------------------------------------------------
S = "s05-mismatch"
level(S, "art-cole-consummation", 4, "The ancient mind in a modern feed", "an old system in a new world")
beat(S, "For almost all of human history", "limits", lambda t: still("art-bruegel-harvest", t, zoom=(1.1, 1.0)))
beat(S, "Food took effort.", "effort", lambda t: still("art-millet-gleaners", t, drift=(0.03, 0)))
beat(S, "Your circle was a few dozen", "a few dozen", lambda t: still("art-bruegel-village", t, zoom=(1.0, 1.12)))
beat(S, "And when you compared yourself", "people you knew", lambda t: still("art-bruegel-village", t, crop=(0.4, 0.3, 1.0, 1.0)))
beat(S, "Now look at where that same mind", "plenty", lambda t: still("art-cole-consummation", t, drift=(-0.03, 0)))
beat(S, "Food arrives in minutes.", "delivery", lambda t: still("clip-delivery", t))
beat(S, "Entertainment never stops.", "binge", lambda t: still("clip-binge", t))
beat(S, "The shop never closes.", "open", lambda t: still("clip-neonstore", t))
beat(S, "And your phone shows you", "best moments", lambda t: still("clip-photos-phone", t))
keyline(S, "There is always something else", "clip-scroll-feed", "There is always something else.", "something else.")
beat(S, "Our hunger for novelty", "ancient", lambda t: still("art-frith-railway", t, crop=(0.1, 0.1, 0.7, 0.9)))
keyline(S, "Evolutionary researchers have a name", "art-frith-derby", "An evolutionary mismatch.", "mismatch.",
        said="An evolutionary mismatch")
beat(S, "Take status.", "status", lambda t: still("art-hogarth-tete", t, drift=(0.03, 0)))
beat(S, "who would share food with you", "share food", lambda t: still("art-steen-feast", t, zoom=(1.0, 1.12)))
beat(S, "Paying attention to how others", "how others see you", lambda t: still("art-hogarth-beer", t, zoom=(1.0, 1.12)))
beat(S, "But now the comparison group", "the world", lambda t: still("art-frith-derby", t, crop=(0.2, 0.2, 0.8, 0.9)))
beat(S, "You wake up in an ordinary room.", "room", lambda t: still("clip-binge", t, zoom=(1.12, 1.0)))
beat(S, "You open your phone.", "phone", lambda t: still("clip-photos-phone", t, zoom=(1.12, 1.0)))
keyline(S, "Your life hasn't changed.", "art-hogarth-tete", "Your life hasn't changed. Your reference point has.",
        "reference point", crop=(0.4, 0.2, 1.0, 1.0))
beat(S, "And a life that felt fine", "small", lambda t: still("clip-crowd", t))
beat(S, "In 2025, the philosopher", "Höffken",
     lambda t: name_card("art-gould-finches", t, "Ole Höffken", "Evolutionary Conditions of Happiness · 2025"))
beat(S, "It describes our feelings", "motivation system", lambda t: still("art-hogarth-beer", t, crop=(0.2, 0.3, 0.8, 1.0)))
beat(S, "and it argues that modern life", "modern life", lambda t: still("clip-crowd", t, zoom=(1.12, 1.0)))
beat(S, "It's a new line of research", "tension", lambda t: still("art-steen-feast", t, crop=(0.2, 0.2, 0.8, 0.9)))
double(S, "We've built a world", "art-millet-gleaners", "clip-delivery")
keyline(S, "So the question isn't only", "art-cole-desolation", "Can we get what we want?", "what we want?",
        said="whether we can get")
keyline(S, "It's whether we can still tell", "art-israels-alone", "Can we still tell when enough is enough?",
        "enough is enough?", crop=(0.3, 0.1, 0.9, 0.8))
beat(S, "And this deep down", "bleak", lambda t: still("clip-phoneoff", t))

# --- level 5: two kinds of happiness --------------------------------------------------------------
S = "s06-two-happiness"
level(S, "art-fragonard-swing", 5, "Two kinds of happiness", "pleasure, and meaning")
burst(S, "If evolution rewards", ["art-gould-finches", "art-tantalus", "art-prison-treadmill"], every=2.4)
keyline(S, "were we simply never meant", "art-friedrich-window", "Were we never meant to be happy?", "to be happy?")
keyline(S, "No. That would be", "art-chardin-lesson", "That would be one more mistake.", "one more mistake.")
beat(S, "Evolution not aiming", "well-being", lambda t: still("art-cassatt-mother", t))
beat(S, "Safety, good relationships", "relationships", lambda t: still("clip-couple", t, zoom=(1.12, 1.0)))
beat(S, "The key is that happiness", "not one feeling", lambda t: still("clip-groupfire", t, zoom=(1.12, 1.0)))
beat(S, "In 2001, the psychologists", "Ryan and Deci",
     lambda t: name_card("art-wright-academy", t, "Richard Ryan & Edward Deci", "psychologists · 2001"))
keyline(S, "The first is hedonic", "art-fragonard-swing", "Hedonic: pleasure.", "pleasure.")
keyline(S, "The second is eudaimonic", "art-millet-angelus", "Eudaimonic: meaning.", "meaning.")
double(S, "They overlap.", "art-fragonard-swing", "art-millet-angelus")
beat(S, "You can enjoy something", "empty pleasure", lambda t: still("clip-toast", t, zoom=(1.12, 1.0)))
beat(S, "And you can do something hard", "hard work", lambda t: still("clip-woodwork", t))
beat(S, "Learning a difficult skill.", "learning", lambda t: still("clip-piano", t))
beat(S, "Caring for someone.", "caring", lambda t: still("art-chardin-lesson", t, zoom=(1.0, 1.12)))
beat(S, "Building something over years.", "building", lambda t: still("clip-woodwork", t, zoom=(1.12, 1.0)))
beat(S, "Committing to a purpose", "patience", lambda t: still("clip-pottery", t))
beat(S, "None of these feel good", "not always good", lambda t: still("art-cassatt-mother", t, crop=(0.1, 0.0, 0.9, 0.7)))
beat(S, "And still, they can give you", "deeper", lambda t: still("clip-pottery", t, zoom=(1.12, 1.0)))
beat(S, "Maybe the trouble starts", "expecting reward", lambda t: still("clip-notify", t, zoom=(1.12, 1.0)))
keyline(S, "Because when that feeling fades", "art-hammershoi-strandgade", "Sometimes the feeling was never meant to last.",
        "never meant to last.", said="When sometimes")
keyline(S, "So what does that leave us with?", "art-wanderer", "So what does that leave us with?", "leave us with?")

# --- the bottom (revisits each level on purpose) and the open ending ------------------------------
S = "s07-bottom"
beat(S, None, "back to the start", lambda t: still("art-dehooch-visit", t, zoom=(1.12, 1.0)))
beat(S, "They got the thing", "the life", lambda t: still("clip-key-door", t, zoom=(1.12, 1.0)))
keyline(S, "Maybe nothing is wrong.", "art-hammershoi-strandgade", "Maybe nothing is wrong.", "nothing is wrong.",
        crop=(0.0, 0.1, 0.6, 1.0))
beat(S, "Maybe they've just met", "oldest feature", lambda t: still("art-stubbs-lion", t, drift=(0.03, 0)))
burst(S, "The ability to adapt.", ["art-prison-treadmill", "art-tantalus", "art-piero-hunt", "art-frith-railway"], every=0.8)
double(S, "That ability helped", "art-cole-savage", "art-cole-consummation")
beat(S, "The answer isn't to kill ambition", "ambition", lambda t: still("clip-promotion", t, zoom=(1.12, 1.0)))
keyline(S, "But it might be worth questioning", "art-hammershoi-dust", "The next achievement will finally settle everything?",
        "settle everything?", said="That the next achievement")
beat(S, "Evolution gave us motivations.", "no manual", lambda t: still("art-darwin-tree", t, zoom=(1.12, 1.0)))
keyline(S, "It gave us the ability", "art-cole-desolation", "It gave us the ability to want more.", "to want more.")
beat(S, "What we do with that ability", "up to us", lambda t: still("art-bruegel-hunters", t, crop=(0.0, 0.0, 0.6, 0.7)))
beat(S, "Maybe happiness isn't reaching", "three things", lambda t: still("art-millet-angelus", t, zoom=(1.12, 1.0)))
beat(S, "The next thing you want", "worth chasing", lambda t: still("art-millet-gleaners", t, zoom=(1.0, 1.1)))
keyline(S, "Evolution can explain", "art-wanderer", "It can't tell you whether it's worth having.", "worth having.",
        said="It can't tell you")
keyline(S, "That part is yours.", "art-wanderer", "That part is yours.", "yours.")
# the comment question stays up through the 11 s end hold (scenes.json hold_after_seconds): room for YouTube's end screen
keyline(S, "So tell me in the comments.", "art-dehooch-visit", "What did you want for years… and then stop noticing?",
        "stop noticing?", said="What's one thing")

print(plan.save(), len(plan.beats), "beats")
