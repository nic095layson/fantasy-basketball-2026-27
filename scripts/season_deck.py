#!/usr/bin/env python3
"""Season Deck: one HTML page rendered solely from the morning run's records (owner 2026-10-19 evening: "Proceed,
let's build it"; scope full dashboard, interactive board, auto-publish each morning, phone and desktop equally).

Inputs (all must exist; a missing or malformed record halts the build):
  brief         report/briefs/brief_<date>.json         (daily_brief.py)
  board         report/season/board_<date>.json         (season_board.py)
  status        data/status/status_<date>.json          (status_feed.py)
  league_state  data/league_state.json                  (league_intake.py)
  season_lines  data/season/season_lines_<date>.json    (season_lines.py)
  sweep         report/after-reports/redteam-<date>-season/sweep.json, the newest on or before the day (sweep_record.py)
  calibration   report/calibration.json                 (weekly_preview.py)

The page embeds those records verbatim as JSON and renders every figure from them in the browser; the static shell
carries no figure. The one derivation here is a mechanical join: each board row gains its fantasy owner (or FA).
The Trade Analyzer and Free-Agent Adder tabs (owner pitch 2026-10-19 evening; split into two tabs and the Waivers tab
removed on the owner's audit the same night) do z-score arithmetic on the board's own vectors in the page; its tier thresholds are stated defaults (D-SD-1), carried in the embedded config,
and the pane labels itself a screen — the sim-graded verdict (title odds) stays a session ask.
Writes report/season/deck_<date>.html and deck_record_<date>.json (sha256 of every input), but only after the page
drew itself in a headless browser (deck_render_check.py, owner 2026-10-21 decision B); otherwise it keeps the page as
deck_<date>.failed.html and prints SEASON DECK: FAIL.
"""
import argparse, datetime, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import sweep_record as SR  # noqa: E402
import season_board as SB  # noqa: E402  (the board's availability rule: SB.RE.STREAM_R)

class DeckError(Exception): pass


def _load(path, what):
    if not os.path.exists(path): raise DeckError(f"{what} record missing: {path}")
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception as e:
        raise DeckError(f"{what} record unreadable: {path}: {e}")


# owner 2026-11-12 (card: "Punt-aware build view"): the Board's "My build" button switches off the categories where the
# owner's league rank is this many places from the bottom or worse (12 teams: 10th to 12th). Display only; hand-set.
PUNT_WEAK_FROM = 3


def _draft_check_path(date):
    import draft_check
    return draft_check.latest(date) or os.path.join(draft_check.OUT_DIR, f"draft_check_{date}.json")


def default_paths(date, phase="am"):
    # owner 2026-10-29 (audit F3): the 3 PM run no longer overwrites what the morning record hashes. The morning reads
    # its own pinned state copy (league_live's league_state_am_<date>.json, byte-identical to the state it produced)
    # and status_<date>.json; the afternoon reads the live state and status_<date>_pm.json (required: no afternoon
    # status file halts the afternoon page, and the morning page stands)
    sfx = "_pm" if phase == "pm" else ""
    am_state = os.path.join(KIT, "data", "news", f"league_state_am_{date}.json")
    state = am_state if phase != "pm" and os.path.exists(am_state) else os.path.join(KIT, "data", "league_state.json")
    return dict(brief=os.path.join(KIT, "report", "briefs", f"brief_{date}.json"),
                board=os.path.join(KIT, "report", "season", f"board_{date}.json"),
                status=os.path.join(KIT, "data", "status", f"status_{date}{sfx}.json"),
                league_state=state,
                season_lines=os.path.join(KIT, "data", "season", f"season_lines_{date}.json"),
                # owner 2026-10-26 ("every Monday"): the newest season sweep dated on or before the day
                sweep=SR.latest(date),
                calibration=os.path.join(KIT, "report", "calibration.json"),
                # optional (owner 2026-10-20; trade finder removed on the owner's veto 2026-10-20): absent renders nothing
                matchup_live=os.path.join(KIT, "data", "news", f"matchup_live_{date}.json"),
                # optional (owner 2026-10-21): the week's categories to date and projected (week_matchup.py)
                week_matchup=os.path.join(KIT, "report", "briefs", f"week_matchup_{date}.json"),
                # optional (owner 2026-10-23, Build 1): every team's totals, ranks and the all-play power ranking (league_table.py)
                league=os.path.join(KIT, "report", "league", f"league_{date}.json"),
                # optional (owner 2026-10-23): minutes, starts, role and per-36 rates from the box scores (form_board.py)
                form=os.path.join(KIT, "report", "form", f"form_{date}.json"),
                # optional (owner 2026-10-24): the morning card's P(win) scored against each finished week (score_week.py)
                scores=os.path.join(KIT, "report", "calibration_daily.json"),
                # optional (owner 2026-10-27 "after week 2 grades", built 2026-11-02): the weekly accuracy card's record
                # (accuracy_week.py; lines bias / MAE / rank, availability by tier, the forecasts), read-only here
                accuracy=os.path.join(KIT, "report", "accuracy.json"),
                # optional (owner 2026-11-05 "track these on a ledger"): the start/sit scorecard (lineup_log.py), read-only
                lineup=os.path.join(KIT, "report", "decisions", "lineup_scorecard.json"),
                # optional (owner 2026-11-10, "Decision card + watchdog"): the day's decision card (decision_card.py, the
                # morning's in both phases: its title figures are the 5 AM run's), read-only here
                decision_card=os.path.join(KIT, "report", "briefs", f"decision_card_{date}.json"),
                # optional (owner 2026-11-11, "replacing the Movers tab"): the newest Monday draft check on or before
                # the date (draft_check.py: the draft-day system beside the season so far), read-only here
                draft_check=_draft_check_path(date),
                # optional (owner 2026-12-29, D-FC-1): the morning's notes and clubs that the box scores contradict
                # (fact_check.py; the morning's in both phases, the 3 PM run fetches no box scores), read-only here
                fact_check=os.path.join(KIT, "data", "season", f"fact_check_{date}.json"),
                # optional (owner 2026-10-28, item 4): the day's two status pins the brief's waiver gate reads
                # optional (owner 2026-11-10, "Playoff games column"): the season's game file and the league schedule's
                # playoff weeks, for each board row's games in the fantasy playoffs (display only)
                games=os.path.join(KIT, "report", "schedule", "games-2026-27.csv"),
                league_schedule=os.path.join(KIT, "data", "league_schedule.json"),
                # optional (owner 2026-11-10, "FAAB bid history table"): the league transaction record (manager_log.py)
                league_tx=os.path.join(KIT, "data", "managers", "transactions.json"),
                yahoo_pull=os.path.join(KIT, "data", "source", "flaim", f"pull_{date}{sfx}.json"),
                espn_injuries=os.path.join(KIT, "data", "status", f"espn_injuries_{date}{sfx}.json"))


def today_rows_now(brief_today, mine, date, games_path, by_board=None):
    """D-HO-1 (owner 2026-12-15, "proceed with Fixes #'s 2 - 6"): the afternoon's Today's games rows from THIS build's
    roster, not the 5 AM brief's. A player the brief lists keeps his brief row (the page reads his status from the
    build's own status file); a player added since 5 AM gets a row built the brief's way (daily_brief: today's game from
    the dated schedule, games left from today to the week's end); a player in an IL slot now is left out, as the brief
    leaves IL players out. Returns (rows, names moved to IL since the morning)."""
    import co_gm as CG
    brief_today = brief_today or []
    have = {r[0]: r for r in brief_today}
    games = CG.load_games(games_path)
    _, _, wend = CG.week_of(date)
    today = {}
    for d, v, h in games:
        if d == date:
            v, h = CG.TEAM_CODE.get(v, v), CG.TEAM_CODE.get(h, h)
            today[v] = f"@ {h}"; today[h] = f"vs {v}"
    left = CG.games_left(games, date, wend)
    rows, to_il = [], []
    for p in mine:
        n = p["player"]
        if p.get("slot") == "IL":
            if n in have:
                to_il.append(n)
            continue
        if n in have:
            rows.append(have[n]); continue
        team = p.get("yahoo_nba_team") or ((by_board or {}).get(n) or {}).get("team")
        rows.append([n, team, today.get(team), None, 1.0, left.get(team, 0)])
    gone = [r for r in brief_today if r[0] not in {p["player"] for p in mine}]   # dropped since 5 AM: kept, marked
    return rows + gone, to_il


