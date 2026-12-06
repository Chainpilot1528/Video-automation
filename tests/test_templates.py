"""The template bank: every example builds valid layers, and Plan times and finishes them correctly."""

import json

import pytest
from typer.testing import CliRunner

from reckoning_pipeline.cli import app
from reckoning_pipeline.schemas.visual import Layer, VisualBeat
from reckoning_pipeline.templates import CATEGORIES, TEMPLATES, Plan, PlanError, names
from reckoning_pipeline.templates.kit import add_glow


@pytest.mark.parametrize("name", sorted(TEMPLATES))
def test_every_example_builds_valid_layers_inside_its_duration(name):
    tpl = TEMPLATES[name]
    assert tpl.category in CATEGORIES and tpl.summary
    layers = add_glow(tpl.example())
    assert layers
    for la in layers:
        Layer.model_validate(la)
        assert la.get("start", 0) < tpl.duration, f"{name}: a layer starts after the example ends"


def test_names_are_grouped_by_category_and_complete():
    order = names()
    assert sorted(order) == sorted(TEMPLATES)
    cats = [TEMPLATES[n].category for n in order]
    assert cats == sorted(cats, key=CATEGORIES.index)


def _project(tmp_path, sentences):
    (tmp_path / "scenes.json").write_text(json.dumps({"scenes": [{"scene_id": "s01", "lead_in_seconds": None}]}))
    (tmp_path / "reports").mkdir()
    (tmp_path / "reports" / "narration.json").write_text(json.dumps({"chunks": [{"scene_id": "s01", "sentences": sentences}]}))
    return tmp_path


def test_plan_finds_phrases_shifts_times_and_adds_the_house_look(tmp_path):
    plan = Plan(_project(tmp_path, [{"text": "Two people start.", "start": 0.0, "end": 1.0},
                                    {"text": "Five years later, one is ahead.", "start": 2.0, "end": 4.0}]))
    t = plan.at("s01", "Five years later")
    assert t == pytest.approx(0.25 + 2.0)
    assert plan.at("s01", "one is ahead") > t
    with pytest.raises(PlanError):
        plan.at("s01", "not said anywhere")
    beat = plan.add("s01", t, "Diverging", TEMPLATES["diverging_paths"].build(t, top=("ahead", t + 1.0)))
    assert beat["layers"][0]["shape"] == "stars"                      # graphic beats get the star field
    assert all(la["start"] >= 0 for la in beat["layers"])
    top = next(la for la in beat["layers"] if la.get("text") == "ahead")
    assert top["start"] == pytest.approx(1.0)                          # beat-relative now
    assert any(la.get("glow") for la in beat["layers"] if la.get("color") == "accent")
    VisualBeat.model_validate(beat)


def test_footage_beats_list_their_clips_and_skip_the_stars(tmp_path):
    plan = Plan(_project(tmp_path, []), narration=False)
    beat = plan.add("s01", 0.0, "Clip", TEMPLATES["footage_caption"].build(0.0, "clip-a", ("A line.", 0.5, "line.")))
    assert beat["asset_ids"] == ["clip-a"] and beat["visual_type"] == "licensed_stock"
    assert not any(la.get("shape") == "stars" for la in beat["layers"])
    VisualBeat.model_validate(beat)
    plan.save()
    assert json.loads((tmp_path / "visuals.json").read_text())["beats"][0]["beat_id"] == "v-s01-b01"


def test_cli_lists_the_bank():
    result = CliRunner().invoke(app, ["templates", "list", "--category", "metaphors"])
    assert result.exit_code == 0
    assert "snowball" in result.output and "dot_grid" not in result.output


def test_dotgrid_and_new_icons_render():
    from reckoning_pipeline.render.compose import ICONS, shape_svg
    from reckoning_pipeline.schemas.timeline import RenderProfile, TimelineLayer
    p = RenderProfile(name="preview", width=960, height=540, fps=30, video_preset="veryfast", crf=23, audio_bitrate="128k",
                      audio_sample_rate=48000, allow_placeholders=True, require_narration=False)
    grid = shape_svg(TimelineLayer(kind="shape", shape="dotgrid", grid=(10, 10), width=0.3, max_height=0.5), p)
    assert grid.count("<circle") == 100
    lit = shape_svg(TimelineLayer(kind="shape", shape="dotgrid", grid=(10, 10), marked=[1, 2, 3], only_marked=True,
                                  width=0.3, max_height=0.5), p)
    assert lit.count("<circle") == 3
    for name in ("head", "check", "cross"):
        assert name in ICONS


@pytest.mark.parametrize("name", sorted(n for n in TEMPLATES if n != "quote_reveal"))
def test_only_the_quote_template_uses_the_quotation_style(name):
    """The italic "quote" style means a ledger quotation; other templates must not borrow it."""
    for la in TEMPLATES[name].example():
        if la["kind"] == "text" and la.get("text_style") == "quote":
            assert la.get("claim_id"), f"{name}: quote-style text without a claim_id"


