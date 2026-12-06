"""The beat sheet for "Who Do Institutions Really Serve?" in Paper & Signal (theme "signal").

Every beat is pinned to the phrase it sits under (narration timings from reports/narration.json), so the pictures cut
on the voice. Pictures: assets/sources.json (public domain / CC0) and free Pexels clips (assets/registry.json).

    .venv/bin/python projects/who-do-institutions-really-serve/tools/visuals_signal.py
"""
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parents[1] / "src"))
from reckoning_pipeline.templates.bank import (_sig_mark, _sig_pic, _sig_rule, _sig_stamp, signal_bars,  # noqa: E402
                                               signal_card, signal_end, signal_ident, signal_ink_card, signal_layers, signal_limit,
                                               signal_montage, signal_numeral, signal_pass, signal_plate,
                                               signal_reading_room, signal_split, signal_window, signal_word_swap)
from reckoning_pipeline.templates.kit import shape, text  # noqa: E402
from reckoning_pipeline.templates.signal_sheet import SignalSheet, is_clip  # noqa: E402

INDEX = {"s02-waiting-room": 1, "s03-old-machine": 2, "s04-cant-be-wrong": 3, "s05-number-game": 4,
         "s06-nobody-decided": 5, "s08-question": 6}
sheet = SignalSheet(P, index=INDEX, lead=0.2)
plan, at, beat, F, card, montage, swap, ink = (sheet.plan, sheet.at, sheet.beat, sheet.F, sheet.card, sheet.montage,
                                               sheet.swap, sheet.ink)
clip = is_clip


# --- 00 · cold open (no Ledger Rule: it stays clean for impact) ---------------------------------------------
S = "s01-cold-open"
beat(S, None, "a village post office", lambda t: signal_pass(t, "arc-post-office-1809", drop=at(S, "The computer says") - t,
                                                             line=("a village post office in Hampshire, England", t + 0.2,
                                                                   "Hampshire")))
F(S, "The computer says", "clip-calculator", "the computer says: about £2,000 short", "£2,000",
  said="two thousand pounds short")
card(S, "She rings the Post Office", [("she followed the helpline's instructions. the shortfall", None)],
     ("DOUBLED", "The shortfall doubles"), mark="circle", rule=False,
     stamp="Jo Hamilton, witness statement · Post Office Horizon IT Inquiry")
card(S, "She's told she's the only", [("she's told she's the", None)], ("ONLY ONE", "only one having"), mark="strike",
     rule=False)
card(S, "So who was that system", [("so who do institutions", None)], ("REALLY SERVE?", "really serve"), mark="circle",
     rule=False)
beat(S, "Jo was one of more", "700+",
     lambda t: signal_numeral(t, 700, "+", "people the Post Office prosecuted", "Criminal Cases Review Commission",
                              dark=True, index=3))
card(S, "Hold on to her name", [("hold on to her", None)], ("NAME", "her name"), rule=False)
montage(S, "You've probably met", [("clip-form", "A FORM THAT CAN'T BE WRONG.", "A form that"),
                                   ("clip-stamping", "A RULE NOBODY CAN EXPLAIN.", "A rule nobody"),
                                   ("clip-queue", "A QUEUE FOR THE QUEUE.", "A queue that")])
card(S, "We build institutions", [("we build them to", None)], ("SERVE PEOPLE", "serve people"), rule=False)
card(S, "So why do people", [("so why do people so often end up", None)], ("SERVING THEM?", "serving them"), mark="circle",
     rule=False)
montage(S, "A district office in India", [("clip-paper-stack", "A DISTRICT OFFICE IN INDIA.", None),
                                          ("arc-savings-bank-1924", "A BRITISH POST OFFICE.", "A British post office"),
                                          ("art-gardner-armory-ward-1863", "AN AMERICAN VETERANS' HOSPITAL.", "An American veterans")])
