#!/usr/bin/env python3
"""Week matchup (owner 2026-10-21: "After each morning refresh pull, I'd like the "Today" tab to show a Week 1
Categories against my opponent, updated from the game results the day prior. Then, using the data and projections
you have for the games remaining in the matchup this week, show a "faded" color which are the projections ... if one
of my lower valued players on my team - IF they have completed their games for the week, this tool can forecast what
free agent player pickups could contribute to me winning the categories I am deficient in").

Writes report/briefs/week_matchup_<date>.json, which the Season Deck draws on its Today tab. Method, stated to the
owner before the first run (2026-10-21):
  M1 window      the Yahoo week from the kit calendar (co_gm.week_of); to date = box scores from the week's first day
                 through yesterday; remaining = NBA games from today through the week's last day (bref schedule).
  M2 to date     Yahoo's own week totals (owner 2026-10-21, "A"): the current week's get_matchups values read through
                 Flaim at the morning pull (data/source/flaim/pull_<date>.json), so through yesterday's games. The
                 reconstruction still runs as the cross-check, and every stat where it differs from Yahoo is listed.
                 A day whose Yahoo lineup is pinned (get_roster with as_of_date, in this week's pulls; owner
                 2026-10-22, "Read daily rosters") counts the box lines of the players in an active slot that day (not
                 BN, IL or IL+), so a player dropped after playing still counts on his day. Any other day falls back:
                 every non-IL player on the current roster who played counts; on a day more than ten of a team's
                 players played, the ten counted are the brief's daily-fill rule (co_gm.daily_lineup: positions, then
                 board value). The record names each day's source (rebuild_rosters). No pull, no week in it, or a
                 matchup that does not name both teams: the reconstruction is the column, and the record says why.
  M3 projection  season-pool per-game line (SEASON_POOL, the brief's blended lines) x each remaining game x today's
                 availability from the status file (no row: 1.0, the brief's rule); the same ten-slot fill each day;
                 IL counts 0 (D-IS-8). Owner 2026-11-16 ("Build both fixes"): on a day after today, a player whose ESPN
                 return date (espn_injuries_<date>.json beside the status file) is on or before that day counts 1.0;
                 no return date keeps today's tag all week. A team's unpooled rows (auto-row players) count through
                 their pool line; an IL-slot unpooled row counts 0.
  M4 percentages FG% and FT% are total makes / total attempts, actual plus projected; makes projected as line % x
                 attempts.
  M5 leader      higher final wins; TO lower wins; equal (or no attempts) is a tie. Point estimates, no probability.
  M6 drop        "finished" = 0 NBA games from today through the week's end; "lower valued" = board value
                 (hoops.adj_value, the brief's streaming measure) below the active roster's median.
  M7 pickups     Yahoo's available-player list from the same pull (owner 2026-10-21, "D"; Flaim returns at most 100,
                 ordered by Yahoo-wide ownership), each added in place of the finished player from today on; ranked by
                 projected category wins gained (ties count half), then by the share of each losing category's gap
                 closed. A listed player's Yahoo letter sets his availability (status_feed.TIERS); O and NA are out, a
                 letter the kit does not tier is set aside and named, never guessed; a name the season pool cannot
                 resolve is named as not projected; one the league state still shows rostered, on the do-not-draft
                 list, or out in the kit pool is skipped and named. No list in the pull: every pooled free agent (not
                 rostered, availability > 0, not on the do-not-draft list), as before. A free agent absent from his
                 team's last box score in the past week is flagged, not dropped. Waiver players cannot be told apart
                 from free agents.
  M8 this week   owner 2026-10-22 (P1, "Full build"): each category's chance of winning is the normal approximation
                 on the final totals (co_gm._pcat): to date is fixed; each remaining started game adds
                 a*(x*cv)^2 + a*(1-a)*x^2 to a counting stat's variance (arena.SEASON_CV, the compound sum of
                 team_week_model one game at a time) and a*attempts*p*(1-p) to the makes, FG%/FT% then
                 x PCT_MIX_INFL^2 / total attempts^2; no remaining variance and a level total is a tie (0.5). The
                 shared weekly shock (TEAM_WEEK_SHOCK) is left out: the games come from the real schedule. A free
                 agent's worth this week is the change in expected categories won (the sum of the nine changes in
                 P(win), exact by linearity), in place of the drop candidate that helps most; candidates are the
                 active players below the median value (M6's measure), finished or not; the swap starts tomorrow
                 (waivers cannot be told apart, so the conservative day). The season cost of that drop is the change
                 in expected weekly categories against the other eleven teams (co_gm.waiver_pairs' measure).

    python3 scripts/week_matchup.py --date YYYY-MM-DD [--out-dir report/briefs] [--yahoo-pull PATH]
Prints 'WEEK MATCHUP: PASS — ...' and exits 0, or 'WEEK MATCHUP: FAIL — ...' and exits 1.
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import box_pull as BP  # noqa: E402
import co_gm as CG  # noqa: E402
import flaim_live as FL  # noqa: E402
import league_intake as LI  # noqa: E402
import status_feed  # noqa: E402

KIT = CG.KIT
OUTDIR = os.path.join(KIT, "report", "briefs")
ACTUALS = os.path.join(KIT, "data", "actuals")
STATUS = os.path.join(KIT, "data", "status")
PULLS = FL.PIN_DIR  # data/source/flaim/pull_<date>.json, pinned by league_live
CATS = ["FG%", "FT%", "3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO"]
STATS = ["fgm", "fga", "ftm", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"]
PICKUPS_SHOWN = 5
COUNT = {"3PTM": "tpm", "PTS": "pts", "REB": "reb", "AST": "ast", "ST": "stl", "BLK": "blk", "TO": "tov"}
LOOKBACK_DAYS = 7  # how far back a free agent's last team game is looked for (the missed-game flag)
BENCH_SLOTS = ("BN", "IL", "IL+")  # Yahoo slots whose games do not count
SEASON_POOL_DEFAULT = os.path.join(CG.KIT, "data", "season", "pool_season.csv")  # the blended lines (season_lines.py)
# owner 2026-10-22 (the 3 PM lineup check and the Today tab's free-agent notice): the bars, stated before the build
LINEUP_D_EXP = 0.05   # expected categories won this week that starting him today must add; owner 2026-10-23: the only
                      # bar for a starter who also plays ("if it would better help me win this week's matchup")
FA_NOTICE_GAP = 1.0   # season value per game a free agent must beat my weakest non-IL player by
FA_NOTICE_TOP = 3
FA_NOTICE_D_EXP = 0.10  # expected categories this week the This Week table's best move must add to be named
# owner 2026-12-22 (card "Fix it now"): the share of a swap's promised gain that came true, printed beside the promise.
# Measured by replaying this card's formulas on weeks 2-6 and 8 for all 12 teams, scored on real box scores and lineups:
# the day's best swap at FA_NOTICE_D_EXP or more delivered 0.47 of its promise (0.33 to 0.55 across eight ways of
# choosing pickups). Display only: no ranking and no forecast reads it.
# Record: report/after-reports/pickup-promise-2026-12-22/record.json
PICKUP_DELIVERED = 0.5
# Council 4-1 (2026-12-28): on a week's last day the best swap that costs the season nothing is named when its gain prints
# as +0.01 or more
NO_COST_MIN = 0.005


def _d(s):
    return datetime.date.fromisoformat(s)


def days_to_date(date, wstart):
    out, d = [], _d(wstart)
    while d < _d(date):
        out.append(d.isoformat()); d += datetime.timedelta(days=1)
    return out


def days_remaining(date, wend):
    out, d = [], _d(date)
    while d <= _d(wend):
        out.append(d.isoformat()); d += datetime.timedelta(days=1)
    return out


def zero():
    return {k: 0 for k in STATS}


def add(a, b):
    return {k: a[k] + b[k] for k in STATS}


def _card_name(p, index):
    """The name a box line is read under: the record's pool name, or, given the card's own names, the one its source
    spelling (then its pool name) matches there (owner 2026-10-22: the box pull files lines under the kit file's
    spelling, the rosters carry Yahoo's — "Darius Acuff" / "Darius Acuff Jr.", "Cam Johnson" / "Cameron Johnson")."""
    if index is None:
        return p.get("pool_name")
    return BP.match_name(p["name"], index) or (BP.match_name(p["pool_name"], index) if p.get("pool_name") else None)


def played(rec, names=None):
    """{name: box line} for players who played a regular-season game in one data/actuals record, keyed by pool name,
    or by the card's own spelling when its names are given."""
    regular = {g["espn_id"] for g in rec.get("games", []) if g.get("season_type") == 2}
    index = BP.name_index(names) if names is not None else None
    out = {}
    for p in rec.get("players", []):
        n = _card_name(p, index)
        if n and not p.get("dnp") and p.get("game") in regular:
            out[n] = {k: p.get(k) or 0 for k in STATS}
    return out


# Owner 2026-12-18 (council verdict 4-1, card "Labels and horizons"): a move's add or drop is labelled when his line
# rests on few games this season or his minutes have moved. Display only: no projection reads these. Both thresholds
# are hand-set (stated to the owner before the first run), not fitted.
FORM_THIN_GAMES = 8   # fewer games than this this season: the line is not yet proven
FORM_TREND = 0.20     # last-5 minutes this far above or below the season average: a trend


def form_label(mins):
    """mins: a player's minutes, game by game in date order. {kind: thin, games} under FORM_THIN_GAMES games;
    {kind: falling | rising, games, last5, season} when the last five games' average is FORM_TREND or more off the
    season's; None otherwise."""
    n = len(mins)
    if n < FORM_THIN_GAMES:
        return dict(kind="thin", games=n)
    season, last = sum(mins) / n, sum(mins[-5:]) / 5
    if season and abs(last / season - 1) >= FORM_TREND:
        return dict(kind="rising" if last > season else "falling", games=n, last5=round(last, 1), season=round(season, 1))
    return None


def minutes_form(actuals_dir, before, names):
    """{name: form_label} for each name, from every regular-season box score in actuals_dir dated before `before`
    (the run's own day is not yet played), read under the card's spelling; a DNP is not a game."""
    index, mins = BP.name_index(names), {}
    for f in sorted(os.listdir(actuals_dir)) if os.path.isdir(actuals_dir) else []:
        if not f.endswith(".json") or f[:-5] >= before:
            continue
        with open(os.path.join(actuals_dir, f), encoding="utf-8") as fh:
            rec = json.load(fh)
        regular = {g["espn_id"] for g in rec.get("games", []) if g.get("season_type") == 2}
        for p in rec.get("players", []):
            n = _card_name(p, index)
            if n and not p.get("dnp") and p.get("game") in regular and p.get("min") is not None:
                mins.setdefault(n, []).append(p["min"])
    return {n: form_label(mins.get(n, [])) for n in names}


def _fill(players, slots=None):
    """co_gm.daily_lineup over dicts with player, positions, value, availability: (counted names, benched names)."""
    lineup, bench = CG.daily_lineup(players, slots)
    return [p for _, p in lineup], bench


def to_date(roster, days, lineups=None, recs=None):
    """roster: [{player, positions, value}]; days: {date: {name: box}}. The counted totals under M2: a day with the
    team's Yahoo lineup (lineups: {date: dated Flaim roster}, recs: {date: that day's box-score record}) counts the
    players in an active slot, read under the lineup's spelling; any other day falls back to today's roster. `players`
    carries each counted player's own sum and games (owner 2026-10-23, the matchup board), under the name counted."""
    t, out, per = zero(), {}, {}
    for d in sorted(days):
        if lineups and d in lineups and recs and d in recs:
            slots = {_alias(p["name"]): p.get("selectedPosition") or "BN" for p in lineups[d].get("players", [])}
            box = played(recs[d], names=list(slots))
            counted = [n for n in slots if n in box and slots[n] not in BENCH_SLOTS]
            benched = [n for n in slots if n in box and slots[n] in BENCH_SLOTS]
            source = "yahoo"
        else:
            box = days[d]
            counted, benched = _fill([dict(r, availability=1.0) for r in roster if r["player"] in box])
            source = "today"
        for n in counted:
            t = add(t, box[n])
            pl = per.setdefault(n, dict(to_date=zero(), games=0))
            pl["to_date"] = add(pl["to_date"], box[n]); pl["games"] += 1
        out[d] = dict(counted=counted, benched=benched, roster=source)
    return dict(totals=t, days=out, players=per)


def week_lineups(pull_path, ws, date, by="name"):
    """{Yahoo team name: {date: dated roster}} for the week's days before `date`, from the dated rosters pinned in
    this week's pulls (data/source/flaim/pull_<date>.json) and the run's own pull, read last: a lineup one morning
    pinned is read by every later run of the week, and the latest pin of a day wins. by="key" (audit item F3, owner
    2026-11-10): keyed by Yahoo team key instead, so a team renamed mid-week keeps the days pinned under its old name."""
    if not pull_path:
        return {}
    run = os.path.abspath(pull_path)
    earlier = sorted(f for f in glob.glob(os.path.join(os.path.dirname(run), "pull_????-??-??.json"))
                     if ws <= os.path.basename(f)[5:15] <= date and os.path.abspath(f) != run)
    out = {}
    for f in earlier + [run]:
        pull, _ = load_pull(f)
        for key, by_day in ((pull or {}).get("daily") or {}).items():
            for day, r in by_day.items():
                if ws <= day < date:
                    out.setdefault((r.get("teamKey") or key) if by == "key" else r.get("teamName"), {})[day] = r
    return out


def team_key(team, pull):
    """The team's Yahoo team key: the key of the pulled roster carrying its Yahoo name (yahoo_name: the league-state
    name, or the roster holding most of its players when the state's name is stale). None with no such roster."""
    rosters = (pull or {}).get("rosters") or {}
    if not rosters:
        return None
    name = yahoo_name(team, pull)
    return next((r.get("teamKey") or k for k, r in rosters.items() if r.get("teamName") == name), None)


def team_lineups(team, pull, pull_path, ws, date, name):
    """{date: dated roster} for one team this week: by its team key when the pull gives one (F3), by its Yahoo name
    otherwise (a pull without rosters, as before)."""
    key = team_key(team, pull)
    if key:
        return week_lineups(pull_path, ws, date, by="key").get(key)
    return week_lineups(pull_path, ws, date).get(name)


def per_game(ln):
    return dict(fgm=ln["fg_pct"] * ln["fga"], fga=ln["fga"], ftm=ln["ft_pct"] * ln["fta"], fta=ln["fta"],
                tpm=ln["tpm"], pts=ln["pts"], reb=ln["reb"], ast=ln["ast"], stl=ln["stl"], blk=ln["blk"], tov=ln["tov"])


def _plain(name):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c)).lower().replace(".", "").strip()


