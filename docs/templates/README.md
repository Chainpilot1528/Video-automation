# Template bank

Reusable scene designs in the house look (black canvas, cream line art, red glow on key words).
Build a visual plan with `reckoning_pipeline.templates.Plan` and the functions in `templates/bank.py`.
Preview any of them with `pipeline templates preview <name>`; rebuild this page with `pipeline templates gallery`.

![All templates](contact-sheet.png)

## People

**01. Two figures, same start** (`two_figures`) [preview](two_figures.mp4)  
Two figures on one line, with labels that appear as spoken.  
`two_figures(t, labels=(), ground_label="day one")`

**02. Crowd audience** (`crowd_audience`) [preview](crowd_audience.mp4)  
Two equal figures; one gains a big audience, the other a couple of people.  
`crowd_audience(t, hot_label=("popular playlist", 1.0), crowd_time=2.0, cold_time=5.0, cold_caption=("just as talented", 6.0))`

**03. Survivor crowd** (`survivor_crowd`) [preview](survivor_crowd.mp4)  
A crowd of outlines; only a few light up: the ones we hear about.  
`survivor_crowd(t, reveal_time, top="the ones who won", bottom=None, survivors=(3, 14, 27, 38, 45))`

**04. Head with thoughts** (`head_thoughts`) [preview](head_thoughts.mp4)  
A head in profile with inner-voice lines drifting inside it; one glows red.  
`head_thoughts(t, thoughts, hot=1, caption=None)`

**05. System rings and arrows** (`system_rings`) [preview](system_rings.mp4)  
A figure inside dashed rings; effort arrows hit the outer ring.  
`system_rings(t, line=("Effort operates inside a system.", 4.0, "inside a system."), label="the system")`

**06. Control rings** (`control_rings`) [preview](control_rings.mp4)  
A figure at the centre of three rings (control, influence, none), with labelled nodes.  
`control_rings(t, nodes, captions)`

## Curves

**07. Diverging paths** (`diverging_paths`) [preview](diverging_paths.mp4)  
Two lines start together and split: one rises, one sags (red).  
`diverging_paths(t, dur=2.6, start_label="day one", end_label="five years later", top=None, bottom=None)`

**08. Compounding curve** (`compounding_curve`) [preview](compounding_curve.mp4)  
An exponential curve draws on, with a big number for where it ends.  
`compounding_curve(t, rate=1.01, periods=365, label="1.01 ^ 365", value_text="37.8×", value_time=None, dur=4.2)`

**09. Up vs down curves** (`up_vs_down`) [preview](up_vs_down.mp4)  
The same small rate up and down: one curve soars, the red one decays.  
`up_vs_down(t, up_rate=1.01, down_rate=0.99, periods=365, label="0.99 ^ 365", value_text="2.6%", value_time=None, note=None)`

**10. Effort vs reward gap** (`effort_gap`) [preview](effort_gap.mp4)  
Effort climbs steadily while reward (red) stays flat, then jumps late.  
`effort_gap(t, start_label="start", end_label=("meaningful feedback", 2.5))`

**11. Slow start or dead end** (`fork_curves`) [preview](fork_curves.mp4)  
Two lines identical at first; one finally rises, one never does. Which is yours?  
`fork_curves(t, top=("a slow start", 3.0), bottom=("a genuinely poor strategy", 2.0), question=("Which one is it?", 4.0))`

**12. Staircase of good moves** (`staircase`) [preview](staircase.mp4)  
Bars rise step by step; the last one is red.  
`staircase(t, steps=8, caption=("each good move gives the next a better chance", 4.0, "a better chance"), dur=5.0)`

## Data

**13. Bell curve bars** (`bell_curve`) [preview](bell_curve.mp4)  
A bell curve of bars, with captions under its tails and middle.  
`bell_curve(t, title="a bell curve", captions=())`

**14. Bell vs power law** (`bell_vs_power`) [preview](bell_vs_power.mp4)  
Effort as a bell curve beside reward as a power law with a red top bar.  
`bell_vs_power(t, left="effort", right="reward", title=None, caption=None)`

**15. X out of 100** (`dot_grid`) [preview](dot_grid.mp4)  
100 dots; a share of them light up red while a counter counts up.  
`dot_grid(t, count=37, total=100, label="out of 100", caption=None, dur=4.0)`

**16. Funnel** (`funnel`) [preview](funnel.mp4)  
A funnel narrowing from many to one; the last one glows red. Survivorship and selection.  
`funnel(t, stages=(("1,000", 1.0), ("100", 2.6), ("10", 4.2), ("1", 5.8)), final=("the one we hear about", 7.0))`

