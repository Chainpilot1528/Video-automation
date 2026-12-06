"""Visual pace: how often something new appears on screen.

Viewers leave when the picture stops changing. In a short, a new shot every 2-3 seconds; in a full-length video,
a new visual every 5-8 seconds. "Something new" is a new beat or a layer arriving inside one (a line of text, a
figure, an image). A slow zoom on a held picture is motion, but it isn't new information, so it doesn't count.

Two sources: a project's compiled timeline (beats and layers, exact), or any finished video (shot cuts found by
FFmpeg's scene detection, which misses changes inside a shot, so it reads slower than the truth).
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Mode = Literal["short", "long"]


@dataclass(frozen=True)
class PaceLimits:
    shot_seconds: float      # average time between new shots
    hold_seconds: float      # longest time with nothing new on screen


LIMITS: dict[str, PaceLimits] = {"short": PaceLimits(3.5, 4.0), "long": PaceLimits(8.0, 15.0)}
SCENE_CHANGE = 0.15          # FFmpeg scene score that counts as a cut (dark-to-dark cuts score low)


@dataclass
class Hold:
    start: float
    seconds: float
    label: str


@dataclass
class PaceReport:
    mode: Mode
    duration: float
    shots: list[float]                      # start of every shot
    events: list[float]                     # start of every new thing on screen (shots included)
    labels: dict[float, str] = field(default_factory=dict)
    source: str = "timeline"

    @property
    def limits(self) -> PaceLimits:
        return LIMITS[self.mode]

    @property
    def average_shot(self) -> float:
        return self.duration / max(len(self.shots), 1)

    def holds(self) -> list[Hold]:
        """Every stretch longer than the limit with nothing new, longest first."""
        marks = sorted(set(self.events)) + [self.duration]
        out = [Hold(a, b - a, self.labels.get(a, "")) for a, b in zip(marks, marks[1:]) if b - a > self.limits.hold_seconds]
        return sorted(out, key=lambda h: -h.seconds)

    @property
    def passed(self) -> bool:
        return self.average_shot <= self.limits.shot_seconds and not self.holds()


def _clock(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def pace_from_timeline(timeline_path: Path, mode: Mode | None = None) -> PaceReport:
    plan = json.loads(timeline_path.read_text(encoding="utf-8"))
    shots, events, labels = [], [], {}
    for scene in plan["scenes"]:
        for seg in scene.get("segments") or []:
            at = round(scene["start"] + seg["start"], 2)
            shots.append(at)
            labels.setdefault(at, seg.get("label") or seg.get("beat_id") or scene["scene_id"])
            events.append(at)
            for layer in seg.get("layers") or []:
                t = round(at + float(layer.get("start", 0.0)), 2)
                if t < at + seg["duration"]:
                    events.append(t)
                    labels.setdefault(t, labels[at])
    duration = float(plan["total_duration"])
    return PaceReport(mode or ("short" if duration <= 90 else "long"), duration, sorted(shots), sorted(events), labels)


def pace_from_video(ffmpeg: str, ffprobe: str, video: Path, mode: Mode | None = None) -> PaceReport:
    probe = json.loads(subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration:stream=width,height",
                                       "-select_streams", "v:0", "-of", "json", str(video)],
                                      capture_output=True, text=True, check=True).stdout)
    duration = float(probe["format"]["duration"])
    w, h = probe["streams"][0]["width"], probe["streams"][0]["height"]
    err = subprocess.run([ffmpeg, "-hide_banner", "-i", str(video), "-an", "-vf",
                          f"scale=320:-2,select='gt(scene,{SCENE_CHANGE})',showinfo", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    cuts = [0.0] + [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", err)]
    guess: Mode = "short" if h > w and duration <= 180 else "long"
    return PaceReport(mode or guess, duration, cuts, cuts, {t: f"shot {i + 1}" for i, t in enumerate(cuts)}, "video")


def format_pace(report: PaceReport) -> str:
    lim = report.limits
    kind = "short" if report.mode == "short" else "full-length video"
    note = " (shot cuts only; changes inside a shot aren't counted)" if report.source == "video" else ""
    lines = [f"Visual pace ({kind}){note}: {len(report.shots)} shots in {_clock(report.duration)}",
             f"  a new shot every {report.average_shot:.1f} s (aim for {lim.shot_seconds:g} s or less)"]
    holds = report.holds()
    if holds:
        lines.append(f"  {len(holds)} stretch(es) over {lim.hold_seconds:g} s with nothing new on screen:")
        lines += [f"    {_clock(h.start)}  {h.seconds:4.1f} s  {h.label}" for h in holds[:10]]
        if len(holds) > 10:
            lines.append(f"    … and {len(holds) - 10} more")
    lines.append("PASS" if report.passed else "SLOW: add beats or layers where the picture holds")
    return "\n".join(lines)