def adds_this_week(ws, date, my_key, tx_rows, moves, limit):
    """Owner 2026-11-10 (pick "P5 + P7"): my adds from the week's first day through `date` against the league's
    weekly limit. tx_rows: the league transaction record's rows (manager_log.py, complete through the last morning);
    moves: the kit's league-moves records (they hold today's moves the transaction record does not have yet); a name
    counts once. limit: Yahoo's maxWeeklyAdds as pinned with the pull, or None (said, never guessed). Dates are the
    records' UTC dates, so a move in the hours around the week's boundary can land a day off Yahoo's own count."""
    seen, players, notes = set(), [], []
    def take(name):
        if _plain(name) not in seen:
            seen.add(_plain(name)); players.append(name)
    if my_key:
        for r in sorted(tx_rows or [], key=lambda r: r.get("date") or ""):
            if r.get("type") == "add" and my_key in (r.get("team_ids") or []) and ws <= (r.get("date") or "") <= date:
                for p in r.get("players_added") or []:
                    take(p["name"])
    else:
        notes.append("no team key in the pull: counted from the move records only")
    for m in sorted(moves or [], key=lambda m: m.get("date") or ""):
        if ws <= (m.get("date") or "") <= date:
            for t in m.get("moves") or []:
                if t.get("seat") == CG.OWNER_SEAT:
                    for n in t.get("added") or []:
                        take(n)
    if limit is None:
        notes.append("the weekly limit is not on record (no league settings pinned with the pull)")
    return dict(used=len(players), limit=limit, left=(max(limit - len(players), 0) if limit is not None else None),
                players=players, week_start=ws, note="; ".join(notes) or None)


LINEUP_GAP_GAMES = 3   # hand-set display threshold (owner 2026-11-11): a gap of one or two games is an ordinary bench call


def lineup_gap(yahoo_left, kit_left):
    """Owner 2026-11-11 (audit pick D): Yahoo's games remaining counts the players in active slots on the coming days;
    the card's count is the best daily fill of the roster. {yahoo, kit, short} when Yahoo is LINEUP_GAP_GAMES or more
    below the card (lineups not set: a new add starts on the bench), else None. Display only."""
    if yahoo_left is None or kit_left - yahoo_left < LINEUP_GAP_GAMES:
        return None
    return dict(yahoo=yahoo_left, kit=kit_left, short=kit_left - yahoo_left)


def _adds_block(date, ws, pull, paths, me):
    """me: the owner's league-state team (F3: its key is read through team_key, so a stale state name still finds it);
    a bare name is still accepted and matched as before."""
    if isinstance(me, dict):
        my_key = team_key(me, pull)
    else:
        my_key = next((k for k, r in ((pull or {}).get("rosters") or {}).items() if r.get("teamName") == me), None)
    tx = []
    if paths.get("league_tx") and os.path.exists(paths["league_tx"]):
        with open(paths["league_tx"], encoding="utf-8") as f:
            tx = json.load(f).get("rows") or []
    moves = []
    for p in sorted(glob.glob(os.path.join(paths["news_dir"], "league_moves_*.json"))) if paths.get("news_dir") else []:
        with open(p, encoding="utf-8") as f:
            moves.append(json.load(f))
    limit = ((pull or {}).get("league_info") or {}).get("maxWeeklyAdds")
    yp = paths.get("yahoo_pull") or ""
    if limit is None and yp.endswith("_pm.json") and os.path.exists(yp[:-8] + ".json"):   # the 3 PM pull asks no settings
        with open(yp[:-8] + ".json", encoding="utf-8") as f:
            limit = (json.load(f).get("league_info") or {}).get("maxWeeklyAdds")
    return adds_this_week(ws, date, my_key, tx, moves, limit)


def pair_checks(pairs, mine, fas, sched, today, avail, lines, me_now, opp_now, opp_rem, base_p5, started=()):
    """Owner 2026-11-10 (decision card, P3): the brief's own pairs on this week's matchup, each priced as the pickup
    scan prices the same swap (scan_this_week): from today when the add's team plays today and that is better, from
    tomorrow otherwise, from the waiver date for a player on waivers. [{add, drop, timing, d_exp, p_5plus, d_p_5plus,
    games}] or {add, drop, skipped: why}. Display only. Until 2026-12-28 (council 4-1 on the owner's word) every swap
    was priced from tomorrow, so on a week's last day each pair read 0.00 whatever it was worth."""
    now_s, rest = _split(sched, today)
    base = cat_chances(me_now, _both(remaining(mine, now_s, avail, lines), remaining(mine, rest, avail, lines)), opp_now, opp_rem)
    fa, names, out = {f["player"]: f for f in fas}, {r["player"] for r in mine}, []
    for p in pairs:
        why = ("add not in today's free-agent pool" if p["add"] not in fa else
               "drop not on my active roster" if p["drop"] not in names else None)
        if why:
            out.append(dict(add=p["add"], drop=p["drop"], skipped=why)); continue
        r = scan_this_week(me_now, opp_now, opp_rem, mine, [p["drop"]], [fa[p["add"]]], sched, today, avail, lines, started)[0]
        p5 = win_week_chance([base[c] + r["d_cat"][c] for c in CATS])
        out.append(dict(add=p["add"], drop=p["drop"], timing=r["timing"], d_exp=r["d_exp"], p_5plus=p5,
                        d_p_5plus=p5 - base_p5, games=r["games"]))
    return out


def _status_range(mine, sched, avail, lines, me_now, opp_now, opp_rem, me_rem):
    """Owner 2026-11-10 (audit F2, council ruling): the card's figure beside its two ends when one of my players with
    a projected game left is tagged between out and healthy (0 < availability < 1, a Questionable). plays: every such
    player at 1.0; sits: every such player at 0.0; the opponent's side and every other tag as the card has them.
    Display only: the card's own figure (the tag's availability) is unchanged. None when no such player."""
    part = sorted(n for n, g in me_rem["games"].items() if g > 0 and 0 < avail.get(n, 1.0) < 1)
    if not part:
        return None
    def end(a):
        p = cat_chances(me_now, remaining(mine, sched, dict(avail, **{n: a for n in part}), lines), opp_now, opp_rem)
        return dict(p_5plus=win_week_chance([p[c] for c in CATS]), exp_cats=sum(p[c] for c in CATS))
    return dict(players=[dict(player=n, availability=avail[n]) for n in part], plays=end(1.0), sits=end(0.0))


