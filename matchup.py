"""Matchup plan: opponent's playbooks + live roster vs YOUR books and roster.

Runs after scout.py and appends a section to report.md.
Standard library only. Needs the same env as scout.py (NEON_LEAGUE, TEAM).

Optional env:
  MY_TEAM          your team abbreviation (default WAS)
  MY_OFF_BOOK      your offense book key, e.g. bills   (default from playbook_data)
  MY_DEF_BOOK      your defense book key, e.g. 49ers   (default from playbook_data)
  OPP_OFF_BOOK     the opponent\'s offense book: a team, "Same as team", or blank/"Not sure" to skip
  OPP_DEF_BOOK     the opponent's defense book: same choices
"""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

import playbook_data as pb
import plays

BASE = "https://neonsportz.com/api/leagues/"
OL = ["LT", "LG", "C", "RG", "RT"]
DL = ["DT", "LEDGE", "REDGE"]
EDGE = ["LEDGE", "REDGE"]
LB = ["MIKE", "SAM", "WILL"]
S = ["FS", "SS"]


def get(url):
    for _ in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "madden-scout"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = e.headers.get("Retry-After", "")
            time.sleep(min(int(wait) if wait.isdigit() else 5, 60) + 1)
    raise RuntimeError("rate limited")


def pages(url):
    out = []
    while url:
        data = get(url)
        out += data["results"]
        url = data.get("next")
    return out


def find_team(teams, query):
    q = query.strip().lower()
    for t in teams:
        names = [t.get(k) or "" for k in ("abbrName", "nickName", "cityName", "displayName")]
        names.append(f"{t.get('cityName')} {t.get('nickName')}")
        if q in [n.lower() for n in names]:
            return t
    return None


def roster(root, abbr):
    url = f"{root}/players/?size=100&team__abbrName={abbr}&ordering=-playerBestOvr"
    return [p for p in pages(url) if not p.get("isRetired")]


def top(players, positions, n):
    rows = [p for p in players if p.get("position") in positions]
    return sorted(rows, key=lambda p: p.get("playerBestOvr") or 0, reverse=True)[:n]


def avg(players, field):
    vals = [p.get(field) for p in players if p.get(field) is not None]
    return sum(vals) / len(vals) if vals else 0


def ovr(players):
    return avg(players, "playerBestOvr")


def share(mix, *names):
    return sum(mix.get(n, 0) for n in names) if mix else 0


def who(p):
    return f"{p['fullName']} ({p['playerBestOvr']})"


def profile(players):
    return {
        "qb": (top(players, ["QB"], 1) or [None])[0],
        "hb": (top(players, ["HB"], 1) or [None])[0],
        "wr": top(players, ["WR"], 3),
        "te": (top(players, ["TE"], 1) or [None])[0],
        "ol": top(players, OL, 5),
        "dl": top(players, DL, 5),
        "edge": top(players, EDGE, 2),
        "lb": top(players, LB, 3),
        "cb": top(players, ["CB"], 3),
        "s": top(players, S, 2),
    }


def book_for(team_nick, env_name):
    """The opponent's book, or "" when it wasn't entered (blank or "Not sure")."""
    picked = (os.environ.get(env_name) or "").strip()
    if picked.lower() in ("", "not sure"):
        return ""
    return plays.key(team_nick if picked.lower() == "same as team" else picked)


