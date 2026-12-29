#!/usr/bin/env python3
"""The weekly accuracy card (owner 2026-10-27, "Weekly accuracy card ... build all four parts"): each finished week is
graded and appended to report/accuracy.json (one row per week, never rewritten), report/accuracy.md regenerated.

  1 player lines   the frozen preseason line (the draft lock, deck players_v69.csv) and, from week 3, the in-season
                   line snapshotted the Sunday before the week (report/accuracy/lines_week<N>.csv, weekly_preview
                   --snapshot), each against the week's regular-season box scores: per category the average
                   projection and result, the bias, the mean absolute error and the rank correlation; FG% and FT%
                   pooled as total makes over total attempts. Players with 2+ games in the week (method of the
                   2026-10-27 audit). From week 11 every game counts, whatever spelling the box pull filed it under
                   (D-SP-1, owner 2026-12-29); weeks 1-10 left about nine players a week out. Their rows stay as they
                   were, and the first row on the new count carries those weeks recounted ("recounted"), this part and
                   the whole pool's availability.
  2 availability   the share of his NBA team's games each player played, grouped by the availability the simulator
                   assumes for him (arena.weekly_availability on the frozen line's tag). Two groups: every player in the
                   frozen pool ("availability"), and since D-AV-2 (owner 2026-12-28) the players on ACTIVE fantasy slots in
                   the Sunday snapshot ("availability_active"), the only ones the simulator plays and so the group its
                   tiers are judged on.
  3 your forecasts the owner's pre-week ledger score (report/calibration.json) and the daily card's week
                   (report/calibration_daily.json), carried as they are.
  4 all matchups   every matchup's pre-week forecast (report/calibration_league.json, weekly_preview --league)
                   scored against the week's final category record: Brier of seat a's P(win) (the pairing's first seat).

    python3 scripts/accuracy_week.py --week 1 [--actuals data/actuals] [--out report/accuracy.json]
"""
import argparse
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
DECK = os.path.abspath(os.environ.get("DECK_REPO") or os.path.join(KIT, "..", "yahoo-fantasy-basketball"))
FROZEN = os.path.join(DECK, "arena", "results", "players_v69.csv")
ACTUALS = os.path.join(KIT, "data", "actuals")
WEEKS = os.path.join(KIT, "data", "weeks")
OUT = os.path.join(KIT, "report", "accuracy.json")
SNAPSHOTS = os.path.join(KIT, "report", "accuracy")
LEDGER = os.path.join(KIT, "report", "calibration.json")
DAILY = os.path.join(KIT, "report", "calibration_daily.json")
LEAGUE = os.path.join(KIT, "report", "calibration_league.json")
LEAGUE_REAL = os.path.join(KIT, "report", "calibration_league_real.json")   # build 5, first slice: the real-games forecast
CATS = ("pts", "reb", "ast", "stl", "blk", "tpm", "tov")
MIN_GAMES = 2
NAMES = "every spelling"      # a graded row's method.names since D-SP-1; weeks 1-10 have none (joined on the pool's spelling alone)


class AccuracyError(Exception):
    pass


def _spearman(x, y):
    n = len(x)
    if n < 3:
        return None
    rk = lambda v: {i: r for r, i in enumerate(sorted(range(n), key=lambda i: v[i]))}
    a, b = rk(x), rk(y)
    return 1 - 6 * sum((a[i] - b[i]) ** 2 for i in range(n)) / (n * (n * n - 1))


def rows_by_name(names, games):
    """{name: [his box rows]} for the spellings a line file or a roster carries; a name with no game has no entry. The box
    pull files a row under the kit file's spelling ("Michael Porter Jr", "Cam Johnson"); the rosters and both line files
    carry "Michael Porter Jr." and "Cameron Johnson". Joined as written, eleven active players of weeks 1-9 counted as never
    playing (211 games) and the healthy share read 0.846 for 0.894 (found 2026-12-29), and the line grades of weeks 1-10
    left about nine players a week out (D-SP-1). The join is the week card's (week_matchup._card_name): the source's
    spelling, then the pool name, through box_pull's index and the alias table."""
    import box_pull as BP
    index = BP.name_index(sorted(names), BP.load_aliases())
    out = {}
    for pool, rows in games.items():
        for r in rows:
            n = BP.match_name(r.get("name") or pool, index) or BP.match_name(pool, index)
            if n in names:
                out.setdefault(n, []).append(r)
    return out


