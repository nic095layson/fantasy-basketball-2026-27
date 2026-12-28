#!/usr/bin/env python3
"""Co-GM library (Session 1 items 6-7): the league state as simulator rosters, the daily lineup,
games left this week, and the waiver scan. The waiver scoring is lifted, not rewritten, from
report/after-reports/draft-league-2026-10-14/waiver_moves.py (pwins on arena.team_week_model,
the 40 best undrafted by board value, every add x drop pair) and now reads the league state
instead of the draft board."""
import csv
import datetime
import json
import math
import os
import subprocess
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK = os.environ.get("DECK_REPO") or os.path.join(KIT, "..", "yahoo-fantasy-basketball")
for _p in (os.path.join(DECK, "scripts"), os.path.join(DECK, "arena")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import hoops  # noqa: E402
import arena  # noqa: E402

LINES_TAG = "v69"


def lines_label():
    """Owner 2026-10-26/27: the lines a run actually used: the season pool when SEASON_POOL is set (the morning run
    and the Sunday step set it), else the frozen tag. The brief and the forecast ledger both stamp this."""
    return "season pool" if os.environ.get("SEASON_POOL") else LINES_TAG

STATE = os.path.join(KIT, "data", "league_state.json")
SCHEDULE = os.path.join(KIT, "data", "league_schedule.json")
GAMES = os.path.join(KIT, "report", "schedule", "games-2026-27.csv")
OWNER_SEAT = 10
TEAM_CODE = {"CHO": "CHA", "BRK": "BKN", "PHO": "PHX"}  # Basketball-Reference -> pool/Yahoo codes
SLOTS = [("PG", ("PG",)), ("SG", ("SG",)), ("G", ("PG", "SG")), ("SF", ("SF",)), ("PF", ("PF",)),
         ("F", ("SF", "PF")), ("C", ("C",)), ("C", ("C",)), ("Util", None), ("Util", None)]
WAIVER_CANDIDATES = 40  # inherited from waiver_moves.py; stated to the owner before the first run
# owner pick 2026-11-03 (after-report-2026-11-03-waiver-readds.md, option 1; window chosen on the card, "3 days
# (Recommended)"): the "you dropped him <date>" note looks back over today and the two days before it. Display only.
WAIVER_DROP_WINDOW = 3


def load_pool():
    """The preseason v69 pool, or the season pool when SEASON_POOL names a deck-schema CSV (in-season tool,
    2026-10-19: data/season/pool_season.csv from season_lines.py; the brief, preview and waiver scan then run on the
    blended lines and say so)."""
    global _POOL_LOADED
    hoops.DATA_PATH = os.environ.get("SEASON_POOL") or os.path.join(DECK, "arena", "results", f"players_{LINES_TAG}.csv")
    _POOL_LOADED = os.path.abspath(hoops.DATA_PATH)
    P = hoops.zscores(hoops.load_players())
    return P, {p["player"]: p for p in P}


_POOL_LOADED = None  # the pool file load_pool last read (absolute path); None before any load


def pool_guard():
    """Owner 2026-11-10 (audit F4): the simulator plays the pool SEASON_POOL names when it RUNS (league_sim --pool),
    while the rosters handed to it carry the lines load_pool read earlier. If the variable changed in between, the
    simulation would silently play another pool than the one loaded (the 11-10 title-drop trace ran two rows that
    way). Refuse instead. No load yet: nothing to compare, nothing refused."""
    now = os.path.abspath(os.environ.get("SEASON_POOL") or os.path.join(DECK, "arena", "results", f"players_{LINES_TAG}.csv"))
    if _POOL_LOADED is not None and now != _POOL_LOADED:
        raise RuntimeError(f"pool changed between load_pool and the simulator: loaded {_POOL_LOADED}, "
                           f"the simulator would play {now}; call load_pool again after changing SEASON_POOL")
    return None


def rosters(state, by, include_il=False):
    # owner 2026-10-20 (D-IS-8): an IL player counts as zero (absent from the simulation) until he is on the active roster
    # owner 2026-11-09 (pick "Simulate them"): a rostered player the intake carried as unpooled (no deck pool row) is
    # simulated when the pool in use has his row: the season pool's auto season line (season_lines.auto_rows)
    return {t["seat"]: team_roster(t, by, include_il) for t in state["teams"]}


def team_roster(t, by, include_il=False, strict=True):
    """One team's simulation roster (owner 2026-11-10, audit F1: the one build for the simulator, the Monday fit and
    the week card's season cost). Active players, then the team's unpooled players the pool in use has a row for.
    strict: a listed player with no row is a KeyError, as rosters() always was; strict=False skips him (the fit and
    the week card read a week's frozen lines, which may lack a name)."""
    r = [by[p["player"]] for p in t["players"]
         if (include_il or p.get("slot") != "IL") and (strict or p["player"] in by)]
    have = {p["player"] for p in r}
    r += [by[u["player"]] for u in t.get("unpooled") or []
          if u.get("player") in by and u["player"] not in have and (include_il or u.get("slot") != "IL")]
    return r


# ---------------------------------------------------------------- daily lineup
def open_slots(taken):
    """SLOTS less the ones already held (owner 2026-12-28: a starter whose game has started is locked in his slot).
    taken: Yahoo slot names. A name with no slot of its own left still takes one, the last."""
    out = list(SLOTS)
    for t in taken:
        i = next((i for i, (name, _) in enumerate(out) if name.upper() == t.upper()), len(out) - 1)
        if out:
            out.pop(i)
    return out


def daily_lineup(players, slots=None):
    """Players: dicts with player, positions (Yahoo eligibility), value, availability.
    Starts as many as the ten slots allow, preferring higher value: players are added in value
    order and each may displace a lower-valued assignment only along an augmenting path
    (Kuhn's matching), so a flex star moves aside rather than strand a specialist. Out
    (availability 0) never starts. slots: the slots to fill (default the ten; open_slots gives fewer).
    Returns ([(slot, player)], [benched])."""
    slots = SLOTS if slots is None else slots
    cand = sorted((p for p in players if p["availability"] > 0), key=lambda p: -p["value"])
    owner = [None] * len(slots)

    def fits(p, i):
        el = slots[i][1]
        return el is None or any(x in el for x in p["positions"])

    def place(k, seen):
        for i in range(len(slots)):
            if i in seen or not fits(cand[k], i):
                continue
            seen.add(i)
            if owner[i] is None or place(owner[i], seen):
                owner[i] = k
                return True
        return False

    started = set()
    for k in range(len(cand)):
        if place(k, set()):
            started.add(k)
    lineup = [(slots[i][0], cand[k]["player"]) for i, k in enumerate(owner) if k is not None]
    bench = [cand[k]["player"] for k in range(len(cand)) if k not in started]
    return lineup, bench


# ---------------------------------------------------------------- schedule
def load_games(path=GAMES):
    return [(r["date"], r["visitor"], r["home"]) for r in csv.DictReader(open(path, encoding="utf-8"))]


def games_left(games, start, end):
    left = {}
    for d, v, h in games:
        if start <= d <= end:
            for t in (v, h):
                t = TEAM_CODE.get(t, t)
                left[t] = left.get(t, 0) + 1
    return left


def week_of(date):
    """The Yahoo week containing `date` from the kit's calendar (build_schedule.weeks)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_schedule", os.path.join(KIT, "report", "schedule", "build_schedule.py"))
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    d = datetime.date.fromisoformat(date)
    for n, s, e in bs.weeks():
        if s <= d <= e:
            return n, s.isoformat(), e.isoformat()
    raise ValueError(f"{date} is outside the 2026-27 fantasy calendar")


# ---------------------------------------------------------------- waiver scan (waiver_moves.py, lifted)
CATS = hoops.CATS


def _pcat(m, om, c, shock=0.0):
    # shock: the shared games shock's SD. The season card (pwins) passes arena.TEAM_WEEK_SHOCK (Council 2026-11-16,
    # owner: "Have council deliberate the two open decisions and proceed", 5-0): its edge is the simulator's marginal,
    # and arena.simulate_seasons draws each team's counting categories around shock * mu with shock ~ Normal(1, SD),
    # so a counting category carries shock^2 * mu^2 per team. The week card's in-week chances (week_matchup, on
    # totals partly already played) call this without it.
    v = m[1][c] + om[1][c]
    if shock and c in hoops.COUNT_COLS:
        v += shock ** 2 * (m[0][c] ** 2 + om[0][c] ** 2)
    d = (m[0][c] - om[0][c]) / (math.sqrt(v) or 1e-9)
    pr = 0.5 * (1 + math.erf(d / math.sqrt(2)))
    return (1 - pr) if c == "TO" else pr


def pwins(my, opps):
    return sum(_pcat(my, om, c, arena.TEAM_WEEK_SHOCK) for om in opps for c in CATS) / len(opps)


# owner 2026-10-28 ("Status gate (Recommended)"): the waiver scan and streaming read the day's injury status for the
# unrostered. The kit's tag (hoops.availability) is a season judgement and an untagged player reads 1.0, so on 10-28 a
# player Yahoo listed Out (Jalen Williams, ankle surgery) was the brief's top add. Yahoo's letter (the pinned available
# list) wins; ESPN's injury feed covers players that list omits. Stated to the owner before the build:
#   Out = Yahoo O or NA (status_feed.TIERS 0.00) or ESPN "Out"     -> set aside from the scan and streaming, named
#   D, Q, P, ESPN Day-To-Day                                       -> kept at full season value, flagged; streaming
#                                                                     scales this week's games by the tier
#   ESPN Day-To-Day = 0.50: the feed has no finer grade (Yahoo's Q tier)
# Registered uncalibrated (D-WS-1, owner 2026-10-28 "proceed"), beside status_feed.TIERS.
ESPN_TIERS = {"Out": ("out", 0.00), "Day-To-Day": ("day-to-day", 0.50)}
# owner 2026-10-28 (item 5, "Use ESPN return date (Recommended)"): an Out that ESPN expects back at most this many days
# after the brief's date stays in the waiver scan at full season value, flagged with the date; streaming counts its
# games from that date. An Out with no ESPN return date stays set aside. 7 is a stated default, uncalibrated (D-WS-2).
# owner 2026-11-17 (card: "Both fixes", after Tobias Harris passed this line on 13 mornings with a return date ESPN moved
# five times): with the pinned feeds of the days before, the line measures the whole absence, from the first day of the
# unbroken run of Out listings to the return date. Without those feeds it reads as before. The same 7, no new constant.
SHORT_OUT_DAYS = 7
# owner 2026-12-28 ("1", ESPN return dates at their real rate; for Monday 2027-01-04): from ESPN's expected return date on,
# the share of his club's games a listed player played, by the letter he carried that morning. Measured on every morning file
# 2026-10-21 to 2026-12-27, the later days of the running fantasy week, rostered players and Yahoo's free agents: Out or
# Doubtful 0.400 (95% by player 0.336-0.477, 1,324 player-games, 135 players), Questionable 0.653 (0.588-0.720, 828), Probable
# 0.867 (0.776-0.943, 105). Until then every one of them counted as certain (1.0, owner 2026-11-16). (today's availability
# up to, share); a player with no letter stays at 1.0. Record: report/after-reports/january-fixes-2026-12-28/return_rate.json.
RETURN_SHARE = ((0.25, 0.40), (0.50, 0.65), (0.75, 0.87))


def return_share(a):
    """The chance that a player at today's availability `a` (status_feed.TIERS) plays a club game on or after ESPN's
    expected return date (RETURN_SHARE); 1.0 above the last tier, a player with no letter."""
    return next((share for top, share in RETURN_SHARE if a <= top), 1.0)


class StatusMissing(Exception):
    pass


def espn_history(date, status_dir=None, days=None):
    """{day: ESPN injury rows} for the `days` (SHORT_OUT_DAYS) days before `date`, from the pinned feeds in data/status:
    a day's morning pin, else its afternoon one; a day with neither is absent, and fa_status stops its walk there."""
    status_dir = status_dir or os.path.join(KIT, "data", "status")
    d0, out = datetime.date.fromisoformat(date), {}
    for k in range(1, (SHORT_OUT_DAYS if days is None else days) + 1):
        day = (d0 - datetime.timedelta(days=k)).isoformat()
        for name in (f"espn_injuries_{day}.json", f"espn_injuries_{day}_pm.json"):
            path = os.path.join(status_dir, name)
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    out[day] = json.load(f)["rows"]
                break
    return out


def out_since(P, history, date, names):
    """For each of `names` (pool names that are Out on `date`): the first day of the unbroken run of days, ending the
    day before `date`, on which the pinned ESPN feed listed him Out. A day with no feed, or one that does not list him
    Out, ends his run. Walks back SHORT_OUT_DAYS days: a longer run cannot be a short absence."""
    import league_intake as LI
    live, first, d0 = set(names), {}, datetime.date.fromisoformat(date)
    for k in range(1, SHORT_OUT_DAYS + 1):
        day = (d0 - datetime.timedelta(days=k)).isoformat()
        rows = (history or {}).get(day)
        if rows is None or not live:
            break
        res, _ = LI.resolve([r["player"] for r in rows], P, {})
        listed = {res[r["player"]] for r in rows
                  if r["player"] in res and (ESPN_TIERS.get(r["status"]) or (None, None))[1] == 0}
        live &= listed
        for n in live:
            first[n] = day
    return first


def fa_status(P, yahoo, espn, date=None, history=None):
    """yahoo: the pinned available-player entries ({name, status}) or None when the pull has no list; espn: the pinned
    feed rows ({player, status, return_date}) or None when it was not read. Returns {"by": {pool name: {code, source,
    availability, return_date, short_out}}, "sources": {...}}; availability None is a code the kit does not tier. Both
    None: StatusMissing. return_date is ESPN's expected return wherever ESPN lists the player (a Yahoo letter included);
    short_out marks an Out back within SHORT_OUT_DAYS of `date` (never without the day's date). history (espn_history:
    the pinned feeds of the days before) makes that a short ABSENCE: an Out the feed has listed since out_since is short
    only when out_since to the return date is within SHORT_OUT_DAYS too; long_out marks the Out this rule alone set
    aside, and out_capped a run that reached the walk's limit (he has been Out since that day or earlier). The three
    keys are present only for a player with such a run."""
    if yahoo is None and espn is None:
        raise StatusMissing("no Yahoo available-player list and no ESPN injury feed for the day")
    import league_intake as LI
    import status_feed as SF
    by, ret = {}, {}
    if espn is not None:
        res, _ = LI.resolve([r["player"] for r in espn], P, {})
        for r in espn:
            if r["player"] in res:
                t = ESPN_TIERS.get(r["status"])
                ret[res[r["player"]]] = r.get("return_date")
                by[res[r["player"]]] = {"code": r["status"], "source": "espn", "availability": t[1] if t else None}
    if yahoo is not None:
        res, _ = LI.resolve([e["name"] for e in yahoo], P, {})
        for e in yahoo:
            n = res.get(e["name"])
            if n is None:
                continue
            st = e.get("status") or None
            if st is None:
                by.pop(n, None)       # listed by Yahoo with no letter: Yahoo's word wins over ESPN's
            else:
                by[n] = {"code": st, "source": "yahoo",
                         "availability": SF.TIERS[st][1] if st in SF.TIERS else None}
    since = out_since(P, history, date, [n for n, s in by.items() if s["availability"] == 0]) if (date and history) else {}
    for n, s in by.items():
        s["return_date"] = ret.get(n)
        back = datetime.date.fromisoformat(s["return_date"][:10]) if s["return_date"] else None
        near = bool(date and s["availability"] == 0 and back and
                    (back - datetime.date.fromisoformat(date)).days <= SHORT_OUT_DAYS)
        if n in since:
            first = datetime.date.fromisoformat(since[n])
            s["out_since"] = since[n]
            # the walk stops at SHORT_OUT_DAYS: a run that reaches it began that day or earlier
            s["out_capped"] = (datetime.date.fromisoformat(date) - first).days >= SHORT_OUT_DAYS
            s["long_out"] = bool(near and (back - first).days > SHORT_OUT_DAYS)
        s["short_out"] = near and not s.get("long_out", False)
    return {"by": by, "sources": {"yahoo": yahoo is not None, "espn": espn is not None}}


def waiver_info(P, yahoo, moves_by_day, seat=OWNER_SEAT):
    """Owner pick 2026-11-03 (display only; nothing ranks on it): for a waiver-scan or streaming pick, Yahoo's waiver
    date and the day the owner's seat dropped him. yahoo: the pin's free_agents.freeAgents rows, or None when the day
    has no pin; only acquisitionState "waivers" gives a date (Yahoo's calendar date, no time). A player missing from the
    100-row list gets nothing: unknown, not free. moves_by_day: {date: [league_moves records]} for the look-back window
    (daily_brief.own_moves); the seat's "dropped" names, latest date kept. Every name resolves through league_intake's
    resolver, never a raw string (the pin spells him "Bobby Portis Jr."). Returns {"read": bool, "by": {pool name:
    {"waiver_date", "own_drop_date"}}}."""
    import league_intake as LI
    by = {}
    row = lambda n: by.setdefault(n, {"waiver_date": None, "own_drop_date": None})
    if yahoo is not None:
        res, _ = LI.resolve([e["name"] for e in yahoo], P, {})
        for e in yahoo:
            n = res.get(e["name"])
            if n is not None and e.get("acquisitionState") == "waivers" and e.get("waiverDate"):
                row(n)["waiver_date"] = e["waiverDate"]
    for day in sorted(moves_by_day or {}):
        for rec in moves_by_day[day] or []:
            for m in rec.get("moves") or []:
                if m.get("seat") != seat:
                    continue
                dropped = m.get("dropped") or []
                res, _ = LI.resolve(dropped, P, {})
                for name in dropped:
                    row(res.get(name, name))["own_drop_date"] = day
    return {"read": yahoo is not None, "by": by}


def free_agents(P, state, status, n=WAIVER_CANDIDATES):
    """The n best unrostered pool players by board value after the status gate, and the players the gate set aside
    (Out beyond the short-Out line, or a code the kit does not tier) from among the n the scan would otherwise have
    taken. A short Out stays in, flagged by its status entry."""
    rostered = {p["player"] for t in state["teams"] for p in t["players"]}
    # owner 2026-11-16: a rostered player outside the pool (an auto row) is held in state["unpooled"], not in a team's
    # players; he is not claimable, so he is never a waiver candidate
    rostered |= {u["player"] for u in (state.get("unpooled") or [])}
    veto = hoops.do_not_draft()
    pool = sorted((p for p in P if p["player"] not in rostered and hoops.availability(p) > 0 and p["player"] not in veto),
                  key=lambda p: -hoops.adj_value(p, ()))
    fa, aside = [], []
    for p in pool:
        s = status["by"].get(p["player"])
        if s and (s["availability"] is None or (s["availability"] <= 0 and not s.get("short_out"))):
            if len(fa) + len(aside) < n:
                aside.append({"player": p["player"], "code": s["code"], "source": s["source"],
                              "return_date": s.get("return_date"),
                              "reason": "out" if s["availability"] is not None else "unknown status code, not guessed",
                              **({k: s[k] for k in ("out_since", "out_capped", "long_out")} if "out_since" in s else {})})
            continue
        fa.append(p)
        if len(fa) == n:
            break
    return fa, aside


def waiver_pairs(ros, fa, owner=OWNER_SEAT):
    # the season tools run on arena.SEASON_CV, the per-game variation fitted to the 2025-26 game logs (D-ZS-3, owner
    # 2026-10-21 "Season tools only"); the draft engine's arena.CV stays frozen with the draft page
    cv = arena.SEASON_CV
    opp = [arena.team_week_model(r, cv) for s, r in ros.items() if s != owner]
    mine = ros[owner]
    base = pwins(arena.team_week_model(mine, cv), opp)
    pairs = []
    for a in fa:
        for d in mine:
            m = arena.team_week_model([x for x in mine if x is not d] + [a], cv)
            pairs.append({"add": a["player"], "add_team": a["team"], "drop": d["player"],
                          "d_ecw": round(pwins(m, opp) - base, 4)})
    pairs.sort(key=lambda x: -x["d_ecw"])
    return base, pairs


def streaming(candidates, drop_games, n=5):
    """Free agents worth a stream: more expected games left this week than the player they would replace,
    ranked by per-game board value (negative values rank too: below the pool mean is not zero). Expected games are
    games left x the day's status tier (owner 2026-10-28; a candidate without one reads as healthy); a short Out's are
    its games on or after ESPN's return date (item 5) x the measured share (return_share, owner 2026-12-28)."""
    rows = [dict(r, exp_games=round(r["games_from_return"] * return_share(0.0), 2) if "games_from_return" in r
                 else round(r["games_left"] * r.get("availability", 1.0), 2)) for r in candidates]
    ok = [r for r in rows if r["exp_games"] > drop_games]
    return sorted(ok, key=lambda r: (-r["value_per_game"], -r["exp_games"]))[:n]


def stream_rows(fa, status, games, date, end, value=None):
    """The streaming candidates from the gated free agents: games left this week, per-game board value, the day's
    status tier, and for a short Out the games on or after ESPN's return date (owner 2026-10-28, item 5)."""
    value = value or (lambda p: round(hoops.adj_value(p, ()), 2))
    left = games_left(games, date, end)
    rows = []
    for p in fa:
        s = status["by"].get(p["player"])
        r = {"player": p["player"], "team": p["team"], "games_left": left.get(p["team"], 0), "value_per_game": value(p),
             "availability": s["availability"] if s else 1.0}
        if s:
            r["status"] = s["code"]
            if s.get("short_out"):
                r["games_from_return"] = games_left(games, max(date, s["return_date"][:10]), end).get(p["team"], 0)
                r["return_date"] = s["return_date"][:10]
        rows.append(r)
    return rows


# ---------------------------------------------------------------- simulator bridge
def sim_state(ros, windows=None):
    """The simulator's state. windows (owner 2026-10-31, the IL-return scenarios): {seat: {player: (from_week, to_week)}};
    a pick in it carries the window and counts only inside it. None, the state as before, byte for byte."""
    picks = []
    for s, r in sorted(ros.items()):
        for p in r:
            pk = {"slot": s, "player": p["player"]}
            w = (windows or {}).get(s, {}).get(p["player"])
            if w:
                pk["from_week"], pk["to_week"] = int(w[0]), int(w[1])
            picks.append(pk)
    return {"teams": len(ros), "picks": picks}


def sim_pool_names(path=None):
    """The names the deck's season simulator can play: the pool it is given (SEASON_POOL, owner 2026-10-26), else its
    frozen players_<LINES_TAG>.csv."""
    with open(path or os.path.join(DECK, "arena", "results", f"players_{LINES_TAG}.csv"), encoding="utf-8") as f:
        return {r["player"] for r in csv.DictReader(f)}


class RosterLimitError(Exception):
    pass


def active_limit():
    """Owner 2026-11-24 ("Fix the simulator first"): the players a team may carry outside IL, read from the league's
    settings record (every roster position but IL; 13 in this league)."""
    with open(os.path.join(KIT, "data", "league_settings.json"), encoding="utf-8") as f:
        return sum(1 for x in json.load(f)["roster_positions"]["value"] if x != "IL")


def over_active_limit(ros, windows, weeks, limit):
    """Each (seat, week) where more than `limit` players are active: a player with a window counts only inside it."""
    out = []
    for s, r in sorted(ros.items()):
        w = (windows or {}).get(s, {})
        for wk in range(1, weeks + 1):
            n = sum(1 for p in r if p["player"] not in w or w[p["player"]][0] <= wk <= w[p["player"]][1])
            if n > limit:
                out.append(dict(seat=s, week=wk, active=n))
    return out


def on_two_rosters(ros, windows, weeks):
    """Each player active on two seats' rosters in the same week (owner 2026-11-24: a hand-built arm put a player the
    day's records had on another team on the owner's roster). A traded player, out of one window and into the other,
    is never on both."""
    seen = {}
    for s, r in ros.items():
        w = (windows or {}).get(s, {})
        for p in r:
            lo, hi = w.get(p["player"], (1, weeks))
            seen.setdefault(p["player"], []).append((s, set(range(max(lo, 1), min(hi, weeks) + 1))))
    out = []
    for n, sl in sorted(seen.items()):
        if len(sl) > 1 and any(a[1] & b[1] for i, a in enumerate(sl) for b in sl[i + 1:]):
            out.append(dict(player=n, seats=sorted(s for s, _ in sl)))
    return out


def run_league_sim(ros, seed, seasons, workdir, tag="cur", windows=None, patch=None, active_limit=None):
    # owner 2026-11-24 ("Fix the simulator first"): the simulator plays any roster it is handed, and one extra active
    # player moved the owner's title share about 12 points on 2026-11-24, so a hand-built trade arm with 14 active read
    # as a huge gain. With active_limit (co_gm.active_limit()), a roster over it in any week is refused before
    # simulating. Off by default: the IL-return step's "room rule flipped" band plays 15 on purpose, for every team.
    if active_limit is not None:
        with open(SCHEDULE, encoding="utf-8") as f:
            weeks = int(json.load(f)["regular_season_weeks"])
        dup = on_two_rosters(ros, windows, weeks)
        if dup:
            raise RosterLimitError(f"{dup[0]['player']} is active on two rosters in the same week (seats "
                                   f"{', '.join(str(x) for x in dup[0]['seats'])}); {len(dup)} player(s)")
        bad = over_active_limit(ros, windows, weeks, active_limit)
        if bad:
            b = bad[0]
            raise RosterLimitError(f"seat {b['seat']} has {b['active']} active players in week {b['week']} "
                                   f"(limit {active_limit}); {len(bad)} seat-week(s) over")
    # 2026-10-21 (owner option (b), data/pool_additions.csv): a rostered pickup the simulator's frozen pool lacks is left
    # out of the simulation, as an IL player is (D-IS-8), and named in the record's absent_from_sim
    # 2026-10-26 (owner, "use the season pool"): with SEASON_POOL set the simulator plays that pool (league_sim --pool),
    # the lines the board plays with the pickups in them; unset, the frozen v69 pool as before
    pool_guard()
    pool = os.path.abspath(os.environ["SEASON_POOL"]) if os.environ.get("SEASON_POOL") else None
    known = sim_pool_names(pool)
    absent = sorted(p["player"] for r in ros.values() for p in r if p["player"] not in known)
    ros = {s: [p for p in r if p["player"] in known] for s, r in ros.items()}
    sp = os.path.join(workdir, f"_state_{tag}_{seed}.json")
    op = os.path.join(workdir, f"_sim_{tag}_{seed}.json")
    json.dump(sim_state(ros, windows), open(sp, "w", encoding="utf-8"), ensure_ascii=False)
    # owner 2026-11-10 (decision card): an optional constants patch, handed over as the Monday sweep hands its own
    # (league_sim --patch); the live constants are untouched and no patch means the command as before
    pp = os.path.join(workdir, f"_patch_{tag}_{seed}.json") if patch else None
    if pp:
        json.dump(patch, open(pp, "w", encoding="utf-8"))
    subprocess.run([sys.executable, os.path.join(DECK, "arena", "mocks", "league_sim.py"), sp, LINES_TAG,
                    str(seasons), str(seed), op, "--schedule", SCHEDULE, "--season-cv"] + (["--pool", pool] if pool else [])
                   + (["--patch", pp] if pp else []),
                   check=True, capture_output=True)
    rec = json.load(open(op, encoding="utf-8"))
    for f in (sp, op, pp):
        if f:
            os.remove(f)
    # absent_from_sim counts rostered active players that reached `ros` (state teams[].players, which the intake fills
    # from the deck pool + pool_additions.csv) but whose names the simulator's pool lacks; a state "unpooled" player
    # reaches `ros` only when the pool has his row (an auto season line, rosters() since 2026-11-09), and then he is in
    # the simulator's pool too, so he is never counted here
    rec["absent_from_sim"] = absent
    return rec
