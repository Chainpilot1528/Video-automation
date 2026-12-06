# Build plan: "Who Do Institutions Really Serve?"

**Look:** Paper & Signal, from the Video Editing Bible, Vol. 01. The approved prototype is in `prototype/frames/`, 22 frames.
**Source:** the Substack essay of 16 Nov 2026. It runs about 2,900 words.
**Voice:** the aant clone with the approved settings and the 6% faster version, unchanged.
**Pictures:** free and public-domain only. The 21 we have so far are in `assets/sources.json`.

You approve the work at four checkpoints: **① script → ② beat sheet → ③ preview → ④ master.** Nothing goes past a checkpoint without your go-ahead.

---

## Decisions for you before step 1

| # | Question | My recommendation |
|---|---|---|
| 1 | **Length.** Read in full at our pace (139 wpm), the essay runs about 21 minutes. | **Cut to about 1,700 words, around 12½ minutes.** That's inside the bible's 8–14 minute range. Most of the cut is repetition; the three cases and the tree stay. |
| 2 | **Frame rate.** The bible says 25 fps. Our videos have been 30 fps. | **25 fps**, as the bible says. It changes nothing you'll notice. |
| 3 | **Upload size.** The bible says to upload 4K (§12.4). Our last master was 2K. | **Render 2K, then upscale to 4K on export.** YouTube gives 4K uploads a better encode on TVs, and the render time stays reasonable. |
| 4 | **Goodhart's law.** The famous wording isn't Goodhart's own. It's Marilyn Strathern's 1997 phrasing of his 1975 idea. | **Say so on screen**: the stamp reads "Goodhart, 1975 · wording by Strathern, 1997". It's an honest detail that fits our Limit Beat rule. |

---

## Step 1: script (checkpoint ①)

1. Adapt the essay into narration of about 1,700 words. Spoken rhythm, the same argument, the same order:
   - cold open (the "what would we lose?" question)
   - 01 The waiting room
   - 02 The old machine (India)
   - 03 The system can't be wrong (Post Office)
   - 04 The number game (VA, Goodhart)
   - 05 Nobody decided (incentives, the tree)
   - the honest part
   - 06 The question
2. Mark every line with its module (`[M1]`, `[M6]`, `[SIG]`…), following the bible's §12.2 shorthand.
3. Check every claim against its source and add it to the research ledger:
   - Sharma, *Organisation Through Neglect* (CPR, 2023)
   - the CCRC's "largest series of wrongful convictions"
   - more than 700 prosecutions
   - the Post Office (Horizon System) Offences Act 2024
   - the VA OIG Phoenix review (2014)
   - Goodhart and Strathern
4. Write the Limit Beat in our own words. It must not contradict the title.
5. Run `pipeline script retention`, which checks the hook by 0:30, a re-hook at least every 90 s and plate pacing.
6. **You approve the script.**

## Step 2: voice

1. `tools/narrate.py` with the aant clone (temperature 0.4, raw output), then the `faster` step (+6%).
2. Run `scan_takes.py` and `fix_takes.py` for any garbled takes.
3. Run `narration import` and `narration build` to get per-phrase timings, which every visual is pinned to.

## Step 3: renderer, the Paper & Signal theme (built alongside step 2)

A third theme, `"theme": "signal"`, alongside `descent` and `editorial`, saved in the template bank as **"Paper & Signal"** (`signal_*`). Each piece is checked with `templates preview` before any video work.