beat(S, "Three places where", "the machinery kept running",
     lambda t: signal_pass(t, "arc-va-hospital-1940", drop=at(S, "and by the end") - t,
                           line=("three places where the machinery kept running", t + 0.2, "kept running")))
card(S, "and by the end", [("by the end, you'll see why", None)], ("NOBODY DECIDED", "nobody had to decide"), rule=False)
beat(S, "But first, somewhere", "ident", lambda t: signal_ident(t))
F(S, "a hospital waiting room", "clip-hospital-busy")

# --- 01 · the waiting room ------------------------------------------------------------------------------------
S = "s02-waiting-room"
beat(S, None, "Plate 01", lambda t: signal_plate(t, "arc-hospital-waiting-1946", 1, "THE WAITING ROOM",
                                                  "where the patient becomes an afterthought",
                                                  "Russell Lee, hospital waiting room, Kentucky, 1946 (US National Archives)"))
F(S, "You walk in expecting", "clip-hospital-counter")
card(S, "to do what it was built", [("you expect the hospital to", None)], ("LOOK AFTER PEOPLE", "look after people"))
beat(S, "Instead: registration", "registration, approvals, forms",
     lambda t: signal_window(t, "arc-dispensary-waiting-1946",
                             [("REGISTRATION.", at(S, "registration")), ("APPROVALS.", at(S, "Approvals")),
                              ("FORMS.", at(S, "Forms.")), ("ANOTHER DEPARTMENT.", at(S, "Another department"))],
                             note=("everyone following a procedure", at(S, "Everyone is following")), index=1))
F(S, "The hospital is working", "clip-stamping", "the hospital is working", "working")
F(S, "The reports are being written", "clip-typing")
card(S, "But somewhere in all", [("somewhere in all that activity,", None), ("the patient has become an", "the patient has become")],
     ("AFTERTHOUGHT", "an afterthought"))
F(S, "Not because the staff", "clip-hospital-busy", "many are doing their best in hard conditions", "doing their best",
  said="Many are doing")
ink(S, "The real question", [("Has the system made following the process", None, ""),
                             ("more important than the outcome?", "more important than the outcome", "the outcome")])
montage(S, "An institution can grow", [("arc-dead-letter-office", "GROW.", None), ("clip-press", "HIRE.", "hire,"),
                                       ("clip-typing", "DIGITISE.", "digitise"), ("arc-press-room-1899", "PUBLISH.", "publish glowing")])
F(S, "and still drift away", "arc-breadline-1932", "and still drift away from the people", "the people")
card(S, "So where do systems", [("so where do systems like this", None)], ("COME FROM?", "come from"), mark="circle")

# --- 02 · the old machine (India; no Indian pictures: paper, diagrams, generic clips) -------------------------
S = "s03-old-machine"
beat(S, None, "Plate 02", lambda t: signal_plate(t, "arc-file-cabinet-1892", 2, "THE OLD MACHINE",
                                                  "built to collect revenue, asked to deliver welfare",
                                                  "U.S. document cabinet, Office Specialty Mfg. Co. catalogue, 1892"))
F(S, "Then one day", "clip-press", "…and nobody redesigns the machine", "the machine", said="nobody redesigns")
card(S, "That, roughly, is the story", [("that's the story of a", None)], ("DISTRICT OFFICE", "a district office"))
montage(S, "Think about an ordinary citizen", [("clip-form", "A DOCUMENT CORRECTED.", None),
                                               ("clip-stamping", "A CERTIFICATE ISSUED.", "a certificate issued"),
                                               ("clip-queue", "A BENEFIT OWED.", "or a benefit")])
beat(S, "It can turn into", "offices, paperwork, visits",
     lambda t: signal_window(t, "clip-paper-stack", [("SEVERAL OFFICES.", at(S, "several offices")),
                                                     ("REPEATED PAPERWORK.", at(S, "repeated paperwork")),
                                                     ("VISITS THAT GO NOWHERE.", at(S, "and visits"))],
                             note=None, index=2, clip=True))
