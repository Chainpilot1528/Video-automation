"""Re-record lines whose chosen take has a stray sound (tools/scan_takes.py) or that have no take yet, and pin a clean one.

New seeds are tried in order until two clean takes at a calm pace exist (or the seeds run out); the clean take closest
to the target pace is pinned in narration/aant-work/pinned.json, which narrate.py's ``best`` honours.

    voice-cloner/.venv/bin/python projects/.../tools/fix_takes.py
"""
import json
import sys
from pathlib import Path

import torch

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "voice-cloner"))
sys.path.insert(0, str(P / "tools"))
import clone  # noqa: E402  (approved defaults: temperature 0.4, speed 1.0)
import scan_takes  # noqa: E402

sys.argv = [sys.argv[0], "none"]
import importlib.util  # noqa: E402
spec = importlib.util.spec_from_file_location("n", P / "tools" / "narrate.py")
n = importlib.util.module_from_spec(spec)
spec.loader.exec_module(n)

SEEDS = (11, 22, 33, 44, 121, 132, 143, 154, 165, 176, 187, 198)
PIN = n.WORK / "pinned.json"
pinned = json.loads(PIN.read_text(encoding="utf-8")) if PIN.exists() else {}


def clean(path, text):
    return not scan_takes.scan(path, text)


def calm(path, text):
    return n.SLOW <= n.wpm(path, text) <= n.RUSHED


todo = []
for text in n.lines():
    if not n.takes(text):
        todo.append(text)
    elif text not in pinned and scan_takes.scan(n.best(text)[1], text):
        todo.append(text)
print(len(todo), "lines to re-record", flush=True)

tts = clone.load_model()
refs = [str(f) for f in clone.saved_voice_files("aant")]
for k, text in enumerate(todo, 1):
    d = n.TAKES / n.key(text)
    d.mkdir(parents=True, exist_ok=True)
    (d / "text.txt").write_text(text, encoding="utf-8")
    for s in SEEDS:
        good = [f for f in n.takes(text).values() if clean(f, text) and calm(f, text)]
        if len(good) >= 2:
            break
        if (d / f"seed{s}.wav").exists():
            continue
        torch.manual_seed(s)
        tmp = d / f"seed{s}.partial.wav"
        clone.synthesize_to_file(tts, text, refs, "en", str(tmp), temperature=0.4, speed=1.0)
        tmp.replace(d / f"seed{s}.wav")
    takes = n.takes(text)
    ok = {k2: f for k2, f in takes.items() if clean(f, text)} or takes
    seed = min(ok, key=lambda k2: abs(n.wpm(ok[k2], text) - n.target_wpm(text)))
    pinned[text] = seed
    PIN.write_text(json.dumps(pinned, indent=2, ensure_ascii=False), encoding="utf-8")
    status = "clean" if clean(takes[seed], text) else "BEST AVAILABLE, STILL FLAGGED"
    print(f"{k}/{len(todo)} {seed} {status} {round(n.wpm(takes[seed], text))} wpm  {text[:60]}", flush=True)
print("fix done", flush=True)
