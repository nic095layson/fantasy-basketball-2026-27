#!/usr/bin/env python3
"""The measurements behind the changes of 2026-12-28 (owner "1", merged Monday 2027-01-04). Reads saved records only.

    python3 evidence.py STEP --records DIR --out FILE [--repo GIT] [--old KIT DECK] [--new KIT DECK] [--jobs N]

--records  a checkout of season/daily (its data/ and report/); --repo a clone holding origin/season/daily's history;
--old / --new  the two kit checkouts compared, each with its deck checkout.

  active     share of his club's games a player on an active fantasy slot plays, by the simulator's tier, weeks 1-9 (the new
             tiers), with a 95% interval by resampling players; the same share over the whole frozen pool beside it. The box
             pull spells some players another way than the rosters: the count here reads every raw box line by every spelling of
             the alias table and must equal the kit's own (another join); joined as written it is kept beside, because it was the first
             version of this measurement (0.846 / 0.767) and is what the settings of 2026-12-28 rest on (0.745 / 0.597)
  rate       share of his club's games a listed player plays from ESPN's return date on, by that morning's letter: every
             morning file 2026-10-21 to 2026-12-27, every later game of the same fantasy week; 95% by resampling players
  score      Monday's projection-error score of weeks 1-9 as first graded and recounted with every player's games (D-SP-1): players
             graded, typical miss, the whole pool's availability, what the two open switch rules read. The recount is the kit's own
             (accuracy_week.recount); a second count here goes from the raw box lines by ESPN's athlete number, each line's player found
             by club and the first letters of his name instead of the alias table, and must give the same figures
  boxes      saved box-score games against the schedule file, every saved regular-season day
  dated      share of ESPN's rows carrying a return date, every saved feed
  level      what the 12 teams produced in weeks 1-9 over what the model gave their Sunday rosters, old settings against new
  ahead      do the one-week shares hold for the rest of the season? Players on an active slot on a Sunday, followed 0 to 8 weeks
             on whatever happens to them; what their team produced that many weeks later over the model of that Sunday's roster;
             and whether teams with more injury-risk output side with the old or the new injury-risk ratio
  sunday     the next-week forecast of all six matchups, weeks 3-9, old code against new: category Brier
  morning    the owner's week card on every saved morning, old code against new: category Brier, best pickup
  afternoon  the owner's 3 PM card on every saved afternoon with that day's tip times: moves named for a started game
"""
import argparse
import collections
import csv
import datetime
import glob
import json
import math
import os
import random
import re
import statistics as st
import subprocess
import sys
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = {"CHO": "CHA", "BRK": "BKN", "PHO": "PHX"}
CATS = ["FG%", "FT%", "3PTM", "PTS", "REB", "AST", "ST", "BLK", "TO"]
LAST = "2026-12-27"


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def by_player(rows, draws=2000, seed=1):
    """rows (player, played, games) -> share, its 95% interval by resampling players, games, players."""
    p = collections.defaultdict(lambda: [0, 0])
    for n, y, g in rows:
        p[n][0] += y; p[n][1] += g
    v = list(p.values()); rnd = random.Random(seed)
    if len(v) < 5:   # an interval by resampling so few players says nothing
        g = sum(x for _, x in v)
        return dict(share=round(sum(x for x, _ in v) / g, 4) if g else None, lo=None, hi=None, games=g, players=len(v))
    bs = sorted((lambda s: sum(x for x, _ in s) / sum(g for _, g in s))([rnd.choice(v) for _ in v]) for _ in range(draws))
    return dict(share=round(sum(x for x, _ in v) / sum(g for _, g in v), 4), lo=round(bs[int(.025 * draws)], 3), hi=round(bs[int(.975 * draws)], 3),
                games=sum(g for _, g in v), players=len(v))


def use(kit, deck):
    os.environ["DECK_REPO"] = deck
    sys.path[:0] = [os.path.join(kit, "scripts"), os.path.join(deck, "arena"), os.path.join(deck, "scripts")]


# ------------------------------------------------------------------------------------------------ measured shares
def spellings(BP):
    """name -> the suffix-free keys he may be filed under: his own and those of every spelling the alias table groups with him."""
    groups = [{BP.name_key(x) for x in (canon, *vs)} for canon, vs in BP.load_aliases().items()]
    return lambda n: {BP.name_key(n)}.union(*(g for g in groups if BP.name_key(n) in g))