**17. Big number counter** (`big_number`) [preview](big_number.mp4)  
One large figure counting up, with a label under it.  
`big_number(t, value=1000, label="rejections before the first yes", suffix="+", dur=3.0, steps=8, caption=None)`

**18. Scatter plot** (`scatter`) [preview](scatter.mp4)  
Dots for two measures against each other; one stands out in red.  
`scatter(t, points=None, highlight=None, x_label="talent", y_label="outcome", caption=None)`

**19. Dials** (`dials`) [preview](dials.mp4)  
A row of gauges whose needles swing to different levels; a red one keeps jittering.  
`dials(t, end, items, title="five forces")`

## Metaphors

**20. Snowball** (`snowball`) [preview](snowball.mp4)  
A small ball rolls down a slope, grows and spins, then turns red with a ripple.  
`snowball(t, end, roll_end=None, title=("cumulative advantage", "advantage"), sub=None, name=None, credit=None)`

**21. Luck scales** (`luck_scales`) [preview](luck_scales.mp4)  
A balance tips one way, then the other, then settles level with a ripple.  
`luck_scales(t, end, tips, left="entirely earned", right="entirely chance", headlines=("all effort…", "…or all luck?", "Both are convenient. Neither is useful."), closing=("the truth sits in the middle", "in the middle"))`

**22. Survivorship bomber** (`bomber_hits`) [preview](bomber_hits.mp4)  
A bomber draws itself; red hits appear where returning planes were struck.  
`bomber_hits(t, title=("survivorship bias", 0.6, "bias"), caption="the planes that came back")`

**23. Bomber: the missing planes** (`bomber_unseen`) [preview](bomber_unseen.mp4)  
The hit bomber beside a statement; dashed red rings mark where the lost planes were hit.  
`bomber_unseen(t, statement=("Looking only at winners makes the strategy look more reliable than it was.", "more reliable than it was."), caption="no holes here: those planes never came back")`

**24. Sisyphus boulder** (`sisyphus`) [preview](sisyphus.mp4)  
A figure pushes a boulder up a slope; it rolls back; he tries again.  
`sisyphus(t, end, title=("Persistence is not automatically virtuous.", "not automatically virtuous."), caption=None)`

**25. New route, ramp and flag** (`new_route`) [preview](new_route.mp4)  
A gentler red ramp draws on; figure and boulder climb it to a flag.  
`new_route(t, end, lead="the useful skill: separate the goal from the current method", line=None, quote_=None)`

**26. Gates with a spark** (`four_gates`) [preview](four_gates.mp4)  
A red spark (talent) waits at each gate until it opens, then reaches the reward.  
`four_gates(t, end, gates, title="The market doesn"t reward talent alone.", start_label="talent", end_label="reward", closing=("It rewards talent combined with all four.", "all four."))`

**27. Progress bars and door** (`progress_door`) [preview](progress_door.mp4)  
Progress bars fill past an 'enough' line; the result's door stays shut with a red ?  
`progress_door(t, rows, title=("Do enough, and the result appears?", "appears?"), door_label="the result appears")`

**28. Whole-story ring** (`whole_story_ring`) [preview](whole_story_ring.mp4)  
Small icons shrink to the top while a dashed circle draws around 'the whole story'.  
`whole_story_ring(t, icons=("worker", "clock", "network", "die"), ring_time=None, inner=("the whole story", "whole story"), line=("Sometimes those explanations are right.", None), punch=("But not the whole story.", "whole story."))`

**29. Cycle loop** (`cycle_loop`) [preview](cycle_loop.mp4)  
Steps on a ring; a red spark circles them, faster each lap. Feedback loops, habits, spirals.  
`cycle_loop(t, end, steps=("effort", "feedback", "audience", "better work"), laps=3.0, caption=None)`

**30. Plato's cave** (`cave_wall`) [preview](cave_wall.mp4)  
The cave in section: a fire, chained prisoners, shadows gliding across the lit wall.  
`cave_wall(t, end, fire_label=("the fire", 2.0), prisoners_label=("the prisoners", 3.0), wall_label=("the wall", 4.0), line=None)`

**31. Feed as the cave wall** (`feed_wall`) [preview](feed_wall.mp4)  
A phone glows like a fire; posts scroll up its screen and one turns red.  
`feed_wall(t, end, hot=3, step=1.4, title=None, notes=(), caption=None)`

**32. A shadow gathering likes** (`liked_shadow`) [preview](liked_shadow.mp4)  
One shadow on the lit wall gathers hearts as a like counter climbs.  
`liked_shadow(t, count=48000, label="likes", line=("Popularity is not proof.", 6.5, "not proof."), dur=4.0, hearts=12)`

