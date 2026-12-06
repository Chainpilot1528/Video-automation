"""Download and register the picked shots from prototype/candidates/board.json (owner-agreed picks, 2026-12-03).

Pexels clips go through `pipeline stock add`, Met prints through `pipeline archive add`, Wikimedia Commons files are
downloaded (a 2400 px rendition) and registered with `pipeline assets add` with their licence. Every asset lands
pending the owner's rights review. Already-registered ids are skipped.

    .venv/bin/python projects/the-volunteers-dilemma/tools/fetch_assets.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[1]
sys.path.insert(0, str(ROOT / "src"))
from reckoning_pipeline.utils.http import urlopen  # noqa: E402

PIPE = str(ROOT / ".venv/bin/pipeline")
UA = {"User-Agent": "reckoning-pipeline/0.1 (documentary research)"}
DL = P / "assets" / "downloads"

# asset id -> (board shot number, pick index 0/1/2 or an explicit ref, scene)
PICKS = {
    "clip-smoke":         (1, 0, "s01-cold-open"),
    "arc-exam-1960s":     (2, 1, "s01-cold-open"),
    "clip-writing-form":  (3, 2, "s01-cold-open"),
    "clip-fridge":        (4, 0, "s01-cold-open"),
    "clip-group-project": (5, 2, "s01-cold-open"),
    "clip-terminal":      (6, 1, "s01-cold-open"),
    "clip-stopwatch":     (7, 1, "s01-cold-open"),
    "arc-crowd-yonge":    (8, 1, "s02-dilemma"),
    "clip-clock":         (9, 2, "s02-dilemma"),
    "clip-street-dusk":   (10, 1, "s03-streetlight"),
    "clip-streetlight":   (11, 2, "s03-streetlight"),
    "clip-house-window":  (12, 0, "s03-streetlight"),
    "clip-dark-street":   (13, 1, "s03-streetlight"),
    "clip-meerkat-guard": (14, 0, "s05-nature"),
    "clip-meerkats-dig":  (15, 0, "s05-nature"),
    "art-audubon-goshawk": (16, 1, "s05-nature"),
    "arc-bacteria-sem":   (17, 0, "s05-nature"),
    "clip-meerkat-burrow": (18, 1, "s05-nature"),
    "clip-phone-scroll":  (19, 0, "s06-internet"),
    "arc-typist-1959":    (20, 1, "s06-internet"),
    "clip-desk-lamp":     (21, 0, "s06-internet"),
    "arc-heartbleed-logo": (22, "File:Heartbleed.svg", "s06-internet"),
    "clip-printer":       (23, 2, "s06-internet"),
    "clip-park-bench":    (24, 2, "s06-internet"),
    "arc-fire-company-1901": (25, 0, "s07-why-volunteer"),
    "clip-warning-sign":  (26, 2, "s07-why-volunteer"),
    "clip-team-talk":     (27, 0, "s07-why-volunteer"),
    "arc-first-aid-class": (28, 2, "s07-why-volunteer"),
    "clip-litter":        (29, 1, "s08-not-apathy"),
    "arc-wall-street-crowd": (30, 0, "s09-steps-forward"),
    "clip-empty-desk":    (31, 1, "s09-steps-forward"),
    # more visuals, owner accepted these picks 2026-12-04 (board shots 33-49)
    "clip-texting":       (33, 1, "s02-dilemma"),
    "clip-empty-restaurant": (34, 1, "s02-dilemma"),
    "clip-calendar":      (35, 0, "s03-streetlight"),
    "clip-phone-down":    (36, 1, "s03-streetlight"),
    "clip-sidewalk-pass": (37, 1, "s04-maths"),
    "clip-hourglass":     (38, 2, "s04-maths"),
    "clip-bus-stop":      (39, 2, "s04-maths"),
    "clip-crossing-overhead": (40, 1, "s04-maths"),
    "clip-server-rack":   (41, 0, "s06-internet"),
    "clip-red-coat":      (42, 0, "s07-why-volunteer"),
    "clip-applause":      (43, 2, "s07-why-volunteer"),
    "clip-couch":         (44, 0, "s08-not-apathy"),
    "clip-parent-kids":   (45, 0, "s08-not-apathy"),
    "clip-night-shift":   (46, 2, "s08-not-apathy"),
    "clip-laptop-night":  (47, 2, "s08-not-apathy"),
    "clip-dawn-street":   (48, 1, "s09-steps-forward"),
    "clip-still-in-crowd": (49, 1, "s09-steps-forward"),
}


def registered() -> set[str]:
    reg = P / "assets" / "registry.json"
    if not reg.exists():
        return set()
    data = json.loads(reg.read_text())
    items = data.get("assets", data) if isinstance(data, dict) else data
    return {a.get("asset_id") or a.get("id") for a in (items.values() if isinstance(items, dict) else items)}


def commons_info(title: str) -> dict:
    q = {"action": "query", "format": "json", "titles": title, "prop": "imageinfo",
         "iiprop": "url|extmetadata", "iiurlwidth": 2400}
    d = json.loads(urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q),
                                                  headers=UA), timeout=30).read())
    ii = list(d["query"]["pages"].values())[0]["imageinfo"][0]
    md = ii.get("extmetadata") or {}
    clean = lambda k: re.sub("<[^>]+>", "", (md.get(k) or {}).get("value", "")).strip()  # noqa: E731
    return {"url": ii["thumburl"], "page": ii["descriptionurl"], "license": clean("LicenseShortName"),
            "license_url": clean("LicenseUrl"), "artist": clean("Artist")[:120], "date": clean("DateTimeOriginal")[:60],
            "attribution_required": clean("AttributionRequired") == "true"}


def run(cmd: list[str]) -> None:
    r = subprocess.run(cmd, capture_output=True, text=True)
    print("   ", (r.stdout.strip().splitlines() or [""])[-1][:150], r.stderr.strip()[-300:] if r.returncode else "")
    if r.returncode:
        raise SystemExit(f"failed: {' '.join(cmd[:4])}")


def main() -> None:
    board = json.loads((P / "prototype" / "candidates" / "board.json").read_text())
    have = registered()
    DL.mkdir(parents=True, exist_ok=True)
    for aid, (shot, pick, scene) in PICKS.items():
        if aid in have:
            continue
        ref = pick if isinstance(pick, str) else board[shot - 1]["picks"][pick]["id"]
        print(aid, ref)
        if ref.startswith("pexels:"):
            run([PIPE, "stock", "add", str(P), ref, "--id", aid, "--scene", scene])
        elif ref.startswith(("met:", "aic:")):
            run([PIPE, "archive", "add", str(P), ref.replace(":photo:", ":"), "--id", aid, "--scene", scene])
        else:
            info = commons_info(ref)
            ext = ".png" if info["url"].lower().endswith(".png") else ".jpg"
            dest = DL / f"{aid}{ext}"
            dest.write_bytes(urlopen(urllib.request.Request(info["url"], headers=UA), timeout=120).read())
            free = re.search(r"public domain|cc0|pd", info["license"], re.I)
            attribution = f"{info['artist'] or 'Unknown'}, {info['license']}, via Wikimedia Commons"
            cmd = [PIPE, "assets", "add", str(P), str(dest), "--id", aid, "--type", "image", "--method", "downloaded",
                   "--source-url", info["page"], "--provider", "Wikimedia Commons", "--creator", info["artist"] or "Unknown",
                   "--license", info["license"], "--commercial-use", "allowed", "--scene", scene,
                   "--evidence", f"Wikimedia Commons file page licence: {info['license']}"]
            if info["license_url"]:
                cmd += ["--license-url", info["license_url"]]
            cmd += (["--no-attribution"] if free and not info["attribution_required"] else ["--attribution", attribution])
            run(cmd)


if __name__ == "__main__":
    main()
