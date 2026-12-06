"""Find candidate footage/pictures for each shot in prototype/visual-plan.md and build a contact board.

Free sources only: Pexels (API key from the pipeline env), Wikimedia Commons (PD/CC0/CC-BY files),
Internet Archive (Prelinger and other public-domain film). Downloads only small preview thumbnails
into prototype/candidates/ for review; nothing is registered as an asset.

Run: .venv/bin/python projects/the-volunteers-dilemma/tools/candidates.py
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "prototype" / "candidates"
UA = {"User-Agent": "reckoning-pipeline/0.1 (documentary research; contact via repo)"}

sys.path.insert(0, str(ROOT.parents[1] / "src"))
from reckoning_pipeline.providers.stock.pexels import PexelsProvider  # noqa: E402
from reckoning_pipeline.utils.http import urlopen as verified_urlopen  # noqa: E402

# (chapter, line, source, query, kind)  source: pexels | commons | archive
SHOTS = [
    ("00", "Smoke drifting into a room", "pexels", "smoke drifting room dark", "video"),
    ("00", "1960s classroom / students at desks", "commons", "students exam 1960s", "photo"),
    ("00", "Hands writing on a form, close-up", "pexels", "hand writing on paper form close up", "video"),
    ("00", "Montage: shared fridge", "pexels", "opening refrigerator door", "video"),
    ("00", "Montage: group project", "pexels", "students group project table", "video"),
    ("00", "Terminal screen + stopwatch (open loop)", "pexels", "computer terminal code screen", "video"),
    ("00", "Stopwatch", "pexels", "stopwatch close up", "video"),
    ("01", "Plate: archival crowd", "commons", "crowd street 1920s photograph", "photo"),
    ("01", "Clock ticking over the dots", "pexels", "wall clock ticking", "video"),
    ("02", "Plate: street at dusk", "pexels", "suburban street dusk", "video"),
    ("02", "Streetlight flickering off", "pexels", "street lamp flickering night", "video"),
    ("02", "Houses, curtains drawn", "pexels", "houses windows evening curtains", "video"),
    ("02", "The dark street, held", "pexels", "empty street night dark", "video"),
    ("04", "Meerkat sentinel on a mound", "pexels", "meerkat standing guard", "video"),
    ("04", "Meerkats foraging / digging", "pexels", "meerkats digging", "video"),
    ("04", "Hawk engraving (19th c.)", "met", "Audubon hawk", "photo"),
    ("04", "Bacteria colony micrograph", "commons", "bacteria colony micrograph", "photo"),
    ("04", "Meerkat bolting into burrow", "pexels", "meerkat burrow", "video"),
    ("05", "Hands scrolling a phone", "pexels", "hands scrolling smartphone", "video"),
    ("05", "Archival office, desk at night", "commons", "typewriter office 1950s", "photo"),
    ("05", "Desk lamp clicking off", "pexels", "desk lamp turning off", "video"),
    ("05", "Heartbleed logo (CC0)", "commons", "intitle:Heartbleed", "photo"),
    ("05", "Montage: printer / park bench / stairs", "pexels", "office printer paper jam", "video"),
    ("05", "Montage: park bench", "pexels", "empty park bench", "video"),
    ("06", "Plate: volunteer fire brigade", "commons", "volunteer fire department 1900s", "photo"),
    ("06", "Warning sign", "pexels", "danger warning sign fence", "video"),
    ("06", "Team talking", "pexels", "team meeting talking table", "video"),
    ("06", "First-aid class (archival)", "commons", "first aid class", "photo"),
    ("07", "People stepping past litter", "pexels", "people walking past trash on sidewalk", "video"),
    ("08", "One person in a crowd (archival)", "commons", "crowd 1910s street photograph Library of Congress", "photo"),
    ("08", "Empty desk", "pexels", "empty office desk chair", "video"),
    ("TN", "Thumbnail crowd (painting or photo)", "met", "crowd", "photo"),
    # --- more visuals, agreed 2026-12-04 (shots 33-49) ---
    ("01", "Hands texting on a phone (under the chat)", "pexels", "hands texting smartphone close up", "video"),
    ("01", "Restaurant table set for a group, nobody there", "pexels", "empty restaurant table set for dinner", "video"),
    ("02", "Desk calendar pages flipping (DAY 1/4/9)", "pexels", "tear off calendar pages", "video"),
    ("02", "Hand hovers over a phone, puts it down (ONE CALL)", "pexels", "hand putting phone down on table", "video"),
    ("03", "Two strangers passing on a street", "pexels", "pedestrians passing each other sidewalk", "video"),
    ("03", "Hourglass running out (act or wait?)", "pexels", "hourglass sand running", "video"),
    ("03", "People at a bus stop, looking away (WHO)", "pexels", "people waiting at bus stop", "video"),
    ("03", "Overhead crowd crossing a street (dots become people)", "pexels", "aerial top view crowd crossing street", "video"),
    ("05", "Server room, rack lights", "pexels", "server room racks blinking lights", "video"),
    ("06", "A person in a red jacket in a crowd", "pexels", "woman red coat walking crowd street", "video"),
    ("06", "Audience applauding (THANKS / REWARD)", "pexels", "audience applauding clapping", "video"),
    ("07", "Someone slumped on a couch (LAZY.)", "pexels", "man lying on couch bored", "video"),
    ("07", "Ten costs: parent with kids", "pexels", "parent with children busy morning kitchen", "video"),
    ("07", "Ten costs: night-shift worker", "pexels", "night shift worker", "video"),
    ("07", "Ten costs: laptop late at night", "pexels", "working on laptop late at night", "video"),
    ("08", "Empty street at dawn (last line)", "pexels", "empty city street dawn", "video"),
    ("08", "One figure walking out of a crowd", "pexels", "man standing still crowd rushing past", "video"),
]
PER = 3


def get_json(url: str) -> dict:
    with verified_urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.loads(r.read())


def pexels(p: PexelsProvider, q: str, kind: str) -> list[dict]:
    if kind == "video":
        data = p._get("/videos/search", {"query": q, "per_page": 8, "orientation": "landscape"})
        out = []
        for v in data.get("videos", []):
            out.append({"thumb": v.get("image"), "page": v.get("url"), "title": f"{v.get('duration')} s video",
                        "credit": (v.get("user") or {}).get("name", ""), "licence": "Pexels licence", "id": f"pexels:video:{v['id']}"})
        return out
    data = p._get("/v1/search", {"query": q, "per_page": 8, "orientation": "landscape"})
    return [{"thumb": (x.get("src") or {}).get("medium"), "page": x.get("url"), "title": x.get("alt") or "photo",
             "credit": x.get("photographer", ""), "licence": "Pexels licence", "id": f"pexels:photo:{x['id']}"}
            for x in data.get("photos", [])]


OK_LIC = re.compile(r"public domain|pd|cc0|cc by(?!.*nc)", re.I)


def commons(q: str) -> list[dict]:
    params = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"filetype:bitmap {q}",
              "gsrnamespace": 6, "gsrlimit": 15, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 480}
    data = get_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    pages = sorted((data.get("query") or {}).get("pages", {}).values(), key=lambda x: x.get("index", 0))
    out = []
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        if not OK_LIC.search(lic) or "NC" in lic or "ND" in lic:
            continue
        artist = re.sub("<[^>]+>", "", (md.get("Artist") or {}).get("value", ""))[:60]
        out.append({"thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"), "title": pg["title"][5:][:80],
                    "credit": artist, "licence": lic, "id": pg["title"]})
    return out


def museum(src: str, q: str) -> list[dict]:
    from reckoning_pipeline.providers.stock import get_stock_provider
    out = []
    for it in get_stock_provider(src).search(q, "photo", per_page=8):
        f = it.files[-1].url if it.files else None
        if src == "aic" and f:
            f = f.replace("/full/843,/", "/full/600,/")
        out.append({"thumb": f, "page": it.page_url, "title": f"{it.extra.get('title', it.description)[:60]} ({it.extra.get('date', '')})",
                    "credit": it.extra.get("artist", it.creator)[:50], "licence": f"CC0 ({src.upper()})", "id": it.ref})
    return out


def archive(q: str) -> list[dict]:
    params = {"q": f"({q}) AND mediatype:movies AND (collection:prelinger OR licenseurl:*publicdomain*)",
              "fl[]": ["identifier", "title", "year"], "rows": 8, "output": "json"}
    data = get_json("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params, doseq=True))
    return [{"thumb": f"https://archive.org/services/img/{d['identifier']}", "page": f"https://archive.org/details/{d['identifier']}",
             "title": f"{d.get('title', '')[:70]} ({d.get('year', '?')})", "credit": "Internet Archive",
             "licence": "Public domain (Prelinger)", "id": f"archive:{d['identifier']}"} for d in data["response"]["docs"]]


def fetch(url: str, dest: Path) -> bool:
    try:
        with verified_urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            dest.write_bytes(r.read())
        return True
    except Exception as exc:  # noqa: BLE001
        print("  thumb failed", url, exc)
        return False


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = PexelsProvider()
    redo = {int(a) for a in sys.argv[1:]}  # shot numbers to search again; the rest are kept from board.json
    old = json.loads((OUT / "board.json").read_text()) if redo else []
    used: set[str] = {c["id"] for b in old for c in b["picks"]}
    board = []
    for i, (ch, line, src, q, kind) in enumerate(SHOTS, 1):
        if redo and i not in redo:
            board.append(old[i - 1] if i <= len(old) else {"chapter": ch, "line": line, "source": src, "query": q, "picks": []})
            continue
        old_ids = {c["id"] for c in old[i - 1]["picks"]} if redo and i <= len(old) else set()
        used -= old_ids
        for f in OUT.glob(f"{i:02d}-*.jpg"):
            f.unlink()
        try:
            found = (pexels(p, q, kind) if src == "pexels" else commons(q) if src == "commons"
                     else museum(src, q) if src in ("met", "aic") else archive(q))
        except Exception as exc:  # noqa: BLE001
            print(f"{ch} {line}: search failed {exc}")
            found = []
        picks = []
        for c in found:
            if c["id"] in used or not c.get("thumb"):
                continue
            used.add(c["id"])
            name = f"{i:02d}-{len(picks) + 1}.jpg"
            if fetch(c["thumb"], OUT / name):
                c["file"] = f"candidates/{name}"
                picks.append(c)
            if len(picks) == PER:
                break
        print(f"{ch} {line}: {len(picks)}")
        board.append({"chapter": ch, "line": line, "source": src, "query": q, "picks": picks})
    (OUT / "board.json").write_text(json.dumps(board, indent=1))
    write_html(board)
    write_html(board, first=33, name="shots-more.html", lead="The 17 new shots (33-49) only.")


def write_html(board: list[dict], first: int = 1, name: str = "shots.html", lead: str = "") -> None:
    rows = []
    for n, b in enumerate(board, 1):
        if n < first:
            continue
        cards = "".join(
            f'<figure><a href="{html.escape(c["page"])}" target="_blank"><img src="{c["file"]}" loading="lazy"></a>'
            f'<figcaption><b>{chr(64 + k)}</b> {html.escape(c["title"])}<br><span>{html.escape(c["credit"])} · {html.escape(c["licence"])}</span></figcaption></figure>'
            for k, c in enumerate(b["picks"], 1)) or '<p class="none">No good match yet: will search again.</p>'
        rows.append(f'<section><h2><span class="ch">{b["chapter"]}</span> {n:02d} · {html.escape(b["line"])}</h2><div class="row">{cards}</div></section>')
    page = f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Volunteer's Dilemma shots</title>
<style>
:root{{--paper:#F3EEE3;--ink:#1B1B1B;--signal:#D9462B;--mute:#6b665c}}
body{{background:var(--paper);color:var(--ink);font:15px/1.4 Georgia,serif;margin:0;padding:24px 16px;max-width:1200px;margin:auto}}
h1{{font-size:26px;margin:0 0 4px}} p.lead{{color:var(--mute);margin:0 0 24px}}
section{{border-top:1px solid #0002;padding:14px 0}} h2{{font:600 15px/1.3 system-ui,sans-serif;margin:0 0 10px}}
.ch{{background:var(--ink);color:var(--paper);padding:1px 6px;border-radius:3px;margin-right:4px}}
.row{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}}
figure{{margin:0;background:#fff8;border-radius:6px;overflow:hidden}} img{{width:100%;aspect-ratio:16/9;object-fit:cover;display:block}}
figcaption{{font:12px/1.35 system-ui,sans-serif;padding:6px 8px}} figcaption b{{color:var(--signal)}} figcaption span{{color:var(--mute)}}
.none{{color:var(--signal);font:13px system-ui}}
</style>
<h1>Everyone Wants It Done. Nobody Wants to Do It. · candidate shots</h1>
<p class="lead">Real footage and pictures only (our own drawn diagrams and the dots are not shown). Pick A, B or C per shot, or ask for another search. Click a picture for its source page. {lead}</p>
{''.join(rows)}"""
    (ROOT / "prototype" / name).write_text(page)
    print("wrote", ROOT / "prototype" / name)


if __name__ == "__main__":
    main()