def games_by_roster_name(names, games):
    """{name: games played}, 0 for a name with none (rows_by_name)."""
    rows = rows_by_name(names, games)
    return {n: len(rows.get(n, ())) for n in names}


def grade_lines(lines, games, min_games=MIN_GAMES):
    """lines {name: {cat: per-game, fg_pct, fga, ft_pct, fta}}; games {the box pull's spelling: [box rows]}, joined to the
    lines' own (rows_by_name)."""
    games = rows_by_name(lines, games)
    q = [n for n in games if len(games[n]) >= min_games]
    out = dict(players=len(q), cats={}, pct={})
    if not q:
        return out
    for c in CATS:
        pr = [float(lines[n][c]) for n in q]
        ac = [sum(r[c] for r in games[n]) / len(games[n]) for n in q]
        mp, ma = sum(pr) / len(q), sum(ac) / len(q)
        out["cats"][c] = dict(proj=mp, actual=ma, bias_pct=100 * (mp - ma) / ma if ma else None,
                              mae=sum(abs(p - a) for p, a in zip(pr, ac)) / len(q), rank_corr=_spearman(pr, ac))
    for c, m, a in (("fg_pct", "fgm", "fga"), ("ft_pct", "ftm", "fta")):
        att = sum(float(lines[n][a]) for n in q)
        made, tried = sum(r[m] for n in q for r in games[n]), sum(r[a] for n in q for r in games[n])
        out["pct"][c] = dict(proj=sum(float(lines[n][c]) * float(lines[n][a]) for n in q) / att if att else None,
                             actual=made / tried if tried else None, attempts=tried)
    return out


# D-AV-1 (owner 2026-12-15, "Re-fit to measured, Monday"): healthy moves to 0.75, the value risk carried before
# 2026-11-16, so a row keyed by value alone no longer says its tier. Each row names its tier as its week's engine
# assigns it. The same day's "Set to 0.75, = healthy" put healthy and mild both at 0.75 (mild is 0.64 since 2026-12-28,
# council 4-1; healthy 0.89 and risk 0.78 since 2027-01-04, D-AV-2), so from week 10 each row is keyed by the tier NAME the
# engine gives the player (arena.weekly_tier), never by the value.


def tier_names(arena, lines):
    """{player: tier name} from the live engine's arena.weekly_tier."""
    return {n: arena.weekly_tier(p) for n, p in lines.items()}


def grade_availability(tier, team, played, team_games, names=None):
    """tier {name: assumed availability}; team {name: NBA team}; played {name: games}; team_games {team: games};
    names {player: tier name} (tier_names): with it each row is keyed by its tier name and carries "tier"; without it,
    keyed by the assumed value as "0.00" (weeks 1-9)."""
    out = {}
    for n, t in tier.items():
        tg = team_games.get(team.get(n), 0)
        if not tg:
            continue
        k = names[n] if names else f"{t:.2f}"
        r = out.setdefault(k, dict(assumed=round(t, 2), played=0, team_games=0, share=0.0,
                                   **({"tier": k} if names else {})))
        r["played"] += played.get(n, 0); r["team_games"] += tg
    for r in out.values():
        r["share"] = r["played"] / r["team_games"]
    return out


