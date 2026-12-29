#!/usr/bin/env python3
"""Season lines: the pinned preseason line blended with the season's actuals (in-season tool; Council 2026-10-19
decision 8, 4-1; owner "proceed").

Rule, per player and category: a prior worth PRIOR_GAMES[c] games of the preseason line, plus every regular-season
game the player appeared in (data/actuals/<date>.json from box_pull.py; preseason and DNP lines excluded):

    counting cat   line = (k * pre + n * mean_actual) / (k + n)
    FG% / FT%      line = (k * pre_attempts * pre_pct + made) / (k * pre_attempts + attempts), attempts blended as counting

PRIOR_GAMES are derived, not tuned: k = n (1 - rho) / rho at n = SEASON_GAMES, rho the three-transition mean
year-over-year stability per category measured on 2022-23 through 2025-26 (after-report-2026-10-09-market.md,
"Year-over-year stability"; a category that carries less of itself across seasons earns a weaker prior). They are
judgment constants with a declared band (scripts/redteam/constants_registry.json, module season_lines) and a sweep.

The preseason line is never edited: report/projections-2026-27.csv (kit schema) and the deck's players_v69.csv
(deck schema) are read, and data/season/projections_season.csv and pool_season.csv are written beside a dated
movers record. The deck plane is the frozen snapshot followed by the kit's data/pool_additions.csv (in-season pickups
the draft pool never carried, deck schema; owner 2026-10-21, option (b)); a name already in the snapshot is refused.
Then the kit's data/tag_overrides.csv (owner 2026-10-22, D-RR-1, "Kit season override"): each row replaces one
player's leading note tag in the season pool, and is refused when the plane's tag is no longer the one it expects. Since
2026-12-29 (D-FC-1) a player it brings back from "never plays" also gets the Board's games count of his new group, and
data/club_overrides.csv (team_updates.overrides) corrects the clubs the team-changes ledger cannot reach.
Since 2026-12-22 (owner, "Full fix now") an unrostered player the plane lacks gets an automatic row too: anyone on
Yahoo's available list with AUTO_MIN_GAMES games, and any regular (AVAIL_*); whoever still has no line is named.
With no regular-season games and no overrides the outputs equal the inputs byte for byte (the snapshot, then the
additions' rows).

    python3 scripts/season_lines.py --date 2026-10-21 [--actuals data/actuals] [--out data/season] [--threshold 0.25]
Prints 'SEASON LINES: PASS — ...' and exits 0, or FAIL (an unreadable record) and exits 1.
"""
import argparse
import csv
import datetime
import glob
import json
import os
import re
import statistics
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import team_updates  # noqa: E402
import box_pull as BP  # noqa: E402

KIT = os.path.dirname(HERE)
DECK = os.environ.get("DECK_REPO") or os.path.join(KIT, "..", "yahoo-fantasy-basketball")
KIT_CSV = os.path.join(KIT, "report", "projections-2026-27.csv")
DECK_CSV = os.path.join(DECK, "arena", "results", "players_v69.csv")
ADDITIONS = os.path.join(KIT, "data", "pool_additions.csv")
OVERRIDES = os.path.join(KIT, "data", "tag_overrides.csv")
OVERRIDE_FIELDS = ["player", "tag_from", "tag_to", "decided", "receipt"]
ACTUALS = os.path.join(KIT, "data", "actuals")
OUT = os.path.join(KIT, "data", "season")
# Year-over-year Spearman rho, mean of the three transitions 2022-23..2025-26 (after-report-2026-10-09-market.md).
STABILITY = {"FG%": 0.714, "FT%": 0.634, "3PM": 0.872, "PTS": 0.848, "REB": 0.840, "AST": 0.847,
             "STL": 0.750, "BLK": 0.818, "TO": 0.823}
