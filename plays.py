"""Play names for the matchup report, read from a PRIVATE playbook CSV.

The CSV (Team, Side, Formation, Set, Play) lives in a private repo so the full
list is never published. Reports only name a few plays per matchup.

Env:
  PLAYBOOK_TOKEN  read-only token for the private repo (Actions secret)
  PLAYBOOK_REPO   default Zaytovian/madden-playbooks
  PLAYBOOK_FILE   default madden27_team_playbooks.csv
  PLAYBOOK_CSV    optional local file path, used instead of the private repo
If the file can't be read, the report is still built, just without play names.
"""
import csv, io, os, re, urllib.error, urllib.parse, urllib.request

# League nicknames that differ from the playbook names.
ALIASES = {"bucs": "buccaneers", "niners": "49ers", "pats": "patriots", "jags": "jaguars",
           "hawks": "seahawks", "fins": "dolphins", "cards": "cardinals", "vikes": "vikings",
           "redskins": "commanders", "footballteam": "commanders"}
FORMATIONS = {"Gun": "Shotgun", "Strong": "Strong I", "Weak": "Weak I", "46": "4-6"}
KEEP = {"PA", "HB", "FB", "TE", "WR", "QB", "RB", "RPO", "FS", "SS", "LB", "CB", "DB", "FK", "DBL", "WK", "ZN"}


def key(name):
    k = (name or "").strip().lower().replace(" ", "")
    return ALIASES.get(k, k)


def _read():
    path = os.environ.get("PLAYBOOK_CSV")
    if path:
        with open(path, encoding="utf-8-sig") as f:
            return f.read()
    token = os.environ.get("PLAYBOOK_TOKEN", "").strip()
    if not token:
        print("PLAYBOOK_TOKEN is not set, so play names are skipped.")
        return None
    repo = os.environ.get("PLAYBOOK_REPO") or "Zaytovian/madden-playbooks"
    name = os.environ.get("PLAYBOOK_FILE") or "madden27_team_playbooks.csv"
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/contents/{urllib.parse.quote(name)}",
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github.raw+json",
                 "User-Agent": "madden-scout"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8-sig")


def load():
    """{team: {"off"|"def": [(formation, set, play), ...]}}, or {} if unavailable."""
    try:
        text = _read()
    except urllib.error.HTTPError as e:
        print(f"Could not read the private playbook file (GitHub said {e.code}). "
              "Check that PLAYBOOK_TOKEN has not expired.")
        return {}
    except (OSError, ValueError) as e:
        print(f"Could not read the private playbook file ({type(e).__name__}).")
        return {}
    books = {}
    for r in csv.DictReader(io.StringIO(text or "")):
        form = r["Formation"].replace(" front", "")
        side = "off" if r["Side"] == "Offense" else "def"
        books.setdefault(key(r["Team"]), {}).setdefault(side, []).append(
            (FORMATIONS.get(form, form), r["Set"], r["Play"]))
    return books


def mix(books, team, side):
    """{formation: share_percent} from the play list, or None."""
    rows = books.get(key(team), {}).get(side)
    if not rows:
        return None
    n = {}
    for form, _, _ in rows:
        n[form] = n.get(form, 0) + 1
    return {k: 100 * v / len(rows) for k, v in n.items()}


def pretty(play):
    return " ".join(w if w in KEEP or re.search(r"\d", w) else w.capitalize() for w in play.split())


def pick(rows, pattern, n=3, prefer=(), avoid=None):
    """Up to n matching plays, each from a different set and with a different name."""
    hits = [r for r in rows if re.search(pattern, r[2].upper()) and not (avoid and re.search(avoid, r[2].upper()))
            and r[0] not in ("Goal Line", "Hail Mary", "Prevent")]
    hits.sort(key=lambda r: (r[0] not in prefer, len(r[2])))
    out, sets, names = [], set(), set()
    for form, st, play in hits:
        if (form, st) in sets or play in names:
            continue
        sets.add((form, st)); names.add(play)
        out.append(f"{form} {st}: **{pretty(play)}**")
        if len(out) == n:
            break
    return out


MAN = r"\bMAN\b|COVER [01]\b|\bHOLE\b|ROBBER"
ZONE_SPY = r"(COVER [2-6]|TAMPA 2|QUARTERS).*\b(SPY|CONTAIN)\b"
SUB = ("Nickel", "Dime", "4-2-5", "3-3-5", "2-4-5", "Dollar")
RUNS = r"\b(INSIDE ZONE|DUO|STRETCH|HB DIVE|POWER|COUNTER)\b"