F(S, "That isn't everyone's", "clip-typing", "real progress putting services online", "real progress",
  said="India has made real progress")
card(S, "But why do these systems", [("why do these systems so often struggle to", None)],
     ("DELIVER?", "struggle to deliver"), mark="circle")
card(S, "In 2023, Rashmi Sharma", [("in 2023, at the Centre for Policy Research,", None)], ("RASHMI SHARMA", "Rashmi Sharma"),
     mark=None, stamp="Rashmi Sharma, Organisation Through Neglect · Centre for Policy Research, 2023")
card(S, "One historical detail", [("much of the district machinery has", None)], ("COLONIAL ROOTS", "colonial roots"),
     mark="circle")
beat(S, "grew up in a system", "built for revenue, order, control; duties layered on top",
     lambda t: signal_layers(t, base=("REVENUE · ORDER · CONTROL", "the district machinery, built under colonial rule",
                                      at(S, "collecting land revenue")),
                             layers=[("EDUCATION", at(S, "education,")), ("HEALTHCARE", at(S, "healthcare")),
                                     ("DEVELOPMENT", at(S, "development")), ("WELFARE", at(S, "welfare."))],
                             added="added after 1947", verdict=("never redesigned", at(S, "largely kept")), index=2,
                             stamp="Rashmi Sharma, The India Forum, 2022"))
swap(S, "Sharma's paper points", "problems in the", [("STRUCTURE", "the structure"), ("STAFFING", "the staffing"),
                                                     ("CULTURE", "organisational culture")],
     stamp="Rashmi Sharma, The India Forum, 2022")
montage(S, "So you can change the government", [("arc-hearing-1919", "NEW GOVERNMENT.", None),
                                                ("clip-calculator", "NEW POLICY.", "Announce a new policy"),
                                                ("clip-hospital-counter", "NEW PEOPLE.", "Appoint new people")])
card(S, "But if the incentives", [("but if the", None)], ("INCENTIVES", "incentives stay"), mark="circle")
F(S, "The names on the doors", "clip-queue", "the person standing outside often doesn't", "standing outside",
  said="The experience of the person")
beat(S, "Now back to Jo Hamilton", "a machine did something worse",
     lambda t: signal_pass(t, "arc-post-office-1809", drop=at(S, "something worse") - t,
                           line=("back to Jo Hamilton's post office", t + 0.2, "Jo Hamilton")))

# --- 03 · the system can't be wrong (Post Office) ------------------------------------------------------------
S = "s04-cant-be-wrong"
beat(S, None, "Plate 03", lambda t: signal_plate(t, "arc-savings-bank-1924", 3, "THE SYSTEM CAN'T BE WRONG",
                                                  "when the people it served had to prove it",
                                                  "Post Office Savings Bank, London, 1924"))
F(S, "For years, people who ran", "art-rowlandson-bow-street-1808", "accused of stealing from their own businesses",
  "stealing", said="were accused of stealing")
F(S, "Ordinary people", "clip-cash-count", "some had put their life savings in", "life savings", said="Some had put")
beat(S, "The Post Office had brought in", "Horizon, Fujitsu",
     lambda t: signal_window(t, "clip-typing", [("HORIZON.", at(S, "brought in Horizon")), ("BUILT BY FUJITSU.", at(S, "built by Fujitsu")),
                                                ("CASH. STOCK.", at(S, "how much cash"))],
                             note=("what every branch should hold", at(S, "every branch should hold")), strike_last=False,
                             index=3, clip=True))
F(S, "When the numbers didn't match", "clip-calculator", "make up the shortfall themselves", "shortfall",
  said="had to make up")
