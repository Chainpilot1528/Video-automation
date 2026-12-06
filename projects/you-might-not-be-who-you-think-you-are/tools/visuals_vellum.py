"""The beat sheet for "You Might Not Be Who You Think You Are" in The Vellum, light (theme "vellum_light"), with a dark
ending: the causal chapter and the last two beats drop to indigo.

Every beat is pinned to the phrase it sits under (reports/narration.json), and every picture and clip is used once
(the script checks). Shot numbers V# are from prototype/visual-list.md. Pictures: Wikimedia Commons (pic-*, see
research/picture-downloads/sources.tsv); clips: free Pexels footage (clip-*).

    .venv/bin/python projects/you-might-not-be-who-you-think-you-are/tools/visuals_vellum.py
"""
import sys
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[1] / "src"))
from reckoning_pipeline.templates.bank import (_vel_chrome, _vel_credit, _vel_dark, _vel_pic, _vel_sheet,  # noqa: E402
                                               _vel_stamp, vellum_chapter, vellum_end, vellum_gallery, vellum_ident,
                                               vellum_line, vellum_lists, vellum_peel, vellum_picture, vellum_rings,
                                               vellum_rubber_hand, vellum_stamp, vellum_tabs, vellum_word_i)
from reckoning_pipeline.templates.kit import shape, text  # noqa: E402
from reckoning_pipeline.templates.plan import Plan  # noqa: E402

plan = Plan(P)
LEAD = 0.2                      # the picture lands this much before the word
COLOUR = "grade"                # the colour plates (Thought-Forms, af Klint, Ravi Varma) keep their colour
CC_BY_SA = {"pic-taittiriya-palm-leaf", "pic-klint-old-age"}


def at(S, phrase, nth=0):
    return max(plan.at(S, phrase, nth) - LEAD, 0.0)


def clip(asset):
    return asset.startswith("clip-")


def beat(S, phrase, takeaway, build):
    t = 0.0 if phrase is None else at(S, phrase)
    plan.add(S, t, takeaway, build(t))


def pic(S, phrase, asset, line="", hl="", said=None, framed=False, color="ink", credit="", look=None, dark=False,
        zoom=(1.0, 1.04)):
    beat(S, phrase, line or asset,
         lambda t: vellum_picture(t, asset, line, hl, at(S, said) if said else None, clip=clip(asset), framed=framed,
                                  color=color, credit=credit, look=look, zoom=zoom, dark=dark))


def say(S, phrase, lines, i_mark=True, dark=False):
    """vellum_line: [(text, phrase or None, highlight)]; without the I, the lines sit centred."""
    def build(t):
        timed = [(x, at(S, p) if p else t + 0.2, h) for x, p, h in lines]
        if i_mark:
            return vellum_line(t, timed, dark=dark)
        n = len(timed)
        out = [text(x, "statement", 0.5, 0.48 + (i - (n - 1) / 2) * 0.08, 0.8, a, highlight=h, text_scale=1.2,
                    fade_in=0.4) for i, (x, a, h) in enumerate(timed)]
        return _vel_dark(out, t) if dark else out
    beat(S, phrase, lines[0][0], build)


def stamp(S, phrase, lines, label="TRADITION, NOT EVIDENCE", dark=False, delay=None):
    def build(t):
        timed = [(x, at(S, p) if p else t + 0.2, h) for x, p, h in lines]
        return vellum_stamp(t, timed, stamp=delay if delay is not None else timed[-1][1] - t + 0.9, label=label,
                            dark=dark)
    beat(S, phrase, label, build)


def peel(S, phrase, asset, name, verb, color, index, chapter, note="", peel_after=2.5, credit="", look=None):
    """The peel with no picture underneath (each picture is used once): the sheet folds back onto plain paper."""
    def build(t):
        out = vellum_peel(t, asset, "__under__", name, verb, note, color, peel_at=peel_after, chapter=chapter,
                          index=index, credit=credit)
        out = [la for la in out if la.get("asset_id") != "__under__"]
        if look:
            out = [{**la, "look": look} if la.get("asset_id") == asset else la for la in out]
        return out
    beat(S, phrase, f"peel: {name}", build)