def test_cave_icons_render():
    from reckoning_pipeline.render.compose import ICONS, shape_svg
    from reckoning_pipeline.schemas.timeline import RenderProfile, TimelineLayer
    p = RenderProfile(name="preview", width=960, height=540, fps=30, video_preset="veryfast", crf=23, audio_bitrate="128k",
                      audio_sample_rate=48000, allow_placeholders=True, require_narration=False)
    for name in ("prisoner", "flame", "phone", "post", "heart", "link"):
        assert name in ICONS
        assert "<path" in shape_svg(TimelineLayer(kind="shape", shape="icon", icon=name, width=0.1, max_height=0.2), p)


@pytest.mark.parametrize("end", [4.0, 7.5, 20.0])
def test_feed_and_shadows_never_start_past_the_beat(end):
    """The scrolling posts and the passing shadows are generated up to ``end``; nothing may start after it."""
    posts = [la for la in TEMPLATES["feed_wall"].build(0.0, end) if la.get("icon") == "post"]
    shadows = [la for la in TEMPLATES["cave_wall"].build(0.0, end) if la.get("shape") == "person"]
    for la in add_glow(posts + shadows):
        Layer.model_validate(la)
        assert la["start"] < end


def test_feed_marks_one_post_red():
    posts = [la for la in TEMPLATES["feed_wall"].build(0.0, 12.0, hot=2) if la.get("icon") == "post"]
    assert {la["color"] for la in posts} == {"ink", "accent"}
    assert min(la["start"] for la in posts if la["color"] == "accent") == pytest.approx(0.6 + 2 * 1.4 + 0.3)   # the third post in


def test_chain_links_name_every_link_and_redden_the_hot_one():
    links = [("ego", 1.0, False), ("belonging", 2.0, False), ("I see clearly", 3.0, True)]
    layers = TEMPLATES["chain_links"].build(0.0, links)
    icons = [la for la in layers if la.get("icon") == "link"]
    assert [la["color"] for la in icons] == ["ink", "ink", "accent"]
    assert sum(1 for la in layers if la.get("shape") == "frame") == len(links) - 1     # one connector between each pair
    assert [la["highlight"] for la in layers if la["kind"] == "text"] == ["", "", "I see clearly"]


def test_firewall_and_silhouettes_render_soft():
    from reckoning_pipeline.render.compose import SILHOUETTES, shape_svg
    from reckoning_pipeline.schemas.timeline import RenderProfile, TimelineLayer
    p = RenderProfile(name="preview", width=960, height=540, fps=30, video_preset="veryfast", crf=23, audio_bitrate="128k",
                      audio_sample_rate=48000, allow_placeholders=True, require_narration=False)
    wall = shape_svg(TimelineLayer(kind="shape", shape="firewall", width=1.0, max_height=1.0, zoom_from=2.0), p)
    assert "feTurbulence" in wall and 'width="1920"' in wall           # rasterised at its largest zoom
    for name in SILHOUETTES:
        svg = shape_svg(TimelineLayer(kind="shape", shape="silhouette", figure=name, color="shadow", width=0.2, max_height=0.3), p)
        assert "feGaussianBlur" in svg and "#1a0d06" in svg
    with pytest.raises(ValueError):
        Layer(kind="shape", shape="silhouette")


def test_reveal_pulls_wall_and_phone_back_together():
    layers = TEMPLATES["shadow_reveal"].build(0.0, 12.0, cut=4.0)
    wall = next(la for la in layers if la.get("shape") == "firewall")
    phone = next(la for la in layers if la.get("figure") == "phone")
    for key in ("zoom_from", "zoom_to", "motion_start", "motion_end", "x", "y"):
        assert wall[key] == phone[key]                                   # one camera move, about the same centre
    assert wall["zoom_from"] > 1 and wall["zoom_to"] == 1 and wall["start"] == 4.0
    feed = [la for la in layers if la.get("icon") == "post"]
    assert feed and all(la["end"] <= 4.0 + 0.4 for la in feed)          # the feed is gone once the wall is up


def test_shadow_chains_drop_one_by_one_and_name_each_until_the_next():
    chains = [("ego", 1.0, False), ("belonging", 2.5, False), ("I see clearly", 4.0, True)]
    layers = TEMPLATES["shadow_chains"].build(0.0, chains, line=("Admit it is incomplete.", 6.0, "incomplete."))
    drops = [la for la in layers if la.get("figure") == "chain"]
    assert [la["start"] for la in drops] == [1.0, 2.5, 4.0]
    assert [la["color"] for la in drops] == ["shadow", "shadow", "accent"]
    assert all(la["drift_y"] > 0 and la["motion_ease"] for la in drops)          # each one settles down onto the figure
    names = {la["text"]: la for la in layers if la["kind"] == "text" and la["text"] in dict((n, 0) for n, _, _ in chains)}
    assert names["ego"]["end"] == 2.5 and names["belonging"]["end"] == 4.0 and names["I see clearly"]["end"] == 6.0
    assert names["I see clearly"]["highlight"] == "I see clearly"