def active_availability(week, games, team_games, arena, snapshots=SNAPSHOTS, frozen=None):
    """D-AV-2 (owner 2026-12-28): grade_availability over the players the simulator plays: those on an active fantasy
    slot (not IL) of any of the 12 teams in the Sunday snapshot before the week (state_week<N>.json), each by the tier the
    live engine gives his line that Sunday (lines_week<N>.csv; frozen {player: line} for a name it lacks), on his club in
    the snapshot. None when the week has no snapshot. The settings of D-AV-1 (0.75 / 0.59) came from the whole frozen pool:
    it also holds IL players and free agents, who play less, and until D-SP-1 it counted the players the box pull spells
    another way as absent. A player with no line is left out."""
    state, lines = (os.path.join(snapshots, n) for n in (f"state_week{week}.json", f"lines_week{week}.csv"))
    if not (os.path.exists(state) and os.path.exists(lines)):
        return None
    with open(lines, encoding="utf-8") as f:
        by = dict(frozen or {}, **{r["player"]: r for r in csv.DictReader(f)})
    with open(state, encoding="utf-8") as f:
        rows = [p for t in json.load(f)["teams"] for p in t["players"] if not str(p.get("slot")).startswith("IL") and p["player"] in by]
    club = {p["player"]: p.get("pool_team") or by[p["player"]]["team"] for p in rows}
    return grade_availability({n: arena.weekly_availability(by[n]) for n in club}, club, games_by_roster_name(club, games),
                              team_games, names=tier_names(arena, {n: by[n] for n in club}))


def assumed_then(rec, week):
    """{tier: the availability that week assumed}, from its own graded row: a row names its tier since week 10, and before that
    is keyed by the value alone."""
    import fit_constants as FC
    return {t: r["assumed"] for k, r in (rec["weeks"].get(str(week), {}).get("availability") or {}).items()
            for t in ([r["tier"]] if r.get("tier") else [FC.VALUE_TIER[k]] if k in FC.VALUE_TIER else ["out", "recovery"])}   # "0.00" was both


def active_history(week, rec, load, arena, snapshots=SNAPSHOTS, frozen=None):
    """{week: active_availability} for every week up to `week`, each tier at the value its own week assumed (assumed_then;
    rec, the accuracy record). load(w) returns the week's (games, team_games). The rows of weeks 1-10 hold the frozen pool
    only and are never rewritten, so the newest row carries the whole history on the one group."""
    out = {}
    for w in range(1, week + 1):
        a = active_availability(w, *load(w), arena, snapshots, frozen)
        if a is None:
            continue
        if w != week:
            then = assumed_then(rec, w)
            for t, r in a.items():
                r["assumed"] = then.get(t)
        out[str(w)] = a
    return out


def grade_matchups(forecast, week):
    """forecast {"pairs": [{a, b, p_win (seat a), exp_cats}]} or None; week = data/weeks/week_N.json."""
    if not forecast:
        return dict(n=0, note="no pre-week forecast recorded for this week")
    by_seat = {t["seat"]: t for t in week["teams"].values()}
    rows = []
    for p in forecast["pairs"]:
        s = by_seat[p["a"]]["yahoo_score"]
        won = 1 if s["wins"] >= 5 else 0
        rows.append(dict(a=p["a"], b=p["b"], p_win=p["p_win"], won=won, cats_won=s["wins"], exp_cats=p.get("exp_cats"),
                         brier=(p["p_win"] - won) ** 2))
    return dict(n=len(rows), brier=sum(r["brier"] for r in rows) / len(rows), rows=rows)


def grade_matchup_ledgers(week, wk, league=LEAGUE, league_real=LEAGUE_REAL):
    """The flat forecast and the real-games forecast (owner 2026-10-27, build 5), each from its own ledger."""
    out = {}
    for key, path in (("matchups", league), ("matchups_real", league_real)):
        lg = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"weeks": {}}
        out[key] = grade_matchups(lg["weeks"].get(str(week)), wk)
    return out


def append(path, week, row):
    rec = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"weeks": {}}
    if str(week) in rec["weeks"]:
        raise AccuracyError(f"week {week} is already graded in {path}; the record is append-only")
    rec["weeks"][str(week)] = row
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    return rec


def _weeks():
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_schedule", os.path.join(KIT, "report", "schedule", "build_schedule.py"))
    bs = importlib.util.module_from_spec(spec); spec.loader.exec_module(bs)
    return [(n, s.isoformat(), e.isoformat()) for n, s, e in bs.weeks()]


