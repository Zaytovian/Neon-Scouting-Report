"""Madden scouting report from the public NeonSportz API (standard library only)."""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
from collections import defaultdict
import playbook

BASE = "https://neonsportz.com/api/leagues/"

def get(url):
    for _ in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "madden-scout"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                sys.exit(f"NeonSportz returned {e.code} for {url}")
            wait = e.headers.get("Retry-After", "")
            time.sleep(min(int(wait) if wait.isdigit() else 5, 60) + 1)
    sys.exit("Still rate limited, try again in a few minutes.")

def pages(url):
    out = []
    while url:
        data = get(url)
        out += data["results"]
        url = data.get("next")
    return out

def num(row, *names):
    for n in names:
        if row.get(n) is not None:
            return float(row[n])
    sys.exit(f"Missing field {names[0]}. NeonSportz sent: {sorted(row)}")

def find_team(teams, query):
    q = query.strip().lower()
    for t in teams:
        names = [t.get(k) or "" for k in ("abbrName", "nickName", "cityName", "displayName")]
        names.append(f"{t.get('cityName')} {t.get('nickName')}")
        if q in [n.lower() for n in names]:
            return t
    sys.exit(f"No team '{query}'. Options: " + ", ".join(sorted(t['abbrName'] for t in teams)))

def add(totals, row, fields):
    p = totals[row["player__rosterId"]]
    p["name"], p["pos"] = row["player__fullName"], row.get("player__position", "")
    for key, names in fields.items():
        p[key] = p.get(key, 0) + num(row, *names)

PASS = {"att": ["passTotalAtt"], "comp": ["passTotalComp"], "yds": ["passTotalYds"],
        "td": ["passTotalTDs"], "int": ["passTotalInts"]}
RUSH = {"att": ["rushTotalAtt"], "yds": ["rushTotalYds"], "td": ["rushTotalTDs"], "fum": ["rushTotalFum"]}
REC = {"rec": ["recTotalCatches", "recTotalRec"], "yds": ["recTotalYds"], "td": ["recTotalTDs"]}

def collect(league, team):
    root = BASE + urllib.parse.quote(league, safe="")
    t = find_team(pages(root + "/teams/?size=100"), team)
    abbr = t["abbrName"]
    games = [g for g in pages(root + "/games/?stageIndex=1&completed=true&size=100")
             if abbr in (g["homeTeam"]["abbrName"], g["awayTeam"]["abbrName"])]
    if not games:
        sys.exit(f"No completed regular-season games for {abbr}.")
    season = max(g["seasonIndex"] for g in games)
    games = sorted((g for g in games if g["seasonIndex"] == season), key=lambda g: g["weekIndex"])
    d = {"name": f"{t.get('cityName')} {t.get('nickName')}", "games": [], "off": defaultdict(float),
         "dfn": defaultdict(float), "pass": defaultdict(dict), "rush": defaultdict(dict),
         "rec": defaultdict(dict), "n": 0,
         "oc": 0, "oy": 0, "oa": 0, "op": 0}
    for g in games:
        home = g["homeTeam"]["abbrName"] == abbr
        opp = g["awayTeam" if home else "homeTeam"]["abbrName"]
        d["games"].append((g["weekIndex"] + 1, opp, g["homeScore" if home else "awayScore"],
                           g["awayScore" if home else "homeScore"]))
        q = f"?size=100&seasonIndex={season}&stageIndex=1&weekIndex={g['weekIndex']}"
        rows = {r["team__abbrName"]: r for r in pages(root + "/stats/teams/" + q)}
        if abbr in rows and opp in rows:
            d["n"] += 1
            for side, who in (("off", abbr), ("dfn", opp)):
                for k, v in rows[who].items():
                    if k.startswith("offTotal") and v is not None:
                        d[side][k] += float(v)
        for key, path, fields in (("pass", "passing", PASS), ("rush", "rushing", RUSH), ("rec", "receiving", REC)):
            for r in pages(f"{root}/stats/{path}/{q}"):
                if r["team__abbrName"] == abbr:
                    add(d[key], r, fields)
                elif r["team__abbrName"] == opp and key == "rush":
                    d["oc"] += num(r, "rushTotalAtt")
                    d["oy"] += num(r, "rushTotalYds")
                elif r["team__abbrName"] == opp and key == "pass":
                    d["oa"] += num(r, "passTotalAtt")
                    d["op"] += num(r, "passTotalYds")
    if not d["n"]:
        sys.exit("Games found, but no team stats imported yet. Ask your commish to export stats.")
    return d

