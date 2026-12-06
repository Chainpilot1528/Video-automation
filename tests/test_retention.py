import json

from reckoning_pipeline.qa.posting import Measurements, judge
from reckoning_pipeline.script.retention import check_retention, sentences, title_keywords
from reckoning_pipeline.visuals.pace import pace_from_timeline

GOOD_SHORT = ("Plato described your feed 2,400 years ago.\n"
              "He imagined prisoners who only ever saw shadows on a wall.\n"
              "But they argued about those shadows as if they were the world.\n"
              "Now think about the last post that made you angry.\n"
              "You saw one clip, cut down to the most dramatic ten seconds.\n"
              "So you judged a stranger from a shadow of their life.\n"
              "Three seconds of video, and a whole opinion.\n"
              "That is the cave, and it fits in your pocket.\n"
              "Comment the last thing your feed got wrong.")


def codes(report):
    return [f.code for f in report.findings]


def test_sentences_keep_mid_line_ellipses():
    assert sentences("And what if… we carry it? Same cave. New shadows.") == [
        "And what if… we carry it?", "Same cave.", "New shadows."]


def test_a_tight_short_passes():
    report = check_retention([("short", GOOD_SHORT)])
    assert report.mode == "short"
    assert report.passed, [str(f) for f in report.findings]


def test_machine_writing_fails():
    text = GOOD_SHORT.replace("That is the cave", "Let that sink in. It's a game-changer, and that is the cave")
    report = check_retention([("short", text)])
    assert {"writing.filler", "writing.machine_word"} <= set(codes(report))
    assert not report.passed


def test_flat_stretch_and_missing_ask_are_flagged():
    flat = " ".join(["The prisoners watch the wall in silence."] * 10)
    report = check_retention([("short", flat)], mode="short")
    assert "retention.flat_stretch" in codes(report)
    assert "ending.no_ask" in codes(report)
    assert "hook.not_specific" in codes(report)


def test_share_and_tag_count_as_asks():
    body = "In 1999, two researchers timed 40 drivers. But the lanes were equal. So why switch? " * 3
    for ask in ("Send this to the friend who always switches lanes.", "Tag the person who presses it five times."):
        report = check_retention([("short", body + ask)], mode="short")
        assert "ending.no_ask" not in codes(report)


def test_full_length_checks_chapters_and_title():
    chapters = [
        ("s01", "Imagine a cave. People sit in it. They watch a wall. Nothing else happens there. Comment below."),
        ("s02", "The wall is grey and the light is dim. The people are quiet and the air is cold. They stay."),
        ("s03", "What happens when someone leaves? The light hurts at first. Subscribe for the next one."),
    ]
    report = check_retention(chapters, mode="long", title="Plato's Allegory, Explained")
    found = codes(report)
    assert "hook.title_late" in found                     # no word of the title is heard early
    assert "chapter.no_hook" in found                     # s02 opens flat
    assert "chapter.no_handoff" in found                  # s02 ends flat
    assert report.middle


def test_title_keywords_drop_filler_and_notes():
    assert title_keywords("What If Social Media Is Plato's Cave? (aant voice)") == {"social", "media", "plato's", "cave"}


def test_pace_from_timeline_finds_long_holds(tmp_path):
    plan = {"total_duration": 40.0, "scenes": [
        {"scene_id": "s01", "start": 0.0, "duration": 40.0, "segments": [
            {"beat_id": "b1", "label": "opening", "start": 0.0, "duration": 4.0, "layers": [{"start": 0.0}, {"start": 2.0}]},
            {"beat_id": "b2", "label": "long hold", "start": 4.0, "duration": 30.0, "layers": [{"start": 0.0}]},
            {"beat_id": "b3", "label": "end", "start": 34.0, "duration": 6.0, "layers": []}]}]}
    path = tmp_path / "timeline.json"
    path.write_text(json.dumps(plan))
    report = pace_from_timeline(path, "short")
    assert report.average_shot > report.limits.shot_seconds
    assert report.holds()[0].label == "long hold"
    assert not report.passed


def measurements(**kw):
    base = dict(width=1080, height=1920, duration=30.0, first_frame_level=80.0, first_motion=6.0, voice_start=0.2,
                tail=0.3, loudness=-14.0, peak=-1.5)
    return Measurements(**{**base, **kw})


def test_posting_ready_and_problems():
    assert judge(measurements()).passed
    check = judge(measurements(first_frame_level=4.0, voice_start=1.4, tail=3.0, loudness=-20.0))
    assert check.mode == "short"
    assert len(check.problems) == 4
    long = judge(measurements(width=3840, height=2160, duration=600.0, tail=15.0))
    assert long.mode == "long" and long.passed