def active(a):
    use(*a.new)
    import accuracy_week as AW, arena, box_pull as BP
    R = a.records; fl = AW._lines(AW.FROZEN); rows = collections.defaultdict(list); pool = collections.defaultdict(list); wk = {}
    skipped = []; keys = spellings(BP); raw, raw_pool, missed, none = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(lambda: [0, 0]), collections.defaultdict(lambda: [0, 0])
    for w in range(1, 10):
        g, tg, box = AW.week_games(w, f"{R}/data/actuals")
        by_key = collections.Counter(BP.name_key(r["name"]) for d in box for r in load(f"{R}/data/actuals/{d}.json")["players"] if not r.get("dnp"))   # every box line, pool name or not
        lines = {r["player"]: r for r in csv.DictReader(open(f"{R}/report/accuracy/lines_week{w}.csv", encoding="utf-8"))}
        c = collections.defaultdict(lambda: [0, 0]); count = lambda n: sum(by_key[k] for k in keys(n))
        for t in load(f"{R}/report/accuracy/state_week{w}.json")["teams"]:
            for p in t["players"]:
                r = lines.get(p["player"]) or fl.get(p["player"]); n = tg.get(p.get("pool_team") or (r or {}).get("team"), 0)
                if not r and not str(p["slot"]).startswith("IL"):
                    skipped.append((w, p["player"]))
                if r and n and not str(p["slot"]).startswith("IL"):
                    k = arena.weekly_tier(r); y, y0 = count(p["player"]), len(g.get(p["player"], [])); rows[k].append((p["player"], y, n)); c[k][0] += y; c[k][1] += n
                    raw[k].append((p["player"], y0, n)); none[p["player"]][0] += y; none[p["player"]][1] += n
                    if y != y0:
                        missed[p["player"]][0] += y - y0; missed[p["player"]][1] += n
        for n, r in fl.items():
            if tg.get(r["team"]):
                pool[arena.weekly_tier(r)].append((n, count(n), tg[r["team"]])); raw_pool[arena.weekly_tier(r)].append((n, len(g.get(n, [])), tg[r["team"]]))
        prod = AW.active_availability(w, g, tg, arena, f"{R}/report/accuracy", fl)
        assert {k: (v["played"], v["team_games"]) for k, v in prod.items()} == {k: tuple(v) for k, v in c.items()}, f"week {w}: the kit's own count differs"
        wk[w] = {k: dict(played=v[0], games=v[1]) for k, v in sorted(c.items())}
    return dict(what="share of his club's games played, players on active fantasy slots in the Sunday snapshot, weeks 1-9 of 2026-27; the kit's accuracy_week.active_availability, which joins the names another way, gives the same counts",
                active={k: by_player(v, 20000) for k, v in sorted(rows.items())}, whole_pool={k: by_player(v, 20000) for k, v in sorted(pool.items())}, by_week=wk,
                joined_as_written=dict(what="the same shares when a box line counts only under the roster's exact spelling: the fault found 2026-12-29",
                                       active={k: by_player(v, 2000)["share"] for k, v in sorted(raw.items())}, whole_pool={k: by_player(v, 2000)["share"] for k, v in sorted(raw_pool.items())},
                                       players_missed={n: dict(games=v[0], club_games=v[1]) for n, v in sorted(missed.items())}),
                all_groups=dict(played=sum(v[0] for v in none.values()), games=sum(v[1] for v in none.values()), active_players_left_out=skipped),
                active_players_who_played_none={n: v[1] for n, v in sorted(none.items()) if not v[0]},
                engine={k: arena.WEEKLY_TIERS[k] for k in ("healthy", "risk", "mild")})


def rate(a):
    use(*a.new)
    import box_pull as BP, co_gm as CG, status_feed as SF
    R = a.records; tier = {k: v[1] for k, v in SF.TIERS.items()}; sched = collections.defaultdict(set); played = collections.defaultdict(set)
    for r in csv.DictReader(open(f"{R}/report/schedule/games-2026-27.csv")):
        for t in (r["visitor"], r["home"]):
            sched[FIX.get(t, t)].add(r["date"])
    for f in glob.glob(f"{R}/data/actuals/2026-*.json"):
        d = load(f); reg = {g["espn_id"] for g in d["games"] if g["season_type"] == 2}
        for p in d["players"]:
            if p["game"] in reg and p.get("min") and not p.get("dnp"):
                played[BP.name_key(p["name"])].add(d["date"])
    rows, before = [], []
    for f in sorted(glob.glob(f"{R}/data/status/status_2026-??-??.json")):
        day = os.path.basename(f)[7:-5]; e = f.replace("status_2026", "espn_injuries_2026")
        if not "2026-10-21" <= day <= LAST or not os.path.exists(e):
            continue
        ret = {BP.name_key(r["player"]): (r["return_date"][:10], FIX.get(r["team"], r["team"])) for r in load(e)["rows"] if r.get("return_date")}
        _, _, we = CG.week_of(day); listed = [(r["player"], r["availability"], "rostered") for r in load(f)["rows"]]
        y = f"{R}/data/source/flaim/pull_{day}.json"
        if os.path.exists(y):
            listed += [(x["name"], tier[x["status"]], "free agent") for x in ((load(y).get("free_agents") or {}).get("freeAgents") or []) if x.get("status") and x["status"] in tier]
        seen = set()
        for n, av, who in listed:
            k = BP.name_key(n)
            if k in seen or k not in ret or av is None:
                continue
            seen.add(k); back, club = ret[k]
            for g in sorted(sched[club]):
                if day < g <= min(we, LAST):
                    (rows if back <= g else before).append((av, who, k, int(g in played[k])))
    name = {0.0: "Out", 0.25: "Doubtful", 0.5: "Questionable", 0.75: "Probable"}
    cut = lambda R_, f_: by_player([(k, y, 1) for av, who, k, y in R_ if f_(av, who)], 1000)
    groups = {"all": lambda av, w: True, "Out or Doubtful": lambda av, w: av <= .25, **{name[x]: (lambda av, w, x=x: av == x) for x in name}}
    return dict(what="share of his club's games played on or after ESPN's return date, by that morning's letter; every morning file 2026-10-21 to 2026-12-27, every later game of the same fantasy week",
                after={g: cut(rows, f) for g, f in groups.items()},
                after_rostered={g: cut(rows, lambda av, w, f=f: f(av, w) and w == "rostered") for g, f in groups.items()},
                after_free_agents={g: cut(rows, lambda av, w, f=f: f(av, w) and w == "free agent") for g, f in groups.items()},
                before={g: cut(before, f) for g, f in groups.items()}, card={"Out or Doubtful": CG.return_share(0.0), "Questionable": CG.return_share(.5), "Probable": CG.return_share(.75)})