def _table(head, rows):
    rows = [r for r in rows if r[1] and r[2]]
    if not rows:
        return []
    return [f"| {head[0]} | {head[1]} | {head[2]} |", "|---|---|---|"] + \
        [f"| {a} | {'<br>'.join(b)} | {'<br>'.join(c)} |" for a, b, c in rows] + [""]


def watch_list(books, off_key, my_def, qb_can_run, avoid_man=False):
    """Dangerous plays in THEIR offense book, with calls from MY defense book.

    avoid_man: their receivers outrun my corners, so only suggest zone calls.
    If their book is unknown, the table lists my calls for each situation instead.
    """
    o, d = books.get(key(off_key), {}).get("off") or [], books.get(key(my_def), {}).get("def")
    if not d:
        return []
    call = lambda p: pick(d, p, 2, SUB, avoid=MAN if avoid_man else None)
    rows = [
        ("Deep shots", pick(o, r"VERTICAL|\bPOST\b|DEEP|SHOT", avoid=r"^(MTN |SHIFT )?PA\b"),
         call(r"COVER 4|QUARTERS|COVER 6")),
        ("Crossers", pick(o, r"\bMESH\b|CROSS|\bDRAG\b|\bDRIVE\b", avoid=r"^(MTN |SHIFT )?PA\b"),
         call(r"COVER 3|ROBBER|HOLE")),
        ("Play action", pick(o, r"^(MTN |SHIFT )?PA\b"), call(r"COVER 2|COVER 3")),
        ("Screens", pick(o, r"SCREEN|BUBBLE|SWING"), call(r"COVER 2|COVER 3" if avoid_man else r"COVER 1|2 MAN")),
    ]
    if qb_can_run:
        rows.insert(0, ("QB runs and options", pick(o, r"READ OPTION|\bOPTION\b|^QB |\bRPO\b"),
                        call(ZONE_SPY if avoid_man else r"\bSPY\b|CONTAIN") or call(r"COVER 3")))
    if not o:
        return ["| Against | Your call |", "|---|---|"] + \
            [f"| {a} | {'<br>'.join(c)} |" for a, _, c in rows if c] + [""]
    return _table(("Watch for", "In their book", "Your call"), rows)


def attack_list(books, my_off, cb_man, cb_zone, lb_zone, line_ovr, real_rush=False, star_safety=False):
    """Plays from MY offense book aimed at their weak spots.

    real_rush: they get plenty of sacks, so no long dropbacks, whatever the line's ratings say.
    star_safety: a 90+ safety owns the deep middle, so no posts, seams or verticals.
    """
    o = books.get(key(my_off), {}).get("off")
    if not o:
        return []
    L = []
    middle = r"\bPOST\b|SEAM|VERTICAL" if star_safety else None
    def add(why, pattern, avoid=None):
        avoid = "|".join(x for x in (avoid, middle) if x) or None
        got = pick(o, pattern, 3, avoid=avoid)
        if got:
            L.append(f"- **{why}:** " + "; ".join(got))
    if cb_zone and cb_man and cb_zone + 3 <= cb_man:
        add("Beat their zone corners", r"FLOOD|CURL FLAT|\bSAIL\b|SMASH|CORNER")
    elif cb_zone and cb_man and cb_man + 3 <= cb_zone:
        add("Beat their man corners", r"\bMESH\b|CROSS|\bDRAG\b|WHIP")
    if lb_zone and lb_zone < 66:
        add("Pick on their linebackers", r"SEAM|\bSTICK\b|ANGLE|TEXAS")
    if real_rush:
        add("Slow the pass rush", r"SCREEN")
    elif line_ovr and line_ovr < 80:
        if star_safety:
            add("Take shots outside", r"CORNER|WHEEL|FADE|SLUGGO|DEEP OUT")
        else:
            add("Take shots", r"VERTICAL|\bPOST\b|SHOT")
    add("Quick throws", r"SLANT|SPACING|HITCH|\bSTICK\b")
    add("Runs", RUNS, avoid=r"\bPA\b|FAKE|\bRPO\b|ALERT")
    return L + [""] if L else []
