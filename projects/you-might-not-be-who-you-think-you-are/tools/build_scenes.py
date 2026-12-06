"""Build scenes.json and script/script.md from the marked-up script (script/markup.md).

markup.md is the source of truth: editor marks in [brackets] are dropped from the spoken text, and claim markers are
added to the paragraphs listed in CLAIMS. Run after any script change, then `narrate.py plan`:

    python3 projects/you-might-not-be-who-you-think-you-are/tools/build_scenes.py
"""
import json
import re
from pathlib import Path

P = Path(__file__).resolve().parents[1]
META = [("s01-cold-open", "00 · Cold open: the word I"),
        ("s02-vehicles", "01 · Stakes and context: The Vehicles of the Soul"),
        ("s03-physical", "02 · Layer: Physical, to act"),
        ("s04-astral", "03 · Layer: Astral, to feel"),
        ("s05-mental", "04 · Layer: Mental, to think"),
        ("s06-causal", "05 · Layer: Causal, to endure"),
        ("s07-sheaths", "06 · Parallel: The five sheaths"),
        ("s08-science", "07 · Investigation: What science says"),
        ("s09-what-are-you", "08 · Resolution: So what are you?")]
CLAIMS = {  # the first spoken words of a paragraph -> the claims it makes
    "Your body has changed": ["c-cells-replaced"], "The diagram comes from": ["c-diagram-1921", "c-jinarajadasa-bio"],
    "It describes four vehicles": ["c-four-vehicles"], "The diagram splits": ["c-mental-split"],
    "In Theosophy, those lasting": ["c-causal-reincarnation"], "The Taittiriya Upanishad": ["c-koshas"],
    "But there's an important difference": ["c-advaita-atman"], "But research on what scientists": ["c-bsc-components"],
    "But can those feelings be fooled": ["c-rubber-hand"], "Scientists also study": ["c-interoception"]}

body = (P / "script" / "markup.md").read_text(encoding="utf-8").split("\n---\n")[1]
secs = re.split(r"(?m)^## ", body)[1:]
assert len(secs) == len(META), f"{len(secs)} sections, expected {len(META)}"

old = {s["scene_id"]: s for s in json.loads((P / "scenes.json").read_text(encoding="utf-8"))["scenes"]}
scenes, used = [], set()
script = ["# Script: You Might Not Be Who You Think You Are", "",
          "Spoken adaptation of the Reckoning Self essay (https://reckoningself.substack.com/p/you-might-not-be-who-you-think-you), "
          "cut to about 12 minutes for The Vellum look. Generated from "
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
             "visual_strategy": "The Vellum; see prototype/visual-list.md and script/markup.md",
             "planned_duration_seconds": round(len(text.split()) / 139 * 60, 1), "claim_ids": list(dict.fromkeys(ids))}
    scene.setdefault("transition_in", {"type": "cut", "duration_seconds": 0.0})
    scene.setdefault("transition_out", {"type": "cut", "duration_seconds": 0.0})
    scene.setdefault("hold_after_seconds", 0.6)
    scenes.append(scene)
missing = {c for v in CLAIMS.values() for c in v} - used
assert not missing, f"claims not placed: {missing}"
script += ["## Source and visual notes", "", "Sources: research/ledger.json. Pictures: research/picture-downloads/sources.tsv. "
           "Visual plan: prototype/visual-list.md, then the beat sheet.", ""]
(P / "script" / "script.md").write_text("\n".join(script), encoding="utf-8")
data = json.loads((P / "scenes.json").read_text(encoding="utf-8"))
data["scenes"] = scenes
(P / "scenes.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(sum(len(s["narration_text"].split()) for s in scenes), "words in", len(scenes), "scenes")