**33. Leaving the cave** (`leave_cave`) [preview](leave_cave.mp4)  
A figure walks from the prisoners to the cave mouth; the daylight beyond slowly grows.  
`leave_cave(t, end, lead=None, line=None)`

**34. Return to the cave** (`return_to_cave`) [preview](return_to_cave.mp4)  
The freed figure walks back in from the light; the prisoners keep facing the wall.  
`return_to_cave(t, end, reply=None, line=None)`

**35. Named chain links** (`chain_links`) [preview](chain_links.mp4)  
A chain draws across the frame, one named link at a time; the last glows red.  
`chain_links(t, links, title=None, closing=None)`

## Shadows

**36. Shadow play** (`shadow_scene`) [preview](shadow_scene.mp4)  
Soft shadows on a flickering, firelit cave wall, with a line at its foot.  
`shadow_scene(t, shadows, line=None, hearts=None)`

**37. Shadow with likes** (`shadow_likes`) [preview](shadow_likes.mp4)  
A shadow lifts a phone; heart-shaped shadows float up from it.  
`shadow_likes(t, line=("The most convincing shadow is the one you already believe.", 5.6, "already believe."), hearts=7, hearts_time=None)`

**38. Shadow crowd applauding** (`shadow_crowd`) [preview](shadow_crowd.mp4)  
One shadow with a phone; a crowd rises beside it, bobbing, sending up hearts.  
`shadow_crowd(t, end, crowd_time=None, line=("Popularity is not proof.", 6.0, "not proof."))`

**39. Chains settle on a shadow** (`shadow_chains`) [preview](shadow_chains.mp4)  
Chain shadows settle across a figure one by one, each named below; the last is red.  
`shadow_chains(t, chains, title=("Same cave. Different chains.", None, "Different chains."), line=None)`

**40. Lines on the wall** (`shadow_title`) [preview](shadow_title.mp4)  
One to three key lines in the dark centre of the firelit wall.  
`shadow_title(t, items, gap=0.1)`

**41. Feed to shadow (reveal)** (`shadow_reveal`) [preview](shadow_reveal.mp4)  
The feed fills the screen, becomes a phone-shaped shadow, and the camera pulls back to the cave and its prisoners.  
`shadow_reveal(t, end, cut=None, line=("It was a shadow all along.", None, "shadow"), pull=3.8, zoom=2.4)`

## Lists

**42. Icon row** (`icon_row`) [preview](icon_row.mp4)  
A heading, then a row of icons with labels, each drawn as it's named.  
`icon_row(t, items, title=None)`

**43. Icons with captions** (`icon_columns`) [preview](icon_columns.mp4)  
Up to four columns: an icon, a name and a short caption each.  
`icon_columns(t, items)`

**44. Hub and spokes** (`hub_and_spokes`) [preview](hub_and_spokes.mp4)  
A figure with curved spokes out to icon badges (forces); a red one for chance.  
`hub_and_spokes(t, items, title=("Success isn"t simply a reward for effort.", "effort."))`

**45. Icon question list** (`icon_questions`) [preview](icon_questions.mp4)  
A stack of questions, each with an icon on its left.  
`icon_questions(t, items)`

**46. Arrow rows (reframe)** (`arrow_rows`) [preview](arrow_rows.mp4)  
Old questions on the left, arrows, and better ones on the right.  
`arrow_rows(t, rows)`

**47. Feedback loop list** (`feedback_list`) [preview](feedback_list.mp4)  
A figure in a ring beside a growing list of what feeds back, ending in a red line.  
`feedback_list(t, items, ring_time=None, closing=("…which reaches even more people.", None, "even more people."))`

**48. Checklist** (`checklist`) [preview](checklist.mp4)  
Items tick (or cross) themselves as they're read.  
`checklist(t, items, title=None)`

**49. Principle tiles** (`principle_tiles`) [preview](principle_tiles.mp4)  
Up to four numbered tiles, each with its own small animation.  
`principle_tiles(t, end, tiles)`

**50. Progress vignettes** (`progress_vignettes`) [preview](progress_vignettes.mp4)  
Three small scenes: a tower being built, a jar filling, a path hitting a wall.  
`progress_vignettes(t, items, lead="Sometimes you are…", closing=None)`

**51. Decision tree** (`decision_tree`) [preview](decision_tree.mp4)  
One choice splits into branches; the path taken glows red.  
`decision_tree(t, root=("I want to do this", 0.5), branches=(("try it", 2.0), ("wait", 2.0)), leaves=(("learn fast", 4.0), ("fail cheap", 4.0), ("still waiting", 5.5), ("still waiting", 5.5)), chosen=(0, 0))`

**52. Life timeline** (`life_timeline`) [preview](life_timeline.mp4)  
A line of years; moments pop up above and below it, the key one in red.  
`life_timeline(t, events)`

