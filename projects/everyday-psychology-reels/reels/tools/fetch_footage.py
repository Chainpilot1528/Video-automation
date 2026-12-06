"""Search Pexels for each planned shot and download the first portrait clip not used anywhere in the project.

    .venv/bin/python projects/everyday-psychology-reels/reels/tools/fetch_footage.py [r01 r02 ...]
Asset ids: clip-<reel>-<name>. Existing ids are skipped.
"""
import json, re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; P = R.parent; ROOT = P.parents[1]
PIPE = str(ROOT / ".venv" / "bin" / "pipeline")
plan = json.loads((R / "footage.json").read_text())
only = sys.argv[1:]
reg = json.loads((P / "assets" / "registry.json").read_text())["assets"]
have = {a["asset_id"] for a in (reg if isinstance(reg, list) else reg.values())}
for reel, shots in plan.items():
    if only and reel not in only:
        continue
    for name, query in shots:
        aid = f"clip-{reel}-{name}"
        if aid in have:
            continue
        out = subprocess.run([PIPE, "stock", "search", query, "--orientation", "portrait", "--count", "12", "--project", str(P)],
                             capture_output=True, text=True).stdout
        refs = [l.split()[0] for l in out.splitlines() if l.startswith("pexels:video:") and "[used" not in l]
        ok = False
        for ref in refs[:3]:
            r = subprocess.run([PIPE, "stock", "add", str(P), ref, "--id", aid], capture_output=True, text=True)
            if r.returncode == 0:
                print(aid, ref, flush=True); ok = True; break
        if not ok:
            print(aid, "NOT FOUND", query, flush=True)
