#!/usr/bin/env python3
"""Live league intake from FantasyBot (owner 2026-10-20: "Build all 3"). The morning agent calls
get_my_roster once and get_league_team for each rival team; this script extracts those responses
mechanically from the session transcript (or a saved pull file), pins the raw pull under
data/source/fantasybot/, converts it to the transcription schema, and hands it to
league_intake.run() — the same name resolution, seat mapping, and halts as the owner's pastes.

Mapping, stated 2026-10-20 (plan-gate A2/A3/A4):
 - rival slots: FantasyBot reserve == "ir" -> IL, everything else -> BN (the sim only
   distinguishes IL from not-IL); my team keeps its Yahoo slots from get_my_roster
 - status: injury "Out" -> O (0.00), "Day-to-day" -> Q (0.50), null -> healthy; any other
   label halts (status_feed.tier would refuse it anyway)
 - names: FantasyBot "Yanic Konan Niederhäuser" -> the unpooled_il key "Y. Konan Niederhäuser";
   everything else through verify_rosters.norm (suffixes, accents, punctuation), misses halt

On any failure nothing is written over data/league_state.json and the exit is nonzero; the
morning run treats the step as non-fatal and the brief says the last paste still stands.

    python3 scripts/league_live.py --as-of 2026-10-20 [--transcript FILE | --pull FILE] [--since ISO-TIME]
--since (GAUNTLET 2026-10-21 item 7): only transcript entries stamped at or after this instant count. The persistent
morning runner keeps every day's pulls in one transcript; without it a skipped pull would pass yesterday's off as today's.

Flaim first (owner 2026-10-21, "Build A, B, C, D"): with --source auto (the default) the rosters come from the Flaim
connector's Yahoo read (scripts/flaim_live.py: every team's real Yahoo slot and status letter), pinned under
data/source/flaim/; FantasyBot is the fallback when the Flaim pull is missing or incomplete, and the run says why.
--source flaim / fantasybot forces one.
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import run_ledger  # noqa: E402
import league_intake  # noqa: E402
import league_moves  # noqa: E402
import status_feed  # noqa: E402
import team_updates  # noqa: E402

LEAGUE = "ANTI MARTIN MARTIN CLUB"
MY_TEAM = "KEL'EL YAXEL HALQUETA"
N_TEAMS = 12
PIN_DIR = os.path.join(KIT, "data", "source", "fantasybot")
TRANSCRIPTS = os.path.expanduser("~/.claude/projects/-home-user-fantasy-basketball-2026-27")
STATUS_OF = {None: "", "Out": "O", "Day-to-day": "Q", "Questionable": "Q",
             "Doubtful": "D"}  # owner 2026-10-21: D means doubtful (status_feed.TIERS, 0.25, D-IS-10)
ALIASES = {"Yanic Konan Niederhäuser": "Y. Konan Niederhäuser"}


class PullError(Exception):
    pass


def _loads(x):
    try:
        return json.loads(x)
    except (json.JSONDecodeError, TypeError):
        return None


def instant(s):
    """An ISO-8601 time (a trailing Z allowed) as an aware datetime, UTC when no zone is given; None if unreadable."""
    try:
        d = datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=datetime.timezone.utc)


def since_instant(since):
    """--since as an instant, or None when not given; an unreadable value halts rather than reading everything."""
    if since is None:
        return None
    t = instant(since)
    if t is None:
        raise PullError(f"--since {since!r} is not an ISO-8601 time")
    return t


def recent(o, since):
    """True when transcript entry o counts under since: always without since; with it, only an entry stamped at
    or after since (an entry with no readable stamp cannot be shown to be today's, so it does not count)."""
    if since is None:
        return True
    t = instant(o.get("timestamp")) if isinstance(o, dict) else None
    return t is not None and t >= since


def extract_pull(transcript, since=None):
    """Walk a session transcript jsonl for FantasyBot responses naming this league: the latest
    get_league_team per team (mode=="team", found) and the latest get_my_roster ("starters").
    since: only entries stamped at or after this ISO time count (see --since)."""
    since = since_instant(since)
    teams, mine = {}, None

    def walk(x):
        nonlocal mine
        if isinstance(x, str):
            if '"leagueName"' in x and LEAGUE in x:
                j = _loads(x)
                if isinstance(j, dict):
                    if j.get("mode") == "team" and j.get("found"):
                        teams[j["teamName"]] = j
                    elif "starters" in j:
                        mine = j
        elif isinstance(x, dict):
            # red-team 2026-12-18 B4: FantasyBot now sends prose text and the record as an object
            # (mcpMeta.structuredContent); take this league's object itself, as matchup_live does since #341
            if LEAGUE in str(x.get("leagueName", "")):
                if x.get("mode") == "team" and x.get("found") and x.get("teamName"):
                    teams[x["teamName"]] = x
                    return
                if "starters" in x:
                    mine = x
                    return
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    with open(transcript, encoding="utf-8") as f:
        for line in f:
            if LEAGUE not in line:
                continue
            o = _loads(line)
            if o is not None and recent(o, since):
                walk(o)
    return {"teams": teams, "mine": mine}


def check_pull(pull):
    teams, mine = pull["teams"], pull["mine"]
    if mine is None:
        raise PullError("no get_my_roster response in the pull")
    for j in list(teams.values()) + [mine]:
        if j.get("leagueName") != LEAGUE:
            raise PullError(f"league name {j.get('leagueName')!r} is not {LEAGUE!r}")
    rivals = [t for t in teams if t != MY_TEAM]
    if len(rivals) + 1 != N_TEAMS:
        raise PullError(f"{len(rivals)} rival team(s) + mine != {N_TEAMS}: {sorted(rivals)}")
    by_team = {t: [] for t in rivals + [MY_TEAM]}
    for r in to_rows(pull):
        by_team[r["fantasy_team"]].append(r["player"])
    faults = status_feed.roster_faults(by_team)
    if faults:
        raise PullError("roster check: " + "; ".join(faults))


def _status(injury, who):
    if injury not in STATUS_OF:
        raise PullError(f"unknown FantasyBot injury label {injury!r} on {who}: add it to STATUS_OF, do not guess")
    return STATUS_OF[injury]


def _row(team, slot, name, nba, positions, injury):
    return dict(fantasy_team=team, page=1, slot=slot, player=ALIASES.get(name, name), nba_team=nba or "",
                positions=",".join(positions) if isinstance(positions, list) else (positions or "").replace("/", ","),
                status=_status(injury, name))


def to_rows(pull):
    """The pull to the transcription schema (fantasy_team, page, slot, player, nba_team, positions, status)."""
    rows = []
    mine = pull["mine"]
    if mine is not None:
        for s in mine["starters"]:
            p = s.get("player")
            if p:
                rows.append(_row(MY_TEAM, s["slot"], p["name"], p.get("team"), p.get("positions") or p.get("position"), p.get("injury")))
        for key, slot in (("bench", "BN"), ("ir", "IL")):
            for p in mine.get(key) or []:
                rows.append(_row(MY_TEAM, slot, p["name"], p.get("team"), p.get("positions") or p.get("position"), p.get("injury")))
    for name, t in pull["teams"].items():
        if name == MY_TEAM:
            continue
        for grp in t["positions"]:
            for p in grp["players"]:
                slot = "IL" if p.get("reserve") == "ir" else "BN"
                rows.append(_row(name, slot, p["name"], p.get("team"), p.get("positions"), p.get("injury")))
    return rows


def newest_transcript():
    files = sorted(glob.glob(os.path.join(TRANSCRIPTS, "*.jsonl")), key=os.path.getmtime)
    if not files:
        raise PullError(f"no session transcript under {TRANSCRIPTS}")
    return files[-1]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--as-of", default=datetime.date.today().isoformat())
    ap.add_argument("--transcript", help="session transcript jsonl (default: the newest in the project dir)")
    ap.add_argument("--pull", help="a saved raw pull file instead of a transcript")
    ap.add_argument("--since", help="count only transcript entries at or after this ISO time (the run's start)")
    ap.add_argument("--out", default=league_intake.OUT)
    ap.add_argument("--pin-dir", default=PIN_DIR)
    ap.add_argument("--flaim-pin-dir", default=os.path.join(KIT, "data", "source", "flaim"))
    ap.add_argument("--ledger", default=run_ledger.LEDGER, help="run-ledger for a standalone run's row ('' to skip)")
    # owner 2026-10-26 (option 1A): am (the morning, default) writes league_moves_<date>.json and the day's baseline
    # copy; pm (the afternoon) writes league_moves_<date>_pm.json and never touches the morning's record
    ap.add_argument("--phase", choices=("am", "pm"), default="am")
    ap.add_argument("--news-dir", default=league_moves.OUTDIR)
    ap.add_argument("--source", choices=("auto", "flaim", "fantasybot"), default="auto",
                    help="auto (default): Flaim first, FantasyBot when the Flaim pull is missing or incomplete")
    a = ap.parse_args()
    import flaim_live as FL
    used, pull, rows, src_note = None, None, None, None
    tr = None
    if a.source in ("auto", "flaim"):
        try:
            if a.pull:
                pull = json.load(open(a.pull, encoding="utf-8"))
                if pull.get("source") != "flaim":
                    raise FL.PullError(f"{a.pull} is not a Flaim pull")
                src_note = {"file": os.path.relpath(a.pull, KIT) if a.pull.startswith(KIT) else a.pull, "method": "saved Flaim pull file"}
            else:
                tr = a.transcript or newest_transcript()
                pull = FL.extract_pull(tr, a.since)
                src_note = {"transcript": os.path.basename(tr),
                            "method": "mechanical json extraction of Flaim (Yahoo) tool results from the session transcript"}
                if a.since:
                    src_note["since"] = a.since
            FL.check_pull(pull)
            rows, used = FL.to_rows(pull), "flaim"
        except (FL.PullError, PullError, OSError, KeyError, ValueError) as e:
            if a.source == "flaim":
                print(f"LEAGUE LIVE: HALT — Flaim: {e}; league_state.json not touched (last paste stands)")
                return 1
            print(f"LEAGUE LIVE: Flaim pull not used — {e}; trying FantasyBot")
            if not a.pull and isinstance(pull, dict) and (pull.get("matchups") or pull.get("free_agents") or pull.get("daily")):
                # the week card reads Yahoo's matchup totals, available-player list and past days' lineups from this
                # pin (A, D, E); an earlier pin's lineups for this date are kept
                os.makedirs(a.flaim_pin_dir, exist_ok=True)
                fpin, _, fam = pin_paths(a.flaim_pin_dir, a.as_of, a.phase)
                keep = FL.keep_daily(pull, fam)
                with open(fpin, "w", encoding="utf-8") as f:
                    json.dump(keep, f, indent=1, ensure_ascii=False, sort_keys=True)
                    f.write("\n")
                print(f"LEAGUE LIVE: Flaim matchup/available-player/lineup responses pinned for the week card, "
                      f"{os.path.relpath(fpin, KIT) if fpin.startswith(KIT) else fpin}")
    if used is None:
        try:
            if a.pull:
                pull = json.load(open(a.pull, encoding="utf-8"))
                src_note = {"file": os.path.relpath(a.pull, KIT) if a.pull.startswith(KIT) else a.pull, "method": "saved FantasyBot pull file"}
            else:
                tr = tr or a.transcript or newest_transcript()
                pull = extract_pull(tr, a.since)
                src_note = {"transcript": os.path.basename(tr),
                            "method": "mechanical json extraction of FantasyBot tool results from the session transcript"}
                if a.since:
                    src_note["since"] = a.since
            check_pull(pull)
            rows, used = to_rows(pull), "fantasybot"
        except (PullError, OSError, KeyError) as e:
            print(f"LEAGUE LIVE: HALT — {e}; league_state.json not touched (last paste stands)")
            return 1
    pin_dir = a.flaim_pin_dir if used == "flaim" else a.pin_dir
    os.makedirs(pin_dir, exist_ok=True)
    pin, src, am_pin = pin_paths(pin_dir, a.as_of, a.phase)
    if used == "flaim":
        pull = FL.keep_daily(pull, am_pin)  # a second run for this date (the afternoon check) keeps the morning's lineups
    with open(pin, "w", encoding="utf-8") as f:
        json.dump(pull, f, indent=1, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    league_intake.write_rows(rows, src)
    try:
        pool = league_intake.load_pool()  # the deck pool, then the kit's in-season additions (owner 2026-10-21, option (b))
    except ValueError as e:
        print(f"LEAGUE LIVE: HALT — pool additions: {e}; league_state.json not touched (last paste stands)")
        return 1
    recap = json.load(open(league_intake.RECAP, encoding="utf-8"))
    abbr = {p["abbr"]: p["player"] for p in recap}
    draft, managers = {}, {}
    for p in recap:
        draft.setdefault(p["slot"], []).append(p["player"])
        managers[p["slot"]] = p["manager"]
    rel = lambda p: os.path.relpath(p, KIT) if p.startswith(KIT) else p
    if used == "flaim":
        sources = {"flaim": dict(src_note, pull_file=rel(pin), pull_sha256=sha(pin),
                                 view="Flaim connector (Yahoo, read-only): get_roster per team (current), get_matchups, get_free_agents"),
                   "transcription": {"file": rel(src), "sha256": sha(src),
                                     "method": "flaim_live.to_rows (mechanical; Yahoo slots and status letters for every team)"},
                   "draft_board": rel(league_intake.RECAP), "pool": league_intake.POOL_LABEL}
    else:
        sources = {"fantasybot": dict(src_note, pull_file=rel(pin), pull_sha256=sha(pin),
                                      view="FantasyBot connector: get_my_roster + get_league_team per rival team"),
                   "transcription": {"file": rel(src), "sha256": sha(src),
                                     "method": "league_live.to_rows (mechanical; rival slots BN/IL only)"},
                   "draft_board": rel(league_intake.RECAP), "pool": league_intake.POOL_LABEL}
    unpooled = (json.load(open(league_intake.UNPOOLED, encoding="utf-8"))["players"]
                if os.path.exists(league_intake.UNPOOLED) else {})
    old = json.load(open(a.out, encoding="utf-8")) if os.path.exists(a.out) else None
    if old is not None and a.phase == "am":
        old = am_baseline(a.as_of, a.news_dir, old)
    # owner 2026-11-11 (D3): a team change both Yahoo and an ESPN transactions item agree on is recorded and applied
    code = league_intake.run(src, a.out, pool, abbr, draft, a.as_of, managers, sources, unpooled,
                             team_ledger=team_updates.LEDGER, news_dir=a.news_dir, clubs_csv=team_updates.OVERRIDES)
    if code != 0:
        print("LEAGUE LIVE: HALT — intake refused the pull; league_state.json not touched (last paste stands)")
        return code
    new = json.load(open(a.out, encoding="utf-8"))
    if old is not None:
        rec, outp = record_moves(old, new, a.as_of, a.phase, a.news_dir)
        n = sum(len(m["added"]) + len(m["dropped"]) + len(m["to_il"]) + len(m["from_il"]) for m in rec["moves"])
        print(f"LEAGUE MOVES: PASS — {len(rec['moves'])} team(s) changed, {n} move(s), "
              f"{old['as_of']} to {new['as_of']} ({a.phase}); wrote {os.path.relpath(outp, KIT) if outp.startswith(KIT) else outp}")
    un = new.get("unpooled") or []   # owner 2026-10-26, option (a): never silent
    # owner 2026-11-09 ("Simulate them"): the season-lines step runs after this one and gives each a blended auto row
    # at 3+ games, and the simulator then counts him; so this line says "not in the deck pool", not "not simulated"
    flag = (f"; {len(un)} not in the deck pool (simulated once the season lines give an auto row, 3+ games): " + ", ".join(f"{u['player']} ({u['fantasy_team']}, {u['slot']})" for u in un)) if un else ""
    print(f"LEAGUE LIVE: PASS — rosters from {'Flaim (Yahoo)' if used == 'flaim' else 'FantasyBot'}, pinned {rel(pin)}{flag}")
    return 0


def pin_paths(pin_dir, as_of, phase="am"):
    """(pull pin, roster transcription, the morning's pull pin) for a run. Owner 2026-10-29 ("Fix like #225"): the 3 PM
    run pins under _pm names, so the morning's pull_<date>.json and its transcription stay as the morning records hashed
    them; the afternoon pin still starts from the morning's (keep_daily carries its lineups, matchups and list)."""
    sfx = "_pm" if phase == "pm" else ""
    return (os.path.join(pin_dir, f"pull_{as_of}{sfx}.json"), os.path.join(pin_dir, f"rosters_{as_of}{sfx}.transcribed.csv"),
            os.path.join(pin_dir, f"pull_{as_of}.json"))


BASELINE_LOOKBACK_DAYS = 7   # how far back the morning looks for the last am baseline (hand-set, owner 2026-10-26)


def am_baseline(date, news_dir, fallback):
    """The state the previous morning produced, when one of the last BASELINE_LOOKBACK_DAYS days left a copy; else the
    state on disk. Without this a morning re-run made after that day's afternoon run would diff against the afternoon
    state and call the result an overnight record (owner 2026-10-26, consequence (b))."""
    try:
        d0 = datetime.date.fromisoformat(date)
    except ValueError:
        return fallback
    for back in range(1, BASELINE_LOOKBACK_DAYS + 1):
        p = os.path.join(news_dir, f"league_state_am_{(d0 - datetime.timedelta(days=back)).isoformat()}.json")
        if os.path.exists(p):
            try:
                return json.load(open(p, encoding="utf-8"))
            except (OSError, ValueError):
                return fallback
    return fallback


def record_moves(old, new, date, phase, news_dir):
    """Write the phase's moves record; on the morning also keep a copy of the state it produced as the next morning's
    baseline. Returns (record, path) as league_moves.write_record does."""
    os.makedirs(news_dir, exist_ok=True)
    rec, outp = league_moves.write_record(old, new, date, out=league_moves.record_path(date, phase, news_dir), phase=phase)
    if phase == "am":
        with open(os.path.join(news_dir, f"league_state_am_{date}.json"), "w", encoding="utf-8") as f:
            json.dump(new, f, indent=1, ensure_ascii=False); f.write("\n")
    return rec, outp


def main():
    """_main(), then one ledger row for a standalone run (owner 2026-10-23, D5): PASS on exit 0, FAIL on a HALT;
    silent under morning.py, which records the step itself."""
    led = [a for a in sys.argv[1:] if a.startswith("--ledger")]
    code = _main()
    ledger = run_ledger.LEDGER
    if led:
        ledger = led[0].split("=", 1)[1] if "=" in led[0] else sys.argv[sys.argv.index(led[0]) + 1]
    if ledger:
        run_ledger.standalone_record("league_live", "PASS" if code == 0 else "FAIL", f"exit {code}", ledger=ledger)
    return code


if __name__ == "__main__":
    sys.exit(main())
