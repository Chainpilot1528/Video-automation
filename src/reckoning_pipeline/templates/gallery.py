"""The bank's gallery: a preview clip and poster per template, a labelled contact sheet, and a Markdown index."""

from __future__ import annotations

import inspect
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

from ..media.audio import Tools
from ..render.compose import FONT_DIR
from .bank import CATEGORIES, TEMPLATES, names
from .preview import preview_template

TILE_W, TILE_H, COLUMNS = 480, 270, 5


def _signature(name: str) -> str:
    sig = inspect.signature(TEMPLATES[name].build)
    return f"{name}{sig}".replace("'", '"')


def build_gallery(tools: Tools, out: Path, *, render_missing: bool = True, echo: Callable[[str], None] = print) -> tuple[Path, Path]:
    out.mkdir(parents=True, exist_ok=True)
    order = names()
    for name in order:
        if render_missing and not (out / f"{name}.png").is_file():
            try:
                preview_template(name, tools, out)
                echo(f"rendered {name}")
            except Exception as exc:  # keep going; the index marks what's missing
                echo(f"FAILED {name}: {exc}")
    sheet = _contact_sheet(tools, out, order)
    index = _index(out, order)
    return sheet, index


def _contact_sheet(tools: Tools, out: Path, order: list[str]) -> Path:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        font = work / "label.ttf"   # the bundled file name has brackets, which FFmpeg's filter parser rejects
        shutil.copyfile(next(FONT_DIR.glob("CormorantGaramond[[]wght[]].ttf")), font)
        tiles = []
        for i, name in enumerate(order, 1):
            poster = out / f"{name}.png"
            label = work / f"{i:03d}.txt"
            label.write_text(f"{i:02d}  {TEMPLATES[name].title}", encoding="utf-8")
            tile = work / f"{i:03d}.png"
            src = ["-i", str(poster)] if poster.is_file() else ["-f", "lavfi", "-i", f"color=c=0x1a1a1a:s={TILE_W}x{TILE_H}"]
            vf = (f"scale={TILE_W}:{TILE_H},drawbox=y=ih-34:w=iw:h=34:color=black@0.75:t=fill,"
                  f"drawtext=fontfile={font}:textfile={label}:x=12:y=h-28:fontsize=21:fontcolor=0xefe6d0")
            subprocess.run([tools.ffmpeg, "-v", "error", "-y", *src, "-frames:v", "1", "-vf", vf, str(tile)], check=True, capture_output=True)
            tiles.append(tile)
        rows = math.ceil(len(tiles) / COLUMNS)
        sheet = out / "contact-sheet.png"
        subprocess.run([tools.ffmpeg, "-v", "error", "-y", "-framerate", "1", "-i", str(work / "%03d.png"),
                        "-filter_complex", f"tile={COLUMNS}x{rows}:padding=6:color=0x1a1a1a", "-frames:v", "1", str(sheet)],
                       check=True, capture_output=True)
    return sheet


def _index(out: Path, order: list[str]) -> Path:
    lines = ["# Template bank", "",
             "Reusable scene designs in the house look (black canvas, cream line art, red glow on key words).",
             "Build a visual plan with `reckoning_pipeline.templates.Plan` and the functions in `templates/bank.py`.",
             "Preview any of them with `pipeline templates preview <name>`; rebuild this page with `pipeline templates gallery`.", "",
             "![All templates](contact-sheet.png)", ""]
    number = {name: i for i, name in enumerate(order, 1)}
    for cat in CATEGORIES:
        rows = [n for n in order if TEMPLATES[n].category == cat]
        if not rows:
            continue
        lines += [f"## {cat.capitalize()}", ""]
        for name in rows:
            tpl = TEMPLATES[name]
            clip = f"[preview]({name}.mp4)" if (out / f"{name}.mp4").is_file() else "(no preview yet)"
            needs = f" Needs: {', '.join(tpl.assets)}." if tpl.assets else ""
            lines += [f"**{number[name]:02d}. {tpl.title}** (`{name}`) {clip}  ", f"{tpl.summary}{needs}  ",
                      f"`{_signature(name)}`", ""]
    index = out / "README.md"
    index.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return index
