# Handover: where everything stands (24 Oct 2026)

Read this first when you open the project with a new Claude account. It sums up what has been built, what has been decided, and what's left to do.

**To get a new Claude session up to speed, start with:**
> "Read `docs/HANDOVER.md`, `docs/BUILD_LOG.md` (the last few entries) and `docs/OPERATIONS.md`, then continue from 'What's left to do'."

---

## 1. What this project is

**Reckoning Self** is a YouTube channel ("field studies in the psychology of being human"). This repo is its **video pipeline**: a Python command-line tool (`.venv/bin/pipeline …`) that turns a script and research into a finished, rights-checked documentary video. Everything runs locally on this Mac, with no paid AI services and no API keys.

- **Repository:** https://github.com/Chainpilot1528/Video-automation. It's private; invite people as collaborators before sharing the link.
- **Local folder:** `/Users/nikhiltalla/Desktop/Video`
- **Big media files** (videos, images, audio) are **not in git**. They live only on this Mac, in each project's `assets/`, `narration/` and `renders/` folders. Back them up separately if needed.

### How a video gets made

1. **Research:** sources and claims go into `research/ledger.json`. Every quotation is checked word for word.
2. **Script:** written as speech in `scenes.json` (one block of narration per scene), mirrored in `script/script.md`.
3. **Narration:** `pipeline narration build <project> --preset reckoner --humanize`.
4. **Images:** public-domain museum art from The Met and the Art Institute of Chicago:
   - `pipeline archive search "<query>" --source met`
   - `pipeline archive add <project> met:<id> --id <asset-id>`
   - background removal: `pipeline archive cutout <project> <asset> --id <new-id>`
5. **Visual plan:** `visuals.json`, made by a script per project (`projects/why-your-brain-hates-contradictions/tools/visuals.py`). It times every visual to the narration.
6. **Render:** `pipeline render preview <project>` (quick, 960×540), then `pipeline render master <project>` (1080p, upload grade).
7. **QA and sign-off:** `pipeline qa report <project> --profile master`, then the human approvals (see section 5).
8. **Upload metadata:** `pipeline youtube seo <project>`. The first run scaffolds `youtube/seo.json` (chapter names from the script headings, essay link from the brief). Fill in titles, hook, tags and pinned comment, rerun, and paste `youtube/seo.md` into YouTube Studio. Chapter times come from the master timeline, so rerun after every re-render.

Full command reference: `docs/OPERATIONS.md`. Every change, with dates: `docs/BUILD_LOG.md`. Models used: `docs/MODELS.md`.

---

## 2. Videos in the repo

| Project | Status |
|---|---|
| `why-your-brain-hates-contradictions` | **Current video.** Final master rendered (1080p, high quality). Being uploaded to YouTube. Approvals not recorded yet. |
| `every-philosophers-answer-to-happiness` | Pilot of the archival style (2:24 preview). Waiting for review. |
| `brain-defends-you` | Earlier episode (stock footage style). Waiting for review. |
| `mathematics-of-success` | Earlier episode. Waiting for review. |

### The current video: "Why Your Brain Hates Contradictions"

- **Source:** the creator's Substack essay: https://reckoningself.substack.com/p/why-your-brain-hates-contradictions
- **Final master:**
  `projects/why-your-brain-hates-contradictions/renders/master_16x9/why-your-brain-hates-contradictions-master_16x9-293395f2147e.mp4`
  1920×1080, 30 fps, 9:49, about 2.8 Mbps, 219 MB, −14 LUFS. The captions are the `.srt` with the same name.
- **Earlier masters**, kept in the same folder:
  - `e84c40b5b280`: the first master
  - `16fb5f2f03c3`: even pace
  - `d4c3d4c5bf59`: 0.2 s pause
  - `684e3489c4ec`: smooth motion, 0.3 s pause. **The user picked this look.**
  - `2bcccba7b432`: title cards and map labels, rejected
  - `ad6b9add3b85`: the approved look with a 0.4 s pause, standard quality
- **Thumbnails:** `renders/thumbnails/`. The user chose **thumbnail-2-paid-less-believed-more.png** ("$1 > $20 · paid less, believed more").
- **YouTube title:** *Why Your Brain Hates Contradictions (And Defends What It Believes)*
- **Description:** chapters, sources, artwork credits and a synthetic-voice note. Drafted in the chat; the chapter times are 0:00, 1:00, 1:58, 3:14, 4:14, 5:21, 6:14, 7:07, 8:05 and 8:53. They may shift slightly in the final cut, so re-check them against `reports/timeline-master_16x9.json`.

**How it looks**
- Archival style: public-domain artworks on a near-black canvas, with about 60 visual beats timed to the sentences.
- Text appears word by word for quotes, and figures, circles, arrows and lines draw themselves.
- Dissolves between shots and a gentle camera push on every shot.
- **"The core" chapter map:** a planet cut open, layer by layer, down to a red core.
  - It opens with a pull-back from a paper figure on the surface to the whole planet.
  - It has twinkling stars and a pulsing core glow.
  - Each chapter's portrait appears on its layer, with the level names carved into the layers.