def week_games(week, actuals):
    """{the box pull's spelling (the pool's, or the source's own for a row filed under none): [box rows]}, {team: games} and
    the days, from the week's regular-season box scores."""
    import datetime
    s, e = next((s, e) for n, s, e in _weeks() if n == week)
    d, end = datetime.date.fromisoformat(s), datetime.date.fromisoformat(e)
    games, team_games, seen, days = {}, {}, set(), []
    while d <= end:
        p = os.path.join(actuals, f"{d.isoformat()}.json")
        if os.path.exists(p):
            a = json.load(open(p, encoding="utf-8"))
            if all(g.get("season_type") == 2 for g in a.get("games", [])) and a.get("games"):
                days.append(d.isoformat())
                for r in a["players"]:
                    if (r["team"], r["game"]) not in seen:
                        seen.add((r["team"], r["game"])); team_games[r["team"]] = team_games.get(r["team"], 0) + 1
                    if not r.get("dnp"):
                        games.setdefault(r.get("pool_name") or r["name"], []).append(r)
        d += datetime.timedelta(days=1)
    return games, team_games, days


def _lines(path):
    with open(path, encoding="utf-8") as f:
        # owner 2026-12-22: unrostered players rated automatically (season_lines.AVAILABLE_NOTE) are bench lines the
        # weeks before never held; left out, the weekly line error stays comparable across weeks
        return {r["player"]: r for r in csv.DictReader(f) if not (r.get("note") or "").startswith("auto: available")}


def grade_snapshots(week, games, snapshots):
    """The in-season line snapshotted the Sunday before the week and, beside it, the minutes-trend candidate
    (owner 2026-10-27, build 2: lines_week<N>_mt.csv); a missing file is named, never substituted."""
    out = {}
    for key, name, what in (("in_season", f"lines_week{week}.csv", "in-season snapshot"),
                            ("candidate_minutes", f"lines_week{week}_mt.csv", "minutes-trend candidate snapshot"),
                            # owner 2026-11-12: the threes-split candidate (threes_line.py), graded on threes made
                            ("candidate_threes", f"lines_week{week}_3s.csv", "threes-split candidate snapshot"),
                            # owner 2026-12-21 (card "Shadow candidate now"): the usage-share candidate (usage_line.py), graded on points
                            ("candidate_usage", f"lines_week{week}_usg.csv", "usage-share candidate snapshot")):
        p = os.path.join(snapshots, name)
        out[key] = grade_lines(_lines(p), games) if os.path.exists(p) else dict(note=f"no {what} recorded before this week")
    return out


def counted(week, games, team_games, arena, flines, snapshots):
    """The part of a week's row that reads box scores by name: the line grades and the whole frozen pool's availability."""
    tier = {n: arena.weekly_availability(p) for n, p in flines.items()}
    return dict(lines=dict(preseason=grade_lines(flines, games), **grade_snapshots(week, games, snapshots)),
                availability=grade_availability(tier, {n: p["team"] for n, p in flines.items()}, games_by_roster_name(flines, games),
                                                team_games, names=tier_names(arena, flines)))


def recount(week, rec, load, arena, flines, snapshots):
    """D-SP-1: {week: {days, lines, availability}} for every week graded before `week` on the pool's spelling alone, counted
    again on every spelling, each tier at what its own week assumed. load(w) returns the week's (games, team_games, days); a
    week with no box score on disk is left out. {} when no such week is left or a graded row already carries them: the old
    rows are never rewritten, so the first row on the new count carries them, once."""
    if any(r.get("recounted") for r in rec["weeks"].values()):
        return {}
    out = {}
    for w in sorted(int(k) for k, r in rec["weeks"].items() if int(k) < week and not (r.get("method") or {}).get("names")):
        games, team_games, days = load(w)
        if not days:
            continue
        again = counted(w, games, team_games, arena, flines, snapshots); then = assumed_then(rec, w)
        was = rec["weeks"][str(w)].get("lines") or {}      # a line that week's row did not grade is not graded now
        again["lines"] = {k: g if (was[k] or {}).get("cats") else was[k] for k, g in again["lines"].items() if k in was}
        for t, r in again["availability"].items():
            r["assumed"] = then.get(t)
        out[str(w)] = dict(days=days, **again)
    return out