def leaders(players, key):
    return sorted(players.values(), key=lambda p: p.get(key, 0), reverse=True)

def pct(a, b):
    return 100 * a / b if b else 0

def defense_calls(d, runs, throws, top_rec, top_rec_share, qb_int_rate, sack_rate):
    out = []
    run_rate = pct(runs, runs + throws)
    if run_rate >= 48:
        out.append(f"**Run-heavy ({run_rate:.0f}% run).** Base 4-3 Over or 3-4. Cover 3 Sky to drop a safety into the box; "
                   "pinch the line vs inside runs, set the edge vs outside runs.")
    elif run_rate <= 40:
        out.append(f"**Pass-first ({100 - run_rate:.0f}% pass).** Live in Nickel, go Dime on 3rd and long. "
                   "Mix Cover 4 Quarters and Cover 2 so the QB can't pre-read it.")
    else:
        out.append(f"**Balanced ({run_rate:.0f}% run).** Nickel 2-4-5 as your base. Cover 3 on early downs, "
                   "Cover 2 Man or Quarters on 3rd down.")
    if top_rec and top_rec_share >= 28:
        out.append(f"**Take away {top_rec['name']}** ({top_rec_share:.0f}% of catches). Shade or double him: "
                   "Cover 1 Robber or a safety rolled to his side.")
    if qb_int_rate >= 3:
        out.append(f"**QB gives it away** ({qb_int_rate:.1f}% INT rate). Disguise zones (show Cover 2, play Cover 3) "
                   "and sit on short routes.")
    if sack_rate >= 7:
        out.append(f"**Protection is shaky** ({sack_rate:.1f}% sack rate). Bring Nickel pressure on passing downs.")
    else:
        out.append("**They protect well.** Rush four and drop seven rather than blitzing into it.")
    return out

def offense_calls(ypc, ypa, sacks_pg, picks_pg):
    out = []
    if ypc >= 4.5:
        out.append(f"**Run on them** ({ypc:.1f} yds/carry allowed). Singleback or Pistol: Inside Zone, Duo, Stretch.")
    else:
        out.append(f"**Stout run defense** ({ypc:.1f} yds/carry). Spread them in Gun Trips or Empty; "
                   "use quick game (Stick, Slants) as your run game.")
    if ypa >= 7.5:
        out.append(f"**Attack downfield** ({ypa:.1f} yds/attempt allowed). Four Verticals, Posts, Flood, play action.")
    else:
        out.append(f"**Tough deep** ({ypa:.1f} yds/attempt). Work underneath: Mesh, Levels, Drive, HB screens.")
    if sacks_pg >= 2.5:
        out.append(f"**Pass rush is real** ({sacks_pg:.1f} sacks/game). Keep the HB in to block, get the ball out fast.")
    if picks_pg >= 1.2:
        out.append(f"**Ball hawks** ({picks_pg:.1f} INT/game). Avoid forcing throws over the middle.")
    return out

