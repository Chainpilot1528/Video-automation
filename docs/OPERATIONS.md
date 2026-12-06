# Operations

The production workflow, phase by phase. Commands assume the repo root and `.venv`.

## Narration (Phase 5)

Narration is built **per scene**, and every duration is **measured from the audio**. Planned durations are estimates only and are never used for timing.

### Route 1: human narration (preferred)

Record each scene separately, then import it. The file is copied in, checksummed and kept read-only:

```bash
.venv/bin/pipeline narration import projects/my-film s01-cold-open ~/Recordings/s01.wav --creator "Your Name"
```

Re-record a scene by importing `--take 2`, `--take 3` and so on. The highest take is used, and earlier takes stay on disk.

### Route 2: TTS (optional)

```bash
.venv/bin/pipeline narration voices --locale en_IN
```

```bash
.venv/bin/pipeline narration build projects/my-film --provider macos-say --voice Rishi
```

- `macos-say` is free and offline, but Apple licenses its voices for **personal, non-commercial use only**. Its output is registered as `commercial_use: not_allowed` and `blocked`, so it's useful for timing previews but can never be approved for publication.
- A scene with an imported take always uses the take, even when `--provider` is given.
- **`voicebox`** is a local, offline [Voicebox](https://github.com/jamiepine/voicebox) app (setup in `docs/INSTALL.md`). Voices are Voicebox profiles, or `kokoro:<voice_id>` for a Kokoro preset (`pipeline narration voices --provider voicebox`). Rights are decided per voice:
  - **Kokoro preset voices** are cleared: the model is Apache-2.0. Their narration is registered `commercial_use: allowed`, `pending_review`, and still needs `pipeline assets review`.
  - **Cloned voices** are blocked until the voice owner's written consent is recorded in `rights_evidence` and the asset is reviewed. Only clone your own voice, or a voice whose owner has agreed in writing.
  - **Designed voices and other engines** (Chatterbox, Qwen, LuxTTS, TADA) are blocked until their model licence has been reviewed and added to `REVIEWED_ENGINES`.
  - Non-local Voicebox URLs are refused unless `PIPELINE_ALLOW_NETWORK=true` is approved.
- Other providers, such as hosted TTS services, plug in through `providers/tts/base.py` after a licence and cost review (Phase 9).

### Build

```bash
.venv/bin/pipeline narration build projects/my-film --dry-run
```

```bash
.venv/bin/pipeline narration build projects/my-film
```

For each scene, the build:
1. Converts the audio to 48 kHz (or the project rate) mono 16-bit WAV, with 10 ms edge fades to prevent clicks at joins. Loudness is measured, not changed.
2. Writes `narration/<scene>/<fingerprint>.wav`. The name is a fingerprint of the text (after pronunciation overrides), take checksum, provider, voice, provider version, rate and audio settings. Unchanged scenes are reused, and no file is ever overwritten.
3. Measures duration (ffprobe), loudness (EBU R128 integrated LUFS and true peak) and leading, trailing and internal silence.
4. Updates the scene's `narration_asset_id` and `actual_narration_duration_seconds`. If the audio changed, it resets `caption_status` and `final_duration_seconds`.
5. Registers or updates asset `narr-<scene>`. Imported narration inherits the take's rights. Every narration asset still needs `pipeline assets review` before publication.
6. Writes `reports/narration.json`.

It warns about near-empty or silent audio, true peak above -1 dBTP, leading silence over 1 s, trailing silence over 1.5 s, pauses over 2 s, speaking rates outside 90–210 words/min (often a sign the audio doesn't match the text), large gaps between measured and planned duration, and loudness differing by more than 3 LU between scenes.

### Voice styles and presets

- `--style documentary` processes the voice like a documentary narration: rumble cut, warmth, de-mud, presence lift, gentle de-essing, 3:1 compression, a barely-there room, and a limiter at about -1.5 dBFS (auto-level off). It applies to TTS and to your own recordings, and it's part of the cache key, so editing a style rebuilds only what used it.
- `--style annt` is the documentary chain plus a **tone-matching EQ** measured against the ANNT reference (fuller low-mids, less 1.6–2.5 kHz "honk", more presence above 4 kHz). The average band gap dropped from 5.4 dB to 2.5 dB.
- `--preset reckoner` (the channel's house narrator, named 2026-10-20; `--preset annt` is an alias and sounds identical) is shorthand for `--provider voicebox --voice kokoro:am_liam --speed 0.87 --style annt`. It's tuned to the **style** of the ANNT reference (`references/ANNT/`): male, about 133 Hz median pitch, about 165 words/min, about -20.5 LUFS. It is **not** a clone of that narrator, and the pipeline won't clone a voice without the owner's consent. Explicit options override the preset's values.

```bash
.venv/bin/pipeline narration build projects/my-film --preset reckoner
```

- `--humanize` reads TTS **sentence by sentence**, so each sentence gets its own intonation. Joined with a single request per scene, TTS tends to flatten into a monotone. The pieces are rejoined with:
  - natural pauses: 0.33–0.62 s between sentences, a little more after a question, about 1 s at a blank-line paragraph break
  - a slight tempo drift between sentences
  - very quiet room tone, so pauses don't fall to digital silence

  It's deterministic and part of the cache key. On Kokoro it widened the measured intonation range from 6 to 10 semitones.
- `--instruct "..."` passes a delivery instruction to engines that take one (Qwen3-TTS CustomVoice).
- **`--preset sage`**: calm, deep philosophy-documentary narration. It's shorthand for `--provider voicebox --voice qwen_custom_voice:Ryan --style sage --humanize --instruct "<calm, reflective narrator>"`.
  - Matched to the **style** of a reference narrator (`references/sage/README.md`): about 120 Hz pitch, about 11 semitones of intonation, a warm close-mic tone.
  - It uses Qwen3-TTS CustomVoice 0.6B's built-in voice "Ryan" (Apache-2.0); it is not a clone.
  - Needs the Qwen CustomVoice 0.6B model in Voicebox (2.5 GB).
  - About **10× slower than real time** on this Mac, so a 4-minute film takes about 40 minutes. Scenes are cached, so only changed scenes rebuild.

```bash
.venv/bin/pipeline narration build projects/my-film --preset sage
```

- **`--preset observer`**: curious, composed documentary narration with intellectual warmth.
  - It's blend A ("The Intellectual Observer") from the 2026-10-26 voice audition, chosen by ear over Reckoner and two other blends.
  - It's shorthand for `--provider voicebox --voice qwen_custom_voice:Ryan --style observer --humanize --instruct "<curious, composed narrator>"`.
  - The `observer` style is about half of sage's warmth (mid-low, not forced deep).
  - The instruction describes qualities only and never names a real narrator.
  - Same speed as sage: about 10× slower than real time on this Mac.

```bash
.venv/bin/pipeline narration build projects/my-film --preset observer
```

- If Voicebox answers `500` or "Broken pipe" for Qwen, its background server may be orphaned from an earlier session. Quit Voicebox, make sure no `voicebox-server` process is left (`pgrep -fl voicebox-server`), then reopen it.

### Per-scene pacing

Two optional fields in `scenes.json`:
- `narration_speed` (0.7–1.3) multiplies the TTS speed for one scene. Use it to slow down for dramatic lines (0.93–0.97) or speed up through lists (1.03). It's part of the cache key, so only that scene rebuilds.
- `hold_after_seconds` (0–5) sets how long the picture holds after the narration ends, replacing the default 0.5 s. Use it for a breath between ideas, or a longer final hold.

### Pronunciation overrides

`narration/pronunciations.json` changes what the TTS voice reads, without changing narration text or captions:

```json
{"schema_version": "1.0", "overrides": [
  {"term": "Ladakh", "say_as": "Luh-dahk"},
  {"term": "ISRO", "say_as": "Iss-ro", "case_sensitive": true}
]}
```

Longer terms are applied first, and matching respects word boundaries. Editing an override rebuilds only the scenes that contain the term.

## Captions (Phase 5)

```bash
.venv/bin/pipeline captions build projects/my-film
```

```bash
.venv/bin/pipeline captions validate projects/my-film/captions/my-film.en.srt
```

- Captions are written to `captions/<project>.<language>.srt`, from the approved `narration_text` and the measured audio.
- **Timing is approximate**, and recorded as `caption_status: approximate`. Each scene's cues span its measured speech, and time is shared between cues by character count. Cue boundaries inside a scene can be off by a second or so, but there is no cumulative drift, because every scene is anchored to its own measured audio.
- Cues are split at sentences, then clauses, then words: at most 2 lines of 42 characters. Validation flags overlaps, out-of-order cues, cues shorter than 0.7 s or longer than 7 s, and reading speeds above 20 characters/second.
- Caption times follow the narration timeline (scenes back to back). Phase 7 re-times them against the final edit.
- A forced aligner can be plugged in through `subtitles.srt.ForcedAligner` for word-accurate timing (`word_aligned`). None ships yet.
- If narration changes after captions were built, `captions build` refuses until `narration build` has been re-run.

## Visual planning (Phase 6)

Every narration beat gets a visual chosen down this hierarchy. It's a decision order, not a quota:

1. **Primary evidence**: documents, original data, real artifacts or footage that directly support the claim.
2. **Original graphics**: diagrams, charts, timelines, maps and screens that explain the mechanism.
3. **Licensed stock/archive**: context and atmosphere.
4. **Generated**: conceptual illustration or otherwise unavailable shots. Use a few high-impact ones, always labelled.
5. **Typography**: restrained text, when it improves clarity.

### The plan: `visuals.json`

Each beat records `beat_id`, `scene_id`, `order`, the `takeaway`, the `visual_question` it answers, `visual_type` (and `graphic_kind` for original graphics), `asset_ids`, the `source_ids` and `claim_ids` it shows, `requirements` while it's unresolved, `on_screen_text`, `motion` with a `motion_purpose`, optional timing, `is_reconstruction` with a `label`, an optional `generation` request, and `review_status`.

Rules enforced by the schema:
- Charts, timelines and maps must cite `source_ids`. Data is never invented.
- Primary evidence must reference the sources or claims it shows.
- Generated visuals and reconstructions must carry an on-screen `label` (for example "AI illustration" or "Reconstruction"). They're never passed off as genuine footage.
- Any motion needs a stated purpose: clarify, reveal evidence, guide attention, or pacing.
- An unresolved beat must say what it needs.

### Commands

```bash
.venv/bin/pipeline visuals report projects/my-film
```

```bash
.venv/bin/pipeline visuals sheet projects/my-film
```

```bash
.venv/bin/pipeline visuals placeholders projects/my-film
```

- `visuals report` lists every beat as resolved or unresolved, its rights state and its review state. It warns about scenes with no plan or no visual strategy, unresolved beats, precise or critical claims shown only with stock, generated or typographic visuals, beat/asset type mismatches, generated assets in unlabelled beats, on-screen text too long for a phone (over 42 characters or 14 words), and plans where more than a third of beats are generated.
- `visuals sheet` writes `reports/visuals.html`, a contact sheet of every scene's narration, beats, thumbnails, badges and gaps. Open it from the project's `reports/` folder.
- `visuals placeholders` writes red "PLACEHOLDER: NOT FOR PUBLICATION" frames to `visuals/placeholders/` for unresolved beats. They aren't assets, previews may show them, and QA blocks master renders containing them (Phase 8). The pipeline never silently substitutes unrelated media.
- `visuals generate` exits 3: no image provider ships. Local diffusion isn't practical on this Mac, and hosted services need cost and terms approval (Phase 9).

### Original graphics: `pipeline graphics render`

Deterministic SVGs from a JSON spec. The same spec always produces the same file:

```json
{"schema_version": "1.0", "asset_id": "s04-screen-time-chart", "kind": "bar_chart",
 "title": "Daily phone use by age", "source_ids": ["src-survey-2023"], "data_locator": "Table 2",
 "units": "h", "bars": [{"label": "13-17", "value": 4.8}, {"label": "18-29", "value": 3.9}],
 "intended_scene_ids": ["s04-evidence"]}
```

```bash
.venv/bin/pipeline graphics render projects/my-film specs/screen-time.json --dry-run
```

- Supported kinds: `title`, `bar_chart` (1–8 bars, zero-based, `data_locator` required) and `timeline` (2–6 events).
- Charts and timelines print their source citation in the frame, taken from the research ledger.
- The output goes to `assets/graphics/<asset_id>.svg` and is registered as an `original_graphic` asset with pending rights review. An existing file is never overwritten; give a changed graphic a new `asset_id`.
- Text sizes are chosen for phone legibility (body text at least 34 px at 1080p).

### Public-domain museum images: `pipeline archive`

```bash
.venv/bin/pipeline archive search "marble bust" --source met
```

```bash
.venv/bin/pipeline archive add projects/my-film met:248475 --id met-epicurus-head --scene s01-intro
```

- **Sources:** `--source met` (The Metropolitan Museum of Art) or `--source aic` (Art Institute of Chicago). Both are official open-access APIs: free, no key, and they release public-domain works as **CC0**.
- **Search:** only public-domain items with an image are listed. Only the query is sent, and nothing is downloaded. Requests are paced and retried politely.
- **Add:**
  - Downloads the museum's full image from its own image host only (verified HTTPS), stores it read-only with a checksum, and registers it with the CC0 licence, museum, object ID and credit line.
  - Title, artist and date are kept in the asset notes for on-screen labels.
  - It's `pending_review` like any asset. Record the people/trademark checklist, then review it.
- The Met retired its old `/v1/search` on 2026-10-01; the pipeline uses `/v1.1/search`.

#### Cut-outs: removing a backdrop

```bash
.venv/bin/pipeline archive cutout projects/my-film met-epicurus-head --id met-epicurus-cut
```

- **What it does:** removes the backdrop from a bust or object and saves a transparent PNG, trimmed to the object with a small margin (`--no-trim` keeps the full frame). It runs locally and takes about a second.
- **Registration:** the PNG is registered in `assets/derived/` as a **derivative** of the original. It inherits the original's rights, and it is `pending_review` on its own. Check the edges before approving it: hair, beards and thin parts can be clipped, and dark stands or posts can survive. `crop` and a small `feather` hide what's left.
- **Model:** U²-Net (`u2net.onnx`, Apache-2.0, about 176 MB, the same file rembg uses). It's stored in `models/u2net/` (`PIPELINE_MODELS_DIR`; git-ignored) and checked against its checksum before every use.
  - It runs through **OpenCV**, not rembg. rembg's runtime (onnxruntime) has no builds for Intel Macs on Python 3.14.
  - Install the dependencies with `pip install -e '.[cutout]'` (NumPy and OpenCV).
  - If the model is missing, the command prints the download line.

### Compositions: layered images and text on a dark canvas

Give a beat `layers` instead of a single picture. This is the archival look: artworks floating on near-black, with quotes, names and dates fading in.

```json
{"beat_id": "v01", "scene_id": "s01-intro", "order": 1, "takeaway": "Epicurus on the pleasant life",
 "visual_type": "licensed_stock", "asset_ids": ["met-epicurus-head"],
 "layers": [
   {"kind": "image", "asset_id": "met-epicurus-head", "x": 0.29, "width": 0.36, "edge": "feather",
    "feather": 0.16, "crop": [0, 0, 1, 0.84], "zoom_to": 1.05, "drift_y": -0.012},
   {"kind": "text", "text": "Epicurus", "text_style": "label", "x": 0.29, "y": 0.885, "start": 1.6},
   {"kind": "text", "text": "“…a quote from a ledger claim…”", "text_style": "quote",
    "highlight": "a quote", "x": 0.69, "y": 0.44, "width": 0.4, "start": 3.6}]}
```

- **Layout:** positions are layer centres as fractions of the frame, so a layout works at any resolution. Each layer has its own start and end, fades, drift and zoom.
- **Edges:** `feather` melts a painting or a backdrop into the black, and `oval` and `circle` make medallions. `crop` trims a source, for example a museum pedestal. Masks keep an image's own transparency, so a cut-out keeps its shape inside them.
- **Medallions:** add `"ring": true` to an `oval` or `circle` image layer. The portrait fades out just inside a thin brass ring, leaving a dark gap.
  - To make a bust "become" a medallion, end the cut-out bust layer and start the medallion layer about 0.2 s before it, at the same place.
  - Keep the `label` (name) and `caption` (place and date) layers running across both.
- **Text styles:**
  - `quote`: serif italics, with the `highlight` phrase in muted red
  - `label`: letter-spaced capitals
  - `caption`: small, dimmed

  Quotes on screen must come from a verified ledger claim.
- **Rendering:** each layer is prepared once as a transparent PNG at its largest zoom, then one FFmpeg pass animates them into a clip that the scene renders like a video. It's cached and fingerprinted like everything else. Every layer image counts for rights, credits and QA.
- A plain studio backdrop still shows faintly with `feather`. Use a cut-out (`archive cutout`, above) instead.

#### Kinetic quotes

```json
{"kind": "text", "text_style": "quote", "reveal": "words", "claim_id": "q-epicurus-pd5",
 "text": "“It is impossible to live a pleasant life without living wisely and well and justly…”",
 "highlight": "living wisely and well and justly", "x": 0.69, "y": 0.44, "width": 0.4}
```

- `"reveal": "words"`: the quote appears **phrase by phrase as the narrator reads it**. Phrases have at most 4 words and break at punctuation, and each fades in over 0.45 s.
- **Timing:**
  - The quote is found inside the scene's narration (ignoring case and punctuation).
  - With humanized narration (`--humanize`, or the `sage` preset), each sentence's start and end are recorded in `narration/<scene>/<id>.timing.json` and the narration report. The reveal is sentence-accurate, with words spread by character count.
  - Otherwise, words are spread over the measured speech span.
  - If the quote isn't read in the scene, its words are paced evenly (2.6 per second) and the timeline warns.
- **Layout stays exact:** each phrase step renders the whole quote with the other words transparent, so nothing shifts as words appear, even while the quote drifts.
- **Fonts:** **Cormorant Garamond** (SIL Open Font License) is bundled in `src/reckoning_pipeline/render/fonts/` and used through a private font configuration, so nothing is installed system-wide. Georgia is the fallback.
- **Honesty rule:** a `quote` layer must name its `claim_id`: a ledger **quotation** claim with its source and translation.
  - `project validate` warns about a quote without one, and errors on an unknown claim.
  - QA **blocks** publication until the claim is verified (or knowingly excepted).

#### The chapter map: stone steps

The episode's structure as monumental stone steps, like a temple's stepped base, descending into the dark. There's one step per chapter, and the camera moves down one step at a time.

```json
{"asset_id": "chapter-map", "kind": "chapter_map", "title": "Every Philosopher's Answer to Happiness",
 "levels": [{"title": "Pleasure, Rightly Understood", "subtitle": "Epicurus · Athens, c. 300 BC"},
            {"title": "Flourishing", "subtitle": "Aristotle · Nicomachean Ethics"}]}
```

```bash
.venv/bin/pipeline graphics render projects/my-film specs/chapter-map.json
```

- **Two styles:** `"style": "steps"` (default, stone steps) or `"style": "core"`, a planet cut open, layer by layer, down to a glowing red core. The core is 3000 px wide; each level is one 300 px band, with its inscription left of the axis and one empty portrait place on the right. The timeline treats both styles the same way.
- **The graphic:** a tall, transparent SVG with 2-8 levels. Each level's number and title are cut into its step, which has room on the right for three medallions. Lower steps are wider and sink into the dark.
  - The stone texture is seeded from the spec, so the same spec gives a byte-identical file.
  - It's registered as an original graphic, like the other graphics.
- **Showing it:** give a beat `chapter_map` (the beat's `graphic_kind` is `chapter_map`; it's structure, not data, so no sources are needed):

```json
{"beat_id": "v05-map", "scene_id": "s05-aristotle", "order": 1, "takeaway": "Down to Aristotle",
 "visual_type": "original_graphic", "graphic_kind": "chapter_map",
 "asset_ids": ["chapter-map", "met-epicurus-head", "met-rembrandt-aristotle"],
 "chapter_map": {"asset_id": "chapter-map", "level": 2, "pan_start": 1.6, "pan_seconds": 3.6,
   "markers": [{"level": 1, "asset_id": "met-epicurus-head", "name": "Epicurus", "crop": [0.1, 0.03, 0.9, 0.72]},
               {"level": 2, "asset_id": "met-rembrandt-aristotle", "name": "Aristotle", "crop": [0.42, 0.14, 0.69, 0.5]}]}}
```

- **What you see:** the camera rests on `from_level` (default: the level above), then eases down to `level` over `pan_seconds`.
  - Medallions on earlier levels are there from the start.
  - The new level's medallions fade in as the camera arrives.
  - Each medallion is an oval with a brass ring, and `name` is set in small capitals under it. `slot` 1 is the rightmost place, and markers without a slot take the next free one.
- **Adding layers:** extra `layers` on the same beat (a quote, a caption) are drawn on top of the map.
- **Rights:** the map and every medallion count for rights and credits like any layer.
- If the map has fewer levels than the beat asks for, the timeline warns and shows a placeholder.

## Rendering (Phase 7)

```bash
.venv/bin/pipeline timeline build projects/my-film
```

```bash
.venv/bin/pipeline render preview projects/my-film --burn-captions
```

```bash
.venv/bin/pipeline render master projects/my-film
```

| Profile | Size | Encoding | Rules |
|---|---|---|---|
| `preview` | 960×540 | x264 veryfast, CRF 28, AAC 128k | placeholders allowed; scenes without narration play silently for their planned estimate |
| `master_16x9` | project resolution (1920×1080) | x264 medium, CRF 18, AAC 192k | every narrated scene needs measured audio; no placeholders |
| `vertical_9x16` | — | — | Phase 11, after the landscape master is approved |

- `timeline build` compiles `reports/timeline-<profile>.json` (scene starts, durations, segments, fades, cues) without rendering. Use `render … --dry-run` to do the same before a render.
- Rendering first re-validates the whole project **including asset checksums**, and refuses changed files.
- Each scene renders to `renders/<profile>/scenes/<scene>-<fingerprint>.mp4`. Unchanged scenes are reused, so editing one scene re-renders only that scene.
- The final file is `renders/<profile>/<project>-<profile>-<fingerprint>.mp4`, checked for duration, size, frame rate, codecs and audio rate before it's promoted. Earlier renders are kept.
- Sidecar captions on the final timeline sit next to the video (`.srt`). `--burn-captions` also draws them onto the picture in a readable box.
- On-screen labels for generated visuals and reconstructions are always drawn.
- `slow_push` and `pan` motion are rendered. `reveal`, `highlight` and `build` are shown static, with a warning, until they're authored as animated graphics.
- Music isn't mixed yet. Narration plays at its recorded level; final loudness levelling comes with the audio-mix work.
- **On failure**, the error names the scene. Its FFmpeg log is in `renders/<profile>/logs/<scene>.log`, and a `status: failed` render report is written. Fix the input and re-run: finished scenes are reused.
- Disk space is checked before rendering. Superseded scene and final files are never auto-deleted; remove old `renders/` folders yourself when you need the space.

## Music bed

```bash
.venv/bin/pipeline music pad projects/my-film --id music-pad
```

```bash
.venv/bin/pipeline music set projects/my-film music-pad --gain-db -6
```

- `music pad` synthesizes an **original** ambient bed: a minor add-9 chord, slow breathing, a soft low pulse every 4 s and filtered "air". It has no samples, so it's rights-clear and can't match Content ID. It's registered as a `music` asset, pending review. The default length is the narration length plus 10 s. Use `--key A|C|D|E` to change the key.
- `music set` puts any registered `music` asset under the whole video. That includes a licensed track added with `pipeline assets add --type music`, which needs `platform_cleared` before approval. `--gain-db` sets the bed level, and `--no-duck` turns ducking off. `music clear` removes it.
- Rendering joins the scenes, then runs one audio-only pass: the bed is looped to length, faded in and out, **ducked under the narration** with a sidechain compressor, mixed, and limited. Video is copied untouched. Changing the music re-runs only this pass; scene renders are reused.
- The music asset counts as "used" in `assets report`, so it must be approved before `publication_ready`.

## QA and sign-off (Phase 8)

```bash
.venv/bin/pipeline qa report projects/my-film
```

- Checks the latest **master** render (`--profile preview` for a preview) and every publication gate. It writes `reports/qa-master_16x9.json` and a readable `reports/qa-master_16x9.md` with the human review checklist, and exits 1 while blockers remain.
- One FFmpeg pass measures loudness, true peak, silences, and black and frozen picture. It takes about 4 s for a 4-minute 540p preview. `--skip-media` skips this pass, but such a report can't be signed off.
- Fix blockers. Fix or waive warnings: `pipeline qa waive <project> "<code>@<subject>" --by NAME --rationale "..."`.
- Watch the master, work through the checklist, then `pipeline qa signoff <project> --by NAME --checklist-done`. The project becomes `publication_ready`. Upload it yourself; nothing is published automatically.
- Details and thresholds: `docs/EDITORIAL_QA.md`.

## Retention: shorts and full-length videos

The same pattern for both, at two scales. Run these three checks on every new short and full-length video
(the owner adopted this workflow on 2026-11-08, after reviewing the "viral-video-skills" folder; the checks are
our own code, written from its ideas).

| Rule | Short | Full-length video |
|---|---|---|
| Hook | a number or a name in the first sentence | the title's words heard in the first 30 s |
| A fresh reason to keep watching (number, turn, question, time jump) | every 8 s or less | every 60 s or less |
| Chapters | (one section) | each opens with a hook and ends with a line into the next |
| Something new on screen | a new shot every 3.5 s or less, nothing held over 4 s | every 8 s or less, nothing held over 15 s |
| Ending | one ask, end on the last word | one ask, then the end screen (up to 20 s) |
| Writing | spoken lines; no filler, machine-sounding words, "not X but Y", announced twists | the same |

1. **Before recording the narration:** `pipeline script retention <project>` (or a `.txt` script for a short:
   one spoken line per line, `## chapter` headings optional). It flags lines and says why; the creator decides every
   change, and the script approval stays the creator's. Passing is 90+ with no FAIL. The pace uses the narrator's
   ~2.5 words a second (`--wps`). The voice is never sped up to fix pace: trim the words instead.
2. **Before rendering:** `pipeline timeline build <project>`, then `pipeline visuals pace <project>`. It lists the
   stretches where the picture holds too long. On a finished video file it counts shot cuts only.
3. **Before posting:** `pipeline qa posting <video>`. It measures the format, a moving (not black) first frame,
   when the voice starts, the time after the last word, and loudness, then lists the mute, eyes-closed and stranger
   tests to do by hand.
4. **After posting, at 3 days:** note the views and open the retention graph; the line where it drops is the one to
   fix next time. 50K+ views: make variations of the format. Under 1K twice: drop the format.


## The Descent: the levels style (paintings + real clips)

"The Descent" is the house style for long videos from 2026-11-10, modelled on the pattern of a reference video the owner
chose (a descent through levels of dreaming). It is faceless: no presenter on camera; the cloned voice runs over moving
pictures the whole way. Pictures are public-domain paintings (image assets) and real clips (video assets, each with its
licence recorded at intake).

**Script shape** (check it with `pipeline script retention`):

- **Cold open, no title yet.** 10-20 s of mood: one line typed on screen. The core question as on-screen text by about
  0:40, then the promise ("the deeper you go, the stranger it gets") by about 1:10.
- **Levels.** The body is 4-7 levels, each deeper and stranger than the last. Every level opens with a level card and
  ends by pointing at the next one.
- **Thinkers.** When a person is named, their portrait gets a gold-framed card.

**Templates** (category `descent` in `pipeline templates list`, functions in `templates/bank.py`):

| Template | Use it for |
|---|---|
| `descent_open` | the cold open: a moving picture, a light leak, one line typed on |
| `descent_level` | each level's card: LEVEL N over a big title, the painting turning and sinking away behind |
| `descent_keyline` | a line that matters, typed on in the middle of a darkened moving picture |
| `descent_thinker` | a named person: gold-framed portrait sliding in, the name in capitals |
| `descent_double` | a double exposure: two pictures drifting opposite ways, with a light leak |
| `descent_burst` | a turning point or level change: a new picture every ~0.2 s, clips and paintings mixed |

Pass `clip=True` (or `(asset_id, "clip")` in a burst) for a real clip; anything else is a painting, filled to the frame
(`fit: "cover"`) and always moving. Two layer fields make the look: `opacity` (see-through layers for double exposures
and light leaks) and `fit` (`cover` fills the box and crops the overflow).

**Pace.** A new picture every 5-15 s in the body, with a burst every few minutes at a turning point; `pipeline visuals
pace` should pass the long-video limits (8 s average, nothing held over 15 s).

**Demo.** `docs/templates/descent-demo.mp4` shows the six templates on real paintings (37 s, no narration).

## The Desk: the editorial brand look (paper, ink, one coral word)

"The Desk" is the brand look of "Why Getting What You Want Never Feels Like Enough" (the 2K master, 2026-11), saved as
a named style. It is the paper/ink/coral look from the brand bible: warm paper, deep ink, one coral accent (cobalt as
the second colour in diagrams), set in Space Grotesk, DM Serif Display, Inter and IBM Plex Mono. Like The Descent it is
faceless and can be told in levels; the difference is the surface. Pictures either fill the frame with a slow push, or
lie on the desk as prints (white border, soft shadow, slight tilt), labelled in mono and annotated by hand.

**Turn it on** with `"theme": "editorial"` in `project.json` (scenes then dip to paper, not black, and graphic beats sit
on paper grain). The building blocks are in `templates/editorial.py`; the named templates below wrap them.

**Templates** (category `desk` in `pipeline templates list`, functions in `templates/bank.py`):

| Template | Use it for |
|---|---|
| `desk_full` | the everyday beat: a clip or painting full-bleed with a slow push (`crop` frames a detail) |
| `desk_keyline` | a line that matters on a paper strip over footage |
| `desk_print` | the cold open: one print on the desk, a mono label above, a caption below |
| `desk_print_notes` | a print with a tag and short notes beside it (a caveat, an aside) |
| `desk_compare` | before and after: two prints (Day 1 / Day 400), a hand-drawn loop, notes |
| `desk_then_now` | two prints with a coral arrow between them, under a headline (a mismatch) |
| `desk_prints_grid` | up to four prints dropping in a loose 2×2, each labelled as it is named |
| `desk_level` | a level opener: LEVEL N, the title, every level down the right with this one marked |
| `desk_map` | the promise: the line on the left, the levels on the right, marked as they're said |
| `desk_question` | the open question, big, with a mono tag |
| `desk_thought` | one to three reflective lines in the serif |
| `desk_name_card` | a living researcher: name and note, never a photo |
| `desk_curve` | a coral curve drawing on (adaptation, a reference point) |
| `desk_bars` | two bars: cobalt long, coral short (wanting vs having) |
| `desk_two_boxes` | two systems side by side, cobalt and coral |
| `desk_venn` | two overlapping circles |
| `desk_loop` | steps round a ring (a treadmill, a habit) |
| `desk_verdicts` | does / doesn't, row by row with crosses and a tick |
| `desk_cost_rows` | name → how it feels → what it does, row by row |
| `desk_crowds` | a few dozen dots then, a huge grid now |
| `desk_stack` | short lines stacked under a tag, one in coral |
| `desk_columns` | up to three columns of tag + line |
| `desk_end` | the closing question with a print, held under the end screen |

**Rules of the look.** One coral word per screen. Dry asides stay away from serious lines. Diagrams only where a
mechanism needs one; everything else is real footage or a painting. Pace as for The Descent (`pipeline visuals pace`).

**Full example.** `projects/evolution-doesnt-care-about-your-happiness/tools/visuals_brand.py` is the whole video built
in this look. Previews of each template are in `docs/templates/desk_*.mp4` / `.png`.

## Paper & Signal: the Video Editing Bible look

"Paper & Signal" is the look from the Reckoning Self Video Editing Bible (Vol. 01), first used for "Who Do Institutions
Really Serve?" (2026-11). Its colours are Paper 2 `#F1F1EC`, Ink `#1B1815` and one signal red `#AD2012` (brightened to
`#C8281A` on Ink). Words that must land are set in Big Shoulders Display; connectors and reflective lines are in Source
Serif 4 italic (both SIL OFL, bundled in `render/fonts/`).

**Turn it on** with `"theme": "signal"` in `project.json`. Scenes then dip to Ink between plates, and graphic beats sit on paper grain.

**New renderer pieces**, usable from any theme:

| Field / shape | What it does |
|---|---|
| `shape: "pen"` + `mark` | The Reckoning Mark: a marker-pen stroke (`underline`, `double`, `circle`, `strike`, `tick`, `bracket`), drawn on with `reveal: "draw"` |
| `shape: "ledger"` | The Ledger Rule: a thin rule with ticks every 96 px (at 1080p) |
| `edge: "rounded"` | A window on paper: rounded corners on an image |
| `look: "grade"` | The bible's base grade on a picture or clip: saturation −15%, blacks lifted to Ink, whites warmed to Paper 2 |
| `look: "signal"` | The Signal Pass: black and white with only the reds kept (ffmpeg `colorhold`), then the same grade |
| `text_scale` | Text size relative to its style (Source Stamps, the wordmark) |
| `color: "paper"` / `"dim"` on text | Light text on Ink cards or dark footage / quieter Ink 60 copy (paper themes) |

**Templates** (category `signal`; previews in `docs/templates/signal_*`, all on one sheet in `signal-sheet.png`):

| Template | Bible module | Use it for |
|---|---|---|
| `signal_ident` | M0 | the 2.5 s ident |
| `signal_card` | M1 | connector words, one huge keyword, the Reckoning Mark |
| `signal_ink_card` | M2 | heavier lines, Paper on Ink |
| `signal_plate` | plate title | each chapter: graded footage, PLATE NN, the plate name, a stamp |
| `signal_window` | M8 | footage in a rounded window, words landing one per beat |
| `signal_numeral` | M6 | a number counting up, circled, stamped |
| `signal_word_swap` | M11 | a fixed line with one changing word |
| `signal_split` | M13 | footage beside an Ink panel, both sides stamped |
| `signal_limit` | M5 | "The honest part" |
| `signal_pass` | §7.7 | the drop to black and white with reds kept |
| `signal_reading_room` | M3 | a still of a room with a screen; `framing` 1 / 1.6 / 2.4 for wide, medium, close |
| `signal_proof` | M14 | a study's title page tilted, with a highlighter on the key line |
| `signal_montage` | M4 | a burst of ~1 s shots, one word each |
| `signal_layers` | M7 | new duties stacked on an old base (a layer diagram) |
| `signal_bars` | M7 | reported vs found, as bars, with the Pill |
| `signal_end` | M15 | the closing question, room left for the end screen |

**Circles** (`mark="circle"` on `signal_card`, and on `signal_numeral`) are fitted to the keyword: sized from Big
Shoulders' real letter widths, centred on the capitals and big enough to clear the word's corners (`_sig_ring` in
`templates/bank.py`). Very long keywords get a taller loop rather than one that runs off the frame. `signal_reading_room`
framing is capped at 1.5 by the layer schema.

**Making another video in this style.** "Who Do Institutions Really Serve?" is the reference: copy
`projects/who-do-institutions-really-serve/tools/` (`build_scenes.py`, `narrate.py`, `visuals_signal.py`) into the new
project and repoint the paths. Write the script in `script/markup.md`, record the voice (`narrate.py plan` → `clone` →
`assemble` → `faster` → `import 2 --faster`), then write the beat sheet with `SignalSheet`
(`templates/signal_sheet.py`): `F` (full-frame picture with a line), `card`, `montage`, `swap`, `ink`, and `beat` for any
other template, each pinned to the phrase it sits under. Then `visuals pace` and `render preview`.

**Not built yet:** the per-word blur reveal (text rises and fades in phrase by phrase instead), M9 cut-out collages, M10
text behind a subject, and M12 reverse builds.


## The Vellum: layers of the self

"The Vellum" was designed for "You Might Not Be Who You Think You Are" (2026-11). It shows translucent sheets of tracing paper
stacked on deep indigo `#12142A`, with fine gold line work (`#CDAC62`) and cream type (`#F3EBD8`) in Cormorant Garamond
(SIL OFL, bundled). Each layer of the self has its own colour: `ochre` (physical), `rose` (astral), `gold` (mental) and
`sky` (causal).

**Turn it on** with `"theme": "vellum"` in `project.json`. Scenes then dip to indigo, and graphic beats sit on faint light
grain. **The light Vellum** (`"theme": "vellum_light"`) puts the same templates on warm paper `#F2EDE2`, with white sheets,
indigo type `#1E2240`, a deeper gold `#9A7A34` and deeper layer colours. Gold-line drawings become gold ink on paper.
Preview any template in it with `pipeline templates preview NAME --theme vellum_light`; the light sheet is
`docs/templates/vellum-light-sheet.png`.

**Dropping to dark:** on the light Vellum, `dark=True` on `vellum_chapter`, `vellum_picture`, `vellum_stamp`,
`vellum_line`, `vellum_end`, `vellum_gallery` or `vellum_word_i` lays an indigo ground and draws every layer in the dark
palette (`on_dark: true` on a layer does the same for one layer). "You Might Not Be Who You Think You Are" uses it for
the causal chapter and the closing question: light throughout, then a drop to indigo for the ending.

**See-through colours:** ffmpeg's SVG decoder returns premultiplied colour, so a translucent light fill used to land as
grey. Vellum themes convert their shapes back to straight alpha (`svg_to_png_command(..., straight=True)`). Older themes
are left as approved.

**Renderer pieces**, usable from any theme:

| Field / shape | What it does |
|---|---|
| `shape: "sheet"` | A sheet of vellum: a see-through fill in the layer's colour, a gold edge, and a shadow only outside it |
| `peel` on a sheet | Folds the top-right corner back (a fraction of the shorter side, e.g. 0.22) |
| `shape: "oval"` | A ring of a diagram: an ellipse filling its box, faintly filled and outlined |
| `color: "ochre" / "rose" / "sky"` | The layer colours (with `gold`). On vellum text, a colour sets the whole line, or only the `highlight` |
| `look: "duotone"` | Archive stills printed in two inks: indigo shadows and cream lights |
| `look: "night"` | Footage cooled and quietened: blacks lifted to indigo, whites to cream |
| `look: "goldline"` | A black-on-white drawing (Cajal, a diagram) turned to gold lines on indigo |

**Templates** (category `vellum`; previews in `docs/templates/vellum_*`, all on one sheet in `vellum-sheet.png`):

| Template | Use it for |
|---|---|
| `vellum_ident` | the 2.5 s ident |
| `vellum_word_i` | sheets stacking one per spoken line, then the gold **I** (the cold open) |
| `vellum_rings` | a layered model as nested rings, each named in its colour and glossed on the right (Vehicles of the Soul, the koshas) |
| `vellum_peel` | a picture on a tinted sheet whose corner folds back to show the next layer underneath |
| `vellum_chapter` | a layer's title card: number, name in its colour, its verb |
| `vellum_picture` | one picture or clip, full frame or on a sheet, with a line in the italic |
| `vellum_gallery` | two or three captioned pictures on one sheet, then a two-line thought |
| `vellum_lists` | a picture with two word lists (concrete / abstract) |
| `vellum_tabs` | a line drawing in gold beside a stack of named tabs |
| `vellum_stamp` | a reflective line, then the boxed stamp **TRADITION, NOT EVIDENCE** |
| `vellum_line` | the small gold I beside a line: turns and hand-offs |
| `vellum_rubber_hand` | the rubber hand illusion as a diagram (hidden hand, screen, rubber hand, brush) |
| `vellum_end` | the four coloured sheets stacked, the closing question, room for the end screen |

**Honesty rule:** any claim that comes from a tradition rather than from evidence gets the stamp, or a spoken caveat.
