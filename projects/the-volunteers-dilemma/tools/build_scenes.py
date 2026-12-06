"""Build scenes.json and script/script.md from the marked-up script (script/markup.md).

markup.md is the source of truth: editor marks in [brackets] are dropped from the spoken text, and claim markers are
added to the paragraphs listed in CLAIMS. Run after any script change, then `narrate.py plan`:

    python3 projects/the-volunteers-dilemma/tools/build_scenes.py
"""
import json
import re
from pathlib import Path

P = Path(__file__).resolve().parents[1]
META = [("s01-cold-open", "00 · Cold open: the smoke-filled room"),
        ("s02-dilemma", "01 · The Volunteer's Dilemma"),
        ("s03-streetlight", "02 · The streetlight"),
        ("s04-maths", "03 · The maths of waiting"),
        ("s05-nature", "04 · Nature's version"),
        ("s06-internet", "05 · The internet's version"),
        ("s07-why-volunteer", "06 · Why anyone volunteers"),
        ("s08-not-apathy", "07 · It isn't that nobody cares"),
        ("s09-steps-forward", "08 · The one who steps forward")]
CLAIMS = {  # the first spoken words of a paragraph -> the claims it makes
    "In 1968, two psychologists": ["c-smoke-room"], "Students who were alone": ["c-smoke-room"],
    "It's the shared fridge": ["c-xz-delay"],
    "In 1985, the sociologist": ["c-diekmann"], "That's the trap": ["c-two-equilibria"],
    "And the bigger the group": ["c-group-size"], "In the Kalahari": ["c-meerkat-sentinel"],
    "Biologists use the same": ["c-archetti-nature"], "Researchers found": ["c-selfish-sentinel"],
    "One of those pieces": ["c-xz"], "In 2021, a helpful": ["c-xz-pressure"], "The maintainer wrote back": ["c-collin-capacity"],
    "In 2024, a backdoor": ["c-xz", "c-xz-delay"], "And it wasn't the first": ["c-heartbleed", "c-openssl-team"],
    "One: make the cost": ["c-cost-of-inaction"], "Three: name the person": ["c-point-at-one"]}

body = (P / "script" / "markup.md").read_text(encoding="utf-8").split("\n---\n")[1]
secs = re.split(r"(?m)^## ", body)[1:]
assert len(secs) == len(META), f"{len(secs)} sections, expected {len(META)}"

old = {s["scene_id"]: s for s in json.loads((P / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
scenes, used = [], set()
script = ["# Script: Everyone Wants It Done. Nobody Wants to Do It.", "",
          "Spoken adaptation of the Reckoning Self essay (https://reckoningself.substack.com/p/everyone-wants-it-done-nobody-wants), "
          "draft 2 of 2026-12-03 for the owner's approval, about 9 minutes in Paper & Signal. Generated from script/markup.md "
          "(which has the editor's module marks) by tools/build_scenes.py. Claims carry [claim:...] markers from research/ledger.json.", ""]
for (sid, head), sec in zip(META, secs):
    paras = [re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", "", block)).strip() for block in sec.split("\n", 1)[1].strip().split("\n\n")]
    paras = [p for p in paras if p]
    marked, ids = [], []
    for p in paras:
        tags = next((v for k, v in CLAIMS.items() if p.startswith(k)), [])
        used.update(tags)
        ids += tags
        marked.append(p + "".join(f" [claim:{c}]" for c in tags))
    text = "\n\n".join(paras)
    script += [f"## {head} ({sid})", "", "\n\n".join(marked), ""]
    scene = {**old.get(sid, {}), "scene_id": sid, "order": len(scenes) + 1, "purpose": head, "narration_text": text,
             "visual_strategy": "Paper & Signal (Video Editing Bible Vol. 01); see script/markup.md",
             "planned_duration_seconds": round(len(text.split()) / 139 * 60, 1), "claim_ids": list(dict.fromkeys(ids))}
    scene.setdefault("transition_in", {"type": "cut", "duration_seconds": 0.0})
    scene.setdefault("transition_out", {"type": "cut", "duration_seconds": 0.0})
    scene.setdefault("hold_after_seconds", 0.6)
    scenes.append(scene)
missing = {c for v in CLAIMS.values() for c in v} - used
assert not missing, f"claims not placed: {missing}"
script += ["## Source and visual notes", "", "Sources: research/ledger.json. Pictures: assets/sources.json (public domain / CC0). "
           "Visual plan: prototype/visual-plan.md, then the beat sheet.", ""]
(P / "script" / "script.md").write_text("\n".join(script), encoding="utf-8")
data = json.loads((P / "scenes.json").read_text(encoding="utf-8"))
data["scenes"] = scenes
(P / "scenes.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(sum(len(s["narration_text"].split()) for s in scenes), "words in", len(scenes), "scenes")