def roster_table(name, p):
    qb, hb, te = p["qb"], p["hb"], p["te"]
    L = [f"**{name} roster snapshot**", "",
         "| Unit | Key players | Avg OVR | Notes |", "|---|---|---|---|"]
    if qb:
        L.append(f"| QB | {who(qb)} | {qb['playerBestOvr']} | speed {qb.get('speedRating')}, "
                 f"accuracy {qb.get('throwAccRating')}, power {qb.get('throwPowerRating')} |")
    if hb:
        L.append(f"| HB | {who(hb)} | {hb['playerBestOvr']} | speed {hb.get('speedRating')} |")
    L.append(f"| WR | {', '.join(who(x) for x in p['wr'])} | {ovr(p['wr']):.0f} | "
             f"avg speed {avg(p['wr'], 'speedRating'):.0f} |")
    if te:
        L.append(f"| TE | {who(te)} | {te['playerBestOvr']} | catch {te.get('catchRating')} |")
    L.append(f"| OL | {', '.join(who(x) for x in p['ol'][:3])} ... | {ovr(p['ol']):.0f} | "
             f"pass block {avg(p['ol'], 'passBlockRating'):.0f}, run block {avg(p['ol'], 'runBlockRating'):.0f} |")
    L.append(f"| DL | {', '.join(who(x) for x in p['dl'][:3])} ... | {ovr(p['dl']):.0f} | "
             f"pass rush edge {avg(p['edge'], 'finesseMovesRating'):.0f}/{avg(p['edge'], 'powerMovesRating'):.0f} (fin/pow) |")
    L.append(f"| LB | {', '.join(who(x) for x in p['lb'])} | {ovr(p['lb']):.0f} | "
             f"coverage man {avg(p['lb'], 'manCoverRating'):.0f} zone {avg(p['lb'], 'zoneCoverRating'):.0f} |")
    L.append(f"| CB | {', '.join(who(x) for x in p['cb'])} | {ovr(p['cb']):.0f} | speed {avg(p['cb'], 'speedRating'):.0f}, "
             f"man {avg(p['cb'], 'manCoverRating'):.0f}, zone {avg(p['cb'], 'zoneCoverRating'):.0f} |")
    L.append(f"| S | {', '.join(who(x) for x in p['s'])} | {ovr(p['s']):.0f} | "
             f"zone {avg(p['s'], 'zoneCoverRating'):.0f}, play rec {avg(p['s'], 'playRecRating'):.0f} |")
    return L


def first_half():
    """The part of report.md that scout.py already wrote."""
    try:
        with open("report.md") as f:
            return f.read()
    except OSError:
        return ""


def sacks_per_game(text):
    """Sacks their defense gets per game, from scout.py's team stats table."""
    m = re.search(r"^\| Sacks \| [\d.]+ \| ([\d.]+) \|", text, re.M)
    return float(m.group(1)) if m else 0


def faster_receivers(opp, mine):
    return avg(opp["wr"], "speedRating") >= avg(mine["cb"], "speedRating") + 2


def star_safety(opp):
    best = max(opp["s"], key=lambda p: p["playerBestOvr"]) if opp["s"] else None
    return best if best and best["playerBestOvr"] >= 90 else None


def defend(opp, mine, off_mix, my_def_mix, my_def_name, scouted=""):
    """How to defend their offense with MY defense book + roster."""
    out = []
    spread = share(off_mix, "Shotgun", "Pistol")
    under_center = share(off_mix, "Singleback", "I Form", "Strong I", "Weak I", "Maryland I", "Split Backs", "Full House")
    if off_mix:
        out.append(f"**Their book is {spread:.0f}% shotgun/pistol, {under_center:.0f}% under center.** "
                   + ("Live in Nickel (your book has "
                      f"{my_def_mix.get('Nickel', 0):.0f}% Nickel plays) and use Dime on 3rd and long."
                      if spread >= 55 else
                      "Expect real run looks: base 4-3/3-4 on early downs, Nickel on third down."))
    wr_spd, my_cb_spd = avg(opp["wr"], "speedRating"), avg(mine["cb"], "speedRating")
    if faster_receivers(opp, mine):
        out.append(f"**Their receivers are faster** (avg {wr_spd:.0f} vs your corners {my_cb_spd:.0f}). "
                   "Stay out of man. Use Cover 3, Cover 4 Quarters or Cover 2 and keep safeties over the top."
                   + (" Skip the man calls (Cover 1, Cover 2 Man) listed earlier in this report."
                      if re.search(r"Cover 1|Cover 2 Man", scouted) else ""))
    elif wr_spd >= 90:
        out.append(f"**Their receivers are fast** (avg {wr_spd:.0f}) but your corners keep pace ({my_cb_spd:.0f}). "
                   "Man is playable on early downs, but use zone or match on 3rd down so crossers can't get free.")
    else:
        out.append(f"**Receivers are not a big speed threat** (avg {wr_spd:.0f}). Mix man and zone to keep the QB guessing.")
    qb = opp["qb"]
    if qb:
        if (qb.get("speedRating") or 0) >= 85:
            out.append(f"**{qb['fullName']} can run** (speed {qb['speedRating']}). Keep contain: spy with a linebacker "
                       "on 3rd down and avoid all-out blitzes that open scramble lanes.")
        if (qb.get("throwAccRating") or 0) < 82:
            out.append(f"**QB accuracy is a weakness** ({qb.get('throwAccRating')}). Pressure him and sit on routes; "
                       "he will miss throws.")
        elif (qb.get("throwAccRating") or 0) >= 90:
            out.append(f"**QB is accurate** ({qb.get('throwAccRating')}). Do not give him clean windows: disguise "
                       "coverage and get pressure with four.")
    hb = opp["hb"]
    if hb and hb["playerBestOvr"] >= 88:
        out.append(f"**Stop {hb['fullName']} first** ({hb['playerBestOvr']} OVR). Use a 4-3 or Nickel front with a "
                   "safety in the box and bring the extra defender against run formations.")
    te = opp["te"]
    if te and te["playerBestOvr"] >= 85:
        out.append(f"**{te['fullName']} is a mismatch TE** ({te['playerBestOvr']}). Give him a safety or your best "
                   "coverage linebacker on 3rd down.")
    my_rush = avg(mine["edge"], "powerMovesRating")
    opp_pb = avg(opp["ol"], "passBlockRating")
    if opp_pb < 72:
        out.append(f"**Their line is weak in pass pro** (avg {opp_pb:.0f}). Rush four and drop seven; bring a "
                   "nickel blitz on 3rd down.")
    elif opp_pb >= 82:
        out.append(f"**Their line is strong in pass pro** (avg {opp_pb:.0f}). Do not rely on a four-man rush alone; "
                   "mix in disguised pressure from the back seven.")
    return out


