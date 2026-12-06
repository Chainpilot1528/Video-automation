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
card(S, None, [("if this institution disappeared tomorrow,", None), ("what would we actually", "what would we")],
     ("LOSE?", "actually lose"), rule=False)
montage(S, "Think of the ones", [("arc-hospital-waiting-1946", "", None), ("clip-hospital-lobby", "THE HOSPITAL.", "The hospital."),
                                 ("clip-exam", "THE SCHOOL.", "The school."), ("clip-stamping", "THE OFFICE.", "The office that"),
                                 ("clip-court", "THE COURT.", "The court.")])
card(S, "We build them", [("we build them to", None)], ("SERVE PEOPLE", "serve people"), rule=False)
card(S, "So why do people", [("so why do people so often end up", None)], ("SERVING THEM?", "serving them"), mark="circle",
     rule=False)
montage(S, "A hospital.", [("arc-hospital-waiting-1946", "A HOSPITAL.", None),
                           ("arc-writers-building-1920s", "AN INDIAN DISTRICT OFFICE.", "An Indian district office"),
                           ("arc-post-office-1809", "A BRITISH POST OFFICE.", "A British post office"),
                           ("art-gardner-armory-ward-1863", "AN AMERICAN VETERANS' HOSPITAL.", "An American veterans")])
beat(S, "Four places where", "the people became an afterthought",
     lambda t: signal_pass(t, "arc-va-hospital-1940", drop=at(S, "and the people it was built for") - t,
                           line=("the people it was built for became an afterthought", at(S, "and the people it was built for"),
                                 "afterthought")))
card(S, "And by the end", [("by the end, you'll see why", None)], ("NOBODY DECIDED", "nobody had to decide"), rule=False)
beat(S, "So let's start somewhere", "ident", lambda t: signal_ident(t))
F(S, "a hospital waiting room", "clip-hospital-busy")

# --- 01 · the waiting room ------------------------------------------------------------------------------------
S = "s02-waiting-room"
beat(S, None, "Plate 01", lambda t: signal_plate(t, "arc-hospital-waiting-1946", 1, "THE WAITING ROOM",
                                                  "where the patient becomes an afterthought",
                                                  "Russell Lee, hospital waiting room, Kentucky, 1946 (US National Archives)"))
card(S, "We usually talk", [("we usually talk about a better life as a", None)], ("PERSONAL JOB", "personal job"))
swap(S, "Discipline", "it takes", [("DISCIPLINE", "Discipline"), ("AMBITION", "ambition"), ("EDUCATION", "education,"),
                                   ("EFFORT", "effort.")], ("and rightly so.", "And rightly so"))
card(S, "But effort always", [("but effort always works inside", None)], ("CIRCUMSTANCES", "inside circumstances"))
F(S, "And institutions help", "clip-paper-stack", "and institutions help shape those circumstances", "shape")
F(S, "What happens when the school", "clip-exam", "when the school can't teach", "can't teach")
F(S, "When healthcare depends", "clip-cash-count", "when care depends on money", "money")
F(S, "When an ordinary citizen", "clip-calendar", "months, chasing what you're owed", "months")
F(S, "Imagine walking into", "clip-hospital-counter")
F(S, "Someone in your family", "clip-hospital-corridor")
card(S, "and you expect the hospital", [("you expect the hospital to", None)], ("LOOK AFTER PEOPLE", "look after people"))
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
montage(S, "An institution can grow", [("arc-file-cabinet-1892", "GROW.", None), ("arc-dead-letter-office", "HIRE.", "hire,"),
                                       ("clip-typing", "DIGITISE.", "digitise"), ("clip-press", "PUBLISH.", "publish glowing")])
F(S, "and still drift away", "arc-breadline-1932", "and still drift away from the people", "the people")
swap(S, "Its survival becomes", "its", [("SURVIVAL", "Its survival"), ("REPUTATION", "Its reputation"),
                                         ("PROCEDURES", "Its procedures")], ("become the point.", "hard to question"))
card(S, "So where do systems", [("so where do systems like this", None)], ("COME FROM?", "come from"), mark="circle")