def recounted(weeks):
    """The weeks a later row carries recounted (recount), {} while none does. weeks: the accuracy record's rows."""
    return next((weeks[k]["recounted"] for k in sorted(weeks, key=int) if weeks[k].get("recounted")), {})


def grade_week_lines(week, actuals, frozen):
    games, _, days = week_games(week, actuals)
    return dict(grade_lines(_lines(frozen), games), days=days)


def run(week, actuals=ACTUALS, out=OUT, frozen=FROZEN, weeks_dir=WEEKS, ledger=LEDGER, daily=DAILY, league=LEAGUE,
        snapshots=SNAPSHOTS, league_real=LEAGUE_REAL):
    read = {}
    load = lambda w: read[w] if w in read else read.setdefault(w, week_games(w, actuals))
    games, team_games, days = load(week)
    flines = _lines(frozen)
    row = dict(week=week, days=days, method=dict(min_games=MIN_GAMES, frozen=os.path.basename(frozen), names=NAMES))
    for d in (os.path.join(DECK, "scripts"), os.path.join(DECK, "arena")):
        if d not in sys.path:
            sys.path.insert(0, d)
    import arena
    row.update(counted(week, games, team_games, arena, flines, snapshots))
    past = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {"weeks": {}}
    row["availability_active"] = active_history(week, past, lambda w: load(w)[:2], arena, snapshots, flines)
    again = recount(week, past, load, arena, flines, snapshots)
    if again:
        row["recounted"] = again
    led = json.load(open(ledger, encoding="utf-8")) if os.path.exists(ledger) else {"weeks": {}}
    dl = json.load(open(daily, encoding="utf-8")) if os.path.exists(daily) else {"weeks": {}}
    w = led["weeks"].get(str(week)) or {}
    d = dl["weeks"].get(str(week)) or {}
    row["owner"] = dict(p_win=w.get("p_win"), exp_cats=w.get("exp_cats"), score=w.get("score"),
                        daily=dict(n_forecasts=d.get("n_forecasts"), brier=d.get("brier"), baseline_brier=d.get("baseline_brier"),
                                   skill=d.get("skill")) if d else None)
    with open(os.path.join(weeks_dir, f"week_{week}.json"), encoding="utf-8") as f:
        row.update(grade_matchup_ledgers(week, json.load(f), league, league_real))
    rec = append(out, week, row)
    write_md(out, rec)
    return row


def write_md(out, rec=None):
    """Render the card to a string first, then write it (owner 2026-11-02, runner finding 2: the 11-02 run opened the
    file for writing before render() raised, and committed a 0-byte accuracy.md). rec defaults to the record on disk."""
    if rec is None:
        with open(out, encoding="utf-8") as f:
            rec = json.load(f)
    text = render(rec)
    with open(out[:-5] + ".md", "w", encoding="utf-8") as f:
        f.write(text)
    return text