def attack(opp, mine, def_mix, my_off_mix, my_off_name, scouted=""):
    """How to attack their defense with MY offense book + roster."""
    out = []
    best_s, sacks = star_safety(opp), sacks_per_game(scouted)
    if def_mix:
        three_four = share(def_mix, "3-4", "2-5", "5-2")
        nick = share(def_mix, "Nickel", "Dime", "3-3-5", "2-4-5", "4-2-5", "Dollar", "Quarter")
        out.append(f"**Their book is {nick:.0f}% sub packages and {three_four:.0f}% odd fronts.** "
                   + ("They live in sub packages, so the box is light: run Pistol and Singleback inside zone and duo "
                      "when they show Nickel or Dime."
                      if nick >= 60 else
                      "They show real base fronts, so lean on Gun sets, quick passes and play action."))
    man_avg, zn_avg = avg(opp["cb"], "manCoverRating"), avg(opp["cb"], "zoneCoverRating")
    if man_avg and zn_avg:
        if man_avg + 3 <= zn_avg:
            out.append(f"**Their corners are weaker in man** ({man_avg:.0f}) than zone ({zn_avg:.0f}). "
                       "Use motion and bunch/stack sets to force man, then run crossers, mesh and shallow cross.")
        elif zn_avg + 3 <= man_avg:
            out.append(f"**Their corners are weaker in zone** ({zn_avg:.0f}) than man ({man_avg:.0f}). "
                       "Attack zones with flood concepts and curl-flat" + ("." if best_s else ", plus seams."))
        else:
            out.append(f"**Their corners are balanced** (man {man_avg:.0f}, zone {zn_avg:.0f}). Attack the linebackers and safeties instead.")
    lb_man, lb_zn = avg(opp["lb"], "manCoverRating"), avg(opp["lb"], "zoneCoverRating")
    if lb_zn < 66:
        out.append(f"**Their linebackers are poor in coverage** (zone {lb_zn:.0f}). Throw to your TEs and running backs "
                   + ("underneath in the middle." if best_s else "in the middle and on seam routes."))
    if best_s:
        out.append(f"**{best_s['fullName']} ({best_s['playerBestOvr']}) patrols the deep middle.** "
                   "Throw outside the numbers and underneath, not over the middle deep."
                   + (" Skip the posts and verticals suggested earlier in this report."
                      if "Attack downfield" in scouted else ""))
    dl_pr = avg(opp["dl"], "playerBestOvr")
    my_pb = avg(mine["ol"], "passBlockRating")
    if dl_pr >= 83 and my_pb < 78:
        out.append(f"**Their line is strong ({dl_pr:.0f}) against your pass pro ({my_pb:.0f}).** Get the ball out "
                   "quickly and keep a back in to chip.")
    elif dl_pr < 80 and sacks >= 2.5:
        out.append(f"**Don't trust their line's rating ({dl_pr:.0f}).** They still get {sacks:.1f} sacks a game, "
                   "so skip long dropbacks and get the ball out fast.")
    elif dl_pr < 80:
        out.append(f"**Their line is soft ({dl_pr:.0f}).** You can take five-step drops and hit deep shots.")
    cb_spd = avg(opp["cb"], "speedRating")
    my_wr_spd = avg(mine["wr"], "speedRating")
    if my_wr_spd > cb_spd + 1:
        out.append(f"**Speed edge:** your top receivers average {my_wr_spd:.0f} vs their corners {cb_spd:.0f}. "
                   "Take deep shots.")
    elif my_wr_spd < cb_spd:
        out.append(f"**No speed edge** (your receivers {my_wr_spd:.0f} vs their corners {cb_spd:.0f}). Win with routes "
                   "and timing, not go routes.")
    return out


