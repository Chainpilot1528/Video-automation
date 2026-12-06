"""Find cloned takes with a stray sound, two kinds the owner heard (2026-11-11):

* a garbled stretch where words should be: a phrase that takes far longer than its words need
  (the "Level three." take spent 2.1 s on two words);
* a buzzing tail after the last word: quiet sound that runs on after the speech ends
  ("You imagined what it would say" had ~0.4 s of it).

    voice-cloner/.venv/bin/python projects/.../tools/scan_takes.py            # every line's chosen take
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HOP = 0.01
SPEECH_DB, SILENT_DB = -35.0, -58.0
GAP = 0.15                    # silence that separates phrases (as the pace check uses)
SLOW_WPM = 75                 # a phrase slower than this is garbled, not calm
TAIL = 0.30                   # seconds of quiet sound after the last word


def levels(path):
    x, sr = sf.read(path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    h = int(HOP * sr)
    fr = x[: len(x) // h * h].reshape(-1, h)
    return 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)


def phrases(lv):
    """(start, end) seconds of stretches of sound separated by >= GAP of near-silence."""
    on = lv > -45
    out, start, quiet = [], None, 0
    for i, s in enumerate(list(on) + [False] * int(GAP / HOP + 1)):
        if s:
            start = i if start is None else start
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet * HOP >= GAP:
                out.append((start * HOP, (i - quiet + 1) * HOP))
                start, quiet = None, 0
    return out


def words(text):
    return len(re.findall(r"[A-Za-z0-9'’-]+", text))


def scan(path, text):
    lv = levels(path)
    problems = []
    parts = [p for p in re.split(r"(?<=[.,…?!;:])\s+", text) if words(p)]
    ph = phrases(lv)
    if len(ph) == len(parts):
        for (a, b), part in zip(ph, parts):
            wpm = words(part) / max(b - a, 0.05) * 60
            if wpm < SLOW_WPM and b - a > 0.8:
                problems.append(f"garbled? '{part}' takes {b - a:.1f} s ({wpm:.0f} wpm) at {a:.1f} s")
    loud = np.where(lv > SPEECH_DB)[0]
    if len(loud):
        after = lv[loud[-1] + 1:]
        run = 0
        for v in after:
            if SILENT_DB < v <= SPEECH_DB:
                run += 1
            elif v <= SILENT_DB:
                break
        if run * HOP >= TAIL:
            problems.append(f"tail: {run * HOP:.2f} s of sound after the last word")
    return problems


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for p in sys.argv[2:]:
            print(scan(p, sys.argv[1]), p)
        raise SystemExit
    P = Path(__file__).resolve().parents[1]
    sys.argv = [sys.argv[0], "none"]
    import importlib.util
    spec = importlib.util.spec_from_file_location("n", P / "tools" / "narrate.py")
    n = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(n)
    flagged = 0
    for text in n.lines():
        if not n.takes(text):
            print("NO TAKE YET:", text)
            continue
        seed, path = n.best(text)
        found = scan(path, text)
        if found:
            flagged += 1
            print(f"{seed:7} {text[:60]!r}\n        " + "\n        ".join(found))
    print(flagged, "line(s) flagged")