SEASON_GAMES = 65  # the games a full season of the stability sample carries (25+ game players; stated assumption)
# Owner 2026-11-05 ("Not in the pool ... is this not something the tool can pull during the morning runner?"), pick
# "auto season line": a rostered player the pool lacks (league_state.unpooled) with AUTO_MIN_GAMES+ box-score games
# gets a pool row whose preseason line is the replacement prior — the mean line of the deck plane's rows ranked
# AUTO_PRIOR_LO..AUTO_PRIOR_HI by the engine's own z (the band around the 156th draftable row) — then blended with his
# games by the same PRIOR_GAMES rule as every other row. Both are judgment constants: registered uncalibrated, D-AP-1.
AUTO_MIN_GAMES = 3
AUTO_PRIOR_LO = 146
AUTO_PRIOR_HI = 166
# Owner 2026-12-22 (card "Full fix now", after Bennett Stirtz: 28 games, on Yahoo's list, no line): the same auto line
# for unrostered players the pool lacks. A player on Yahoo's available list needs AUTO_MIN_GAMES; any other needs
# AVAIL_GAMES games, AVAIL_MIN minutes a game over his last five, and a game in the last AVAIL_DAYS days. Hand-set,
# registered uncalibrated (D-AP-2). Whoever qualifies but cannot be rated is named in the record (not_rated).
AVAIL_GAMES = 5
AVAIL_MIN = 15.0
AVAIL_DAYS = 14
AVAILABLE_NOTE = "auto: available"      # the note's opening; accuracy_week leaves these rows out of the weekly line grade
ESPN_POS = {"G": "PG,SG", "F": "SF,PF", "C": "C"}   # ESPN lists one letter; Yahoo's own positions win when it lists him
PULLS = os.path.join(KIT, "data", "source", "flaim")
# Owner 2026-11-20 (option 3, "Line from his games", kit #298): a rostered deck-plane player with no kit row gets a kit
# row whose games played is this quantile of the kit file's gp (0.5 = the median). A stated judgment rule, not fitted;
# registered uncalibrated (owner pick 2026-11-23, "Register median-games rule", decision D-KR-1).
KIT_ROW_GP_QUANTILE = 0.5
STATE = os.path.join(KIT, "data", "league_state.json")


def prior_games(rho, n=SEASON_GAMES):
    """Prior strength in games: rho = n / (n + k) solved for k."""
    return round(n * (1 - rho) / rho, 1)


PRIOR_GAMES = {c: prior_games(r) for c, r in STABILITY.items()}
# kit column -> (category, actuals total key); FGA/FTA blend as counting with the FG%/FT% priors
KIT_COLS = {"fga": ("FG%", "fga"), "fta": ("FT%", "fta"), "tpm": ("3PM", "tpm"), "pts": ("PTS", "pts"), "reb": ("REB", "reb"),
            "ast": ("AST", "ast"), "stl": ("STL", "stl"), "blk": ("BLK", "blk"), "tov": ("TO", "tov")}
DECK_COLS = dict(KIT_COLS)
DEC = {"fga": 1, "fta": 1, "tpm": 1, "pts": 1, "reb": 1, "ast": 1, "stl": 1, "blk": 1, "tov": 1}


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c) and c not in "'’`.").strip()


def note_tag(note):
    """Leading tag of a deck note, the deck's own rule (scripts/hoops.py note_tag): everything from the first space or
    parenthesis onward is prose."""
    return re.split(r"[\s(]", (note or "").lower(), 1)[0]


def load_actuals(folder=ACTUALS):
    recs = []
    for p in sorted(glob.glob(os.path.join(folder, "*.json"))):
        with open(p, encoding="utf-8") as f:
            recs.append(json.load(f))
    return recs


def totals(records):
    """Per player (pool name, else the source name flagged unpooled): regular-season games appeared in and the
    summed box cells."""
    out = {}
    for rec in records:
        regular = {g["espn_id"] for g in rec.get("games", []) if g.get("season_type") == 2}
        for p in rec.get("players", []):
            if p.get("dnp") or p.get("game") not in regular:
                continue
            key = p.get("pool_name") or p["name"]
            t = out.setdefault(key, dict(games=0, min=0, pts=0, fgm=0, fga=0, tpm=0, tpa=0, ftm=0, fta=0, reb=0, ast=0,
                                         tov=0, stl=0, blk=0, unpooled=p.get("pool_name") is None, names=set()))
            t["names"].add(p["name"])
            t["games"] += 1
            for k in ("min", "pts", "fgm", "fga", "tpm", "tpa", "ftm", "fta", "reb", "ast", "tov", "stl", "blk"):
                t[k] += p.get(k, 0)
    return out


def _blend_counting(pre, t, col, cat):
    k, n = PRIOR_GAMES[cat], t["games"]
    return (k * pre + t[col]) / (k + n)