| Piece | Bible | How |
|---|---|---|
| Palette and fonts | §3 | Paper 2, Ink, Ink 60, Line, Signal; Big Shoulders Display and Source Serif 4 (already downloaded, OFL) |
| Ledger Rule, wordmark, plate index | §3.3 | A shape drawn on every card, except the cold open and the big slam |
| Blur reveal, word by word | §7.2 | Each word fades and un-blurs from 18 px to 0 as it is spoken |
| Reckoning Mark | §7.6 | 6–8 stroke variants (underline, circle, strike, tick, bracket) drawn on in 10–12 frames |
| Source Stamp | sig. 3 | Lower third: a name in Source Serif 600, the rest in italic, a red tick |
| Window on Paper (M8) | §6 | Rounded corners (24 px), a 1 px Line border, a soft shadow, a 92→100% scale-in |
| Signal Pass | §7.7 | ffmpeg `colorhold` on reds: the shot drops to black and white over 6 frames and only the reds stay |
| Numeral Slam (M6) | §6 | A count-up for numbers under 1,000, then a 108→100% settle |
| Word Swap (M11) | §7.3 | The outgoing word slides and blurs out while the new one slides in |
| Paper Proof (M14) | §6 | A tilted sheet drifting, with a highlighter stroke drawing on |
| Reading Room (M3) | §6 | The Senate Reading Room still with a screen added; three framings, a cut every 8–15 s |
| The Pill, end card (M15) | §6 | "SOURCES IN THE DESCRIPTION"; the end card with the two end-screen areas left empty |
| Grade and grain | §9 | The base look on all footage (saturation −15%, shadows lifted to Ink, warm highlights) and 2–3% grain over everything |

Tests are added for each piece. The existing themes stay untouched.

## Step 4: beat sheet and pictures (checkpoint ②)

1. Write `tools/visuals_signal.py`, the whole video as beats, each pinned to the phrase it sits under.
2. **Pace.** The bible wants an average shot of 2.5–3.5 s, far faster than our last videos (about 8 s). For 12½ minutes that means about **220–280 beats**:
   - roughly half are cards, diagrams and marks we draw;
   - the other half are pictures and clips, about **60–80 different ones**. We have 21.
3. **Sourcing:**
   - More public-domain archive photos (Commons, the Met).
   - Real title pages for the Paper Proofs: the CPR open PDF, the VA OIG report cover (US government, public domain) and the CCRC page.
   - Larger copies of the pictures we already have.
   - **Free Pexels clips** for the modern beats: forms, queues, stamps, hospital corridors, phones, screens.
   - Every file is logged in `sources.json` and the asset registry.
4. Check the pace with `pipeline visuals pace`, updated for this video's tighter targets.
5. **You approve the beat sheet** before anything is rendered.

## Step 5: music and sound

- **Music:** original beds from `music/compose.py`. Minimal piano for the setup and close, a low pulse for the "machine" plates, and nothing under the first line of the Limit Beat or before each plate's key reveal. A new track at each plate boundary.
- **Sound effects, made in code** (so we own them outright): paper slide, marker stroke, pencil tick, a soft thud, page turn, library room tone. All kept low ("felt, not heard").
- **Mix:** −14 LUFS, −1 dBTP, music −20 to −24 dB under the voice.

## Step 6: preview (checkpoint ③)

`render preview` at 960×540. You watch it and give notes, and we change the script, beats or timing until you're happy.

## Step 7: master and release (checkpoint ④)

1. `render master` at 2K, upscaled to 4K for upload. We also keep a version with no text burnt in, for Shorts and later re-edits.
2. **QC:**
   - The bible's §13 checklist: all six signatures present, Signal on no more than 10% of any frame, text inside title safe and at least 48 px, no more than three flashes a second.
   - Our checks: `qa posting`, plus the mute, eyes-closed, stranger and rights tests.
3. **Metadata (bible §14):**
   - Title "Who Do Institutions Really Serve?" (33 characters).
   - Thumbnail T3 (~~SERVE~~ SURVIVE), with an alternative T1 for Test & Compare.
   - Description with sources, chapter times and footage credits.
   - Pinned comment: the closing question.
4. **Shorts:** 2–3 vertical cut-downs, from the cold open and the Post Office plate.

---

## Risks

- **Volume of pictures.** 60–80 pictures at the bible's pace is the biggest job. Wikimedia rate-limits us, and the Art Institute of Chicago blocks downloads. Pexels clips fill the gaps.
- **Renderer work.** Step 3 is new code: probably the longest step, but reusable for every Paper & Signal video afterwards.
- **Faces.** The Post Office and VA cases show no real victims or staff. They use archive pictures, documents, numbers and Source Stamps instead.