def render(rec):
    f = lambda v, p=2: "–" if v is None else f"{v:.{p}f}"
    L = ["# Forecast accuracy — week by week", "",
         "Each finished week graded against the box scores and the final scores (`scripts/accuracy_week.py`; "
         "`report/accuracy.json` is the record, one row per week, never rewritten). Players with 2+ games in the week.", ""]
    again = recounted(rec["weeks"])
    rows = [x for k in sorted(rec["weeks"], key=int) for x in [(k, rec["weeks"][k])] + ([(f"{k} recounted", again[k])] if k in again else [])]
    if again:
        first, last = min(again, key=int), max(again, key=int)
        L += [f"Week{'s' if first != last else ''} {first}{'-' + last if first != last else ''} first left out players whose names the box scores "
              "spell another way (Michael Porter Jr., Cameron Johnson and others; D-SP-1, 2026-12-29). Those rows stay as they were; the "
              "\"recounted\" row under each is the same week with every game counted, as every later week is, and the switch rules below read it."
              + "".join(f" Week {k} recounted leaves out {', '.join(gone)}: no longer a regular-season day in the box scores."
                        for k in sorted(again, key=int) for gone in [sorted(set(rec["weeks"][k].get("days") or []) - set(again[k]["days"]))] if gone), ""]
    L += ["## Player lines: points per game (projected / actual, bias, MAE, rank correlation)", "",
          "| week | players | preseason | bias | MAE | rank | in-season | bias | MAE | rank | minutes candidate | bias | MAE | rank |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    cell = lambda s: (f"{f(s.get('proj'))} / {f(s.get('actual'))} | {f(s.get('bias_pct'), 1)}% | {f(s.get('mae'))} | {f(s.get('rank_corr'))}"
                      if s else "no snapshot | | | ")
    for k, r in ((k, x["lines"]) for k, x in rows):
        # a week graded before a snapshot column existed (week 1 predates candidate_minutes) renders "no snapshot"
        L.append(f"| {k} | {r['preseason']['players']} | " + " | ".join(cell((r.get(x) or {}).get("cats", {}).get("pts", {})) for x in ("preseason", "in_season", "candidate_minutes")) + " |")
    L += ["", "Switch rule (D-ML-1, pre-committed 2026-10-27): the minutes candidate replaces nothing until its MAE beats the "
          "in-season line's on PTS, REB and AST in 3 of 4 consecutive graded weeks, on the owner's word. Met in weeks 2, 3 and "
          "4; switched on PTS, REB and AST on 2026-11-16 (owner: \"Switch now\"). From week 6 the in-season line carries it."]
    L += ["", "## Player lines: threes made per game (projected / actual, bias, MAE, rank correlation)", "",
          "| week | players | in-season | bias | MAE | rank | threes-split candidate | bias | MAE | rank |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in ((k, x["lines"]) for k, x in rows):
        L.append(f"| {k} | {r['preseason']['players']} | " + " | ".join(cell((r.get(x) or {}).get("cats", {}).get("tpm", {})) for x in ("in_season", "candidate_threes")) + " |")
    L += ["", "Switch rule (D-TS-1, pre-committed 2026-11-12): the threes-split candidate replaces nothing until its MAE on threes "
          "made beats the in-season line's in 3 of 4 consecutive graded weeks, on the owner's word."]
    L += ["", "## Player lines: points per game, usage-share candidate (projected / actual, bias, MAE, rank correlation)", "",
          "| week | players | in-season | bias | MAE | rank | usage-share candidate | bias | MAE | rank |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in ((k, x["lines"]) for k, x in rows):
        L.append(f"| {k} | {r['preseason']['players']} | " + " | ".join(cell((r.get(x) or {}).get("cats", {}).get("pts", {})) for x in ("in_season", "candidate_usage")) + " |")
    L += ["", "Switch rule (D-US-1, pre-committed 2026-12-21): the usage-share candidate replaces nothing until its MAE on points "
          "beats the in-season line's in 3 of 4 consecutive graded weeks, on the owner's word."]
    act = next((rec["weeks"][k]["availability_active"] for k in sorted(rec["weeks"], key=int, reverse=True)
                if rec["weeks"][k].get("availability_active")), None)
    if act:
        L += ["", "## Availability on active roster slots: share of team games played, by the tier the simulator assumes", "",
              "The players on active slots in the Sunday snapshot before each week: the only ones the simulator plays, so the "
              "group its tiers are judged on (D-AV-2, 2026-12-28). Every week is measured the same way, at what that week assumed.", "",
              "| week | tier | assumed | played / team games | share |", "|---|---|---|---|---|"]
        for k in sorted(act, key=int):
            for t, a in sorted(act[k].items()):
                L.append(f"| {k} | {t} | {f(a['assumed'])} | {a['played']} / {a['team_games']} | {a['share']:.2f} |")
    L += ["", "## Availability: share of team games played, by the tier the simulator assumes", ""]
    if act:
        L += ["Every player in the frozen preseason pool, IL players and free agents included: the draft boards' group.", ""]
    L += ["| week | tier | assumed | played / team games | share |", "|---|---|---|---|---|"]
    for k, x in rows:
        for t, a in sorted(x["availability"].items()):
            L.append(f"| {k} | {t} | {f(a['assumed'])} | {a['played']} / {a['team_games']} | {a['share']:.2f} |")
    L += ["", "## Forecasts", "", "| week | your P(win) | result | daily card Brier vs lead | league matchups scored | league Brier (real games, primary) | league Brier (flat 3.5, shadow) |",
          "|---|---|---|---|---|---|---|"]
    for k in sorted(rec["weeks"], key=int):
        r = rec["weeks"][k]; o = r["owner"]; m = r["matchups"]; mr = r.get("matchups_real") or {}; sc = o.get("score") or {}
        dly = o.get("daily") or {}
        L.append(f"| {k} | {f(o.get('p_win'), 3)} | {sc.get('cats_won', '–')} cats | {f(dly.get('brier'), 3)} vs {f(dly.get('baseline_brier'), 3)} | "
                 f"{m.get('n', 0)} | {f(mr.get('brier'), 3)} | {f(m.get('brier'), 3)} |")
    L += ["", "Switch rule (D-RG-1, pre-committed 2026-10-27): the real-games forecast replaces the flat one only after a lower Brier "
          "over at least 4 consecutive graded weeks, on the owner's word. D-RG-1 met over weeks 3-6 (validation report "
          "2026-12-10); switched on the owner's word 2026-12-10 (\"Switch now\"). Your P(win) is on real games from the first "
          "week whose ledger row says method \"real games\"; the flat forecast is kept beside it as a shadow."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--week", type=int)
    ap.add_argument("--render", action="store_true", help="re-render accuracy.md from accuracy.json; grades nothing, appends nothing")
    ap.add_argument("--actuals", default=ACTUALS); ap.add_argument("--out", default=OUT)
    ap.add_argument("--weeks-dir", default=WEEKS); ap.add_argument("--league", default=LEAGUE)
    ap.add_argument("--ledger", default=LEDGER); ap.add_argument("--daily", default=DAILY)
    a = ap.parse_args()
    if a.render:
        try:
            text = write_md(a.out)
        except (OSError, ValueError, KeyError) as e:
            print(f"ACCURACY RENDER: FAIL — {e}"); return 1
        print(f"ACCURACY RENDER: PASS — {os.path.relpath(a.out[:-5] + '.md', KIT)} ({len(text)} chars)"); return 0
    if a.week is None:
        print("ACCURACY: FAIL — --week is required (or --render)"); return 1
    try:
        r = run(a.week, a.actuals, a.out, weeks_dir=a.weeks_dir, ledger=a.ledger, daily=a.daily, league=a.league)
    except (AccuracyError, OSError, ValueError, KeyError, StopIteration) as e:
        print(f"ACCURACY: FAIL — {e}"); return 1
    print(f"ACCURACY: PASS — {summary(r)}")
    return 0


def summary(r):
    p = r["lines"]["preseason"]
    pts = p["cats"].get("pts")
    m = r["matchups"]
    act = (r.get("availability_active") or {}).get(str(r["week"])) or {}
    again = r.get("recounted") or {}
    return (f"week {r['week']}: {p['players']} players" + (f", points {pts['proj']:.2f} projected / {pts['actual']:.2f} actual" if pts else "")
            + f"; {m.get('n', 0)} league matchup(s) scored" + (f" (Brier {m['brier']:.3f})" if m.get("n") else "")
            + ("; active slots played " + ", ".join(f"{t} {a['share']:.2f} (assumed {a['assumed']:.2f}, n {a['team_games']})" for t, a in sorted(act.items()))
               if act else "; active slots: no Sunday snapshot for this week")
            + (f"; week{'s' if len(again) > 1 else ''} {', '.join(again)} recounted on every spelling beside the first rows" if again else ""))


if __name__ == "__main__":
    sys.exit(main())