def _blend_pct(pre_pct, pre_att, t, made, att, cat):
    k = PRIOR_GAMES[cat]
    denom = k * pre_att + t[att]
    return (k * pre_att * pre_pct + t[made]) / denom if denom > 0 else pre_pct


def _apply(row, t, pct_cols, cols):
    if not t or t["games"] <= 0:
        return row
    out = dict(row)
    fg_col, ft_col = pct_cols
    out[fg_col] = f"{_blend_pct(float(row[fg_col]), float(row['fga']), t, 'fgm', 'fga', 'FG%'):.3f}"
    out[ft_col] = f"{_blend_pct(float(row[ft_col]), float(row['fta']), t, 'ftm', 'fta', 'FT%'):.3f}"
    for col, (cat, key) in cols.items():
        out[col] = f"{_blend_counting(float(row[col]), t, key, cat):.{DEC[col]}f}"
    return out


def blend_kit(row, t):
    return _apply(row, t, ("fgp", "ftp"), KIT_COLS)


def blend_deck(row, t):
    return _apply(row, t, ("fg_pct", "ft_pct"), DECK_COLS)


def _read(path):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f); return list(r), r.fieldnames


def _write(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n"); w.writeheader(); w.writerows(rows)


def _with_additions(deck_rows, deck_fields, additions_csv):
    if not additions_csv or not os.path.exists(additions_csv):
        return deck_rows
    adds, fields = _read(additions_csv)
    if fields != deck_fields:
        raise ValueError(f"{additions_csv}: columns {fields} differ from the deck plane's {deck_fields}")
    have = {fold(r["player"]) for r in deck_rows}
    dup = [a["player"] for a in adds if fold(a["player"]) in have]
    if dup:
        raise ValueError(f"already in the deck plane, remove from {additions_csv}: {', '.join(dup)}")
    return deck_rows + adds


def replacement_prior(deck_rows, lo=AUTO_PRIOR_LO, hi=AUTO_PRIOR_HI):
    """The replacement-level per-game line: the mean of the deck plane's rows ranked lo..hi (1-based) by the engine's
    z over the plane (hoops.zscores, the top-156 fixed point); percentages attempt-weighted. A plane shorter than lo
    uses its last hi-lo+1 rows."""
    sys.path.insert(0, os.path.join(DECK, "scripts"))
    import hoops
    cols = ["fga", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov"]
    rows = []
    for r in deck_rows:
        try:
            x = {c: float(r[c]) for c in cols}; x["fg_pct"] = float(r["fg_pct"]); x["ft_pct"] = float(r["ft_pct"])
        except (KeyError, ValueError):
            continue
        x["player"] = r["player"]; x["note"] = ""
        rows.append(x)
    if not rows:
        raise ValueError("replacement prior: the deck plane has no numeric rows")
    hoops.zscores(rows)
    rows.sort(key=lambda x: -hoops.total_value(x))
    band = rows[lo - 1:hi] if len(rows) >= lo else rows[-(hi - lo + 1):]
    n = len(band)
    out = {c: sum(x[c] for x in band) / n for c in cols}
    fga, fta = sum(x["fga"] for x in band), sum(x["fta"] for x in band)
    out["fg_pct"] = sum(x["fg_pct"] * x["fga"] for x in band) / fga if fga else 0.0
    out["ft_pct"] = sum(x["ft_pct"] * x["fta"] for x in band) / fta if fta else 0.0
    return dict(out, band=[lo, hi], rows=n)


def auto_rows(tot, find, deck_rows, deck_fields, state, date, min_games=AUTO_MIN_GAMES):
    """Prior rows for the rostered players the pool lacks (state["unpooled"]: player, nba_team, positions) who have
    min_games+ regular-season games in the box scores: the replacement prior as the preseason line, the player's own
    name, team and positions, a note that says so. run() blends them with their games like every other plane row.
    Returns (rows, record) — the record names each player, his games and the band."""
    un = (state or {}).get("unpooled") or []
    if not un:
        return [], []
    # the state's top-level list carries no positions; each team's own unpooled entry does
    pos_of = {u["player"]: u.get("positions") or [] for t in (state.get("teams") or []) for u in (t.get("unpooled") or [])}
    have = {fold(r["player"]) for r in deck_rows}
    prior = None
    rows, rec = [], []
    for u in un:
        name = u.get("player")
        if not name or fold(name) in have:
            continue
        t = find(name)
        if not t or t["games"] < min_games:
            continue
        if prior is None:
            prior = replacement_prior(deck_rows)
        row = {f: "" for f in deck_fields}
        row.update(player=name, team=u.get("nba_team") or "", pos=",".join(u.get("positions") or pos_of.get(name) or []),
                   fg_pct=f"{prior['fg_pct']:.3f}", ft_pct=f"{prior['ft_pct']:.3f}",
                   **{c: f"{prior[c]:.{DEC[c]}f}" for c in DEC},
                   note=f"auto: rostered, no pool row; {t['games']}-game box line blended with the replacement prior "
                        f"(deck rows {prior['band'][0]}-{prior['band'][1]} by z) on {date}; owner 2026-11-05")
        rows.append(row); have.add(fold(name))
        rec.append(dict(player=name, team=row["team"], pos=row["pos"], games=t["games"], band=prior["band"]))
    return rows, rec


def latest_pull(date, folder=PULLS):
    """The newest morning Yahoo pull dated on or before date, or None."""
    ps = [p for p in glob.glob(os.path.join(folder, "pull_*.json")) if re.fullmatch(r"pull_\d{4}-\d\d-\d\d\.json", os.path.basename(p))
          and os.path.basename(p)[5:15] <= date]
    return max(ps) if ps else None


def available_rows(actuals, find, deck_rows, deck_fields, state, pull, date, prior_rows=None):
    """Owner 2026-12-22 ("Full fix now"): auto rows for unrostered players the plane lacks. Returns (rows, record,
    not_rated). Matching is suffix-free against the plane, so nobody gets a second row. prior_rows: the plane the
    replacement prior is measured on (default deck_rows)."""
    yahoo_code = {"CHO": "CHA", "BRK": "BKN", "PHO": "PHX"}      # co_gm.TEAM_CODE
    taken = {BP.name_key(r["player"]) for r in deck_rows} | {fold(r["player"]) for r in deck_rows}
    for canon, variants in (BP.load_aliases() or {}).items():
        if any(fold(n) in taken for n in (canon, *variants)):
            taken |= {fold(n) for n in (canon, *variants)}
    for t in (state or {}).get("teams") or []:
        for p in (t.get("players") or []) + (t.get("unpooled") or []):
            taken |= {BP.name_key(p["player"]), fold(p["player"])}
    for p in (state or {}).get("unpooled") or []:
        taken |= {BP.name_key(p["player"]), fold(p["player"])}
    log = {}
    for r in sorted(actuals, key=lambda r: r.get("date") or ""):
        regular = {g["espn_id"] for g in r.get("games", []) if g.get("season_type") == 2}
        for p in r.get("players", []):
            if p.get("game") in regular and not p.get("dnp") and (p.get("min") or 0) > 0:
                log.setdefault(p["name"], []).append((r["date"], p))
    names = {}
    for n in log:
        names.setdefault(BP.name_key(n), n)
    want, not_rated = [], []
    for e in ((pull or {}).get("free_agents") or {}).get("freeAgents") or []:
        k = BP.name_key(e["name"])
        if k in taken or fold(e["name"]) in taken:
            continue
        taken.add(k); taken.add(fold(e["name"]))
        n = names.get(k); g = len(log.get(n) or [])
        team = yahoo_code.get(e.get("team"), e.get("team"))
        if g < AUTO_MIN_GAMES:
            not_rated.append(dict(player=e["name"], team=team, games=g, reason=f"{g} games, needs {AUTO_MIN_GAMES}")); continue
        want.append((n, team or log[n][-1][1]["team"], ",".join(x.strip() for x in (e.get("position") or "").split(",") if x.strip()), g, "Yahoo's list"))
    start = (datetime.date.fromisoformat(date) - datetime.timedelta(days=AVAIL_DAYS)).isoformat()
    for n, gs in log.items():
        if BP.name_key(n) in taken or fold(n) in taken or gs[-1][1].get("pool_name") and fold(gs[-1][1]["pool_name"]) in taken:
            continue
        last = gs[-5:]
        if len(gs) < AVAIL_GAMES or gs[-1][0] < start or sum(p["min"] for _, p in last) / len(last) < AVAIL_MIN:
            continue
        pos = next((ESPN_POS[p["espn_pos"]] for _, p in reversed(gs) if p.get("espn_pos") in ESPN_POS), None)
        if pos is None:
            not_rated.append(dict(player=n, team=gs[-1][1]["team"], games=len(gs), reason="position unknown until his next box score")); continue
        want.append((n, gs[-1][1]["team"], pos, len(gs), "regular minutes"))
    rows, rec = [], []
    prior = replacement_prior(prior_rows or deck_rows) if want else None
    for n, team, pos, g, why in sorted(want):
        row = {f: "" for f in deck_fields}
        row.update(player=n, team=team, pos=pos, fg_pct=f"{prior['fg_pct']:.3f}", ft_pct=f"{prior['ft_pct']:.3f}",
                   **{c: f"{prior[c]:.{DEC[c]}f}" for c in DEC},
                   note=f"{AVAILABLE_NOTE}, no pool row ({why}); {g}-game box line blended with the replacement prior "
                        f"(deck rows {prior['band'][0]}-{prior['band'][1]} by z) on {date}; owner 2026-12-22")
        rows.append(row); rec.append(dict(player=n, team=team, pos=pos, games=g, why=why))
    return rows, rec, sorted(not_rated, key=lambda x: -x["games"])


def _with_tag_overrides(deck_rows, overrides_csv):
    """The deck plane with each override's leading tag swapped in; the prose after the tag is kept. Returns the rows
    and the overrides applied."""
    if not overrides_csv or not os.path.exists(overrides_csv):
        return deck_rows, []
    overrides, fields = _read(overrides_csv)
    if fields != OVERRIDE_FIELDS:
        raise ValueError(f"{overrides_csv}: columns {fields}, expected {OVERRIDE_FIELDS}")
    at = {fold(r["player"]): i for i, r in enumerate(deck_rows)}
    rows, applied = list(deck_rows), []
    for o in overrides:
        i = at.get(fold(o["player"]))
        if i is None:
            raise ValueError(f"{overrides_csv}: {o['player']} is not in the deck plane")
        tag, want, new = note_tag(rows[i]["note"]), o["tag_from"].strip().lower(), o["tag_to"].strip()
        if tag != want:
            raise ValueError(f"{overrides_csv}: {o['player']}'s leading tag is now '{tag}', the override expects '{want}'")
        if not new or note_tag(new) != new.lower():
            raise ValueError(f"{overrides_csv}: {o['player']}: tag_to '{new}' must be one tag token")
        if not o["decided"].strip():
            raise ValueError(f"{overrides_csv}: {o['player']}: an override needs its decided cell (date and decision)")
        rows[i] = dict(rows[i], note=new + f" [kit tag override {o['decided'].split()[0]}; data/tag_overrides.csv]"
                       + rows[i]["note"][len(tag):])
        applied.append(dict(player=rows[i]["player"], tag_from=tag, tag_to=new))
    return rows, applied


def _board_games(out_kit, before, after, overridden):
    """Owner 2026-12-29 (D-FC-1): the Board has its own marker for "never plays", 25 games or fewer (rank_engine.EXCLUSION_GP,
    the twin of the deck's out/recovery tags), so a tag override alone left Jusuf Nurkic off it. A player whom an override
    brings back takes the middle games count of the preseason players whose tag reads as his new one does
    (hoops.availability: injury risk, mild or healthy). before / after: the deck plane without and with the overrides.
    Nobody else's count moves. Returns [{player, gp_from, gp_to, peers}]."""
    if not overridden:
        return []
    sys.path.insert(0, os.path.join(DECK, "scripts"))
    import hoops
    index = BP.name_index([r["name"] for r in out_kit], BP.load_aliases())
    kit = {r["name"]: r for r in out_kit}
    row = lambda n: kit.get(n) or kit.get(BP.match_name(n, index))
    was = {r["player"]: hoops.availability(r) for r in before}
    now = {r["player"]: hoops.availability(r) for r in after}
    by, rec = {}, []
    for n, a in was.items():
        r = row(n)
        if r is not None and r.get("gp"):
            by.setdefault(a, []).append(float(r["gp"]))
    for o in overridden:
        n = o["player"]; r = row(n)
        if r is None or was[n] > 0 or now[n] <= 0:
            continue
        peers = by.get(now[n]) or []
        if not peers:
            raise ValueError(f"{n}: no preseason player carries a tag like '{o['tag_to']}', so the Board has no games count for him")
        rec.append(dict(player=n, gp_from=r["gp"], gp_to=f"{statistics.median(peers):g}", peers=len(peers)))
        r["gp"] = rec[-1]["gp_to"]
    return rec


def finder(tot):
    """A plane row's totals: matched by either spelling a total carries — the kit file's (its pool name) or the box
    score's — then by the suffix-free key when it names one total only (owner 2026-10-22: the deck plane spells
    "Darius Acuff Jr." and "Cameron Johnson", the kit file "Darius Acuff" and "Cam Johnson")."""
    by_fold, by_key = {}, {}
    for k, v in tot.items():
        for n in {k, *v.get("names", ())}:
            by_fold.setdefault(fold(n), k)
            by_key.setdefault(BP.name_key(n), set()).add(k)

    def find(name):
        k = by_fold.get(fold(name))
        if k is None:
            ks = by_key.get(BP.name_key(name), set())
            k = next(iter(ks)) if len(ks) == 1 else None
        return tot.get(k) if k is not None else None
    return find


SWITCH_CATS = ("pts", "reb", "ast")   # owner 2026-11-16 ("Switch now", D-ML-1 met weeks 2-4): the minutes-scaled columns


def minutes_switch(out_kit, out_deck, records, pre_kit_csv):
    """Owner 2026-11-16 (card: "Switch now"): each player's SWITCH_CATS times his minutes ratio (minutes_line.py:
    forecast / implicit minutes, the candidate graded weeks 2-4), on the kit plane by name; the deck plane takes the
    same player's ratio through the folded name, the box pull's name -> pool name bridge, or the alias table, so both
    planes carry one line. No preseason
    minutes or no game: ratio 1.0. Returns {name: ratio} for the players whose ratio is not 1.0."""
    import minutes_line as ML
    import box_pull
    mins = ML.minutes_by_player(records)
    pre = ML.preseason_mpg(pre_kit_csv)
    ratios = {}
    for r in out_kit:
        fc = ML.forecast_minutes(mins.get(r["name"], []), pre.get(r["name"]))
        bl = ML.implicit_minutes(mins.get(r["name"], []), pre.get(r["name"]))
        if fc is not None and bl and fc != bl and mins.get(r["name"]):
            ratios[r["name"]] = fc / bl
    by_fold = {fold(n): x for n, x in ratios.items()}
    for a in records:   # the box pull's own bridge: a box name filed under a pool name (Darius Acuff Jr. -> Darius Acuff)
        for r in a.get("players", []):
            if r.get("pool_name") in ratios and r.get("name"):
                by_fold.setdefault(fold(r["name"]), ratios[r["pool_name"]])
    for canon, variants in box_pull.load_aliases().items():
        for v in variants:
            if canon in ratios:
                by_fold.setdefault(fold(v), ratios[canon])
            elif v in ratios:
                by_fold.setdefault(fold(canon), ratios[v])
    for rows_, key in ((out_kit, "name"), (out_deck, "player")):
        for r in rows_:
            x = by_fold.get(fold(r[key]))
            if x is not None:
                for c in SWITCH_CATS:
                    r[c] = f"{float(r[c]) * x:.1f}"
    return ratios


def kit_rows_for_rostered(out_kit, out_deck, kit_fields, tot, find, state):
    """Owner 2026-11-20 (option 3, "Line from his games"): a rostered player the deck plane carries but the kit file
    does not (Landry Shamet: pooled, so league_live does not call him unpooled and auto_rows skips him) has no
    season-board row, and the 5 AM deck halts. He gets a kit-plane row copied from his blended deck row — the same
    prior-plus-games line the simulator already uses — with gp the kit file's median (a stated judgment rule, not
    fitted) and mpg his box-score minutes per game (0.0 with no games). Only players on state["teams"][*]["players"]
    qualify; a name the kit plane already carries (exact, folded, aliased or suffix-free) gets nothing. Returns
    (rows, record)."""
    rostered = [p["player"] for t in ((state or {}).get("teams") or []) for p in (t.get("players") or [])]
    if not rostered:
        return [], []
    aliases = BP.load_aliases()
    alias = {}
    for canon, variants in (aliases or {}).items():
        for v in variants:
            alias.setdefault(fold(v), canon); alias.setdefault(fold(canon), v)
    kit_fold = {fold(r["name"]) for r in out_kit}
    kit_key = {BP.name_key(r["name"]) for r in out_kit}

    def on_kit(n):
        return fold(n) in kit_fold or fold(alias.get(fold(n), "")) in kit_fold or BP.name_key(n) in kit_key
    deck_by_fold = {}
    for r in out_deck:
        deck_by_fold.setdefault(fold(r["player"]), r)
    gps = sorted(float(r["gp"]) for r in out_kit if r.get("gp") not in (None, ""))
    if not gps:
        return [], []
    pos = (len(gps) - 1) * KIT_ROW_GP_QUANTILE      # linear interpolation; 0.5 is the median, as before
    lo = int(pos)
    gp = gps[lo] + (gps[min(lo + 1, len(gps) - 1)] - gps[lo]) * (pos - lo)
    rows, rec, seen = [], [], set()
    for n in rostered:
        if on_kit(n):
            continue
        d = deck_by_fold.get(fold(n))
        if d is None or fold(d["player"]) in seen:
            continue
        t = find(d["player"]) or {}
        games = t.get("games", 0)
        row = {f: "" for f in kit_fields}
        row.update(name=d["player"], team=d["team"], pos=d["pos"], gp=f"{gp:g}",
                   mpg=f"{(t.get('min', 0) / games) if games else 0.0:.1f}", fgp=d["fg_pct"], ftp=d["ft_pct"],
                   **{c: d[c] for c in ("fga", "fta", "tpm", "pts", "reb", "ast", "stl", "blk", "tov")})
        rows.append(row); seen.add(fold(d["player"])); kit_fold.add(fold(d["player"]))
        rec.append(dict(player=d["player"], team=d["team"], games=games, gp=row["gp"], gp_basis="kit median"))
    return rows, rec


def run(date, actuals, kit_csv=KIT_CSV, deck_csv=DECK_CSV, out_dir=OUT, threshold=0.25, additions_csv=None,
        overrides_csv=None, state_json=None, team_ledger=None, pre_kit_csv=None, pull_json=None, rate_available=False, clubs_csv=None):
    """team_ledger (owner 2026-11-11, D3): the team-changes ledger. A player it names carries the ledger's club in the
    team column of both season files; no other cell is touched and the preseason files are not edited. clubs_csv (owner
    2026-12-29, D-FC-1): the clubs corrected by hand, beside the ledger; the newer entry stands (team_updates.standing)."""
    tot = totals(actuals)
    find = finder(tot)
    kit_rows, kit_fields = _read(kit_csv); deck_rows, deck_fields = _read(deck_csv)
    deck_rows = _with_additions(deck_rows, deck_fields, additions_csv)
    state = None
    if state_json and os.path.exists(state_json):
        with open(state_json, encoding="utf-8") as f:
            state = json.load(f)
    auto, auto_rec = auto_rows(tot, find, deck_rows, deck_fields, state, date)
    free, free_rec, not_rated = [], [], []
    if rate_available:   # owner 2026-12-22: unrostered players too, on the prior the rostered rows use
        pull = None
        if pull_json and os.path.exists(pull_json):
            with open(pull_json, encoding="utf-8") as f:
                pull = json.load(f)
        free, free_rec, not_rated = available_rows(actuals, find, deck_rows, deck_fields, state, pull, date)
    deck_rows = deck_rows + auto + free
    auto_names = {fold(a["player"]) for a in auto + free}
    clubs = team_updates.overrides(clubs_csv)
    team_updates.check(clubs, deck_rows, "player", "the deck plane"); team_updates.check(clubs, kit_rows, "name", "the kit file", exact=False)
    as_tagged = deck_rows
    deck_rows, overridden = _with_tag_overrides(deck_rows, overrides_csv)
    movers, n_games = [], 0
    out_kit = []
    for r in kit_rows:
        t = find(r["name"])
        b = blend_kit(r, t); out_kit.append(b)
        if t:
            n_games += 1
            moved = {c: (r[c], b[c]) for c in list(KIT_COLS) + ["fgp", "ftp"] if r[c] != b[c]}
            big = [c for c, (x, y) in moved.items() if abs(float(y) - float(x)) >= (0.01 if c in ("fgp", "ftp") else threshold)]
            if big:
                movers.append(dict(name=r["name"], games=t["games"], moved={c: moved[c] for c in big}))
    out_deck = [blend_deck(r, find(r["player"])) for r in deck_rows]
    kit_add, kit_add_rec = kit_rows_for_rostered(out_kit, out_deck, kit_fields, tot, find, state)
    board_games = _board_games(out_kit, as_tagged, deck_rows, overridden)
    out_kit = out_kit + kit_add
    standing = team_updates.standing(team_updates.read(team_ledger) if team_ledger else [], clubs)
    applied = {**team_updates.apply(out_kit, "name", standing), **team_updates.apply(out_deck, "player", standing)}
    os.makedirs(out_dir, exist_ok=True)
    # owner 2026-11-16 ("Switch now"): the blend is kept as *_blend.csv (the minutes candidate reads it); the live files
    # carry the minutes switch on SWITCH_CATS
    _write(os.path.join(out_dir, "projections_season_blend.csv"), out_kit, kit_fields)
    _write(os.path.join(out_dir, "pool_season_blend.csv"), out_deck, deck_fields)
    import minutes_line as ML
    ratios = minutes_switch(out_kit, out_deck, actuals, pre_kit_csv or ML.PRE_KIT)
    _write(os.path.join(out_dir, "projections_season.csv"), out_kit, kit_fields)
    _write(os.path.join(out_dir, "pool_season.csv"), out_deck, deck_fields)
    rec = dict(date=date, records=len(actuals), players_with_games=n_games, prior_games=PRIOR_GAMES, season_games=SEASON_GAMES,
               threshold=threshold, movers=sorted(movers, key=lambda m: -m["games"]),
               unpooled_with_games=sorted(k for k, v in tot.items() if v["unpooled"] and fold(k) not in auto_names),
               auto_rows=auto_rec, auto_available=free_rec, not_rated=not_rated, kit_rows=kit_add_rec, auto_rule=dict(min_games=AUTO_MIN_GAMES, prior_band=[AUTO_PRIOR_LO, AUTO_PRIOR_HI]),
               tag_overrides=overridden, board_games=board_games, team_updates=[dict(player=n, team=t) for n, t in sorted(applied.items())],
               line_switch=dict(cats=list(SWITCH_CATS), rule="blend x minutes_line forecast/implicit minutes (owner 2026-11-16)",
                                ratios={n: round(x, 4) for n, x in sorted(ratios.items())}),
               inputs=dict(kit=os.path.relpath(kit_csv, KIT), deck=deck_csv,
                           state=os.path.relpath(state_json, KIT) if state and state_json else None,
                           pull=os.path.relpath(pull_json, KIT) if rate_available and pull_json else None,
                           additions=os.path.relpath(additions_csv, KIT) if additions_csv and os.path.exists(additions_csv) else None,
                           overrides=os.path.relpath(overrides_csv, KIT) if overrides_csv and os.path.exists(overrides_csv) else None,
                           clubs=os.path.relpath(clubs_csv, KIT) if clubs else None))
    with open(os.path.join(out_dir, f"season_lines_{date}.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", required=True)
    ap.add_argument("--actuals", default=ACTUALS)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--threshold", type=float, default=0.25)
    a = ap.parse_args()
    try:
        recs = load_actuals(a.actuals)
    except ValueError as e:
        print(f"SEASON LINES: FAIL — unreadable actuals record: {e}"); return 1
    try:
        rec = run(a.date, recs, out_dir=a.out, threshold=a.threshold, additions_csv=ADDITIONS, overrides_csv=OVERRIDES,
                  state_json=STATE, team_ledger=team_updates.LEDGER, clubs_csv=team_updates.OVERRIDES, pull_json=latest_pull(a.date),
                  rate_available=True)
    except ValueError as e:
        print(f"SEASON LINES: FAIL — pool additions, tag or club overrides, or auto rows: {e}"); return 1
    print(f"SEASON LINES: PASS — {a.date}: {rec['records']} box-score records, {rec['players_with_games']} pool players with "
          f"regular-season games, {len(rec['movers'])} lines moved by {a.threshold}+ (priors in games: "
          + ", ".join(f"{c} {k}" for c, k in PRIOR_GAMES.items()) + f"); {len(rec['auto_rows'])} auto row(s) for rostered players the pool lacked"
          + (" (" + ", ".join(f"{x['player']} {x['games']}g" for x in rec['auto_rows']) + ")" if rec['auto_rows'] else "")
          + f"; {len(rec['auto_available'])} available player(s) rated automatically, {len(rec['not_rated'])} not rated"
          + f"; {len(rec['unpooled_with_games'])} unpooled players with games; {len(rec['tag_overrides'])} tag override(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