card(S, "But the software could", [("but the software could produce", None)], ("ERRORS", "produce errors"), mark="circle")
swap(S, "Sub-postmasters reported", "sub-postmasters", [("REPORTED", "reported discrepancies"), ("QUESTIONED", "They questioned"),
                                                        ("INSISTED", "They insisted")],
     ("the system was wrong.", "the system was wrong"))
F(S, "The Post Office kept treating", "clip-court", "the records became evidence against them", "against them")
beat(S, "the Post Office prosecuted", "700+",
     lambda t: signal_numeral(t, 700, "+", "sub-postmasters prosecuted", "Criminal Cases Review Commission", dark=True,
                              index=3))
swap(S, "Hundreds were convicted", "", [("CONVICTED", "Hundreds were convicted"), ("PRISON", "went to prison"),
                                        ("SAVINGS", "lost their savings"), ("LIVELIHOODS", "their livelihoods"),
                                        ("GOOD NAMES", "their good names")])
ink(S, "The Criminal Cases Review", [("the biggest single series of wrongful convictions", "the biggest single", "wrongful convictions"),
                                     ("in British legal history.", "in British legal history", "")],
    stamp="Criminal Cases Review Commission")
F(S, "And it didn't happen overnight", "clip-clock", "concerns were public by 2009", "2009",
  said="Concerns about Horizon")
montage(S, "It took a group", [("clip-court", "THE COURTS.", "through the courts"),
                               ("arc-press-room-1899", "JOURNALISTS.", "investigative journalists"),
                               ("clip-paper-stack", "YEARS OF LEGAL ACTION.", "years of legal action")])
F(S, "In 2024, a new law", "arc-house-post-office-committee-1913", "2024: a new law quashed the convictions", "quashed")
F(S, "Compensation is still", "arc-hearing-1919", "compensation: still argued over", "still argued")
swap(S, "Think about where they stood", "the organisation had", [("THE MONEY", "had the money"), ("THE DATA", "technical data"),
                                                                 ("THE LAWYERS", "the lawyers"), ("THE AUTHORITY", "the authority")])
beat(S, "And yet the people living", "who had to prove it",
     lambda t: signal_split(t, "arc-savings-bank-1924", question=("who had to prove it?", t + 0.1, "prove it"),
                            right=("THE SYSTEM IS WRONG.", at(S, "had to prove")), index=3))
beat(S, "That's the unsettling part", "self-preservation",
     lambda t: signal_pass(t, "art-rowlandson-bow-street-1808", drop=0.6,
                           line=("self-preservation rarely looks like a decision to harm", at(S, "Self-preservation"),
                                 "rarely")))
card(S, "More often, it looks", [("refusing to question something it has decided must be", None)], ("CORRECT", "must be correct"),
     mark="strike")
F(S, "Next, across the Atlantic", "arc-va-hospital-1940", "protecting the numbers", "the numbers",
  said="protecting the numbers")

# --- 04 · the number game (VA, Goodhart) -----------------------------------------------------------------------
S = "s05-number-game"
beat(S, None, "Plate 04", lambda t: signal_plate(t, "art-gardner-armory-ward-1863", 4, "THE NUMBER GAME",
                                                  "when the waiting list becomes the thing to manage",
                                                  "Alexander Gardner, Armory Square Hospital, Ward K, c. 1863 (The Met)"))
card(S, "The real one", [("the official wait: 24 days. the real one:", None)], ("115 DAYS", "a hundred and fifteen"),
     mark="circle", stamp="VA Office of Inspector General, interim report, May 2014")
F(S, "In 2014, the US", "clip-hospital-corridor")
F(S, "The patients were veterans", "arc-va-hospital-1940")
F(S, "At the VA hospital in Phoenix", "clip-clock", "unofficial waiting lists", "unofficial",
  said="unofficial waiting lists")
beat(S, "About seventeen hundred", "1,700",
     lambda t: signal_numeral(t, 1700, "", "veterans waiting, not on the official list",
                              "VA Office of Inspector General, interim report, May 2014", dark=False, index=4))