# --- 02 · the old machine (India) -----------------------------------------------------------------------------
S = "s03-old-machine"
beat(S, None, "Plate 02", lambda t: signal_plate(t, "arc-writers-building-1920s", 2, "THE OLD MACHINE",
                                                  "built to collect revenue, asked to deliver welfare",
                                                  "Writers' Building, Calcutta, c. 1920s: the seat of colonial administration"))
montage(S, "A document corrected", [("clip-form", "A DOCUMENT CORRECTED.", None),
                                    ("clip-stamping", "A CERTIFICATE ISSUED.", "A certificate issued"),
                                    ("clip-queue", "A BENEFIT OWED.", "A benefit that should")])
beat(S, "It can turn into", "offices, paperwork, visits",
     lambda t: signal_window(t, "clip-paper-stack", [("SEVERAL OFFICES.", at(S, "several offices")),
                                                     ("REPEATED PAPERWORK.", at(S, "repeated paperwork")),
                                                     ("VISITS THAT GO NOWHERE.", at(S, "and visits"))],
                             note=None, index=2, clip=True))
F(S, "That isn't everyone's", "clip-india-parliament", "India has made real progress online", "real progress",
  said="India has made real progress")
card(S, "But why do administrative", [("why do administrative systems so often struggle to", None)],
     ("DELIVER?", "struggle to deliver"), mark="circle")
card(S, "In 2023, Rashmi Sharma", [("in 2023, at the Centre for Policy Research,", None)], ("RASHMI SHARMA", "Rashmi Sharma"),
     mark=None, stamp="Rashmi Sharma, Organisation Through Neglect · Centre for Policy Research, 2023")
F(S, "One historical detail", "arc-writers-building-frith")
F(S, "Much of India's district", "art-dak-runner-1850", "colonial roots", "colonial roots", said="colonial roots")
F(S, "The district collector", "arc-bombay-gpo-frith")
beat(S, "grew up in a system", "built for revenue, order, control; duties layered on top",
     lambda t: signal_layers(t, base=("REVENUE · ORDER · CONTROL", "the district machinery, built under colonial rule",
                                      at(S, "collecting land revenue")),
                             layers=[("EDUCATION", at(S, "education,")), ("HEALTHCARE", at(S, "healthcare")),
                                     ("DEVELOPMENT", at(S, "development")), ("WELFARE", at(S, "welfare."))],
                             added="added after 1947", verdict=("never redesigned", at(S, "largely kept")), index=2,
                             stamp="Rashmi Sharma, The India Forum, 2022"))
ink(S, "A system built for one", [("A system built for one set of jobs", None, ""),
                                  ("was asked to deliver an entirely different one.", "was asked to deliver", "entirely different")])
F(S, "Like changing what a factory", "clip-press", "without ever redesigning the machine", "the machine",
  said="without ever redesigning")
swap(S, "Sharma's paper points", "problems in the", [("STRUCTURE", "the structure"), ("STAFFING", "the staffing"),
                                                     ("CULTURE", "organisational culture")],
     stamp="Rashmi Sharma, The India Forum, 2022")
card(S, "So the problem isn't simply", [("the problem isn't who runs the system. it's how it's", None)],
     ("DESIGNED", "how the system is designed"))
F(S, "what it rewards", "clip-calculator", "what it rewards", "rewards")
montage(S, "You can change the government", [("clip-india-parliament", "NEW GOVERNMENT.", None),
                                             ("clip-press", "NEW POLICY.", "Announce a new policy"),
                                             ("clip-hospital-counter", "NEW PEOPLE.", "Appoint new people")])
card(S, "But if the incentives", [("but if the", None)], ("INCENTIVES", "incentives stay"), mark="circle")
F(S, "The names on the doors", "clip-queue", "the person standing outside often doesn't", "standing outside",
  said="The experience of the person")
beat(S, "But in Britain", "a machine did something worse",
     lambda t: signal_pass(t, "arc-post-office-1809", drop=at(S, "something worse") - t,
                           line=("a machine did something worse", at(S, "a machine did"), "worse")))

# --- 03 · the system can't be wrong (Post Office) ------------------------------------------------------------
S = "s04-cant-be-wrong"
beat(S, None, "Plate 03", lambda t: signal_plate(t, "arc-savings-bank-1924", 3, "THE SYSTEM CAN'T BE WRONG",
                                                  "when the people it served had to prove it",
                                                  "Post Office Savings Bank, London, 1924"))