---

## 3. Decisions and preferences (please keep these)

**Voice**
- Use **Reckoner** (`--preset reckoner --humanize`): Kokoro voice `am_liam`, speed 0.87.
- **Don't change the voice:** no slowing it down (the user found it sounded weird) and no tone changes. Improve the script and visuals instead.
- **Pauses:**
  - a beat before a short punch line: **0.4 s** (`BEFORE_SHORT_EXTRA` in `src/reckoning_pipeline/narration/humanize.py`);
  - short statements are joined to the next sentence;
  - drawn-out lines are evened out (up to 1.45×).

**Script**
- Written as **talking, not reading**: open with a question, short lines, key lines on their own, paragraph breaks as breaths.
- Use the creator's essay ideas and facts. On-screen quotes are the essay's own sentences, word for word.

**Style**
- Archival look and the core map.
- **Rejected:** stone steps (replaced by the core), chapter title cards, big corner labels on the map, and spoken titles ("First: …", "Next: …"). They're built and kept as options, switched off.
- Smooth motion is the default for every video: dissolves of about 0.7 s, a 6% camera push, text rising in, and a 10% push or pull on images.

**Audio:** loudness **−14 LUFS** (the level YouTube plays at), with peaks around −1.8 dB, levelled inside the music mix.

**Master quality:** CRF 14, x264 preset "slow", `aq-mode=3` (more detail in dark gradients). Set in `src/reckoning_pipeline/render/profiles.py`.

**Working style**
- For anything big, show a prototype or mockup first, and only implement after the user says "go ahead".
- Commit and push only when asked.

---

## 4. Branding

- **YouTube banner:** `~/Desktop/Reckoning Self banner 2560x1440.png`, rebuilt from the user's 2000×400 design with the text inside YouTube's safe area.
- **`Assets/` in the repo:** `final-substack-banner-2200x440.png`, `youtube-logo-800.png`, `youtube-video-watermark-150.png`.
- **The 11 map-design mockups:** `~/Desktop/Map design options/`.

---

## 5. What's left to do

**For the current video**
1. **Finish the YouTube upload.**
   - **Make sure the high-quality master is the file uploaded:** the draft was first made from `ad6b9add3b85`. The final file is `293395f2147e`.
   - **Thumbnail:** needs the phone check first, at youtube.com/verify.
   - **Clickable links** in the description need YouTube's "advanced features" check: a selfie video, ID, or about 2 months of history. This is optional.
   - **Captions:** upload the `.srt`.
   - **Settings:** category Education, "made for kids" No, "altered content" No.
   - **Description:** must not contain `<` or `>`.
2. **Record the human review and sign-off.** The pipeline needs the reviewer's name for each step.
   - A ready script does it all: it verifies the 10 claims and quotes, approves the script, approves every asset, waives the expected QA warnings with reasons, re-runs QA and signs off. Run it only after the reviewer has confirmed:
     `.venv/bin/python projects/why-your-brain-hates-contradictions/tools/finalize.py projects/why-your-brain-hates-contradictions "Reviewer Name"`
   - **Done already:** the people and trademark checklists for all images were recorded. The 1820s banknote shows the historical name "Bank of New York", recorded as a visible trademark (museum artifact, no endorsement implied).
   - **Expected QA warnings to waive:** "frozen picture" (slow shots), "near-black picture" (text on black) and "repeated visual" (the map and the *Thinker* bookends).

**Pipeline follow-ups**
- **Asset registry race:** `narration build` can wipe assets registered by another command while it runs. Don't run `archive add`, `graphics render` and the like during a narration build. A fix was proposed, but not started.
- **Bar charts can't show negative values.** That's why the Festinger results were shown as text.
- **The Met API rate-limits** (403) after rapid searches. Wait a minute and retry.

**Other**
- A friend gets a **404 on the GitHub repo** because it's private. Invite them in GitHub → Settings → Collaborators; their GitHub username is needed.

---

## 6. Useful facts about this Mac's setup

- **Python:** `.venv`, Python 3.14, Intel Mac.
- **Voicebox app:** must be running for narration (http://127.0.0.1:17493).
- **FFmpeg:** from MacPorts (`/opt/local/bin/ffmpeg`).
- **Background removal:** the U²-Net model is at `models/u2net/u2net.onnx` (176 MB, not in git). It runs through OpenCV, because rembg won't install on this Mac.
- **Tests:** `.venv/bin/pytest -q` (all passing at the last commit). After schema changes, run `.venv/bin/pipeline schema export`.
- **Claude's saved notes** from the old account (they don't move to a new account):
  - archival videos use the Reckoner voice with `--humanize`, not "sage";
  - don't change the voice (speed, tone or processing); improve the script and visuals instead.