def report(d):
    o, a, n = d["off"], d["dfn"], d["n"]
    throws = sum(p["att"] for p in d["pass"].values())
    carries = sum(p["att"] for p in d["rush"].values())
    catches = sum(p["rec"] for p in d["rec"].values())
    ints = sum(p["int"] for p in d["pass"].values())
    wins = sum(g[2] > g[3] for g in d["games"])
    losses = sum(g[2] < g[3] for g in d["games"])
    ties = len(d["games"]) - wins - losses
    pf, pa = (sum(g[i] for g in d["games"]) / len(d["games"]) for i in (2, 3))
    L = [f"# Scouting report: {d['name']}",
         f"**{wins}-{losses}{f'-{ties}' if ties else ''}** | {pf:.1f} scored, {pa:.1f} allowed per game "
         f"| stats from {n} game(s)", "",
         "## Team stats (per game)", "| | Their offense | Their defense allows |", "|---|---|---|"]
    for label, k in (("Total yards", "offTotalTotalYds"), ("Pass yards", "offTotalPassYds"),
                     ("Rush yards", "offTotalRushYds"), ("Sacks", "offTotalSacks"),
                     ("INTs thrown", "offTotalIntsLost"), ("Fumbles lost", "offTotalFumLost")):
        L.append(f"| {label} | {o[k] / n:.1f} | {a[k] / n:.1f} |")
    L.append(f"| 3rd down % | {pct(o['offTotal3rdDownConv'], o['offTotal3rdDownAtt']):.0f} | "
             f"{pct(a['offTotal3rdDownConv'], a['offTotal3rdDownAtt']):.0f} |")
    L.append(f"| Red zone TD % | {pct(o['offTotalRedZoneTDs'], o['offTotalRedZones']):.0f} | "
             f"{pct(a['offTotalRedZoneTDs'], a['offTotalRedZones']):.0f} |")
    L += ["", "## Quarterbacks"]
    for p in leaders(d["pass"], "att"):
        L.append(f"- {p['name']}: {p['comp']:.0f}/{p['att']:.0f} ({pct(p['comp'], p['att']):.0f}%), "
                 f"{p['yds']:.0f} yds, {p['td']:.0f} TD, {p['int']:.0f} INT")
    L += ["", "## Who gets the ball through the air", "| Player | Catches | Share | Yards | TD |", "|---|---|---|---|---|"]
    for p in leaders(d["rec"], "rec")[:6]:
        L.append(f"| {p['name']} ({p['pos']}) | {p['rec']:.0f} | {pct(p['rec'], catches):.0f}% | {p['yds']:.0f} | {p['td']:.0f} |")
    L += ["", "## Who gets the carries", "| Player | Carries | Share | Yds/carry | TD | Fum |", "|---|---|---|---|---|---|"]
    for p in leaders(d["rush"], "att")[:5]:
        L.append(f"| {p['name']} ({p['pos']}) | {p['att']:.0f} | {pct(p['att'], carries):.0f}% | "
                 f"{p['yds'] / p['att'] if p['att'] else 0:.1f} | {p['td']:.0f} | {p['fum']:.0f} |")
    top = next(iter(leaders(d["rec"], "rec")), None)
    sacks = o["offTotalSacks"]
    L += ["", "## How to defend them"]
    L += ["- " + s for s in defense_calls(d, carries, throws + sacks, top, pct(top["rec"], catches) if top else 0,
                                          pct(ints, throws), pct(sacks, throws + sacks))]
    L += ["", "**Your calls (49ers Defense book):**"] + ["- " + x for x in playbook.picks_def(
        pct(carries, carries + throws + sacks), pct(top["rec"], catches) if top else 0,
        pct(ints, throws), pct(sacks, throws + sacks))]
    L += ["", "## How to attack their defense"]
    L += ["- " + s for s in offense_calls(d["oy"] / max(d["oc"], 1), d["op"] / max(d["oa"], 1), a["offTotalSacks"] / n, a["offTotalIntsLost"] / n)]
    L += ["", "**Your calls (Bills Offense book):**"] + ["- " + x for x in playbook.picks_off(
        d["oy"] / max(d["oc"], 1), d["op"] / max(d["oa"], 1), a["offTotalSacks"] / n)]
    L += ["", "## Results"] + [f"- Week {w}: {s}-{x} vs {opp}" for w, opp, s, x in d["games"]]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    league, team = os.environ.get("NEON_LEAGUE", "").strip(), os.environ.get("TEAM", "").strip()
    if not league or not team:
        sys.exit("Set NEON_LEAGUE and TEAM.")
    text = report(collect(league, team))
    with open("report.md", "w") as f:
        f.write(text)
    print(text)