def rings(S, phrase, items, chapter, index, stamp_at=None, credit="", centre=("", 0)):
    """items: (NAME, verb, note, colour, phrase)."""
    def build(t):
        return vellum_rings(t, [(n, v, no, c, at(S, p) if p else t + 0.4) for n, v, no, c, p in items],
                            centre=centre, chapter=chapter, index=index,
                            stamp=stamp_at, credit=credit)
    beat(S, phrase, "rings: " + ", ".join(i[0] for i in items), build)


# --- 00 · cold open ---------------------------------------------------------------------------------------------
S = "s01-cold-open"
beat(S, None, "I am tired. I am angry. I am thinking. I am growing older.",
     lambda t: vellum_word_i(t, [("I am tired.", t + 0.1), ("I am angry.", at(S, "I am angry")),
                                 ("I am thinking.", at(S, "I am thinking")),
                                 ("I am growing older.", at(S, "growing older"))],
                             i_at=at(S, "One small word"),
                             subtitle=("a feeling, a mood, a thought… and a whole identity", at(S, "a passing mood"))))
say(S, "But are those really", [("are those really the same thing?", None, "the same thing"),
                                 ("you might not be who you think you are.", "Because you might", "who you think you are")])
pic(S, "Your body has changed", "pic-klint-childhood", "your body has changed since you were a child", "a child",
    framed=True, look=COLOUR, credit="Hilma af Klint, The Ten Largest No. 1, Childhood, 1907")
pic(S, "Your tastes have changed", "pic-klint-youth", "your tastes have changed", "tastes", framed=True, look=COLOUR,
    credit="Hilma af Klint, The Ten Largest No. 3, Youth, 1907")
pic(S, "Beliefs you once held", "pic-klint-adulthood", "beliefs you held with total conviction… quietly gone",
    "quietly gone", said="quietly disappeared", framed=True, look=COLOUR,
    credit="Hilma af Klint, The Ten Largest No. 6, Adulthood, 1907")
say(S, "The person you were ten", [("the person you were ten years ago", None, "ten years ago"),
                                    ("might disagree with you today.", "might disagree", "disagree")], i_mark=False)
pic(S, "when you look at an old", "clip-old-photos", "an old photograph", "old photograph")
pic(S, "you know that child", "pic-photo-child", "you know that child is you", "is you", said="you know that child",
    credit="Portrait of an unidentified child, daguerreotype")
beat(S, "So what exactly are you", "the body? the memories?",
     lambda t: [_vel_pic("clip-filmstrip", t, clip=True, fit="cover", fade_in=0.0),
                shape("block", 0.5, 0.875, 0.9, 0.19, at(S, "The body?") - 0.1, color="mist", opacity=0.82,
                      fade_in=0.3, enter="none"),
                text("the body?", "statement", 0.3, 0.84, 0.3, at(S, "The body?"), fade_in=0.3),
                text("the memories?", "statement", 0.7, 0.84, 0.3, at(S, "The memories?"), fade_in=0.3),
                text("or something that stays the same?", "statement", 0.5, 0.925, 0.8,
                     at(S, "Or something that seems"), highlight="stays the same", fade_in=0.3, text_scale=0.85)])
pic(S, "For thousands of years", "clip-star-trails", "for thousands of years, people have tried to answer that",
    "thousands of years")
rings(S, "One of the strangest answers",
      [("PHYSICAL", "", "", "ochre", "a diagram from 1921"), ("ASTRAL", "", "", "rose", "a diagram from 1921"),
       ("MENTAL", "", "", "gold", "called The Vehicles"), ("CAUSAL", "", "", "sky", "Vehicles of the Soul")],
      "The Vehicles of the Soul · 1921", None, credit="after C. Jinarajadasa, First Principles of Theosophy, 1921")
