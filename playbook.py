"""Your playbooks (madden.tools: Bills Offense, 49ers Defense).

Only plays and sets confirmed in your books are named here. To add more, just edit
the text in quotes below on GitHub (e.g. add a play name to a line) and commit.
"""

# ---------- DEFENSE: 49ers Defense ----------
D_RUN_HEAVY = [
    "Base **4-3 Under** or **4-3 Over Solid / Over Walk**: play **2 Invert Hard Flat** (4-3 Under) to fill the run.",
    "**3-4 Over Solid: Cover 1 Sting** when they keep running the same side.",
    "Short yardage or goal line: **5-2 Normal: Cover 1**, or **Goal Line 6-2: 60 Half Out**.",
]
D_PASS_HEAVY = [
    "Live in **Nickel**: **Nickel Load: 0 LB Cross Games** takes away their crossers.",
    "Rush four with stunts from **4-2-5 Under: Cover 1 FS Fire**, which brings a fifth rusher out of a coverage look.",
    "3rd and long: go **Dime**, and for the last seconds of a half use **Prevent 3 Deep**.",
]
D_BALANCED = [
    "Start in **Nickel Load** and mix in your 4-3 Under on early downs so they can't read your front.",
    "Rotate your shells (Cover 3 Sky, Quarters, Cover 2, Cover 1) out of the same alignment to keep them guessing.",
]
D_STAR_WR = [
    "To take away their top receiver, use **Dime 3-2 Odd: 1 Double WR1**.",
]
D_INT_PRONE = [
    "Sit in zone from Nickel and 4-2-5, show man, then drop into **Cover 3 Sky** or Quarters. This QB will give you picks.",
]
D_WEAK_PRO = [
    "Add the 5th rusher out of a coverage look with **4-2-5 Under: Cover 1 FS Fire**. Protection won't hold up.",
]

# ---------- OFFENSE: Bills Offense ----------
O_RUN_WEAK = [
    "**Singleback Bunch TE (11):** **Inside Zone**, **Jet Sweep**, **Zone Fake Jet**.",
    "Heavier looks: **Singleback Wing / Wing Close / Wing Slot (12)**, **Strong I Z Close: Counter Weak**, **I Form Pro: 94 Will**.",
    "Mobile QB: **Pistol Strong Slot Close: F Lead Read Option**.",
]
O_RUN_STOUT = [
    "Skip the run game. Spread them out with **Shotgun** sets (390 plays in your book) and use quick passes as your run game.",
    "**Singleback Bunch TE: Spacing, Cross Drag, HB Pump Draw** (the draw works because they'll be in pass drop).",
]
O_DEEP_OK = [
    "Take shots off play action: **Singleback Bunch TE: PA Draw Shot, PA Jet Sweep**, then **Shotgun Trips TE** and **Trey Open HB Str** for downfield routes.",
]
O_DEEP_TOUGH = [
    "Stay underneath from **Shotgun Bunch / Empty sets**, and use **Singleback Bunch TE: Spacing, Cross Drag, Stretch Alert Bubble**.",
]
O_RUSH = [
    "Beat the rush with **Singleback Bunch TE: Mtn HB Screen, Mtn DBL Swing, Mtn Fk Swing** and **Singleback Doubles Y Off Close: Bench Corner Stop**.",
]
O_RED_ZONE = [
    "Short yardage and goal line: **Goal Line Normal (23): FB Dive**, or **Singleback Wing Pair (13)**.",
]

def picks_def(run_rate, top_share, qb_int_rate, sack_rate):
    out = list(D_RUN_HEAVY if run_rate >= 48 else D_PASS_HEAVY if run_rate <= 40 else D_BALANCED)
    if top_share >= 28: out += D_STAR_WR
    if qb_int_rate >= 3: out += D_INT_PRONE
    if sack_rate >= 7: out += D_WEAK_PRO
    return out

def picks_off(ypc, ypa, sacks_pg):
    out = list(O_RUN_WEAK if ypc >= 4.5 else O_RUN_STOUT)
    out += O_DEEP_OK if ypa >= 7.5 else O_DEEP_TOUGH
    if sacks_pg >= 2.5: out += O_RUSH
    return out + O_RED_ZONE
