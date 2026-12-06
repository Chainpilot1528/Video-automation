"""Retention checks on a script: will people keep watching it?

The same pattern for shorts and full-length videos, at two scales:

- **Hook.** A short names something specific in its first sentence; a full-length video delivers the title's
  promise in its first ~30 seconds.
- **A fresh reason to keep watching** (a number, a turn, a question, a time jump) at least every ~8 seconds in a
  short and every ~60 seconds in a full-length video.
- **Chapters** (full length): each one opens with its own hook and ends with a line into the next.
- **Spoken lines,** with none of the phrases that make writing sound machine-made.
- **One ask at the end.**

The checks flag lines and say why; they never rewrite them. The script is the creator's, and so is every change.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

Mode = Literal["short", "long"]
Severity = Literal["fail", "flag"]

WORDS_PER_SECOND = 2.5          # the channel's narrator at ~150 words a minute
SHORT_MAX_SECONDS = 90.0        # a script longer than this is checked as a full-length video
PASS_SCORE = 90


@dataclass(frozen=True)
class Profile:
    rehook_seconds: float                 # the longest stretch allowed with no fresh reason to keep watching
    hook_max_words: int                   # first sentence
    title_window_seconds: float | None    # the title's promise must be heard within this time
    length_seconds: tuple[float, float] | None
    fail_cost: int
    flag_cost: int


PROFILES: dict[str, Profile] = {
    "short": Profile(rehook_seconds=8.0, hook_max_words=22, title_window_seconds=None, length_seconds=(20.0, 60.0),
                     fail_cost=15, flag_cost=5),
    "long": Profile(rehook_seconds=60.0, hook_max_words=30, title_window_seconds=30.0, length_seconds=None,
                    fail_cost=10, flag_cost=3),
}

# Phrases that make a line sound written by a machine; each one costs trust.
FILLER = re.compile(
    r"\b(here'?s the thing|let that sink in|the truth is|in today'?s (?:world|fast-paced)|buckle up|it'?s worth noting|"
    r"at the end of the day|whether you'?re a|make no mistake|needless to say|without further ado)\b", re.I)
MACHINE_WORDS = re.compile(
    r"\b(delve|delves|delving|unlock|unleash|harness|leverage|seamless(?:ly)?|robust|cutting[- ]edge|game[- ]?changer|"
    r"revolutionary|transformative|tapestry|realm|elevate|empower|supercharge|deep dive|next level|embark|testament to|"
    r"multifaceted|ever-evolving)\b", re.I)
FAKE_SUSPENSE = re.compile(r"\b(spoiler|plot twist)\s*:|here'?s where it gets interesting|\bthe best part\?", re.I)
NOT_X_BUT_Y = re.compile(r"\bnot (?:just|only) [^.?!]{1,60}\bbut\b|\bit'?s not (?:about )?[^.?!,]{1,40}, it'?s\b", re.I)

NUMBER = re.compile(r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|"
                    r"hundred|thousand|million|billion|half|twice|first|second|third|last)\b", re.I)
TURN = re.compile(r"^(but|yet|and yet|so|then|now|until|instead|however|still)\b|\b(turns out|which means|years later|"
                  r"months later|the next day|finally|here'?s why|the problem|the catch)\b", re.I)
FORWARD = re.compile(r"\?|\b(but|yet|so|next|which leaves|which brings|here'?s|now|until|that'?s where|"
                     r"there'?s (?:a|one) more)\b", re.I)
ASK = re.compile(r"\b(subscribe|comment|follow (?:me|for|along)|watch (?:the )?(?:full|whole|next)|full video|link|"
                 r"share this|send this|tag (?:the|a|your|someone)|save this|tell me|let me know|part (?:two|2)|stay for|"
                 r"the next (?:one|video))\b", re.I)
SENTENCE_END = re.compile(r"(?<=[.?!])[\"'”’)]*\s+|(?<=…)\s+(?=[A-Z\"“])|\n+")
TITLE_STOP = {"a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "is", "are", "if", "what", "why", "how",
              "your", "you", "my", "we", "our", "it", "its", "this", "that", "do", "does", "most", "people", "never",
              "make", "aant", "voice", "reason"}


@dataclass
class RetentionFinding:
    severity: Severity
    code: str
    where: str          # chapter id and time, e.g. "s02-the-cave @ 1:20"
    message: str
    line: str = ""

    def __str__(self) -> str:
        quote = f'\n           "{self.line}"' if self.line else ""
        return f"{self.severity.upper():<5} {self.code:<22} {self.where}: {self.message}{quote}"


@dataclass
class RetentionReport:
    mode: Mode
    words: int
    seconds: float
    findings: list[RetentionFinding] = field(default_factory=list)
    middle: list[str] = field(default_factory=list)   # chapters spanning 40-60% of the running time

    @property
    def score(self) -> int:
        p = PROFILES[self.mode]
        fails = sum(f.severity == "fail" for f in self.findings)
        return max(0, 100 - p.fail_cost * fails - p.flag_cost * (len(self.findings) - fails))

    @property
    def passed(self) -> bool:
        return self.score >= PASS_SCORE and not any(f.severity == "fail" for f in self.findings)


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_END.split(text) if s and s.strip()]


def words(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9'’-]+", text)


def _clock(seconds: float) -> str:
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def _named(sentence: str) -> bool:
    """A specific name in the sentence: a capitalised word other than 'I' that isn't merely the sentence's first
    word (a possessive first word, like "Plato's", still counts)."""
    ws = words(sentence)
    if ws and ws[0][0].isupper() and ws[0].endswith(("'s", "’s")):
        return True
    return any(w[0].isupper() and w not in ("I", "I'm", "I've", "I'd", "I'll") for w in ws[1:])


def _rehook(sentence: str) -> bool:
    return bool(NUMBER.search(sentence) or TURN.search(sentence) or sentence.rstrip().endswith("?"))


def title_keywords(title: str) -> set[str]:
    title = re.sub(r"\(.*?\)", "", title)
    return {w.lower().strip("'’") for w in words(title) if w.lower().strip("'’") not in TITLE_STOP and len(w) > 2}


def check_retention(sections: list[tuple[str, str]], *, mode: Mode | None = None, title: str = "",
                    words_per_second: float = WORDS_PER_SECOND) -> RetentionReport:
    """``sections``: (chapter id, spoken text) in order. A short is usually one section."""
    total_words = sum(len(words(t)) for _, t in sections)
    seconds = total_words / words_per_second
    mode = mode or ("short" if seconds <= SHORT_MAX_SECONDS else "long")
    p = PROFILES[mode]
    report = RetentionReport(mode, total_words, round(seconds, 1))
    out = report.findings

    # every sentence with its chapter and start time
    timeline: list[tuple[str, float, str]] = []
    clock = 0.0
    spans: list[tuple[str, float, float]] = []
    for sid, text in sections:
        start = clock
        for s in sentences(text):
            timeline.append((sid, clock, s))
            clock += len(words(s)) / words_per_second
        spans.append((sid, start, clock))
    if not timeline:
        out.append(RetentionFinding("fail", "script.empty", "script", "there is no spoken text"))
        return report
    at = lambda sid, t: f"{sid} @ {_clock(t)}"

    # writing: lines nobody would say out loud
    for sid, t, s in timeline:
        for rx, code, why in ((FILLER, "writing.filler", "filler phrase"),
                              (MACHINE_WORDS, "writing.machine_word", "word that makes the line sound machine-written"),
                              (FAKE_SUSPENSE, "writing.fake_suspense", "announces a twist instead of showing it"),
                              (NOT_X_BUT_Y, "writing.not_x_but_y", "'not X but Y' shape; say Y")):
            m = rx.search(s)
            if m:
                out.append(RetentionFinding("fail", code, at(sid, t), f"{why}: '{m.group(0).strip()}'", s))
        if "—" in s or ";" in s:
            out.append(RetentionFinding("flag", "writing.punctuation", at(sid, t),
                                        "em dash or semicolon; nobody speaks one, use a full stop or 'and'", s))
        if len(words(s)) > 32:
            out.append(RetentionFinding("flag", "writing.long_sentence", at(sid, t),
                                        f"{len(words(s))} words in one sentence; split it", s))

    one_word = [(sid, t, s) for sid, t, s in timeline if len(words(s)) == 1]
    if mode == "short" and len(one_word) > 1:
        out.append(RetentionFinding("flag", "writing.one_word", at(one_word[0][0], one_word[0][1]),
                                    f"{len(one_word)} one-word sentences; keep one at most",
                                    " ".join(s for _, _, s in one_word[:4])))
    if mode == "long":
        run: list[tuple[str, float, str]] = []
        for item in timeline + [("", 0.0, "end of script")]:
            if len(words(item[2])) == 1:
                run.append(item)
                continue
            if len(run) >= 3:
                out.append(RetentionFinding("flag", "writing.one_word", at(run[0][0], run[0][1]),
                                            f"{len(run)} one-word sentences in a row", " ".join(s for _, _, s in run)))
            run = []

    # the hook
    sid0, _, hook = timeline[0]
    if len(words(hook)) > p.hook_max_words:
        out.append(RetentionFinding("flag", "hook.long", at(sid0, 0), f"the first sentence is {len(words(hook))} words; "
                                    f"aim for {p.hook_max_words} or fewer", hook))
    first_lines = [s for _, t, s in timeline if t < (p.title_window_seconds or 4.0)]
    opening = " ".join(first_lines)
    if not (NUMBER.search(opening) or any(_named(s) for s in first_lines)):
        out.append(RetentionFinding("flag", "hook.not_specific", at(sid0, 0),
                                    "nothing specific in the opening: no number and no name", hook))
    if p.title_window_seconds and title:
        keys = title_keywords(title)
        heard = {w.lower().strip("'’") for w in words(opening)}
        if keys and not keys & heard:
            out.append(RetentionFinding("flag", "hook.title_late", at(sid0, 0),
                                        f"none of the title's words ({', '.join(sorted(keys))}) is heard in the first "
                                        f"{p.title_window_seconds:g} s; deliver the title's promise early"))

    # a fresh reason to keep watching
    since, gap_start = 0.0, timeline[0]
    for sid, t, s in timeline[1:-1]:
        if _rehook(s):
            if t - since > p.rehook_seconds:
                out.append(RetentionFinding("flag", "retention.flat_stretch", at(gap_start[0], since),
                                            f"{t - since:.0f} s with no number, turn, question or time jump "
                                            f"(aim for {p.rehook_seconds:g} s or less)", gap_start[2]))
            since, gap_start = t, (sid, t, s)
    if clock - since > p.rehook_seconds * 1.5:
        out.append(RetentionFinding("flag", "retention.flat_stretch", at(gap_start[0], since),
                                    f"{clock - since:.0f} s to the end with nothing new", gap_start[2]))

    # chapters: their own hook, and a line into the next
    if mode == "long":
        by_section = {sid: [s for x, _, s in timeline if x == sid] for sid, _ in sections}
        for i, (sid, start, _) in enumerate(spans):
            lines = by_section[sid]
            if not lines:
                continue
            first = lines[0]
            if i > 0 and not (_rehook(first) or _named(first) or len(words(first)) <= 8):
                out.append(RetentionFinding("flag", "chapter.no_hook", at(sid, start),
                                            "the chapter opens without a hook (a question, number, turn or name)", first))
            if i < len(spans) - 1 and not any(FORWARD.search(s) for s in lines[-2:]):
                out.append(RetentionFinding("flag", "chapter.no_handoff", at(sid, spans[i][2]),
                                            "the chapter ends without a line into the next", lines[-1]))
        report.middle = [sid for sid, a, b in spans if a < clock * 0.6 and b > clock * 0.4]

    # one ask at the end
    if not ASK.search(" ".join(s for _, _, s in timeline[-2:])):
        out.append(RetentionFinding("flag", "ending.no_ask", at(timeline[-1][0], timeline[-1][1]),
                                    "no ask in the last two lines (comment, send, tag, save, follow, watch the full video)",
                                    timeline[-1][2]))

    if p.length_seconds:
        lo, hi = p.length_seconds
        if not lo <= seconds <= hi:
            out.append(RetentionFinding("flag", "length", "script", f"about {seconds:.0f} s at this narrator's pace; "
                                        f"aim for {lo:g}-{hi:g} s"))
    return report


def format_report(report: RetentionReport) -> str:
    kind = "short" if report.mode == "short" else "full-length video"
    lines = [f"Retention check ({kind}): {report.words} words, about {_clock(report.seconds)} at this pace", ""]
    lines += [str(f) for f in report.findings] or ["no findings"]
    if report.middle:
        lines += ["", f"Middle of the video (40-60%, where viewers usually leave): {', '.join(report.middle)}. "
                      "Put the strongest example here."]
    verdict = "PASS" if report.passed else "REWRITE"
    lines += ["", f"SCORE {report.score}/100 {verdict} (pass = {PASS_SCORE}+ with no FAIL)"]
    return "\n".join(lines)