pic(S, "But the longer you look", "clip-mountain-clouds", "not one thing, but a set of layers", "a set of layers",
    said="isn't one thing")
say(S, "And that the part of you", [("the part you call “me”", None, "me"),
                                     ("might only be the outermost one.", "might only be", "outermost")])
say(S, "Let's peel them back", [("let's peel them back,", None, ""), ("one at a time.", "one at a time", "one at a time")])
beat(S, "So let's start with where", "ident", lambda t: vellum_ident(t))

# --- 01 · the vehicles ------------------------------------------------------------------------------------------
S = "s02-vehicles"
beat(S, None, "First Principles of Theosophy, 1921",
     lambda t: _vel_chrome(t, "The Vehicles of the Soul", 1)
     + [_vel_sheet(0.5, 0.5, 0.56, 0.5, t, color="paper", opacity=0.7),
        text("First Principles of Theosophy", "heading", 0.5, 0.44, 0.52, t + 0.3, fade_in=0.4),
        text("C. Jinarajadasa · 1921", "statement", 0.5, 0.54, 0.52, at(S, "Jinarajadasa, a Theosophist"),
             color="accent", fade_in=0.4)])
pic(S, "who later led", "pic-adyar-library", "he later led the Theosophical Society", "Theosophical Society",
    credit="The library of the Theosophical Society, Adyar")
rings(S, "It describes four vehicles",
      [("PHYSICAL", "to act", "the body that acts", "ochre", "The physical body"),
       ("ASTRAL", "to feel", "emotions · desires", "rose", "The astral body"),
       ("MENTAL", "to think", "thought", "gold", "The mental body"),
       ("CAUSAL", "to evolve", "the part meant to last", "sky", "the causal body")],
      "The Vehicles of the Soul", 1, credit="after C. Jinarajadasa, First Principles of Theosophy, 1921, Fig. 28 (redrawn)")
pic(S, "\"Vehicle\" is the key", "clip-curtain-light", "a body as an instrument", "an instrument",
    said="It's an instrument")
beat(S, "You use your eyes", "eyes, ears, hands",
     lambda t: vellum_word_i(t, [("your eyes, to see.", t + 0.1), ("your ears, to hear.", at(S, "your ears")),
                                 ("your hands, to touch.", at(S, "your hands"))],
                             i_at=None, subtitle=("none of them is the whole of you", at(S, "none of them"))))
pic(S, "Theosophy takes that idea", "pic-tf-plate-0007", "what if feelings and thoughts are instruments too?",
    "instruments too", said="what if your feelings", framed=True, look=COLOUR,
    credit="Annie Besant & C. W. Leadbeater, Thought-Forms, 1905")
stamp(S, "To be clear", [("a spiritual tradition,", None, ""),
                         ("not a description of human anatomy.", "not a scientific description", "")])
say(S, "But it raises a real", [("functions of one body…", "Are these just functions", ""),
                                 ("or something more?", "or do they point", "something more")])
say(S, "Let's look at each layer", [("let's look at each layer.", None, "each layer")], i_mark=False)

# --- 02 · physical ----------------------------------------------------------------------------------------------
S = "s03-physical"
peel(S, None, "pic-xray-hand", "PHYSICAL", "the vehicle to act", "ochre", 2, "The Physical Body",
     note="move · touch · speak · act", peel_after=at(S, "Through it we feel") + LEAD,
     credit="Wilhelm Röntgen, the first medical X-ray, 1895")
pic(S, "Imagine touching a hot", "clip-kettle-steam", "a physical event, a physical response", "physical response",
    said="A physical event")
beat(S, "But it rarely ends", "fear · curiosity · an old injury",
     lambda t: [_vel_sheet(0.5, 0.47, 0.88, 0.62, t, color="ochre"),
                _vel_pic("pic-lebrun-fear", t + 0.1, x=0.5, y=0.42, width=0.8, height=0.5),
                text("fear", "statement", 0.25, 0.75, 0.25, at(S, "feels fear"), color="rose", fade_in=0.3),
                text("curiosity", "statement", 0.5, 0.75, 0.25, at(S, "Another feels curiosity"), color="gold",
                     fade_in=0.3),
                text("an old injury", "statement", 0.75, 0.75, 0.25, at(S, "an old injury"), color="sky", fade_in=0.3)]
     + _vel_credit("Charles Le Brun, Fear (engraving) · Wellcome Collection, CC BY 4.0", t + 0.8))
