#!/usr/bin/env bash
# Rights clearances, approvals and QA waivers for "You Might Not Be Who You Think You Are".
# Prepared 2026-11-25 from a frame-by-frame look at every clip and picture; run it only if you agree.
#
#   bash projects/you-might-not-be-who-you-think-you-are/tools/approve-rights.sh "Your Name"
#   bash projects/you-might-not-be-who-you-think-you-are/tools/approve-rights.sh "Your Name" --include-narration
#
# Narration is left out unless you pass --include-narration: the voice was made with Coqui XTTS v2, whose
# model licence (Coqui Public Model License) only allows non-commercial use. Decide that one yourself.
set -euo pipefail
cd "$(dirname "$0")/../../.."

NAME="${1:?usage: approve-rights.sh \"Your Name\" [--include-narration]}"
NARRATION="${2:-}"
P=projects/you-might-not-be-who-you-think-you-are
CHECK=(.venv/bin/pipeline assets checklist "$P")
REVIEW=(.venv/bin/pipeline assets review "$P")

# --- clips (Pexels License) -------------------------------------------------------------------------------
PX="Pexels stock footage under the Pexels License; shown in a neutral context, not in a bad light, no endorsement implied"
for a in clip-breathing clip-mirrors clip-waking; do        # faces visible
  "${CHECK[@]}" "$a" --people yes --people-clearance "$PX" --trademarks no --trademark-notes "None visible" --derivatives yes
done
for a in clip-candle clip-curtain-light clip-filmstrip clip-heart-monitor clip-ink-water clip-mountain-clouds \
         clip-old-photos clip-phone-message clip-star-trails; do   # hands / back of head only, or no people
  "${CHECK[@]}" "$a" --people no --people-clearance "No identifiable faces" --trademarks no --trademark-notes "None visible" --derivatives yes
done
"${CHECK[@]}" clip-kettle-steam --people no --people-clearance "No people" --trademarks yes \
  --trademark-notes "Small brand wordmark on the kettle is incidental; not named, featured or implied to endorse anything" --derivatives yes

# --- pictures (Wikimedia Commons: public domain, CC0, CC BY, CC BY-SA) ------------------------------------
HIST="Historical work over 100 years old; the people shown are long deceased or artistic depictions, so no release is needed"
for a in pic-bridge-tower-to-tower pic-bridge-tower pic-einthoven-ecg pic-fludd-oculus pic-lebrun-anger-fear \
         pic-lebrun-fear pic-lebrun-passion pic-photo-child pic-photo-mother-child pic-varma-shankara; do
  "${CHECK[@]}" "$a" --people yes --people-clearance "$HIST" --trademarks no --trademark-notes "None" --derivatives yes
done
for a in pic-xray-hand pic-tf-sudden-fright pic-tf-vague-religious pic-tf-colour-chart pic-tf-plate-0007 \
         pic-cajal-purkinje pic-cajal-cerebellum pic-taittiriya-palm-leaf pic-klint-childhood pic-klint-youth \
         pic-klint-adulthood pic-klint-old-age pic-klint-evolution pic-adyar-library pic-tf-music-gounod \
         pic-tf-selfish-affection pic-tf-form10 pic-tf-form25 pic-tf-form30 pic-tf-street-accident; do
  "${CHECK[@]}" "$a" --people no --people-clearance "No identifiable people" --trademarks no --trademark-notes "None" --derivatives yes
done

# --- music (composed in code by the pipeline, no samples) ---------------------------------------------------
"${CHECK[@]}" music-glass --people no --people-clearance "Audio only" --trademarks no --trademark-notes "Audio only" \
  --derivatives yes --platform-cleared yes

# --- approvals ----------------------------------------------------------------------------------------------
APPROVE=(clip-breathing clip-candle clip-curtain-light clip-filmstrip clip-heart-monitor clip-ink-water
  clip-kettle-steam clip-mirrors clip-mountain-clouds clip-old-photos clip-phone-message clip-star-trails clip-waking
  music-glass
  pic-adyar-library pic-bridge-tower pic-bridge-tower-to-tower pic-cajal-cerebellum pic-cajal-purkinje
  pic-einthoven-ecg pic-fludd-oculus pic-klint-adulthood pic-klint-childhood pic-klint-evolution pic-klint-old-age
  pic-klint-youth pic-lebrun-anger-fear pic-lebrun-fear pic-lebrun-passion pic-photo-child pic-photo-mother-child
  pic-taittiriya-palm-leaf pic-tf-colour-chart pic-tf-form10 pic-tf-form25 pic-tf-form30 pic-tf-music-gounod
  pic-tf-plate-0007 pic-tf-selfish-affection pic-tf-street-accident pic-tf-sudden-fright pic-tf-vague-religious
  pic-varma-shankara pic-xray-hand)
if [[ "$NARRATION" == "--include-narration" ]]; then
  APPROVE+=(narr-s01-cold-open narr-s02-vehicles narr-s03-physical narr-s04-astral narr-s05-mental narr-s06-causal
            narr-s07-sheaths narr-s08-science narr-s09-what-are-you)
fi
for a in "${APPROVE[@]}"; do "${REVIEW[@]}" "$a" --decision approve --by "$NAME"; done

# --- QA: rebuild the report, then waive the deliberate dark title cards and text holds ------------------------
.venv/bin/pipeline qa report "$P" || true
for s in 347.1s 369.1s 389.2s 636.9s; do
  .venv/bin/pipeline qa waive "$P" "picture.black@$s" --by "$NAME" \
    --rationale "Deliberate indigo title card from the Vellum look, with text on it; not a black frame" || true
done
for s in 190.0s 389.2s 445.3s 465.9s 487.1s 491.7s 513.0s 598.9s 636.9s; do
  .venv/bin/pipeline qa waive "$P" "picture.frozen@$s" --by "$NAME" \
    --rationale "Deliberate typographic hold while the line is spoken" || true
done
.venv/bin/pipeline qa report "$P"