def main():
    league = os.environ.get("NEON_LEAGUE", "").strip()
    team = os.environ.get("TEAM", "").strip()
    if not league or not team:
        sys.exit("Set NEON_LEAGUE and TEAM.")
    root = BASE + urllib.parse.quote(league, safe="")
    teams = pages(root + "/teams/?size=100")
    t = find_team(teams, team)
    me = find_team(teams, os.environ.get("MY_TEAM") or "WAS")
    if not t:
        sys.exit(f"No team '{team}'.")
    opp_nick = (t.get("nickName") or "").lower()
    off_key = book_for(opp_nick, "OPP_OFF_BOOK")
    def_key = book_for(opp_nick, "OPP_DEF_BOOK")
    my_off = plays.key(os.environ.get("MY_OFF_BOOK") or pb.MY_OFF_BOOK)
    my_def = plays.key(os.environ.get("MY_DEF_BOOK") or pb.MY_DEF_BOOK)
    books, scouted = plays.load(), first_half()

    def mix(book, side):
        return plays.mix(books, book, side) or pb.mix(book, side)

    opp_off_mix, opp_def_mix = mix(off_key, "off"), mix(def_key, "def")
    my_off_mix, my_def_mix = mix(my_off, "off") or {}, mix(my_def, "def") or {}

    opp = profile(roster(root, t["abbrName"]))
    mine = profile(roster(root, me["abbrName"])) if me else None

    L = ["", "---", "", f"# Matchup plan: {t.get('cityName')} {t.get('nickName')} vs your team", "",
         f"Books: their offense = **{off_key or 'not entered'}**, their defense = **{def_key or 'not entered'}**; "
         f"yours = **{my_off} offense / {my_def} defense**. "
         "(To add or change theirs, pick them in the Run workflow form.)", ""]
    missing = [k for k, m in ((off_key, opp_off_mix), (def_key, opp_def_mix)) if k and not m]
    if missing:
        L.append(f"_No playbook data for {', '.join(missing)}, so that book's advice is skipped._")
        L.append("")
    L += roster_table(f"{t.get('nickName')}", opp) + [""]
    if mine:
        L += ["## How to defend their offense (your book + roster)", ""] + \
            ["- " + x for x in defend(opp, mine, opp_off_mix, my_def_mix, my_def, scouted)] + [""]
        watch = plays.watch_list(books, off_key, my_def, ((opp["qb"] or {}).get("speedRating") or 0) >= 85,
                                 faster_receivers(opp, mine))
        if watch:
            if books.get(off_key, {}).get("off"):
                L += ["### Plays to watch for", "",
                      "_These plays are in the book. The league data doesn't show how often they call them._", ""] + watch
            else:
                L += ["### Your calls by situation", "",
                      "_Their offense playbook wasn't entered, so these are general calls from your own book._", ""] + watch
        L += ["## How to attack their defense (your book + roster)", ""] + \
            ["- " + x for x in attack(opp, mine, opp_def_mix, my_off_mix, my_off, scouted)] + [""]
        calls = plays.attack_list(books, my_off, avg(opp["cb"], "manCoverRating"), avg(opp["cb"], "zoneCoverRating"),
                                  avg(opp["lb"], "zoneCoverRating"), avg(opp["dl"], "playerBestOvr"),
                                  sacks_per_game(scouted) >= 2.5, star_safety(opp) is not None)
        if calls:
            L += ["### Plays to call", ""] + calls
    else:
        L.append("_Set MY_TEAM to your team abbreviation to compare rosters._")
    if books:
        L += ["_Play names from Huddle.gg (Dec 25 2026). Suggestions are matched by play name, so check them in practice mode._", ""]
    else:
        L += ["_Formation data from madden.tools (Dec 24 2026). Play names were not available for this run._", ""]
    with open("report.md", "a") as f:
        f.write("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