SUFFIX = {"jr", "sr", "ii", "iii", "iv", "v"}


def short_name(n):
    """The first three letters of the first name and the last name without its suffix: "Cam Johnson" and "Cameron Johnson" agree."""
    t = [w for w in re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", n.replace("-", " ")).encode("ascii", "ignore").decode().lower()).split() if w not in SUFFIX]
    return (t[0][:3], " ".join(t[1:])) if t else ("", "")


def score(a):
    use(*a.new)
    import accuracy_week as AW, arena, box_pull as BP, fit_constants as FC
    R = a.records; act = f"{R}/data/actuals"; snap = f"{R}/report/accuracy"; rec = load(f"{R}/report/accuracy.json"); fl = AW._lines(AW.FROZEN)
    kit = AW.recount(10, rec, lambda w: AW.week_games(w, act), arena, fl, snap)
    who = collections.defaultdict(lambda: collections.defaultdict(set)); box = collections.defaultdict(list)      # short name -> athlete -> clubs; day -> lines
    for f in sorted(glob.glob(f"{act}/20??-??-??.json")):
        d = load(f)
        if d.get("games") and all(g.get("season_type") == 2 for g in d["games"]):
            box[d["date"]] = d["players"]
            for r in d["players"]:
                who[short_name(r["name"])][r["espn_id"]].add(r["team"])

    def athlete(name, club):
        ids = who.get(short_name(name), {})
        hit = [i for i, t in ids.items() if club in t] if len(ids) > 1 else list(ids)
        return hit[0] if len(hit) == 1 else None
    files = dict(in_season="", candidate_minutes="_mt", candidate_threes="_3s", candidate_usage="_usg"); weeks = {}; off = []; rules = dict(threes={}, minutes={})
    miss = lambda g, c: round(g["cats"][c]["mae"], 3) if g and g.get("cats") else None
    for w in range(1, 10):
        old, new = rec["weeks"][str(w)], kit[str(w)]; mine = collections.defaultdict(list); club_games = collections.defaultdict(set)
        for day in new["days"]:
            for r in box[day]:
                club_games[r["team"]].add(r["game"])
                if not r.get("dnp"):
                    mine[r["espn_id"]].append(r)
        out = dict(players_first=old["lines"]["preseason"]["players"], players_recounted=new["lines"]["preseason"]["players"], typical_miss_points={})
        for key, grade in new["lines"].items():
            if not (grade or {}).get("cats"):
                continue
            lines = fl if key == "preseason" else AW._lines(f"{snap}/lines_week{w}{files[key]}.csv")
            g = {n: mine[i] for n, l in lines.items() for i in [athlete(n, l["team"])] if i and len(mine[i]) >= 2}
            if len(g) != grade["players"]:
                off.append((w, key, "players", len(g), grade["players"]))
            for c in AW.CATS:
                m = sum(abs(float(lines[n][c]) - sum(r[c] for r in v) / len(v)) for n, v in g.items()) / len(g)
                if abs(m - grade["cats"][c]["mae"]) > 1e-9:
                    off.append((w, key, c, m, grade["cats"][c]["mae"]))
            out["typical_miss_points"][key] = [miss(old["lines"][key], "pts"), miss(grade, "pts")]
        t = collections.defaultdict(lambda: [0, 0])
        for n, l in fl.items():
            if club_games.get(l["team"]):
                i = athlete(n, l["team"]); k = arena.weekly_tier(l); t[k][0] += len(mine[i]) if i else 0; t[k][1] += len(club_games[l["team"]])
        if {k: tuple(v) for k, v in t.items()} != {k: (v["played"], v["team_games"]) for k, v in new["availability"].items()}:
            off.append((w, "whole pool", dict(t), {k: (v["played"], v["team_games"]) for k, v in new["availability"].items()}))
        was = collections.defaultdict(lambda: [0, 0])
        for k, v in old["availability"].items():
            x = was[v.get("tier") or FC.VALUE_TIER.get(k, "out or recovery")]; x[0] += v["played"]; x[1] += v["team_games"]
        out["whole_pool_share"] = {k: [round(was[k][0] / was[k][1], 3), round(new["availability"][k]["share"], 3)] for k in ("healthy", "risk")}
        gone = sorted(set(old["days"]) - set(new["days"]))
        if gone:
            out["days_no_longer_counted"] = gone
        weeks[w] = out
        for rule, key, cats in (("minutes", "candidate_minutes", ("pts", "reb", "ast")), ("threes", "candidate_threes", ("tpm",))):
            r = [all(x["lines"][key]["cats"][c]["mae"] < x["lines"]["in_season"]["cats"][c]["mae"] for c in cats) for x in (old, new) if (x["lines"].get(key) or {}).get("cats")]
            if r:
                rules[rule][w] = dict(first=r[0], recounted=r[-1])
    assert not off, f"the second count differs: {off[:6]}"
    spelled = collections.Counter(); index = BP.name_index(sorted(fl), BP.load_aliases())
    for w in range(1, 10):
        g = AW.week_games(w, act)[0]
        for n in {n for p, v in g.items() if len(v) >= 2 for n in [BP.match_name(v[0]["name"], index)] if n in fl and n not in g}:
            spelled[n] += 1
    live, mt = (AW._lines(f"{snap}/lines_week10{x}.csv") for x in ("", "_mt"))
    graded = [str(w) for w in range(1, 10)]; tv = FC.tier_values()
    pools = {k: FC.board_comparison(FC.availability_pool([x[w]["availability"] for w in graded], live=tv), FC.board_instruments()) for k, x in (("first", rec["weeks"]), ("recounted", kit))}
    return dict(what="Monday's projection-error score, weeks 1-9 of 2026-27: as first graded and recounted with every player's games; the second count by ESPN's athlete number gives the same players, "
                     "typical misses in all seven counting categories and whole-pool games, every week and line", weeks=weeks,
                left_out_weeks=dict(sorted(spelled.items(), key=lambda x: (-x[1], x[0]))), left_out_a_week=round(sum(spelled.values()) / 9, 1),
                candidate_beat_the_live_line=rules,
                boards={k: {t: {q: (round(v, 3) if isinstance(v, float) else v) for q, v in x[t].items() if q in ("measured", "se", "deck", "kit")} for t in ("risk", "mild")} for k, x in pools.items()},
                minutes_candidate_left_unscaled=dict(what="players whose minutes candidate in the week-10 snapshot is not the live line, though the live line has carried that candidate since 2026-11-16: "
                                                          "minutes_line.build looks box minutes up under the line's own spelling only", players=sorted(n for n in live if n in mt and live[n]["pts"] != mt[n]["pts"])))


def boxes(a):
    use(*a.new)
    import box_pull as BP
    text = open(f"{a.records}/report/schedule/games-2026-27.csv", encoding="utf-8").read(); out = []
    for f in sorted(glob.glob(f"{a.records}/data/actuals/20??-??-??.json")):
        d = load(f); ev = [dict(id=g["espn_id"], away=(g.get("context") or {}).get("away"), home=(g.get("context") or {}).get("home"), status="STATUS_FINAL", season_type=g["season_type"]) for g in d["games"]]
        c = BP.schedule_check(d["date"], ev, {e["id"] for e in ev}, text)
        if c["scheduled"]:
            out.append(dict(date=d["date"], scheduled=c["scheduled"], saved=c["saved"], missing=c["missing"], unlisted=c["unlisted"]))
    return dict(what="saved box-score games against report/schedule/games-2026-27.csv, box_pull.schedule_check", days=len(out), scheduled=sum(x["scheduled"] for x in out),
                saved=sum(x["saved"] for x in out), days_with_a_difference=[x for x in out if x["missing"] or x["unlisted"]], first=out[0]["date"], last=out[-1]["date"])


def dated(a):
    out = []
    for f in sorted(glob.glob(f"{a.records}/data/status/espn_injuries_*.json")):
        r = load(f)["rows"]; n = sum(1 for x in r if x.get("return_date")); out.append((os.path.basename(f)[14:-5], n, len(r)))
    first = next(d for d, n, m in out if n); on = [x for x in out if x[0] >= first]
    return dict(what="ESPN injury feeds: rows carrying a return date", feeds=len(on), first=on[0][0], last=on[-1][0], smallest_share=round(min(n / m for _, n, m in on), 4),
                smallest_feed=min(m for _, _, m in on), feeds_before_the_field=len(out) - len(on))


# ------------------------------------------------------------------------------------------------ replays, old code against new
def tree(records, kit):
    """A kit that reads the records' data and report with this checkout's scripts."""
    d = tempfile.mkdtemp()
    for n, src in (("data", f"{records}/data"), ("report", f"{records}/report"), ("scripts", f"{kit}/scripts")):
        os.symlink(os.path.abspath(src), os.path.join(d, n))
    return d


def call(cwd, deck, code, *args, pool):
    p = subprocess.run([sys.executable, "-W", "ignore", "-c", code, *args], cwd=cwd, capture_output=True, text=True,
                       env=dict(os.environ, DECK_REPO=os.path.abspath(deck), SEASON_POOL=pool, OMP_NUM_THREADS="1"))
    m = [x for x in p.stdout.splitlines() if x.startswith("@@")]
    if not m:
        raise SystemExit(f"{args}: {(p.stderr.strip().splitlines() or p.stdout.strip().splitlines() or ['no output'])[-1][:300]}")
    return json.loads(m[0][2:])


def week_lines(records, w):
    return {t["seat"]: (t["line"], t["opponent"], n) for n, t in load(f"{records}/data/weeks/week_{w}.json")["teams"].items()}


def won(x, y, c):
    return .5 if x[c] == y[c] else float((x[c] < y[c]) if c == "TO" else (x[c] > y[c]))


LEVEL = '''
import sys, json, os; sys.path.insert(0, "scripts"); import fit_constants as FC
r = FC.run(9, out_dir=os.path.join(sys.argv[1], "fits"))
print("@@" + json.dumps(dict(actual_over_model=r["level"]["overall"], by_cat=r["level"]["by_cat"], team_weeks=r["level"]["n"], shock_level_relative=r["team_week_shock"]["level_relative"])))
'''


def level(a):
    """The Monday fit's own level through week 9 (fit_constants.level), on each pair of kit and deck."""
    r = {k: call(tree(a.records, v[0]), v[1], LEVEL, tempfile.mkdtemp(), pool=f"{os.path.abspath(a.records)}/data/season/pool_season.csv") for k, v in (("old", a.old), ("new", a.new))}
    return dict(what="team totals over the model's expectation for the Sunday roster, mean of 7 counting categories, weeks 1-9; 1.00 means the model gives teams what they produce", **r)


def ahead(a):
    use(*a.new); os.environ["SEASON_POOL"] = f"{os.path.abspath(a.records)}/data/season/pool_season.csv"
    import accuracy_week as AW, fit_constants as FC, arena
    R, WK = a.records, range(1, 10); fl = AW._lines(AW.FROZEN)
    snap = {w: {p["player"]: p for t in load(f"{R}/report/accuracy/state_week{w}.json")["teams"] for p in t["players"]} for w in WK}; rows = collections.defaultdict(list)
    G = {w: (AW.games_by_roster_name({n for s in snap.values() for n in s}, g), tg) for w in WK for g, tg, _ in [AW.week_games(w, f"{R}/data/actuals")]}
    for w0 in WK:
        lines = {r["player"]: r for r in csv.DictReader(open(f"{R}/report/accuracy/lines_week{w0}.csv", encoding="utf-8"))}
        for n, p in snap[w0].items():
            r = lines.get(n) or fl.get(n)
            for h in range(10 - w0) if r and not str(p["slot"]).startswith("IL") else ():
                g, tg = G[w0 + h]; m = tg.get((snap[w0 + h].get(n) or p).get("pool_team") or r["team"], 0)
                if m:
                    rows[arena.weekly_tier(r), h].append((n, g[n], m))
    share = {k: [by_player(rows[k, h], 2000) for h in range(9) if rows[k, h]] for k in ("healthy", "risk", "mild")}
    pooled = {k: round(sum(y for (t, _), v in rows.items() if t == k for _, y, _ in v) / sum(g for (t, _), v in rows.items() if t == k for _, _, g in v), 4) for k in share}
    C, sets = FC.COUNTING, {"old": (.75, .59, .64), "new": (.89, .78, .64), "new level, old ratio": (.89, .70, .76)}; mod = {}
    L = {w: x["scale"] or 1 for w, x in FC.long_week_scales(list(WK), {w: FC.week_days(w) for w in WK}, {w: FC.team_games(w, f"{R}/data/actuals") for w in WK}).items()}
    for k, v in sets.items():
        arena.WEEKLY_TIERS.update(zip(("healthy", "risk", "mild"), v)); mod[k] = {w: {x["_team"]: x for x in FC.team_week_rows(w, f"{R}/data/weeks", f"{R}/report/accuracy")[0]} for w in WK}
    act = lambda w, t, c: mod["new"][w][t][c]["actual"] / L.get(w, 1)
    pairs = lambda h: [(w0, w0 + h, t) for w0 in WK if w0 + h <= 9 for t in mod["new"][w0] if t in mod["new"][w0 + h]]
    level = {k: [round(st.mean(st.mean(act(w, t, c) / mod[k][w0][t][c]["mu"] for c in C) for w0, w, t in pairs(h)), 3) for h in range(9)] for k in sets}

    def side(H):   # y = log(output / new model), x = log(old-ratio model / new model), both within the week: 0 backs the new ratio, 1 the old
        P = []
        for h in H:
            for w0 in WK:
                T = [t for a0, _, t in pairs(h) if a0 == w0]
                if T:
                    x, y = ([st.mean(math.log(f(t, c) / mod["new"][w0][t][c]["mu"]) for c in C) for t in T] for f in (lambda t, c: mod["new level, old ratio"][w0][t][c]["mu"], lambda t, c: act(w0 + h, t, c)))
                    P += [(t, i - st.mean(x), j - st.mean(y)) for t, i, j in zip(T, x, y)]
        b = lambda Q: sum(x * y for _, x, y in Q) / sum(x * x for _, x, _ in Q)
        ts = sorted({t for t, _, _ in P}); by = {t: [p for p in P if p[0] == t] for t in ts}; rnd = random.Random(1)
        bs = sorted(b([p for t in [rnd.choice(ts) for _ in ts] for p in by[t]]) for _ in range(2000))
        return dict(slope=round(b(P), 2), lo=round(bs[50], 2), hi=round(bs[1949], 2), team_weeks=len(P))
    return dict(what="players on an active slot on the Sunday before weeks 1-9 and their teams, h weeks on (list position h = 0 is the next week)", share_of_club_games=share, all_weeks_pooled=pooled,
                at_the_new_healthy={k: round(.89 * pooled[k] / pooled["healthy"], 2) for k in ("risk", "mild")},
                team_output_over_model=level, which_injury_risk_ratio=dict(note="0 backs the new ratio (0.78/0.89), 1 the old (0.59/0.75); 95% by resampling the 12 teams", next_week=side([0]), all_weeks=side(range(9))))


SUNDAY = '''
import sys, json; sys.path.insert(0, "scripts"); import weekly_preview as WP
wk, state = int(sys.argv[1]), sys.argv[2]; WP.CG.STATE = state
out, skipped, as_of = WP.preview_league(wk, int(sys.argv[3]), real_games=True)
s = json.load(open(state)); seats = {t["seat"] for t in s["teams"]}
try: outs = WP.week_outs(s, seats, wk, WP.CG.load_pool()[0])[0]
except Exception: outs = {}
print("@@" + json.dumps(dict(pairs=[dict(a=o["a"], b=o["b"], cat_p=o["cat_p"]) for o in out], skipped=skipped, out=outs)))
'''


def sunday(a):
    """Weeks 3-9: from week 3 every Sunday has a saved ESPN file with dates. Each week's own Sunday rosters and lines."""
    V = {"old": a.old, "new": a.new, "new code on the old tiers": (a.new[0], a.old[1])}; T = {k: tree(a.records, v[0]) for k, v in V.items()}; R = os.path.abspath(a.records)
    job = lambda k, w: call(T[k], V[k][1], SUNDAY, str(w), f"{R}/report/accuracy/state_week{w}.json", str(a.n), pool=f"{R}/report/accuracy/lines_week{w}.csv")
    with ThreadPoolExecutor(a.jobs) as ex:
        F = {(k, w): ex.submit(job, k, w) for k in V for w in range(3, 10)}; r = {k: f.result() for k, f in F.items()}
    out = {}
    for k in V:
        wk = {}
        for w in range(3, 10):
            act = week_lines(R, w); wk[w] = [(p["cat_p"][c] - won(act[p["a"]][0], act[p["b"]][0], c)) ** 2 for p in r[k, w]["pairs"] for c in CATS]
        out[k] = wk
    res = dict(what=f"next-week forecast, real games, {a.n:,} draws x 2 seeds a matchup; Brier per category against data/weeks", weeks=list(range(3, 10)),
               matchups=sum(len(r["old", w]["pairs"]) for w in range(3, 10)), players_out={w: r["new", w]["out"] for w in range(3, 10)}, brier={}, against_old={})
    for k in V:
        res["brier"][k] = dict(mean=round(st.mean(st.mean(v) for v in out[k].values()), 4), by_week={w: round(st.mean(v), 4) for w, v in out[k].items()})
        d = [st.mean(out[k][w]) - st.mean(out["old"][w]) for w in out[k]]
        res["against_old"][k] = dict(mean=round(st.mean(d), 4), se_by_week=round(st.stdev(d) / math.sqrt(len(d)), 4), better_weeks=sum(x < 0 for x in d), of=len(d))
    return res


MORNING = '''
import sys, json; sys.path.insert(0, "scripts"); import week_matchup as WM
day, d = sys.argv[1:3]; out = sys.argv[3]
sys.argv = ["week_matchup.py", "--date", day, "--out-dir", out, "--state", d + "/state.json", "--yahoo-pull", d + "/pull.json"]
WM.main(); j = json.load(open(out + "/week_matchup_" + day + ".json"))
print("@@" + json.dumps(dict(week=j["week"], exp=j["exp_cats"], p5=j["p_5plus"], cats={x["cat"]: x.get("p_win", x.get("p")) for x in j["cats"]}, best=(j.get("best_pickup") or {}).get("add"))))
'''


def show(repo, rev, path, dst):
    p = subprocess.run(["git", "-C", repo, "show", f"{rev}:{path}"], capture_output=True)
    if p.returncode == 0:
        with open(dst, "wb") as f:
            f.write(p.stdout)
    return p.returncode == 0


def commits(repo, pattern):
    log = subprocess.run(["git", "-C", repo, "log", "origin/season/daily", "--no-merges", "--format=%H|%cI|%s"], capture_output=True, text=True).stdout.splitlines()
    out = {}
    for h, t, s in (x.split("|", 2) for x in log):
        m = re.match(pattern + r" (\d{4}-\d\d-\d\d)", s)
        if m and (m[1] not in out or t > out[m[1]][0]):
            out[m[1]] = (t, h)
    return {d: h for d, (t, h) in out.items()}


def days(first):
    d = datetime.date.fromisoformat(first)
    while d.isoformat() <= LAST:
        yield d.isoformat(); d += datetime.timedelta(days=1)


def morning(a):
    """Every morning from 2026-10-27 (the first with ESPN return dates the next day) on that morning's committed inputs."""
    C = commits(a.repo, "Morning run"); T = {k: tree(a.records, v[0]) for k, v in (("old", a.old), ("new", a.new))}; D = dict(old=a.old[1], new=a.new[1])

    def job(day):
        if day not in C:
            return day, None
        d = tempfile.mkdtemp()
        if not (show(a.repo, C[day], "data/league_state.json", d + "/state.json") and show(a.repo, C[day], "data/season/pool_season.csv", d + "/pool.csv")):
            return day, None
        show(a.repo, C[day], f"data/source/flaim/pull_{day}.json", d + "/pull.json")
        return day, {k: call(T[k], D[k], MORNING, day, d, f"{d}/{k}", pool=d + "/pool.csv") for k in T}
    with ThreadPoolExecutor(a.jobs) as ex:
        R = dict(ex.map(job, days("2026-10-27")))
    ok = [d for d in sorted(R) if R[d]]; by = {k: collections.defaultdict(list) for k in T}; five = {k: [] for k in T}; W = {}
    for d in ok:
        w = R[d]["old"]["week"]
        if w not in W:
            act = week_lines(a.records, w); me = act[10]; W[w] = (me[0], next(x[0] for x in act.values() if x[2] == me[1]))
        real = {c: won(*W[w], c) for c in CATS}
        for k in T:
            by[k][w].append(st.mean((R[d][k]["cats"][c] - real[c]) ** 2 for c in CATS)); five[k].append((R[d][k]["p5"] - (sum(real.values()) >= 5)) ** 2)
    diff = [st.mean(by["new"][w]) - st.mean(by["old"][w]) for w in sorted(by["old"])]
    return dict(what="the owner's week card on each saved morning, same inputs, old code against new; scored against how the week ended", mornings=len(ok), not_replayed=[d for d in R if not R[d]],
                brier_per_category={k: round(st.mean(x for v in by[k].values() for x in v), 4) for k in T}, brier_5plus={k: round(st.mean(v), 4) for k, v in five.items()},
                by_week_new_minus_old=dict(mean=round(st.mean(diff), 4), se=round(st.stdev(diff) / math.sqrt(len(diff)), 4), better_weeks=sum(x < 0 for x in diff), of=len(diff)),
                best_pickup_differs=[(d, R[d]["old"]["best"], R[d]["new"]["best"]) for d in ok if R[d]["old"]["best"] != R[d]["new"]["best"]],
                expected_categories={d: [round(R[d][k]["exp"], 2) for k in ("old", "new")] for d in ok})


AFTERNOON = '''
import sys, json, os; sys.path.insert(0, "scripts"); import week_matchup as WM, co_gm as CG
day, d, act, now = sys.argv[1:5]
paths = dict(state=d + "/state.json", schedule=CG.SCHEDULE, games=CG.GAMES, actuals=act, status=d, yahoo_pull=d + "/pull.json", status_file=os.path.join(d, "status_%s_pm.json" % day), league_tx=None, news_dir=None, pairs=None)
keep = lambda r: dict(tw=(r["pickups"]["this_week"] or {}).get("rows") or [], top=r["pickups"]["top"], lt=r["lineup_today"], fc=[r["cats"], r["p_5plus"], r["games"]], tips=r.get("tips"))
print("@@" + json.dumps(dict(without=keep(WM.build(day, dict(paths), now=now)), with_tips=keep(WM.build(day, dict(paths, tips=d + "/tips.json"), now=now)))))
'''


def afternoon(a):
    """Every afternoon run from 2026-11-06 on its committed inputs, read at 23:04 UTC, with that day's real tip times."""
    C = commits(a.repo, r"Afternoon (?:check|report)"); T = tree(a.records, a.new[0]); act = os.path.abspath(f"{a.records}/data/actuals")

    def job(day):
        if day not in C:
            return day, None
        d = tempfile.mkdtemp(); now = day + "T23:04Z"
        need = [show(a.repo, C[day], p, f"{d}/{n}") for p, n in (("data/league_state.json", "state.json"), ("data/season/pool_season.csv", "pool.csv"), (f"data/status/status_{day}_pm.json", f"status_{day}_pm.json"))]
        for p, n in ((f"data/source/flaim/pull_{day}_pm.json", "pull.json"), (f"data/status/espn_injuries_{day}_pm.json", f"espn_injuries_{day}_pm.json")):
            show(a.repo, C[day], p, f"{d}/{n}")
        if not all(need):
            return day, None
        g = [(x["context"]["tip_utc"], x["context"]["away"], x["context"]["home"]) for x in load(f"{act}/{day}.json")["games"] if x["season_type"] == 2]
        with open(f"{d}/tips.json", "w") as f:
            json.dump(dict(date=day, fetched=day + "T23:03:50Z", games=[dict(away=x, home=h, tip_utc=t, state="pre" if t[:16] > now[:16] else "in", status="") for t, x, h in g]), f)
        return day, call(T, a.new[1], AFTERNOON, day, d, act, now, pool=d + "/pool.csv")
    with ThreadPoolExecutor(a.jobs) as ex:
        R = dict(ex.map(job, days("2026-11-06")))
    ok = [d for d in sorted(R) if R[d]]; res = dict(what="the 3 PM week card, new code, with and without that day's tip times", afternoons=len(ok), not_replayed=[d for d in R if not R[d]],
                                                      with_a_started_game=0, old_pickup_started=[], old_lineup_started=[], new_names_a_started_player=[], forecast_moved=[], changed_with_nothing_started=[], best_add_changes=[])
    for d in ok:
        o, n = R[d]["without"], R[d]["with_tips"]; clubs, mine = set(n["tips"]["teams"]), set(n["tips"]["mine"]); res["with_a_started_game"] += bool(clubs)
        hit = lambda rows: [r for r in rows if r["timing"] == "same day" and (r["team"] in clubs or r["drop"] in mine)]
        if hit(o["tw"][:8]):
            res["old_pickup_started"].append(d)
        moves = lambda r: [(m["start"], m["sit"]) for m in r["lt"]["moves"] if m["start"] in mine or m["sit"] in mine]
        if moves(o):
            res["old_lineup_started"].append((d, moves(o)))
        repl = [(s, c["player"]) for s, v in n["lt"]["replacements"].items() for c in v["candidates"] if s in mine or c["player"] in mine]
        if hit(n["tw"]) or moves(n) or repl:
            res["new_names_a_started_player"].append(d)
        if o["fc"] != n["fc"]:
            res["forecast_moved"].append(d)
        if not clubs and (o["tw"], o["top"], o["lt"]) != (n["tw"], n["top"], n["lt"]):
            res["changed_with_nothing_started"].append(d)
        x, y = (o["tw"] or [{}])[0], (n["tw"] or [{}])[0]
        if (x.get("add"), x.get("drop")) != (y.get("add"), y.get("drop")):
            res["best_add_changes"].append([d] + [f"{q.get('add')} for {q.get('drop')} {q.get('d_exp', 0):+.2f}" for q in (x, y)])
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=("active", "rate", "score", "boxes", "dated", "level", "ahead", "sunday", "morning", "afternoon"))
    ap.add_argument("--records", required=True); ap.add_argument("--out", required=True); ap.add_argument("--repo")
    ap.add_argument("--old", nargs=2); ap.add_argument("--new", nargs=2); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--n", type=int, default=10000)
    a = ap.parse_args(); r = globals()[a.step](a)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, ensure_ascii=False); f.write("\n")
    print(json.dumps({k: v for k, v in r.items() if k not in ("by_week", "expected_categories", "players_out")}, ensure_ascii=False)[:2400])


if __name__ == "__main__":
    main()
