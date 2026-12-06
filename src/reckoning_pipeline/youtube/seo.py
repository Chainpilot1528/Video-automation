"""YouTube upload metadata: titles, description with real chapter times, tags, pinned comment.

Everything that can be measured comes from the project: chapter times from the
compiled timeline, chapter names from the script's section headings, sources
from the research ledger, the essay link from the brief. Everything editorial
(title options, the hook, tags, the pinned comment) lives in ``youtube/seo.json``,
which the first run scaffolds. The result is ``youtube/seo.md``, ready to paste
into YouTube Studio, plus checks against YouTube's own limits.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import Field

from ..project.validate import ValidationResult
from ..schemas.common import Record
from ..schemas.render import RenderReport
from ..schemas.research import Source
from ..schemas.timeline import TimelinePlan
from ..utils.fs import safe_resolve, write_json_atomic, write_text_atomic

INPUT_FILE = "youtube/seo.json"
OUTPUT_FILE = "youtube/seo.md"

# YouTube's limits. Breaking the chapter rules makes YouTube silently drop all chapters.
MAX_TITLE_CHARS = 100
VISIBLE_TITLE_CHARS = 60     # roughly what a phone shows before cutting the title
MAX_DESCRIPTION_CHARS = 5000
MAX_TAG_CHARS = 500          # all tags together, as YouTube counts them
MAX_HASHTAGS = 15            # more than this and YouTube ignores every hashtag
SHOWN_HASHTAGS = 3           # only the first three appear above the title
MIN_CHAPTERS = 3
MIN_CHAPTER_SECONDS = 10.0
DURATION_TOLERANCE = 0.5     # seconds between timeline and rendered file before chapters are suspect

SECTION_RE = re.compile(r"^##\s+(?:\d+\s*·\s*)?(.+?)\s*\(([a-z0-9][a-z0-9_-]*)\)\s*$", re.MULTILINE)
BRIEF_SOURCE_RE = re.compile(r"^Source:.*?(https?://[^\s)]+)", re.MULTILINE)


class SeoError(RuntimeError):
    """SEO metadata cannot be built yet."""


class Link(Record):
    label: str
    url: str


class SeoInputs(Record):
    """The editorial half of the metadata; the creator writes it, the pipeline never invents it."""
    titles: list[str] = Field(default_factory=list)          # first one is the recommendation
    hook: str = ""                                           # first lines of the description; shown in search
    bullets: list[str] = Field(default_factory=list)         # "In this video" list
    chapter_titles: dict[str, str] = Field(default_factory=dict)  # scene_id -> short chapter name
    links: list[Link] = Field(default_factory=list)
    footer: str = ""
    hashtags: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    pinned_comment: str = ""
    category: str = "Education"
    playlist: str = ""


@dataclass
class Chapter:
    start: float
    title: str
    scene_id: str


@dataclass
class SeoResult:
    path: Path
    scaffolded: bool                   # True when seo.json was missing and a template was written
    chapters: list[Chapter]
    description: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def timestamp(seconds: float) -> str:
    s = int(seconds)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def script_section_titles(text: str) -> dict[str, str]:
    """Map scene_id -> heading text for headings like ``## 03 · The experiment (s03-experiment)``."""
    return {scene_id: title for title, scene_id in SECTION_RE.findall(text)}


def brief_link(text: str) -> str | None:
    match = BRIEF_SOURCE_RE.search(text)
    return match.group(1).rstrip(".") if match else None


def format_source(source: Source) -> str:
    if source.citation_text:
        return source.citation_text
    # a ledger may list "et al." as if it were an author; it means "more than two"
    etal = any(a.strip().rstrip(".").lower() in ("et al", "al") for a in source.authors)
    authors = [a.split()[-1] for a in source.authors if a.strip().rstrip(".").lower() not in ("et al", "al") and a.split()]
    many = etal or len(authors) > 2
    names = (f"{authors[0]} et al." if many else " & ".join(authors)) if authors else ""
    year = f" ({source.published_date.year})" if source.published_date else ""
    title = source.title.rstrip(".")
    if not names:
        return f"{title}."
    return f"{names}{year} {title}." if names.endswith(".") and not year else f"{names}{year}. {title}."