F(S, "Facilities were judged", "clip-calendar", "those figures mattered to management", "mattered", said="those figures mattered")
beat(S, "Phoenix had reported", "24 vs 115 days",
     lambda t: signal_bars(t, ("what Phoenix reported, and what was found", t + 0.1, "found"),
                           [("reported", 24, "days", at(S, "twenty-four days", 1)), ("found", 115, "days", at(S, "a hundred and fifteen", 1))],
                           gap=("the gap you live in", at(S, "a hundred and fifteen", 1) + 2.2),
                           stamp="VA Office of Inspector General, interim report, May 2014, p. 5", index=4))
card(S, "A number is supposed", [("a number is supposed to represent reality.", None), ("not", "Not replace")],
     ("REPLACE IT", "replace it"), mark="strike")
card(S, "There's a name for this", [("there's a name for this:", None)], ("GOODHART'S LAW", "Charles Goodhart"), mark=None,
     stamp="Charles Goodhart, economist, 1975")
ink(S, "When a measure becomes", [("“When a measure becomes a target,", None, ""),
                                  ("it ceases to be a good measure.”", "it ceases to be", "ceases")],
    stamp="Marilyn Strathern, 1997, generalising Goodhart")
F(S, "A school measures exam", "clip-exam", "a school measures exam scores", "exam scores")
F(S, "A company counts tasks", "clip-typing", "a company counts tasks completed", "tasks completed")
F(S, "A hospital measures waiting", "clip-hospital-busy", "a hospital measures waiting times", "waiting times")
beat(S, "It gets better at reporting", "exam scores / tasks / waiting times",
     lambda t: signal_word_swap(t, ("when a measure becomes a target,", t + 0.05),
                                [("EXAM SCORES", t + 0.3), ("TASKS DONE", t + 0.9), ("WAITING TIMES", t + 1.5)],
                                ("stop telling you the truth.", t + 2.3),
                                stamp="Goodhart, 1975 · wording by Marilyn Strathern, 1997", index=4))
card(S, "And the people the system", [("left living in", "left living in")], ("THE GAP", "the gap between"))
F(S, "So how do organisations", "arc-dead-letter-office", "the opposite of their purpose", "opposite",
  said="keep producing the opposite")

# --- 05 · nobody decided ----------------------------------------------------------------------------------------
S = "s06-nobody-decided"
beat(S, None, "Plate 05", lambda t: signal_plate(t, "arc-senate-reading-room", 5, "NOBODY DECIDED",
                                                  "how ordinary motives add up",
                                                  "Senate Reading Room, Library of Congress, c. 1900"))
beat(S, "They're made of people", "Reading Room: made of people",
     lambda t: signal_reading_room(t, "arc-senate-reading-room", "arc-hearing-1919", caption=("they're made of people", t + 0.3),
                                   screen_clip=False))
swap(S, "People who want to protect", "people who want", [("CAREERS", "protect their careers"),
                                                          ("NO EMBARRASSMENT", "avoid embarrassment"),
                                                          ("PROMOTION", "get promoted"), ("RECOGNITION", "be recognised")],
     ("ordinary motives.", "Ordinary motives"))
beat(S, "Imagine you're a manager", "Reading Room: a manager",
     lambda t: signal_reading_room(t, "arc-senate-reading-room", "clip-typing", caption=("imagine you're a manager", t + 0.3),
                                   screen_clip=True, framing=1.5))
card(S, "Fixing it means admitting", [("fixing it means", None)], ("ADMITTING IT", "admitting earlier"))
F(S, "It might mean conflict", "clip-paper-stack", "conflict with your bosses", "conflict")
F(S, "It could hurt your review", "clip-calendar", "it could hurt your review", "review")
beat(S, "You can raise it", "raise it / follow the process",
     lambda t: signal_split(t, "arc-dead-letter-office", question=("raise it… or keep following the process?", t + 0.1,
                                                                   "following the process"),
                            right=("FOLLOW THE PROCESS.", at(S, "keep following")), right_note="the safe choice",
                            left_stamp="Raise it: risk being tied to the failure", right_stamp="Follow it: nothing changes",
                            index=5))


