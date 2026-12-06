# Tools: what each one is for

A quick map of every tool used to make a Reckoning Self video. The examples come from
"Evolution Doesn't Care About Your Happiness".

## The production pipeline

The main tool. It is a command-line program in this repo, run as `.venv/bin/pipeline <command>`.

| Command | What it's for |
|---|---|
| `doctor` | Checks that the tools are installed and that there is enough disk space. It installs nothing. |
| `project init / validate` | Creates a project folder, then checks its files, references and paths before a render. |
| `research report / import / review / bibliography` | The research ledger: sources and claims, which claims still need a source, and the source list for the description. |
| `script validate / approve` | Checks the script is ready and records your approval. |
| `script retention` | Asks whether people will keep watching: the hook, a fresh reason to stay, chapter pacing. Run on every video. |
| `assets add / review / credits` | Brings in each picture or clip with its source and licence, records your rights decision, and prints the credits. |
| `archive search / add / cutout` | Public-domain museum images (The Met, Art Institute of Chicago) and background removal. |
| `stock search / add` | Free stock footage through Pexels' API. Only free sources, never paid stock. |
| `narration import / build` | Brings in the recorded voice for each scene, then evens out its loudness and measures it. |
| `captions build / validate` | Makes the `.srt` subtitle file and checks it. |
| `visuals report / sheet / pace` | Lists every visual beat. `pace` checks how often something new appears on screen. Run on every video. |
| `graphics render` | Original diagrams drawn as SVG. |
| `templates list / preview / gallery` | The template bank: reusable scene designs. Four named styles: **The Descent** (`descent_*`, dark levels), **The Desk** (`desk_*`, paper/ink/coral), **Paper & Signal** (`signal_*`, the Video Editing Bible look) and **The Vellum** (`vellum_*`, translucent sheets on indigo). |
| `music pad / set / clear` | Puts a music bed under the whole video, ducked under the voice. |
| `timeline build` | Works out exactly what appears when, without rendering anything. |
| `render preview` | A fast 960×540 draft to watch before committing to a full render. |
| `render master` | The full-quality video at the project's resolution (2K or 4K), with voice and music. |
| `render vertical` | 9:16 versions for Shorts and Reels. |
| `qa posting` | The final check before posting: format, a moving first frame, the voice starting on time, loudness. Run on every video. |
| `qa report / signoff` | The full quality report and your sign-off. |
| `youtube seo` | Title options, a description with real chapter times, tags and a pinned comment, written to `youtube/seo.md`. |

## Inside the pipeline

| Tool | What it's for |
|---|---|
| **ffmpeg** (`/opt/local/bin/ffmpeg`) | Does all the video and audio work: cutting, layering, motion, fades, mixing, encoding, loudness checks and black or frozen frame scans. |
| **Python + Pydantic + Typer** | The language the pipeline is written in, plus its data checks (Pydantic) and command line (Typer). |
| **SVG text and shapes** (in `render/compose.py`) | Draws the captions, labels, highlighter marks, arrows, diagrams and paper grain on every frame. |
| **Fonts** (`render/fonts/`) | Brand typefaces: Space Grotesk for headlines, Inter for captions, DM Serif Display for reflective lines, IBM Plex Mono for labels. Cormorant Garamond is used for the older dark look. All are free under the SIL Open Font License. |
| **OpenCV + U²-Net** | Background removal for `archive cutout` (optional). |
| **Ollama** (local AI, optional) | `research suggest` and `script draft` (both optional). |
| **macOS `say`** | Quick placeholder narration while a script is being drafted. |
| **pytest** | Tests that keep the pipeline working (`.venv/bin/pytest`). |

## The voice

| Tool | What it's for |
|---|---|
| **Voice Cloner** (`voice-cloner/`, Coqui XTTS v2) | Speaks the script in your own cloned voice ("aant"), locally on this Mac. The approved settings are temperature 0.4, speed 1.0, raw output, and no softening or reverb. |
| `tools/narrate.py` (per project) | Records each line, chooses the calmest take, adds narrator pauses and fixes harsh "s" sounds. The `faster` step makes the approved 6% faster version. |
| `tools/scan_takes.py` | Finds takes with a stray sound, such as a garbled stretch or a buzzing tail. |
| `tools/fix_takes.py` | Re-records those lines and pins a clean take. |

## Music

| Tool | What it's for |
|---|---|
| `music/compose.py` (per project) | Composes original music beds in code (piano, strings, glass, pulse), with no samples. You own them outright, so Content ID can't flag them. This video uses the piano bed. |

## Pictures and footage (free sources only)

| Source | What it's for |
|---|---|
| **Wikimedia Commons** | Public-domain paintings, engravings and historical documents, such as Darwin's notebook. |
| **The Met Open Access** | Museum paintings released free for any use (CC0). |
| **Art Institute of Chicago** | More CC0 museum images, through `archive search`. |
| **Pexels** | Free modern footage (the Pexels licence). |
| Not used | Paid stock, Pixabay, AI-generated people, and photos of living researchers (they get name cards instead). |

## Project scripts (one folder per video, in `tools/`)

| Script | What it's for |
|---|---|
| `visuals.py` | The shot list for the dark "Descent" version. |
| `visuals_brand.py` | The shot list for the paper/ink/coral brand version (`"theme": "editorial"`). |
| `thumbnails.py` | Builds the thumbnail options and the final thumbnail. |
| `research/brand/style_frames.py` | Still mock-ups of a new look, made before any renderer work. |

Scripts that draw images (thumbnails, style frames, music) use the Python in `voice-cloner/.venv`, which has Pillow,
NumPy and soundfile installed. The main `.venv` does not.

## A typical run, in order

1. `research` → `script retention` → `script approve`
2. Voice: `tools/narrate.py`, then `narration import` and `narration build`
3. Pictures: `archive`, `stock` and `assets add`, then `assets review`
4. Shot list: `tools/visuals_brand.py`, then `visuals pace`
5. `render preview`: watch it and give notes
6. On "go ahead": `render master`
7. `qa posting`, then `youtube seo` and `tools/thumbnails.py`
8. Your own checks: the mute test, the eyes-closed test, the stranger test and a rights review