def build_chapters(plan: TimelinePlan, titles: dict[str, str]) -> list[Chapter]:
    chapters = []
    for scene in sorted(plan.scenes, key=lambda s: s.start):
        start = 0.0 if not chapters else scene.start
        chapters.append(Chapter(start, titles.get(scene.scene_id, scene.scene_id), scene.scene_id))
    return chapters


def check_chapters(chapters: list[Chapter], total: float) -> list[str]:
    problems = []
    if len(chapters) < MIN_CHAPTERS:
        problems.append(f"only {len(chapters)} chapter(s); YouTube needs at least {MIN_CHAPTERS}")
    ends = [c.start for c in chapters[1:]] + [total]
    for chapter, end in zip(chapters, ends):
        if end - chapter.start < MIN_CHAPTER_SECONDS:
            problems.append(f"chapter {chapter.title!r} is {end - chapter.start:.1f}s; "
                            f"YouTube needs {MIN_CHAPTER_SECONDS:.0f}s or more")
    return problems


def compose_description(inputs: SeoInputs, chapters: list[Chapter], sources: list[str]) -> str:
    parts = [inputs.hook or "TODO: two-sentence hook with the main keyword (fill 'hook' in youtube/seo.json)"]
    if inputs.bullets:
        parts.append("In this video:\n" + "\n".join(f"• {b}" for b in inputs.bullets))
    parts.append("Chapters\n" + "\n".join(f"{timestamp(c.start)} {c.title}" for c in chapters))
    if inputs.links:
        parts.append("\n".join(f"{link.label}: {link.url}" for link in inputs.links))
    if sources:
        parts.append("Sources\n" + "\n".join(f"• {s}" for s in sources))
    if inputs.footer:
        parts.append(inputs.footer)
    if inputs.hashtags:
        parts.append(" ".join(h if h.startswith("#") else f"#{h}" for h in inputs.hashtags))
    return "\n\n".join(parts)


def check_metadata(inputs: SeoInputs, description: str) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    if not inputs.titles:
        warnings.append("no title options; fill 'titles' in youtube/seo.json")
    for title in inputs.titles:
        if len(title) > MAX_TITLE_CHARS:
            errors.append(f"title is {len(title)} characters (YouTube max {MAX_TITLE_CHARS}): {title!r}")
        elif len(title) > VISIBLE_TITLE_CHARS:
            warnings.append(f"title is {len(title)} characters and will be cut on phones: {title!r}")
    if len(description) > MAX_DESCRIPTION_CHARS:
        errors.append(f"description is {len(description)} characters (YouTube max {MAX_DESCRIPTION_CHARS})")
    if "<" in description or ">" in description:
        errors.append("description contains '<' or '>', which YouTube rejects")
    tag_chars = sum(len(t) + (2 if " " in t else 0) for t in inputs.tags) + max(len(inputs.tags) - 1, 0)
    if tag_chars > MAX_TAG_CHARS:
        errors.append(f"tags total {tag_chars} characters (YouTube max {MAX_TAG_CHARS})")
    if not inputs.tags:
        warnings.append("no tags; fill 'tags' in youtube/seo.json")
    if len(inputs.hashtags) > MAX_HASHTAGS:
        errors.append(f"{len(inputs.hashtags)} hashtags; above {MAX_HASHTAGS} YouTube ignores them all")
    elif len(inputs.hashtags) > SHOWN_HASHTAGS:
        warnings.append(f"only the first {SHOWN_HASHTAGS} hashtags show above the title")
    if not inputs.hook:
        warnings.append("no hook; the description's first lines are what search results show")
    if not inputs.pinned_comment:
        warnings.append("no pinned comment; fill 'pinned_comment' in youtube/seo.json")
    return errors, warnings


def latest_render(project_dir: Path, profile: str) -> RenderReport | None:
    reports = sorted((project_dir / "reports").glob(f"render-{profile}-*.json"))
    for path in reversed(reports):
        report = RenderReport.model_validate_json(path.read_text(encoding="utf-8"))
        if report.output is not None and not report.errors:
            return report
    return None