say(S, "The event is the same", [("the same event.", None, ""), ("a different experience.", "The experience isn't", "different")],
    i_mark=False)
say(S, "There's a difference", [("what happens to your body…", None, ""),
                                ("and what it means to you.", "and what it means", "means to you")])
beat(S, "And that brings us", "chapter 03 astral",
     lambda t: vellum_chapter(t, 3, "ASTRAL", "the vehicle to feel", "rose"))

# --- 03 · astral ------------------------------------------------------------------------------------------------
S = "s04-astral"
beat(S, None, "the vehicle of emotions and desires",
     lambda t: _vel_chrome(t, "The Astral Body", 3)
     + [_vel_sheet(0.34, 0.51, 0.42, 0.74, t, color="rose"),
        _vel_pic("pic-tf-colour-chart", t + 0.1, look=COLOUR, x=0.34, y=0.5, width=0.36, height=0.66),
        text("ASTRAL", "heading", 0.74, 0.36, 0.4, t + 0.4, color="rose", fade_in=0.4),
        text("emotions and desires", "statement", 0.74, 0.45, 0.4, at(S, "emotions and desires"), fade_in=0.4),
        text("its job: to feel", "statement", 0.74, 0.52, 0.4, at(S, "Its job is to feel"), highlight="to feel",
             fade_in=0.4)]
     + _vel_credit("Annie Besant & C. W. Leadbeater, Thought-Forms, 1905: key to the meanings of colours", t + 0.8))
stamp(S, "It's not an organ", [("not an organ biology recognises,", None, ""),
                               ("an idea from the Theosophical tradition.", "It belongs to", "")])
pic(S, "But think about something", "clip-phone-message", "a message from someone you care about", "someone you care about",
    said="a message from")
beat(S, "The experience isn't simple", "excitement, affection, anxiety",
     lambda t: vellum_gallery(t, [("pic-tf-form10", "excitement", at(S, "Excitement"), False),
                                  ("pic-tf-selfish-affection", "affection", at(S, "affection, anxiety"), False)],
                              [("the same words.", at(S, "The words on the screen"), ""),
                               ("a different feeling.", at(S, "Your expectations"), "different")],
                              chapter="The Astral Body", index=3,
                              credit="Besant & Leadbeater, Thought-Forms, 1905"))
beat(S, "And this is where we get", "feelings confused with facts",
     lambda t: [_vel_pic("clip-ink-water", t, clip=True, fit="cover", fade_in=0.0),
                shape("block", 0.5, 0.86, 0.9, 0.16, t + 0.3, color="mist", opacity=0.82, fade_in=0.3, enter="none"),
                text("we confuse feelings with facts", "statement", 0.5, 0.84, 0.84, at(S, "we often confuse"),
                     highlight="feelings with facts", fade_in=0.35),
                text("I feel rejected  →  I have been rejected", "caption", 0.5, 0.9, 0.84, at(S, "We feel rejected"),
                     fade_in=0.3)])
pic(S, "We feel threatened", "pic-tf-sudden-fright", "we feel threatened, and assume danger", "assume danger",
    framed=True, color="rose", look=COLOUR, credit="Besant & Leadbeater, Thought-Forms, 1905: Sudden Fright")
pic(S, "We want something badly", "pic-tf-form25", "having it will make us happy", "happy", said="and start to believe",
    framed=True, color="rose", look=COLOUR, credit="Besant & Leadbeater, Thought-Forms, 1905")
