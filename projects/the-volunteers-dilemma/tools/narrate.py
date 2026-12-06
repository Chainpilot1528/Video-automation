"""Narrate every scene in the channel owner's own cloned voice ("aant", XTTS v2 in voice-cloner/), the narrator style
approved on the-mathematical-reason-aant: the approved voice settings, the calmest of several takes, narrator pauses,
the 7 kHz "s" fix, and no speed-up.

Five steps, all resumable (takes already recorded are kept):

    .venv/bin/python projects/the-volunteers-dilemma/tools/narrate.py plan
    voice-cloner/.venv/bin/python projects/the-volunteers-dilemma/tools/narrate.py clone
    .venv/bin/python projects/the-volunteers-dilemma/tools/narrate.py assemble
    (listen to narration/aant-work/clips/, then)
    .venv/bin/python projects/the-volunteers-dilemma/tools/narrate.py import [take]

Take 2 is the same narration 9% faster:

    .venv/bin/python projects/the-volunteers-dilemma/tools/narrate.py faster
    .venv/bin/python projects/the-volunteers-dilemma/tools/narrate.py import 2 --faster

Takes: one per line first (seed 11). Lines outside a calm pace (110-190 words a minute) get three more takes, and
lines still rushed after that get six more. The take nearest a calm 150 wpm (plus a beat at each internal stop) is used.
"""
import dataclasses
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from reckoning_pipeline.narration.humanize import plan_pieces  # noqa: E402

# VOICE=charisma-raw picks the owner's second cloned voice (owner asked 2026-12-04 to use clone-raw for this video).
VOICE = os.environ.get("VOICE", "aant")
WORK = P / "narration" / f"{VOICE}-work"       # under narration/, so git ignores the audio
TAKES = WORK / "takes"
PLAN = WORK / "pieces.json"
FFMPEG = "/opt/local/bin/ffmpeg"
FIRST_SEED, MORE_SEEDS, LAST_SEEDS = 11, (22, 33, 44), (55, 66, 77, 88, 99, 110)
RUSHED, SLOW = 190, 110                       # words per minute in the trimmed take
TEMPO = 1.09                                  # "faster": the whole chapter, pitch kept (owner chose 1.09 over 1.06, 2026-11-22)
FAST = WORK / f"x{TEMPO}"
# Takes with a stray clone sound muted by hand (2026-11-03); the originals are kept as orig-<seed>.wav.bak.
PINNED = json.loads((WORK / "pinned.json").read_text(encoding="utf-8")) if (WORK / "pinned.json").exists() else {}
PIECE_GAIN_DB = -3.0                         # XTTS pieces can peak at 0 dBFS; leave headroom before joining
# The clone's "s" sounds are harsh; a dynamic EQ turns a narrow band at 7 kHz down only while an "s" is loud
# (option 5 of the 2026-10-27 comparison, chosen by ear).
SIBILANCE_EQ = ("adynamicequalizer=dfrequency=7000:dqfactor=2.0:tfrequency=7000:tqfactor=2.0:ratio=5:attack=1:"
                "release=40:range=16:mode=cutabove:auto=adaptive")
CREATOR = "Channel owner (own voice, cloned)"
EVIDENCE = ("XTTS v2 clone of the channel owner's own voice (voice-cloner/voices/aant); "
            "the owner confirmed on 2026-10-26 that the reference clips are their own voice") if VOICE == "aant" else (
    f"XTTS v2 clone of the channel owner's own voice (voice-cloner/voices/{VOICE}); "
    "the owner confirmed on 2026-12-03 that the source recording is their own voice")


def scenes():
    return {s["scene_id"]: s["narration_text"] for s in json.loads((P / "scenes.json").read_text(encoding="utf-8"))["scenes"]}


