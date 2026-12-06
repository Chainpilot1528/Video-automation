"""Beat-sheet helpers for a Paper & Signal video (theme "signal"): every beat is pinned to the phrase it sits under, so
the pictures cut on the voice. First used for "Who Do Institutions Really Serve?" (2026-11), the reference video.

    from reckoning_pipeline.templates.signal_sheet import SignalSheet
    sheet = SignalSheet(project_dir, index={"s02-...": 1, ...})
    sheet.F("s02-...", "At the hospital", "clip-hospital-lobby", "a hospital measures waiting times", "waiting times")
    sheet.card("s02-...", "So where do systems", [("so where do systems like this", None)], ("COME FROM?", "come from"),
               mark="circle")
    print(sheet.plan.save(), len(sheet.plan.beats), "beats")

Phrases are matched inside one spoken sentence (reports/narration.json), so import the narration first.
"""
from __future__ import annotations

from pathlib import Path

from .bank import _sig_pic, _sig_stamp, signal_card, signal_ink_card, signal_montage, signal_word_swap
from .kit import shape, text
from .plan import Plan


def is_clip(asset: str) -> bool:
    """Footage ids start with ``clip-``; everything else is a still."""
    return asset.startswith("clip-")


class SignalSheet:
    """A Plan plus the short beat builders the reference video was written with."""

    def __init__(self, project_dir: Path | str, *, index: dict[str, int] | None = None, lead: float = 0.2):
        self.plan = Plan(project_dir)
        self.index = index or {}     # scene -> plate number on the Ledger Rule
        self.lead = lead             # the picture lands this much before the word

    def at(self, scene, phrase, nth=0):
        return max(self.plan.at(scene, phrase, nth) - self.lead, 0.0)

    def beat(self, scene, phrase, takeaway, build):
        """Any template: ``build(t)`` returns its layers; ``phrase`` None starts the beat at the scene's top."""
        t = 0.0 if phrase is None else self.at(scene, phrase)
        self.plan.add(scene, t, takeaway, build(t))

    def F(self, scene, phrase, asset, line=None, hl="", said=None, look="grade", zoom=(1.0, 1.04)):
        """Full-frame picture or clip, graded; optionally a bold line in Paper over a scrim, set when it is said."""
        def build(t):
            out = [_sig_pic(asset, t, clip=is_clip(asset), look=look, zoom=zoom)]
            if line:
                when = self.at(scene, said) if said else t + 0.25
                out += [shape("scrim", 0.5, 0.78, 1.0, 0.44, t, fade_in=0.2, enter="none"),
                        text(line, "bold", 0.5, 0.84, 0.82, when, highlight=hl, color="paper", text_scale=1.15,
                             fade_in=0.25)]
            return out
        self.beat(scene, phrase, line or asset, build)

    def card(self, scene, phrase, connectors, keyword, mark="underline", rule=True, accent="", stamp=None):
        """M1: connector lines [(text, phrase or None)] and a keyword (TEXT, phrase); mark underline/circle/strike."""
        def build(t):
            conn = [(c, self.at(scene, p) if p else t + 0.1) for c, p in connectors]
            out = signal_card(t, conn, (keyword[0], self.at(scene, keyword[1])), mark=mark,
                              index=self.index.get(scene), rule=rule, accent=accent)
            if stamp:
                out += _sig_stamp(stamp, t + 0.8)
            return out
        self.beat(scene, phrase, keyword[0], build)

    def montage(self, scene, phrase, items):
        """M4: [(asset, WORD, phrase)]; the first item starts with the beat."""
        def build(t):
            return signal_montage(t, [(a, w, self.at(scene, p) if p else t, is_clip(a)) for a, w, p in items])
        self.beat(scene, phrase, "montage: " + ", ".join(w for _, w, _ in items if w), build)

    def swap(self, scene, phrase, before, words, after=None, stamp=None):
        """M11: before (text), words [(WORD, phrase)], after (text, phrase)."""
        def build(t):
            return signal_word_swap(t, (before, t + 0.1) if before else None,
                                    [(w, self.at(scene, p)) for w, p in words],
                                    (after[0], self.at(scene, after[1])) if after else None, stamp=stamp,
                                    index=self.index.get(scene, 1))
        self.beat(scene, phrase, "swap: " + " / ".join(w for w, _ in words), build)

    def ink(self, scene, phrase, lines, stamp=None):
        """M2: [(text, phrase or None, highlight)] on Ink."""
        def build(t):
            out = signal_ink_card(t, [(x, self.at(scene, p) if p else t + 0.2, h) for x, p, h in lines],
                                  index=self.index.get(scene, 6))
            if stamp:
                out += _sig_stamp(stamp, t + 1.0, dark=True)
            return out
        self.beat(scene, phrase, lines[0][0], build)
