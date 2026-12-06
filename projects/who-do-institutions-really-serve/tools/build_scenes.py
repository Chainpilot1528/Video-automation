"""Build scenes.json and script/script.md from the marked-up script (script/markup.md).

markup.md is the source of truth: editor marks in [brackets] are dropped from the spoken text, and claim markers are
added to the paragraphs listed in CLAIMS. Run after any script change, then `narrate.py plan`:

    python3 projects/who-do-institutions-really-serve/tools/build_scenes.py
"""
import json
import re
from pathlib import Path

P = Path(__file__).resolve().parents[1]
META = [("s01-cold-open", "00 · Cold open: the shortfall that doubled (Jo Hamilton)"),
        ("s02-waiting-room", "01 · Stakes: The waiting room"),
        ("s03-old-machine", "02 · Investigation: The old machine (India)"),
        ("s04-cant-be-wrong", "03 · Evidence: The system can't be wrong (Post Office)"),
        ("s05-number-game", "04 · Evidence: The number game (VA, Goodhart)"),
        ("s06-nobody-decided", "05 · Investigation: Nobody decided"),
        ("s07-honest-part", "06 · Honest uncertainty: the honest part"),
        ("s08-question", "07 · Resolution: The question")]
CLAIMS = {  # the first spoken words of a paragraph -> the claims it makes
    "In 2023, Rashmi Sharma": ["c-sharma-study"], "One historical detail": ["c-colonial-roots"],
    "After Independence": ["c-layered"], "Sharma's paper points": ["c-sharma-findings"],
    "Over fifteen years": ["c-horizon-700", "c-horizon-outcomes"], "The Criminal Cases Review": ["c-ccrc-largest"],
    "And it didn't happen overnight": ["c-horizon-2009", "c-horizon-act"], "At the VA hospital": ["c-va-unofficial-lists"],
    "About seventeen hundred": ["c-va-1700"], "Why? Facilities": ["c-va-targets"], "Phoenix had reported": ["c-va-24-115"],
    "There's a name for this": ["q-goodhart-strathern"],
    "A village post office": ["c-hamilton-helpline"], "She rings the Post Office": ["c-hamilton-helpline"],
    "She's told she's the only": ["c-hamilton-helpline"], "Jo was one of more": ["c-horizon-700"],
    "At one veterans' hospital": ["c-va-24-115"], "Remember Jo Hamilton": ["c-hamilton-plea", "c-hamilton-quashed"],
    "The computer had been wrong": ["c-hamilton-quashed"]}

body = (P / "script" / "markup.md").read_text(encoding="utf-8").split("\n---\n")[1]
secs = re.split(r"(?m)^## ", body)[1:]
assert len(secs) == len(META), f"{len(secs)} sections, expected {len(META)}"

old = {s["scene_id"]: s for s in json.loads((P / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
scenes, used = [], set()
script = ["# Script: Who Do Institutions Really Serve?", "",
          "Spoken adaptation of the Reckoning Self essay (https://reckoningself.substack.com/p/who-do-institutions-really-serve), "
          "approved by the channel owner on 2026-11-20 (new cold open and ending approved 2026-12-04) and cut to about 12½ minutes for the Paper & Signal look. Generated from "
          "script/markup.md (which has the editor's module marks) by tools/build_scenes.py. Claims carry [claim:...] markers "
          "from research/ledger.json.", ""]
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