def scaffold_inputs(result: ValidationResult, titles: dict[str, str], link: str | None) -> SeoInputs:
    return SeoInputs(
        titles=[result.manifest.title],
        chapter_titles={s.scene_id: titles.get(s.scene_id, s.purpose)
                        for s in sorted(result.scenes.scenes, key=lambda s: s.order)},
        links=[Link(label="Read the original essay", url=link)] if link else [],
    )


def render_markdown(result: ValidationResult, inputs: SeoInputs, description: str, captions: str | None,
                    duration: float) -> str:
    m = result.manifest
    lines = [f"# YouTube SEO: {m.title}", "",
             f"Generated by `pipeline youtube seo` from the timeline ({timestamp(duration)}) and "
             f"`{INPUT_FILE}`. Edit the JSON and rerun; don't edit this file.", "", "## Title options", ""]
    lines += [f"{i}. {t}" + ("  ← recommended" if i == 1 and len(inputs.titles) > 1 else "")
              for i, t in enumerate(inputs.titles, 1)] or ["TODO: add titles"]
    lines += ["", "Change one thing at a time (title or thumbnail), wait 24 hours, compare CTR.", "",
              "## Description", "", "```", description, "```", "", "## Tags", "", "```",
              ", ".join(inputs.tags) or "TODO: add tags", "```", "", "## Pinned comment", "", "```",
              inputs.pinned_comment or "TODO: add a pinned comment (a question viewers can answer)", "```", "",
              "## Settings", "", f"- Category: {inputs.category}",
              f"- Language: {m.language}; caption language: {m.language}"]
    if captions:
        lines.append(f"- Subtitles: upload `{captions}`; YouTube indexes caption text for search")
    if inputs.playlist:
        lines.append(f"- Playlist: {inputs.playlist}")
    return "\n".join(lines) + "\n"


def build_seo(result: ValidationResult, *, profile: str = "master_16x9") -> SeoResult:
    project_dir = result.project_dir
    timeline_path = safe_resolve(project_dir, f"reports/timeline-{profile}.json")
    if not timeline_path.exists():
        raise SeoError(f"no reports/timeline-{profile}.json; run 'pipeline render {profile}' first")
    plan = TimelinePlan.model_validate_json(timeline_path.read_text(encoding="utf-8"))

    script_path = safe_resolve(project_dir, result.manifest.paths.script)
    brief_path = safe_resolve(project_dir, result.manifest.paths.brief)
    titles = script_section_titles(script_path.read_text(encoding="utf-8")) if script_path.exists() else {}
    link = brief_link(brief_path.read_text(encoding="utf-8")) if brief_path.exists() else None

    input_path = safe_resolve(project_dir, INPUT_FILE)
    scaffolded = not input_path.exists()
    if scaffolded:
        inputs = scaffold_inputs(result, titles, link)
        input_path.parent.mkdir(parents=True, exist_ok=True)
        write_json_atomic(input_path, inputs.model_dump(mode="json"))
    else:
        inputs = SeoInputs.model_validate_json(input_path.read_text(encoding="utf-8"))

    chapters = build_chapters(plan, {**titles, **inputs.chapter_titles})
    linked = {link.url for link in inputs.links}
    sources = [format_source(s) for s in (result.ledger.sources if result.ledger else []) if s.url not in linked]
    description = compose_description(inputs, chapters, sources)

    errors, warnings = check_metadata(inputs, description)
    warnings += check_chapters(chapters, plan.total_duration)
    render = latest_render(project_dir, profile)
    captions = None
    if render is None:
        warnings.append(f"no finished {profile} render found; chapter times come from the timeline only")
    else:
        if abs(render.output.duration_seconds - plan.total_duration) > DURATION_TOLERANCE:
            warnings.append(f"latest render is {render.output.duration_seconds:.1f}s but the timeline is "
                            f"{plan.total_duration:.1f}s; re-render or recompile so chapters match the upload")
        srt = Path(render.output.path).with_suffix(".srt")
        if srt.exists():
            captions = str(srt.relative_to(project_dir.resolve())) if srt.is_relative_to(project_dir.resolve()) \
                else str(srt)

    out = safe_resolve(project_dir, OUTPUT_FILE)
    if not errors:
        write_text_atomic(out, render_markdown(result, inputs, description, captions, plan.total_duration))
    return SeoResult(out, scaffolded, chapters, description, errors, warnings)
