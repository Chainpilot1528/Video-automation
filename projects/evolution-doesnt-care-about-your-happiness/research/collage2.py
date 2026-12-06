"""Round 2 of the visual plan (owner's notes on the preview, 2026-11-11): new paintings and clips matched line by line,
question cards, the "NO SALARY / NO PROMOTION / NO FEED" beat, and the open ending. Paintings: candidates2/, clips: clips2/."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parent
GEORGIA = "/System/Library/Fonts/Supplemental/Georgia.ttf"
BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
SANS = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
CARD = "card"   # a typed on-screen line (question card, label), drawn as text

# (section title, [(source, line it sits under, what it is)]); source: "art:name", "clip:name", "old:name" or (CARD, text)
PLAN = [
    ("COLD OPEN", [
        ("clip:promotionb", "Maybe it's the promotion.", "clip: office, framed certificate"),
        ("clip:bankb", "A number in your bank account.", "clip: checking a phone"),
        ("clip:coupleb", "The relationship you hoped for…", "clip: hands held, walking"),
        ("clip:toasta", "You tell people about it.", "clip: friends toasting"),
        ("clip:charta", "The money becomes a number you want to grow.", "clip: a chart ticking"),
    ]),
    ("LEVEL 1  The finish line that moves", [
        ("clip:emptyflata", "You walk from room to room just to look.", "clip: boxes in a new flat"),
        ("oldclip:1a", "It happens with homes.", "burst 1/4: key in a new door (have)"),
        ("clip:payslipb", "With salaries.", "burst 2/4: payroll envelope"),
        ("clip:bagsa", "With possessions.", "burst 3/4: shopping bags"),
        ("clip:trophyb", "With achievements.", "burst 4/4: a trophy"),
        ("clip:gymtreadb", "You chase an improvement… and you start chasing again.", "clip: a gym treadmill"),
        ("art:fildes_doctor", "Health, money worries…", "Fildes, The Doctor (1891)"),
        ("art:israels_alone", "…real loss.", "Israëls, Alone in the World"),
    ]),
    ("LEVEL 2  Wanting is not liking", [
        ("clip:notifya", "You kept checking your phone for a message.", "clip: a phone waiting on a desk"),
        ("art:vermeer_lacemaker", "You imagined what it would say.", "Vermeer, The Lacemaker (absorbed, waiting)"),
        ("clip:sugara", "…normal pleasure at the taste of sugar.", "clip: sugar cubes"),
        ("clip:reviewsa", "You watch the reviews.", "clip: watching reviews on a laptop"),
        ("clip:pocketb", "…just another object in your pocket.", "clip: phone into a pocket"),
    ]),
    ("LEVEL 3  A world that didn't care if you were happy", [
        ("clip:emptywalleta", "No salary.", "clip + typed NO SALARY"),
        ("clip:emptychaira", "No promotion.", "clip + typed NO PROMOTION"),
        ("clip:phoneoffa", "No feed to compare against.", "clip + typed NO FEED"),
        ("art:bruegel_hunters", "But plenty of problems.", "Bruegel, Hunters in the Snow"),
        ("clip:campfire2a", "The group has to be kept on your side.", "longer campfire clip (no loop)"),
        ("art:turner_storm", "The weather can turn without warning.", "Turner, Snow Storm"),
        ("art:fildes_casual", "Hunger is unpleasant…", "Fildes, Applicants for a Casual Ward"),
        ("art:homer_gulf", "Fear is uncomfortable…", "Homer, The Gulf Stream"),
        ("art:bruegel_wedding", "The need to belong…", "Bruegel, Peasant Wedding"),
        ("art:darwin_tree", "Natural selection doesn't plan.", "Darwin's own 'I think' tree, 1837"),
        ("art:gould_finches", "Traits simply become more common…", "Gould's Galápagos finches"),
        ((CARD, "WHAT HAPPENS WHEN A SYSTEM BUILT FOR WANTING IS ASKED TO STAY SATISFIED?"),
         "So what happens when a system built for motivation…", "question card"),
    ]),
    ("LEVEL 4  The ancient mind in a modern feed", [
        ("art:bruegel_village", "Your circle was a few dozen people.", "Bruegel, Netherlandish Proverbs (a village)"),
        ("clip:bingea", "Entertainment never stops.", "clip: TV glow at night"),
        ("clip:neonstorea", "The shop never closes.", "clip: OPEN sign at night"),
        ("art:steen_feast", "…who would share food with you, who would trust you.", "Steen, Merry Company on a Terrace"),
        ("art:frith_derby", "But now the comparison group is the whole world.", "Frith, The Derby Day (a vast crowd)"),
        ("art:hogarth_beer", "Status… how others see you.", "Hogarth, Beer Street"),
        ((CARD, "CAN WE GET WHAT WE WANT?\n…CAN WE STILL TELL WHEN ENOUGH IS ENOUGH?"),
         "9:27  So the question isn't only…", "question card, typed as it is said"),
    ]),
    ("LEVEL 5  Two kinds of happiness", [
        ((CARD, "WERE WE NEVER MEANT TO BE HAPPY?"), "…were we simply never meant to be happy?", "question card"),
        ("art:millet_angelus", "Meaning. Growth.", "Millet, The Angelus"),
        ("clip:pianob", "Learning a difficult skill.", "clip: hands practising piano"),
        ("art:chardin_lesson", "Caring for someone.", "Chardin, The Young Schoolmistress"),
        ("clip:woodworka", "Building something over years.", "clip: a woodworker's hands"),
        ("clip:potterya", "A purpose that asks for patience.", "clip: a potter at the wheel"),
        ((CARD, "SO WHAT DOES THAT LEAVE US WITH?"), "So what does that leave us with?", "question card"),
    ]),
    ("THE BOTTOM + ENDING", [
        ("old:dehooch", "So let's go back to the person at the very beginning.", "callback: the opening painting"),
        ((CARD, "WHAT DID YOU WANT FOR YEARS…\n…AND THEN STOP NOTICING?"), "the comment question",
         "held 10-12 s over the opening painting, slow fade; room for YouTube end-screen boxes"),
    ]),
]

TW, TH, PAD, CAP, COLS = 300, 169, 14, 64, 6
font, bold, head = ImageFont.truetype(GEORGIA, 14), ImageFont.truetype(BOLD, 15), ImageFont.truetype(BOLD, 22)
rows = sum((len(items) + COLS - 1) // COLS for _, items in PLAN)
sheet = Image.new("RGB", (COLS * (TW + PAD) + PAD, 110 + len(PLAN) * 40 + rows * (TH + CAP + PAD)), (14, 12, 11))
d = ImageDraw.Draw(sheet)
d.text((PAD, 14), "Evolution Doesn't Care About Your Happiness: visual plan, round 2 (new pictures matched to each line)",
       font=ImageFont.truetype(BOLD, 24), fill=(240, 228, 205))
d.text((PAD, 50), "Voice fixes too: re-record \"You imagined what it would say\" (3:32, crackly tail) and \"Level three…\" "
       "(5:07, garbled). Each painting used at most twice.", font=ImageFont.truetype(GEORGIA, 17), fill=(200, 190, 175))
y = 100


def wrap(text, n):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > n:
            out.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    return out + [line]


def tile(src):
    if isinstance(src, tuple):
        t = Image.new("RGB", (TW, TH), (20, 16, 14))
        dd = ImageDraw.Draw(t)
        f = ImageFont.truetype(SANS, 15)
        lines = [ln for part in src[1].split("\n") for ln in wrap(part, 30)]
        yy = TH / 2 - len(lines) * 10
        for k, ln in enumerate(lines):
            w = dd.textlength(ln, font=f)
            dd.text(((TW - w) / 2, yy + k * 20), ln, font=f, fill=(225, 60, 50) if k == len(lines) - 1 else (236, 230, 218))
        return t
    kind, name = src.split(":")
    path = {"art": R / "candidates2", "clip": R / "clips2", "old": R / "candidates", "oldclip": R / "clips"}[kind] / f"{name}.jpg"
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    w, h = (iw, iw * 9 / 16) if iw / ih < 16 / 9 else (ih * 16 / 9, ih)
    im = im.crop((int((iw - w) / 2), int((ih - h) / 2), int((iw + w) / 2), int((ih + h) / 2))).resize((TW, TH), Image.LANCZOS)
    if kind in ("clip", "oldclip"):
        ImageDraw.Draw(im).text((8, 6), "CLIP", font=bold, fill=(150, 210, 230))
    return im


for title, items in PLAN:
    d.text((PAD, y + 8), title, font=head, fill=(232, 190, 110))
    y += 40
    for k, (src, words, what) in enumerate(items):
        r, c = divmod(k, COLS)
        X, Y = PAD + c * (TW + PAD), y + r * (TH + CAP + PAD)
        sheet.paste(tile(src), (X, Y))
        yy = Y + TH + 4
        for line in wrap(words, 40)[:2]:
            d.text((X, yy), line, font=font, fill=(225, 220, 210))
            yy += 17
        d.text((X, yy + 2), wrap(what, 44)[0], font=font, fill=(140, 135, 125))
    y += ((len(items) + COLS - 1) // COLS) * (TH + CAP + PAD)
sheet.save(R / "visual-plan-2.jpg", quality=88)