def afternoon_lineup_refresh(date, briefs_dir=None):
    """Owner 2026-11-06 ("would it be more efficient to have both runs conduct the same pull?" -> pick "refresh the
    lineup side only"): the 3 PM build recomputes the week-matchup record — today's lineup, the start/sit pairs, this
    week's adds — from the afternoon roster (data/league_state.json as the 3 PM pull left it), the 3 PM status file
    (status_<date>_pm.json, else the morning's) and the 3 PM Yahoo pull (pull_<date>_pm.json, else the morning's),
    written as report/briefs/week_matchup_<date>_pm.json. No simulator: the title odds, waiver pairs and every graded
    ledger stay the morning's. Returns the record's path, or None with the reason when the refresh could not run (the
    page then reads the 5 AM record, as before)."""
    import week_matchup as WM
    import co_gm as CG
    briefs_dir = briefs_dir or os.path.join(KIT, "report", "briefs")
    pm_status = os.path.join(KIT, "data", "status", f"status_{date}_pm.json")
    pm_pull = os.path.join(KIT, "data", "source", "flaim", f"pull_{date}_pm.json")
    am_pull = os.path.join(KIT, "data", "source", "flaim", f"pull_{date}.json")
    paths = dict(state=CG.STATE, schedule=CG.SCHEDULE, games=CG.GAMES, actuals=WM.ACTUALS, status=WM.STATUS,
                 yahoo_pull=pm_pull if os.path.exists(pm_pull) else am_pull,
                 **({"status_file": pm_status} if os.path.exists(pm_status) else {}),
                 league_tx=WM.LEAGUE_TX, news_dir=WM.NEWS,           # owner 2026-11-10: the adds counter on the afternoon card
                 # owner 2026-12-28 ("1"): today's tip times (status_feed --phase pm pins them), so no move for a game that
                 # has started is named; a pin that is not there is said on the page
                 tips=os.path.join(KIT, "data", "status", f"tips_{date}_pm.json"),
                 pairs=WM.brief_pairs(date, briefs_dir))   # owner 2026-11-10: the brief's pairs on the afternoon card too
    try:
        rec = WM.build(date, paths)
    except Exception as e:  # noqa: BLE001 — named, never a halt: the morning record stands
        return None, f"{type(e).__name__}: {e}"
    rec["phase"] = "pm"
    rec["refreshed_from"] = dict(status=os.path.basename(paths.get("status_file") or rec.get("status_file") or ""),
                                 pull=os.path.basename(paths["yahoo_pull"]), state=os.path.relpath(CG.STATE, KIT))
    os.makedirs(briefs_dir, exist_ok=True)
    out = os.path.join(briefs_dir, f"week_matchup_{date}_pm.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    return out, None


def gone_since_morning(brief, week_matchup, roster):
    """Names the 5 AM brief and week-matchup record put on the owner's side (today's rows, lineup, bench, start/sit
    slots, the drop side of this week's adds) that the afternoon roster no longer carries, by the kit's name fold.
    Display only: the afternoon page marks those lines "no longer on your roster"; nothing is recomputed."""
    import unicodedata
    fold = lambda n: "".join(c for c in unicodedata.normalize("NFKD", (n or "").lower()) if not unicodedata.combining(c) and c not in "'’`.").strip()
    have = {fold(p["player"]) for p in roster}
    names = [r[0] for r in brief.get("today") or []] + [x[1] for x in brief.get("lineup") or []] + list(brief.get("bench") or [])
    lt = (week_matchup or {}).get("lineup_today") or {}
    names += list((lt.get("slots") or {}).keys())
    names += [m.get("start") for m in lt.get("moves") or []] + [m.get("sit") for m in lt.get("moves") or []]
    tw = ((week_matchup or {}).get("pickups") or {}).get("this_week") or {}
    names += [r.get("drop") for r in tw.get("rows") or []]
    out, seen = [], set()
    for n in names:
        if n and fold(n) not in have and fold(n) not in seen:
            seen.add(fold(n)); out.append(n)
    return out


SWAP_SMALL = 0.05   # expected categories: a suggested swap under this is labelled "small"; week_matchup.LINEUP_D_EXP's bar


def _swap_pairs(today_rows, me, avail, repl, moves=None):
    """Owner 2026-11-05 ("recommend roster moves for daily matchups ... dynamic based on the categorical needs of the
    matchup ... start (Player) for (player) to bench -> [stat category] projected gains, heat map"): every (bench
    player, starter) pair for today from week_matchup's replacement table (the 5 AM run: for each starter with a game
    today, each bench player with a game who fits his slot, with the change in P(win) per category this week, both
    teams' remaining games counted), kept only where both still play by this build's own status file (the 3 PM one in
    the afternoon), ranked by the change in expected categories. A starter the status calls Out is the Out-today
    card's. `kit` marks a pair the morning's lineup moves also named. swap_grid and swap_keep read it. Read-only."""
    today = {r[0]: r for r in today_rows or []}
    av = lambda n: avail.get(n, today[n][4] if n in today else 1.0)
    game = lambda n: bool(n in today and today[n][2])
    bench_slots = ("BN", "IL", "IL+")
    slot = {p["player"]: p["slot"] for p in me}
    bench = {p["player"] for p in me if p["slot"] == "BN" and game(p["player"]) and (av(p["player"]) or 0) > 0}
    named = {(m.get("start"), m.get("sit")) for m in (moves or [])}
    rows = []
    for starter, row in (repl or {}).items():
        if slot.get(starter, "BN") in bench_slots or not game(starter) or (av(starter) or 0) <= 0:
            continue
        for c in row.get("candidates") or []:
            if c["player"] not in bench:
                continue
            rows.append(dict(start=c["player"], sit=starter, slot=row.get("slot") or slot.get(starter),
                             d_exp=c["d_exp"], cats=c.get("cats") or {}, kit=(c["player"], starter) in named))
    rows.sort(key=lambda r: (-r["d_exp"], r["start"], r["sit"]))
    return rows


def swap_grid(today_rows, me, avail, repl, moves=None, top=3):
    """Owner 2026-11-18 ("dialed down to top 1-3 player suggestions ... more concise with its decision"; the card had
    listed six pairs that all cost categories): only swaps that add expected categories this week, each bench player
    once (his best starter to sit), the best `top`. `small` marks a gain under SWAP_SMALL."""
    rows, seen = [], set()
    for r in _swap_pairs(today_rows, me, avail, repl, moves):
        if r["d_exp"] <= 0 or r["start"] in seen:
            continue
        seen.add(r["start"]); rows.append(dict(r, small=r["d_exp"] < SWAP_SMALL))
    return rows[:top]


def swap_keep(today_rows, me, avail, repl, moves=None):
    """The closest swap when none adds categories (owner 2026-11-18): the card then says to keep the lineup and names
    what the best swap would cost. None when a swap helps or no pair exists."""
    rows = _swap_pairs(today_rows, me, avail, repl, moves)
    return rows[0] if rows and rows[0]["d_exp"] <= 0 else None


def out_today(today_rows, me, avail, values, repl=None, started=()):
    """Owner 2026-11-02 ("Kyrie Irving is out today ... who is the best player from my bench to play in his spot?")
    and 2026-11-03 ("dynamic based on categorical needs for the matchup"). me: my players [{player, slot, positions}]
    with their live Yahoo slots; a starter with a game today whose availability by the build's own status file (the
    3 PM one in the afternoon build) is 0 is Out. His swap is the bench player (game today, not Out, fits the slot)
    who adds the most expected categories this week by week_matchup's replacement table from the 5 AM run (repl:
    {starter: {slot, candidates: [{player, d_exp, cats}]}}), basis "matchup", with the categories it helps; with no
    table row for him in that slot, the highest season value (board z total), basis "season". When nobody fits the
    slot, the lineup re-filled by co_gm.daily_lineup is given instead. Read-only: it names a swap, it changes nothing.
    started (owner 2026-12-28, "1"): my players whose game has tipped. Such a starter keeps his slot, Out or not, and such
    a bench player is offered to nobody."""
    import co_gm  # local, as build() imports it (the engine path is set up by then)
    today = {r[0]: r for r in today_rows or []}
    av = lambda n: avail.get(n, today[n][4] if n in today else 1.0)
    game = lambda n: bool(n in today and today[n][2])
    bench_slots = ("BN", "IL", "IL+")
    outs = [p for p in me if p["slot"] not in bench_slots and game(p["player"]) and (av(p["player"]) or 0) <= 0
            and p["player"] not in started]
    if not outs:
        return []
    elig = {k.upper(): v for k, v in co_gm.SLOTS}
    fits = lambda slot, p: elig.get(slot.upper()) is None or any(x in elig[slot.upper()] for x in p.get("positions") or [])
    bench = {p["player"]: p for p in me if p["slot"] == "BN" and game(p["player"]) and (av(p["player"]) or 0) > 0
             and p["player"] not in started}
    held = [[p["slot"], p["player"]] for p in me if p["slot"] not in bench_slots and p["player"] in started]
    used, res = set(), []
    for o in outs:
        n, slot = o["player"], o["slot"]
        ok = [b for b in bench.values() if b["player"] not in used and fits(slot, b)]
        row = (repl or {}).get(n)
        ranked = ([c for c in row["candidates"] if c["player"] in {b["player"] for b in ok}]
                  if row and (row.get("slot") or "").upper() == slot.upper() else [])
        r = dict(player=n, slot=slot, availability=av(n), swap=None, basis=None, d_exp=None, helps=[],
                 alternatives=[], refill=None)
        if ranked:
            top = ranked[0]
            r.update(swap=top["player"], basis="matchup", d_exp=top["d_exp"],
                     helps=[c for c, v in sorted(top["cats"].items(), key=lambda kv: -kv[1]) if v > 0][:3],
                     alternatives=[dict(player=c["player"], d_exp=c["d_exp"]) for c in ranked[1:3]])
        elif ok:
            byv = sorted((b["player"] for b in ok if b["player"] in values), key=lambda x: -values[x])
            if byv:
                r.update(swap=byv[0], basis="season", alternatives=[dict(player=x, d_exp=None) for x in byv[1:3]])
        if r["swap"]:
            used.add(r["swap"])
        else:
            players = [dict(player=p["player"], positions=p.get("positions") or [], value=values[p["player"]],
                            availability=av(p["player"]) or 0)
                       for p in me if p["slot"] not in ("IL", "IL+") and game(p["player"]) and p["player"] in values
                       and p["player"] not in started]
            r["refill"] = held + [[sl, x] for sl, x in co_gm.daily_lineup(players, co_gm.open_slots([s for s, _ in held]))[0]]
        res.append(r)
    return res


def resolve_rostered(rostered, board_names, held_names, aliases, missing=None, carry=None):
    """Map each rostered name (the league paste's spelling) to its season-board row or held name (the kit's spelling).
    Owner audit 2026-10-19: Jaren Jackson Jr. / Cameron Johnson showed as free agents under an exact-string join.
    Order: exact; accent-and-punctuation fold; the kit alias table (report/market/build_market.py); suffix-dropped
    name only when unique. Anything unresolved, or two rostered names on one row, halts the build."""
    import box_pull as BP
    targets = list(board_names) + [h for h in held_names if h not in board_names]
    exact = set(targets)
    by_fold = {}
    for t in targets: by_fold.setdefault(BP.fold(t), []).append(t)
    alias = {}
    for canon, variants in (aliases or {}).items():
        for v in variants:
            alias.setdefault(BP.fold(v), canon); alias.setdefault(BP.fold(canon), v)
    by_key = {}
    for t in targets: by_key.setdefault(BP.name_key(t), []).append(t)
    out, unresolved = {}, []
    for n in rostered:
        hit = None
        if n in exact: hit = n
        elif len(by_fold.get(BP.fold(n), [])) == 1: hit = by_fold[BP.fold(n)][0]
        else:
            a = alias.get(BP.fold(n))
            if a is not None and len(by_fold.get(BP.fold(a), [])) == 1: hit = by_fold[BP.fold(a)][0]
            elif len(by_key.get(BP.name_key(n), [])) == 1: hit = by_key[BP.name_key(n)][0]
        (unresolved.append(n) if hit is None else out.__setitem__(n, hit))
    # owner 2026-10-28: the 3 PM rebuild passes a list; a player pooled after the 5 AM board is carried as off the board
    # and named, instead of halting the afternoon page (the morning build still halts)
    # owner 2026-11-20 ("Build anyway, name him"): with carry, the set of names the intake matched to a pool row, only
    # those are carried; a name found nowhere still halts (the 2026-10-19 join guard). carry None: every name, as before
    if unresolved and missing is not None:
        ok = sorted(n for n in unresolved if carry is None or n in carry)
        missing.extend(ok); out.update({n: n for n in ok}); unresolved = [n for n in unresolved if n not in ok]
    if unresolved: raise DeckError(f"rostered player(s) with no season-board or held row: {sorted(unresolved)}")
    seen = {}
    for n, t in out.items():
        if t in seen: raise DeckError(f"two rostered names resolve to one row {t!r}: {seen[t]!r} and {n!r}")
        seen[t] = n
    return out


POSITIONS = ("PG", "SG", "SF", "PF", "C")                      # Yahoo's eligibility tokens, the only ones league_state carries
FAMILIES = (("G", ("PG", "SG")), ("F", ("SF", "PF")), ("C", ("C",)))


def positional_breakdown(players):
    """My roster's positional breakdown for the Free Agents tab (owner 2026-10-26, "similar to the Draft Deck").
    The top row counts every position a player is eligible for; the bottom row counts each player once per family
    (the Draft Deck's roster-header rule: a PG,SG guard is one G). Every rostered player counts, IL included; the
    page says how many. A token outside POSITIONS is a DeckError, never a silent zero."""
    pos = {k: 0 for k in POSITIONS}; fam = {k: 0 for k, _ in FAMILIES}; il = 0
    for p in players:
        toks = p.get("positions") or []
        bad = [t for t in toks if t not in POSITIONS]
        if bad:
            raise DeckError(f"{p.get('player')}: position token(s) {bad} not in {POSITIONS}")
        for t in toks:
            pos[t] += 1
        for k, members in FAMILIES:
            if any(t in members for t in toks):
                fam[k] += 1
        if (p.get("slot") or "").startswith("IL"):
            il += 1
    return dict(positions=pos, families=fam, rostered=len(players), il=il)


def ledger_result(w):
    """A ledger week's result for the Week card, from its `score` (weekly_preview --score: categories won of nine, a
    tie counted as a loss, the ledger's rule since 2026-10-15); None until the week is scored. Owner 2026-10-29: the
    card read a `result` field nothing writes, so a scored week still said "pending"."""
    sc = (w or {}).get("score")
    if not sc:
        return None
    n = sc.get("cats_won", len(sc.get("won") or []))
    return f"{'Won' if n >= 5 else 'Lost'} — {n} of 9 cats ({', '.join(sc.get('won') or []) or 'none'})"


def playoff_games(games_path, schedule_path, team_code):
    """Owner 2026-11-10 ("Playoff games column"): {weeks: [..], by_team: {pool code: [games per playoff week]}} from the
    season's game file (date, yahoo_week, visitor, home) and the league schedule's playoff_weeks; None when either
    file is absent or names no playoff week. Display only: the simulator plays every week at the same games."""
    import csv
    if not (games_path and schedule_path and os.path.exists(games_path) and os.path.exists(schedule_path)):
        return None
    with open(schedule_path, encoding="utf-8") as f:
        weeks = [int(w) for w in (json.load(f).get("playoff_weeks") or [])]
    if not weeks:
        return None
    by = {}
    with open(games_path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if str(r.get("yahoo_week") or "").isdigit() and int(r["yahoo_week"]) in weeks:
                for t in (r["visitor"], r["home"]):
                    t = team_code.get(t, t)
                    by.setdefault(t, [0] * len(weeks))[weeks.index(int(r["yahoo_week"]))] += 1
    return dict(weeks=weeks, by_team=by)


def faab_bids(tx, pull):
    """Owner 2026-11-10 ("FAAB bid history table"): the league's winning bids from the transaction record's rows
    (Yahoo's faab_bid, pinned by manager_log.py), newest first, the team named from the day's pull (its key's number
    when the pull does not name it). None with no record. Yahoo shows winning bids only. Display only."""
    import statistics
    if not tx:
        return None
    names = {k: r.get("teamName") for k, r in ((pull or {}).get("rosters") or {}).items()}
    bids = []
    for r in tx.get("rows") or []:
        if r.get("type") == "add" and r.get("faab_bid") not in (None, "") and r.get("players_added"):
            key = (r.get("team_ids") or [""])[0]
            bids.append(dict(date=r.get("date"), team=names.get(key) or f"team {key.rsplit('.', 1)[-1]}",
                             player=r["players_added"][0]["name"], bid=r["faab_bid"]))
    bids.sort(key=lambda b: b["date"] or "", reverse=True)
    v = [float(b["bid"]) for b in bids]
    return dict(bids=bids, n=len(bids), low=min(v) if v else None, high=max(v) if v else None,
                median=statistics.median(v) if v else None)


def build(paths, date, phase=None):
    import co_gm
    import box_pull as BP
    import fact_check as FC
    my_seat = co_gm.OWNER_SEAT
    brief = _load(paths["brief"], "brief"); board = _load(paths["board"], "board")
    status = _load(paths["status"], "status"); league = _load(paths["league_state"], "league state")
    lines = _load(paths["season_lines"], "season lines"); sweep = _load(paths["sweep"], "sweep")
    calib = _load(paths["calibration"], "calibration")
    opt = lambda k: (json.load(open(paths[k], encoding="utf-8"))
                     if paths.get(k) and os.path.exists(paths[k]) else None)
    matchup_live = opt("matchup_live"); week_matchup = opt("week_matchup"); league_rec = opt("league"); form_rec = opt("form"); scores = opt("scores")
    accuracy = opt("accuracy"); lineup_sc = opt("lineup"); dcard = opt("decision_card"); draft_chk = opt("draft_check")
    for k in ("date", "opponent", "title", "lineup"):
        if k not in brief: raise DeckError(f"brief lacks {k}")
    if brief["date"] != date: raise DeckError(f"brief is for {brief['date']}, not {date}")
    # mechanical join: each board row gains its fantasy owner
    board_names = [r["name"] for r in board["board"]]
    rostered = [p["player"] for t in league["teams"] for p in t["players"]]
    # owner 2026-11-20 (card "Build anyway, name him", after the 5 AM deck step failed on a rival's pickup with no board
    # row, Landry Shamet): the morning build carries and names such a player too, as the 3 PM rebuild has since 2026-10-28
    # The morning carries only a player the league intake matched to a pool row (league_state's pool_team): in the pool,
    # no line on the kit's board. A rostered name with no pool row still halts the morning, as it has since 2026-10-19.
    not_on_board = []
    pooled = None if phase == "pm" else {p["player"] for t in league["teams"] for p in t["players"] if p.get("pool_team")}
    rmap = resolve_rostered(rostered, board_names, board.get("held") or [], BP.load_aliases(), not_on_board, pooled)
    on_board = set(board_names)
    own = {}
    my_team = None
    for t in league["teams"]:
        if t["seat"] == my_seat: my_team = t["name"]
        for p in t["players"]: own[rmap[p["player"]]] = (t["name"], t["seat"])
    if my_team is None: raise DeckError(f"league state has no seat {my_seat}")
    my_positions = positional_breakdown(next(t for t in league["teams"] if t["seat"] == my_seat)["players"])
    # owner 2026-11-02: a starter Out today and the best bench swap for his slot (out_today), from this build's status
    mine_l = next(t for t in league["teams"] if t["seat"] == my_seat)["players"]
    zt = {r["name"]: r.get("z_total") for r in board["board"]}
    # owner 2026-12-14 ("Queta has a game today - though -. Why are you saying OUT?"): each of my players' status by
    # THIS build's status file, a player it does not list being healthy (1.0), the brief's own rule (daily_brief:
    # absent = 1.0). Every availability the deck shows or filters on reads this map, never the 5 AM brief's row, which
    # in the afternoon is the morning's status (Queta's Sunday rest read as Monday Out).
    st_by = {r["player"]: r for r in status["rows"]}
    avail_now = {p["player"]: dict(code=(st_by[p["player"]].get("yahoo_status") if p["player"] in st_by else None),
                                   availability=(st_by[p["player"]].get("availability") if p["player"] in st_by else 1.0))
                 for p in mine_l}
    av_map = {n: v["availability"] for n, v in avail_now.items()}
    out_now = out_today(brief.get("today"), [dict(player=p["player"], slot=p.get("slot") or "BN",
                                                  positions=p.get("positions") or []) for p in mine_l],
                        av_map,
                        {p["player"]: zt[rmap[p["player"]]] for p in mine_l if zt.get(rmap[p["player"]]) is not None},
                        ((week_matchup or {}).get("lineup_today") or {}).get("replacements"),
                        set(((week_matchup or {}).get("tips") or {}).get("mine") or []))
    # owner 2026-11-05: today's bench->starter swaps ranked by this week's categorical need (swap_grid), same inputs
    swap_args = (brief.get("today"), [dict(player=p["player"], slot=p.get("slot") or "BN",
                                           positions=p.get("positions") or []) for p in mine_l],
                 av_map,
                 ((week_matchup or {}).get("lineup_today") or {}).get("replacements"),
                 ((week_matchup or {}).get("lineup_today") or {}).get("moves"))
    grid_now = swap_grid(*swap_args)
    keep_now = swap_keep(*swap_args)   # owner 2026-11-18: no swap helps -> keep the lineup, naming the closest
    # D-HO-1 (owner 2026-12-15): the 3 PM page's Today's games rows are the 3 PM roster's, not the 5 AM brief's
    today_now = None
    if phase == "pm":
        brow = {r["name"]: r for r in board["board"]}
        today_now = today_rows_now(brief.get("today"), mine_l, date, paths.get("games") or co_gm.GAMES,
                                   {p["player"]: brow.get(rmap.get(p["player"], p["player"])) for p in mine_l})
    for r in board["board"]:
        o = own.get(r["name"])
        r["owner"] = o[0] if o else None; r["seat"] = o[1] if o else None
        r["fa"] = o is None; r["mine"] = bool(o and o[1] == my_seat)
    # owner 2026-10-28 (item 4): each free agent's status for the day, read as the brief's waiver gate reads it
    # (co_gm.fa_status); None when neither pin exists, and the tab says so
    yp, ep = opt("yahoo_pull"), opt("espn_injuries")
    fa_status = None
    if yp is not None or ep is not None:
        st = co_gm.fa_status([{"player": r["name"]} for r in board["board"] if r["fa"]],
                             ((yp or {}).get("free_agents") or {}).get("freeAgents") if yp is not None else None,
                             ep["rows"] if ep is not None else None, date=date,
                             # owner 2026-11-17: the same short-absence rule as the brief (co_gm.out_since), from the
                             # pinned feeds beside the day's; those earlier feeds are read, not pinned in the record
                             history=co_gm.espn_history(date, os.path.dirname(paths["espn_injuries"])) if paths.get("espn_injuries") else None)
        fa_status = dict(sources=st["sources"], by={n: {k: v[k] for k in ("code", "source", "return_date", "short_out")}
                                                     for n, v in st["by"].items()})
    # owner pick 2026-11-03 (display only): the brief's waiver dates and own drops (waiver_notes, 5 AM run), keyed by
    # the brief's spelling and by the board's ("Cameron Johnson" / "Cam Johnson"); a name the board cannot place keeps
    # its own spelling, and a resolver clash never stops the build for a display note
    wn = brief.get("waiver_notes")
    waiver_notes = None
    if wn is not None:
        wby = dict(wn.get("by") or {})
        try:
            wmap = resolve_rostered(list(wby), board_names, board.get("held") or [], BP.load_aliases(), [])
        except DeckError:
            wmap = {}
        for n, v in list(wby.items()):
            if wmap.get(n) and wmap[n] != n:
                wby[wmap[n]] = v
        waiver_notes = dict(read=wn.get("read"), window_days=wn.get("window_days"), missing_days=wn.get("missing_days") or [], by=wby)
    rosters = {t["name"]: dict(seat=t["seat"], manager=t.get("manager"),
                               players=[rmap[p["player"]] for p in t["players"] if rmap[p["player"]] in on_board],
                               off_board=[rmap[p["player"]] for p in t["players"] if rmap[p["player"]] not in on_board],
                               # owner 2026-10-20 (D-IS-8): IL players count 0 in the build strip; the page needs their names
                               il=[rmap[p["player"]] for p in t["players"]
                                   if (p.get("slot") or "").startswith("IL") and rmap[p["player"]] in on_board],
                               added=t.get("added_since_draft") or [], dropped=t.get("dropped_since_draft") or [],
                               unpooled_il=t.get("unpooled_il") or []) for t in league["teams"]}
    respelled = sorted((n, m) for n, m in rmap.items() if n != m)
    # every constant the standing sweep tiers FRAGILE, as daily_brief.band_line quotes them (2026-10-21: two since
    # deck 80eecdf, TEAM_WEEK_SHOCK and weekly_availability); a record without the list falls back to the tiers
    # owner 2026-11-17 ("Show the largest band anyway"): with no FRAGILE constant, the largest SENSITIVE one
    fragile = SR.shown_bands(sweep)
    bands = []
    for key in fragile:
        c = sweep["constants"][key]
        bands.append(dict(name=key, tier=c["tier"], variants=[
            dict(label=v.get("label"), shift=v.get("shift_mean_1dp", f"{v['shift_mean']:+.1f}")) for v in c["variants"]]))
        if not bands[-1]["variants"]: raise DeckError(f"{c['tier']} band {key} with no variants")
    band_engine = sweep.get("engine_commit") or sweep.get("engine")
    # owner 2026-10-26: which configuration and day the bands were measured on (sweep_record.describe, the brief's wording)
    band_config = SR.describe(sweep, paths["sweep"], as_of=date)   # audit F2 (2026-11-12): the sweep's age on the page
    # owner 2026-11-17 ("Flag it and re-sweep"): a sweep measured on another engine says so on the page
    band_stale = SR.stale(sweep, co_gm.DECK)
    band_note = SR.stale_note(band_stale)
    if band_note:
        band_config += "; " + band_note
    # owner 2026-11-10: each board row's games in the fantasy playoff weeks, and the league's winning FAAB bids
    playoff = playoff_games(paths.get("games"), paths.get("league_schedule"), co_gm.TEAM_CODE)
    if playoff:
        for r in board["board"]:
            g = playoff["by_team"].get(r["team"])
            r["po_games"] = sum(g) if g else None
    faab = faab_bids(opt("league_tx"), yp)
    wk = calib.get("weeks", {}).get(str(brief.get("week"))) or {}
    data = dict(date=date, generated_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                my_team=my_team, my_seat=my_seat, brief=brief, board=board, status=status,
                league=dict(as_of=league["as_of"], rosters=rosters, managers={t["name"]: t.get("manager") for t in league["teams"]},
                            unpooled=league.get("unpooled") or [], my_positions=my_positions), season_lines=lines, matchup=wk,
                ledger={k: dict(v, result_text=ledger_result(v)) for k, v in calib.get("weeks", {}).items()}, bands=bands, band_engine=band_engine, band_config=band_config, band_stale=band_stale, matchup_live=matchup_live,
                week_matchup=week_matchup, league_table=league_rec, playoff=playoff, faab=faab,
                # owner 2026-11-09 (runner pick B1): inputs named but absent, so an empty card can say why
                absent_inputs=sorted(k for k, p in paths.items() if not (p and os.path.exists(p))),
                punt=dict(stream_r=SB.RE.STREAM_R, weak_rank_from=PUNT_WEAK_FROM), form=form_rec, scores=scores, accuracy=accuracy, lineup_scorecard=lineup_sc, decision_card=dcard, draft_check=draft_chk, fa_status=fa_status, avail_now=avail_now, **({"today_now": today_now[0]} if today_now else {}), out_today=out_now, swap_keep=keep_now, swap_small=SWAP_SMALL, swap_grid=grid_now, waiver_notes=waiver_notes,
                not_on_board=[dict(player=n, team=own[n][0]) for n in not_on_board],
                fact_note=FC.page_note(opt("fact_check")),
                # owner 2026-10-28 ("Rebuild, flag morning parts"): the 3 PM run's rebuild says which parts are the 5 AM run's
                **({"refresh": {"phase": phase, "not_on_board": not_on_board,
                                # owner 2026-11-06 ("why does Today still show Matkovic?", "please build it"): the morning brief's
                                # names that the afternoon roster no longer carries — the page marks their lines, recomputes nothing
                                "gone": gone_since_morning(brief, week_matchup, mine_l),
                                "to_il": today_now[1] if today_now else [],
                                # owner 2026-11-06: True when the week-matchup record is the afternoon's own
                                "lineup_refreshed": bool(week_matchup and week_matchup.get("phase") == "pm")}} if phase == "pm" else {}),
                config=dict(cats=["FG%", "FT%", "3PM", "PTS", "REB", "AST", "STL", "BLK", "TOV"],
                            tier_low=0.3, tier_high=1.0, verdict_edge=0.5, verdict_strong=1.5,
                            short_out_days=co_gm.SHORT_OUT_DAYS,
                            thresholds_note="stated defaults, D-SD-1 (owner re-tunes); z screen only, not the simulator"))
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = SHELL.replace("__DATA__", payload)
    # runner finding 3 (2026-11-05, owner pick A1): the record names the page this build writes — the afternoon's
    # deck_<date>_pm.html, not the morning's (main() names the files the same way)
    record = dict(date=date, out=f"report/season/deck_{date}{'_pm' if phase == 'pm' else ''}.html",
                  # an optional input named but absent today (matchup_live on a morning with no matchup pull) is
                  # recorded as absent, not hashed: hashing it crashed the 10/21 runner (GAUNTLET decision 4).
                  # Required inputs never reach here missing; _load halts on them above.
                  inputs={k: dict(path=os.path.relpath(p, KIT) if p and p.startswith(KIT) else p,
                                  present=bool(p) and os.path.exists(p),
                                  sha256=hashlib.sha256(open(p, "rb").read()).hexdigest()
                                  if p and os.path.exists(p) else None) for k, p in paths.items()},
                  board_rows=len(board["board"]), status_rows=len(status["rows"]), panes=7,
                  join=dict(rostered=len(rostered), unresolved=0, on_board=sum(1 for n in rostered if rmap[n] in on_board),
                            off_board=sum(1 for n in rostered if rmap[n] not in on_board), respelled=respelled,
                            not_on_board=not_on_board,
                            free_agents_on_board=sum(1 for r in board["board"] if r["fa"])))
    return html, data, record


SHELL = r"""<title>Season Deck 2026-27</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
/* layout: sticky scoreboard header with a scrollable tab rail; one column on phones, two for the Today pane on desktop */
:root{
  --bg:#F4F5F3; --surface:#FFFFFF; --ink:#1B2630; --ink2:#5B6670; --line:#DEE2E0; --chip:#ECEEEC;
  --accent:#C45A21; --mine:#077FA6; --pos:#2766A8; --neg:#C13F2E; --negtx:#B83A2A;
  --ok:#2E7D4F; --warn:#B26A00; --crit:#B3261E; --fade:#6A7680; --lead:#DCEAF4;
  --disp:"Barlow Condensed","Arial Narrow",system-ui,sans-serif;
  --body:"IBM Plex Sans","Segoe UI",system-ui,sans-serif;
}
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){
  --bg:#11161B; --surface:#1A222A; --ink:#E7EAEC; --ink2:#9AA4AD; --line:#2A343D; --chip:#232D36;
  --accent:#D06B2A; --mine:#1E97AD; --pos:#4484C8; --neg:#CE5240; --negtx:#E2735F;
  --ok:#5BB77F; --warn:#D9A04C; --crit:#E07069; --fade:#838E97; --lead:#1D3646; color-scheme:dark } }
:root[data-theme="dark"]{
  --bg:#11161B; --surface:#1A222A; --ink:#E7EAEC; --ink2:#9AA4AD; --line:#2A343D; --chip:#232D36;
  --accent:#D06B2A; --mine:#1E97AD; --pos:#4484C8; --neg:#CE5240; --negtx:#E2735F;
  --ok:#5BB77F; --warn:#D9A04C; --crit:#E07069; --fade:#838E97; --lead:#1D3646; color-scheme:dark }
body{background:var(--bg); color:var(--ink); font-family:var(--body); margin:0; font-size:15px; line-height:1.45}
.wrap{max-width:1060px; margin:0 auto; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); padding-block:0 48px}
body::before{content:""; position:fixed; inset:0 0 auto; height:env(safe-area-inset-top,0px); z-index:10; background:var(--bg)}
header.deck{position:sticky; top:env(safe-area-inset-top,0px); z-index:9; background:var(--bg); border-bottom:1px solid var(--line)}
header.deck .wrap{padding-block:10px 0; position:relative}
.stamp{position:absolute; right:max(16px,env(safe-area-inset-right,0px)); top:12px; font-size:11px; color:var(--ink2); text-align:right; line-height:1.3}
@media (max-width:640px){ .stamp{position:static; text-align:left; margin-bottom:2px} }
h1{font-family:var(--disp); font-weight:700; font-size:28px; letter-spacing:.02em; margin:0; text-wrap:balance}
h1 .dt{color:var(--accent)}
.sub{color:var(--ink2); font-size:13px; margin:2px 0 8px}
nav.tabs{display:flex; gap:4px; overflow-x:auto; -webkit-overflow-scrolling:touch; padding-bottom:0}
nav.tabs button{appearance:none; border:0; background:none; color:var(--ink2); font-family:var(--disp); font-weight:600; font-size:17px; letter-spacing:.04em; text-transform:uppercase; padding:8px 12px 10px; cursor:pointer; border-bottom:3px solid transparent; white-space:nowrap; min-height:44px}
nav.tabs button[aria-selected="true"]{color:var(--ink); border-bottom-color:var(--accent)}
nav.tabs button:focus-visible{outline:2px solid var(--mine); outline-offset:-2px}
main .wrap{padding-top:16px}
section.pane{display:flex; flex-direction:column; gap:16px}
.card{background:var(--surface); border:1px solid var(--line); border-radius:8px; padding:14px 16px; min-width:0}
.card h2{font-family:var(--disp); font-weight:600; font-size:19px; letter-spacing:.05em; text-transform:uppercase; margin:0 0 8px; color:var(--ink)}
.cols{display:grid; gap:16px; grid-template-columns:1fr}
@media (min-width:760px){ .cols{grid-template-columns:1fr 1fr} .cols .span2{grid-column:1/-1} }
.tiles{display:grid; gap:10px; grid-template-columns:repeat(auto-fit,minmax(130px,1fr))}
.tile{background:var(--chip); border-radius:6px; padding:10px 12px}
.tile .v{font-family:var(--disp); font-weight:700; font-size:26px; font-variant-numeric:tabular-nums}
.tile .l{font-size:12px; color:var(--ink2); text-transform:uppercase; letter-spacing:.06em}
.tile .e{font-size:12px; color:var(--ink2); font-variant-numeric:tabular-nums}
table{border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums}
.tablebox{overflow-x:auto}
.heatmap td.heat{min-width:3.2em; text-align:center; font-variant-numeric:tabular-nums} .heatmap tr.kit td{font-weight:600}
th,td{text-align:left; padding:5px 8px; border-bottom:1px solid var(--line); font-size:13.5px; white-space:nowrap}
th{color:var(--ink2); font-weight:600; font-size:12px; text-transform:uppercase; letter-spacing:.05em; cursor:default}
th.sort{cursor:pointer; text-decoration:underline dotted}
td.num,th.num{text-align:right}
.chip{display:inline-block; background:var(--chip); border-radius:999px; padding:1px 8px; font-size:12px; color:var(--ink2)}
.chip.mine{background:var(--mine); color:#fff}
.chip.fa{border:1px solid var(--line); background:none}
.chip.warn{background:var(--warn); color:#fff} .chip.gone{margin-left:6px}
.cmp2 td.best{font-weight:700} .cmp2 td.best span{background:var(--lead); border-radius:999px; padding:2px 10px} .cmp2 td.num,.cmp2 th.num{text-align:center}
.chip.ok{color:var(--ok)} .chip.warn{color:var(--warn)} .chip.crit{color:var(--crit)}
.bar{display:flex; align-items:center; gap:6px; min-width:120px}
.bar i{display:block; height:10px; border-radius:4px; min-width:2px}
.bar.pos i{background:var(--pos)} .bar.neg i{background:var(--neg)}
.bar b{font-weight:500; font-size:12.5px; font-variant-numeric:tabular-nums}
.note{color:var(--ink2); font-size:12.5px}
.zero{color:var(--ink2); padding:14px 0}
select,input[type=search],input[type=text]{background:var(--surface); color:var(--ink); border:1px solid var(--line); border-radius:6px; padding:8px 10px; font-family:var(--body); font-size:14px; max-width:100%}
.pick{display:grid; grid-template-columns:1fr; gap:16px}
@media (min-width:640px){ .pick{grid-template-columns:1fr 1fr} }
.pick>div{min-width:0; display:flex; flex-direction:column; gap:8px}
.pick h2{margin:0}
.field{width:100%; height:40px; box-sizing:border-box}
.field.static{display:flex; align-items:center; border:1px solid var(--line); border-radius:6px; padding:0 10px; background:var(--chip); color:var(--ink2); font-size:14px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis}
.positions{flex:1; display:flex; flex-direction:column; align-items:center; gap:3px; min-width:0}
.positions hr{border:0; border-top:1px solid var(--line); margin:0; width:min(100%,22em)}
.posrow{display:flex; flex-wrap:wrap; gap:2px 12px; justify-content:center}
.poschip{display:inline-flex; gap:3px; align-items:baseline; font-size:13.5px} .poschip b{font-weight:600}
.poschip.moved span{color:var(--mine); font-weight:600}
.more{cursor:pointer; color:var(--ink2)} .moretext{display:block; margin:.25em 0; font-size:.92em; color:var(--ink2); font-weight:400; text-transform:none; letter-spacing:normal} .how summary{cursor:pointer; font-family:var(--disp); font-weight:600; letter-spacing:.04em; text-transform:uppercase}
@media (max-width:640px){ .h2row:has(.positions){flex-wrap:wrap} .positions{flex-basis:100%; order:3} }  /* phone: the counts take their own line under the title */
.plist{border:1px solid var(--line); border-radius:6px; height:230px; overflow-y:auto; padding:4px; box-sizing:border-box}
.plist label{display:flex; gap:8px; align-items:center; padding:6px 8px; border-radius:4px; font-size:13.5px; min-height:32px}
.plist label:hover{background:var(--chip)}
.plist input{accent-color:var(--accent)}
.build{display:flex; flex-wrap:wrap; gap:6px; margin:10px 0 2px}
.bchip{display:flex; align-items:center; gap:5px; border:1px solid var(--line); border-radius:6px; padding:3px 8px; background:var(--chip)}
.bchip .bn{color:var(--ink2); font-size:11px; text-transform:uppercase; letter-spacing:.04em}
.bchip .br{font-weight:600; font-size:13px; font-variant-numeric:tabular-nums}
.bchip.up .br{color:var(--pos)} .bchip.down .br{color:var(--neg)}
.verdict{font-family:var(--disp); font-weight:700; font-size:22px; letter-spacing:.03em}
.verdict.pos{color:var(--pos)} .verdict.neg{color:var(--neg)} .verdict.even{color:var(--ink2)}
/* week card (owner 2026-10-21): projections faded — their own token (4.6:1+ on surface in both themes) and italic */
.proj{color:var(--fade); font-style:italic} .wk td.actual{color:var(--ink)} .wk th.projh{color:var(--fade); font-style:italic}
.wk th,.wk td{padding:5px 6px}  /* six columns fit a 400px phone without a sideways scroll */
/* the matchup board (owner 2026-10-23, after Yahoo's matchup page): header, category row, players side by side by slot */
.mb-head{display:grid; grid-template-columns:1fr auto 1fr; gap:12px; align-items:center; margin:2px 0 12px}
.mb-team{min-width:0} .mb-team.r{text-align:right}
.mb-name{font-family:var(--disp); font-size:26px; font-weight:600; line-height:1.1; color:var(--mine); overflow-wrap:anywhere}
.mb-team.r .mb-name{color:var(--accent)}
.mb-mgr{color:var(--ink2); font-size:13px}
.mb-score{font-family:var(--disp); font-size:36px; font-weight:600; display:flex; gap:10px; align-items:baseline; color:var(--ink)}
.mb-score span{font-size:14px; font-weight:400; color:var(--ink2)}
@media (max-width:560px){ .mb-name{font-size:19px} .mb-score{font-size:28px} .mb-head{gap:8px} }
.mb-cats td.lead,.mb-cats th.lead{background:var(--lead); font-weight:700}
.mb-cats td:first-child{white-space:normal; min-width:8em}
.mb-players th,.mb-players td{padding:4px 5px; font-size:12.5px}
@media (min-width:1100px){ .mb-players th,.mb-players td{padding:4px 4px} }
.mb-players td.slot,.mb-players th.slot,.mb-players td.mid{text-align:center; background:var(--chip); color:var(--ink2); font-weight:600}
.mb-pl{white-space:normal; min-width:8.5em}
.mb-pl b{font-weight:600; color:var(--ink)} .mb-pl .chip{margin-left:4px; padding:0 6px}
.mb-pl small{display:block; color:var(--ink2); font-size:11.5px}
.mb-players td.dash{color:var(--fade)}
.mb-players td.gp,.mb-players th.gp,.mb-cats td.gp,.mb-cats th.gp{font-weight:700}
.mb-players tr.mb-total td{font-weight:700; border-top:2px solid var(--line)}
.mb-empty{color:var(--fade)}
/* the League tab (owner 2026-10-23, Build 1): sortable category table with rank badges, the power card */
.lg th.sort{cursor:pointer; user-select:none} .lg th.sort:hover{color:var(--accent)}
.lg td.team{white-space:normal; min-width:9em} .lg tr.mine td{background:var(--lead)}
.lg .rk{display:inline-block; min-width:1.5em; margin-left:4px; padding:0 4px; border-radius:999px; background:var(--chip); color:var(--ink2); font-size:10.5px; text-align:center; vertical-align:middle}
.lg .rk.top{background:var(--mine); color:#fff} .lg .rk.low{color:var(--negtx)}
.fm td.name{white-space:nowrap} .fm td, .fm th{font-size:12px; padding-left:5px; padding-right:5px}
details.how{margin-top:8px} details.how summary{cursor:pointer; font-size:12px; color:var(--ink2)}
.lg tr.cut td{border-bottom:2px dashed var(--ink2)}  /* owner 2026-10-26: the playoff line under 8th */
.lg .bar{display:inline-block; height:8px; background:var(--pos); border-radius:4px; vertical-align:middle; margin-left:6px}
.zneg{color:var(--negtx)}  /* text red: 4.5:1+ on surface, bg and chip in both themes (--neg is for fills) */
.h2row{display:flex; justify-content:space-between; align-items:center; gap:10px; margin:0 0 8px}
.h2row h2{margin:0}
.catchip{border:1px solid var(--accent); background:var(--surface); color:var(--ink); border-radius:999px; padding:4px 10px; cursor:pointer; font-size:13px; min-height:30px}
.catchip.drilled{background:var(--accent); color:var(--surface)}
.catchip .x{margin-left:6px; opacity:.7}
.capwarn{color:var(--warn,#b4541a)}
.resetbtn{border:1px solid var(--line); background:var(--surface); color:var(--ink2); border-radius:999px; padding:5px 14px; cursor:pointer; font-size:13px; min-height:32px}
.resetbtn:hover{background:var(--chip); color:var(--ink)}
.mode{display:flex; gap:8px; margin-bottom:10px}
.mode button{border:1px solid var(--line); background:var(--surface); color:var(--ink2); border-radius:999px; padding:7px 14px; cursor:pointer; font-size:13.5px; min-height:38px}
.mode button[aria-pressed="true"]{background:var(--ink); color:var(--bg); border-color:var(--ink)}
.cmp{display:grid; gap:4px; grid-template-columns:1fr auto 1fr; align-items:center; font-size:13px}
.cmp .cl{display:flex; justify-content:flex-end} .cmp .cr{display:flex}
.cmp i{display:block; height:9px; border-radius:4px; min-width:1px}
.cmp .cl i{background:var(--mine)} .cmp .cr i{background:var(--accent)}
.cmp .cc{color:var(--ink2); text-transform:uppercase; font-size:11px; letter-spacing:.05em; width:40px; text-align:center}
footer{color:var(--ink2); font-size:12px; margin-top:28px; border-top:1px solid var(--line); padding-top:10px}
@media (prefers-reduced-motion: no-preference){ nav.tabs button{transition:color .12s} }
</style>
<script id="deck-data" type="application/json">__DATA__</script>
<header class="deck"><div class="wrap">
  <div class="stamp" id="hstamp" title="when this page was generated"></div>
  <h1>Season Deck <span class="dt" id="hdate"></span></h1>
  <div class="sub" id="hsub"></div>
  <nav class="tabs" id="tabs" role="tablist"></nav>
</div></header>
<main><div class="wrap">
  <section class="pane" id="pane-today" role="tabpanel"></section>
  <section class="pane" id="pane-trade" role="tabpanel" hidden></section>
  <section class="pane" id="pane-fa" role="tabpanel" hidden></section>
  <section class="pane" id="pane-board" role="tabpanel" hidden></section>
  <section class="pane" id="pane-draft" role="tabpanel" hidden></section>
  <section class="pane" id="pane-week" role="tabpanel" hidden></section>
  <section class="pane" id="pane-league" role="tabpanel" hidden></section>
  <footer id="foot"></footer>
</div></main>
<script>
"use strict";
const D = JSON.parse(document.getElementById("deck-data").textContent);
const C = D.config, CATS = C.cats;
const $ = (s)=>document.querySelector(s);
function h(tag, attrs, ...kids){ const el=document.createElement(tag);
  for(const [k,v] of Object.entries(attrs||{})){ if(k==="class") el.className=v; else if(k.startsWith("on")) el.addEventListener(k.slice(2),v); else el.setAttribute(k,v); }
  for(const k of kids.flat()){ if(k==null) continue; el.append(k.nodeType?k:document.createTextNode(k)); } return el; }
const f1=(x)=>(x==null?"—":(Math.round(x*10)/10).toFixed(1)), f2=(x)=>(x==null?"—":x.toFixed(2)), pct=(x)=>(x==null?"—":(x*100).toFixed(1)+"%");
const sgn=(x,d)=>((x>=0?"+":"")+x.toFixed(d==null?2:d));
// owner 2026-10-20: odds shown as the average of the two seeded runs (the seed labels read as years)
const avg2=(xs)=>{ const v=xs.filter(x=>x!=null); return v.length? v.reduce((a,b)=>a+b,0)/v.length : null; };
// owner 2026-10-20: negative z-scores in red font; a value that rounds to 0.00 stays uncolored
function zv(x, signed){ const t=signed? sgn(x) : f2(x); return h("span",(x!=null && Math.round(x*100)<0)?{class:"zneg"}:{},t); }
/*SWAP_MATH_BEGIN*/
function swapMath(inRows, outRows, cats){
  const d={}; let net=0;
  for(const c of cats){ let s=0;
    for(const r of inRows) s+=r.z[c]; for(const r of outRows) s-=r.z[c];
    d[c]=s; net+=s; }
  return {d:d, net:net};
}
/*SWAP_MATH_END*/
function tier(x, lo, hi){ const a=Math.abs(x); return a<lo?"low":(a<hi?"medium":"high"); }
function bandLine(){ if(!D.bands.length) return "no FRAGILE constant — engine "+(D.band_engine||"?"); return D.bands.map(b=>b.name.replace("arena.","")+" is "+b.tier+": "+b.variants.map(v=>v.shift+" ("+v.label+")").join(" / ")).join("; ")+" title points — engine "+(D.band_engine||"?"); }
// owner 2026-10-26 (item 10, "concise and precise"): a short visible note; the full definition it replaces stays on
// the page as the hover title of a trailing ⓘ. Owner 2026-12-18 (card "Tap to expand"): a title shows on no phone or
// tablet, so a tap, click, Enter or Space opens the full text inline after the mark and a second press closes it; the
// title stays for a mouse hover. The press stops at the mark, so a mark in a sortable header or a <summary> does
// not also sort the table or fold the section.
function more(full){
  if(!full) return null;
  const m=h("span",{class:"more",title:full,tabindex:"0",role:"button","aria-expanded":"false","aria-label":"more: "+full}," ⓘ");
  const flip=(e)=>{ e.preventDefault(); e.stopPropagation();
    const nx=m.nextSibling;
    if(nx&&nx.classList&&nx.classList.contains("moretext")){ nx.remove(); m.setAttribute("aria-expanded","false"); }
    else { m.after(h("span",{class:"moretext"},full)); m.setAttribute("aria-expanded","true"); } };
  m.addEventListener("click",flip);
  m.addEventListener("keydown",(e)=>{ if(e.key==="Enter"||e.key===" ") flip(e); });
  return m; }
// owner 2026-10-31: the IL-return scenario range under the title tile, faded like a projection; never in the tile
function ilReturn(r){ if(!r||!r.scenarios) return null; const S=r.scenarios; const slips=["on_time","late_2","late_4"].filter(k=>S[k]); const vals=slips.map(k=>S[k].title);
  // owner 2026-11-02 (runner finding 3; council): one "if they return" row with its range, since the slip rows sit within one error bar, and the room rule's band
  const lo=Math.min(...vals), hi=Math.max(...vals), mid=(lo+hi)/2, pl=slips.length?slips.map(k=>S[k].playoffs).reduce((a,b)=>a+b,0)/slips.length:null;
  const band=r.room_band? "ROOM_RULE_ON is "+r.room_band.tier+": "+(r.room_band.shift>=0?"+":"")+f1(r.room_band.shift)+" ("+r.room_band.label+")" : "room-rule band not measured";
  return h("div",{class:"tablebox"},h("table",{class:"wk"},h("tr",{},h("th",{class:"projh"},"if IL players return (ESPN's earliest-return dates of "+r.espn_date+", all teams, "+r.n_il+" players)"),h("th",{class:"num projh"},"title"),h("th",{class:"num projh"},"playoffs")),
    // owner 2026-11-11 (card: "Cancel the two late worlds"): one world from then on, so one figure and no range; a record
    // from before still carries the three and reads as a range
    slips.length?h("tr",{class:"proj"},h("td",{},slips.length>1? "if they return ("+f1(lo)+" to "+f1(hi)+" across on time / +2 wk / +4 wk)" : "if they return on ESPN's dates"),h("td",{class:"num"},f1(mid)+"%"),h("td",{class:"num"},f1(pl)+"%")):null,
    S.never?h("tr",{class:"proj"},h("td",{},"never (the headline)"),h("td",{class:"num"},f1(S.never.title)+"%"),h("td",{class:"num"},f1(S.never.playoffs)+"%")):null),
    h("p",{class:"note"},(slips.length>1? "Scenario range" : "A scenario")+", not a forecast: ± "+r.error+" each; "+band+". Returns are uncertain and the headline counts the current roster. Room rule: "+r.room_rule+".")); }
function noteMore(text, full, cls){ return h("p",{class:"note"+(cls?" "+cls:"")},text,more(full)); }
function day(d){ try{ return new Date(d+"T00:00:00Z").toLocaleDateString("en-US",{month:"short",day:"numeric",timeZone:"UTC"}); }catch(e){ return d; } }
function T(t){ if(t===D.my_team) return t+" (you)"; const m=(D.league.managers||{})[t]; return m? t+" ("+m+")" : t; }
function ownChip(r){ return r.mine? h("span",{class:"chip mine"},"mine") : r.fa? h("span",{class:"chip fa"},"FA") : h("span",{class:"chip"},T(r.owner)); }
function statusChip(letter){ if(!letter) return null; const cls=letter==="O"?"crit":(letter==="Q"?"warn":"ok"); return h("span",{class:"chip "+cls},letter); }

const swk=(x,d)=>{ const r=Number(x.toFixed(d)); return (r>0?"+":r<0?"−":"")+Math.abs(r).toFixed(d); };  // a true minus; 0 unsigned
// owner pick 2026-11-03 (display only): Yahoo's waiver date and the owner's own recent drop beside a free agent
// owner 2026-11-06: on the afternoon page, a morning line whose player has since left the roster says so
function goneChip(name){ const g=(D.refresh&&D.refresh.gone)||[]; return g.includes(name)? h("span",{class:"chip warn gone"}," no longer on your roster") : null; }
function waiverChip(name){ const N=D.waiver_notes, r=N&&N.by&&N.by[name]; if(!r||(!r.waiver_date&&!r.own_drop_date)) return null;
  const t=[r.waiver_date?"on waivers until "+r.waiver_date:null, r.own_drop_date?"you dropped him "+r.own_drop_date:null].filter(Boolean).join(" · ");
  return h("span",{class:"wvchip"}," · ",h("span",{class:"chip warn"},t)); }
// ---- This week's adds (owner 2026-10-22, P1): free agents by the change in expected categories won this week ----
// owner 2026-12-18: a line resting on few games, or minutes that have moved, is said beside the name (week_matchup form_label)
function formChip(form,name){
  const f=(form||{})[name]; if(!f) return "";
  if(f.kind==="thin") return " · "+f.games+" game"+(f.games===1?"":"s")+" this season";
  return " · minutes "+(f.kind==="falling"?"down":"up")+": "+f.last5.toFixed(1)+" last 5 v "+f.season.toFixed(1);
}
function thisWeek(W){ const K=W.pickups, TW=K&&K.this_week; if(!TW) return null;
  if(TW.status!=="ran") return h("p",{class:"note"},"This week's adds: "+(TW.status==="no drop candidate"?"no lower-valued player to drop.":"no free agent to score."));
  const moved=(dc)=>Object.keys(dc).filter(c=>Math.abs(dc[c])>=0.005).sort((a,b)=>Math.abs(dc[b])-Math.abs(dc[a])).map(c=>c+" "+swk(dc[c],2)).join(", ")||"none";
  const da=TW.drop_alone||{}, das=Object.keys(da).map(d=>d+" "+swk(da[d],2));
  return [h("p",{},h("b",{},"Best adds this week")," ("+Math.min(8,TW.rows.length)+" of "+TW.pool_size+" scored):",
      more("Each free agent in place of the lower-valued player whose drop helps most, by the change in expected categories won against "+W.opponent.name+" ("+TW.pool_size+" scored; best "+Math.min(8,TW.rows.length)+" shown). Games: \"today\" = drop and add before tip today (his team plays today and that timing is better); \"from tomorrow\" = keep the drop's game tonight and swap after it.")),
    TW.rows.length? h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{},"move"),h("th",{class:"num",title:"Δ cats = the change in expected categories won this week (the sum of the nine changes in each category's chance); categories moved = those changes, largest first; season = the change in expected weekly categories over the season against the other eleven teams, the cost or gain beyond this week. Chances are normal approximations on the projected finals, with the variation of each remaining game (season per-game CV); the league allows 4 adds a week."},"Δ cats",more("Δ cats = the change in expected categories won this week (the sum of the nine changes in each category's chance); categories moved = those changes, largest first; season = the change in expected weekly categories over the season against the other eleven teams, the cost or gain beyond this week. Chances are normal approximations on the projected finals, with the variation of each remaining game (season per-game CV); the league allows 4 adds a week.")),h("th",{class:"num"},"games"),h("th",{class:"num"},"drop's part"),h("th",{class:"num"},"season"),h("th",{},"categories moved")),
      TW.rows.slice(0,8).map(r=>h("tr",{},h("td",{style:"white-space:normal;min-width:9em"},r.add+" ("+r.team+")"+(r.status?" · "+r.status:"")+(r.missed?" · sat out "+r.missed:"")+formChip(TW.form,r.add),waiverChip(r.add),
          h("div",{class:"note"},"for "+r.drop+formChip(TW.form,r.drop),goneChip(r.drop))),
        h("td",{class:"num"},swk(r.d_exp,2)),h("td",{class:"num"},String(r.games)+(r.timing==="same day"?" · today":r.timing==="after waivers"?" · from "+(r.waiver_date||"waivers"):r.timing?" · from tomorrow":""),
          r.other_timing? h("div",{class:"note"},r.other_timing.games+" if "+r.other_timing.timing) : null),h("td",{class:"num"},swk(r.d_exp_drop,2)),
        h("td",{class:"num"},r.season_d_ecw==null?"—":swk(r.season_d_ecw,3)),h("td",{style:"white-space:normal;min-width:10em"},moved(r.d_cat)))))) : h("div",{class:"zero"},"No free agent has a playable game after today."),
    das.length? noteMore("Dropping with nobody added (from tomorrow): "+das.join("; "),
      "A positive figure means that player's remaining games cost you categories this week; it is part of every move that drops him.") : null,
    (TW.no_games||[]).length? h("p",{class:"note"},"No playable game left this week, so not ranked: "+TW.no_games.join(", ")+".") : null,
    null];
}

// ---- Week categories card (owner 2026-10-21): to date from box scores in full ink, projected final faded ----
// owner 2026-11-09 (runner pick B1): an empty card whose input was absent says so, not "nothing yet"
function absentWhy(k,file){ return (D.absent_inputs||[]).indexOf(k)>=0 ? "Empty: "+file+" was absent this morning (the step that writes it did not run, or failed)." : null; }
function weekCard(){ const W=D.week_matchup, wk=D.brief.week;
  if(!W) return h("div",{class:"card wk"},h("h2",{},"Week "+wk+" categories"),
    h("div",{class:"zero"},"No week-to-date record for "+D.date+" (week_matchup.py did not run, or failed, this morning)."));
  try{
    const isPct=(c)=>c.indexOf("%")>=0;
    const fv=(c,x,fin)=>x==null?"—":(isPct(c)? x.toFixed(3) : (fin? (Math.round(x*10)/10).toFixed(1) : String(Math.round(x))));
    const chip=(l)=>l==="me"?h("span",{class:"chip ok"},"W"):(l==="opp"?h("span",{class:"chip crit"},"L"):h("span",{class:"chip"},"T"));
    const P=W.projected, G=W.games, last=(a)=>a[a.length-1];
    const S=W.to_date_source||{source:"rebuild",reason:null}, yahoo=S.source==="yahoo";
    const SL={fgm:"FGM",fga:"FGA",ftm:"FTM",fta:"FTA",tpm:"3PTM",pts:"PTS",reb:"REB",ast:"AST",stl:"ST",blk:"BLK",tov:"TO"};
    const through=yahoo? "Yahoo's scoreboard at this morning's pull" : (W.to_date_days.length? "box scores through "+last(W.to_date_days) : "no games played yet this week");
    const rebuilt="To date is rebuilt from box scores"+(S.reason?" ("+S.reason+")":" because Yahoo's daily lineups are not in any record")+
      ": every non-IL player who played, at most ten a day, so it can differ from Yahoo's scoreboard. ";
    const srcLine=yahoo? h("p",{class:"note"+(S.rebuild_agrees?"":" zneg")},"To date is Yahoo's scoreboard (read through Flaim at the morning pull); "+
      (S.rebuild_agrees? "the box-score rebuild agrees on all 11 stats." :
        "the box-score rebuild differs: "+(S.differences||[]).map(x=>(x.side==="me"?"you ":"them ")+(SL[x.stat]||x.stat)+" Yahoo "+x.yahoo+", rebuild "+x.rebuild).join("; ")+". Yahoo's figure is the column.")) : null;
    const tbl=h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{},"cat"),h("th",{class:"num"},"you"),h("th",{class:"num projh"},"proj"),h("th",{class:"num"},"them"),h("th",{class:"num projh"},"proj"),h("th",{},""),h("th",{class:"num"},"chance")),
      W.cats.map(r=>h("tr",{},h("td",{},r.cat),
        h("td",{class:"num actual"},fv(r.cat,r.me_to_date,false)),h("td",{class:"num proj"},fv(r.cat,r.me_final,true)),
        h("td",{class:"num actual"},fv(r.cat,r.opp_to_date,false)),h("td",{class:"num proj"},fv(r.cat,r.opp_final,true)),
        h("td",{},chip(r.leader)),h("td",{class:"num"},r.p_win==null?"—":Math.round(r.p_win*100)+"%")))));
    const sat=(g)=>g.remaining_uncapped-g.remaining_started;
    const games="Games left: you "+G.me.remaining_started+" of "+G.me.remaining_uncapped+" scheduled"+(sat(G.me)?" (the daily ten-slot fill sits "+sat(G.me)+")":"")+
      ", them "+G.opp.remaining_started+" of "+G.opp.remaining_uncapped+(sat(G.opp)?" (fill sits "+sat(G.opp)+")":"")+"."+
      (yahoo&&S.yahoo_games_remaining? " Yahoo's own count of games left: you "+S.yahoo_games_remaining.me+", them "+S.yahoo_games_remaining.opp+".":"");
    const poolLine=(PO,n)=>{ if(!PO) return null;
      if(PO.source!=="yahoo") return h("p",{class:"note"},"Pool: every pooled free agent in the kit ("+(PO.reason||"no Yahoo list")+").");
      const nm=(a)=>a.map(x=>x.name+(x.status?" ("+x.status+")":"")).join(", "), parts=["Pool: Yahoo's available-player list ("+PO.listed+" listed, most-owned across Yahoo first); "+n+" scored."];
      if(PO.out.length) parts.push("Out (O or NA): "+nm(PO.out)+".");
      if(PO.unknown_status.length) parts.push("Status letter not tiered by the kit, so not scored: "+nm(PO.unknown_status)+".");
      if(PO.not_projected.length) parts.push("No season-pool line, so not projected: "+nm(PO.not_projected)+".");
      if(PO.skipped.length) parts.push("Skipped: "+PO.skipped.map(x=>x.name+" ("+x.reason+")").join(", ")+".");
      if(PO.kit_pool_not_listed) parts.push(PO.kit_pool_not_listed+" pooled free agents outside Yahoo's list are not scored.");
      return h("p",{class:"note"},parts.join(" ")); };
    const K=W.pickups; let pk;
    if(K.status==="ran"){ const d=K.drop;
      pk=[h("p",{},h("b",{},"Pickup scan. "),d.player+" ("+d.team+") has no games left this week and ranks "+d.value_rank+" of "+d.of+" by board value ("+f2(d.value)+"). Free agents in his place from today, by projected category wins gained ("+K.pool_size+" scored):"),
        K.top.length? h("div",{class:"tablebox"},h("table",{},
          h("tr",{},h("th",{},"add"),h("th",{class:"num"},"games"),h("th",{class:"num"},"starts"),h("th",{class:"num"},"cats"),h("th",{},"flips"),h("th",{class:"num"},"gaps closed"),h("th",{class:"num"},"value")),
          K.top.map(r=>h("tr",{},h("td",{},r.add+" ("+r.team+")"+(r.status?" · "+r.status:"")+(r.missed?" · sat out "+r.missed:"")),
            h("td",{class:"num"},String(r.games_left)),h("td",{class:"num"},String(r.starts)),h("td",{class:"num"},sgn(r.net,1)),
            h("td",{},(r.flips_to_win.length?"+"+r.flips_to_win.join(", "):"")+(r.flips_to_loss.length?" −"+r.flips_to_loss.join(", "):"")||"none"),
            h("td",{class:"num"},f2(r.gap_closed)),h("td",{class:"num"},zv(r.value)))))) : h("div",{class:"zero"},"No free agent changes a projected category."),
        poolLine(K.pool, K.pool_size),
        h("p",{class:"note"},"cats = projected category wins gained (a tie counts half); gaps closed = over the categories you are projected to lose, the share of each gap he closes, summed (1.00 = one whole gap); value = his season board value, the rest-of-season cost of the move. The league allows 4 adds a week. Projections are single estimates: a category won or lost by a hair flips with almost anyone.")];
    } else {
      const nx=(K.next_finish||[]).slice(0,3).map(x=>x.player+" ("+x.team+") after "+x.last_game).join("; ");
      pk=[h("p",{class:"note"},"Pickup scan: none of your lower-valued players has finished his games this week."+(nx?" Next to finish: "+nx+".":""))];
    }
    return h("div",{class:"card wk"},h("h2",{},"Week "+W.week+" categories"),
      h("p",{class:"note"},"You vs "+T(W.opponent.name)+" · to date: "+through+" · ",
        h("span",{class:"proj"},"faded = projected final through "+W.window[1])),
      tbl, srcLine,
      h("p",{},"Projected "+P.wins+"–"+P.losses+"–"+P.ties+(W.exp_cats!=null?" · "+W.exp_cats.toFixed(2)+" cats":"")+" · games left "+G.me.remaining_started+" v "+G.opp.remaining_started+
          // owner 2026-12-18 (card "Label both counts"): each count says what it counts, so the gap reads on its own
          (yahoo&&S.yahoo_games_remaining? " (best lineup) · Yahoo, as set: "+S.yahoo_games_remaining.me+" v "+S.yahoo_games_remaining.opp:""),
        more("Projected "+P.wins+"–"+P.losses+"–"+P.ties+" (W–L–T)."+(W.exp_cats!=null?" Expected categories this week: "+W.exp_cats.toFixed(2)+" of 9.":"")+" "+games)),
      W.missing_days.length? h("p",{class:"note zneg"},"No box scores on file for "+W.missing_days.join(", ")+(yahoo? ": the rebuild cross-check lacks those days." : ": those days are not in the to-date totals.")):null,
      (W.unpooled_active||[]).length? h("p",{class:"note zneg"},"Not counted (no pool row, so no box-score join or projection): "+W.unpooled_active.join(", ")+"."):null,
      pk, thisWeek(W),
      noteMore(yahoo? "Projected = season line × games left × availability"
          : "To date rebuilt from box scores ("+(/value '\/'/.test(S.reason||"")? "Yahoo's totals not posted yet" : (S.reason||"Yahoo's daily lineups are not in any record"))+")",
        (yahoo?"":rebuilt)+"Projected = each player's season line × his games left × today's availability, ten a day. The card further down, recorded before the week, assumes 3.5 games per player; this one uses the real schedule."));
  } catch(e){
    return h("div",{class:"card wk"},h("h2",{},"Week "+wk+" categories"),h("div",{class:"zero"},"Week categories could not be drawn: "+e.message));
  }
}

// ---- Worth a look (owner 2026-10-22): "if there is a valuable player available in the free agent pull, make this
// notice to me on the 'Today' tab"; drawn only when a free agent passes a bar ----
function faNotice(){ const W=D.week_matchup, N=W&&W.fa_notice; if(!N || (!(N.rows||[]).length && !N.this_week)) return null;
  const tw=N.this_week;
  const why="Season gap = the free agent's season value per game minus that of your weakest non-IL player (listed only at "+
      N.gap.toFixed(1)+" or more, best "+N.rows.length+" shown). This week = the best move in the week card's scan, shown when it adds "+
      N.d_exp.toFixed(2)+" or more expected categories. A notice, not a move: the league allows 4 adds a week.";
  return h("div",{class:"card"},h("h2",{title:why},"Worth a look",more(why)),
    N.rows.length? h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{},"add"),h("th",{class:"num"},"season gap")),
      N.rows.map(r=>h("tr",{},h("td",{style:"white-space:normal;min-width:9em"},r.add+" ("+r.team+")",h("div",{class:"note"},"for "+r.drop)),
        h("td",{class:"num"},swk(r.gap,2)))))) : null,
    tw? h("p",{},h("b",{},"This week: "),tw.add+(tw.team?" ("+tw.team+")":"")+" for "+tw.drop+", "+swk(tw.d_exp,2)+" expected categories won this week.") : null,
    null);
}

// ---- the live week tile (owner 2026-10-22): expected categories now and the chance of 5+ of 9, from the week card ----
function liveTile(W, wk){
  if(!W || W.week!==wk || W.exp_cats==null) return h("div",{class:"tile"},h("div",{class:"v"},"—"),h("div",{class:"l"},"week "+wk+" now"),
    h("div",{class:"e"},"no live record this morning"));
  return h("div",{class:"tile"},h("div",{class:"v"},W.exp_cats.toFixed(2)),h("div",{class:"l"},"week "+W.week+" now: expected categories of 9"),
    h("div",{class:"e"},(W.p_5plus!=null?"5+ of 9: "+pct(W.p_5plus)+" (categories taken as independent) · ":"")+"from this morning's week card"),
    statusRangeLine(W), addsLine(W), lineupGapLine(W));
}

// owner 2026-11-11 (audit pick D): Yahoo's games-left counts active slots on the coming days; a wide gap to the best
// lineup means lineups are not set. As the week card recorded it; nothing here computes.
function lineupGapLine(W){
  const G=W.lineup_gap;
  if(!G || G.yahoo==null || G.kit==null) return null;
  return h("div",{class:"e",title:"Yahoo counts only players in an active slot on each coming day. The card counts the best ten a day from your roster. A new add starts on the bench until you move him."},
    "Yahoo counts "+G.yahoo+" games left for you; your best lineup would play "+G.kit+". Check that your lineup is set for the rest of the week.");
}

// owner 2026-11-10 (pick "P5 + P7"): my adds this week against the league's weekly limit, as the week card counted them
function addsLine(W){
  const A=W.adds_this_week;
  if(!A || A.used==null) return null;
  const who=A.players&&A.players.length? " ("+A.players.join(", ")+")" : "";
  const tip="Counted from the league's transaction record and the day's move records, by UTC date; Yahoo's own count can differ by a move made around the week's boundary.";
  return h("div",{class:"e",title:tip}, A.limit==null
    ? "Adds this week: "+A.used+" used"+who+"; the weekly limit is not on record."
    : "Adds this week: "+A.used+" of "+A.limit+" used"+who+"; "+(A.left>0?A.left+" left":"none left")+".");
}

// owner 2026-11-10 ("Decision card + watchdog"): the brief's top pairs in both worlds and on this week, the flip line
// and the band line, as decision_card.py recorded them. Nothing here computes; no record or no pair, no card.
function decisionCard(){
  const C=D.decision_card;
  if(!C || !C.pairs || !C.pairs.length) return null;
  const on=C.base && C.base.on_time!=null, R=C.robust;
  // 2026-12-28 (council 4-1 on the owner's word): the week card prices a pair from the day it is made; say when that is today
  const WT={"same day":", made today before tip","after waivers":", from the day the add clears waivers"};
  // owner 2026-12-28 ("1"): on a refreshed afternoon page the pair is the 3 PM card's, so a started game is not offered
  const PC=D.refresh&&D.refresh.lineup_refreshed&&D.week_matchup&&D.week_matchup.pair_checks;
  const wkOf=(p)=> (PC&&PC.find(x=>x.add===p.add&&x.drop===p.drop))||p.week;
  const wk=(w)=> w&&w.d_p_5plus!=null ? swk(100*w.d_p_5plus,1)+" points ("+swk(w.d_exp,2)+" categories)"+(WT[w.timing]||"") : "not shown";
  return h("div",{class:"card"},h("h2",{},"Pickup check"),
    h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{},"add"),h("th",{},"drop"),
        h("th",{class:"num",title:"Title share change with every injured-list player counted out for the season, as the brief scores it."},"season, IL players never return"),
        h("th",{class:"num",title:"Title share change with every team's injured-list players back on ESPN's dates; a return fills an open roster spot first; with none open, the lowest-value active player leaves to make room."},"season, IL players return on time"),
        h("th",{class:"num",title:"Change in this week's chance of winning 5 or more of 9 categories, priced from the day the swap is made: today before tip when that is better, tomorrow otherwise."},"this week (5+ of 9)")),
      C.pairs.map(p=>h("tr",{},h("td",{},p.add),h("td",{},p.drop),
        h("td",{class:"num"},p.never&&p.never.d_title!=null?swk(p.never.d_title,1):"—"),
        h("td",{class:"num"},p.on_time&&p.on_time.d_title!=null?swk(p.on_time.d_title,1)+(p.on_time.first_cut? " ("+p.add+" leaves when "+p.on_time.first_cut.when+" returns)":""):"not scored"),
        h("td",{class:"num"},wk(wkOf(p))))))),
    on? h("p",{class:"note"},"Title share with no move: "+f1(C.base.never)+"% (never return), "+f1(C.base.on_time)+"% (return on time).") : null,
    C.rank_flip===true? h("p",{},h("b",{},"The order changes between the two worlds.")," Check the return-on-time column before acting.")
      : C.rank_flip===false? h("p",{class:"note"},"The order is the same in both worlds.") : null,
    R&&R.variants&&R.variants.length? h("p",{class:"note"},"Top pair ("+R.add+" for "+R.drop+") under the availability band: holds in "+R.held+" of "+R.variants.length+" settings ("+swk(R.low,1)+" to "+swk(R.high,1)+").") : null,
    (C.notes||[]).map(n=>h("p",{class:"note"},n.charAt(0).toUpperCase()+n.slice(1)+".")),
    h("p",{class:"note"},C.label||""));
}

// owner 2026-11-10 (audit F2): one of my players is Questionable with a game left: both ends beside the figure
function statusRangeLine(W){
  const R=W.status_range;
  if(!R || !R.players || !R.players.length || !R.plays || !R.sits || R.plays.p_5plus==null || R.sits.p_5plus==null) return null;
  const n=R.players.map(p=>p.player), many=n.length>1;
  const who=many? n.slice(0,-1).join(", ")+" and "+n[n.length-1] : n[0];
  return h("div",{class:"e",title:"The figure above counts a Questionable player at part of his games. These are the two ends: every game played, every game missed. The opponent's tags are as the card has them."},
    who+(many?" are":" is")+" Questionable. If "+(many?(n.length===2?"both":"all")+" play":"he plays")+" every game: "+pct(R.plays.p_5plus)+
    " · if "+(many?(n.length===2?"both":"all")+" sit":"he sits")+" all week: "+pct(R.sits.p_5plus)+".");
}

// ---- the matchup board (owner 2026-10-23: "take this inspiration [Yahoo's matchup page] ... make this the today page";
// week_matchup.py's board block: Yahoo's totals, the categories each side leads to date, every player by today's slot) ----
function matchupBoard(){ const W=D.week_matchup, B=W&&W.board; if(!B) return null;
  const SLOTS=["PG","SG","G","SF","PF","F","C","UTIL","BN","IL","IL+"];
  const CAT=[["FG%","fgm","fga"],["FT%","ftm","fta"],["3PTM","tpm"],["PTS","pts"],["REB","reb"],["AST","ast"],["ST","stl"],["BLK","blk"],["TO","tov"]];
  const pv=(m,a)=>a? (m/a).toFixed(3).replace(/^0/,"") : "–";
  const vals=(t)=>CAT.map(([c,m,a])=>t==null? "–" : (a? pv(t[m],t[a]) : String(t[m])));
  const lead={}; (W.cats||[]).forEach(r=>lead[r.cat]=r.leader_to_date);
  const side=(k)=>B[k], me=side("me"), op=side("opp");
  // owner 2026-12-11: games played this week, per team and per player (counted in an active slot, as the stats are)
  const rowGP=(s)=>s.rows.reduce((a,r)=>a+(r.games||0),0)+((s.departed||{}).games||0);
  const teamGP=(k)=>{ const g=(W.games||{})[k]; return g&&g.to_date_counted!=null? g.to_date_counted : rowGP(side(k)); };
  const GPT="Games played this week in an active slot (bench and IL games are not counted, as in the stats)";
  const head=h("div",{class:"mb-head"},
    h("div",{class:"mb-team"},h("div",{class:"mb-name"},me.name),h("div",{class:"mb-mgr"},(me.manager&&me.manager!=="Me"?me.manager+" · ":"")+"you")),
    h("div",{class:"mb-score"},h("b",{},String(B.score.me)),h("span",{},"vs"),h("b",{},String(B.score.opp))),
    h("div",{class:"mb-team r"},h("div",{class:"mb-name"},op.name),h("div",{class:"mb-mgr"},op.manager||"")));
  const catRow=(k,s)=>h("tr",{},h("td",{},s.name),h("td",{class:"num gp"},String(teamGP(k))),
    vals(s.totals).map((v,i)=>h("td",lead[CAT[i][0]]===k?{class:"num lead","data-cat":CAT[i][0],"data-side":k}:{class:"num"},v)),
    h("td",{class:"num"},h("b",{},String(B.score[k]))));
  const cats=h("div",{class:"tablebox"},h("table",{class:"mb-cats"},
    h("tr",{},h("th",{},"Team"),h("th",{class:"num gp",title:GPT},"GP"),CAT.map(([c])=>h("th",{class:"num"},c)),h("th",{class:"num"},"Score")),
    catRow("me",me), catRow("opp",op)));
  const slotName=(x)=>x==="UTIL"?"Util":x;
  const plCell=(r)=> r? h("td",{class:"mb-pl"},h("b",{},r.player),statusChip(r.status),
      h("small",{},(r.team||"")+(r.positions&&r.positions.length?" · "+r.positions.join(","):"")),
      h("small",{},r.today||"No game")) : h("td",{class:"mb-pl mb-empty"},"Empty");
  const gpCell=(r)=>h("td",{class:"num gp"+(r?"":" dash")},r? String(r.games||0) : "–");
  const statCells=(r)=>vals(r&&r.to_date).map(v=>h("td",{class:"num"+(v==="–"?" dash":"")},v));
  const by=(s)=>{ const m={}; s.rows.forEach(r=>{ const k=(r.slot||"").toUpperCase(); (m[k]=m[k]||[]).push(r); }); return m; };
  const A=by(me), O=by(op), order=SLOTS.concat(Object.keys(A).concat(Object.keys(O)).filter(k=>SLOTS.indexOf(k)<0));
  const rows=[];
  order.forEach(k=>{ const n=Math.max((A[k]||[]).length,(O[k]||[]).length);
    for(let i=0;i<n;i++){ const a=(A[k]||[])[i], o=(O[k]||[])[i];
      rows.push(h("tr",{},plCell(a),gpCell(a),statCells(a),h("td",{class:"slot"},slotName(k)),plCell(o),gpCell(o),statCells(o))); } });
  const total=h("tr",{class:"mb-total"},h("td",{},"TOTAL"),h("td",{class:"num gp"},String(teamGP("me"))),vals(me.totals).map(v=>h("td",{class:"num"},v)),h("td",{class:"mid"},""),
    h("td",{},"TOTAL"),h("td",{class:"num gp"},String(teamGP("opp"))),vals(op.totals).map(v=>h("td",{class:"num"},v)));
  const hdr=h("tr",{},h("th",{},me.name),h("th",{class:"num gp",title:GPT},"GP"),CAT.map(([c])=>h("th",{class:"num"},c)),h("th",{class:"slot"},"Pos"),h("th",{},op.name),h("th",{class:"num gp",title:GPT},"GP"),CAT.map(([c])=>h("th",{class:"num"},c)));
  const players=h("div",{class:"tablebox"},h("table",{class:"mb-players"},hdr,rows,total));
  const STAT=["fgm","fga","ftm","fta","tpm","pts","reb","ast","stl","blk","tov"], SL={fgm:"FGM",fga:"FGA",ftm:"FTM",fta:"FTA",tpm:"3PTM",pts:"PTS",reb:"REB",ast:"AST",stl:"ST",blk:"BLK",tov:"TO"};
  const diffNote=(s)=>{ if(s.rows_match_totals) return null;
    const sum={}; STAT.forEach(k=>{ sum[k]=s.rows.reduce((a,r)=>a+((r.to_date||{})[k]||0),0)+((s.departed||{}).to_date||{})[k]||0; });
    const d=STAT.filter(k=>sum[k]!==s.totals[k]).map(k=>SL[k]+" Yahoo "+s.totals[k]+", rows "+sum[k]);
    return h("p",{class:"note zneg"},s.name+": Yahoo's totals differ from the sum of the player rows ("+d.join("; ")+"). The rows are rebuilt from box scores; a day with no Yahoo lineup on file is read from this morning's roster, so a player dropped since, or a game Yahoo counted from a different slot, is not on the rows."); };
  const gpNote=(k)=>{ const s=side(k), t=teamGP(k), r=rowGP(s); return t===r? null :
    h("p",{class:"note zneg"},s.name+": "+t+" games counted this week; the player rows add to "+r+". The rows are rebuilt from box scores and this morning's roster, so a game Yahoo counted for a player no longer on the roster, or from a different slot, is not on a row."); };
  const gone=(s)=>(s.departed&&s.departed.names.length)? h("p",{class:"note"},s.name+": counted this week but no longer on the roster: "+s.departed.names.join(", ")+".") : null;
  const S=W.to_date_source||{};
  return h("div",{class:"card",id:"mboard"},h("h2",{},"Week "+W.week+" matchup"),
    // T1: the "through —" empty date (no box-score day yet) never prints; the method moves to the hover
    noteMore(day(W.window[0])+" – "+day(W.window[1])+" · rosters as of "+day(W.league_state_as_of||D.league.as_of),
      "Totals "+(S.source==="yahoo"?"from Yahoo's scoreboard at the morning pull":"rebuilt from box scores")+
      ((W.to_date_days||[]).length? "; player rows rebuilt from box scores through "+(W.to_date_days||[]).slice(-1)[0] : "; no box-score day yet this week")+
      "; rosters and slots as of "+(W.league_state_as_of||D.league.as_of)+"."),
    head, cats, players, diffNote(me), diffNote(op), gpNote("me"), gpNote("opp"), gone(me), gone(op),
    noteMore("Score = categories led to date · — = no game yet",
      "Score = categories each side leads to date. A dash: no game counted in an active slot this week. Today's game has no tip-off time: the kit's schedule file carries dates only."));
}

// ---- Today ----
(function(){ const b=D.brief, p=$("#pane-today");
  // owner 2026-11-06: on a refreshed afternoon page the Lineup card is the 3 PM slots (active slots, Yahoo order); else the brief's
  const SLOTS=["PG","SG","G","SF","PF","F","C","UTIL","Util"];
  function lineupRows(){ const R=D.refresh&&D.refresh.lineup_refreshed&&D.week_matchup&&D.week_matchup.lineup_today&&D.week_matchup.lineup_today.slots;
    if(!R) return b.lineup;
    const rows=Object.entries(R).filter(([n,s])=>!["BN","IL","IL+"].includes(s)).map(([n,s])=>[s,n]);
    rows.sort((x,y)=>(SLOTS.indexOf(x[0])-SLOTS.indexOf(y[0]))||x[1].localeCompare(y[1])); return rows; }
  // owner 2026-12-14 (Gillespie at G and on "Bench:"): the Bench line reads the same record as the lineup rows above
  function benchNames(){ const R=D.refresh&&D.refresh.lineup_refreshed&&D.week_matchup&&D.week_matchup.lineup_today&&D.week_matchup.lineup_today.slots;
    if(!R) return b.bench;
    return Object.entries(R).filter(([n,s])=>["BN","IL","IL+"].includes(s)).map(([n,s])=>n); }
  // owner 2026-11-02: a starter Out today and the best bench swap for his slot, first thing on the tab (out_today)
  const OT=D.out_today||[];
  if(OT.length) p.append(h("div",{class:"card",id:"out-today"},h("h2",{class:"zneg"},"Out today"),
    OT.map(o=>{ const sg=(x)=>(x<0?"−":"+")+Math.abs(x).toFixed(2);
      const alt=(o.alternatives||[]).map(a=>a.player+(a.d_exp==null?"":" "+sg(a.d_exp))).join(", ");
      return h("p",{},h("b",{},o.player+" ("+o.slot+") is Out today"),goneChip(o.player),
        !o.swap? " — no bench player with a game today fits "+o.slot+"; the lineup re-filled by the daily-fill rule: "+(o.refill||[]).map(x=>x[0]+" "+x[1]).join(", ")+"."
        : o.basis==="matchup"? " — start "+o.swap+" at "+o.slot+": "+sg(o.d_exp)+" expected categories this week"+(o.helps.length?" (helps "+o.helps.join(", ")+")":"")+"."+(alt?" Next: "+alt+".":"")
        : " — start "+o.swap+" at "+o.slot+" (season value: no matchup ranking for him from the 5 AM run)."+(alt?" Next: "+alt+".":"")); }),
    h("p",{class:"note"},"Status from "+(D.refresh&&D.refresh.phase==="pm"?"the 3 PM":"the 5 AM")+" status file. Ranked by the change in this week's expected categories won (the Week card's model, 5 AM run), else season value. Set it in Yahoo before lock.")));
  // owner 2026-11-05: today's start/sit swaps ranked by this week's categorical need, as a heat map (swap_grid:
  // week_matchup's replacement table from the 5 AM run, filtered by this build's status). Nothing here computes.
  // owner 2026-11-18 ("dialed down to top 1-3 player suggestions ... more concise with its decision"): one line per
  // swap that adds categories (swap_grid: at most three, one per bench player), or "keep your lineup" naming the
  // closest swap and its cost (swap_keep); the category heat map sits under "Category detail". Nothing here computes.
  const swapCard=(function(){ const G=D.swap_grid||[], K=D.swap_keep, CATS=["FG%","FT%","3PTM","PTS","REB","AST","ST","BLK","TO"], pm=D.refresh&&D.refresh.phase==="pm";
    const card=h("div",{class:"card",id:"swap-grid"},h("h2",{},"Start/sit today"));
    const why="Each swap is valued by this week's matchup: the change in categories you are expected to win this week if the bench player starts today in the starter's slot, with both teams' remaining games and the Week card's forecast counted (week_matchup's replacement table, 5 AM run). Only swaps that add categories are suggested, each bench player once, at most three; under "+(D.swap_small||0.05)+" categories is marked small. Kept only where both still play by "+(pm?"the 3 PM":"the 5 AM")+" status file; a starter the status calls Out is on the Out-today card. ★ = the morning's lineup move named this pair. Set it in Yahoo before lock.";
    const sg=(v)=>(v>0?"+":"")+v.toFixed(3), pts=(v)=>(v>0?"+":"")+(v*100).toFixed(1);
    const parts=(r)=>{ const cs=CATS.filter(c=>Math.abs(r.cats[c]||0)>=0.005), up=cs.filter(c=>r.cats[c]>0).sort((a,b)=>r.cats[b]-r.cats[a]).slice(0,2), dn=cs.filter(c=>r.cats[c]<0).sort((a,b)=>r.cats[a]-r.cats[b]).slice(0,1);
      return [up.length?"helps "+up.map(c=>c+" "+pts(r.cats[c])).join(", "):null, dn.length?"costs "+dn.map(c=>c+" "+pts(r.cats[c])).join(", "):null].filter(Boolean).join(" · "); };
    if(!G.length&&K){ card.append(h("p",{class:"decision"},h("b",{},"Keep your lineup."),
        " No bench swap adds categories this week; the closest, start "+K.start+" for "+K.sit+", "+(K.d_exp<0?"costs "+Math.abs(K.d_exp).toFixed(3):"adds nothing")+"."),
      noteMore("Valued on this week's matchup, both teams' remaining games counted.", why));
      return {card:card,has:true}; }
    // owner 2026-12-14 (pick "Name who and why"): with no swap, name each bench player and why he cannot come in
    const LT=D.week_matchup&&D.week_matchup.lineup_today;
    const benchWhy=()=>{ const T={}; (b.today||[]).forEach(r=>{T[r[0]]=r;}); const A=D.avail_now||{}, ON=((D.week_matchup||{}).tips||{}).mine||[];
      return benchNames().map(n=>{ const av=(n in A)?A[n].availability:(T[n]?T[n][4]:null);
        return [n, !(T[n]&&T[n][2])?"no game":(av!=null&&av<=0)?"Out":ON.includes(n)?"already playing":"fits no open slot"]; }); };
    const zeroText=()=>{ if(LT&&LT.games_today===false) return "No game for your players today.";
      if(!LT) return "No start/sit record from the 5 AM run — nothing to swap.";
      const W=benchWhy(); if(!W.length) return "No one on your bench — nothing to swap.";
      const list=W.map(([n,w])=>n+" "+w).join(", ");
      return (W.every(([n,w])=>w!=="fits no open slot")?"No bench player can play today: ":"No bench player fits a starter's slot today: ")+list+" — nothing to swap."; };
    if(!G.length){ card.append(h("div",{class:"zero"},zeroText())); return {card:card,has:false}; }
    G.forEach((r,i)=>card.append(h("p",{class:"decision"},(i+1)+". Start ",h("b",{},r.start),goneChip(r.start)," for "+r.sit+(r.kit?" ★":""),goneChip(r.sit)," ("+(r.slot||"")+"): ",
      h("b",{},sg(r.d_exp)+" categories this week"),(r.small?" (small)":"")+(parts(r)?" — "+parts(r):""))));
    card.append(noteMore("Valued on this week's matchup, both teams' remaining games counted; category changes in P(win) points.", why));
    const vmax=Math.max(0.001,...G.map(r=>Math.max(...CATS.map(c=>Math.abs(r.cats[c]||0)))));
    const cell=(v)=>{ v=v||0; const a=Math.abs(v)/vmax, pp=(v*100); const bg=v>0?"rgba(39,102,168,"+(0.12+0.78*a).toFixed(2)+")":(v<0?"rgba(193,63,46,"+(0.08+0.42*a).toFixed(2)+")":"transparent");
      return h("td",{class:"num heat",style:"background:"+bg+(v>0&&a>0.55?";color:#fff":"")},(pp>0?"+":"")+pp.toFixed(1)); };
    const t=h("table",{class:"lg heatmap"},h("tr",{},h("th",{},"start"),h("th",{},"for"),h("th",{},"slot"),...CATS.map(c=>h("th",{class:"num"},c)),h("th",{class:"num"},"Δ cats")));
    G.forEach(r=>t.append(h("tr",{class:r.kit?"kit":""},h("td",{},h("b",{},r.start)),h("td",{},r.sit+(r.kit?" ★":"")),h("td",{},r.slot||""),...CATS.map(c=>cell(r.cats[c])),h("td",{class:"num"},sg(r.d_exp)))));
    card.append(h("details",{},h("summary",{},"Category detail"),h("div",{class:"tablebox"},t),h("p",{class:"note"},(D.refresh&&D.refresh.lineup_refreshed? "Recomputed by the 3 PM run from the afternoon roster and status." : "The figures are the 5 AM model's; "+(pm?"the 3 PM run refreshes who plays and who is Out.":"the 3 PM page refreshes who plays and who is Out.")))));
    return {card:card,has:true}; })();
  // a grid with rows leads the tab (after Out-today); the empty-state card sits under the Week card instead
  if(swapCard.has) p.append(swapCard.card);
  // owner 2026-10-26, option (a): rostered names the intake carried without a pool row — never silent; owner 2026-11-05:
  // a one-line footer under the swap card, no longer its own card (the auto pool row in season_lines.py drains it)
  // owner 2026-11-09 ("Simulate them"): a name with an auto season line is simulated and listed as an auto row
  const AUTO=new Set(((D.season_lines&&D.season_lines.auto_rows)||[]).map(x=>x.player));
  const UNall=(D.league&&D.league.unpooled)||[], UN=UNall.filter(u=>!AUTO.has(u.player)), UA=UNall.filter(u=>AUTO.has(u.player));
  const unl=(xs)=>xs.map(u=>u.player+" ("+u.fantasy_team+", "+u.slot+")").join(", ");
  if(UN.length||UA.length) p.append(h("div",{class:"card"},h("p",{class:"note",id:"unpooled-note"},
    (UN.length? "Not in the pool, not simulated: "+unl(UN)+". Each needs a pool row before the simulator counts him." : "")
    +(UN.length&&UA.length? " " : "")+(UA.length? "Auto row (blended), simulated: "+unl(UA)+"." : ""))));
  // owner 2026-12-29 (D-FC-1): the notes and clubs the box scores contradict, in fact_check.py's words
  if(D.fact_note){ const F=D.fact_note, wrap={style:"white-space:normal"}, line=(tag,xs)=>h("tr",{},...xs.map(x=>h(tag,wrap,x)));   // wraps on a phone
    p.append(h("div",{class:"card",id:"fact-note"},h("p",{class:"note"},F.rows.length? h("b",{},F.head) : F.head),
      F.rows.length? h("div",{class:"tablebox"},h("table",{class:"lg"},line("th",["player","the tool says","the box scores show"]),...F.rows.map(r=>line("td",r)))) : null,
      F.foot? h("p",{class:"note"},F.foot) : null)); }
  // owner 2026-11-20: the morning page names a rostered player with no board row (the 3 PM page says it in its own note)
  if(!(D.refresh&&D.refresh.phase==="pm")&&(D.not_on_board||[]).length) p.append(h("div",{class:"card"},h("p",{class:"note",id:"off-board-note"},
    "Rostered with no row on the board (no season line on this page): "+D.not_on_board.map(x=>x.player+", on "+T(x.team)).join("; ")+".")));
  const TP=D.refresh&&D.refresh.lineup_refreshed&&D.week_matchup&&D.week_matchup.tips;   // owner 2026-12-28: started games
  if(D.refresh&&D.refresh.phase==="pm") p.append(h("div",{class:"card"},h("p",{class:"note",id:"pm-note"},
    (D.refresh.lineup_refreshed? "Afternoon refresh: rosters, injury status, today's lineup, the start/sit pairs and this week's adds are from the 3 PM run; the waiver pairs and title odds are the 5 AM run's."
      : "Afternoon refresh: rosters, ownership and injury status are from the 3 PM run; the lineup, waiver pairs and title odds are from the 5 AM run (they can be out of date after a roster move, a new injury or a tip-off).")
    +(!TP? "" : !TP.file? " Today's tip times could not be read: check that a game has not started before you make a move for today."
      : (TP.started.length? " "+TP.started.length+" of today's "+TP.games+" games had started ("+TP.started.join(", ")+"): their players are left out of today's pickups and lineup moves." : "")
        +(TP.off.length? " Postponed or canceled: "+TP.off.join(", ")+"." : ""))
    +((D.refresh.not_on_board||[]).length? " Added since the 5 AM board (no season line on this page): "+D.refresh.not_on_board.join(", ")+"." : "")
    +((D.refresh.gone||[]).length? " No longer on your roster since the 5 AM run (their morning lines are marked): "+D.refresh.gone.join(", ")+"." : ""))));
  $("#hdate").textContent=D.date;
  $("#hsub").textContent=T(D.my_team)+" · week "+b.week+" vs "+T(b.opponent)+" · lines "+b.lines+" · rosters as-of "+D.league.as_of;
  // owner 2026-10-23: when the tool was last updated (the morning run's build time), in the viewer's own clock
  (function(){ const g=D.generated_utc? new Date(D.generated_utc) : null; if(!g||isNaN(g)) return;
    const loc=g.toLocaleString(undefined,{month:"short",day:"numeric",hour:"numeric",minute:"2-digit"});
    const tz=(Intl.DateTimeFormat().resolvedOptions().timeZone||"").split("/").pop().replace("_"," ");
    $("#hstamp").textContent="Updated "+loc+(tz?" ("+tz+")":""); $("#hstamp").title="generated "+D.generated_utc; })();
  const runs="avg of 2 runs × "+b.seasons.toLocaleString()+" seasons", BS=D.matchup.by_seed;
  const tiles=h("div",{class:"tiles"},
    // owner 2026-10-22 ("Live + pre-week"): the ledger's figure is frozen before the week (so it can be graded) and is
    // labelled so; the live tile beside it reads this morning's week card
    h("div",{class:"tile"},h("div",{class:"v"},pct(BS?avg2(Object.values(BS).map(x=>x.p_win)):null)),
      h("div",{class:"l"},"week "+b.week+" pre-week forecast"),
      h("div",{class:"e"},BS?(D.matchup.recorded_at?"recorded "+D.matchup.recorded_at.slice(0,10)+" · ":"recorded before the week · ")+"avg of 2 runs":"")),
    liveTile(D.week_matchup, b.week),
    h("div",{class:"tile"},h("div",{class:"v"},f1(avg2(Object.values(b.title)))+"%"),h("div",{class:"l"},"title odds"),h("div",{class:"e"},runs)),
    h("div",{class:"tile"},h("div",{class:"v"},f1(avg2(Object.values(b.playoffs)))+"%"),h("div",{class:"l"},"playoffs"),h("div",{class:"e"},runs)));
  const catRows = BS? Object.keys(Object.values(BS)[0].cat_p).map(c=>[c, avg2(Object.values(BS).map(x=>x.cat_p[c]))]) : [];
  const catTbl = catRows.length? h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{},"category"),h("th",{class:"num"},"P(win cat)"),h("th",{},"")),
      catRows.map(([c,v])=>h("tr",{},h("td",{},c),h("td",{class:"num"},pct(v)),
        h("td",{},h("span",{class:"bar "+(v>=0.5?"pos":"neg")},h("i",{style:"width:"+Math.round(Math.abs(v-0.5)*160)+"px"}))))))) : h("div",{class:"zero"},"No matchup record yet.");
  const mb=matchupBoard(); if(mb) p.append(mb);
  const fn=faNotice(); if(fn) p.append(fn);
  p.append(weekCard());
  const dc=decisionCard(); if(dc) p.append(dc);
  if(!swapCard.has) p.append(swapCard.card);
  p.append(
    h("div",{class:"cols"},
      h("div",{class:"card span2"},h("h2",{},"Odds"),tiles,ilReturn(b.il_return),(b.method&&b.method.line)?h("p",{class:"note"},b.method.line):null,noteMore("Model bands: "+((D.band_stale||{}).status==="STALE"?"STALE, ":"")+((D.bands||[]).length?(D.bands||[]).map(b=>b.name.split(".").pop()+(b.tier!=="FRAGILE"?" ("+b.tier+", the largest)":"")+" "+b.variants.map(v=>v.shift).join("/")).join(" · ")+" title pts":"no FRAGILE constant"),
        "Structural band ("+D.band_config+"): "+bandLine())),
      h("div",{class:"card"},h("h2",{},"Lineup"),h("div",{class:"tablebox"},h("table",{},
        lineupRows().map(([slot,name])=>h("tr",{},h("td",{},h("span",{class:"chip"},slot)),h("td",{},name,goneChip(name)))))),
        benchNames().length?h("p",{class:"note"},"Bench: "+benchNames().join(", ")):null),
      h("div",{class:"card"},h("h2",{},"Today's games"),
        (D.today_now||b.today).length? h("div",{class:"tablebox"},h("table",{},
          h("tr",{},h("th",{},"player"),h("th",{},"game"),h("th",{},"status"),h("th",{class:"num"},"avail"),h("th",{class:"num"},"left/wk")),
          (D.today_now||b.today).map(([pl,tm,g,st0,av0,left])=>{ const N=(D.avail_now||{})[pl], st=N?N.code:st0, av=N?N.availability:av0; return h("tr",{},h("td",{},pl+" ("+tm+")",goneChip(pl)),h("td",{},g),h("td",{},statusChip(st)||"—"),h("td",{class:"num"},f2(av)),h("td",{class:"num"},String(left))); }))) : h("div",{class:"zero"},"No games today."),
        ),
      h("div",{class:"card span2"},h("h2",{},"Week "+b.week+" categories (recorded before the week)"),catTbl)));
})();

// ---- Trade Analyzer + Free-Agent Adder (owner 2026-10-19: two tabs; z screen, stated defaults D-SD-1) ----
const BOARD=D.board.board, BYNAME={}; BOARD.forEach(r=>BYNAME[r.name]=r);
const MINE=BOARD.filter(r=>r.mine);
function howItWorks(){ return h("details",{class:"card how"},h("summary",{},"How this screen works"),
  h("p",{class:"note"},"Per-category z-scores come from today's board (the same vectors the rankings sum; the turnover column already credits low turnovers). Gains are the incoming players' z minus the outgoing players' z, tiered low (<"+C.tier_low+"), medium (<"+C.tier_high+"), high (≥"+C.tier_high+"). The verdict is the net z against ±"+C.verdict_edge+" (strong at ±"+C.verdict_strong+") — "+C.thresholds_note+". For the 10,000-season title-odds verdict on a specific move, ask Claude in session.")); }
// owner 2026-10-29: a pick rebuilds its card, and each pick list (.plist, its own 230px scroll box) came back at its
// top; the rebuild puts every list in the card, and the window, back where they were
function keepScroll(root, rebuild){ const x=window.scrollX, y=window.scrollY, tops=[...root.querySelectorAll(".plist")].map(e=>e.scrollTop);
  rebuild(); root.querySelectorAll(".plist").forEach((e,i)=>{ if(i<tops.length) e.scrollTop=tops[i]; }); window.scrollTo(x,y); }
function keepTyping(inp, rerender){ const had=document.activeElement===inp, a=inp.selectionStart, b=inp.selectionEnd; rerender();
  if(had){ inp.focus(); try{ inp.setSelectionRange(a,b); }catch(e){} } }
/* Build strip (owner 2026-10-20): each team's per-category z totals over its ACTIVE on-board roster (IL counts 0,
   owner rule D-IS-8); your rank = 1 + teams strictly higher. A picked move re-totals the rosters it touches. */
function activeNames(team, delta, withIL){ const R=D.league.rosters[team]||{players:[],il:[]}; const il=new Set(R.il||[]);
  let ns=withIL? R.players.slice() : R.players.filter(n=>!il.has(n));
  if(delta){ ns=ns.filter(n=>!delta.out.has(n)); delta.inc.forEach(n=>{ if(ns.indexOf(n)<0) ns.push(n); }); }
  return ns; }
function catTotals(names){ const t={}; CATS.forEach(c=>t[c]=0);
  names.forEach(n=>{ const r=BYNAME[n]; if(r) CATS.forEach(c=>{ t[c]+=r.z[c]; }); }); return t; }
function leagueRanks(deltas, withIL){ const teams=Object.keys(D.league.rosters); const tot={};
  teams.forEach(t=>{ tot[t]=catTotals(activeNames(t, deltas&&deltas[t], withIL)); });
  const mine=tot[D.my_team], ranks={};
  CATS.forEach(c=>{ ranks[c]=1; teams.forEach(t=>{ if(t!==D.my_team && tot[t][c]>mine[c]) ranks[c]++; }); });
  return ranks; }
const RANKS0=leagueRanks(null), NTEAMS=Object.keys(D.league.rosters).length;
/* owner 2026-11-12 (council verdict, "My build" at full health): the same ranks with every team's IL players counted as
   active (those on the board; a held player counts nothing either way), before any cuts to make room, so a category that is weak only because someone is hurt can be told from a
   lasting one. Display only; the build strip keeps the owner's IL-counts-0 rule (D-IS-8). */
const RANKS_FH=leagueRanks(null,true), ANY_IL=Object.values(D.league.rosters).some(R=>(R.il||[]).length>0);
/* owner 2026-11-12 ("Punt-aware build view", then "have punt chips drive the trade analyzer as well"): one set of
   switched-off categories shared by the Board's fit column and the Trade Analyzer / Free Agents verdicts. Display only. */
const PUNT_OFF=new Set(), puntSubs=[], PUNT_WEAK=Math.max(NTEAMS-((D.punt||{}).weak_rank_from||3)+1, Math.ceil(NTEAMS/2)+1);
function puntSet(f){ f(PUNT_OFF); puntSubs.forEach(g=>g()); }
function puntChips(pfx){ return h("div",{id:pfx+"-punt",class:"mode",style:"flex-wrap:wrap"},
  CATS.map(c=>h("button",{"aria-pressed":PUNT_OFF.has(c)?"false":"true","data-cat":c,title:(PUNT_OFF.has(c)?"Left out of":"Counted in")+" the fit value and the verdict",
    onclick:()=>puntSet(o=>{ o.has(c)? o.delete(c) : o.add(c); })},c==="TOV"?"TO":c)),
  h("button",{id:pfx+"-mybuild",class:"resetbtn",title:"Leave out the categories where your team ranks "+PUNT_WEAK+"th or worse of "+NTEAMS,
    onclick:()=>puntSet(o=>{ o.clear(); CATS.forEach(c=>{ if(RANKS0[c]>=PUNT_WEAK) o.add(c); }); })},"My build"),
  ANY_IL? h("button",{id:pfx+"-fullhealth",class:"resetbtn",title:"Leave out the categories where your team would rank "+PUNT_WEAK+"th or worse of "+NTEAMS+" with every team's IL players counted as active",
    onclick:()=>puntSet(o=>{ o.clear(); CATS.forEach(c=>{ if(RANKS_FH[c]>=PUNT_WEAK) o.add(c); }); })},"Full health") : null,
  h("button",{id:pfx+"-allcats",class:"resetbtn",onclick:()=>puntSet(o=>o.clear())},"All nine")); }
function buildStrip(id, deltas, active){ const after=active? leagueRanks(deltas) : null;
  return h("div",{id:id},h("h2",{},"Your build — rank 1–"+NTEAMS+" vs the league"),
    h("div",{class:"build"},CATS.map(c=>{ const b=RANKS0[c], a=after? after[c] : null, moved=(a!==null&&a!==b);
      /* owner 2026-10-20: heat by rank — blue excellent, grey mid-pack, red worst (Draft Deck's grading);
         colored by the after-rank when a move is picked */
      const shown=(a===null? b : a), mid=(NTEAMS+1)/2, hi=Math.round(Math.abs(mid-shown)/(mid-1)*45);
      return h("span",{class:"bchip"+(moved?(a<b?" up":" down"):""),
        style:"background:color-mix(in srgb, var(--"+(shown<mid?"pos":"neg")+") "+hi+"%, var(--chip))",
        title:c+": rank "+shown+" of "+NTEAMS+(moved?" (was "+b+")":"")},
        h("span",{class:"bn"},c==="TOV"?"TO↑":c),
        h("span",{class:"br"},moved? b+"→"+a : String(a===null?b:a))); })),
    noteMore((active? "Before → after the picked move · " : "")+"IL counts 0 · z screen, not the simulator",
      (active? "Before → after the picked move; summed board z per category, ranked against the other "+(NTEAMS-1)+" teams. "
      : "Current build; picking a move shows before → after. ")
      +"IL players count 0 (owner rule D-IS-8) · z screen only — not the simulator."));
}
// owner 2026-10-20 (Strus on IL "not showing up"): my rostered players held off the board, named under my list
function myHeld(){ const ob=(D.league.rosters[D.my_team]||{}).off_board||[];
  return ob.length? h("p",{class:"note"},"You also roster, off the board (held, no z line): "+ob.join(", ")) : null; }
// owner 2026-10-26: my roster's positional breakdown, as the Draft Deck's roster header — eligibility counts on top,
// each player once per family (G = PG/SG, F = SF/PF) beneath; counted at build time (D.league.my_positions), not here
// owner 2026-10-26: my roster's positional breakdown, as the Draft Deck's roster header — eligibility counts on top,
// each player once per family (G = PG/SG, F = SF/PF) beneath; counted at build time (D.league.my_positions). With a
// picked move (owner 2026-10-26, item 3) each count reads before→after: the dropped and added players' board pos,
// which is Yahoo's eligibility (equal for 14/14 rostered and 87/87 board free agents on 10/26)
const POSFAM={G:["PG","SG"],F:["SF","PF"],C:["C"]};
function myPositions(drop,add){ const P=D.league.my_positions; if(!P) return null;
  const pos={...P.positions}, fam={...P.families};
  const toks=(n)=>{ const r=BYNAME[n]; return r&&r.pos? r.pos.split(",").map(x=>x.trim()).filter(x=>x in pos) : []; };
  const shift=(n,d)=>{ const t=toks(n); t.forEach(k=>{pos[k]+=d;}); Object.keys(fam).forEach(f=>{ if(t.some(k=>POSFAM[f].includes(k))) fam[f]+=d; }); };
  (drop||[]).forEach(n=>shift(n,-1)); (add||[]).forEach(n=>shift(n,+1));
  const cell=(a,b)=>a===b? "("+a+")" : "("+a+"→"+b+")";
  const row=(keys,base,now)=>h("div",{class:"posrow"},keys.map(k=>h("span",{class:"poschip"+(base[k]!==now[k]?" moved":"")},h("b",{},k),h("span",{},cell(base[k],now[k])))));
  return h("div",{id:"fa-positions",class:"positions",title:"Your positions: "+P.rostered+" rostered"+(P.il?" incl. "+P.il+" IL":"")+". Top: every position each player is eligible for; below: each player once per family. A picked move shows before→after."},
    row(["PG","SG","SF","PF","C"],P.positions,pos),
    h("hr",{}),
    row(["G","F","C"],P.families,fam)); }
function myField(){ return h("div",{class:"field static",title:T(D.my_team)},T(D.my_team)+" · "+MINE.length+" on the board"); }
function pickList(rows, set, rerender, empty, extra){ return h("div",{class:"plist"}, rows.length? rows.map(r=>h("label",{},
  h("input",{type:"checkbox",...(set.has(r.name)?{checked:""}:{}),onchange:(e)=>{e.target.checked?set.add(r.name):set.delete(r.name);rerender();}}),
  r.name+" · "+r.pos+" · "+r.team+" · z ",zv(r.z_adj),extra?extra(r):null)) : h("div",{class:"zero"},empty)); }
// owner 2026-11-06 ("when I select 2 players, have their SEASON TOTAL stats displayed side by side ... add FG%, FT%, and 3PM"):
// with exactly two players picked across both lists, their season totals from the box scores (form record, totals /
// fg / ft, regular season, DNPs excluded), the better figure marked (turnovers: fewer). Read-only from the record.
function seasonCompare(names){ if(names.length!==2) return null;
  const FM={}; ((D.form&&D.form.rows)||[]).forEach(r=>{FM[r.name]=r;});
  const A=FM[names[0]], B=FM[names[1]];
  const tot=(r,k)=> r&&r.totals&&k in r.totals? r.totals[k] : (r&&r.per_game&&k in r.per_game&&r.games? Math.round(r.per_game[k]*r.games) : null);
  const card=h("div",{class:"card",id:"season-compare"},h("h2",{},"Season totals — "+names[0]+" vs "+names[1]),
    noteMore("Regular-season box scores to date (DNPs excluded); the better figure is marked, fewer turnovers being better.",
      "Totals from the morning's form record (form_board.py: data/actuals, the same games the season lines blend in). FG% and FT% are made/attempted over the season; a player with no box line yet shows no figures."));
  if(!A||!B||!A.games||!B.games){ card.append(h("div",{class:"zero"},"No box scores yet for "+(!A||!A.games? names[0] : names[1])+".")); return card; }
  const rows=[["FG%",A.fg,B.fg,"pct"],["FT%",A.ft,B.ft,"pct"],["3PM",tot(A,"tpm"),tot(B,"tpm"),"hi"],["PTS",tot(A,"pts"),tot(B,"pts"),"hi"],["REB",tot(A,"reb"),tot(B,"reb"),"hi"],
    ["AST",tot(A,"ast"),tot(B,"ast"),"hi"],["ST",tot(A,"stl"),tot(B,"stl"),"hi"],["BLK",tot(A,"blk"),tot(B,"blk"),"hi"],["TO",tot(A,"tov"),tot(B,"tov"),"lo"]];
  const val=(x,kind)=> kind==="pct"? (x&&x.pct!=null? x.pct : null) : x;
  const txt=(x,kind)=> kind==="pct"? (x&&x.pct!=null? (x.pct*100).toFixed(1)+"% ("+x.made+"/"+x.att+")" : "–") : (x==null? "–" : String(x));
  const t=h("table",{class:"lg cmp2"},h("tr",{},h("th",{},"season"),h("th",{class:"num"},names[0]),h("th",{class:"num"},names[1])));
  t.append(h("tr",{},h("td",{},"games · min/g"),h("td",{class:"num"},A.games+" · "+(A.mpg==null?"–":A.mpg.toFixed(1))),h("td",{class:"num"},B.games+" · "+(B.mpg==null?"–":B.mpg.toFixed(1)))));
  rows.forEach(([c,a,b,kind])=>{ const va=val(a,kind), vb=val(b,kind); let wa=false, wb=false;
    if(va!=null&&vb!=null&&va!==vb){ const aBetter = kind==="lo"? va<vb : va>vb; wa=aBetter; wb=!aBetter; }
    t.append(h("tr",{},h("td",{},c),h("td",{class:"num"+(wa?" best":"")},h("span",{},txt(a,kind))),h("td",{class:"num"+(wb?" best":"")},h("span",{},txt(b,kind))))); });
  card.append(h("div",{class:"tablebox"},t)); return card; }
function scoreBlock(inRows, outRows, noun){ noun=noun||"SCREEN";
  if(!(inRows.length||outRows.length)) return h("p",{class:"zero"},"Pick players on both sides to score a move.");
  const m=swapMath(inRows,outRows,CATS), offs=CATS.filter(c=>PUNT_OFF.has(c)), all9=m.net;
  if(offs.length) m.net=swapMath(inRows,outRows,CATS.filter(c=>!PUNT_OFF.has(c))).net;   // the verdict counts the categories still on
  return h("div",{},
    h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{},"category"),h("th",{class:"num"},"Δz"),h("th",{},"size"),h("th",{},"")),
      CATS.map(c=>h("tr",{...(PUNT_OFF.has(c)?{class:"puntoff",style:"opacity:.35",title:"Left out of the verdict"}:{})},h("td",{},c),h("td",{class:"num"},zv(m.d[c],true)),h("td",{},tier(m.d[c],C.tier_low,C.tier_high)),
        h("td",{},h("span",{class:"bar "+(m.d[c]>=0?"pos":"neg")},h("i",{style:"width:"+Math.min(120,Math.round(Math.abs(m.d[c])*40))+"px"}))))))),
    h("p",{},h("span",{class:"verdict "+(m.net>=C.verdict_edge?"pos":(m.net<=-C.verdict_edge?"neg":"even"))},
      (m.net>=C.verdict_strong?"STRONG FAVORABLE "+noun:m.net>=C.verdict_edge?"FAVORABLE "+noun:m.net<=-C.verdict_strong?"STRONG UNFAVORABLE "+noun:m.net<=-C.verdict_edge?"UNFAVORABLE "+noun:"ABOUT EVEN")),
      " ",h("span",{class:"note"},(offs.length?"fit net Δz ":"net Δz "),zv(m.net,true),
        ...(offs.length? [" without "+offs.map(c=>c==="TOV"?"TO":c).join(", ")+" (all nine: ",zv(all9,true),")"] : []),
        " · in "+inRows.length+" / out "+outRows.length+" · z screen only — not the simulator")),
    (inRows.length!==outRows.length)? h("p",{class:"note"},"Unequal player counts: the net also prices the empty or extra roster spot at z 0; judge accordingly."):null);
}
(function(){ const p=$("#pane-trade"); const teams=Object.keys(D.league.rosters).filter(t=>t!==D.my_team).sort();
  let team=teams[0]; const out=new Set(), inc=new Set(); const root=h("div",{class:"card"}); p.append(root, howItWorks());
  function render(){ const R=D.league.rosters[team]||{players:[],off_board:[]};
    const theirs=R.players.map(n=>BYNAME[n]).filter(Boolean).sort((a,b)=>a.rank-b.rank);
    inc.forEach(n=>{ if(!R.players.includes(n)) inc.delete(n); });
    keepScroll(root,()=>root.replaceChildren(
      h("div",{class:"h2row"},h("h2",{},"Trade Analyzer"),
        h("button",{id:"tr-reset",class:"resetbtn",onclick:()=>{out.clear();inc.clear();render();}},"Reset")),
      noteMore("Fit for your build: switch a category off to leave it out of the verdict",
        "The same switches as the Board. With one or more off, the verdict below counts only the categories still on and says which were left out, with the all-nine figure beside it. The category table still shows all nine; the left-out rows are dimmed."),
      puntChips("tr"),
      h("div",{class:"pick"},
        h("div",{},h("h2",{},"I send"),myField(),pickList(MINE,out,render,"No players of yours on the board."),myHeld()),
        h("div",{},h("h2",{},"I receive"),
          h("select",{id:"tr-team",class:"field",onchange:(e)=>{team=e.target.value;inc.clear();render();}},teams.map(t=>h("option",{value:t,...(t===team?{selected:""}:{})},T(t)))),
          pickList(theirs,inc,render,"No board rows on this roster."))),
      ...(R.off_board.length? [h("p",{class:"note"},T(team)+" also rosters, off the board (held, no z line): "+R.off_board.join(", "))] : []),
      buildStrip("tr-build",{[D.my_team]:{out:out,inc:inc},[team]:{out:inc,inc:out}},inc.size||out.size),
      ...[seasonCompare([...out,...inc])].filter(Boolean),
      scoreBlock([...inc].map(n=>BYNAME[n]),[...out].map(n=>BYNAME[n]),"TRADE")));
  }
  puntSubs.push(render); render();
})();
// owner 2026-11-12 (card: "Trending-up screen"): free agents whose last 3 games run above the games before them in
// minutes, from the morning's form record (form_board.py), with usage beside it. Display only; nothing ranks or
// simulates on it. Council verdict the same evening: a usage rise alone no longer lists a player. Backtest on box scores
// 10-20 to 11-11, missed team games counted as zero: 160 usage-only flags gained +0.2 minutes (95% -1.0 to +1.3) and
// -0.1 points (-0.9 to +0.6) per team game over the next three against unflagged players, and appeared in fewer of
// them; the 71 minutes flags with five later games ran 16 minutes before, 25 in the flagged three, 24 and 23 after.
// Script and output: report/after-reports/followups-2026-11-12/trend_backtest.py, .txt.
function trendingCard(){ const F=D.form; if(!F||!F.rows) return null;
  const M=F.method||{}, up=F.rows.filter(r=>r.fa&&r.trend==="up");
  const dm=(r)=>(r.last3_mpg==null||r.prior_mpg==null)?-99:r.last3_mpg-r.prior_mpg;
  up.sort((x,y)=>dm(y)-dm(x));
  const card=h("div",{class:"card",id:"fa-trending"},h("h2",{},"Trending up — free agents"),
    noteMore("Last 3 games against the games before them · box scores through "+((F.window||[])[1]||"—"),
      "A free agent is listed when his minutes are up "+M.trend_min+" or more over his last 3 games against his earlier games (from "+M.trend_min_games+" games played). Usage is shown beside it: the share of his team's possessions he uses while on the floor (shots, free-throw trips and turnovers)"+(M.usg_trend_min==null?"":", marked ▲ when it is up "+M.usg_trend_min+" points or more")+". A usage rise alone does not list a player: through 11 November, players flagged on usage only gained no minutes or points over their team's next three games. A minutes rise has tended to last. This is a list to look at, not a recommendation: nothing here is ranked by value or simulated."));
  if(!up.length){ card.append(h("p",{class:"zero"},"No free agent is trending up on these thresholds today.")); return card; }
  const ar=(t)=>t==="up"?"▲ ":"";
  card.append(h("div",{class:"tablebox"},h("table",{},
    h("tr",{},h("th",{},"player"),h("th",{class:"num"},"games"),h("th",{class:"num"},"minutes: last 3"),h("th",{class:"num"},"before"),
      h("th",{class:"num"},"usage: last 3"),h("th",{class:"num"},"before"),h("th",{},"status")),
    up.map(r=>h("tr",{},h("td",{},r.name+" · "+(r.nba||"—")),h("td",{class:"num"},String(r.games)),
      h("td",{class:"num"},ar(r.trend)+f1(r.last3_mpg)),h("td",{class:"num"},f1(r.prior_mpg)),
      h("td",{class:"num"},ar(r.usg_trend)+(r.last3_usg==null?"—":f1(r.last3_usg)+"%")),h("td",{class:"num"},r.prior_usg==null?"—":f1(r.prior_usg)+"%"),
      h("td",{},r.status||"")))))); return card; }
// ---- role watch (owner 2026-11-17, card "Add to the Waivers tab"; that tab was removed on 2026-10-19, so the Free Agents
// tab carries it): the brief's two display lists (role_watch.py, brief key role_watch). Starts watch: players on no
// roster who started their last games. Hold check: the owner's recent pickups and the players the day's pairs name as
// a drop. The page draws what the brief recorded and derives nothing; a brief without the key draws no card.
function rwLine(r){ if(!r.line) return "no game this season"; const x=r.line;
  return "last "+r.games+": "+r.minutes.join("/")+" min, "+r.starts+" start"+(r.starts===1?"":"s")+" · "+x.pts+" pts, "+x.reb+" reb, "+x.ast+" ast, "+x.stl+" stl, "+x.blk+" blk, "+x.tpm+" 3s, "+x.tov+" to"; }
function startsWatchCard(){ const W=D.brief.role_watch; if(!W) return null;
  const card=h("div",{class:"card",id:"fa-starts"},h("h2",{},"Starts watch — free players"));
  if(W.error){ card.append(h("p",{class:"zero"},"Not available today ("+W.error+").")); return card; }
  const R=W.rule||{}, rows=W.starts_watch||[], isNews=(r)=>r.new||r.dropped, news=rows.filter(isNews);
  const shown=news.concat(rows.filter(r=>!isNews(r)).slice(0,Math.max(0,(R.shown||0)-news.length)));
  card.append(noteMore("Started the last "+R.start_run+" games · box scores through "+((W.box_scores||[])[1]||"—")+" · "+rows.length+" on the list"+(shown.length<rows.length?", "+shown.length+" shown":""),
    "A player on no roster is listed when he started each of his last "+R.start_run+" games, the last of them within "+R.stale_days+" days. New runs and players a team dropped in the last "+R.dropped_days+" days come first, then the rest by minutes. A list to judge, not a pick: in the audit of 17 November about half of such names did not go on to play at roster level. Nothing here is ranked by value or simulated."));
  if(!rows.length){ card.append(h("p",{class:"zero"},"No free player has started his last "+R.start_run+" games.")); return card; }
  const note=(r)=>[r.new?"new run":null, r.dropped?"dropped "+day(r.dropped.day)+" by "+r.dropped.team:null, r.pooled?null:"no line in the pool",
    r.status?"ESPN: "+r.status.status:null].filter(Boolean).join(" · ");
  card.append(h("div",{class:"tablebox"},h("table",{},
    h("tr",{},h("th",{},"player"),h("th",{class:"num"},"starts in a row"),h("th",{},"last 3 games"),h("th",{},"note")),
    shown.map(r=>h("tr",{},h("td",{},r.player+" · "+(r.team||"—")),h("td",{class:"num"},String(r.starts_in_a_row)),
      h("td",{style:"white-space:normal;min-width:15em"},rwLine(r)),h("td",{style:"white-space:normal;min-width:9em"},note(r))))))); return card; }
function holdCheckCard(){ const W=D.brief.role_watch; if(!W) return null;
  const card=h("div",{class:"card",id:"fa-hold"},h("h2",{},"Hold check — before you drop"));
  if(W.error){ card.append(h("p",{class:"zero"},"Not available today ("+W.error+").")); return card; }
  const R=W.rule||{}, rows=W.hold_check||[];
  card.append(noteMore("Your players added in the last "+R.hold_days+" days, or named as a drop this morning",
    "Each line is the player's last three games. \"Not played since the add\" means there is nothing to judge him on yet. \"Hold?\" means he started his last "+R.start_run+" games (or his only game): a free player with that run would be on the starts watch. A question, not an instruction: nothing here is ranked by value or simulated."));
  if(!rows.length){ card.append(h("p",{class:"zero"},"None of your active players was added in the last "+R.hold_days+" days or is named as a drop today.")); return card; }
  const verdict=(r)=> r.unjudged? h("span",{class:"chip"},"not played since the add") : r.hold? h("span",{class:"chip warn"},"Hold?") : h("span",{},"no start run");
  const why=(r)=>r.why.map(w=>w.startsWith("added ")?"added "+day(w.slice(6)):w).join(" · ")+(r.added?" · "+r.games_since_add+" game"+(r.games_since_add===1?"":"s")+" since":"");
  card.append(h("div",{class:"tablebox"},h("table",{},
    h("tr",{},h("th",{},"player"),h("th",{},"why he is here"),h("th",{},"last 3 games"),h("th",{},"read")),
    rows.map(r=>h("tr",{},h("td",{},r.player),h("td",{style:"white-space:normal;min-width:9em"},why(r)),h("td",{style:"white-space:normal;min-width:15em"},rwLine(r)),h("td",{},verdict(r))))))); return card; }
(function(){ const p=$("#pane-fa"); let search=""; const drop=new Set(), add=new Set(); const root=h("div",{class:"card"}); p.append(root, ...[trendingCard(), startsWatchCard(), holdCheckCard()].filter(Boolean), howItWorks());
  const inp=h("input",{type:"search",id:"fa-search",class:"field",placeholder:"Search free agents",oninput:()=>{search=inp.value; keepTyping(inp,render);}});
  // owner 2026-11-06 ("remove this and make it zscore season outlook ... so that the player fields are equal"): the list
  // is season z only — no sort control, no this-week or minutes notes on the rows (the Week tab and the Today tab's
  // "This week's adds" keep the matchup figures; the Movers tab keeps the minutes); the status and waiver chips stay.
  // Supersedes the 2026-10-22 week sort and the 2026-10-23 minutes note on this tab.
  // owner 2026-10-28 (item 4): the day's status beside each row, as the brief's waiver gate reads it
  const FS=D.fa_status, SRC={yahoo:"Yahoo",espn:"ESPN"};
  const stat=(r)=>{ const s=FS&&FS.by[r.name]; if(!s) return null;
    const out=["O","NA","Out"].includes(s.code), cls=out?(s.short_out?"warn":"crit"):(s.code==="P"?"ok":"warn");
    // the return date only on an Out: ESPN dates a day-to-day player's return as today
    return h("span",{}," · ",h("span",{class:"chip "+cls},s.code+" ("+SRC[s.source]+")"+(out&&s.return_date?", earliest return "+s.return_date.slice(0,10):""))); };
  const wk=(r)=>h("span",{},stat(r),waiverChip(r.name));
  // owner 2026-11-06 ("sink out to the bottom"): a player the day's status file calls Out (O / NA / Out) sits below
  // every available one; z order holds within each group; with no status pinned nothing sinks
  const isOut=(r)=>{ const s=FS&&FS.by[r.name]; return !!(s&&["O","NA","Out"].includes(s.code)); };
  function render(){ let pool=BOARD.filter(r=>r.fa && (!search || r.name.toLowerCase().includes(search.toLowerCase())))
      .sort((a,b)=>(isOut(a)-isOut(b)) || (b.z_adj-a.z_adj));  // owner 2026-10-20: free agents by z, descending; 2026-11-06: Out last
    pool=pool.slice(0,60);
    keepScroll(root,()=>root.replaceChildren(
      h("div",{class:"h2row"},h("h2",{},"Free-Agent Adder"),myPositions([...drop],[...add]),
        h("button",{id:"fa-reset",class:"resetbtn",onclick:()=>{drop.clear();add.clear();search="";inp.value="";render();}},"Reset")),
      h("div",{class:"pick"},
        h("div",{},h("h2",{},"I drop"),myField(),pickList(MINE,drop,render,"No players of yours on the board."),myHeld()),
        h("div",{},h("h2",{},"I add"),
          inp,
          pickList(pool,add,render,"No free agents match.",wk))),
      buildStrip("fa-build",{[D.my_team]:{out:drop,inc:add}},add.size||drop.size),
      ...[seasonCompare([...drop,...add])].filter(Boolean),
      scoreBlock([...add].map(n=>BYNAME[n]),[...drop].map(n=>BYNAME[n]))));
  }
  puntSubs.push(render); render();
})();

// ---- Board ----
(function(){ const p=$("#pane-board"); const rows=D.board.board.slice();
  let key="rank", asc=true, q="", fa=false, pos="";
  let ca=null, cb=null;
  // owner 2026-11-13 ("add the multi-category filter ability like on the Draft Deck tool"): a category header click
  // stacks it into a lens of up to 3, ranked by the selected categories' combined z (the plain sum of the z shown in
  // the table); a re-click drills into one (combined as the tie-break); × or Reset removes; any other header, or a
  // change to the build switches, clears it. Display only: # and z adj never change.
  let lens=[], drill=null, capWarn=false;
  const lensSum=(r)=>lens.reduce((t,c)=>t+r.z[c],0);
  const catBox=h("div",{id:"bd-cats",class:"pick",style:"flex-wrap:wrap;align-items:center"});
  function lensRender(){ catBox.replaceChildren();
    if(!lens.length){ catBox.style.display="none"; capWarn=false; return; }
    catBox.style.display="";
    catBox.append(h("span",{class:"note"},"Category lens"),
      ...lens.map(c=>h("button",{class:"catchip"+(c===drill?" drilled":""),"data-cat":c,title:(c===drill?"Ranked by "+c+" alone. ":"")+"Click to remove "+c+" from the lens",
        onclick:()=>{ lens=lens.filter(k=>k!==c); if(drill===c) drill=null; lensRender(); render(); }},c==="TOV"?"TO":c,h("span",{class:"x"},"×"))),
      h("span",{class:"small note"+(capWarn?" capwarn":"")}, capWarn? "3-category limit: remove one with its × or Reset before adding another"
        : drill? "Ranked by "+(drill==="TOV"?"TO":drill)+" alone; click its header again for the combined z"
        : "Ranked by the combined z of "+(lens.length<3?"these categories; click up to 3 headers":"these 3 categories")+"; click a selected header to rank by it alone"));
    capWarn=false; }
  function lensClick(c){ if(lens.includes(c)){ drill= drill===c? null : c; }
    else if(lens.length>=3){ capWarn=true; }
    else { lens.push(c); }
    lensRender(); render(); }
  // owner 2026-11-12 ("Punt-aware build view"): categories switched off leave every player's sum; the same availability
  // rule as the board's z adj (GP/82 + (1-GP/82) x stream_r on a positive sum). Display only: rank and z adj never change.
  const off=PUNT_OFF, PR=(D.punt||{}).stream_r, WEAK=PUNT_WEAK;
  const fit=(r)=>{ let t=0; CATS.forEach(c=>{ if(!off.has(c)) t+=r.z[c]; }); const g=(r.gp||0)/82;
    return t>0&&PR!=null? t*(g+(1-g)*PR) : t; };
  const chips=h("div",{});
  function chipRender(){ chips.replaceChildren(puntChips("bd")); }
  function pick(){ if(off.size){ key="fit"; asc=false; } else if(key==="fit"){ key="rank"; asc=true; } lens=[]; drill=null; lensRender(); chipRender(); render(); }
  puntSubs.push(pick);
  const box=h("div",{class:"card"}), cmp=h("div",{class:"card"});
  p.append(box,cmp);
  // owner 2026-10-20: the search box and filter are built once (rebuilding them on each keystroke dropped focus);
  // render() replaces only the table holder
  const inp=h("input",{type:"search",id:"bd-q",placeholder:"Search player or team",oninput:(e)=>{q=e.target.value;render();}});
  const faBox=h("input",{type:"checkbox",id:"bd-fa",onchange:(e)=>{fa=e.target.checked;render();}});
  const tbl=h("div",{});
  // owner 2026-11-20 ("give me the option to also filter by POSITION ... PG, SG, G, SF, PF, F, C"; card "Build it,
  // display-only"), then the same day "can you make it a drop down select, like the Draft deck tool?": one select with
  // the Draft deck's list (deck docs/draft-deck.html #bestPos). G is PG or SG and F is SF or PF, the league's slots
  // (hoops.POSITIONAL_SLOTS); G/F and F/C are the dual-eligible players (a guard and a forward spot; a forward spot and
  // center). Eligibility is the pos column (Yahoo's). Display only: # and z adj keep their overall values.
  const POS=[["","All"],["PG","PG"],["SG","SG"],["G","G"],["SF","SF"],["PF","PF"],["F","F"],["G+F","G/F"],["F+C","F/C"],["C","C"]];
  const POSMAP={G:["PG","SG"],F:["SF","PF"]}, POSDUAL={"G+F":["G","F"],"F+C":["F","C"]},
    POSSAID={G:"G (PG or SG)",F:"F (SF or PF)","G+F":"G/F (a guard spot and a forward spot)","F+C":"F/C (a forward spot and center)"};
  const posHas=(e,k)=>(POSMAP[k]||[k]).some(x=>e.includes(x));
  const posOk=(r)=>{ if(!pos) return true; const e=String(r.pos||"").split(",").map(x=>x.trim());
    return POSDUAL[pos]? POSDUAL[pos].every(k=>posHas(e,k)) : posHas(e,pos); };
  const posSel=h("select",{id:"bd-pos",title:"Show only players eligible at one position. The # and z adj columns keep their overall values.",
    onchange:(e)=>{ pos=e.target.value; posRender(); render(); }}, POS.map(([v,l])=>h("option",{value:v},l)));
  const posNote=h("div",{class:"small note",id:"bd-pos-n",style:"margin:6px 0 10px"});
  function posRender(){ posSel.value=pos;
    posNote.textContent= pos? rows.filter(posOk).length+" of "+rows.length+" players are eligible at "+(POSSAID[pos]||pos) : "";
    posNote.style.display= pos? "" : "none"; }
  box.append(h("div",{class:"h2row"},h("h2",{},"Season board — "+rows.length+" ranked players"),
      h("button",{id:"bd-reset",class:"resetbtn",onclick:()=>{q="";inp.value="";fa=false;faBox.checked=false;pos="";posRender();key="rank";asc=true;ca=null;cb=null;lens=[];drill=null;lensRender();puntSet(o=>o.clear());}},"Reset")),
    noteMore("Season lines blended with games so far ("+D.season_lines.players_with_games+" players) · "+(D.board.held.length? D.board.held.length+" held off the board" : "none held off the board"),
      D.board.held.length? "Held off the board: "+D.board.held.join(", ")+"." : null),
    h("div",{class:"pick"},h("div",{style:"flex-direction:row;align-items:center;gap:10px"},
        h("label",{class:"note",style:"display:flex;align-items:center;gap:6px;flex:0 0 auto"},"Pos",posSel),h("div",{style:"flex:1;min-width:0"},inp)),
      h("label",{style:"display:flex;align-items:center;gap:6px"},faBox,"free agents only")),
    posNote,
    noteMore("Fit for your build: switch a category off to leave it out of every player's value",
      "A category you are conceding should not count for or against a player. With one or more switched off, the table adds a fit column (the sum of the categories still on, with the board's own availability discount) and sorts by it. My build switches off the categories where your team ranks "+WEAK+"th or worse of "+NTEAMS+" today, with IL players counting nothing."+(ANY_IL?" Full health does the same with every team's IL players counted as active (those the board ranks), before any cuts to make room: use it to tell a category that is weak for good from one that is weak only while someone is hurt.":"")+" The # and z adj columns never change, and the simulator does not read this."),
    chips, catBox, tbl);
  // owner 2026-12-16 (screenshot of the Compare card, "update this function on the Season tool to be searchable"): each
  // pick is a search box on the browser's own suggestion list; typing narrows it by name, team or rank, accents
  // optional. A box picks a player only when its text is exactly one board name (any case); otherwise it picks nobody.
  // The boxes are built once, so typing keeps focus; display only.
  const fold=(t)=>t.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
  const cmpList=h("datalist",{id:"cmp-list"},rows.map(r=>h("option",{value:r.name,label:r.rank+". "+r.team+(fold(r.name)!==r.name.toLowerCase()?" · "+fold(r.name):"")})));
  const cmpFind=(t)=>{ const k=fold(t.trim()); return k? (rows.find(r=>fold(r.name)===k)||null) : null; };
  const cmpBox=(id,set)=>{ const el=h("input",{type:"search",id:id,class:"field",list:"cmp-list",placeholder:"Search a player",autocomplete:"off",
      oninput:()=>{ const r=cmpFind(el.value); set(r?r.name:null); cmpBody(); }});
    return el; };
  const inA=cmpBox("cmp-a",v=>{ca=v;}), inB=cmpBox("cmp-b",v=>{cb=v;});
  const cmpOut=h("div",{});
  cmp.replaceChildren(h("h2",{},"Compare"),h("div",{class:"pick"},h("div",{},inA),h("div",{},inB)),cmpList,cmpOut);
  function cmpRender(){
    for(const [el,v] of [[inA,ca],[inB,cb]]) if(document.activeElement!==el && (cmpFind(el.value)||{}).name!==v) el.value=v||"";
    cmpBody(); }
  function cmpBody(){ const a=ca&&rows.find(r=>r.name===ca), b=cb&&rows.find(r=>r.name===cb);
    cmpOut.replaceChildren(
      (a&&b)? h("div",{},
        h("p",{class:"note"},a.name+" (z ",zv(a.z_adj),", left bars) vs "+b.name+" (z ",zv(b.z_adj),", right bars)"),
        h("div",{class:"cmp"},CATS.map(c=>[
          h("div",{class:"cl"},h("i",{style:"width:"+Math.min(110,Math.round(Math.max(0,a.z[c]+2)*22))+"px"}),h("b",{style:"font-size:11px;margin-left:4px"},zv(a.z[c]))),
          h("div",{class:"cc"},c),
          h("div",{class:"cr"},h("b",{style:"font-size:11px;margin-right:4px"},zv(b.z[c])),h("i",{style:"width:"+Math.min(110,Math.round(Math.max(0,b.z[c]+2)*22))+"px"}))]).flat())
      ) : h("p",{class:"zero"},"Pick two players."));
  }
  // owner 2026-11-10 ("Playoff games column"): the NBA team's games in the fantasy playoff weeks; display only
  const PO=D.playoff;
  const poCell=(r)=>{ const g=PO.by_team[r.team];
    return h("td",{class:"num",title: g? r.team+" in fantasy playoff weeks "+PO.weeks.join(", ")+": "+g.join(" + ")+" games. The simulator does not use this: it plays every week at the same games per player."
      : "No game listed for "+r.team+" in the playoff weeks."}, g? String(r.po_games) : "–"); };
  function render(){ let rs=rows.filter(r=>(!q||r.name.toLowerCase().includes(q.toLowerCase())||(r.owner||"FA").toLowerCase().includes(q.toLowerCase()))&&(!fa||r.fa)&&posOk(r));
    const kv=(r)=>key==="fit"? fit(r) : key==="name"?r.name:(key==="owner"?(r.owner||"zzFA"):(key in r? r[key] : r.z[key]));
    if(lens.length) rs.sort((x,y)=> drill? (y.z[drill]-x.z[drill])||(lensSum(y)-lensSum(x)) : lensSum(y)-lensSum(x));
    else rs.sort((x,y)=>{ const a=kv(x), b=kv(y);
      return (a<b?-1:a>b?1:0)*(asc?1:-1); });
    const hd=(label,k,num)=>{ const isCat=CATS.indexOf(k)>=0, inLens=lens.includes(k);
      return h("th",{class:"sort"+(num?" num":"")+(inLens?" lensed":""),...(isCat?{title:"Add "+k+" to the category lens (up to 3); click again to rank by it alone"}:{}),
        onclick:()=>{ if(isCat){ lensClick(k); return; } lens=[]; drill=null; lensRender(); asc=(key===k)?!asc:(k==="rank"||k==="name"||k==="owner"); key=k; render();}},
        label+(lens.length? (inLens? (k===drill?" ▼":" •") : "") : (key===k?(asc?" ↑":" ↓"):""))); };
    tbl.replaceChildren(h("div",{},  // h() skips the null note; replaceChildren alone would print "null"
      h("div",{class:"tablebox"},h("table",{},
        h("tr",{},hd("#","rank",true),hd("player","name"),h("th",{},"pos"),hd("owner","owner"),hd("z adj","z_adj",true),off.size?hd("fit","fit",true):null,lens.length?h("th",{class:"num",title:"The combined z of the categories in the lens"},"cats"):null,PO?hd("PO g","po_games",true):null,CATS.map(c=>hd(c,c,true))),
        rs.slice(0,200).map(r=>h("tr",{},h("td",{class:"num"},String(r.rank)),h("td",{},r.name+" · "+r.team),h("td",{},r.pos),
          h("td",{},ownChip(r)),h("td",{class:"num"},zv(r.z_adj)),off.size?h("td",{class:"num fit"},zv(fit(r))):null,lens.length?h("td",{class:"num fit"},zv(lensSum(r))):null,PO?poCell(r):null,CATS.map(c=>h("td",{class:"num",...(off.has(c)?{style:"opacity:.35"}:{})},zv(r.z[c]))))))),
      rs.length>200?h("p",{class:"note"},"Showing the first 200 of "+rs.length+" rows; narrow with search."):null));
    cmpRender();
  }
  chipRender(); lensRender(); posRender(); render();
})();

// ---- Draft Check (owner 2026-11-11: "include this on the season deck replacing the Movers tab") ----
// The newest Monday record of draft_check.py: the draft-day system beside the season so far. Nothing here computes
// a figure; it draws the record. No record, one card saying so. The minutes board follows, collapsed (owner pick
// 2026-11-11, "Keep minutes, drop movers").
(function(){ const p=$("#pane-draft"), R=D.draft_check;
  if(!R){ p.append(h("div",{class:"card",id:"draft-none"},h("h2",{},"Draft check"),h("div",{class:"zero"},"No draft check on record yet. The Monday morning run writes it (draft_check.py)."))); return; }
  const NS="http://www.w3.org/2000/svg";
  const sv=(tag,attrs,text,tip)=>{ const e=document.createElementNS(NS,tag); for(const k in attrs) e.setAttribute(k,attrs[k]); if(text!=null) e.textContent=text;
    if(tip){ const t=document.createElementNS(NS,"title"); t.textContent=tip; e.append(t); } return e; };
  const v1=(x)=>x==null?"–":sgn(x,1), gm=(r)=>r.games+(r.team_games!=null?" of "+r.team_games:"")+" games";
  const dot=(c)=>h("i",{style:"display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;background:var("+c+")"});
  const legend=(...items)=>h("p",{class:"note",style:"display:flex;gap:14px;flex-wrap:wrap;margin:4px 0"},items.map(([c,t])=>h("span",{},c?dot(c):null,t)));
  p.append(h("div",{class:"card",id:"draft-head"},h("h2",{},"Draft check: the draft-day system against the season so far"),
    h("p",{class:"note"},"Record of "+R.date+" · box scores "+R.window[0]+" → "+R.window[1]+" ("+R.days+" days) · updates every Monday · value = the nine category scores summed, on the draft-day scale; 0 is an average rostered player · display only")));

  // 1. the owner's picks: draft-day value beside the per-game value so far
  (function(){ const W=760, rh=28, L=186, RR=112, T=22, H=T+R.picks.length*rh+6;
    const vals=R.picks.flatMap(q=>[q.pre,q.act]).filter(x=>x!=null), m=Math.max(4,Math.ceil(Math.max(...vals.map(Math.abs)))), x=(v)=>L+(v+m)/(2*m)*(W-L-RR);
    const s=sv("svg",{viewBox:"0 0 "+W+" "+H,width:W,style:"display:block;max-width:none",role:"img","aria-label":"Draft-day and actual value of each pick"});
    for(const g of [-m,-m/2,0,m/2,m]){ s.append(sv("line",{x1:x(g),x2:x(g),y1:T-4,y2:H-4,stroke:"var(--line)","stroke-width":g?1:1.5}));
      s.append(sv("text",{x:x(g),y:11,"text-anchor":"middle","font-size":11,fill:"var(--ink2)"},sgn(g,1))); }
    R.picks.forEach((q,i)=>{ const y=T+i*rh+rh/2, tip=q.name+": draft day "+v1(q.pre)+", so far "+v1(q.act)+" ("+gm(q)+")";
      s.append(sv("text",{x:0,y:y+4,"font-size":12,fill:"var(--ink2)"},"#"+q.pick), sv("text",{x:38,y:y+4,"font-size":13,fill:"var(--ink)"},q.name));
      if(q.pre!=null&&q.act!=null) s.append(sv("line",{x1:x(q.pre),x2:x(q.act),y1:y,y2:y,stroke:"var(--line)","stroke-width":3}));
      if(q.pre!=null) s.append(sv("circle",{cx:x(q.pre),cy:y,r:6,fill:"var(--fade)",stroke:"var(--surface)","stroke-width":2},null,tip));
      if(q.act!=null) s.append(sv("circle",{cx:x(q.act),cy:y,r:6,fill:"var(--accent)",stroke:"var(--surface)","stroke-width":2},null,tip));
      s.append(sv("text",{x:W-RR+10,y:y+4,"font-size":12,fill:"var(--ink2)"},gm(q))); });
    p.append(h("div",{class:"card",id:"draft-picks"},h("h2",{},"Your "+R.picks.length+" picks: draft day vs so far"),
      legend(["--fade","Draft-day value"],["--accent","Per-game value so far"]),h("div",{class:"tablebox"},s),
      h("div",{class:"tablebox"},h("table",{id:"draft-picks-table"},
        h("tr",{},h("th",{class:"num"},"pick"),h("th",{},"player"),h("th",{class:"num"},"draft day"),h("th",{class:"num"},"so far"),h("th",{class:"num"},"change"),h("th",{class:"num"},"games")),
        R.picks.map(q=>{ const d=(q.pre!=null&&q.act!=null)? q.act-q.pre : null;
          return h("tr",{},h("td",{class:"num"},"#"+q.pick),h("td",{},q.name),h("td",{class:"num"},v1(q.pre)),h("td",{class:"num"},v1(q.act)),
            h("td",{class:"num"+(d!=null&&d<0?" zneg":"")},d==null?"–":sgn(d,1)),h("td",{class:"num"},q.games+(q.team_games!=null?" / "+q.team_games:""))); }))),
      h("p",{class:"note"},"A player with fewer than "+R.min_games+" games is too few to judge on quality; the gap there is availability."))); })();

  // 2. the turns where the draft card's first choice was another player
  if(R.preferred.length){ const better=(q)=>{ const a=q.mine.act, b=q.card.act;
      if(q.card.games<R.min_games&&q.mine.games<R.min_games) return "too few games"; if(q.card.games<R.min_games) return "you (card's pick: "+q.card.games+" games)";
      if(q.mine.games<R.min_games) return "card (your pick: "+q.mine.games+" games)"; return Math.abs(a-b)<0.5? "even" : (a>b? "you":"card"); };
    p.append(h("div",{class:"card",id:"draft-preferred"},h("h2",{},"Where you and the draft card disagreed"),
      h("div",{class:"tablebox"},h("table",{},
        h("tr",{},h("th",{class:"num"},"pick"),h("th",{},"you took"),h("th",{class:"num"},"so far"),h("th",{},"card's first choice"),h("th",{class:"num"},"so far"),h("th",{},"better so far")),
        R.preferred.map(q=>h("tr",{},h("td",{class:"num"},"#"+q.pick),h("td",{},q.mine.name+" ("+q.mine.games+" g)"),h("td",{class:"num"},v1(q.mine.act)),
          h("td",{},q.card.name+" ("+q.card.games+" g)"),h("td",{class:"num"},v1(q.card.act)),h("td",{},better(q)))))),
      h("p",{class:"note"},"\"Better so far\" compares per-game value; within 0.5 reads as even, and a side with fewer than "+R.min_games+" games is named instead of graded."))); }

  // 3. the draft-day simulation beside the standings
  p.append(h("div",{class:"card",id:"draft-teams"},h("h2",{},"League: draft-day forecast vs standings"),
    h("p",{class:"note"},"Rank agreement between the draft-day order and the standings: "+(R.team_rank_agreement==null?"–":R.team_rank_agreement.toFixed(2))+" (1 = same order, 0 = unrelated)."),
    h("div",{class:"tablebox"},h("table",{class:"lg",id:"draft-teams-table"},
      h("tr",{},h("th",{class:"num"},"now"),h("th",{},"team"),h("th",{class:"num"},"record"),h("th",{class:"num"},"draft-day title %"),h("th",{class:"num"},"draft-day rank"),h("th",{class:"num"},"moved")),
      R.teams.map(t=>{ const mv=t.pre_rank-t.rank;
        return h("tr",{class:t.mine?"mine":""},h("td",{class:"num"},String(t.rank)),h("td",{class:"team"},t.name),h("td",{class:"num"},t.wins+"-"+t.losses+"-"+t.ties),
          h("td",{class:"num"},t.pre_title.toFixed(1)+"%"),h("td",{class:"num"},String(t.pre_rank)),
          h("td",{class:"num"+(mv<0?" zneg":"")},mv===0?"–":(mv>0?"▲ "+mv:"▼ "+(-mv)))); })))));

  // 4. the owner's category plan beside the weeks won
  (function(){ const W=760, H=240, L=40, B=42, T=12, n=R.cats.length, bw=(W-L)/n, y=(v)=>T+(1-v/100)*(H-T-B);
    const s=sv("svg",{viewBox:"0 0 "+W+" "+H,width:W,style:"display:block;max-width:none",role:"img","aria-label":"Planned and realized category wins"});
    for(const g of [0,50,100]){ s.append(sv("line",{x1:L,x2:W,y1:y(g),y2:y(g),stroke:"var(--line)"})); s.append(sv("text",{x:L-6,y:y(g)+4,"text-anchor":"end","font-size":11,fill:"var(--ink2)"},g+"%")); }
    R.cats.forEach((c,i)=>{ const x0=L+i*bw+bw*.18, w=bw*.3, wk=c.won+c.lost+c.tied, act=wk? (c.won+c.tied/2)/wk*100 : null, tip=c.cat+": planned "+c.plan.toFixed(0)+"% a week; won "+c.won+", lost "+c.lost+(c.tied?", tied "+c.tied:"")+" of "+wk+" weeks";
      const bar=(x,v,col)=>sv("rect",{x:x,y:y(v),width:w,height:Math.max(y(0)-y(v),2),rx:3,fill:col},null,tip);
      s.append(bar(x0,c.plan,"var(--fade)")); if(act!=null) s.append(bar(x0+w+2,act,"var(--accent)"));
      s.append(sv("text",{x:x0+w+1,y:H-B+16,"text-anchor":"middle","font-size":12.5,fill:"var(--ink)"},c.cat), sv("text",{x:x0+w+1,y:H-B+31,"text-anchor":"middle","font-size":11.5,fill:"var(--ink2)"},c.won+"-"+c.lost+(c.tied?"-"+c.tied:""))); });
    p.append(h("div",{class:"card",id:"draft-cats"},h("h2",{},"Your categories: planned vs won"),
      legend(["--fade","Draft-day chance to win the category in a week"],["--accent","Share of weeks won ("+R.weeks_graded.length+" finished)"]),h("div",{class:"tablebox"},s))); })();

  // 5. every player with enough games: draft-day value against value so far
  (function(){ const W=760, H=440, L=44, B=38, T=10, RR=10, pts=R.scatter; if(!pts.length) return;
    const all=pts.flatMap(d=>[d.pre,d.act]), lo=Math.floor(Math.min(...all))-1, hi=Math.ceil(Math.max(...all))+1, x=(v)=>L+(v-lo)/(hi-lo)*(W-L-RR), y=(v)=>T+(1-(v-lo)/(hi-lo))*(H-T-B);
    const s=sv("svg",{viewBox:"0 0 "+W+" "+H,width:W,style:"display:block;max-width:none",role:"img","aria-label":"Draft-day value against value so far, every player"});
    for(let g=Math.ceil(lo/4)*4; g<=hi; g+=4){ s.append(sv("line",{x1:x(g),x2:x(g),y1:T,y2:H-B,stroke:"var(--line)"}), sv("line",{x1:L,x2:W-RR,y1:y(g),y2:y(g),stroke:"var(--line)"}));
      s.append(sv("text",{x:x(g),y:H-B+14,"text-anchor":"middle","font-size":11,fill:"var(--ink2)"},sgn(g,0)), sv("text",{x:L-6,y:y(g)+4,"text-anchor":"end","font-size":11,fill:"var(--ink2)"},sgn(g,0))); }
    s.append(sv("line",{x1:x(lo),y1:y(lo),x2:x(hi),y2:y(hi),stroke:"var(--ink2)","stroke-dasharray":"4 4"}));
    s.append(sv("text",{x:(L+W-RR)/2,y:H-4,"text-anchor":"middle","font-size":12,fill:"var(--ink2)"},"Draft-day value"));
    s.append(sv("text",{x:12,y:(T+H-B)/2,"text-anchor":"middle","font-size":12,fill:"var(--ink2)",transform:"rotate(-90 12 "+((T+H-B)/2)+")"},"Value so far"));
    pts.slice().sort((a,b)=>(a.mine?1:0)-(b.mine?1:0)).forEach(d=>{ const tip=d.name+": draft day "+sgn(d.pre,1)+", so far "+sgn(d.act,1)+" ("+d.games+" games)";
      s.append(sv("circle",{cx:x(d.pre),cy:y(d.act),r:d.mine?6:4,fill:d.mine?"var(--mine)":"var(--fade)","fill-opacity":d.mine?1:.5,stroke:"var(--surface)","stroke-width":d.mine?2:1},null,tip));
      if(d.mine) s.append(sv("text",{x:x(d.pre)+9,y:y(d.act)+4,"font-size":11.5,fill:"var(--ink)"},d.name.split(" ").slice(-1)[0])); });
    p.append(h("div",{class:"card",id:"draft-scatter"},h("h2",{},"All players: draft-day value vs so far"),
      h("p",{class:"note"},pts.length+" pool players with "+R.min_games+"+ games · rank agreement "+(R.rank_agreement==null?"–":R.rank_agreement.toFixed(2))+" · on the dashed line = exactly as projected"),
      legend(["--fade","Other players"],["--mine","Your picks"]),h("div",{class:"tablebox"},s))); })();
})();

// ---- Minutes & role ----
// ---- Minutes & role (owner 2026-10-23): the box scores' minutes, starts, role and per-36 rates per player, the signal
// that stabilizes first; the games count sits on every row, so a one-game row reads as one game (form_board.py) ----
(function(){ const p=h("details",{class:"card how",id:"minutes-role"},h("summary",{},"Minutes & role (box scores)")), F=D.form;
  $("#pane-draft").append(p);
  if(!F){ p.append(h("div",{class:"card"},h("h2",{},"Minutes & role"),h("div",{class:"zero"},"No minutes record for "+D.date+" (form_board.py did not run, or failed, this morning)."))); return; }
  const P36=[["PTS","pts"],["REB","reb"],["AST","ast"],["STL","stl"],["BLK","blk"],["3PM","tpm"],["TOV","tov"]];
  let view="all", key="mpg", asc=false;
  const who=(r)=>r.mine? "you" : (r.fa? "FA" : (r.owner||"?"));
  const g=(r,k)=>{ if(k==="player") return r.name; if(k==="owner") return who(r); if(k==="nba") return r.nba||""; if(k==="role") return r.role||"";
    if(k==="trend") return r.trend==="up"?2:r.trend==="flat"?1:r.trend==="down"?0:-1;
    if(k==="fg") return r.fg&&r.fg.pct!=null?r.fg.pct:-1; if(k==="ft") return r.ft&&r.ft.pct!=null?r.ft.pct:-1;
    if(k==="mpg"||k==="games"||k==="starts") return r[k]==null?-1:r[k];
    return r.per36&&r.per36[k]!=null? r.per36[k] : -1; };
  const hd=(label,k,num,title)=>h("th",{class:"sort"+(num?" num":""),title:title||"",onclick:()=>{ if(key===k) asc=!asc; else { key=k; asc=(k==="player"||k==="owner"||k==="nba"||k==="role"); } render(); }},label+(key===k?(asc?" ↑":" ↓"):""));
  const pct=(x)=>x==null?"–":x.toFixed(3).replace(/^0/,"");
  const role=(r)=>!r.games? "–" : (r.role==="starter"?"S":r.role==="bench"?"B":"M")+" "+r.starts+"/"+r.games;
  const tr=(r)=>r.trend==null? "–" : (r.trend==="up"?"▲ ":r.trend==="down"?"▼ ":"= ")+r.last3_mpg;
  const box=h("div",{});
  function render(){ let rs=F.rows.filter(r=>view==="all"||(view==="mine"&&r.mine)||(view==="fa"&&r.fa));
    rs=rs.slice().sort((x,y)=>{ const a=g(x,key), b=g(y,key); const c=(a<b?-1:a>b?1:0)*(asc?1:-1); return c||((y.mpg||-1)-(x.mpg||-1))||x.name.localeCompare(y.name); });
    box.replaceChildren(h("div",{class:"tablebox"},h("table",{id:"fm-table",class:"lg fm"},
      h("tr",{},hd("player","player"),hd("tm","nba"),view==="mine"?null:hd("owner","owner"),hd("g","games",true,"games played"),hd("min","mpg",true,"minutes per game"),
        hd("role","role",null,"S starter · B bench · M mixed, starts/games"),hd("last 3","trend",true,"minutes over the last 3 games vs before, from 4 games on"),
        P36.map(([l,k])=>hd(l,k,true,l+" per 36 minutes")),hd("FG%","fg",true),hd("FT%","ft",true)),
      rs.map(r=>h("tr",{class:r.mine?"mine":""},
        h("td",{class:"name","data-name":r.name},h("b",{},r.name),r.slot?h("small",{style:"margin-left:4px;color:var(--ink2)"},r.slot):null),
        h("td",{},r.nba||"–"),view==="mine"?null:h("td",{},r.mine?h("span",{class:"chip mine"},"you"):(r.fa?h("span",{class:"chip"},"FA"):h("small",{},r.owner||""))),
        h("td",{class:"num"},String(r.games)),h("td",{class:"num"},r.mpg==null?"–":r.mpg.toFixed(1)),
        h("td",{},role(r)),h("td",{class:"num"+(r.trend==="down"?" zneg":"")},tr(r)),
        P36.map(([l,k])=>h("td",{class:"num"},r.per36&&r.per36[k]!=null?r.per36[k].toFixed(1):"–")),
        h("td",{class:"num"},pct(r.fg&&r.fg.pct)),h("td",{class:"num"},pct(r.ft&&r.ft.pct))))))); }
  const sel=h("select",{id:"fm-view",class:"field",style:"max-width:12em",onchange:(e)=>{view=e.target.value; render();}},h("option",{value:"all"},"all"),h("option",{value:"mine"},"my roster"),h("option",{value:"fa"},"free agents"));
  const c=F.counts, w=F.window;
  p.append(h("div",{class:"card"},h("div",{class:"h2row"},h("h2",{},"Minutes & role"),sel),
    h("p",{class:"note"},"Box scores "+(w?w[0]+" → "+w[1]:"")+" · "+c.rostered+" rostered + "+c.free_agents+" FA · per-36 · not a projection"),
    box,
    h("details",{class:"how"},h("summary",{},"How to read it"),
      h("p",{class:"note"},"Regular-season box scores only; DNPs excluded. Rates are per 36 minutes on minutes actually played. Role: S started every game, B none, M some; starts/games beside it. Last 3 = minutes over the last three games against the games before them, from "+F.method.trend_min_games+" games on; ▲/▼ at ±"+F.method.trend_min+" min. The season line stays the per-game line the board and simulator run on; this shows the minutes behind it, and a one-game row is one game."),
      (F.fa_unresolved&&F.fa_unresolved.length)? h("p",{class:"note"},"On Yahoo's list, no game yet and not in the pool: "+F.fa_unresolved.join(", ")+".") : null,
      (F.unpooled_with_games&&F.unpooled_with_games.length)? h("p",{class:"note"},"Played, not in the pool ("+F.unpooled_with_games.length+"): "+F.unpooled_with_games.join(", ")+".") : null)));
  render();
})();

// ---- Week / ledger ----
(function(){ const p=$("#pane-week"); const b=D.brief; const weeks=Object.values(D.ledger).sort((a,z)=>a.week-z.week);
  // owner 2026-10-20 item 2: neutral live-matchup facts from the FantasyBot pin; p(win) stays OURS
  // (the ledger's simulator record) — FantasyBot's verdict never renders (owner rule)
  if(D.matchup_live){ const L=D.matchup_live, BS2=(D.matchup&&D.matchup.by_seed)?Object.values(D.matchup.by_seed):[];
    const pw2=BS2.length?avg2(BS2.map(x=>x.p_win)):null;
    p.append(h("div",{class:"card"},h("h2",{},"This week — live"),
      h("div",{class:"tiles"},
        h("div",{class:"tile"},h("div",{class:"v"},String(L.my_left_to_play)),h("div",{class:"l"},"my player-games left")),
        h("div",{class:"tile"},h("div",{class:"v"},String(L.opp_left_to_play)),h("div",{class:"l"},(L.opp_team||"opponent")+" left")),
        pw2!=null?h("div",{class:"tile"},h("div",{class:"v"},pct(pw2)),h("div",{class:"l"},"P(win week) — pre-week forecast")):null),
      noteMore("Counts: FantasyBot pull, "+L.date+(L.games_in_progress?" (games in progress)":"")+" · win chance: the kit's own",
        "Counts from the FantasyBot matchup pull ("+L.date+(L.games_in_progress?", games in progress":"")+"); the win probability is the kit's own record, not FantasyBot's.")));
  }
  // owner 2026-10-20 (option a): show each opponent's CURRENT team name by seat; the ledger record stays frozen
  const seatName={}; for(const r of D.board.board){ if(r.seat!=null) seatName[r.seat]=r.owner; }
  p.append(h("div",{class:"card"},h("h2",{},"Week "+b.week+" — "+(b.week_window?b.week_window.join(" to "):"")),
    h("p",{class:"note"},"Recorded before each week, never rewritten; results from Monday's scoreboard intake (Yahoo's finals)."),
    weeks.length? h("div",{class:"tablebox"},h("table",{},
      h("tr",{},h("th",{class:"num"},"wk"),h("th",{},"opponent"),h("th",{class:"num"},"P(win)"),h("th",{class:"num"},"exp cats"),h("th",{},"recorded on rosters"),h("th",{},"result")),
      weeks.map(w=>{ const sd=Object.values(w.by_seed||{}); const pw=sd.length?avg2(sd.map(x=>x.p_win)):null, ec=sd.length?avg2(sd.map(x=>x.exp_cats)):null;
        const oname=seatName[w.opponent_seat]||w.opponent_team;
        return h("tr",{},h("td",{class:"num"},String(w.week)),h("td",{},oname+" ("+(w.opponent_manager||"?")+")"),
          h("td",{class:"num"},pct(pw)),h("td",{class:"num"},f2(ec)),h("td",{},w.rosters_as_of||"—"),h("td",{},w.result_text||"pending"));})))
      : h("div",{class:"zero"},"No weeks recorded yet.")));
  // owner 2026-10-24 (the scoring loop): how the morning card's stated chances scored once the week was final
  (function(){ const S=D.scores, wks=S? Object.values(S.weeks||{}).sort((a,z)=>a.week-z.week) : [];
    const sg=(x)=>x==null?"–":(x<0?"−":"+")+Math.abs(x).toFixed(3), f3=(x)=>x==null?"–":x.toFixed(3);
    const card=h("div",{class:"card"},h("h2",{},"How good were our daily win chances?"),
      // owner 2026-11-09 ("plain language"): plain labels on the page; the technical terms stay in the hover
      noteMore("Each morning the tool gives a win chance for every category; when the week ends, we score them. Miss score: 0 is perfect, 0.25 is coin-flip guessing, lower is better. \"Beat the scoreboard by\" above zero means our chances did better than simply guessing that whoever was leading would win.",
        "Technical terms: miss score = Brier = (p − outcome)², 0 perfect, 0.25 a coin flip (won 1, tied ½, lost 0). Scoreboard miss score = Brier lead: that morning's lead used as the forecast. Beat the scoreboard by = skill = Brier lead − Brier card."));
    if(!wks.length){ card.append(h("div",{class:"zero"},absentWhy("scores","calibration_daily.json")||"No week scored yet — the first finals land at Monday's intake.")); p.append(card); return; }
    const total=(w)=>{ if(!w.window) return null; const a=new Date(w.window[0]), b=new Date(w.window[1]); return Math.round((b-a)/864e5)+1; };
    card.append(h("div",{class:"tablebox"},h("table",{id:"sc-table",class:"lg"},
      h("tr",{},h("th",{class:"num"},"wk"),h("th",{},"opponent"),h("th",{},"result"),h("th",{},"mornings"),h("th",{class:"num"},"forecasts"),h("th",{class:"num"},"Our miss score"),h("th",{class:"num"},"Scoreboard miss score"),h("th",{class:"num"},"Beat the scoreboard by")),
      wks.map(w=>{ const r=w.result||{won:[],lost:[],tied:[]}, n=total(w);
        return h("tr",{},h("td",{class:"num wk"},String(w.week)),h("td",{},w.opponent||"?"),h("td",{},r.won.length+"-"+r.lost.length+"-"+r.tied.length),
          h("td",{},w.days_scored.length+(n?" of "+n:"")+" mornings"+(w.days_missing&&w.days_missing.length?" (missing "+w.days_missing.join(", ")+")":"")),
          h("td",{class:"num"},String(w.n_forecasts)),h("td",{class:"num"},f3(w.brier)),h("td",{class:"num"},f3(w.baseline_brier)),h("td",{class:"num"+(w.skill<0?" zneg":"")},sg(w.skill))); }))));
    // reliability over every scored week
    const agg={}; wks.forEach(w=>(w.reliability||[]).forEach(x=>{ const a=agg[x.bin]||(agg[x.bin]={n:0,p:0,h:0}); if(x.n){ a.n+=x.n; a.p+=x.mean_p*x.n; a.h+=x.hit_rate*x.n; } }));
    card.append(noteMore("When we said X%, did it happen X% of the time? (all scored weeks; a trustworthy 70% call comes true about 70% of the time)", "Technical terms: reliability, all scored weeks — a calibrated card has hit rate ≈ stated P in every bin (stated P, mean P, hit rate)."),
      h("div",{class:"tablebox"},h("table",{class:"lg"},h("tr",{},h("th",{},"We said"),h("th",{class:"num"},"Times"),h("th",{class:"num"},"Average we said"),h("th",{class:"num"},"It happened")),
        ["0.0-0.2","0.2-0.4","0.4-0.6","0.6-0.8","0.8-1.0"].map(b=>{ const a=agg[b]||{n:0}; return h("tr",{},h("td",{},b),h("td",{class:"num"},String(a.n)),h("td",{class:"num"},a.n?(a.p/a.n).toFixed(2):"–"),h("td",{class:"num"},a.n?(a.h/a.n).toFixed(2):"–")); }))));
    p.append(card); })();
  // owner 2026-10-27 ("after week 2 grades"), built 2026-11-02: the weekly accuracy card, read from accuracy.json
  // (accuracy_week.py's record: one row per graded week, never rewritten). Nothing here computes; it renders.
  (function(){ const A=D.accuracy, wks=A? Object.values(A.weeks||{}).sort((a,z)=>a.week-z.week) : [];
    const f2=(x)=>x==null?"–":x.toFixed(2), f3=(x)=>x==null?"–":x.toFixed(3), pc=(x)=>x==null?"–":x.toFixed(1)+"%";
    const card=h("div",{class:"card"},h("h2",{},"How close were our player projections?"),
      noteMore("Each finished week, every player with 2+ games is checked against what he actually did.",
        "Technical terms: too high / too low by = bias (projected over actual, %); typical miss = MAE (mean absolute error, points per game); got the order right? = rank correlation (1 = exact order, 0 = random). Draft-day line = preseason; current line = the in-season blend; test line = the minutes-trend candidate. Tiers: from week 11 0.89 healthy, 0.64 minor knock (mild), 0.78 injury risk, 0.00 out or recovery, set from players in active roster spots; week 10 ran on 0.75 / 0.64 / 0.59, set from every player in the preseason pool. Forecasts: daily miss score = the morning card's Brier, scoreboard = the lead-only guess (accuracy_week.py)."));
    if(!wks.length){ card.append(h("div",{class:"zero"},absentWhy("accuracy","accuracy.json")||"No week graded yet — the card fills at Monday's intake.")); p.append(card); return; }
    const cols=[["preseason","Draft-day line"],["in_season","Current line"],["candidate_minutes","Test line (minutes trend)"]];
    const L=(w,k)=>{ const l=(w.lines||{})[k]; return l&&l.cats&&l.cats.pts? l.cats.pts : null; };
    const linesTable=(ws,at)=>{ const lt=h("table",Object.assign({class:"lg"},at||{}),h("tr",{},h("th",{class:"num"},"wk"),h("th",{class:"num"},"players"),
      ...cols.map(c=>[h("th",{},c[1]),h("th",{class:"num"},"Too high / too low by"),h("th",{class:"num"},"Typical miss"),h("th",{class:"num"},"Got the order right?")]).flat()));
      ws.forEach(w=>{ const n=((w.lines||{}).preseason||{}).players;
        lt.append(h("tr",{},h("td",{class:"num wk"},String(w.week)),h("td",{class:"num"},n==null?"–":String(n)),
          ...cols.map(c=>{ const x=L(w,c[0]); return x? [h("td",{},f2(x.proj)+" / "+f2(x.actual)),h("td",{class:"num"},pc(x.bias_pct)),h("td",{class:"num"},f2(x.mae)),h("td",{class:"num"},f2(x.rank_corr))]
            : [h("td",{class:"muted"},"no snapshot"),h("td",{},""),h("td",{},""),h("td",{},"")]; }).flat())); });
      return lt; };
    // D-SP-1 (owner 2026-12-29): weeks 1-10 first left out the players whose names the box scores spell another way; the first
    // week graded on the new count carries them recounted. The table reads every week on the one count, the first rows sit under it
    const again=(wks.find(w=>w.recounted)||{}).recounted||{}, redone=wks.filter(w=>again[w.week]);
    card.append(h("h3",{},"Points per game: projected / actual"),
      h("div",{class:"tablebox"},linesTable(wks.map(w=>again[w.week]? Object.assign({},w,{lines:again[w.week].lines}) : w),{id:"lines-week"})));
    if(redone.length){ const span=redone[0].week+"–"+redone[redone.length-1].week;
      card.append(h("p",{class:"note"},"Weeks "+span+" are recounted: the first count left out players whose names the box scores spell another way, Michael Porter Jr. for one."),
        h("details",{id:"lines-first"},h("summary",{},"Show weeks "+span+" as first counted"),h("div",{class:"tablebox"},linesTable(redone)))); }
    card.append(
      noteMore("The test line was more accurate on PTS, REB and AST in weeks 2, 3 and 4; since 2026-11-16 the current line uses it for those three.",
        "Switch rule D-ML-1 (pre-committed 2026-10-27): the minutes candidate replaces nothing until its MAE beats the in-season line's on PTS, REB and AST in 3 of 4 consecutive graded weeks, on the owner's word. Met in weeks 2-4; switched on PTS, REB and AST 2026-11-16 (owner: \"Switch now\")."));
    // D-AV-1 (owner 2026-12-15): a row that names its tier is grouped by the name; healthy is 0.75 from week 10, the
    // value risk had in weeks 1-3, so the value map below is for the rows of weeks 1-9 only
    const TIER={"0.80":"Healthy","0.88":"Healthy","0.79":"Minor knock","0.65":"Injury risk","0.75":"Injury risk","0.0":"Out","0.00":"Out","0":"Out"}, tierName=(t)=>TIER[t]||TIER[String(Number(t).toFixed(2))]||t;
    const TNAME={healthy:"Healthy",mild:"Minor knock",risk:"Injury risk",out:"Out",recovery:"Out"}, groupOf=(t,v)=>v&&v.tier? (TNAME[v.tier]||v.tier) : tierName(t);
    // owner 2026-12-08 (card pick "4-row summary + detail"): one row per health group first (assumed now = the latest
    // graded week's value, season = every graded week pooled, last 2 wks = the two latest graded weeks pooled), the
    // week-by-week rows behind a closed toggle. The verdict compares the assumption only with the weeks graded under
    // that same value (owner's pick the same day, "Weeks on today's assumption"): pooling weeks run on an older value
    // hid the gap. Red only where that share is 0.05+ under the assumption AND those weeks hold AV_MIN_GAMES+ team
    // games (a small group's gap is noise). Display only: nothing here feeds the simulator.
    // D-AV-2 (owner 2026-12-28): from week 11 the newest graded week carries every week's rows over the players on active
    // roster slots, the only ones the simulator plays; the panel reads those and drops the whole pool's (accuracy.md has both)
    const act=wks.map(w=>w.availability_active).filter(x=>x&&Object.keys(x).length).pop(),
      avw=act? Object.keys(act).sort((a,z)=>a-z).map(k=>({week:Number(k),availability:act[k]})) : wks;
    const AV_MIN_GAMES=100, AV_GAP=0.05, wkNums=avw.map(w=>Number(w.week)), last2=new Set(wkNums.sort((a,z)=>z-a).slice(0,2));
    const grp={}, order=[];
    avw.forEach(w=>Object.keys(w.availability||{}).forEach(t=>{ const v=w.availability[t], g=groupOf(t,v);
      if(!grp[g]){ grp[g]={p:0,n:0,lp:0,ln:0,now:null,nowWk:-1,rows:[]}; order.push(g); }
      const G=grp[g]; G.p+=v.played; G.n+=v.team_games;
      if(last2.has(Number(w.week))){ G.lp+=v.played; G.ln+=v.team_games; }
      G.rows.push([Number(w.week),v]);
      if(Number(w.week)>G.nowWk){ G.nowWk=Number(w.week); G.now=v.assumed; } }));
    const wkSpan=(ws)=>{ ws=ws.slice().sort((a,z)=>a-z); return ws.length===1? "wk "+ws[0] : "wk "+ws[0]+"–"+ws[ws.length-1]; };
    order.sort((a,z)=>grp[z].now-grp[a].now);
    const st=h("table",{class:"lg",id:"avail-summary"},h("tr",{},h("th",{},"Health group"),h("th",{class:"num"},"We assume now"),
      h("th",{class:"num"},"Season"),h("th",{class:"num"},"Last 2 wks"),h("th",{class:"num"},"Games sampled"),h("th",{},"Verdict")));
    order.forEach(g=>{ const G=grp[g], sh=G.n? G.p/G.n : null, l2=G.ln? G.lp/G.ln : null;
      const on=G.rows.filter(r=>Math.abs(r[1].assumed-G.now)<1e-9), bp=on.reduce((a,r)=>a+r[1].played,0), bn=on.reduce((a,r)=>a+r[1].team_games,0);
      const bs=bn? bp/bn : null, big=bn>=AV_MIN_GAMES, gap=bs==null? 0 : bs-G.now, low=big && gap<=-AV_GAP;
      const basis=bs==null? "" : ": "+f2(bs)+" over "+wkSpan(on.map(r=>r[0]))+" ("+bn.toLocaleString("en-US")+" games)";
      const verdict=!big? "too few games to judge"+basis : (low? "plays less than we assume" : gap>=AV_GAP? "plays more than we assume" : "about right")+basis;
      st.append(h("tr",{},h("td",{},g),h("td",{class:"num"},f2(G.now)),h("td",{class:"num"},sh==null?"–":f2(sh)),
        h("td",{class:"num"},l2==null?"–":f2(l2)),h("td",{class:"num"},G.n.toLocaleString("en-US")),h("td",{class:low?"zneg":""},verdict))); });
    const at=h("table",{class:"lg"},h("tr",{},h("th",{class:"num"},"wk"),h("th",{},"Health group"),h("th",{class:"num"},"We assume they play"),h("th",{},"Games played / team's games"),h("th",{class:"num"},"Actually played")));
    avw.forEach(w=>Object.keys(w.availability||{}).sort((a,z)=>Number(z)-Number(a)).forEach(t=>{ const v=w.availability[t];
      at.append(h("tr",{},h("td",{class:"num"},String(w.week)),h("td",{},groupOf(t,v)),h("td",{class:"num"},f2(v.assumed)),h("td",{},v.played+" / "+v.team_games),h("td",{class:"num"+(v.share<v.assumed-AV_GAP && v.team_games>=AV_MIN_GAMES?" zneg":"")},f2(v.share)))); }));
    card.append(h("h3",{},"Do players actually play as often as we assume?"),h("div",{class:"tablebox"},st),
      h("p",{class:"note"},act?"Players in active roster spots, the only ones the season odds let play.":"Every player in the preseason pool, players on IL and free agents included. The season odds now assume 0.89 healthy, 0.78 injury risk and 0.64 minor knock, set from players in active roster spots; week 11 is the first week graded on them."),
      h("p",{class:"note"},"Season = every graded week pooled; last 2 wks = the two latest. The verdict uses only the weeks run on today's assumption. Red = 0.05 or more below it, on "+AV_MIN_GAMES+"+ games."),
      h("details",{id:"avail-detail"},h("summary",{},"Show weekly detail ("+(at.querySelectorAll("tr").length-1)+" rows)"),h("div",{class:"tablebox"},at)));
    const ft=h("table",{class:"lg"},h("tr",{},h("th",{class:"num"},"wk"),h("th",{class:"num"},"Our pre-week win chance"),h("th",{},"Categories you won"),h("th",{class:"num"},"Daily miss score: ours"),h("th",{class:"num"},"Daily miss score: scoreboard"),h("th",{class:"num"},"Other matchups checked")));
    wks.forEach(w=>{ const o=w.owner||{}, s=o.score||{}, d=o.daily||{}, m=w.matchups||{};
      ft.append(h("tr",{},h("td",{class:"num"},String(w.week)),h("td",{class:"num"},f3(o.p_win)),h("td",{},s.cats_won==null?"–":s.cats_won+" cats"),
        h("td",{class:"num"},f3(d.brier)),h("td",{class:"num"},f3(d.baseline_brier)),h("td",{class:"num"},String(m.n==null?"–":m.n)))); });
    card.append(h("h3",{},"Did our weekly win chance hold up?"),h("div",{class:"tablebox"},ft),
      noteMore("Since your OK on 2026-12-10, the forecast counts each NBA team's real games that week; it beat the flat 3.5-games forecast 4 weeks in a row (weeks 3-6).",
        "Switch rule D-RG-1 (pre-committed 2026-10-27): the real-games forecast replaces the flat one only after a lower Brier over at least 4 consecutive graded weeks, on the owner's word. Met over weeks 3-6; switched on the owner's word 2026-12-10. The flat forecast is still recorded beside it as a shadow."));
    p.append(card); })();
  // owner 2026-12-07 (week-8 build list, "Remove 2 deck panels"): the start/sit ledger panel was removed; the record
  // (report/decisions/lineup_scorecard.json) is still built and read into the page data, it is no longer drawn.
})();

// ---- League (owner 2026-10-23, Build 1): every team's cumulative nine categories from Yahoo's weekly blocks, sortable
// by any column (TO ascending), rank badges, and the all-play power ranking (league_table.py; the method is the record's) ----
(function(){ const p=$("#pane-league"), L=D.league_table;
  if(!L){ p.append(h("div",{class:"card"},h("h2",{},"League"),h("div",{class:"zero"},"No league record for "+D.date+" (league_table.py did not run, or failed, this morning)."))); return; }
  const CAT=["FG%","FT%","3PTM","PTS","REB","AST","ST","BLK","TO"], N=Object.keys(L.cumulative).length;
  const pw={}; L.power.forEach(x=>pw[x.team]=x);
  const cur=L.weeks[L.weeks.length-1]||null, finished=L.weeks.filter(w=>w.status==="finished"&&w.teams&&Object.keys(w.teams).length);
  let view="season", key="power", asc=true;
  const fv=(c,x)=>x==null?"–":(c.indexOf("%")>=0? x.toFixed(3).replace(/^0/,"") : String(x));
  const rows=()=>{ if(view==="season") return Object.entries(L.cumulative).map(([t,c])=>({team:t, manager:c.manager, mine:c.mine, cats:c.cats, ranks:c.ranks, weeks:c.weeks, power:pw[t]?pw[t].rank:N+1, pct:pw[t]?pw[t].allplay.pct:null}));
    if(!cur||!cur.teams||cur.status==="not_started") return [];   // owner 2026-10-26: no stats yet
    const cats={}; Object.entries(cur.teams).forEach(([t,x])=>{ cats[t]={"FG%":x.totals.fga?x.totals.fgm/x.totals.fga:null,"FT%":x.totals.fta?x.totals.ftm/x.totals.fta:null,"3PTM":x.totals.tpm,"PTS":x.totals.pts,"REB":x.totals.reb,"AST":x.totals.ast,"ST":x.totals.stl,"BLK":x.totals.blk,"TO":x.totals.tov}; });
    const rk={}; CAT.forEach(c=>{ const v=Object.entries(cats).map(([t,x])=>[t,x[c]]).filter(a=>a[1]!=null).sort((a,b)=>c==="TO"?a[1]-b[1]:b[1]-a[1]); let r=0,prev=null; v.forEach(([t,x],i)=>{ if(x!==prev){r=i+1;prev=x;} (rk[t]=rk[t]||{})[c]=r; }); });
    return Object.entries(cur.teams).map(([t,x])=>({team:t, manager:(L.cumulative[t]||{}).manager, mine:(L.cumulative[t]||{}).mine, cats:cats[t], ranks:rk[t]||{}, weeks:1,
      power:pw[t]?pw[t].rank:N+1, pct:cur.allplay&&cur.allplay[t]?cur.allplay[t].pct:null, score:x.score, left:x.games_remaining, opp:x.opponent})); };
  const badge=(r)=>h("span",{class:"rk"+(r===1?" top":(r>=N-2?" low":""))},String(r));
  const hd=(label,k,num)=>h("th",{class:"sort"+(num?" num":""),onclick:()=>{ if(key===k) asc=!asc; else { key=k; asc=(k==="power"||k==="team"||k==="TO"); } render(); }},label+(key===k?(asc?" ↑":" ↓"):""));
  const box=h("div",{});
  function render(){ const rs=rows();
    rs.sort((x,y)=>{ const g=(r)=>key==="team"?r.team:(key==="power"?r.power:(key==="pct"?(r.pct==null?-1:r.pct):(r.cats[key]==null?(asc?Infinity:-Infinity):r.cats[key])));
      const a=g(x), b=g(y); return (a<b?-1:a>b?1:0)*(asc?1:-1); });
    const wkNote=cur? (cur.status==="not_started"? (view==="season"? "Season to date: "+finished.length+" finished week"+(finished.length===1?"":"s")+"; week "+cur.week+" not started (Yahoo shows no stats yet). " : "Week "+cur.week+" ("+cur.window[0]+" to "+cur.window[1]+"): no stats yet. ")
      : (view==="season"? "Season to date: "+finished.length+" finished week"+(finished.length===1?"":"s")+(cur.status==="in_progress"?" plus week "+cur.week+" to date":"")+". " : "Week "+cur.week+" to date ("+cur.window[0]+" to "+cur.window[1]+"), from "+(cur.source==="yahoo"?"Yahoo's scoreboard at the morning pull":"the box-score rebuild")+". ")) : "";
    box.replaceChildren(h("div",{},
      noteMore(wkNote+"Click a column to sort", "Percentages are total makes over total attempts. Turnovers sort fewest first. Badge = rank of "+N+" in that category."),
      h("div",{class:"tablebox"},h("table",{id:"lg-table",class:"lg"},
        h("tr",{},hd("#","power",true),hd("team","team"),hd("all-play","pct",true),CAT.map(c=>hd(c,c,true)),view==="season"?h("th",{class:"num"},"wks"):h("th",{},"this week")),
        rs.map(r=>h("tr",{class:r.mine?"mine":""},h("td",{class:"num"},String(r.power)),
          h("td",{class:"team","data-team":r.team},h("b",{},r.team),r.mine?h("span",{class:"chip mine"},"you"):null,h("small",{style:"display:block;color:var(--ink2)"},r.manager||"")),
          h("td",{class:"num"},r.pct==null?"–":(r.pct*100).toFixed(1)+"%"),
          CAT.map(c=>h("td",{class:"num"},fv(c,r.cats[c]),r.ranks[c]?badge(r.ranks[c]):null)),
          view==="season"?h("td",{class:"num"},String(r.weeks)):h("td",{},(r.score?r.score.wins+"–"+r.score.losses+"–"+r.score.ties:"–")+" vs "+(r.opp||"?")+(r.left!=null?" · "+r.left+" games left":"")))))),
      L.weeks.some(w=>w.source==="rebuild")? (()=>{ const rb=L.weeks.filter(w=>w.source==="rebuild"), scored=rb.every(w=>w.score_source);
        return noteMore("Week"+(rb.length>1?"s ":" ")+rb.map(w=>w.week).join(", ")+" totals rebuilt from box scores"+(scored? "; score from the week record" : "; no Yahoo score for "+(rb.length>1?"them":"it")),
          "No pull carried Yahoo's finals for "+(rb.length>1?"those weeks":"that week")+": the category totals count each team's active slots per the pinned lineups, today's roster on a day with none."+(scored? " The matchup score comes from the verified week record ("+rb.map(w=>w.score_source).join(", ")+")." : ""),
          scored? "" : "zneg"); })() : null)); }
  const sel=h("select",{class:"field",onchange:(e)=>{view=e.target.value; render();}},h("option",{value:"season"},"season to date"),h("option",{value:"week"},"this week only"));
  const top=L.power.slice();
  const powerCard=h("div",{class:"card"},h("h2",{},"Power rankings"),
    noteMore("Power = all-play win rate (each week vs all "+(N-1)+") · Luck = actual minus all-play",
      "All-play: each week every team is scored against all "+(N-1)+" others on the nine categories (a tie counts half). Power = the season's all-play win rate, recomputed every morning. Luck = the actual category win rate (Yahoo's matchup scores) minus the all-play rate: positive means the schedule has been kind."),
    h("div",{class:"tablebox"},h("table",{id:"lg-power",class:"lg"},
      h("tr",{},h("th",{class:"num"},"#"),h("th",{},"team"),h("th",{class:"num"},"all-play"),h("th",{},""),h("th",{class:"num"},"W–L–T"),h("th",{class:"num"},"actual"),h("th",{class:"num"},"luck")),
      top.map(x=>h("tr",{class:x.mine?"mine":""},h("td",{class:"num"},String(x.rank)),h("td",{class:"team","data-team":x.team},h("b",{},x.team),x.mine?h("span",{class:"chip mine"},"you"):null,h("small",{style:"display:block;color:var(--ink2)"},x.manager||"")),
        h("td",{class:"num"},x.allplay.pct==null?"–":(x.allplay.pct*100).toFixed(1)+"%"),h("td",{},h("span",{class:"bar",style:"width:"+Math.round((x.allplay.pct||0)*90)+"px"})),
        h("td",{class:"num"},x.allplay.w+"–"+x.allplay.l+"–"+x.allplay.t),h("td",{class:"num"},x.actual?x.actual.w+"–"+x.actual.l+"–"+x.actual.t:"–"),
        h("td",{class:"num"+(x.luck!=null&&x.luck<0?" zneg":"")},x.luck==null?"–":((x.luck>=0?"+":"")+(x.luck*100).toFixed(1)+" pts")))))));
  // owner 2026-10-26 ("Standings card + fix records"): Yahoo's standings from the latest pull that carries them, the playoff
  // line under 8th, the distance from it in category games, and the kit's week records checked against Yahoo's W-L-T
  const S=L.standings, rec3=(a)=>a[0]+"–"+a[1]+"–"+a[2];
  const vsl=(v)=>v==null?"–":(v>0? "+"+v : (v<0? "−"+(-v) : "0"));
  const stCard=h("div",{class:"card",id:"lg-standings-card"},h("h2",{},"Standings"),
    !S? h("div",{class:"zero"},"No Yahoo standings pinned on or before "+D.date+" (the morning pull carries them from 2026-10-27).")
    : h("div",{},
        noteMore("Yahoo, as of "+S.pull_date+" · dashed line = playoff line (top "+S.playoff_teams+") · vs line in category games",
          "Yahoo's standings as of "+S.pull_date+". The dashed line is the playoff line: the top "+S.playoff_teams+" of "+S.rows.length+" make it. "+
          "vs line = category games ahead of 9th (+) for the top "+S.playoff_teams+", behind "+S.playoff_teams+"th (−) for the rest."),
        h("div",{class:"tablebox"},h("table",{id:"lg-standings",class:"lg"},
          h("tr",{},h("th",{class:"num"},"#"),h("th",{},"team"),h("th",{class:"num"},"W–L–T"),h("th",{class:"num"},"win %"),h("th",{class:"num"},"vs line"),h("th",{class:"num"},"waiver")),
          S.rows.map(r=>h("tr",{class:[r.mine?"mine":"", r.rank===S.playoff_teams?"cut":""].join(" ").trim()},
            h("td",{class:"num"},String(r.rank)),
            h("td",{class:"team","data-team":r.team},h("b",{},r.team),r.mine?h("span",{class:"chip mine"},"you"):null,h("small",{style:"display:block;color:var(--ink2)"},r.manager||"")),
            h("td",{class:"num"},r.w+"–"+r.l+"–"+r.t),h("td",{class:"num"},r.pct.toFixed(3).replace(/^0/,"")),
            h("td",{class:"num"+(r.vs_line!=null&&r.vs_line<0?" zneg":"")},vsl(r.vs_line)),h("td",{class:"num"},r.waiver==null?"–":String(r.waiver)))))),
        S.check.mismatches.length
          ? h("p",{class:"note zneg"},"Yahoo's W–L–T differs from the kit's week records for "+S.check.mismatches.map(m=>m.team+" (kit "+rec3(m.kit)+", Yahoo "+rec3(m.yahoo)+")").join("; ")+".")
          : h("p",{class:"note"},"Yahoo's W–L–T matches the kit's week records for all "+S.check.teams_checked+" teams (finished week"+(S.check.finished_weeks.length===1?" ":"s ")+S.check.finished_weeks.join(", ")+").")));
  // owner 2026-12-07 ("Remove 2 deck panels"): the FAAB winning-bids panel was removed; D.faab stays in the page data.
  p.append(stCard, powerCard, h("div",{class:"card"},h("h2",{},"League categories"),h("div",{class:"pick"},h("label",{},"view ",sel)),box));
  render();
})();

// ---- tabs, footer ----
(function(){ const defs=[["today","Today"],["trade","Trade Analyzer"],["fa","Free Agents"],["board","Board"],["draft","Draft Check"],["week","Week"],["league","League"]];
  const tabs=$("#tabs"); let cur="today";
  try{ const s=localStorage.getItem("deck-tab"); if(s&&defs.some(d=>d[0]===s)) cur=s; }catch(e){}
  const hash=(location.hash||"").replace("#",""); if(defs.some(d=>d[0]===hash)) cur=hash;
  function show(id){ cur=id;
    for(const [k] of defs){ document.getElementById("pane-"+k).hidden = k!==id; }
    [...tabs.children].forEach((b,i)=>b.setAttribute("aria-selected",String(defs[i][0]===id)));
    try{ localStorage.setItem("deck-tab",id); }catch(e){}
  }
  for(const [id,label] of defs) tabs.append(h("button",{role:"tab","aria-selected":"false","data-tab":id,onclick:()=>show(id)},label));
  show(cur);
  $("#foot").textContent="Built "+D.generated_utc+" from the morning records — lines "+D.brief.lines+", league state as-of "+D.league.as_of+", engine "+(D.band_engine||"?")+". The page proposes; it changes nothing. Record: report/season/deck_record_"+D.date+(D.refresh&&D.refresh.phase==="pm"?"_pm":"")+".json";
})();
</script>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--out", default=os.path.join(KIT, "report", "season"), help="output folder (default report/season)")
    # owner 2026-10-28: the 3 PM run's rebuild, written beside the morning's page as deck_<date>_pm.html
    ap.add_argument("--phase", choices=("am", "pm"), default="am")
    a = ap.parse_args()
    paths = default_paths(a.date, a.phase)
    sfx = "_pm" if a.phase == "pm" else ""
    refresh_note = ""
    if a.phase == "pm":  # owner 2026-11-06: the lineup side recomputed from the 3 PM roster and status; odds stay the 5 AM's
        pm_wm, why = afternoon_lineup_refresh(a.date)
        if pm_wm:
            paths["week_matchup"] = pm_wm; refresh_note = "; lineup side refreshed (week_matchup_" + a.date + "_pm.json)"
        else:
            refresh_note = "; lineup refresh did not run (" + why + "), the 5 AM record stands"
    try:
        html, data, record = build(paths, a.date, phase="pm") if a.phase == "pm" else build(paths, a.date)
    except DeckError as e:
        print(f"SEASON DECK: FAIL — {a.date}: {e}"); sys.exit(1)
    outdir = a.out; os.makedirs(outdir, exist_ok=True)
    # owner 2026-10-21, decision B: the page takes its published name only after it drew itself in a headless browser
    # (deck_render_check.py). On 10/21 a page whose script threw was published with no tabs; a page that fails, or
    # that no browser could check, is kept as deck_<date>.failed.html and the step FAILs, leaving nothing to publish.
    import deck_render_check as DRC
    op = os.path.join(outdir, f"deck_{a.date}{sfx}.html"); tmp = os.path.join(outdir, f"deck_{a.date}{sfx}.check.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(html)
    res = DRC.check(tmp)
    if res["status"] != "PASS":
        failed = os.path.join(outdir, f"deck_{a.date}{sfx}.failed.html"); os.replace(tmp, failed)
        print(f"SEASON DECK: FAIL — {a.date}: render {res['status']}: {'; '.join(res['reasons'])} "
              f"(page kept as deck_{a.date}{sfx}.failed.html; deck_{a.date}{sfx}.html not written)")
        sys.exit(1)
    os.replace(tmp, op)
    record["render"] = dict(status="PASS", tabs=res["tabs"], page_errors=0, browser=res["browser"])
    rp = os.path.join(outdir, f"deck_record_{a.date}{sfx}.json"); json.dump(record, open(rp, "w", encoding="utf-8"), indent=1)
    print(f"SEASON DECK: PASS — {a.date}{' (afternoon refresh)' if sfx else ''}: report/season/deck_{a.date}{sfx}.html ({record['panes']} panes, {record['board_rows']} board rows, "
          f"{record['status_rows']} status rows; record deck_record_{a.date}{sfx}.json pins {len(record['inputs'])} inputs; "
          f"render: {len(res['tabs'])} tabs, 0 page errors{refresh_note})"
          # owner 2026-11-09 (runner pick B1): an absent input is recorded (GAUNTLET decision 4) and named here, never silent
          + "".join(f"; absent: {', '.join(ab)}" for ab in [sorted(k for k, v in record["inputs"].items() if not v["present"])] if ab)
          + "".join(f"; rostered with no board row: {', '.join(nb)}" for nb in [record["join"].get("not_on_board")] if nb))


if __name__ == "__main__":
    main()
