import json

import pytest

from reckoning_pipeline.project import validate_project
from reckoning_pipeline.youtube import INPUT_FILE, OUTPUT_FILE, SeoError, SeoInputs, build_seo
from reckoning_pipeline.youtube.seo import (
    Chapter, brief_link, check_chapters, check_metadata, compose_description, script_section_titles, timestamp,
)

SCENES = [("s01-cold-open", 0.0, 40.0), ("s02-claim-ledger", 40.0, 35.5),
          ("s03-asset-record", 75.5, 70.0), ("s04-review-gates", 145.5, 3600.0)]


def write_timeline(project, scenes=SCENES, profile="master_16x9"):
    plan = {
        "project_id": "demo-project",
        "profile": {"name": profile, "width": 1920, "height": 1080, "fps": 30.0, "video_preset": "slow", "crf": 14,
                    "audio_bitrate": "192k", "audio_sample_rate": 48000, "allow_placeholders": False,
                    "require_narration": True},
        "pipeline_version": "0.1.0", "ffmpeg_version": "test",
        "total_duration": scenes[-1][1] + scenes[-1][2],
        "scenes": [{"scene_id": sid, "order": i, "start": start, "duration": dur, "lead_in": 0.0, "fade_in": 0.0,
                    "fade_out": 0.0, "fingerprint": "0" * 64}
                   for i, (sid, start, dur) in enumerate(scenes, 1)],
        "fingerprint": "0" * 64,
    }
    (project / "reports").mkdir(exist_ok=True)
    (project / f"reports/timeline-{profile}.json").write_text(json.dumps(plan))


def test_timestamp_formats():
    assert timestamp(0) == "0:00"
    assert timestamp(61.9) == "1:01"
    assert timestamp(3725) == "1:02:05"


def test_script_titles_and_brief_link():
    script = "## 01 · The moment it starts (s01-open)\n\ntext\n\n## Not a scene heading\n## 02 · Theory (s02-theory)\n"
    assert script_section_titles(script) == {"s01-open": "The moment it starts", "s02-theory": "Theory"}
    brief = "# Brief\n\nSource: the essay (https://example.substack.com/p/essay).\n"
    assert brief_link(brief) == "https://example.substack.com/p/essay"


def test_chapter_rules():
    ok = [Chapter(0, "a", "s1"), Chapter(20, "b", "s2"), Chapter(40, "c", "s3")]
    assert check_chapters(ok, 60) == []
    short = [Chapter(0, "a", "s1"), Chapter(5, "b", "s2")]
    problems = check_chapters(short, 60)
    assert any("at least 3" in p for p in problems) and any("'a' is 5.0s" in p for p in problems)


def test_metadata_limits():
    inputs = SeoInputs(titles=["x" * 101, "y" * 70], tags=["t" * 300, "u" * 300], hashtags=[f"h{i}" for i in range(16)])
    errors, warnings = check_metadata(inputs, "a <b> description")
    assert any("max 100" in e for e in errors)
    assert any("'<' or '>'" in e for e in errors)
    assert any("tags total" in e for e in errors)
    assert any("16 hashtags" in e for e in errors)
    assert any("cut on phones" in w for w in warnings)


def test_description_order():
    inputs = SeoInputs(hook="Hook.", bullets=["one"], hashtags=["psychology", "#mind"])
    text = compose_description(inputs, [Chapter(0, "Start", "s1"), Chapter(75.5, "Next", "s2")], ["Src (2000). T."])
    assert text.startswith("Hook.\n\nIn this video:\n• one\n\nChapters\n0:00 Start\n1:15 Next")
    assert text.endswith("Sources\n• Src (2000). T.\n\n#psychology #mind")


def test_build_scaffolds_then_uses_inputs(demo):
    write_timeline(demo)
    result = validate_project(demo)
    first = build_seo(result)
    assert first.scaffolded and (demo / INPUT_FILE).exists()
    assert [c.start for c in first.chapters] == [0.0, 40.0, 75.5, 145.5]
    assert "TODO" in (demo / OUTPUT_FILE).read_text()

    data = json.loads((demo / INPUT_FILE).read_text())
    data.update(titles=["A Good Title"], hook="A hook.", tags=["demo"], pinned_comment="Question?",
                chapter_titles={"s01-cold-open": "Cold open"})
    (demo / INPUT_FILE).write_text(json.dumps(data))
    second = build_seo(validate_project(demo))
    assert not second.scaffolded and not second.errors
    out = (demo / OUTPUT_FILE).read_text()
    assert "1. A Good Title" in out and "0:00 Cold open" in out and "2:25 s04-review-gates" in out
    assert "TODO" not in out


def test_build_needs_timeline(demo):
    with pytest.raises(SeoError, match="no reports/timeline-master_16x9.json"):
        build_seo(validate_project(demo))


def test_cli_seo(demo, runner_env):
    runner, app, _ = runner_env
    write_timeline(demo)
    result = runner.invoke(app, ["youtube", "seo", str(demo)])
    assert result.exit_code == 0, result.output
    assert f"Created {INPUT_FILE}" in result.output and "4 chapters" in result.output