beat(S, "An emotion is a real", "a real experience, an untrue story",
     lambda t: [_vel_sheet(0.5, 0.47, 0.88, 0.66, t, color="paper"),
                _vel_pic("pic-lebrun-anger-fear", t + 0.1, x=0.5, y=0.42, width=0.8, height=0.52),
                text("the emotion is real.", "statement", 0.5, 0.8, 0.8, t + 0.3, fade_in=0.4),
                text("the story isn't always true.", "statement", 0.5, 0.87, 0.8, at(S, "But the story"),
                     highlight="isn't always true", color="rose", fade_in=0.4)]
     + _vel_credit("Charles Le Brun, Anger mingled with fear · Wellcome Collection, CC BY 4.0", t + 0.8))
say(S, "Whether or not you believe", [("whether or not you believe it,", None, ""),
                                        ("we don't just experience the world.", "we don't just", "experience the world")])
pic(S, "We experience it through", "pic-lebrun-passion", "an emotional landscape", "emotional landscape",
    said="through an emotional landscape", framed=True, color="rose",
    credit="Charles Le Brun, Expressions des passions de l'âme (The Met, CC0)")
beat(S, "Which brings us to the next", "chapter 04 mental",
     lambda t: vellum_chapter(t, 4, "MENTAL", "the vehicle to think", "gold"))

# --- 04 · mental ------------------------------------------------------------------------------------------------
S = "s05-mental"
beat(S, None, "lower and higher mental",
     lambda t: vellum_lists(t, "pic-fludd-oculus",
                            ("LOWER MENTAL", (("calculating", at(S, "Calculating")), ("comparing", at(S, "comparing")),
                                              ("planning", at(S, "planning"))), "ink", at(S, "The lower mental")),
                            ("HIGHER MENTAL", (("justice", at(S, "Justice")), ("freedom", at(S, "freedom")),
                                               ("truth", at(S, "truth,")), ("infinity", at(S, "infinity"))), "sky",
                             at(S, "The higher mental")),
                            credit="Robert Fludd, Oculus imaginationis, 1617"))
pic(S, "And the mind can do more", "pic-tf-music-gounod", "imagine what doesn't exist yet", "doesn't exist yet",
    framed=True, color="gold", look=COLOUR, credit="Besant & Leadbeater, Thought-Forms, 1905: the music of Gounod")
pic(S, "You can work out what", "pic-bridge-tower", "what will the bridge cost?", "cost",
    credit="Brooklyn Bridge tower under construction, 1870s")
pic(S, "Or you can ask why", "pic-bridge-tower-to-tower", "why build bridges at all?", "at all",
    said="why societies build", credit="View from tower to tower, Brooklyn Bridge, 1877")
say(S, "Same bridge", [("same bridge.", None, ""),
                       ("a different level of thought.", "A different level", "level of thought")])
pic(S, "In Jinarajadasa's account", "pic-klint-evolution", "not information: something that lasts", "something that lasts",
    said="It's to extract", look=COLOUR, credit="Hilma af Klint, Evolution No. 13, 1908")
say(S, "Fail enough times", [("the failure passes…", None, ""),
                             ("but the patience might stay.", "but the patience", "the patience")])
beat(S, "Which leads to the strangest", "chapter 05 causal (dark)",
     lambda t: vellum_chapter(t, 5, "CAUSAL", "the vehicle to endure", "sky", dark=True))

# --- 05 · causal (dark) -----------------------------------------------------------------------------------------
S = "s06-causal"
say(S, None, [("what part of you would last", None, ""),
              ("if everything else fell away?", "if everything else", "fell away")], dark=True)
pic(S, "The diagram's answer", "pic-klint-old-age", "the part that keeps what you become", "what you become",
    said="the part that keeps", framed=True, color="sky", look=COLOUR, dark=True,
    credit="Hilma af Klint, The Ten Largest No. 9, Old Age, 1907 · Wikimedia Commons, CC BY-SA 4.0")
pic(S, "Think of two people", "pic-tf-form30", "one bitter. one kinder.", "kinder", said="One becomes bitter",
    framed=True, color="sky", look=COLOUR, dark=True, credit="Besant & Leadbeater, Thought-Forms, 1905")