def key(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def n_words(text):
    return len(re.findall(r"[A-Za-z0-9'’-]+", text))


_speech = {}


def wpm(path, text):
    """Pace of a take with its leading, trailing and long internal silence removed."""
    if path not in _speech:
        err = subprocess.run([FFMPEG, "-i", str(path), "-af", "silenceremove=start_periods=1:start_threshold=-45dB:"
                              "stop_periods=-1:stop_threshold=-45dB:stop_duration=0.15", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        h, m, s = re.findall(r"time=(\d+):(\d+):([\d.]+)", err)[-1]
        _speech[path] = max(int(h) * 3600 + int(m) * 60 + float(s), 0.1)
    return n_words(text) / _speech[path] * 60


def target_wpm(text):
    """A calm narrator: 150 wpm, plus a 0.3 s beat at each internal full stop, comma or ellipsis."""
    seconds = n_words(text) / 150 * 60 + 0.3 * len(re.findall(r"[.,…](?=\s+\S)", text))
    return n_words(text) / seconds * 60


def takes(text):
    d = TAKES / key(text)
    if not (d / "text.txt").exists() or d.joinpath("text.txt").read_text(encoding="utf-8") != text:
        return {}
    return {f.stem: f for f in sorted(d.glob("seed*.wav")) if "partial" not in f.name}


_gap = {}


def broken(path):
    """A take with a 1.5 s+ hole in it: the clone stalled or babbled (charisma-raw did this on a few lines)."""
    if path not in _gap:
        err = subprocess.run([FFMPEG, "-i", str(path), "-af", "silencedetect=n=-40dB:d=0.4", "-f", "null", "-"],
                             capture_output=True, text=True).stderr
        _gap[path] = max([float(x) for x in re.findall(r"silence_duration: ([\d.]+)", err)] or [0]) >= 1.5
    return _gap[path]


def best(text):
    if text in PINNED:   # a take fixed by hand keeps its place (muting a stray sound changes its measured pace)
        return PINNED[text], takes(text)[PINNED[text]]
    ok = {k: f for k, f in takes(text).items() if not broken(f)} or takes(text)
    return min(ok.items(), key=lambda kv: abs(wpm(kv[1], text) - target_wpm(text)))


def lines():
    return list(dict.fromkeys(t for texts in json.loads(PLAN.read_text(encoding="utf-8")).values() for t in texts))


STEP = sys.argv[1]

if STEP == "plan":
    WORK.mkdir(parents=True, exist_ok=True)
    plan = {sid: [piece.text for piece in plan_pieces(text)] for sid, text in scenes().items()}
    PLAN.write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
    print(sum(len(v) for v in plan.values()), "pieces in", len(plan), "scenes")

elif STEP == "clone":
    import torch
    sys.path.insert(0, str(ROOT / "voice-cloner"))
    import clone  # the approved defaults: temperature 0.4, speed 1.0, no soften/reverb
    refs = [str(f) for f in clone.saved_voice_files(VOICE)]
    tts = None

    def record(text, seeds):
        global tts
        have = takes(text)
        missing = [s for s in seeds if f"seed{s}" not in have]
        if missing and tts is None:
            tts = clone.load_model()
        d = TAKES / key(text)
        for s in missing:
            d.mkdir(parents=True, exist_ok=True)
            (d / "text.txt").write_text(text, encoding="utf-8")
            torch.manual_seed(s)
            tmp = d / f"seed{s}.partial.wav"
            clone.synthesize_to_file(tts, text, refs, "en", str(tmp), temperature=0.4, speed=1.0)
            tmp.replace(d / f"seed{s}.wav")
        return len(missing)

    todo = lines()
    print(len(todo), "lines", flush=True)
    for n, text in enumerate(todo, 1):
        made = record(text, (FIRST_SEED,))
        print(f"pass 1 {n}/{len(todo)} +{made} {text[:60]}", flush=True)
    off = [t for t in todo if not SLOW <= wpm(takes(t)[f"seed{FIRST_SEED}"], t) <= RUSHED]
    print(len(off), "lines outside a calm pace", flush=True)
    for n, text in enumerate(off, 1):
        made = record(text, MORE_SEEDS)
        print(f"pass 2 {n}/{len(off)} +{made} {text[:60]}", flush=True)
    still = [t for t in off if min(wpm(f, t) for f in takes(t).values()) > RUSHED]
    print(len(still), "lines still rushed", flush=True)
    for n, text in enumerate(still, 1):
        made = record(text, LAST_SEEDS)
        print(f"pass 3 {n}/{len(still)} +{made} {text[:60]}", flush=True)
    print("clone done", flush=True)

elif STEP == "assemble":
    from reckoning_pipeline.media.audio import Tools
    from reckoning_pipeline.narration import humanize
    tools = Tools(FFMPEG, "/opt/local/bin/ffprobe")
    # Every line plays exactly as cloned: the "even pace" speed-up made the cloned voice warble.
    humanize.pace_boosts = lambda pieces, rates: [1.0 / p.tempo for p in pieces]
    planned = humanize.plan_pieces

    def narrator_pauses(text):
        """A beat after a chapter's first line, before a turn ("But", "And yet"), and after a question."""
        pieces = planned(text)
        out = []
        for i, p in enumerate(pieces):
            gap, nxt = p.gap_after, pieces[i + 1].text if i + 1 < len(pieces) else ""
            if i == 0:
                gap = max(gap, 0.6)
            if re.match(r"(But|And yet)\b", nxt):
                gap = max(gap, 0.7)
            if p.text.rstrip().endswith("?") and nxt:
                gap = max(gap, 1.0 if nxt.rstrip().endswith("?") else 1.1)
            out.append(dataclasses.replace(p, gap_after=gap))
        return out

    humanize.plan_pieces = narrator_pauses
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    report, clips = {}, WORK / "clips"
    clips.mkdir(parents=True, exist_ok=True)
    for sid, text in scenes().items():
        chosen = []
        for t in plan[sid]:
            name, path = best(t)
            chosen.append(path)
            report.setdefault(sid, []).append({"text": t, "take": name, "wpm": round(wpm(path, t)),
                                               "target_wpm": round(target_wpm(t)), "takes_tried": len(takes(t))})
        made = iter(chosen)

        def synth(piece_text, path):
            subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(next(made)), "-af",
                            f"volume={PIECE_GAIN_DB}dB,{SIBILANCE_EQ}", str(path)], check=True)

        out = WORK / f"{sid}.wav"
        with tempfile.TemporaryDirectory() as tmp:
            timings = humanize.humanized_tts(tools, synth, text, out, speed=1.0, work_dir=Path(tmp))
        out.with_suffix(".timing.json").write_text(json.dumps([{"text": t, "start": a, "end": b} for t, a, b in timings],
                                                              indent=2, ensure_ascii=False), encoding="utf-8")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(out), "-c:a", "libmp3lame", "-q:a", "2",
                        str(clips / f"{sid}.mp3")], check=True)
        print(sid, len(timings), "sentences", flush=True)
    (WORK / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

elif STEP == "faster":
    # The owner asked for the voice a little faster (2026-11-03, "Yes, use 6%" after a chapter 2 prototype): the
    # whole chapter is sped up evenly with its pitch kept, and its sentence timings are scaled to match.
    FAST.mkdir(parents=True, exist_ok=True)
    for sid in scenes():
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(WORK / f"{sid}.wav"), "-af", f"atempo={TEMPO}",
                        "-ar", "48000", str(FAST / f"{sid}.wav")], check=True)
        timings = json.loads((WORK / f"{sid}.timing.json").read_text(encoding="utf-8"))
        for t in timings:
            t["start"], t["end"] = round(t["start"] / TEMPO, 3), round(t["end"] / TEMPO, 3)
        (FAST / f"{sid}.timing.json").write_text(json.dumps(timings, indent=2, ensure_ascii=False), encoding="utf-8")
        print(sid, flush=True)

elif STEP == "import":
    take = sys.argv[2] if len(sys.argv) > 2 else "1"
    src, evidence = (FAST, f"{EVIDENCE}; sped up {round((TEMPO - 1) * 100)}% at the owner's request") \
        if "--faster" in sys.argv else (WORK, EVIDENCE)
    pipeline = str(ROOT / ".venv" / "bin" / "pipeline")
    for sid in scenes():
        subprocess.run([pipeline, "narration", "import", str(P), sid, str(src / f"{sid}.wav"), "--creator", CREATOR,
                        "--method", "user_supplied", "--evidence", evidence, "--take", take], check=True)
    subprocess.run([pipeline, "narration", "build", str(P)], check=True, capture_output=True)
    report = json.loads((P / "reports" / "narration.json").read_text(encoding="utf-8"))
    for c in report["chunks"]:   # the built files are normalised copies; give each its sentence timings
        shutil.copyfile(src / f"{c['scene_id']}.timing.json", (P / c["path"]).with_suffix(".timing.json"))
    print(subprocess.run([pipeline, "narration", "build", str(P)], check=True, capture_output=True, text=True).stdout)
