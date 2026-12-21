#!/usr/bin/env python3
"""The usage-share candidate line (owner 2026-12-21, cards "Basketball-Reference (Recommended)", "Shadow candidate now
(Recommended)" and "Match minutes line (Recommended)"): the live season line's points scaled, per player, by a
recency-weighted usage forecast over the usage the blend already implies. It isolates the signal the minutes line
cannot see: more shots per minute when a teammate is out, not more minutes.
    usage of a game   = 100 x his possessions used / the team's possessions in his minutes (form_board.usage; possessions
                        used = FGA + 0.44 FTA + TOV). Known-answer check 2026-12-21: on the box scores through 12-20 it
                        matched Basketball-Reference's 2026-27 USG% within 1 point for 263 of 264 players with 300+
                        minutes (median gap 0.2).
    recent            = the same, pooled over his regular-season games weighted 0.5 ** (age / HALF_LIFE), newest first;
                        n_eff = the sum of those weights
    forecast usage    = (PRIOR_GAMES * prior + n_eff * recent) / (PRIOR_GAMES + n_eff)
    implicit usage    = (STATS_PRIOR * prior + games * season usage) / (STATS_PRIOR + games)
                        STATS_PRIOR = the blend's own points prior (season_lines.PRIOR_GAMES['PTS']), read live: the usage
                        the blended points line already "believes", at the speed the blend moves (minutes_line's two-prior
                        rule; with one prior in both places the ratio is 1.0 by construction)
    candidate points  = the live points x (forecast / implicit); every other column is the live line's
    prior             = his 2025-26 USG% from Basketball-Reference's advanced table (data/reference/usage_prior_2025-26.csv,
                        pulled 2026-12-21, manifest beside it), used only on MIN_PRIOR_MP minutes or more
A player with no prior row is left unscaled and named; with no games the candidate equals the live line.
HALF_LIFE and PRIOR_GAMES are the minutes line's values on the owner's card; they and MIN_PRIOR_MP are hand-set and
registered uncalibrated (scripts/redteam/constants_registry.json, module usage_line). Candidate only: nothing on the
board, in the brief or in the simulator reads these files. The Sunday step snapshots pool_season_usg.csv as
report/accuracy/lines_week<N>_usg.csv and the Monday accuracy card grades it beside the live line on points.
Switch rule (D-US-1, pre-committed 2026-12-21, the D-ML-1 / D-TS-1 rule): it replaces nothing until its MAE on points
beats the in-season line's in 3 of 4 consecutive graded weeks, and then only on the owner's word.

Writes data/season/pool_season_usg.csv (deck schema), projections_season_usg.csv (kit schema) and
data/season/usage_line_<date>.json. Red-first tests: test_usage_line.py.

    python3 scripts/usage_line.py --date 2026-12-21 [--through DATE] [--actuals DIR] [--out-dir DIR]
"""
import argparse
import csv
import datetime
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import box_pull  # noqa: E402
import form_board  # noqa: E402

SEASON = os.path.join(KIT, "data", "season")
ACTUALS = os.path.join(KIT, "data", "actuals")
POOL = os.path.join(SEASON, "pool_season.csv")
KIT_CSV = os.path.join(SEASON, "projections_season.csv")
PRIOR = os.path.join(KIT, "data", "reference", "usage_prior_2025-26.csv")

HALF_LIFE = 5.0       # games; the recency weight halves every HALF_LIFE games (owner card 2026-12-21, uncalibrated: D-US-1)
PRIOR_GAMES = 3.0     # games the 2025-26 usage is worth in the forecast (owner card 2026-12-21, uncalibrated: D-US-1)
MIN_PRIOR_MP = 250    # a 2025-26 usage on fewer minutes than this is not used (hand-set, uncalibrated: D-US-1)


def stats_prior():
    """The blend's own points prior, read live (season_lines.PRIOR_GAMES['PTS'])."""
    import season_lines as SL
    return float(SL.PRIOR_GAMES["PTS"])


def _den(x):
    return x["min"] * x["team_poss"] / (x["team_min"] / 5)


def _usable(x):
    return bool(x.get("team_poss")) and bool(x.get("team_min")) and bool(x.get("min"))


def recent_usage(log, half_life=HALF_LIFE):
    """(recency-weighted usage, n_eff) over a date-ordered game log, newest last; (None, 0.0) with no usable game."""
    num = den = n = 0.0
    games = [x for x in log if _usable(x)]
    for age, x in enumerate(reversed(games)):
        w = 0.5 ** (age / half_life)
        num += w * x["poss"]; den += w * _den(x); n += w
    return (100 * num / den, n) if den else (None, 0.0)


def ratio(prior, log, half_life=HALF_LIFE, prior_games=PRIOR_GAMES, stats_prior=None):
    """forecast usage / implicit usage for one player; 1.0 with no usable game, None with no prior."""
    if prior is None:
        return None
    games = [x for x in log if _usable(x)]
    if not games:
        return 1.0
    k = stats_prior if stats_prior is not None else globals()["stats_prior"]()
    recent, n_eff = recent_usage(games, half_life)
    season = 100 * sum(x["poss"] for x in games) / sum(_den(x) for x in games)
    forecast = (prior_games * prior + n_eff * recent) / (prior_games + n_eff)
    implicit = (k * prior + len(games) * season) / (k + len(games))
    return forecast / implicit if implicit else None


def usage_logs(actuals_dir=ACTUALS, through=None):
    """{pool name: date-ordered games with possessions and team totals} from regular-season box scores (form_board's rules)."""
    recs = []
    for path in sorted(glob.glob(os.path.join(actuals_dir, "*.json"))):
        with open(path, encoding="utf-8") as f:
            a = json.load(f)
        if through and (a.get("date") or "") > through:
            continue
        recs.append(a)
    return form_board.game_log(recs)