say(S, "The event didn't decide", [("the event didn't decide.", None, ""),
                                    ("what they made of it did.", "What they made", "made of it")], dark=True)
pic(S, "In Theosophy, those lasting", "clip-candle", "carried from one life to the next", "one life to the next",
    dark=True)
stamp(S, "And there's no scientific", [("no scientific evidence", None, "evidence"),
                                        ("that a causal body exists.", "a causal body exists", "")],
      label="NO EVIDENCE", dark=True)
say(S, "But set those claims aside", [("what actually becomes part of you?", None, "becomes part of you"),
                                       ("what happens to you…", "What happens to you", ""),
                                       ("or what you become because of it?", "or what you become", "what you become")],
    dark=True)
say(S, "And this idea of layers", [("and this idea of layers", None, ""),
                                   ("is much older than 1921.", "much older", "much older")], i_mark=False)

# --- 06 · the five sheaths --------------------------------------------------------------------------------------
S = "s07-sheaths"
beat(S, None, "the Taittiriya Upanishad",
     lambda t: _vel_chrome(t, "The Five Sheaths", 6)
     + [_vel_sheet(0.5, 0.42, 0.9, 0.26, t, color="gold"),
        _vel_pic("pic-taittiriya-palm-leaf", t + 0.1, look=COLOUR, x=0.5, y=0.42, width=0.86, height=0.12,
                 zoom=(1.0, 1.02)),
        text("the Taittiriya Upanishad", "heading", 0.5, 0.66, 0.8, t + 0.4, fade_in=0.4),
        text("five koshas, or sheaths", "statement", 0.5, 0.75, 0.8, at(S, "five koshas"), highlight="sheaths",
             fade_in=0.4)]
     + _vel_credit("Palm-leaf manuscript, Whish collection · Kahle-Austin Foundation, CC BY-SA 4.0", t + 0.8))
rings(S, "The physical sheath",
      [("FOOD", "annamaya", "the physical sheath", "ochre", "The physical sheath"),
       ("BREATH", "pranamaya", "the vital sheath", "rose", "The vital sheath"),
       ("MIND", "manomaya", "the mental sheath", "gold", "The mental sheath"),
       ("DISCERNMENT", "vijnanamaya", "", "sky", "The sheath of discernment"),
       ("BLISS", "anandamaya", "", "stone", "the sheath of bliss")],
      "The Five Sheaths", 6, credit="after the Taittiriya Upanishad")
say(S, "But there's an important", [("but there's an important difference.", None, "difference")], i_mark=False)
pic(S, "In Advaita Vedanta", "pic-varma-shankara", "not bodies: coverings", "coverings", said="They're coverings",
    framed=True, color="gold", look=COLOUR, credit="Raja Ravi Varma, Adi Shankara with his disciples, 1904")
say(S, "The search isn't for another", [("not another hidden body…", None, ""),
                                        ("but what was never covered at all.", "it's to see what", "never covered")])
beat(S, "The two maps don't match", "two maps",
     lambda t: _vel_chrome(t, "The Five Sheaths", 6)
     + [_vel_sheet(0.28, 0.5, 0.36, 0.56, t, color="sky"),
        text("4", "title", 0.28, 0.46, 0.2, t + 0.2, color="sky", text_scale=1.6, fade_in=0.4),
        text("vehicles · Theosophy", "statement", 0.28, 0.66, 0.34, t + 0.3, fade_in=0.4),
        _vel_sheet(0.72, 0.5, 0.36, 0.56, t + 0.3, color="gold"),
        text("5", "title", 0.72, 0.46, 0.2, t + 0.5, color="gold", text_scale=1.6, fade_in=0.4),
        text("sheaths · Vedanta", "statement", 0.72, 0.66, 0.34, t + 0.6, fade_in=0.4),
        text("different layers, different ideas of the self", "statement", 0.5, 0.88, 0.8,
             at(S, "They count different"), highlight="different", fade_in=0.4)])