## Text

**53. Statement lines** (`statement_stack`) [preview](statement_stack.mp4)  
One to four key lines stacked in the centre, each appearing when spoken.  
`statement_stack(t, items, y0=0.36)`

**54. Key quote** (`quote_reveal`) [preview](quote_reveal.mp4)  
A ledger quotation revealed phrase by phrase as it is read, with a small lead-in line.  
`quote_reveal(t, quote_text, highlight, claim_id, start=None, lead=None, y=0.5)`

**55. Myth vs fact** (`myth_vs_fact`) [preview](myth_vs_fact.mp4)  
A claim is struck through in red; the truth writes in underneath.  
`myth_vs_fact(t, myth, fact, strike_time=None, fact_time=None, fact_highlight="")`

**56. Definition card** (`definition_card`) [preview](definition_card.mp4)  
A term set like a dictionary entry: word, part of speech, definition.  
`definition_card(t, term, definition, part="noun", def_time=None, example=None)`

**57. Venn diagram** (`venn`) [preview](venn.mp4)  
Two circles slide together; the overlap is named in red.  
`venn(t, left=("talent", 0.6), right=("luck", 1.0), overlap=("success", 3.0), merge_time=None)`

## Story

**58. Footage with bold text** (`footage_caption`) [preview](footage_caption.mp4)  
A clip fills the frame with a slow push; bold captions with a red highlight. Needs: footage.  
`footage_caption(t, asset_id, line, second=None)`

**59. Split screen** (`split_screen`) [preview](split_screen.mp4)  
Two clips side by side, labelled, each with its own bold caption. Needs: footage, footage-b.  
`split_screen(t, left_asset, right_asset, left=("a", ("Launched in a boom.", 1.0, "")), right=("b", ("Launched in a bust.", 2.5, "bust.")))`

**60. Archive page zoom** (`document_zoom`) [preview](document_zoom.mp4)  
The camera drifts across an archive page; a red frame marks the key line; a bold caption follows. Needs: document.  
`document_zoom(t, asset_id, box=(0.5, 0.3, 0.6, 0.12), line=("Rejected. Nine times.", 4.5, "Nine times."), source=None)`

## Structure

**61. End card** (`end_card`) [preview](end_card.mp4)  
A figure walks into frame and stops; the channel name and a closing line appear.  
`end_card(t, title="Reckoning Self", line="Field studies in the psychology of being human.", prompt="subscribe for the next study")`

**62. Cold-open question** (`hook_question`) [preview](hook_question.mp4)  
A single question on black, with a red word and a slow pulse behind it.  
`hook_question(t, question="Why do most people never make it?", highlight="never make it?")`

**63. Chapter marker** (`chapter_marker`) [preview](chapter_marker.mp4)  
A small, quiet chapter number and name in the corner, drawn on a short rule.  
`chapter_marker(t, number="03", name="the problem of luck", end=None)`

## Descent

**64. Descent: cold open** (`descent_open`) [preview](descent_open.mp4)  
A moving painting or clip, a warm light leak, and one line typed on in small bold capitals. Needs: painting.  
`descent_open(t, asset_id, line=("Every night, something extraordinary happens.", 1.0, ""), clip=False)`

**65. Descent: level card** (`descent_level`) [preview](descent_level.mp4)  
A full-frame level card: LEVEL N above a big title, over a painting slowly turning and sinking away. Needs: painting.  
`descent_level(t, asset_id, number=1, title="the first level", sub=None, clip=False)`

**66. Descent: key line** (`descent_keyline`) [preview](descent_keyline.mp4)  
A painting or clip pushed back into the dark, with the line that matters typed on in the middle. Needs: painting.  
`descent_keyline(t, asset_id, line=("It doesn"t feel like an excuse. It feels like logic.", 0.6, "logic."), clip=False)`

**67. Descent: thinker card** (`descent_thinker`) [preview](descent_thinker.mp4)  
A gold-framed portrait slides in over the moving background, with the thinker's name in capitals. Needs: painting, portrait.  
`descent_thinker(t, background_id, portrait_id, name="Leon Festinger", note=None, clip=False)`

**68. Descent: double exposure** (`descent_double`) [preview](descent_double.mp4)  
Two pictures over each other, drifting opposite ways, with a light leak: a dreamlike in-between. Needs: painting, painting-b.  
`descent_double(t, first_id, second_id, line=None, first_clip=False, second_clip=False)`

**69. Descent: burst** (`descent_burst`) [preview](descent_burst.mp4)  
A burst of fast cuts, a new picture every fraction of a second, for a turning point or a level change. Needs: painting, painting-b, footage.  
`descent_burst(t, items, every=0.22, line=None)`