def read_prior(path=PRIOR):
    with open(path, encoding="utf-8", newline="") as f:
        return [dict(player=r["player"], mp=int(r["mp"]), usg_pct=float(r["usg_pct"])) for r in csv.DictReader(f)]


def prior_usage(names, prior_rows, aliases=None, min_mp=MIN_PRIOR_MP):
    """{line name: 2025-26 USG%} for the names that resolve to a prior row with min_mp minutes or more."""
    index = box_pull.name_index([r["player"] for r in prior_rows], aliases if aliases is not None else box_pull.load_aliases())
    by = {r["player"]: r for r in prior_rows}
    out = {}
    for n in names:
        hit = n if n in by else box_pull.match_name(n, index)
        r = by.get(hit) if hit else None
        if r and r["mp"] >= min_mp:
            out[n] = r["usg_pct"]
    return out


def resolve_logs(names, logs, aliases=None):
    """{line name: game log}: the box scores' spelling looked up through the box puller's alias index."""
    index = box_pull.name_index(list(logs), aliases if aliases is not None else box_pull.load_aliases())
    out = {}
    for n in names:
        hit = n if n in logs else box_pull.match_name(n, index)
        if hit is not None:
            out[n] = logs[hit]
    return out


def build(lines_csv, prior, logs, half_life=HALF_LIFE, prior_games=PRIOR_GAMES, stats_prior=None, name_col="player"):
    k = globals()["stats_prior"]() if stats_prior is None else stats_prior
    with open(lines_csv, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f); fields = rd.fieldnames; rows = list(rd)
    out, detail, unscaled = [], {}, []
    for r in rows:
        name = r[name_col]; log = logs.get(name, [])
        q = ratio(prior.get(name), log, half_life, prior_games, k)
        try:
            live = float(r["pts"])
        except (ValueError, TypeError, KeyError):
            live = None
        if q is None or live is None:
            unscaled.append(name); out.append(dict(r)); continue
        new = dict(r); new["pts"] = f"{live * q:.1f}"
        recent, n_eff = recent_usage(log, half_life)
        detail[name] = dict(live=live, candidate=round(live * q, 2), ratio=round(q, 4), prior_usg=prior[name],
                            recent_usg=None if recent is None else round(recent, 1), n_eff=round(n_eff, 2),
                            season_usg=form_board.usage(log) if log else None, games=len([x for x in log if _usable(x)]))
        out.append(new)
    return dict(rows=out, fields=fields, detail=detail, unscaled=sorted(unscaled),
                method=dict(half_life=half_life, prior_games=prior_games, stats_prior=k, min_prior_mp=MIN_PRIOR_MP,
                            rule="pts = live pts x forecast usage / implicit usage; every other column is the live line's"))


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n"); w.writeheader(); w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--actuals", default=ACTUALS); ap.add_argument("--out-dir", default=SEASON)
    ap.add_argument("--pool", default=POOL); ap.add_argument("--kit", default=KIT_CSV); ap.add_argument("--prior", default=PRIOR)
    ap.add_argument("--through", default=None, help="use box records dated on or before this (default: all on disk)")
    a = ap.parse_args()
    try:
        logs = usage_logs(a.actuals, a.through)
        names = set()
        for path, col in ((a.pool, "player"), (a.kit, "name")):
            with open(path, encoding="utf-8", newline="") as f:
                names |= {r[col] for r in csv.DictReader(f)}
        names = sorted(names)
        prior = prior_usage(names, read_prior(a.prior)); by_line = resolve_logs(names, logs)
        rec = build(a.pool, prior, by_line)
        kit = build(a.kit, prior, by_line, name_col="name")
    except (OSError, ValueError, KeyError) as e:
        print(f"USAGE LINE: FAIL — {e}"); return 1
    os.makedirs(a.out_dir, exist_ok=True)
    write_csv(os.path.join(a.out_dir, "pool_season_usg.csv"), rec["rows"], rec["fields"])
    write_csv(os.path.join(a.out_dir, "projections_season_usg.csv"), kit["rows"], kit["fields"])
    moved = sorted(rec["detail"].items(), key=lambda x: -abs(x[1]["candidate"] - x[1]["live"]))
    out = dict(date=a.date, through=a.through, players=len(rec["rows"]), scaled=len(rec["detail"]), unscaled=rec["unscaled"],
               method=rec["method"], detail=rec["detail"],
               biggest_moves=[dict(player=n, live=d["live"], candidate=d["candidate"], recent_usg=d["recent_usg"],
                                   prior_usg=d["prior_usg"]) for n, d in moved[:20]],
               inputs=dict(pool=os.path.relpath(a.pool, KIT), kit=os.path.relpath(a.kit, KIT), prior=os.path.relpath(a.prior, KIT)))
    with open(os.path.join(a.out_dir, f"usage_line_{a.date}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False); f.write("\n")
    up = sum(1 for _, d in moved if d["candidate"] - d["live"] >= 0.5); down = sum(1 for _, d in moved if d["candidate"] - d["live"] <= -0.5)
    print(f"USAGE LINE: PASS — {a.date}: {out['players']} players, {out['scaled']} scaled, {len(rec['unscaled'])} unscaled (no 2025-26 "
          f"usage on {MIN_PRIOR_MP}+ minutes); candidate points above the live line by 0.5+ for {up}, below for {down}; "
          f"candidate only, wrote pool_season_usg.csv, projections_season_usg.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