RETURNS = "__espn_returns__"   # owner 2026-11-16: avail's reserved key, {"today": date, "players": {name: return date}}


def day_avail(avail, d):
    """Owner 2026-11-16 (card: "Build both fixes"): the availability map for day d. Today keeps today's tags; on a
    later day a player whose ESPN return date falls on or before d plays at the share such players have played, by today's
    tag (co_gm.return_share, owner 2026-12-28; 1.0 for all of them before); no return date keeps today's tag (the card's
    rule before 2026-11-16). avail without the reserved key is returned as given."""
    r = avail.get(RETURNS)
    if not r or d <= r["today"]:
        return avail
    back = {n: CG.return_share(avail.get(n, 1.0)) for n, rd in r["players"].items() if rd and rd[:10] <= d}
    return dict(avail, **back) if back else avail


def remaining(roster, sched, avail, lines):
    """roster: [{player, team, positions, value}]; sched: {date: set of teams playing}; avail: {player: probability}
    (missing = 1.0); lines: {player: per-game line}. Expected totals under M3, each player's projected starts, and
    the variance of the totals (M8): per started game a*(x*cv)^2 + a*(1-a)*x^2 by counting category, a*att*p*(1-p)
    on the makes."""
    cv = CG.arena.SEASON_CV
    t, games, started = {k: 0.0 for k in STATS}, {}, {}
    var = {k: 0.0 for k in list(COUNT) + ["fg_mk", "ft_mk"]}
    for d in sorted(sched):
        av = day_avail(avail, d)
        cand = [dict(r, availability=av.get(r["player"], 1.0)) for r in roster if r["team"] in sched[d]]
        counted, _ = _fill(cand)
        started[d] = counted
        for n in counted:
            a, g = av.get(n, 1.0), per_game(lines[n])
            t = {k: t[k] + g[k] * a for k in STATS}
            games[n] = games.get(n, 0) + 1
            for c, k in COUNT.items():
                var[c] += a * (g[k] * cv[c]) ** 2 + a * (1 - a) * g[k] ** 2
            var["fg_mk"] += a * lines[n]["fga"] * lines[n]["fg_pct"] * (1 - lines[n]["fg_pct"])
            var["ft_mk"] += a * lines[n]["fta"] * lines[n]["ft_pct"] * (1 - lines[n]["ft_pct"])
    return dict(totals=t, games=games, started=started, var=var)


def cat_chances(me_now, me_rem, opp_now, opp_rem):
    """P(I win) per category (M8): the normal approximation on the final totals, to date fixed and the remaining games
    carrying the variance; no attempts on either side, or level with nothing left to vary, is a tie (0.5)."""
    infl = CG.arena.PCT_MIX_INFL

    def side(now, rem):
        fin, v = add(now, rem["totals"]), rem["var"]
        mu, var = {c: fin[k] for c, k in COUNT.items()}, {c: v[c] for c in COUNT}
        for c, mk, at, vk in (("FG%", "fgm", "fga", "fg_mk"), ("FT%", "ftm", "fta", "ft_mk")):
            mu[c] = fin[mk] / fin[at] if fin[at] else None
            var[c] = infl ** 2 * v[vk] / fin[at] ** 2 if fin[at] else 0.0
        return mu, var
    m, o = side(me_now, me_rem), side(opp_now, opp_rem)
    out = {}
    for c in CATS:
        if m[0][c] is None or o[0][c] is None:
            out[c] = 0.5
        elif m[1][c] + o[1][c] == 0:
            g = margin(c, m[0][c], o[0][c])
            out[c] = 0.5 if abs(g) < 1e-12 else (1.0 if g > 0 else 0.0)
        else:
            out[c] = CG._pcat(m, o, c)
    return out


def win_week_chance(ps, need=5):
    """P(at least `need` of the categories) from per-category chances, the categories taken as independent (owner
    2026-10-22, "Live + pre-week": a simplification, said so on the tile; counting categories move together)."""
    d = [1.0]
    for q in ps:
        d = [(d[k] if k < len(d) else 0.0) * (1 - q) + (d[k - 1] if k > 0 else 0.0) * q for k in range(len(d) + 1)]
    return sum(d[need:])


def swap_candidates(roster):
    """M8's drop candidates: the active players below the active roster's median value, finished or not, lowest first."""
    med = statistics.median(r["value"] for r in roster)
    return [r["player"] for r in sorted(roster, key=lambda r: r["value"]) if r["value"] < med]


def _split(sched, today):
    return {d: t for d, t in sched.items() if d == today}, {d: t for d, t in sched.items() if d != today}


def _both(a, b):
    return dict(totals=add(a["totals"], b["totals"]), var={k: a["var"][k] + b["var"][k] for k in a["var"]})


def scan_drop_alone(me_now, opp_now, opp_rem, roster, drops, sched, today, avail, lines):
    """Each drop candidate with nobody added, from the day after `today`: the change in expected categories won. A drop
    whose remaining games hurt (a poor shooter, a turnover cost) helps on its own; that is not the add's doing."""
    now_s, rest = _split(sched, today)
    r_today = remaining(roster, now_s, avail, lines)
    base = cat_chances(me_now, _both(r_today, remaining(roster, rest, avail, lines)), opp_now, opp_rem)
    out = {}
    for d in drops:
        p = cat_chances(me_now, _both(r_today, remaining([r for r in roster if r["player"] != d], rest, avail, lines)),
                        opp_now, opp_rem)
        out[d] = sum(p[c] - base[c] for c in CATS)
    return out


def scan_this_week(me_now, opp_now, opp_rem, roster, drops, fas, sched, today, avail, lines, started=()):
    """Each free agent in place of the drop candidate that helps most (M8): the change in P(win) per category and their
    sum, the change in expected categories won, split into the drop alone (nobody added) and the add's share; best
    first. Timing (owner 2026-11-16, "Price both timings"; the league counts a same-day add made before the player's
    game): "after tonight" = the drop plays today and the add counts from tomorrow; when the add's team plays today,
    "same day" = drop and add before tip, the add counting from today and the drop losing today's game. Each row keeps
    the better timing for its drop, names it (timing), gives the starts under it (games), and carries the other
    timing's figures (other_timing) when both were priced.
    Waivers (owner 2026-11-18, "Fix the Caruso waiver timing"; the 11-18 card offered Alex Caruso "same day" while he
    was on waivers until 11-19): a free agent with a waiver_date (Yahoo's, from the morning pull) is never priced
    before it. No "same day" unless the date is today or earlier; when it falls after tomorrow, the timing is
    "after waivers": the drop keeps playing until that day and the add counts from it. Assumed: a claim processes the
    morning of the waiver date, in time for that day's games (the league's waiver period is one day).
    started (owner 2026-12-28, "1"): the teams whose game today has tipped, on the afternoon card. No "same day" when the
    add's or the drop's is one of them. Assumed: Yahoo locks a player at his tip, so such a swap counts from tomorrow."""
    now_s, rest = _split(sched, today)
    r_today = remaining(roster, now_s, avail, lines)
    base = cat_chances(me_now, _both(r_today, remaining(roster, rest, avail, lines)), opp_now, opp_rem)
    alone = scan_drop_alone(me_now, opp_now, opp_rem, roster, drops, sched, today, avail, lines)
    playing_today = set().union(*now_s.values()) if now_s else set()
    locked = {r["player"] for r in roster if r["team"] in started and r["team"] in playing_today}
    alone_sd = {}

    def same_day_alone(d):
        if d not in alone_sd:
            p = cat_chances(me_now, remaining([r for r in roster if r["player"] != d], sched, avail, lines), opp_now, opp_rem)
            alone_sd[d] = sum(p[c] - base[c] for c in CATS)
        return alone_sd[d]

    out = []
    for fa in fas:
        best = None
        wd = fa.get("waiver_date")
        hold = {d: t for d, t in rest.items() if wd and d < wd}          # days the drop still plays: the add is on waivers
        swap_days = {d: t for d, t in rest.items() if d not in hold}
        r_held = _both(r_today, remaining(roster, hold, avail, lines)) if hold else r_today
        for d in drops:
            keep = [r for r in roster if r["player"] != d] + [fa]
            rr = remaining(keep, swap_days, avail, lines)
            p = cat_chances(me_now, _both(r_held, rr), opp_now, opp_rem)
            if hold:
                pd = cat_chances(me_now, _both(r_held, remaining([r for r in roster if r["player"] != d], swap_days, avail, lines)),
                                 opp_now, opp_rem)
                d_alone = sum(pd[c] - base[c] for c in CATS)
            else:
                d_alone = alone[d]
            priced = [("after waivers" if hold else "after tonight", p, rr["games"].get(fa["player"], 0), d_alone,
                       sum(1 for x in swap_days if fa["team"] in swap_days[x]))]
            if fa["team"] in playing_today and fa["team"] not in started and d not in locked and not (wd and wd > today):
                rs = remaining(keep, sched, avail, lines)
                priced.append(("same day", cat_chances(me_now, rs, opp_now, opp_rem), rs["games"].get(fa["player"], 0),
                               same_day_alone(d), sum(1 for x in sched if fa["team"] in sched[x])))
            rows = []
            for timing, pp, games, drop_alone, left in priced:
                dc = {c: pp[c] - base[c] for c in CATS}
                de = sum(dc[c] for c in CATS)
                rows.append(dict(add=fa["player"], team=fa["team"], drop=d, timing=timing, waiver_date=wd, d_exp=de, d_cat=dc,
                                 d_exp_drop=drop_alone, d_exp_add=de - drop_alone, games=games, games_left=left,
                                 value=round(fa.get("adj", fa["value"]), 2), status=fa.get("status"), missed=fa.get("missed")))
            rows.sort(key=lambda r: (-r["d_exp"], r["timing"] != "after tonight"))   # a tie keeps tonight's game
            pick = rows[0]
            if len(rows) > 1:
                pick["other_timing"] = dict(timing=rows[1]["timing"], d_exp=rows[1]["d_exp"], games=rows[1]["games"])
            if best is None or pick["d_exp"] > best["d_exp"]:
                best = pick
        if best:
            out.append(best)
    out.sort(key=lambda r: (-r["d_exp"], -r["games"], r["add"]))
    return out


