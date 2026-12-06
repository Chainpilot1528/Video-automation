"""Assemble a project's visual plan from templates, timed to the measured narration.

    plan = Plan(project_dir)
    t = plan.at("s01-intro", "Five years later") - 0.2
    plan.add("s01-intro", t, "Five years later", bank.diverging_paths(t, ...))
    plan.save()
"""

from __future__ import annotations

import json
from pathlib import Path

from .kit import add_glow, shape, stars

LEAD = 0.25            # the compiler's default seconds of picture before narration starts
TIMED_KEYS = ("end", "motion_start", "motion_end")


class PlanError(ValueError):
    """A phrase or scene the plan refers to does not exist."""


class Plan:
    def __init__(self, project_dir: Path | str, *, narration: bool = True):
        self.project_dir = Path(project_dir)
        scenes = json.loads((self.project_dir / "scenes.json").read_text(encoding="utf-8"))["scenes"]
        self.leads = {s["scene_id"]: (s.get("lead_in_seconds") if s.get("lead_in_seconds") is not None else LEAD)
                      for s in scenes}
        self.chunks: dict[str, dict] = {}
        report = self.project_dir / "reports" / "narration.json"
        if narration and report.is_file():
            self.chunks = {c["scene_id"]: c for c in json.loads(report.read_text(encoding="utf-8"))["chunks"]}
        self.beats: list[dict] = []
        manifest = self.project_dir / "project.json"
        self.theme = (json.loads(manifest.read_text(encoding="utf-8")).get("theme", "descent")
                      if manifest.is_file() else "descent")

    def at(self, scene: str, needle: str, nth: int = 0) -> float:
        """Scene time where ``needle`` is spoken (placed inside its sentence by character position)."""
        sentences = self.chunks.get(scene, {}).get("sentences", [])
        hits = [s for s in sentences if needle.lower() in s["text"].lower()]
        if len(hits) <= nth:
            raise PlanError(f"{scene}: no spoken phrase contains {needle!r}")
        h = hits[nth]
        frac = h["text"].lower().index(needle.lower()) / max(len(h["text"]), 1)
        return round(self.leads[scene] + h["start"] + (h["end"] - h["start"]) * frac, 2)

    def add(self, scene: str, start: float, takeaway: str, layers: list[dict], *, claims=(), sources=(),
            background: bool = True) -> dict:
        """One beat from ``start`` (scene seconds) until the next beat. Layer times are scene seconds."""
        n = 1 + sum(1 for b in self.beats if b["scene_id"] == scene)
        rel = []
        for la in layers:
            la = {**la, "start": round(max(la.get("start", 0.0) - start, 0.0), 2)}
            for key in TIMED_KEYS:
                if la.get(key) is not None:
                    la[key] = round(max(la[key] - start, 0.0), 2)
            rel.append(la)
        has_footage = any(la["kind"] in ("video", "image") for la in rel)
        if background and not has_footage:   # graphics sit on stars (descent) or on paper with a faint grain (editorial)
            back = (shape("grain", 0.5, 0.5, 1.0, 1.0, 0.0, seed=5, fade_in=0.0, enter="none")
                    if self.theme in ("editorial", "signal", "collage", "vellum", "vellum_light") else stars(7 + n))
            rel = [back] + rel
        assets = list(dict.fromkeys(la["asset_id"] for la in rel if la["kind"] in ("video", "image")))
        beat = {"beat_id": f"v-{scene}-b{n:02d}", "scene_id": scene, "order": n, "takeaway": takeaway,
                "visual_type": "licensed_stock" if assets else "typography", "asset_ids": assets,
                "layers": add_glow(rel), "claim_ids": list(claims), "source_ids": list(sources),
                "offset_seconds": round(start, 2)}
        self.beats.append(beat)
        return beat

    def save(self, path: Path | None = None) -> Path:
        out = path or self.project_dir / "visuals.json"
        out.write_text(json.dumps({"schema_version": "1.0", "beats": self.beats}, indent=2, ensure_ascii=False) + "\n",
                       encoding="utf-8")
        return out