def hundreds(t):
    many = at(S, "hundreds of people")
    marked = [i for i in range(40 * 14) if (i * 7919) % 23 == 0]
    return (_sig_rule(t, 5)
            + [text("one person, one sensible choice", "statement", 0.5, 0.22, 0.8, t + 0.1, color="dim"),
               shape("dotgrid", 0.5, 0.55, 0.03, 0.05, t + 0.2, grid=(1, 1), color="ink", fade_in=0.3, enter="none",
                     end=many),
               shape("dotgrid", 0.5, 0.55, 0.8, 0.5, many, grid=(40, 14), color="ink", fade_in=0.8, enter="none"),
               shape("dotgrid", 0.5, 0.55, 0.8, 0.5, many + 1.0, grid=(40, 14), color="accent", marked=marked,
                     only_marked=True, fade_in=0.8, enter="none"),
               text("year after year", "statement", 0.5, 0.88, 0.6, at(S, "year after year"), highlight="year after year")])


beat(S, "Now imagine hundreds", "hundreds of people", hundreds)
beat(S, "Nobody needs to sit in a room", "Reading Room: an empty committee room",
     lambda t: signal_reading_room(t, "arc-senate-reading-room", "arc-house-post-office-committee-1913",
                                   caption=("nobody needs to sit in a room", t + 0.3), screen_clip=False, framing=1.5))
card(S, "It emerges on its own", [("it emerges", None)], ("ON ITS OWN", "on its own"))
swap(S, "Over time, an institution gathers", "things to protect:", [("REPUTATION", "Its reputation"), ("AUTHORITY", "Its authority"),
                                                                    ("FUNDING", "Its funding")])
F(S, "There's nothing wrong with", "clip-hospital-lobby", "nothing wrong with wanting to survive", "survive")
card(S, "The problem starts when", [("the problem starts when survival stops being a means", None)], ("THE END", "becomes the end"),
     mark="circle")
F(S, "Think of a tree", "art-dahl-oak-winter", "its purpose isn't to protect its branches", "its branches",
  said="Its purpose isn't")
F(S, "If it pours everything", "clip-branches")
F(S, "and neglects its roots", "art-vangogh-tree-roots", "and neglects its roots", "roots")
F(S, "it can look impressive", "art-dahl-oak-winter", "…while it loses what keeps it alive", "keeps it alive",
  said="while it slowly loses", zoom=(1.08, 1.0))
ink(S, "And the most dangerous part", [("the most dangerous part:", None, ""),
                                       ("nobody has to decide for this to happen.", "nobody has to decide", "nobody")])
F(S, "But before we go on", "arc-senate-reading-room", "there's something we owe you", "owe you", zoom=(1.0, 1.06))

# --- 06 · the honest part -------------------------------------------------------------------------------------------
S = "s07-honest-part"
beat(S, None, "the honest part",
     lambda t: signal_limit(t, [("Three stories aren't proof that every institution fails.", t + 0.3),
                                ("Many work. Many people inside them care.", at(S, "Many work"))]))
montage(S, "And each of these did change", [("arc-dead-letter-office", "", None), ("clip-court", "IN COURT.", "challenged in court"),
                                            ("arc-house-post-office-committee-1913", "IN PARLIAMENT.", "in Parliament"),
                                            ("arc-va-hospital-1940", "THE VA REFORMED.", "The VA reformed"),
                                            ("clip-form", "SERVICE GUARANTEES.", "India has brought in")])
beat(S, "What these cases show", "a pattern, not a law",
     lambda t: signal_limit(t, [("What these cases show is a pattern of incentives,", t + 0.2),
                                ("not a law of nature.", at(S, "not a law of nature"))]))