def lineup_moves(me, playing, avail, value, started=()):
    """Today's lineup moves (owner 2026-10-22). me: my non-IL players [{player, slot, positions, team}]; playing: the
    teams with a game today; avail: {player: probability} (missing = 1.0); value: {player: season value per game}. The
    best lineup is the ten-slot daily fill over the players who play today and are not Out; a bench player it starts
    is paired with a starter it does not (a starter with no game or Out first, then the lowest value). kind "empty"
    when that starter cannot play today (or a slot is open), "better" when both play; gap = the value difference.
    started (owner 2026-12-28, "1"): the teams whose game today has tipped. Their starters keep their slots and their
    bench players stay on the bench; the fill runs over the slots and the players that can still move."""
    plays = lambda p: p["team"] in playing and avail.get(p["player"], 1.0) > 0
    locked = lambda p: p["team"] in playing and p["team"] in started
    held = [p["slot"] for p in me if p["slot"] not in BENCH_SLOTS and locked(p)]
    best, _ = _fill([dict(player=p["player"], positions=p["positions"], value=value[p["player"]],
                          availability=avail.get(p["player"], 1.0)) for p in me if plays(p) and not locked(p)],
                    CG.open_slots(held) if held else None)
    starters = [p for p in me if p["slot"] not in BENCH_SLOTS and not locked(p)]
    start = sorted((p for p in me if p["slot"] in BENCH_SLOTS and p["player"] in best), key=lambda p: -value[p["player"]])
    sit = sorted((p for p in starters if p["player"] not in best), key=lambda p: (plays(p), value[p["player"]]))
    moves = []
    for i, b in enumerate(start):
        s = sit[i] if i < len(sit) else None
        empty = s is None or not plays(s)
        moves.append(dict(start=b["player"], sit=s["player"] if s else None, kind="empty" if empty else "better",
                          gap=None if empty else round(value[b["player"]] - value[s["player"]], 2)))
    return moves


def today_swap_cats(me_now, opp_now, opp_rem, roster, today_names, swap, sched, today, avail, lines):
    """today_swap_value split by category (owner 2026-11-03, "dynamic based on categorical needs for the matchup"):
    {category: change in P(win it) this week} from today's swap (start, sit); the same model, so the sum is the
    swap's change in expected categories."""
    now_s, rest = _split(sched, today)
    r_rest = remaining(roster, rest, avail, lines)
    start, sit = swap
    new = [n for n in today_names if n != sit] + [start]
    ch = lambda names: cat_chances(me_now, _both(remaining([r for r in roster if r["player"] in names], now_s,
                                                           avail, lines), r_rest), opp_now, opp_rem)
    a, b = ch(new), ch(today_names)
    return {c: a[c] - b[c] for c in CATS}


def today_swap_value(me_now, opp_now, opp_rem, roster, today_names, swap, sched, today, avail, lines):
    """The change in expected categories won this week from today's swap (start, sit): today's counted players are the
    actual starters who play (today_names) with the swap applied; the rest of the week keeps the daily fill."""
    return sum(today_swap_cats(me_now, opp_now, opp_rem, roster, today_names, swap, sched, today, avail, lines).values())


def replacement_table(me, playing, avail, score, started=()):
    """Owner 2026-11-03 (the Out-today card, "dynamic based on categorical needs for the matchup"): for each starter
    with a game today, every bench player with a game today who is not Out and fits the starter's Yahoo slot, ranked
    by the change in expected categories this week from starting him in that slot (score(bench, starter) ->
    {category: change}); never by season value. The deck reads it for whichever starter the live status calls Out.
    started (owner 2026-12-28, "1"): the teams whose game today has tipped; their players are on neither side."""
    me = [p for p in me if p["team"] not in started]
    elig = {k.upper(): v for k, v in CG.SLOTS}
    fits = lambda slot, p: elig.get(slot.upper()) is None or any(x in elig[slot.upper()] for x in p["positions"])
    bench = [p for p in me if p["slot"] == "BN" and p["team"] in playing and avail.get(p["player"], 1.0) > 0]
    out = {}
    for s in (p for p in me if p["slot"] not in BENCH_SLOTS and p["team"] in playing):
        rows = []
        for b in (x for x in bench if fits(s["slot"], x)):
            cats = score(b, s)
            rows.append(dict(player=b["player"], d_exp=round(sum(cats.values()), 3),
                             cats={c: round(v, 3) for c, v in cats.items()}))
        rows.sort(key=lambda r: (-r["d_exp"], r["player"]))
        out[s["player"]] = dict(slot=s["slot"], candidates=rows)
    return out


def lineup_alerts(moves):
    """The moves the 3 PM check notifies: an empty slot always; a starter who also plays only when starting the bench
    player today adds LINEUP_D_EXP or more expected categories this week (owner 2026-10-23). The season-value gap is
    shown, not a bar."""
    return [m for m in moves if m["kind"] == "empty" or m.get("d_exp", 0) >= LINEUP_D_EXP]


def fa_notice(mine, fas, this_week_rows):
    """The Today tab's free-agent notice (owner 2026-10-22): free agents whose season value per game beats my weakest
    non-IL player by FA_NOTICE_GAP or more, best first, top FA_NOTICE_TOP; and the This Week table's best move when it
    adds FA_NOTICE_D_EXP or more expected categories this week."""
    weak = min(mine, key=lambda r: r["value"]) if mine else None
    rows = []
    if weak is not None:
        rows = sorted((dict(add=f["player"], team=f["team"], drop=weak["player"], gap=round(f["value"] - weak["value"], 2))
                       for f in fas if f["value"] - weak["value"] >= FA_NOTICE_GAP - 1e-9), key=lambda r: (-r["gap"], r["add"]))
    top = this_week_rows[0] if this_week_rows and this_week_rows[0]["d_exp"] >= FA_NOTICE_D_EXP else None
    return dict(rows=rows[:FA_NOTICE_TOP], this_week=top, gap=FA_NOTICE_GAP, d_exp=FA_NOTICE_D_EXP)


def _swap_words(r):
    """add X (TEAM, Yahoo letter, last game sat out), drop Y."""
    flags = [r.get("team"), r.get("status"), r.get("missed") and f"sat out {r['missed']}"]
    return f"add {r['add']} ({', '.join(x for x in flags if x)}), drop {r['drop']}"


def best_pickup(tw, adds):
    """Owner 2026-12-22 (card "Fix it now"): the This Week table's best swap in one sentence, for the printed line the
    morning report copies. From 11-02 to 12-22 the table held a swap worth FA_NOTICE_D_EXP or more on 46 of the 49
    mornings it ranked any, and the morning report named that player on 9.
      label   "keep" when the swap also raises the season column (season_d_ecw, at the two decimals printed), else "stream"
      likely  the promised gain times PICKUP_DELIVERED
      clears  the promised gain is at or over FA_NOTICE_D_EXP, the bar of the Today tab's notice
    On a week's last day (tw["last_day"]; 2026-12-28, council 4-1 on the owner's word) the pickups left expire that
    night, so the sentence also names the best swap that costs the season nothing (tw["no_cost"]), under the bar or not.
    tw: pickups.this_week; adds: adds_this_week. Reads the scan's own rows; nothing is ranked or re-scored here."""
    a, rows = adds or {}, (tw or {}).get("rows") or []
    left = "pickups left not on record" if a.get("left") is None else f"{a['left']} of {a['limit']} pickups left"
    free = (tw or {}).get("no_cost") if (tw or {}).get("last_day") else None
    out = dict(add=None, team=None, drop=None, timing=None, waiver_date=None, d_exp=None, likely=None, season_d_ecw=None,
               label=None, clears=False, last_day=bool((tw or {}).get("last_day")),
               no_cost=free and {k: free.get(k) for k in ("add", "team", "drop", "timing", "d_exp", "season_d_ecw")})
    who = ""
    if rows:
        r = rows[0]
        s = None if r.get("season_d_ecw") is None else round(r["season_d_ecw"], 2) + 0.0      # + 0.0: never "-0.00"
        out.update({k: r.get(k) for k in ("add", "team", "drop", "timing", "waiver_date", "d_exp", "season_d_ecw")},
                   likely=r["d_exp"] * PICKUP_DELIVERED, label=None if s is None else "keep" if s > 0 else "stream",
                   clears=r["d_exp"] >= FA_NOTICE_D_EXP)
        who = _swap_words(r)
    if a.get("left") == 0:
        return dict(out, text=f"no pickups left ({a['used']} of {a['limit']} used)")
    if rows and out["last_day"]:
        end = "last day of the week, pickups left expire tonight"
        kept = lambda x: f"({round(x['season_d_ecw'], 2) + 0.0:+.2f} a week if kept)"
        if not free:
            left = f"{end}: no swap that helps this week costs the season nothing; {left}"
        elif (free["add"], free["drop"]) == (rows[0]["add"], rows[0]["drop"]):
            left = f"{end}, and this swap costs the season nothing {kept(free)}; {left}"
        else:
            left = (f"{end}: the best swap that costs the season nothing is {_swap_words(free)}, today before tip, "
                    f"{free['d_exp']:+.2f} categories promised, about {free['d_exp'] * PICKUP_DELIVERED:+.2f} likely {kept(free)}; {left}")
    if not rows:
        why = (tw or {}).get("status") or "no scan today"
        return dict(out, text=("none, no free agent has a game left this week" if why == "ran" else f"not scored ({why})")
                    + "; " + left)
    if not out["clears"]:
        near = int(r["d_exp"] * 100 + 1e-9) / 100      # cut, not rounded: a swap just under the bar never prints as on it
        return dict(out, text=f"nothing at {FA_NOTICE_D_EXP:+.2f} categories or more this week (closest: {who}, {near:+.2f}); {left}")
    when = {"same day": ", today before tip", "after tonight": ", after tonight's games",
            "after waivers": f", on waivers until {r.get('waiver_date')}"}.get(r.get("timing"), "")
    season = {"keep": f"keep, helps all season ({s:+.2f} categories a week)" if s is not None else "",
              "stream": f"stream, this week only ({s:+.2f} categories a week if kept)" if s is not None else "",
              None: "season effect not scored"}[out["label"]]
    return dict(out, text=f"{who}{when}; {season}; promises {r['d_exp']:+.2f} categories this week, about "
                          f"{out['likely']:+.2f} likely; {left}")


def cat_values(t):
    return {"FG%": t["fgm"] / t["fga"] if t["fga"] else None, "FT%": t["ftm"] / t["fta"] if t["fta"] else None,
            "3PTM": t["tpm"], "PTS": t["pts"], "REB": t["reb"], "AST": t["ast"], "ST": t["stl"], "BLK": t["blk"],
            "TO": t["tov"]}


def margin(c, me, opp):
    """Signed lead in category c (positive = mine; TO reversed); None when either side has no attempts."""
    if me is None or opp is None:
        return None
    return (opp - me) if c == "TO" else (me - opp)


