"""Visual plan (``visuals.json``) and graphic specs.

Every narration beat gets a visual chosen down a decision hierarchy:
primary evidence, then original explanatory graphics, then licensed
stock/archive, then generated illustration, then restrained typography.
It is a hierarchy, not a quota: the plan records the choice and the report
questions choices that skip better options for precise claims.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from .common import SCHEMA_VERSION, Identifier, NonEmptyStr, Record, no_duplicates


class VisualType(StrEnum):
    PRIMARY_EVIDENCE = "primary_evidence"      # documents, original data, artifacts, real footage
    ORIGINAL_GRAPHIC = "original_graphic"      # our diagrams, charts, timelines, maps, screens
    LICENSED_STOCK = "licensed_stock"          # licensed stock/archive for context and atmosphere
    GENERATED = "generated"                    # conceptual illustration or otherwise unavailable shots
    TYPOGRAPHY = "typography"                  # restrained on-screen text


HIERARCHY_RANK = {t: i for i, t in enumerate(VisualType, 1)}


class GraphicKind(StrEnum):
    TITLE = "title"
    DIAGRAM = "diagram"
    CHART = "chart"
    TIMELINE = "timeline"
    MAP = "map"                  # a geographic map (data: cite sources)
    SCREEN = "screen"
    CHAPTER_MAP = "chapter_map"  # the episode's chapter map (structure, not data)


DATA_KINDS = frozenset({GraphicKind.CHART, GraphicKind.TIMELINE, GraphicKind.MAP})


class Motion(StrEnum):
    NONE = "none"
    SLOW_PUSH = "slow_push"
    PAN = "pan"
    REVEAL = "reveal"
    HIGHLIGHT = "highlight"
    BUILD = "build"


class BeatReview(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    CHANGES_REQUESTED = "changes_requested"


class Layer(Record):
    """One element of a composition: an image, a block of text or a simple shape on a dark canvas.

    Positions and sizes are fractions of the frame, so a layout works at any resolution.
    Times are seconds from the start of the beat. Motion is a drift and zoom over the layer's
    own lifetime, or over ``motion_start``-``motion_end`` (eased if ``motion_ease``) to make
    an element slide into place at a given moment.
    """

    kind: Literal["image", "text", "shape", "video"]
    asset_id: Identifier | None = None          # image and video layers (video: footage that plays inside the box)
    text: str = ""                              # text layers
    text_style: Literal["quote", "label", "caption", "heading", "statement", "title", "chapter", "bold"] = "label"
    # quote: italic, from a ledger quotation · label: spaced capitals · caption: small, dim
    # heading: large upright figures and titles · statement: a spoken key line, upright, mid-size
    # title: a chapter title card, large spaced capitals with a warm glow · chapter: a level name on the map
    # bold: a punchy sans-serif line, for text over footage
    align: Literal["center", "left"] = "center"    # text: centred in its box, or set from its left edge
    highlight: str = ""                         # part of ``text`` drawn in the accent colour
    reveal: Literal["fade", "words", "draw"] = "fade"   # words: phrase by phrase as read · draw: lines draw on
    shape: Literal["circle", "ring", "line", "arrow", "person", "glow", "stars", "shade",
                   "curve", "bars", "crowd", "icon", "block", "frame", "scrim", "dotgrid",
                   "firewall", "silhouette", "scribble", "grain", "shadowbox", "marker", "pen", "ledger",
                   "sheet", "oval"] | None = None   # shape layers
    # scribble: a hand-drawn loop around something · grain: a faint paper texture over the whole box ·
    # shadowbox: the soft shadow under a print · marker: a highlighter stroke under a line of text (editorial theme) ·
    # pen: the Reckoning Mark, a marker-pen stroke (see ``mark``) · ledger: the Ledger Rule, a thin rule with ticks (signal)
    # sheet: a see-through sheet of vellum with a gold edge (``peel`` folds its corner) · oval: a ring of a diagram (vellum)
    color: Literal["ink", "dim", "accent", "stone", "shadow", "gold", "cobalt", "yellow", "paper", "mist",
                   "ochre", "rose", "sky", "night"] = "ink"
    # shape colour (stone: a muted grey-brown fill · shadow: near-black, for silhouettes on the firelit wall)
    # cobalt / yellow / paper / mist: the editorial palette's science blue, label yellow, card white and pale divider
    # ochre / rose / gold / sky: The Vellum's four layers of the self (physical, astral, mental, causal) · night: indigo
    flip: bool = False                          # arrows point left (and draw from the right); figures face left
    enter: Literal["auto", "none", "rise", "settle", "slide_left", "slide_right"] = "auto"
    # how the layer arrives · auto: text rises into place, shapes settle, images keep a slow eased push
    claim_id: Identifier | None = None          # quotes: the ledger quotation claim this text reproduces
    x: float = Field(default=0.5, ge=-2, le=3)  # centre of the layer, across the frame (may start off-frame)
    y: float = Field(default=0.5, ge=-2, le=3)  # centre of the layer, down the frame
    width: float = Field(default=0.4, gt=0, le=1.5)    # fraction of frame width
    max_height: float = Field(default=0.8, gt=0, le=1.5)  # images are fitted inside width x max_height
    start: float = Field(default=0.0, ge=0)
    end: float | None = Field(default=None, gt=0)  # None = until the beat ends
    fade_in: float = Field(default=1.2, ge=0, le=10)
    fade_out: float = Field(default=1.2, ge=0, le=10)
    drift_x: float = Field(default=0.0, ge=-2, le=2)  # total travel, fraction of frame width
    drift_y: float = Field(default=0.0, ge=-2, le=2)
    zoom_from: float = Field(default=1.0, ge=0.25, le=4.0)
    zoom_to: float = Field(default=1.0, ge=0.25, le=4.0)
    pulse: float = Field(default=0.0, ge=0, le=20)   # seconds per slow brighten-and-dim cycle (0 = steady)
    seed: int = 0                               # stars: which star pattern; pulse: phase
    points: list[tuple[float, float]] = Field(default_factory=list)  # curve: (x, y) in 0-1 of the box, y up
    values: list[float] = Field(default_factory=list)   # bars: heights, scaled so the largest fills the box
    grid: tuple[int, int] | None = None         # crowd: (columns, rows) of small figures
    marked: list[int] = Field(default_factory=list)     # bars/crowd/dotgrid: indices drawn in the accent / filled
    icon: Literal["bars", "door", "clock", "loop", "dots", "die", "network", "worker", "plant", "umbrella", "gauge",
                  "landscape", "target", "trend", "megaphone", "key", "compass", "bulb", "scale", "seal",
                  "bomber", "pan", "boulder", "pusher", "flag", "dial", "needle", "gate", "doorclosed",
                  "head", "check", "cross", "prisoner", "flame", "phone", "post", "heart", "link"] | None = None
    figure: Literal["figure", "figure_phone", "crowd", "heart", "phone", "prisoners", "chain", "head", "family"] | None = None
    # silhouette: which soft shadow shape to cast on the firelit wall
    rotate_from: float = Field(default=0.0, ge=-3600, le=3600)   # degrees, clockwise; turns over the motion window
    rotate_to: float = Field(default=0.0, ge=-3600, le=3600)
    glow: bool = False                          # a soft halo (accent text highlights, accent shapes)
    dashed: bool = False                        # ring: a dashed outline
    only_marked: bool = False                   # crowd/dotgrid: draw only the marked items (the rest are left out)
    edge: Literal["none", "feather", "oval", "circle", "rounded"] = "none"   # rounded: 24 px corners at 1080p (a window)
    mark: Literal["underline", "double", "circle", "strike", "tick", "bracket"] = "underline"   # pen: which stroke
    look: Literal["none", "grade", "signal", "halftone", "duotone", "night", "goldline"] = "none"
    # images/footage: the base grade, the Signal Pass (B&W, reds kept), or The Vellum's duotone (stills), night (footage)
    # and goldline (a black-on-white drawing as gold lines on indigo)
    peel: float = Field(default=0.0, ge=0, le=0.5)   # sheet: the folded-back corner, fraction of the shorter side
    on_dark: bool = False   # light Vellum: draw this layer in the dark palette (a beat that drops to indigo)
    feather: float = Field(default=0.09, gt=0, le=0.5)  # feathered/oval edge width, fraction of the shorter side
    ring: bool = False                          # oval/circle: a thin brass ring around the portrait (a medallion)
    crop: tuple[float, float, float, float] | None = None  # (left, top, right, bottom) fractions of the source
    motion_start: float | None = Field(default=None, ge=0)   # drift/zoom window (default: the layer's lifetime)
    motion_end: float | None = Field(default=None, gt=0)
    motion_ease: bool = False                   # ease in and out (smoothstep) instead of linear
    opacity: float = Field(default=1.0, gt=0, le=1)   # see-through layers: double exposures, light leaks
    fit: Literal["contain", "cover"] = "contain"
    border: bool = False                        # images/footage: a white print border (a photo on the desk)
    text_scale: float = Field(default=1.0, ge=0.3, le=3.0)   # text: size relative to its style (stamps, wordmark)
    card: bool = False                          # text: set on a paper strip, so it reads over footage  # images: fit inside the box, or fill it and crop the overflow

    @model_validator(mode="after")
    def _rules(self) -> "Layer":
        if self.kind in ("image", "video") and not self.asset_id:
            raise ValueError(f"{self.kind} layers need an asset_id")
        if self.kind == "text":
            if not self.text.strip():
                raise ValueError("text layers need text")
            if self.asset_id:
                raise ValueError("text layers take no asset_id")
            if self.highlight and self.highlight not in self.text:
                raise ValueError("highlight must be part of the layer's text")
        elif self.claim_id:
            raise ValueError("claim_id is for text layers")
        if self.kind == "shape":
            if self.shape is None:
                raise ValueError("shape layers need a shape")
            if self.asset_id or self.text:
                raise ValueError("shape layers take no asset_id or text")
        elif self.shape is not None:
            raise ValueError("shape is only for shape layers")
        if self.reveal == "words" and self.kind != "text":
            raise ValueError("reveal 'words' is for text layers")
        if self.reveal == "draw" and self.shape not in ("line", "arrow", "curve", "bars", "icon", "block", "frame", "scribble", "marker",
                                                        "pen", "ledger"):
            raise ValueError("reveal 'draw' is for line, arrow, curve, bars, icon, block and frame shapes")
        if self.shape == "icon" and self.icon is None:
            raise ValueError("icon shapes need an icon name")
        if self.shape == "silhouette" and self.figure is None:
            raise ValueError("silhouette shapes need a figure name")
        if self.shape == "curve" and len(self.points) < 2:
            raise ValueError("curve shapes need at least two points")
        if self.shape == "bars" and not self.values:
            raise ValueError("bars shapes need values")
        if self.shape == "bars" and any(v < 0 for v in self.values):
            raise ValueError("bars start at zero; negative values need a different chart")
        if self.shape in ("crowd", "dotgrid") and self.grid is None:
            raise ValueError(f"{self.shape} shapes need a grid (columns, rows)")
        if self.motion_start is not None and self.motion_end is not None and self.motion_end <= self.motion_start:
            raise ValueError("motion_end must be after motion_start")
        if self.ring and (self.kind != "image" or self.edge not in ("oval", "circle")):
            raise ValueError("ring is for image layers with an oval or circle edge")
        if self.end is not None and self.end <= self.start:
            raise ValueError("a layer must end after it starts")
        if self.crop is not None:
            left, top, right, bottom = self.crop
            if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
                raise ValueError("crop is (left, top, right, bottom) as fractions with left < right and top < bottom")
            if self.kind != "image":
                raise ValueError("only image layers can be cropped")
        return self


class MapMarker(Record):
    """A portrait medallion placed on a level of the chapter map."""

    level: int = Field(ge=1, le=8)
    asset_id: Identifier
    slot: int | None = Field(default=None, ge=1, le=3)   # 1 = rightmost place on the step; None = next free
    name: str = ""                                       # small-caps name under the medallion
    crop: tuple[float, float, float, float] | None = None  # like an image layer's crop (e.g. just the head)


class ChapterMapView(Record):
    """Show the chapter map: rest on ``from_level``, ease down to ``level``, and place the medallions.

    Going down, the new level's medallions fade in once the camera arrives; the others (and all of
    them when the camera climbs back up, as a recap) are there from the start.
    """

    asset_id: Identifier                        # a chapter_map graphic (pipeline graphics render)
    level: int = Field(ge=1, le=8)
    from_level: int | None = Field(default=None, ge=1, le=8)   # None = the level above (or none on level 1)
    pan_start: float = Field(default=0.8, ge=0)   # seconds from the beat start
    pan_seconds: float = Field(default=3.5, gt=0, le=20)
    markers: list[MapMarker] = Field(default_factory=list)

    @model_validator(mode="after")
    def _rules(self) -> "ChapterMapView":
        per_level: dict[int, list[int | None]] = {}
        for m in self.markers:
            per_level.setdefault(m.level, []).append(m.slot)
        for level, slots in per_level.items():
            if len(slots) > 3:
                raise ValueError(f"level {level} has more than 3 medallions")
            fixed = [s for s in slots if s is not None]
            if len(fixed) != len(set(fixed)):
                raise ValueError(f"two medallions share a slot on level {level}")
        return self

    def start_level(self) -> int:
        return self.from_level if self.from_level is not None else max(self.level - 1, 1)

    def image_ids(self) -> list[str]:
        return [self.asset_id, *(m.asset_id for m in self.markers)]


class GenerationRequest(Record):
    """A request for a generated visual, linked to its beat and scene."""

    prompt: NonEmptyStr
    negative_prompt: str = ""
    provider: str = ""            # empty until a provider is chosen and approved
    settings: dict[str, Any] = Field(default_factory=dict)
    status: Literal["requested", "generated", "rejected"] = "requested"


class VisualBeat(Record):
    beat_id: Identifier
    scene_id: Identifier
    order: int = Field(ge=1)                     # position within the scene
    takeaway: NonEmptyStr                        # what the viewer should understand from this visual
    visual_question: str = ""                    # the question this visual answers
    visual_type: VisualType
    graphic_kind: GraphicKind | None = None      # for original graphics
    asset_ids: list[Identifier] = Field(default_factory=list)   # empty = unresolved
    source_ids: list[Identifier] = Field(default_factory=list)
    claim_ids: list[Identifier] = Field(default_factory=list)
    requirements: str = ""                       # what is needed while unresolved
    on_screen_text: list[str] = Field(default_factory=list)
    motion: Motion = Motion.NONE
    motion_purpose: str = ""                     # clarify, reveal evidence, guide attention, or pacing
    offset_seconds: float | None = Field(default=None, ge=0)    # from scene start
    duration_seconds: float | None = Field(default=None, gt=0)
    is_reconstruction: bool = False              # depicts a real event without being genuine footage
    label: str = ""                              # on-screen label, e.g. "Reconstruction" / "AI illustration"
    layers: list[Layer] = Field(default_factory=list)   # a composition on a dark canvas instead of one picture
    chapter_map: ChapterMapView | None = None   # the chapter map, under any layers
    generation: GenerationRequest | None = None
    review_status: BeatReview = BeatReview.PENDING
    notes: str = ""

    @field_validator("asset_ids", "source_ids", "claim_ids")
    @classmethod
    def _unique(cls, value: list, info) -> list:
        return no_duplicates(value, info.field_name)

    @model_validator(mode="after")
    def _rules(self) -> "VisualBeat":
        t = self.visual_type
        if t is VisualType.ORIGINAL_GRAPHIC and self.graphic_kind is None:
            raise ValueError("original graphics must set graphic_kind")
        if t is not VisualType.ORIGINAL_GRAPHIC and self.graphic_kind is not None:
            raise ValueError("graphic_kind is only for original_graphic beats")
        if t is VisualType.PRIMARY_EVIDENCE and not (self.source_ids or self.claim_ids):
            raise ValueError("primary evidence must reference the source_ids or claim_ids it shows")
        if self.graphic_kind in DATA_KINDS and not self.source_ids:
            raise ValueError(f"a {self.graphic_kind} shows data, so it must cite source_ids (never invent data)")
        if t is VisualType.GENERATED:
            if self.generation is None and not self.asset_ids:
                raise ValueError("generated visuals need a generation request or a generated asset")
            if not self.label.strip():
                raise ValueError("generated visuals must carry an on-screen label, e.g. 'AI illustration'")
        if self.generation is not None and t is not VisualType.GENERATED:
            raise ValueError("generation requests are only for generated beats")
        if self.is_reconstruction and not self.label.strip():
            raise ValueError("reconstructions must be labelled on screen (label), never passed off as genuine")
        if self.motion is not Motion.NONE and not self.motion_purpose.strip():
            raise ValueError("motion needs a motion_purpose: clarify, reveal evidence, guide attention, or pacing")
        if not self.asset_ids and not self.requirements.strip() and not self.is_composition:
            raise ValueError("unresolved beats (no asset_ids) must state their requirements")
        if self.is_composition:
            images = list(dict.fromkeys([*(self.chapter_map.image_ids() if self.chapter_map else []),
                                         *(layer.asset_id for layer in self.layers if layer.kind in ("image", "video"))]))
            if sorted(images) != sorted(self.asset_ids):
                raise ValueError("a composition's asset_ids must list exactly the assets its image layers "
                                 "(and chapter map) use")
            if self.motion is not Motion.NONE:
                raise ValueError("compositions move per layer (drift, zoom); leave the beat's motion as none")
        return self


    @property
    def is_composition(self) -> bool:
        return bool(self.layers or self.chapter_map)


class VisualPlan(Record):
    schema_version: Literal["1.0"] = SCHEMA_VERSION
    beats: list[VisualBeat] = Field(default_factory=list)


# --- deterministic graphic specs ---------------------------------------------

class BarDatum(Record):
    label: NonEmptyStr
    value: float = Field(ge=0)  # bars start at zero; negative values need a different chart


class TimelineEvent(Record):
    when: NonEmptyStr       # as displayed, e.g. "1998" or "Mar 2007"
    text: NonEmptyStr


class MapLevel(Record):
    title: NonEmptyStr          # e.g. "The Garden"
    subtitle: str = ""          # e.g. "Epicurus · Athens, c. 300 BC"


class GraphicSpec(Record):
    """Input for ``pipeline graphics render``. Data must cite ledger sources."""

    schema_version: Literal["1.0"] = SCHEMA_VERSION
    asset_id: Identifier
    kind: Literal["title", "bar_chart", "timeline", "chapter_map"]
    title: NonEmptyStr
    subtitle: str = ""
    source_ids: list[Identifier] = Field(default_factory=list)
    data_locator: str = ""            # where in the source the numbers come from (table, page)
    units: str = ""
    bars: list[BarDatum] = Field(default_factory=list)
    events: list[TimelineEvent] = Field(default_factory=list)
    levels: list[MapLevel] = Field(default_factory=list)   # chapter_map: one per chapter, top to bottom
    style: Literal["steps", "core"] = "steps"   # chapter_map: stone steps, or a planet cut open to its core
    variant: Literal["map", "overview"] = "map"   # core only: the descent map, or the whole planet in one frame
    labels: Literal["carved", "frame"] = "carved"  # core only: names carved into the bands, or large corner labels
    intended_scene_ids: list[Identifier] = Field(default_factory=list)

    @model_validator(mode="after")
    def _rules(self) -> "GraphicSpec":
        if self.kind in ("bar_chart", "timeline") and not self.source_ids:
            raise ValueError(f"a {self.kind} must cite source_ids")
        if self.kind == "bar_chart":
            if not 1 <= len(self.bars) <= 8:
                raise ValueError("a bar chart needs 1-8 bars (more is unreadable on a phone)")
            if not self.data_locator:
                raise ValueError("bar charts must record data_locator (table/page the numbers come from)")
        if self.kind == "timeline" and not 2 <= len(self.events) <= 6:
            raise ValueError("a timeline needs 2-6 events")
        if self.kind == "title" and (self.bars or self.events):
            raise ValueError("title cards take no data")
        if self.kind == "chapter_map":
            if not 2 <= len(self.levels) <= 8:
                raise ValueError("a chapter map needs 2-8 levels")
            if self.bars or self.events:
                raise ValueError("a chapter map takes levels, not bars or events")
        elif self.levels or self.style != "steps":
            raise ValueError("levels and style are only for chapter maps")
        if self.variant == "overview" and self.style != "core":
            raise ValueError("the overview variant is for the core style")
        return self