say(S, "But it's striking", [("traditions, centuries apart, kept asking:", None, "centuries apart"),
                             ("is the body you can see", "is the body you can see", ""),
                              ("really the whole story?", "really the whole story", "the whole story")])

# --- 07 · what science says -------------------------------------------------------------------------------------
S = "s08-science"
pic(S, None, "pic-cajal-cerebellum", "no evidence of astral or causal bodies", "no evidence", said="No. There's",
    framed=True, look="goldline", credit="Santiago Ramón y Cajal, the cerebellum")
say(S, "But research on what", [("bodily self-consciousness", "bodily self-consciousness", "bodily self-consciousness"),
                                 ("far from simple.", "far from simple", "")], i_mark=False)
beat(S, "It breaks being yourself", "four experiences of being a self",
     lambda t: vellum_tabs(t, "pic-cajal-purkinje",
                           [("BODY OWNERSHIP", "this body is mine", at(S, "this body is yours")),
                            ("SELF-LOCATION", "I am here", at(S, "located here")),
                            ("AGENCY", "I moved that", at(S, "you caused")),
                            ("FIRST-PERSON VIEW", "seen from here", at(S, "point of view"))],
                           credit="Dary & Lopez, Frontiers in Integrative Neuroscience, 2023 · Cajal, Purkinje cell"))
say(S, "But can those feelings", [("can those feelings be fooled?", None, "fooled"),
                                   ("they can.", "They can", "")])
beat(S, "In the rubber hand illusion", "rubber hand",
     lambda t: vellum_rubber_hand(t, stroke=at(S, "Both are stroked") - t, owned=at(S, "the rubber hand is theirs") - t))
say(S, "Think about that", [("being yours", None, ""),
                            ("is something your brain builds.", "is something your brain", "your brain builds")])
pic(S, "Scientists also study", "clip-heart-monitor", "interoception: sensing your heartbeat", "heartbeat",
    said="how we sense")
pic(S, "Those signals feed", "clip-breathing", "your breathing, your hunger", "breathing")
pic(S, "Researchers are now", "pic-einthoven-ecg", "the heart, the breath, the brain", "the brain", framed=True,
    said="interact with the brain", credit="Willem Einthoven's electrocardiograph, c. 1911")
stamp(S, "None of this proves", [("none of this proves a soul.", None, ""),
                                 ("but a self is more than having a body.", "But it does challenge", "more than")],
      label="EVIDENCE, NOT PROOF")
say(S, "Science and philosophy", [("science and philosophy", None, ""),
                                   ("might be circling the same problem", "But they might", "same problem"),
                                   ("from different sides.", "from different sides", "")])
say(S, "So where does that leave", [("so where does that leave us?", None, "leave us")], i_mark=False)

# --- 08 · so what are you? ---------------------------------------------------------------------------------------
S = "s09-what-are-you"
pic(S, None, "pic-photo-mother-child", "even your memories aren't perfect recordings", "perfect recordings",
    said="Even your memories", framed=True, credit="Daguerreotype of a mother and child, c. 1847")
pic(S, "And yet, tomorrow", "clip-waking", "you wake up the same person", "the same person")
say(S, "What gives you that", [("what gives you that continuity?", None, "continuity")])
beat(S, "One answer", "three answers",
     lambda t: _vel_chrome(t, "So What Are You?", 8)
     + [_vel_sheet(0.2, 0.5, 0.28, 0.5, at(S, "One answer") - 0.1, color="ochre"),
        text("a process", "heading", 0.2, 0.44, 0.26, at(S, "One answer"), color="ochre", fade_in=0.4),
        text("brain · body · memory · world", "caption", 0.2, 0.56, 0.26, at(S, "built from the brain"), fade_in=0.4),
        _vel_sheet(0.5, 0.5, 0.28, 0.5, at(S, "Vedanta says") - 0.1, color="gold"),
        text("the Self", "heading", 0.5, 0.44, 0.26, at(S, "Vedanta says"), color="gold", fade_in=0.4),
        text("deeper than body and mind", "caption", 0.5, 0.56, 0.26, at(S, "deeper than"), fade_in=0.4),
        _vel_sheet(0.8, 0.5, 0.28, 0.5, at(S, "Theosophy says") - 0.1, color="sky"),
        text("a soul", "heading", 0.8, 0.44, 0.26, at(S, "Theosophy says"), color="sky", fade_in=0.4),
        text("moving through vehicles", "caption", 0.8, 0.56, 0.26, at(S, "series of vehicles"), fade_in=0.4),
        text("none of them proven", "statement", 0.5, 0.86, 0.6, at(S, "none of them has been"), highlight="proven",
             fade_in=0.4)])