def compare(me, opp):
    out = {}
    for c in CATS:
        m = margin(c, me[c], opp[c])
        out[c] = "tie" if m is None or abs(m) < 1e-9 else ("me" if m > 0 else "opp")
    return out


def _points(cmp):
    return sum(1.0 if v == "me" else 0.5 if v == "tie" else 0.0 for v in cmp.values())


def drop_candidates(roster, left):
    """Active players with no game left this week whose value is below the active roster's median (M6), lowest
    value first, each with its rank (1 = highest value) among the active roster."""
    med = statistics.median(r["value"] for r in roster)
    order = sorted(roster, key=lambda r: -r["value"])
    rank = {r["player"]: i + 1 for i, r in enumerate(order)}
    out = [dict(player=r["player"], team=r["team"], value=round(r["value"], 2), value_rank=rank[r["player"]],
                of=len(roster)) for r in roster if left.get(r["team"], 0) == 0 and r["value"] < med]
    return sorted(out, key=lambda x: x["value"])


def next_finish(roster, sched):
    """Below-median players who still have games: the date of their team's last game this week."""
    med = statistics.median(r["value"] for r in roster)
    out = []
    for r in roster:
        last = max((d for d, teams in sched.items() if r["team"] in teams), default=None)
        if last and r["value"] < med:
            out.append(dict(player=r["player"], team=r["team"], last_game=last, value=round(r["value"], 2)))
    return sorted(out, key=lambda x: (x["last_game"], x["value"]))


def rank_pickups(me_td, opp_fin, roster, drop, fas, sched, avail, lines, n=PICKUPS_SHOWN, today=None, started=()):
    """Each free agent in place of `drop` from today on (M7): projected category wins gained (ties half), the
    categories it flips each way, and the share of each losing category's gap it closes. started (owner 2026-12-28,
    "1"): the teams whose game `today` has tipped; a free agent on one of them counts from tomorrow."""
    opp_v = cat_values(opp_fin)
    base = add(me_td, remaining(roster, sched, avail, lines)["totals"])
    base_v = cat_values(base)
    base_cmp = compare(base_v, opp_v)
    lost = [c for c in CATS if base_cmp[c] == "opp"]
    keep = [r for r in roster if r["player"] != drop]
    now_s, rest = _split(sched, today)
    out = []
    for fa in fas:
        days = rest if fa["team"] in started else sched
        rem = remaining(keep + [fa], days, avail, lines)
        tot = rem["totals"] if days is sched else add(rem["totals"], remaining(keep, now_s, avail, lines)["totals"])
        fin_v = cat_values(add(me_td, tot))
        cmp2 = compare(fin_v, opp_v)
        closed = 0.0
        for c in lost:
            m0, m1 = margin(c, base_v[c], opp_v[c]), margin(c, fin_v[c], opp_v[c])
            if m0 and m1 is not None:
                closed += max(0.0, min(1.0, (m1 - m0) / -m0))
        out.append(dict(add=fa["player"], team=fa["team"], value=round(fa.get("adj", fa["value"]), 2),
                        games_left=sum(1 for d in days if fa["team"] in days[d]),
                        starts=rem["games"].get(fa["player"], 0),
                        net=round(_points(cmp2) - _points(base_cmp), 1),
                        flips_to_win=[c for c in CATS if base_cmp[c] != "me" and cmp2[c] == "me"],
                        flips_to_loss=[c for c in CATS if base_cmp[c] == "me" and cmp2[c] != "me"],
                        gap_closed=round(closed, 3), missed=fa.get("missed"), status=fa.get("status")))
    out.sort(key=lambda r: (-r["net"], -r["gap_closed"], -r["games_left"], r["add"]))
    return out[:n]


def this_week_block(state, by, me_now, opp_now, opp_rem, by_value, fas, sched, date, avail, lines, actuals_dir=None,
                    last_day=False, started=()):
    """M8 on the morning's roster and pool: every free agent scored, best first, each with the season cost of his drop
    (co_gm.waiver_pairs' measure: expected weekly categories against the other eleven teams, season CV).
    last_day (2026-12-28, council 4-1 on the owner's word): on a week's last day the pickups left expire that night, so
    no_cost holds the best swap this week whose season cost prints as 0.00 or better, over every drop candidate (a row
    keeps its add's best drop only, and that drop may cost the season); None when no such swap helps by a cent."""
    drops = swap_candidates(by_value) if by_value else []
    if not drops or not fas:
        return dict(status="no drop candidate" if not drops else "no free agent", drops=drops, rows=[], no_games=[],
                    pool_size=len(fas), drop_alone={}, last_day=last_day, no_cost=None)
    scored = scan_this_week(me_now, opp_now, opp_rem, by_value, drops, fas, sched, date, avail, lines, started)
    rows = [r for r in scored if r["games"] > 0]
    no_games = sorted(r["add"] for r in scored if r["games"] == 0)
    cv = CG.arena.SEASON_CV
    ros = {t["seat"]: CG.team_roster(t, by, strict=False) for t in state["teams"]}  # the simulator's build (2026-11-10)
    opp = [CG.arena.team_week_model(r, cv) for s, r in ros.items() if s != CG.OWNER_SEAT]
    mine = ros[CG.OWNER_SEAT]
    base = CG.pwins(CG.arena.team_week_model(mine, cv), opp)

    def season(r):
        swapped = [x for x in mine if x["player"] != r["drop"]] + [by[r["add"]]]
        return round(CG.pwins(CG.arena.team_week_model(swapped, cv), opp) - base, 4)
    for r in rows:
        r["season_d_ecw"] = season(r)
    no_cost = None
    if last_day:
        every = [r for d in drops for r in scan_this_week(me_now, opp_now, opp_rem, by_value, [d], fas, sched, date, avail, lines, started)
                 if r["games"] > 0 and r["d_exp"] >= NO_COST_MIN]
        for r in sorted(every, key=lambda r: (-r["d_exp"], r["add"], r["drop"])):
            s = season(r)
            if round(s, 2) >= 0:
                no_cost = dict(r, season_d_ecw=s)
                break
    names = sorted({r["add"] for r in rows} | {r["drop"] for r in rows})
    form = {n: f for n, f in minutes_form(actuals_dir, date, names).items() if f} if actuals_dir else {}
    return dict(status="ran", drops=drops, rows=rows, no_games=no_games, pool_size=len(fas), form=form, last_day=last_day, no_cost=no_cost,
                drop_alone={d: round(x, 4) for d, x in
                            scan_drop_alone(me_now, opp_now, opp_rem, by_value, drops, sched, date, avail, lines).items()})


# ---------------------------------------------------------------- Yahoo through Flaim (A, D)
def load_pull(path):
    """(pull, reason): the pinned Flaim pull, or None and why not."""
    if not path or not os.path.isfile(path):
        return None, f"no Yahoo pull file ({os.path.basename(path) if path else 'none named'})"
    try:
        pull = json.load(open(path, encoding="utf-8"))
    except (ValueError, OSError) as e:
        return None, f"{os.path.basename(path)} is unreadable ({type(e).__name__})"
    if not isinstance(pull, dict) or pull.get("source") != "flaim":
        return None, f"{os.path.basename(path)} is not a Flaim pull"
    return pull, None


def yahoo_name(team, pull):
    """The team's name on Yahoo: its league-state name when a pulled roster carries it, otherwise the one pulled
    roster holding more than half of the team's players (a team renamed since the state was written)."""
    rosters = list((pull.get("rosters") or {}).values())
    if any(r.get("teamName") == team["name"] for r in rosters):
        return team["name"]
    mine = {LI.norm(p["player"]) for p in team["players"]}
    hits = sorted(((sum(1 for p in r.get("players", []) if LI.norm(_alias(p["name"])) in mine), r.get("teamName"))
                   for r in rosters), reverse=True)
    if hits and 2 * hits[0][0] > len(mine) and (len(hits) == 1 or hits[1][0] < hits[0][0]):
        return hits[0][1]
    return team["name"]


def _alias(name):
    return FL.LL.ALIASES.get(name, name)


def yahoo_to_date(pull, wk, me_t, opp_t):
    """(my totals, opponent totals, games remaining {me, opp}, Yahoo names {me, opp}, reason): Yahoo's week totals
    (M2), or Nones and why."""
    md = (pull.get("matchups") or {}).get(str(wk))
    if not md:
        return None, None, None, None, f"the Yahoo pull has no week {wk} matchup"
    names = dict(me=yahoo_name(me_t, pull), opp=yahoo_name(opp_t, pull))
    me, opp = FL.find_sides(md, names["me"], names["opp"])
    if me is None:
        return None, None, None, None, f"no week {wk} Yahoo matchup names both {names['me']} and {names['opp']}"
    try:
        # owner 2026-11-02 (runner finding 6): on a week's first morning Yahoo shows '/' for makes/attempts; a side with
        # no stats yet reads as zeros, so the card keeps Yahoo as its source instead of falling back to the rebuild
        return (FL.side_totals(me, empty_ok=True), FL.side_totals(opp, empty_ok=True), dict(me=me.get("gamesRemaining"), opp=opp.get("gamesRemaining")),
                names, None)
    except FL.PullError as e:
        return None, None, None, None, f"Yahoo's week {wk} totals could not be read: {e}"


def yahoo_free_agents(entries, pool):
    """Yahoo's available-player list against the season pool (M7): (scored, out, unknown_status, not_projected).
    A letter the kit does not tier is set aside first, never guessed; then out (availability 0); then unresolved."""
    res, _ = LI.resolve([e["name"] for e in entries], pool, {})
    scored, out, unknown, notp = [], [], [], []
    for e in entries:
        st = e.get("status") or None
        item = dict(name=e["name"], team=CG.TEAM_CODE.get(e.get("team"), e.get("team")), status=st)
        if st not in status_feed.TIERS:
            unknown.append(item)
        elif status_feed.TIERS[st][1] <= 0:
            out.append(item)
        elif e["name"] not in res:
            notp.append(item)
        else:
            # owner 2026-11-18 ("Fix the Caruso waiver timing"): Yahoo's waiver date rides along; a waiver player is
            # never priced as playing before it (scan_this_week)
            scored.append(dict(item, player=res[e["name"]], availability=status_feed.TIERS[st][1],
                               positions=[x.strip() for x in (e.get("position") or "").split(",") if x.strip()],
                               waiver_date=(e.get("waiverDate") or None) if e.get("acquisitionState") == "waivers" else None))
    return scored, out, unknown, notp