def test_shadow_crowd_bobs_until_the_end():
    crowd = [la for la in TEMPLATES["shadow_crowd"].build(0.0, 9.0) if la.get("figure") == "crowd"]
    assert len(crowd) > 3 and max(la["start"] for la in crowd) < 9.0
    assert {la["drift_y"] < 0 for la in crowd} == {True, False}                    # up and down


# --- The Descent (levels style) ---------------------------------------------------------------

def test_descent_family_is_registered():
    descent = [n for n in names() if TEMPLATES[n].category == "descent"]
    assert descent == ["descent_open", "descent_level", "descent_keyline", "descent_thinker", "descent_double",
                       "descent_burst"]


def test_descent_pictures_fill_the_frame_and_keep_moving():
    for name in ("descent_open", "descent_level", "descent_keyline", "descent_double"):
        pics = [la for la in TEMPLATES[name].example() if la["kind"] in ("image", "video")]
        assert pics, name
        for la in pics:
            assert la["width"] == 1.0 and la["max_height"] == 1.0, name
            assert la["zoom_from"] != la["zoom_to"], f"{name}: a still picture"
            if la["kind"] == "image":
                assert la["fit"] == "cover", name


def test_descent_burst_cuts_hard_and_takes_clips():
    layers = TEMPLATES["descent_burst"].build(0.0, ["a", ("b", "clip"), "c"], every=0.2)
    pics = [la for la in layers if la["kind"] in ("image", "video")]
    assert [la["kind"] for la in pics] == ["image", "video", "image"]
    assert [la["start"] for la in pics] == pytest.approx([0.0, 0.2, 0.4])
    assert all(la["end"] - la["start"] == pytest.approx(0.2) for la in pics[:-1])
    assert all(la["fade_out"] == 0.0 and la["fade_in"] == 0.0 for la in pics)
    assert pics[-1].get("end") is None   # the last picture holds to the end of the beat: no black frame after the run


def test_descent_burst_dims_the_last_picture_under_a_typed_line():
    layers = TEMPLATES["descent_burst"].build(0.0, ["a", "b"], every=0.5, line=("Words.", 1.0, "Words."))
    dims = [la for la in layers if la["kind"] == "shape"]
    assert dims and dims[0]["start"] == pytest.approx(1.0) and layers[-1]["kind"] == "text"


def test_opacity_and_cover_reach_the_render_commands():
    from reckoning_pipeline.render.compose import composition_command, image_prepare_command
    from reckoning_pipeline.schemas.timeline import RenderProfile, TimelineLayer
    profile = RenderProfile(name="preview", width=320, height=180, fps=30, video_preset="ultrafast", crf=30,
                            audio_bitrate="96k", audio_sample_rate=48000, allow_placeholders=True, require_narration=False)
    layer = TimelineLayer(kind="image", asset_id="p", path="p.png", width=1.0, max_height=1.0, fit="cover", opacity=0.45)
    prep = " ".join(image_prepare_command("ffmpeg", "p.png", layer, profile, "o.png"))
    assert "force_original_aspect_ratio=increase" in prep and "crop=320:180" in prep
    graph = composition_command("ffmpeg", [layer], ["o.png"], profile, 3.0, "o.mp4")
    assert "colorchannelmixer=aa=0.450" in graph[graph.index("-filter_complex") + 1]
    plain = TimelineLayer(kind="image", asset_id="p", path="p.png")
    assert "colorchannelmixer" not in " ".join(composition_command("ffmpeg", [plain], ["o.png"], profile, 3.0, "o.mp4"))


def test_descent_level_makes_room_for_a_two_line_title():
    short = TEMPLATES["descent_level"].build(0.0, "p", 1, "Short title", sub="sub")
    long = TEMPLATES["descent_level"].build(0.0, "p", 3, "A world that didn't care if you were happy", sub="sub")
    label_y = lambda layers: next(la["y"] for la in layers if la["kind"] == "text" and la["text"].startswith("LEVEL"))
    assert label_y(long) < label_y(short)


def test_bold_capitals_wrap_inside_their_box():
    from reckoning_pipeline.render.compose import text_svg
    from reckoning_pipeline.schemas.timeline import RenderProfile, TimelineLayer
    profile = RenderProfile(name="preview", width=960, height=540, fps=30, video_preset="ultrafast", crf=30,
                            audio_bitrate="96k", audio_sample_rate=48000, allow_placeholders=True, require_narration=False)
    layer = TimelineLayer(kind="text", text="EACH LEVEL DOWN, THE REASON GETS OLDER… AND STRANGER.", text_style="bold",
                          width=0.7)
    first = text_svg(layer, profile).split("<text")[1]
    assert "GETS" not in first      # 32 capitals don't fit in 70% of the frame: the line breaks before "GETS"
