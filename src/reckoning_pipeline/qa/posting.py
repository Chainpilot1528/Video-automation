"""Checks on a finished video before it's posted, for shorts and full-length videos.

Measured: the format, whether the first frame is already moving (and not black), how long before the voice starts,
dead air at the end, and loudness. Not measurable, so always listed for a person to do: the mute test, the
eyes-closed test and the stranger test.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Mode = Literal["short", "long"]

VOICE_BELOW = 8.0           # LU under the programme loudness: quieter than this is music or silence, not the voice
# Dark-canvas videos are mostly near-black, so both measures look at the brightest / most-changed few pixels.
MOTION_MIN = 4              # grey-level change (99th percentile) between frame 0 and 0.5 s that counts as moving
BLACK_MAX = 20              # a frame whose 95th-percentile grey level is below this is black
LIMITS = {
    # voice must start within, dead air allowed at the end, maximum length
    "short": {"voice_start": 0.5, "tail": 1.0, "max_seconds": 180.0},
    "long": {"voice_start": 2.0, "tail": 20.0, "max_seconds": None},   # end screens run up to 20 s
}
MANUAL = [
    "Mute test: watch it on a phone with the sound off. Does it still make sense?",
    "Eyes-closed test: listen without watching. Does the audio alone keep you?",
    "Stranger test: show someone the first 3 seconds. Can they say what it's about?",
]


@dataclass
class Measurements:
    width: int
    height: int
    duration: float
    first_frame_level: float     # 95th-percentile grey level of frame 0
    first_motion: float          # 99th-percentile grey-level change, frame 0 to 0.5 s
    voice_start: float           # when the voice first comes in
    tail: float                  # time after the voice's last word
    loudness: float | None       # integrated LUFS
    peak: float | None           # true peak, dBFS


@dataclass
class PostingCheck:
    mode: Mode
    m: Measurements
    problems: list[str] = field(default_factory=list)
    good: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.problems


def _grey(ffmpeg: str, video: Path, at: float) -> bytes:
    return subprocess.run([ffmpeg, "-v", "error", "-ss", f"{at:.2f}", "-i", str(video), "-frames:v", "1", "-vf",
                           "scale=64:64,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout


def measure(ffmpeg: str, ffprobe: str, video: Path) -> Measurements:
    probe = json.loads(subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                       "format=duration:stream=width,height", "-of", "json", str(video)],
                                      capture_output=True, text=True, check=True).stdout)
    duration = float(probe["format"]["duration"])
    a, b = _grey(ffmpeg, video, 0.0), _grey(ffmpeg, video, min(0.5, duration / 2))
    level = sorted(a)[int(0.95 * (len(a) - 1))] if a else 0
    change = sorted(abs(x - y) for x, y in zip(a, b))
    motion = change[int(0.99 * (len(change) - 1))] if change else 0
    run = subprocess.run([ffmpeg, "-hide_banner", "-i", str(video), "-vn", "-af",
                          "ebur128=peak=true:metadata=1,ametadata=print:key=lavfi.r128.M:file=-", "-f", "null", "-"],
                         capture_output=True, text=True)
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", run.stderr)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", run.stderr)
    loudness = float(lufs[-1]) if lufs else None
    # momentary loudness every ~0.1 s; the voice is what sits near the programme level, a music bed sits well under it
    times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", run.stdout)]
    levels = [float(v) for v in re.findall(r"lavfi\.r128\.M=(-?[\d.]+)", run.stdout)]
    loud = [t for t, v in zip(times, levels) if loudness is not None and v > loudness - VOICE_BELOW]
    voice = max(loud[0] - 0.4, 0.0) if loud else 0.0           # M is a 0.4 s window ending at t
    tail = duration - loud[-1] if loud else 0.0
    return Measurements(probe["streams"][0]["width"], probe["streams"][0]["height"], duration, round(level, 1),
                        round(motion, 2), round(voice, 2), round(max(tail, 0.0), 2), loudness,
                        float(peak[-1]) if peak else None)


def judge(m: Measurements, mode: Mode | None = None) -> PostingCheck:
    mode = mode or ("short" if m.height > m.width and m.duration <= 180 else "long")
    lim = LIMITS[mode]
    c = PostingCheck(mode, m)
    bad, ok = c.problems.append, c.good.append
    if mode == "short":
        (ok if m.height * 9 == m.width * 16 else bad)(f"format {m.width}x{m.height}" +
                                                      ("" if m.height * 9 == m.width * 16 else ": a short needs 9:16"))
        if lim["max_seconds"] and m.duration > lim["max_seconds"]:
            bad(f"{m.duration:.0f} s long; YouTube Shorts stop at {lim['max_seconds']:.0f} s")
    else:
        (ok if m.width * 9 == m.height * 16 else bad)(f"format {m.width}x{m.height}" +
                                                      ("" if m.width * 9 == m.height * 16 else ": expected 16:9"))
    if m.first_frame_level < BLACK_MAX:
        bad("the first frame is black; open on the picture, not a fade from black")
    elif m.first_motion < MOTION_MIN:
        bad("the first half-second is still; something should already be moving on frame 1")
    else:
        ok("the first frame is visible and moving")
    if m.voice_start > lim["voice_start"]:
        bad(f"the voice starts at {m.voice_start:.1f} s; start talking within {lim['voice_start']:g} s")
    else:
        ok(f"the voice starts at {m.voice_start:.1f} s")
    if m.tail > lim["tail"]:
        bad(f"{m.tail:.1f} s of silence at the end; end on the last word" +
            (" (or loop back to the start)" if mode == "short" else " or the end screen"))
    else:
        ok(f"{m.tail:.1f} s after the last word")
    if m.loudness is not None:
        (ok if -16 <= m.loudness <= -12 else bad)(f"loudness {m.loudness:.1f} LUFS" +
                                                   ("" if -16 <= m.loudness <= -12 else " (aim for -14)"))
    if m.peak is not None and m.peak > -1.0:
        bad(f"peaks at {m.peak:.1f} dBFS; keep them at or below -1")
    return c


def format_posting(c: PostingCheck) -> str:
    kind = "short" if c.mode == "short" else "full-length video"
    lines = [f"Before posting ({kind}, {c.m.duration:.1f} s):"]
    lines += [f"  ok    {g}" for g in c.good] + [f"  FIX   {p}" for p in c.problems]
    lines += ["", "Do these yourself:"] + [f"  [ ] {x}" for x in MANUAL]
    lines += ["", "READY" if c.passed else f"{len(c.problems)} thing(s) to fix"]
    return "\n".join(lines)