# ---------------------------------------------------------------- the record
def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if p and os.path.exists(p) else None


_WARNED = set()   # one stderr line a file, however often a run reads it (the preview reads it once per band variant)


def _return_dates(status_file, P):
    """Owner 2026-11-16: ESPN's expected return dates from the injury feed pinned beside the day's status file
    (espn_injuries_<date>[_pm].json), resolved to pool names. No file: {file: None, players: {}}, and with a status
    file named a `warning`, also on stderr (2026-12-28, council 4-1 on the owner's word): on 12-26 a run without it put
    the week-9 chance at 43.2% where the day's own records put it at 35.0%, and nothing said a file was missing. A feed
    whose rows arrive without their dates (under status_feed.RETURN_DATED_MIN, or no rows at all) warns the same way, and
    the dates it does carry are used (owner 2026-12-28, "1")."""
    tail = "an injured player due back this week keeps today's tag all week, so these odds can be off"

    def warn(w):
        if f not in _WARNED:
            _WARNED.add(f)
            print(w, file=sys.stderr)
        return w
    if not status_file:
        return dict(file=None, players={})
    f = os.path.join(os.path.dirname(status_file), os.path.basename(status_file).replace("status_", "espn_injuries_", 1))
    if not os.path.exists(f):
        return dict(file=None, players={}, warning=warn(
            f"WARNING: no ESPN return dates, {os.path.basename(f)} is not beside {os.path.basename(status_file)}; {tail}"))
    listed = json.load(open(f, encoding="utf-8")).get("rows") or []
    rows = [r for r in listed if r.get("return_date")]
    import league_intake as LI
    res, _ = LI.resolve([r["player"] for r in rows], P, {})
    out = dict(file=os.path.basename(f), players={res[r["player"]]: r["return_date"][:10] for r in rows if r["player"] in res})
    if not listed or len(rows) < status_feed.RETURN_DATED_MIN * len(listed):
        out["warning"] = warn(f"WARNING: ESPN's return dates are missing: {len(rows)} of {len(listed)} rows in {out['file']} carry one; {tail}")
    return out


TIP_OFF = ("STATUS_POSTPONED", "STATUS_CANCELED")   # ESPN's words for a listed game that will not be played today


def read_tips(path, now=None):
    """Owner 2026-12-28 ("1", started games on the 3 PM page): today's games that can no longer be acted on, from the
    afternoon's tip pin (status_feed.pin_tips). A game has started when ESPN's state is no longer "pre" or its tip time
    has passed by `now` (UTC, to the minute; the clock by default), so a pin a few minutes old still counts. A postponed or
    canceled game is `off`: no game today, not a started one. A pin that is missing or cannot be read gives file None and a
    warning; nothing is guessed."""
    now = (now or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))[:16]
    out = dict(file=None, as_of=None, checked=now + "Z", games=0, started=[], teams=[], off=[], off_teams=[])
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        games = [(g["away"], g["home"], g["tip_utc"][:16], g["state"], g["status"]) for g in doc["games"]]
    except (OSError, ValueError, KeyError, TypeError) as e:
        return dict(out, warning=f"tip times could not be read ({type(e).__name__}): a move for today can name a game that has started")
    off = [g for g in games if g[4] in TIP_OFF]
    started = [g for g in games if g[4] not in TIP_OFF and (g[3] != "pre" or g[2] <= now)]
    words = lambda gs: sorted(f"{a} at {h}" for a, h, *_ in gs)
    codes = lambda gs: sorted({t for a, h, *_ in gs for t in (a, h) if t})
    return dict(out, file=os.path.basename(path), as_of=doc.get("fetched"), games=len(games), started=words(started),
                teams=codes(started), off=words(off), off_teams=codes(off))


def _status(status_dir, date):
    files = sorted(f for f in glob.glob(os.path.join(status_dir, "status_*.json"))
                   if os.path.basename(f)[len("status_"):-len(".json")] <= date)
    return (json.load(open(files[-1], encoding="utf-8")), files[-1]) if files else ({"rows": []}, None)


def _sched(games, days):
    out = {d: set() for d in days}
    for d, v, h in games:
        if d in out:
            out[d] |= {CG.TEAM_CODE.get(v, v), CG.TEAM_CODE.get(h, h)}
    return out


# owner 2026-12-02 ("Fix Cup-games count now"): the NBA Cup knockout window has no dated games until group play ends,
# but every team plays two counted games in it (report/schedule/build_schedule.py, the undated_knockout column).
CUP_WINDOW = ("2026-12-04", "2026-12-11")   # structural: the window's dates (nba.com Cup FAQ, build_schedule.py)
GAMES_PER_WEEK = os.path.join(CG.KIT, "report", "schedule", "games-per-week-2026-27.csv")


def cup_undated_games(path=GAMES_PER_WEEK):
    """{team: undated knockout-window games} from the schedule's per-week file."""
    import csv
    with open(path, encoding="utf-8") as f:
        return {CG.TEAM_CODE.get(r["team"], r["team"]): int(r["undated_knockout"] or 0) for r in csv.DictReader(f)}


def add_cup_undated(sched, games, days, undated=None, window=CUP_WINDOW):
    """The remaining schedule with each team's undated Cup games added: only the games the dated schedule does not
    already hold in the window, scaled to the share of the window still ahead (rounded), placed on the last remaining
    window days. Days outside the window are untouched."""
    lo, hi = window
    ahead = sorted(d for d in days if lo <= d <= hi)
    if not ahead:
        return sched
    undated = cup_undated_games() if undated is None else undated
    span = (datetime.date.fromisoformat(hi) - datetime.date.fromisoformat(lo)).days + 1
    out = {d: set(t) for d, t in sched.items()}
    for team, n in undated.items():
        dated = sum(1 for d, v, h in games if lo <= d <= hi and team in (CG.TEAM_CODE.get(v, v), CG.TEAM_CODE.get(h, h)))
        k = min(len(ahead), round(max(0, n - dated) * len(ahead) / span))
        for d in ahead[len(ahead) - k:]:
            out[d].add(team)
    return out


def _r(x, nd):
    return None if x is None else round(x, nd)


SLOT_ORDER = ["PG", "SG", "G", "SF", "PF", "F", "C", "UTIL", "BN", "IL", "IL+"]  # Yahoo's matchup-page order


def todays_games(games, date):
    """{team: "vs OPP" at home, "@ OPP" on the road} for `date`, in the pool's team codes."""
    out = {}
    for d, v, h in games:
        if d == date:
            v, h = CG.TEAM_CODE.get(v, v), CG.TEAM_CODE.get(h, h)
            out[h], out[v] = "vs " + v, "@ " + h
    return out


def board_side(team, td, totals, today):
    """One side of the matchup board (owner 2026-10-23): every player on today's roster in Yahoo's slot order with
    his slot, NBA team, status letter, today's game and his week to date (the rebuild's counted box scores; None when
    he has counted no game). A counted player no longer on the roster is summed under `departed`, so the rows plus
    `departed` equal the rebuild; `totals` is the side's to-date column (Yahoo's when the pull carries it)."""
    look = {}
    for p in team["players"]:
        for n in (p["player"], p.get("yahoo_name"), _alias(p.get("yahoo_name") or p["player"])):
            if n:
                look.setdefault(BP.fold(n), p["player"])
    index = BP.name_index([p["player"] for p in team["players"]])
    mine, departed = {}, dict(names=[], to_date=zero(), games=0)
    for n, x in td["players"].items():
        who = look.get(BP.fold(n)) or BP.match_name(n, index)
        if who is None:
            departed["names"].append(n); departed["to_date"] = add(departed["to_date"], x["to_date"])
            departed["games"] += x["games"]
        elif who in mine:
            mine[who] = dict(to_date=add(mine[who]["to_date"], x["to_date"]), games=mine[who]["games"] + x["games"])
        else:
            mine[who] = x
    rank = lambda p: SLOT_ORDER.index(p["slot"].upper()) if p["slot"].upper() in SLOT_ORDER else len(SLOT_ORDER)
    rows = [dict(slot=p["slot"], player=p["player"], team=p.get("yahoo_nba_team"), positions=p.get("positions"),
                 status=p.get("status"), today=today.get(p.get("yahoo_nba_team")),
                 to_date=(mine.get(p["player"]) or {}).get("to_date"), games=(mine.get(p["player"]) or {}).get("games", 0))
            for p in sorted(team["players"], key=rank)]
    summed = {k: sum((r["to_date"] or {}).get(k, 0) for r in rows) + departed["to_date"][k] for k in STATS}
    return dict(name=team["name"], seat=team["seat"], manager=team.get("manager"), rows=rows, departed=departed,
                totals=totals, rows_match_totals=summed == {k: totals[k] for k in STATS})


def default_paths(date, yahoo_pull=None, out_dir=None):
    """The command line's own inputs for a date (owner 2026-11-11: shared with package_scan.py)."""
    return dict(state=CG.STATE, schedule=CG.SCHEDULE, games=CG.GAMES, actuals=ACTUALS, status=STATUS,
                yahoo_pull=yahoo_pull or os.path.join(PULLS, f"pull_{date}.json"), league_tx=LEAGUE_TX, news_dir=NEWS,
                pairs=brief_pairs(date, out_dir or OUTDIR))