say(S, "But there's something useful", [("we become whatever", "Most of the time", ""),
                                         ("has our attention.", "has our attention", "our attention")], i_mark=False)
pic(S, "When the body hurts", "pic-tf-street-accident", "we become the pain. we become the anger.",
    "the anger", said="When the body hurts", framed=True, color="rose", look=COLOUR,
    credit="Besant & Leadbeater, Thought-Forms, 1905: At a street accident")
pic(S, "And yet we can also watch", "clip-mirrors", "and yet we can watch it", "watch it")
say(S, "That ability to step back", [("to have an experience", None, ""),
                                      ("without becoming it completely.", "without becoming it", "without becoming it")])
say(S, "It doesn't prove a higher", [("not proof of a soul,", None, ""),
                                      ("a reason not to define yourself so narrowly.", "But it's a reason", "so narrowly")])
say(S, "Maybe the real lesson", [("not four invisible bodies.", None, ""),
                                  ("you can't know a person by one layer.", "It's that you can't", "one layer")], dark=True)
beat(S, "We're bodies", "bodies, feelings, minds, ideas (dark)",
     lambda t: _vel_dark(
         [_vel_sheet(0.33 + (k - 1.5) * 0.02, 0.5 + (k - 1.5) * 0.026, 0.4, 0.66, t + 0.15 * k, color=c, opacity=0.85)
          for k, c in enumerate(("ochre", "rose", "gold", "sky"))]
         + [_vel_pic("pic-tf-vague-religious", t + 0.6, look=COLOUR, x=0.34, y=0.5, width=0.32, height=0.56),
            text("bodies", "heading", 0.76, 0.3, 0.36, at(S, "We're bodies"), color="ochre", fade_in=0.4),
            text("feelings", "heading", 0.76, 0.41, 0.36, at(S, "We're feelings"), color="rose", fade_in=0.4),
            text("thinking minds", "heading", 0.76, 0.52, 0.36, at(S, "We're thinking minds"), color="gold",
                 fade_in=0.4),
            text("ideas beyond staying alive", "statement", 0.76, 0.63, 0.36, at(S, "far beyond staying"),
                 color="sky", fade_in=0.4),
            text("still an open question", "statement", 0.76, 0.76, 0.36, at(S, "is still an open"),
                 highlight="open question", fade_in=0.4)]
         + _vel_credit("Besant & Leadbeater, Thought-Forms, 1905: Vague Religious Feeling", t + 0.8), t))
beat(S, "So if everything about you", "end card (dark)",
     lambda t: vellum_end(t, [("if everything about you is constantly changing,", t + 0.2, ""),
                              ("what is the part of you", at(S, "what is the part"), ""),
                              ("that knows it is changing?", at(S, "that knows it's"), "that knows it is changing?")],
                          nudge=("leave a comment: which layer do you think you are?", at(S, "Leave a comment")),
                          dark=True))

# --- every picture and clip once -------------------------------------------------------------------------------
uses = Counter(a for b in plan.beats for a in b["asset_ids"])
twice = {a: n for a, n in uses.items() if n > 1}
assert not twice, f"used more than once: {twice}"
print(plan.save(), len(plan.beats), "beats,", len(uses), "different shots")
