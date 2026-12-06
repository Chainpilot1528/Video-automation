# QA report: you-might-not-be-who-you-think-you-are (master_16x9)

**Verdict: NOT READY**: 9 blocker(s), 0 open warning(s).

- Generated: 2026-11-24T21:12:04+00:00 (pipeline 0.1.0)
- Render report: `reports/render-master_16x9-20261124T210058Z.json`
- Video: `/Users/nikhiltalla/Desktop/Video/projects/you-might-not-be-who-you-think-you-are/renders/master_16x9/you-might-not-be-who-you-think-you-are-master_16x9-873111323b3d.mp4`
- Duration 688.23 s; loudness -14.4 LUFS; true peak -1.5 dBTP; range 3.4 LU

## Blockers (must be fixed)

- `rights.asset.unapproved_in_use` **narr-s01-cold-open**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s02-vehicles**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s03-physical**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s04-astral**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s05-mental**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s06-causal**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s07-sheaths**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s08-science**: rights recorded; ready for human review
- `rights.asset.unapproved_in_use` **narr-s09-what-are-you**: rights recorded; ready for human review

## Warnings (fix, or waive with a written reason)

- ~~`picture.black` **347.1s**: 1.4 s of near-black picture (may be a deliberate dark shot or fade)~~ (waived by Nikhil Talla: Deliberate indigo title card from the Vellum look, with text on it; not a black frame)
- ~~`picture.black` **369.1s**: 1.9 s of near-black picture (may be a deliberate dark shot or fade)~~ (waived by Nikhil Talla: Deliberate indigo title card from the Vellum look, with text on it; not a black frame)
- ~~`picture.black` **389.2s**: 6.8 s of near-black picture (may be a deliberate dark shot or fade)~~ (waived by Nikhil Talla: Deliberate indigo title card from the Vellum look, with text on it; not a black frame)
- ~~`picture.black` **636.9s**: 5.5 s of near-black picture (may be a deliberate dark shot or fade)~~ (waived by Nikhil Talla: Deliberate indigo title card from the Vellum look, with text on it; not a black frame)
- ~~`picture.frozen` **190.0s**: 6.5 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **389.2s**: 4.2 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **445.3s**: 4.5 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **465.9s**: 5.0 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **487.1s**: 4.6 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **491.7s**: 5.8 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **513.0s**: 4.4 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **598.9s**: 5.2 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)
- ~~`picture.frozen` **636.9s**: 5.5 s with no visible change (may be a deliberate still shot)~~ (waived by Nikhil Talla: Deliberate typographic hold while the line is spoken)

## Human review checklist

Automated checks can't judge these. Review the video yourself, then sign off.

**Script**

- [ ] Opens with a compelling question
- [ ] Has a clear thesis
- [ ] Every factual claim is supported by its sources
- [ ] Presents counter-evidence where it exists
- [ ] States uncertainty honestly
- [ ] Every section advances the argument

**Visuals**

- [ ] Each visual communicates the intended idea
- [ ] No visual implies evidence that doesn't exist
- [ ] Text and graphics are legible on a phone
- [ ] Reconstructions and generated images are labelled
- [ ] Rights and credits are recorded for every visual

**Final video**

- [ ] The opening is engaging but not misleading
- [ ] Narration and visuals are in sync
- [ ] Names, dates, numbers and captions are correct
- [ ] The voice is clear over the music
- [ ] No awkward gaps or repetitive visuals
- [ ] The ending resolves the question or says what remains unknown
- [ ] Credits and the source list are ready for the description

## Sign-off

When there are no blockers, every warning is fixed or waived, and the checklist is done:

```bash
pipeline qa signoff <project> --by NAME --checklist-done
```

Sign-off marks the project `publication_ready`. **Publishing is always manual.**