def build(date, paths, capture=None, now=None):
    """now (UTC, "YYYY-MM-DDTHH:MMZ"): the moment paths["tips"] is read at, the clock by default (read_tips)."""
    state = json.load(open(paths["state"], encoding="utf-8"))
    sched_rec = json.load(open(paths["schedule"], encoding="utf-8"))
    games = CG.load_games(paths["games"])
    wk, ws, we = CG.week_of(date)
    opp_seat = next((o["seat"] for o in sched_rec["owner_opponents"] if o["week"] == wk), None)
    me_t = next(t for t in state["teams"] if t["seat"] == CG.OWNER_SEAT)
    opp_t = next((t for t in state["teams"] if t["seat"] == opp_seat), None)
    if opp_t is None:
        raise ValueError(f"no opponent for week {wk} (seat {opp_seat}) in the league state")
    # owner 2026-10-23 (D2): a hand run uses the season pool when it exists; the morning run sets SEASON_POOL itself
    if not os.environ.get("SEASON_POOL") and os.path.exists(SEASON_POOL_DEFAULT):
        os.environ["SEASON_POOL"] = SEASON_POOL_DEFAULT
    P, by = CG.load_pool()
    zsum = lambda n: sum(by[n]["z"][c] for c in CG.CATS)

    unpooled = []

    def active(t):
        out = []
        for p in t["players"]:
            if p["slot"] == "IL":
                continue
            if p["player"] not in by:
                unpooled.append(p["player"]); continue
            out.append(dict(player=p["player"], team=p["yahoo_nba_team"], positions=p["positions"],
                            value=zsum(p["player"]), adj=CG.hoops.adj_value(by[p["player"]], ())))
        # owner 2026-11-16 (card: "Build both fixes"): the team's unpooled rows (a rostered player the pooled list
        # does not carry, e.g. Mario Hezonja 2026-11-15) count through their pool line (the auto row) when one exists
        for u in t.get("unpooled") or []:
            if (u.get("slot") or "").upper() == "IL":
                continue
            if u["player"] not in by:
                unpooled.append(u["player"]); continue
            out.append(dict(player=u["player"], team=u.get("nba_team"),
                            positions=u.get("positions") or [x.strip() for x in by[u["player"]]["pos"].split(",")],
                            value=zsum(u["player"]), adj=CG.hoops.adj_value(by[u["player"]], ())))
        return out
    mine, theirs = active(me_t), active(opp_t)

    # to date: the week's days through yesterday; a day with scheduled games and no box-score file is missing
    td_days = days_to_date(date, ws)
    sched_td = _sched(games, td_days)
    boxes, recs, missing, read = {}, {}, [], []
    for d in td_days:
        f = os.path.join(paths["actuals"], f"{d}.json")
        if os.path.exists(f):
            recs[d] = json.load(open(f, encoding="utf-8"))
            boxes[d] = played(recs[d], names=list(by)); read.append(d)
        elif sched_td[d]:
            missing.append(d)

    # A: Yahoo's own week totals are the column when the pull carries this matchup; the rebuild is the cross-check
    pull, why = load_pull(paths.get("yahoo_pull"))
    pull_why = why
    y_me = y_opp = y_left = y_names = None
    if pull is not None:
        y_me, y_opp, y_left, y_names, why = yahoo_to_date(pull, wk, me_t, opp_t)
    # the rebuild reads each day's Yahoo lineup where one is pinned this week, today's roster otherwise
    on_yahoo = y_names or {s: (yahoo_name(t, pull) if pull is not None else t["name"]) for s, t in (("me", me_t), ("opp", opp_t))}
    # audit item F3 (owner 2026-11-10): followed by team key, so a mid-week rename keeps the earlier days
    me_td = to_date(mine, boxes, team_lineups(me_t, pull, paths.get("yahoo_pull"), ws, date, on_yahoo["me"]), recs)
    opp_td = to_date(theirs, boxes, team_lineups(opp_t, pull, paths.get("yahoo_pull"), ws, date, on_yahoo["opp"]), recs)
    if y_me is not None:
        diffs = [dict(side=side, stat=k, yahoo=y[k], rebuild=r["totals"][k])
                 for side, y, r in (("me", y_me, me_td), ("opp", y_opp, opp_td)) for k in STATS if y[k] != r["totals"][k]]
        src = dict(source="yahoo", reason=None, rebuild_agrees=not diffs, differences=diffs, yahoo_games_remaining=y_left,
                   yahoo_names=y_names)
        me_now, opp_now = y_me, y_opp
    else:
        src = dict(source="rebuild", reason=why, rebuild_agrees=None, differences=[], yahoo_games_remaining=None,
                   yahoo_names=None)
        me_now, opp_now = me_td["totals"], opp_td["totals"]

    # remaining: today through the week's last day, status availability, the ten-slot fill
    rem_days = days_remaining(date, we)
    sched = add_cup_undated(_sched(games, rem_days), games, rem_days)
    # owner 2026-12-28 ("1"): the afternoon card reads today's tip times; the 5 AM card names no pin and nothing changes
    tips = read_tips(paths["tips"], now) if paths.get("tips") else None
    if tips and tips["off_teams"] and date in sched:
        sched[date] = sched[date] - set(tips["off_teams"])
    gone = set(tips["teams"]) if tips else set()
    if tips:
        tips["mine"] = sorted(r["player"] for r in mine if r["team"] in gone)
    if paths.get("status_file"):  # owner 2026-11-06: the afternoon lineup refresh reads the 3 PM status file by name
        status_file = paths["status_file"]
        with open(status_file, encoding="utf-8") as f:
            status = json.load(f)
    else:
        status, status_file = _status(paths["status"], date)
    avail = {r["player"]: r["availability"] for r in status.get("rows", [])}
    return_dates = _return_dates(status_file, P)
    avail[RETURNS] = {"today": date, "players": return_dates["players"]}
    lines = {p["player"]: p for p in P}
    me_rem, opp_rem = remaining(mine, sched, avail, lines), remaining(theirs, sched, avail, lines)
    me_fin, opp_fin = add(me_now, me_rem["totals"]), add(opp_now, opp_rem["totals"])
    v = dict(me_td=cat_values(me_now), opp_td=cat_values(opp_now),
             me_fin=cat_values(me_fin), opp_fin=cat_values(opp_fin))
    lead_td, lead = compare(v["me_td"], v["opp_td"]), compare(v["me_fin"], v["opp_fin"])
    nd = lambda c, fin: 3 if c in ("FG%", "FT%") else (1 if fin else 0)
    chance = cat_chances(me_now, me_rem, opp_now, opp_rem)  # M8
    status_range = _status_range(mine, sched, avail, lines, me_now, opp_now, opp_rem, me_rem)
    cats = [dict(cat=c, me_to_date=_r(v["me_td"][c], nd(c, False)), opp_to_date=_r(v["opp_td"][c], nd(c, False)),
                 me_final=_r(v["me_fin"][c], nd(c, True)), opp_final=_r(v["opp_fin"][c], nd(c, True)),
                 leader_to_date=lead_td[c], leader=lead[c], p_win=round(chance[c], 4),
                 margin=_r(margin(c, v["me_fin"][c], v["opp_fin"][c]), 3 if c in ("FG%", "FT%") else 1)) for c in CATS]

    def games_block(td, rem, roster):
        return dict(to_date_counted=sum(len(x["counted"]) for x in td["days"].values()),
                    to_date_benched=[[d, n] for d, x in sorted(td["days"].items()) for n in x["benched"]],
                    remaining_uncapped=sum(1 for d in sched for r in roster if r["team"] in sched[d]),
                    remaining_started=sum(rem["games"].values()), remaining_by_player=rem["games"])

    # pickups (M6, M7)
    left = CG.games_left(games, date, we)
    by_value = [dict(r, value=r["adj"]) for r in mine]
    cands = drop_candidates(by_value, left)
    fa_list = ((pull or {}).get("free_agents") or {}).get("freeAgents")
    pool = dict(source="yahoo" if fa_list is not None else "kit",
                reason=None if fa_list is not None else (pull_why or "the Yahoo pull carries no available-player list"),
                listed=len(fa_list) if fa_list is not None else None,
                ordering=((pull or {}).get("free_agents") or {}).get("ordering"),
                out=[], unknown_status=[], not_projected=[], skipped=[], kit_pool_not_listed=None)
    pick = dict(status="no finished low-value player", drop_candidates=cands, next_finish=next_finish(by_value, sched),
                top=[], pool_size=0, drop=None, pool=pool)
    # the pool is built every morning (M8 scans before anyone finishes); M7's scan still runs only on a finished player
    rostered = {p["player"] for t in state["teams"] for p in t["players"]}
    # owner 2026-11-16: a rostered player outside the pool (an auto row) is held in state["unpooled"]; never free
    rostered |= {u["player"] for u in (state.get("unpooled") or [])}
    veto = CG.hoops.do_not_draft()
    recent = _recent_boxes(paths["actuals"], date, names=list(by))
    kit_free = [p for p in P if p["player"] not in rostered and p["player"] not in veto and CG.hoops.availability(p) > 0]
    fas, fa_avail = [], {}
    if fa_list is not None:
        scored, pool["out"], pool["unknown_status"], pool["not_projected"] = yahoo_free_agents(fa_list, P)
        for y in scored:
            n, p = y["player"], by[y["player"]]
            why_skip = ("rostered in the league state" if n in rostered else "on the do-not-draft list" if n in veto
                        else "out in the kit pool" if CG.hoops.availability(p) <= 0 else None)
            if why_skip:
                pool["skipped"].append(dict(name=y["name"], team=y["team"], status=y["status"], reason=why_skip)); continue
            team, missed = _last_team_game(n, y["team"], recent)
            fas.append(dict(player=n, team=team, positions=y["positions"] or [x.strip() for x in p["pos"].split(",")],
                            value=zsum(n), adj=CG.hoops.adj_value(p, ()), missed=missed, status=y["status"],
                            waiver_date=y.get("waiver_date")))
            fa_avail[n] = y["availability"]
        listed = {f["player"] for f in fas} | {y["player"] for y in scored}
        pool["kit_pool_not_listed"] = sum(1 for p in kit_free if p["player"] not in listed)
    else:
        for p in kit_free:
            team, missed = _last_team_game(p["player"], CG.TEAM_CODE.get(p["team"], p["team"]), recent)
            fas.append(dict(player=p["player"], team=team, positions=[x.strip() for x in p["pos"].split(",")],
                            value=zsum(p["player"]), adj=CG.hoops.adj_value(p, ()), missed=missed))
    if cands:
        drop = cands[0]["player"]
        top = rank_pickups(me_now, opp_fin, mine, drop, fas, sched, dict(avail, **fa_avail), lines, today=date, started=gone)
        pick.update(status="ran", drop=cands[0], top=top, pool_size=len(fas))
    if capture is not None:   # owner 2026-11-11 (audit pick C): the model's own inputs, for package_scan.py; read only
        capture.update(mine=by_value, fas=fas, sched=sched, avail=dict(avail, **fa_avail), lines=lines, me_now=me_now,
                       opp_now=opp_now, opp_rem=opp_rem)
    pick["this_week"] = this_week_block(state, by, me_now, opp_now, opp_rem, by_value, fas, sched, date,
                                        dict(avail, **fa_avail), lines, paths.get("actuals"), last_day=rem_days == [date],
                                        started=gone)

    # today's lineup (owner 2026-10-22, the 3 PM check): Yahoo's slots against the best fill of today's games
    slot = {p["player"]: p["slot"] for p in me_t["players"]}
    slot.update({u["player"]: u.get("slot") or "BN" for u in me_t.get("unpooled") or []})   # owner 2026-11-16
    me_slots = [dict(player=r["player"], slot=slot[r["player"]], positions=r["positions"], team=r["team"]) for r in mine]
    playing = sched.get(date, set())
    value = {r["player"]: r["value"] for r in mine}
    moves = lineup_moves(me_slots, playing, avail, value, gone)
    on_today = [r["player"] for r in me_slots if r["slot"] not in BENCH_SLOTS and r["team"] in playing
                and avail.get(r["player"], 1.0) > 0]
    for m in moves:
        m["d_exp"] = round(today_swap_value(me_now, opp_now, opp_rem, mine, on_today, (m["start"], m["sit"]), sched,
                                            date, avail, lines), 3) if date in sched else 0.0
    # owner 2026-11-03: every starter's ranked bench replacements for today, by this week's categories (the deck's
    # Out-today card reads it when the live status calls a starter Out)
    score = (lambda b, s: today_swap_cats(me_now, opp_now, opp_rem, mine, on_today, (b["player"], s["player"]), sched,
                                          date, avail, lines)) if date in sched else (lambda b, s: {c: 0.0 for c in CATS})
    lineup_today = dict(date=date, games_today=bool(playing), moves=moves, alerts=lineup_alerts(moves),
                        d_exp=LINEUP_D_EXP, replacements=replacement_table(me_slots, playing, avail, score, gone),
                        slots={r["player"]: r["slot"] for r in me_slots})
    notice = fa_notice(mine, fas, (pick["this_week"] or {}).get("rows") or [])

    today_g = todays_games(games, date)
    lt = [lead_td[c] for c in CATS]
    board = dict(score=dict(me=lt.count("me"), opp=lt.count("opp"), tie=lt.count("tie")),
                 me=board_side(me_t, me_td, me_now, today_g), opp=board_side(opp_t, opp_td, opp_now, today_g))
    W = sum(1 for x in lead.values() if x == "me"); L = sum(1 for x in lead.values() if x == "opp")
    adds = _adds_block(date, ws, pull, paths, me_t)
    paths_used = dict(paths, status_file=status_file, pool=os.environ.get("SEASON_POOL") or "v69 preseason pool")
    paths_used.pop("pairs", None)
    checks = (pair_checks(paths["pairs"], mine, fas, sched, date, dict(avail, **fa_avail), lines, me_now, opp_now, opp_rem,
                          win_week_chance([chance[c] for c in CATS]), gone) if paths.get("pairs") else None)
    return dict(
        date=date, week=wk, window=[ws, we], me=dict(name=me_t["name"], seat=me_t["seat"]),
        opponent=dict(name=opp_t["name"], seat=opp_t["seat"]), league_state_as_of=state.get("as_of"),
        to_date_days=read, missing_days=missing, to_date_source=src, remaining_days=[d for d in rem_days if sched[d]],
        status_file=os.path.basename(status_file) if status_file else None,
        return_dates=dict(file=return_dates["file"], players={n: d for n, d in return_dates["players"].items()
                                                              if n in {r["player"] for r in mine + theirs}},
                          **({"warning": return_dates["warning"]} if return_dates.get("warning") else {})), cats=cats,
        **({"tips": tips} if tips else {}),
        projected=dict(wins=W, losses=L, ties=len(CATS) - W - L), exp_cats=sum(chance[c] for c in CATS),
        p_5plus=win_week_chance([chance[c] for c in CATS]), status_range=status_range, adds_this_week=adds, pair_checks=checks,
        lineup_gap=lineup_gap((y_left or {}).get("me"), sum(me_rem["games"].values())),
        totals=dict(me=dict(to_date=me_now, rebuild_to_date=me_td["totals"],
                            remaining={k: round(x, 2) for k, x in me_rem["totals"].items()}),
                    opp=dict(to_date=opp_now, rebuild_to_date=opp_td["totals"],
                             remaining={k: round(x, 2) for k, x in opp_rem["totals"].items()})),
        games=dict(me=games_block(me_td, me_rem, mine), opp=games_block(opp_td, opp_rem, theirs)),
        rebuild_rosters=dict(me={d: x["roster"] for d, x in me_td["days"].items()},
                             opp={d: x["roster"] for d, x in opp_td["days"].items()}),
        pickups=pick, best_pickup=best_pickup(pick["this_week"], adds), lineup_today=lineup_today, fa_notice=notice, unpooled_active=sorted(set(unpooled)), board=board,
        method=dict(
            to_date=("Yahoo's week totals (get_matchups through Flaim, the morning pull); the box-score rebuild is the "
                     "cross-check" if src["source"] == "yahoo" else
                     "reconstructed from box scores (" + str(src["reason"]) + ")"),
            rebuild=("a day with Yahoo's pinned lineup counts its active slots (not BN, IL or IL+); any other day "
                     "counts every non-IL player on today's roster who played, ten per day by the daily-fill rule "
                     "when more played; each day's source is in rebuild_rosters"),
            projection="season-pool per-game line x each remaining game x today's status availability (a later day, from "
                       "ESPN's return date on: the share such players have played, " + ", ".join(
                           f"{share:.2f} at {top:.2f} today" for top, share in CG.RETURN_SHARE) + "); ten-slot daily fill; "
                       "IL counts 0; unpooled rows through their pool line",
            percentages="total makes / total attempts, actual plus projected",
            drop="no game left this week and board value below the active roster's median",
            chances=("P(win) per category: the normal approximation on the final totals; to date fixed, the remaining "
                     "games' variance from the season per-game CV (FG%/FT%: binomial makes x PCT_MIX_INFL^2); the "
                     "shared weekly shock left out"),
            this_week=("each free agent in place of the below-median player whose drop helps most, after tonight or, when "
                       "his team plays today, the same day if that is better (row 'timing'); "
                       "ranked by the change in expected categories won (the sum of the nine changes in P(win)); "
                       "season cost = the change in expected weekly categories against the other eleven teams"),
            pickups=("Yahoo's available-player list (" + str(pool["listed"]) + " listed, Yahoo-wide ownership order), "
                     "each from today on at his Yahoo letter's availability" if pool["source"] == "yahoo" else
                     "every pooled free agent from today on") + ", ranked by projected category wins gained, then gap closed"),
        inputs={k: dict(path=os.path.relpath(p, KIT) if isinstance(p, str) and p.startswith(KIT) else p,
                        sha256=_sha(p) if isinstance(p, str) and os.path.isfile(p) else None)
                for k, p in paths_used.items()})