F(S, "For years, people who ran", "art-rowlandson-bow-street-1808", "accused of stealing from their own businesses",
  "stealing", said="were accused of stealing")
F(S, "Ordinary people", "clip-cash-count", "some had put their life savings in", "life savings", said="Some had put")
beat(S, "The Post Office had brought in", "Horizon, Fujitsu",
     lambda t: signal_window(t, "clip-typing", [("HORIZON.", at(S, "called Horizon")), ("BUILT BY FUJITSU.", at(S, "built by Fujitsu")),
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
F(S, "The patients were veterans", "arc-va-hospital-1940")
F(S, "At the VA hospital in Phoenix", "clip-hospital-corridor", "unofficial waiting lists", "unofficial",
  said="unofficial waiting lists")
beat(S, "About seventeen hundred", "1,700",
     lambda t: signal_numeral(t, 1700, "", "veterans waiting, not on the official list",
                              "VA Office of Inspector General, interim report, May 2014", dark=False, index=4))
F(S, "Facilities were judged", "clip-calendar", "those figures mattered to management", "mattered", said="those figures mattered")
beat(S, "Phoenix had reported", "24 vs 115 days",
     lambda t: signal_bars(t, ("what Phoenix reported, and what was found", t + 0.1, "found"),
                           [("reported", 24, "days", at(S, "twenty-four days")), ("found", 115, "days", at(S, "a hundred and fifteen"))],
                           gap=("the gap you live in", at(S, "a hundred and fifteen") + 2.2),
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
F(S, "What makes sense for one", "clip-hospital-lobby", "…doesn't always serve the public", "the public",
  said="serve the public")
swap(S, "Over time, an institution gathers", "things to protect:", [("REPUTATION", "Its reputation"), ("AUTHORITY", "Its authority"),
                                                                    ("FUNDING", "Its funding"), ("THE OLD WAY", "Its way of doing")])
F(S, "There's nothing wrong with", "clip-hospital-corridor", "a hospital needs funding", "funding",
  said="A hospital needs funding")
F(S, "A court needs independence", "clip-court", "a court needs independence", "independence")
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
                                            ("clip-india-parliament", "SERVICE GUARANTEES.", "India has brought in")])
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
F(S, "Even markets depend", "clip-cash-count", "even markets run on rules and trust", "trust")
card(S, "So the question isn't whether", [("the question is whether they stay", "whether they stay")],
     ("ACCOUNTABLE", "accountable"))
F(S, "Real reform takes more", "arc-house-post-office-committee-1913", "more than a new policy", "new policy")
card(S, "It takes places where", [("places where people can question how things are done", None)],
     ("WITHOUT PUNISHMENT", "without being punished"))
F(S, "Systems that reward finding", "clip-typing", "reward finding problems, not looking successful", "finding problems")
F(S, "Maybe the most uncomfortable", "arc-dead-letter-office", "the most uncomfortable moment", "uncomfortable")
ink(S, "It's when admitting the mistake", [("when admitting the mistake becomes", None, ""),
                                          ("more threatening than letting it continue.", "more threatening", "more threatening")])
F(S, "Because then it isn't only", "arc-breadline-1932", "protecting itself from the people it serves", "protecting itself",
  said="It may be protecting")
montage(S, "So the next time you deal", [("clip-stamping", "", None), ("clip-india-parliament", "A GOVERNMENT DEPARTMENT.",
                                                                       "a government department"),
                                         ("clip-typing", "A COMPANY.", "a company"), ("clip-exam", "A UNIVERSITY.", "a university"),
                                         ("clip-hospital-busy", "A HOSPITAL.", "ask a simple question")])
card(S, "If this institution disappeared", [("if this institution disappeared tomorrow,", None),
                                            ("what would society actually", "what would society")], ("LOSE?", "actually lose"),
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
beat(S, "Leave a comment", "end card",
     lambda t: signal_end(t, "arc-senate-reading-room",
                          [("Which institution in your life", at(S, "which institution"), ""),
                           ("would you ask that question about?", at(S, "would you ask"), "that question")],
                          nudge=("leave a comment", t + 0.3)))

print(plan.save(), len(plan.beats), "beats")