card(S, "So where does that leave", [("so where does that", None)], ("LEAVE US?", "leave us"), rule=False, mark=None)

# --- 07 · the question ------------------------------------------------------------------------------------------------
S = "s08-question"
beat(S, None, "Plate 06", lambda t: signal_plate(t, "arc-breadline-1932", 6, "THE QUESTION",
                                                  "what institutions owe the people they serve",
                                                  "Dorothea Lange, White Angel Breadline, San Francisco, 1932"))
montage(S, "We need hospitals", [("clip-hospital-lobby", "HOSPITALS.", None), ("clip-court", "COURTS.", "courts,"),
                                 ("clip-stamping", "REGULATORS.", "regulators"), ("clip-queue", "PUBLIC OFFICES.", "public offices")])
card(S, "So the question isn't whether", [("the question is whether they stay", "whether they stay")],
     ("ACCOUNTABLE", "accountable"))
card(S, "That takes places where", [("places where people can question how things are done", None)],
     ("WITHOUT PUNISHMENT", "without being punished"))
F(S, "Systems that reward finding", "clip-typing", "reward finding problems, not looking successful", "finding problems")
beat(S, "Remember Jo Hamilton", "Jo Hamilton returns",
     lambda t: signal_pass(t, "arc-post-office-1809", drop=at(S, "In April 2021") - t,
                           line=("to stay out of prison, she pleaded guilty", at(S, "To stay out of prison"), "pleaded guilty")))
card(S, "In April 2021", [("in april 2021, the court of appeal", None)], ("QUASHED", "quashed her conviction"), mark="circle",
     stamp="Hamilton & Ors v Post Office Ltd [2021] EWCA Crim 577")
ink(S, "The computer had been wrong", [("The computer had been wrong.", None, ""),
                                       ("It took more than thirteen years to clear her name.", "more than thirteen years",
                                        "thirteen years")])
F(S, "The most uncomfortable moment", "arc-dead-letter-office", "the most uncomfortable moment", "uncomfortable")
ink(S, "when admitting a mistake", [("when admitting a mistake becomes", None, ""),
                                    ("more threatening than letting it continue.", "more threatening", "more threatening")])
F(S, "Because then it isn't only", "arc-breadline-1932", "protecting itself from the people it serves", "protecting itself",
  said="It may be protecting")
montage(S, "So the next time a system", [("clip-stamping", "", None), ("clip-calculator", "IT CAN'T BE WRONG.", "can't be wrong"),
                                         ("clip-hospital-busy", "ASK THE QUESTION.", "the question Jo's")])
card(S, "If this institution disappeared", [("if this institution disappeared tomorrow,", None),
                                            ("what would we actually", "what would we")], ("LOSE?", "actually lose"),
     mark="circle")
card(S, "Something essential", [("something essential? or an organisation very good at justifying its own", None)],
     ("EXISTENCE?", "own existence"), mark=None)


def red_card(t):
    """The one full red card the bible allows per video, for the biggest line."""
    return [shape("block", 0.5, 0.5, 1.2, 1.3, t, color="accent", fade_in=0.0, enter="none"),
            text("Institutions are meant to serve society.", "heading", 0.5, 0.4, 0.86, t + 0.2, color="paper"),
            text("Society was never meant to exist to preserve institutions.", "statement", 0.5, 0.62, 0.8,
                 at(S, "Society was never"), color="paper", text_scale=1.2)]


beat(S, "Institutions are meant to serve", "the biggest line", red_card)
beat(S, "Which institution in your life", "end card",
     lambda t: signal_end(t, "arc-senate-reading-room",
                          [("Which institution in your life", t + 0.1, ""),
                           ("would you ask that question about?", at(S, "would you ask"), "that question")],
                          nudge=("tell me in the comments", at(S, "Tell me in the comments"))))

print(plan.save(), len(plan.beats), "beats")