def _recent_boxes(actuals_dir, date, names=None):
    """The last LOOKBACK_DAYS of box-score records before `date`: [(date, {name: (team, dnp)}, teams played)], names
    as played() reads them."""
    index = BP.name_index(names) if names is not None else None
    out = []
    for i in range(1, LOOKBACK_DAYS + 1):
        d = (_d(date) - datetime.timedelta(days=i)).isoformat()
        f = os.path.join(actuals_dir, f"{d}.json")
        if os.path.exists(f):
            rec = json.load(open(f, encoding="utf-8"))
            who = {n: (p.get("team"), bool(p.get("dnp"))) for p in rec.get("players", []) for n in [_card_name(p, index)] if n}
            teams = {CG.TEAM_CODE.get(p.get("team"), p.get("team")) for p in rec.get("players", []) if p.get("team")}
            out.append((d, who, teams))
    return out


def _last_team_game(name, pool_team, recent):
    """(team, missed): the team from his most recent box score in the lookback (the pool's team otherwise), and the
    date of his team's latest game in the lookback if he did not play in it."""
    team = pool_team
    for d, who, _ in recent:
        if name in who and who[name][0]:
            team = CG.TEAM_CODE.get(who[name][0], who[name][0]); break
    for d, who, teams in recent:
        if team in teams:
            return team, (None if name in who and not who[name][1] else d)
    return team, None


LEAGUE_TX = os.path.join(CG.KIT, "data", "managers", "transactions.json")
NEWS = os.path.join(CG.KIT, "data", "news")


def brief_pairs(date, briefs_dir=None):
    """The day's brief's top pairs [{add, drop}], or [] (no brief, a hold day): the pairs the decision card checks."""
    p = os.path.join(briefs_dir or OUTDIR, f"brief_{date}.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return [dict(add=x["add"], drop=x["drop"]) for x in (json.load(f).get("waiver_top") or [])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", required=True)
    ap.add_argument("--out-dir", default=OUTDIR)
    ap.add_argument("--state", default=CG.STATE); ap.add_argument("--schedule", default=CG.SCHEDULE)
    ap.add_argument("--games", default=CG.GAMES); ap.add_argument("--actuals", default=ACTUALS)
    ap.add_argument("--status-dir", default=STATUS)
    ap.add_argument("--yahoo-pull", help="the Flaim pull (default data/source/flaim/pull_<date>.json)")
    a = ap.parse_args()
    pull = a.yahoo_pull or os.path.join(PULLS, f"pull_{a.date}.json")
    try:
        rec = build(a.date, dict(state=a.state, schedule=a.schedule, games=a.games, actuals=a.actuals, status=a.status_dir,
                                 yahoo_pull=pull, league_tx=LEAGUE_TX, news_dir=NEWS, pairs=brief_pairs(a.date, a.out_dir)))
    except Exception as e:  # noqa: BLE001 — any failure is one FAIL line; the deck then draws no card
        print(f"WEEK MATCHUP: FAIL — {a.date}: {type(e).__name__}: {e}")
        return 1
    os.makedirs(a.out_dir, exist_ok=True)
    out = os.path.join(a.out_dir, f"week_matchup_{a.date}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    p, pk = rec["projected"], rec["pickups"]
    pick = (f"best pickup: {rec['best_pickup']['text']} ({pk['this_week']['pool_size']} free agents scored from the "
            f"{'Yahoo list' if pk['pool']['source'] == 'yahoo' else 'kit pool'})")
    src = rec["to_date_source"]
    tds = ("to date from Yahoo (" + ("rebuild agrees" if src["rebuild_agrees"] else
                                     f"rebuild differs on {len(src['differences'])} stat(s)") + ")"
           if src["source"] == "yahoo" else f"to date rebuilt ({src['reason']})")
    print(f"WEEK MATCHUP: PASS — {a.date}: week {rec['week']} vs {rec['opponent']['name']}; {tds}; to date "
          f"{len(rec['to_date_days'])} day(s), {len(rec['missing_days'])} missing; projected {p['wins']}-{p['losses']}-{p['ties']}; "
          f"{rec['return_dates']['warning'] + '; ' if rec['return_dates'].get('warning') else ''}"
          f"{pick}; pool {os.path.basename(str(rec['inputs']['pool']['path']))}; "
          f"wrote {os.path.relpath(out, KIT) if out.startswith(KIT) else out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
