#!/usr/bin/env python3
"""The morning run (in-season tool; Council 2026-10-19 decisions 6 and 7: a fresh session each morning, record and
propose only). The steps, each a gate in the sense of scripts/gates.py (exit 0 AND its PASS line, or FAIL; a
failed step stops the run and later steps are SKIPPED):

  - preflight (fatal)            scripts/independent_audit/preflight.py --spec scripts/independent_audit/morning_preflight.json
                                   (owner 2026-10-21: the run's preconditions — checkout, deck repo, briefs, remote; not playwright,
                                   which only the deck step needs and which fails that step closed)
  0 league live (non-fatal)      scripts/league_live.py --as-of <today>        (rosters from the session transcript: Flaim's
                                   Yahoo read first, FantasyBot when it is missing or incomplete — owner 2026-10-21; a failed
                                   pull keeps the last league_state.json and the brief says so — owner 2026-10-20)
  1 box scores for yesterday      scripts/box_pull.py --date <yesterday>        (ESPN + Basketball-Reference)
  2 season lines                  scripts/season_lines.py --date <today>        (preseason line + actuals, priors registered)
  3 season board                  scripts/season_board.py --date <today>
  4 status feed                   scripts/status_feed.py --date <today> then --check on that day's file (Yahoo letters + ESPN feed, receipts)
  4a fact check (non-fatal)       scripts/fact_check.py --date <today>          (names the notes and clubs in the pool that the
                                   box scores contradict, changes nothing; owner 2026-12-29)
  4b transactions (fetch only)    scripts/transactions.py --date <today>        (ESPN transactions feed, last 3 days; owner 2026-10-20)
  4c matchup live (non-fatal)     scripts/matchup_live.py --date <today>       (FantasyBot matchup pin; owner 2026-10-20 item 2)
  5 daily brief on the season pool  SEASON_POOL=data/season/pool_season.csv scripts/daily_brief.py --date <today>
  5b week matchup (non-fatal)     scripts/week_matchup.py --date <today>       (Yahoo's totals to date + projected, Yahoo's
                                   available-player list for the pickup scan; owner 2026-10-21. Its line names the week's
                                   best pickup, stream or keep, and the pickups left; owner 2026-12-22)
  5c league table, 5d form board (non-fatal)     scripts/league_table.py --date <today>       (all 12 teams' totals, ranks, all-play power ranking)
  6 season deck                   scripts/season_deck.py --date <today>        (render-checked before it is written)

Writes report/briefs/morning_<date>.json (every step's command, exit, PASS line, tail), appends each step's verdict to
the run-ledger report/run-ledger.jsonl as 'morning: <step>' (scripts/run_ledger.py, 2026-10-21), and prints
'MORNING: PASS — ...' / 'MORNING: FAIL' with the first failing step. Nothing here changes a projection line, a
tag or a roster: the season files are derived, the brief proposes.

    python3 scripts/morning.py [--date YYYY-MM-DD] [--no-fetch] [--seasons 10000] [--since ISO-TIME]
--since (GAUNTLET 2026-10-21 item 7) goes to the two transcript readers, league live and matchup live: the persistent
runner passes its start time so an earlier day's FantasyBot pull in the same transcript never counts as today's.
"""
import argparse
import datetime
import json
import os
import re
import shlex
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_ledger  # noqa: E402

KIT = os.path.dirname(HERE)
PY = sys.executable
BRIEFS = os.path.join(KIT, "report", "briefs")


PREFLIGHT_SPEC = os.path.join(HERE, "independent_audit", "morning_preflight.json")


def _week_of(date):
    """The fantasy week containing date, from the kit's calendar (report/schedule/build_schedule.weeks)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_schedule", os.path.join(KIT, "report", "schedule", "build_schedule.py"))
    bs = importlib.util.module_from_spec(spec); spec.loader.exec_module(bs)
    d = datetime.date.fromisoformat(date)
    return next(n for n, s, e in bs.weeks() if s <= d <= e)


def _last_day_of_week(date):
    """True on the last day of date's fantasy week. A two-week matchup (weeks 7 and 17) holds a Sunday in its middle, so
    "is it Sunday" is not the question (owner 2026-12-22, council step 4)."""
    nxt = (datetime.date.fromisoformat(date) + datetime.timedelta(days=1)).isoformat()
    try:
        return _week_of(nxt) != _week_of(date)
    except StopIteration:   # outside the calendar: no week starts next
        return False


def steps(date, fetch=True, seasons=10000, since=None):
    y = (datetime.date.fromisoformat(date) - datetime.timedelta(days=1)).isoformat()
    season_pool = os.path.join(KIT, "data", "season", "pool_season.csv")
    # step 0, fatal (owner 2026-10-21, independent-audit adoption): the run's preconditions first, so a missing deck repo,
    # browser or remote prints one FAIL line instead of a silent half-run (10/21 runner: "deck still missing").
    st = [dict(name="preflight", cmd=[PY, os.path.join(HERE, "independent_audit", "preflight.py"), "--spec", PREFLIGHT_SPEC],
               cwd=KIT, pass_re=r"^PREFLIGHT: PASS", env={})]
    tail = ["--since", since] if since else []
    if fetch:  # owner 2026-10-20: live rosters from FantasyBot; non-fatal, the last paste stands on a failed pull
        st.append(dict(name="league live", cmd=[PY, os.path.join(HERE, "league_live.py"), "--as-of", date] + tail, cwd=KIT,
                       pass_re=r"^LEAGUE LIVE: PASS", env={}, fatal=False))
        st.append(dict(name="matchup live", cmd=[PY, os.path.join(HERE, "matchup_live.py"), "--date", date] + tail, cwd=KIT,
                       pass_re=r"^MATCHUP LIVE: PASS", env={}, fatal=False))
        st.append(dict(name=f"box scores {y}", cmd=[PY, os.path.join(HERE, "box_pull.py"), "--date", y], cwd=KIT, pass_re=r"^BOX PULL: PASS", env={}))
        # audit finding F1 (2026-11-12) made the manager log a step here. Owner 2026-12-08 froze its input (the Runner no
        # longer calls get_transactions), so it HALTed every morning and the watchdog read a false ALERT (validation
        # report 2026-12-10, F1). Owner pick 2026-12-10 ("Quiet step, then watch"): not run; the moves on record stand.
        # To restore it, un-freeze the Runner's get_transactions call first, then put the step back after box scores.
    # owner 2026-10-27 (build 4, "capture now"): what yesterday's flagged players then did, from yesterday's status
    # file and box record; append-only ledger, non-fatal (a day with neither file is named, not guessed)
    st.append(dict(name="tag outcomes", cmd=[PY, os.path.join(HERE, "tag_outcomes.py"), "--date", y], cwd=KIT,
                   pass_re=r"^TAG OUTCOMES: PASS", env={}, fatal=False))
    # owner 2026-11-05 ("track these on a ledger ... hit/miss rate"): yesterday's start/sit suggestions against the
    # lineup the owner locked and the night's box lines; append-only ledger + scorecard, non-fatal (a day whose box
    # scores are not in yet waits; a missing lineup pin is named in the row)
    st.append(dict(name="lineup log", cmd=[PY, os.path.join(HERE, "lineup_log.py"), "--date", date], cwd=KIT,
                   pass_re=r"^LINEUP LOG: PASS", env={}, fatal=False))
    # owner 2026-11-02 (runner finding 2): the accuracy card's Markdown re-rendered from its record every morning, so a
    # render fault never leaves an empty file on the branch for a week; non-fatal
    st.append(dict(name="accuracy render", cmd=[PY, os.path.join(HERE, "accuracy_week.py"), "--render"], cwd=KIT,
                   pass_re=r"^ACCURACY RENDER: PASS", env={}, fatal=False))
    st += [dict(name="season lines", cmd=[PY, os.path.join(HERE, "season_lines.py"), "--date", date], cwd=KIT, pass_re=r"^SEASON LINES: PASS", env={}),
           # owner 2026-10-27 (build 2): the minutes-trend candidate line, scaled from the season lines just written;
           # candidate only (nothing reads it; the Sunday snapshot and the Monday accuracy card grade it); non-fatal
           dict(name="minutes line", cmd=[PY, os.path.join(HERE, "minutes_line.py"), "--date", date], cwd=KIT,
                pass_re=r"^MINUTES LINE: PASS", env={}, fatal=False),
           # owner 2026-11-12 (card: "Split threes into attempts and %"): the threes-split candidate line, from the season
           # lines just written; candidate only (the Sunday snapshot and the Monday accuracy card grade it); non-fatal
           dict(name="threes line", cmd=[PY, os.path.join(HERE, "threes_line.py"), "--date", date], cwd=KIT,
                pass_re=r"^THREES LINE: PASS", env={}, fatal=False),
           # owner 2026-12-21 (card: "Shadow candidate now (Recommended)"): the usage-share candidate line, from the season
           # lines just written; candidate only (the Sunday snapshot and the Monday accuracy card grade it); non-fatal
           dict(name="usage line", cmd=[PY, os.path.join(HERE, "usage_line.py"), "--date", date], cwd=KIT,
                pass_re=r"^USAGE LINE: PASS", env={}, fatal=False),
           dict(name="season board", cmd=[PY, os.path.join(HERE, "season_board.py"), "--date", date], cwd=KIT, pass_re=r"^SEASON BOARD: PASS", env={}),
           dict(name="status feed", cmd=["bash", "-c", f"{shlex.quote(PY)} {shlex.quote(os.path.join(HERE, 'status_feed.py'))} --date {date} && "
                                                  f"{shlex.quote(PY)} {shlex.quote(os.path.join(HERE, 'status_feed.py'))} --check "
                                                  f"{shlex.quote(os.path.join(KIT, 'data', 'status', f'status_{date}.json'))}"],
                cwd=KIT, pass_re=r"^STATUS GATE: PASS", env={}),
           # owner 2026-12-29 ("1", fix plus warning; D-FC-1): the notes and clubs the box scores contradict, named for the
           # brief, the waiver scan's status line and the deck's Today tab; it changes nothing; non-fatal (with no record
           # each of the three says that notes and clubs were not checked)
           dict(name="fact check", cmd=[PY, os.path.join(HERE, "fact_check.py"), "--date", date], cwd=KIT,
                pass_re=r"^FACT CHECK: PASS", env={}, fatal=False)]
    if fetch:  # owner 2026-10-20: waivers and signings (Kevin Porter Jr.) reach the brief; an unreachable feed is recorded, not fatal
        st.append(dict(name="transactions", cmd=[PY, os.path.join(HERE, "transactions.py"), "--date", date], cwd=KIT,
                       pass_re=r"^TRANSACTIONS: PASS", env={}))
    st += [
           # owner 2026-10-26 ("full pairings + results so far"): the schedule file's played block, recompiled from
           # data/weeks so the simulator starts each season from the weeks already final; non-fatal (the last
           # schedule file stands)
           dict(name="league pairings", cmd=[PY, os.path.join(HERE, "league_pairings.py")], cwd=KIT,
                pass_re=r"^LEAGUE PAIRINGS: PASS", env={}, fatal=False),
           ] + ([
           # owner 2026-10-26 ("re-measure the ranges every Monday"; "build the real-schedule re-measurement"): the
           # assumption sweep on today's rosters and the season pool, every variant through league_sim on the real
           # schedule, its inputs pinned in a dated folder; before the brief so Monday's brief quotes it; non-fatal (the
           # last record stands and the brief names its date)
           dict(name="season sweep", cmd=[PY, os.path.join(HERE, "redteam", "sweep.py"),
                                          "--season", os.path.join(KIT, "data", "league_state.json"), season_pool,
                                          "--real-schedule", os.path.join(KIT, "data", "league_schedule.json"),
                                          "--out", os.path.join(KIT, "report", "after-reports", f"redteam-{date}-season", "sweep.json")],
                cwd=KIT, pass_re=r"^SWEEP: ", env={}, fatal=False)] if datetime.date.fromisoformat(date).weekday() == 0 else []) + ([
           # owner 2026-10-27 (the weekly accuracy card): the Sunday before a week, record its forecasts (the owner's
           # matchup and every matchup) and snapshot the season lines they rest on; non-fatal
           dict(name="next week forecasts", cmd=[PY, os.path.join(HERE, "weekly_preview.py"), "--week", str(_week_of(date) + 1),
                                                 "--record", "--league", "--snapshot"],
                cwd=KIT, pass_re=r"^WEEKLY PREVIEW: PASS", env={"SEASON_POOL": season_pool}, fatal=False)]
           if _last_day_of_week(date) else []) + [
           # owner 2026-10-31 ("take espn injury return as a variable title odds in a separate section"; "Proceed with
           # recommendations", 4a): the IL-return scenario range before the brief, so the brief and the deck draw it
           # from the record; non-fatal (no record, no section; the headline never reads it)
           dict(name="il return", cmd=[PY, os.path.join(HERE, "il_return.py"), "--date", date, "--seasons", str(seasons)], cwd=KIT,
                pass_re=r"^IL RETURN: PASS", env={"SEASON_POOL": season_pool}, fatal=False),
           dict(name="daily brief", cmd=[PY, os.path.join(HERE, "daily_brief.py"), "--date", date, "--seasons", str(seasons)], cwd=KIT,
                pass_re=r"^wrote report/briefs/brief_", env={"SEASON_POOL": season_pool}),
           # owner 2026-10-31 (the decision log): the brief's top pair to the recommendations ledger and every unlogged
           # seat-10 move from the league-moves records to the moves ledger, both append-only (owner 2026-11-09: and a
           # moves_rejoin row for a logged move the current join rule re-matches); non-fatal (a day the
           # brief failed is a day with no row, named by the grader, never guessed)
           dict(name="decision log", cmd=[PY, os.path.join(HERE, "decision_log.py"), "--brief", date, "--moves", "--rejoin"], cwd=KIT,
                pass_re=r"^DECISION LOG: PASS", env={}, fatal=False)] + ([
           # Mondays: grade every recommendation whose window has elapsed on the season board; non-fatal
           dict(name="decision grades", cmd=[PY, os.path.join(HERE, "decision_grade.py"), "--as-of", date], cwd=KIT,
                pass_re=r"^DECISION GRADE: PASS", env={}, fatal=False),
           # owner 2026-11-09 ("Band + staleness"): the week's preview names the two teams' roster moves since its
           # Sunday rosters (this morning's league-moves record included); its forecast is untouched; non-fatal
           dict(name="preview staleness", cmd=[PY, os.path.join(HERE, "weekly_preview.py"), "--week", str(_week_of(date)),
                                               "--stale-note", date], cwd=KIT,
                pass_re=r"^WEEKLY PREVIEW: PASS", env={}, fatal=False),
           # owner 2026-11-11 ("updating tables every Monday ... replacing the Movers tab"): the draft-day system
           # beside the season so far (picks, the card's first choices, league forecast vs standings, categories,
           # every player), one dated record the deck's Draft Check tab draws; display only, non-fatal (no record,
           # the tab shows the last one or says there is none)
           dict(name="draft check", cmd=[PY, os.path.join(HERE, "draft_check.py"), "--date", date], cwd=KIT,
                pass_re=r"^DRAFT CHECK: PASS", env={}, fatal=False)] if datetime.date.fromisoformat(date).weekday() == 0 else []) + [
           # owner 2026-11-10 (audit item F5): the day's title share beside the brief before it; when it moved by
           # more than the sampling error of the difference, the kit merges and roster moves between the two runs
           # are named; display only, non-fatal
           dict(name="title watch", cmd=[PY, os.path.join(HERE, "title_watch.py"), "--date", date], cwd=KIT,
                pass_re=r"^TITLE WATCH: PASS", env={}, fatal=False),
           # owner 2026-10-21: the week's categories to date + projected, for the deck's Today tab; non-fatal (the
           # deck then draws a "no record" line instead of the card)
           dict(name="week matchup", cmd=[PY, os.path.join(HERE, "week_matchup.py"), "--date", date], cwd=KIT,
                pass_re=r"^WEEK MATCHUP: PASS", env={"SEASON_POOL": season_pool}, fatal=False),
           # owner 2026-11-10 (pick "Decision card + watchdog"): the brief's top pairs in the return-on-time world,
           # the top pair under the availability band, and this week beside the season (the week card above scored
           # the pairs); display only, the brief is untouched; non-fatal (no record, no card on the deck)
           dict(name="decision card", cmd=[PY, os.path.join(HERE, "decision_card.py"), "--date", date, "--seasons", str(seasons)],
                cwd=KIT, pass_re=r"^DECISION CARD: PASS", env={"SEASON_POOL": season_pool}, fatal=False),
           # owner 2026-10-23 (Build 1): every team's totals, ranks and the all-play power ranking for the deck's League
           # tab, from the pulls already on disk; non-fatal (the deck then draws a "no record" line)
           dict(name="league table", cmd=[PY, os.path.join(HERE, "league_table.py"), "--date", date], cwd=KIT,
                pass_re=r"^LEAGUE TABLE: PASS", env={}, fatal=False),
           # owner 2026-10-23: minutes, starts, role and per-36 rates per rostered player and free agent from the box
           # scores on disk, for the Movers tab and the free-agent list; non-fatal (the deck draws a "no record" line)
           dict(name="form board", cmd=[PY, os.path.join(HERE, "form_board.py"), "--date", date], cwd=KIT,
                pass_re=r"^FORM BOARD: PASS", env={}, fatal=False),
           dict(name="season deck", cmd=[PY, os.path.join(HERE, "season_deck.py"), "--date", date], cwd=KIT,
                pass_re=r"^SEASON DECK: PASS", env={})]
    return st


def _tree(root):
    """{path: status} for every change git reports under the kit, or None outside a git checkout."""
    p = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=root, capture_output=True, text=True)
    if p.returncode != 0:
        return None
    out = {}
    for line in p.stdout.splitlines():
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        out[path] = line[:2]
    return out


def _wrote(before, after):
    """The paths a step added or changed, measured from the tree rather than declared by the script (owner 2026-10-26,
    option 2A): a new output script appears here without being named anywhere."""
    if before is None or after is None:
        return None
    return sorted(p for p, st in after.items() if before.get(p) != st)


def print_manifest(rec):
    """The block the runner commits. Never a confident empty list: outside a git checkout it says so."""
    w = rec.get("wrote")
    if not isinstance(w, list):
        print(f"WROTE: {w}")
        return
    print(f"WROTE: {len(w)} path(s)")
    for p in w:
        print("  " + p)


def run_steps(st, out, ledger=None, root=None):
    """Run the steps in order; with `ledger` (main passes run_ledger.LEDGER) each step's verdict is appended to the
    run-ledger as 'morning: <step>' — non-fatally: a ledger that cannot be written never fails the morning run."""
    rec = dict(ran_at_utc=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), steps=[], verdict="PASS")
    failed = False
    root = root or KIT
    seen = _tree(root)
    attributed = seen is not None
    for s in st:
        if failed:
            rec["steps"].append(dict(name=s["name"], verdict="SKIPPED", cmd=" ".join(shlex.quote(c) for c in s["cmd"]))); continue
        env = dict(os.environ); env.update(s.get("env") or {})
        env["KIT_LEDGER_PARENT"] = "morning"  # the step scripts then leave the ledger row to run_steps (D5)
        p = subprocess.run(s["cmd"], cwd=s["cwd"], capture_output=True, text=True, env=env)
        lines = (p.stdout + "\n" + p.stderr).splitlines()
        hits = [ln.strip() for ln in lines if re.search(s["pass_re"], ln)]
        verdict = "PASS" if p.returncode == 0 and hits else "FAIL"
        after = _tree(root)
        wrote = _wrote(seen, after)
        seen = after
        rec["steps"].append(dict(name=s["name"], cmd=" ".join(shlex.quote(c) for c in s["cmd"]), exit=p.returncode,
                                 pass_line=hits[-1] if hits else "", verdict=verdict, wrote=wrote,
                                 tail=[ln for ln in lines if ln.strip()][-6:]))
        if verdict == "FAIL":
            if s.get("fatal", True):
                failed = True; rec["verdict"] = "FAIL"
            else:
                rec["steps"][-1]["verdict"] = "FAIL (non-fatal)"
        if ledger:
            run_ledger.safe_record("morning: " + s["name"], verdict, rec["steps"][-1]["pass_line"], ledger=ledger)
    if attributed:
        rec["wrote"] = sorted({p for st_ in rec["steps"] for p in (st_.get("wrote") or [])})
    else:
        rec["wrote"] = "unattributed (not a git checkout)"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    return rec


def resume_steps(st, out, ledger=None, root=None):
    """Owner 2026-11-11 (audit pick A): finish a morning that did not pass. The steps the day's record shows as PASS
    are kept as recorded and not run again; every other step (failed, failed non-fatally, skipped) runs in order.
    The record on disk becomes the merged one: the first run's time, each earlier attempt under `attempts` (its
    verdict and the steps that had not passed), and the step list in the run's own order. No record yet: a full run.
    Nothing left to do: the record is returned unchanged and nothing runs."""
    if not os.path.exists(out):
        return run_steps(st, out, ledger=ledger, root=root)
    with open(out, encoding="utf-8") as f:
        prior = json.load(f)
    kept = {s["name"]: s for s in prior.get("steps") or [] if s.get("verdict") == "PASS"}
    todo = [s for s in st if s["name"] not in kept]
    if not todo:
        return prior
    new = run_steps(todo, out + ".resume", ledger=ledger, root=root)
    os.remove(out + ".resume")
    ran = {s["name"]: s for s in new["steps"]}
    steps_ = [kept.get(s["name"]) or ran[s["name"]] for s in st]
    wrote = [prior.get("wrote"), new.get("wrote")]
    rec = dict(ran_at_utc=prior.get("ran_at_utc"), resumed_at_utc=new["ran_at_utc"], steps=steps_,
               verdict="FAIL" if any(s["verdict"] == "FAIL" for s in steps_) else "PASS",
               wrote=(sorted(set(wrote[0]) | set(wrote[1])) if all(isinstance(w, list) for w in wrote) else new.get("wrote")),
               attempts=(prior.get("attempts") or []) + [dict(
                   ran_at_utc=prior.get("resumed_at_utc") or prior.get("ran_at_utc"), verdict=prior.get("verdict"),
                   not_passed=[s for s in prior.get("steps") or [] if s.get("verdict") != "PASS"])])
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--no-fetch", action="store_true"); ap.add_argument("--seasons", type=int, default=10000)
    ap.add_argument("--since", help="the run's start (ISO time): league live and matchup live read only later transcript entries")
    ap.add_argument("--resume", action="store_true",
                    help="finish a morning that did not pass: run only the steps the day's record does not show as PASS "
                         "and merge the record (owner 2026-11-11). With no record for the day it is a full run")
    a = ap.parse_args()
    rec = (resume_steps if a.resume else run_steps)(steps(a.date, not a.no_fetch, a.seasons, a.since),
                                                    os.path.join(BRIEFS, f"morning_{a.date}.json"), ledger=run_ledger.LEDGER)
    for s in rec["steps"]:
        print(f"- {s['verdict']} · {s['name']}" + (f" · {s['pass_line']}" if s.get("pass_line") else "") +
              ("" if s["verdict"] != "FAIL" else " · " + " | ".join(s["tail"][-2:])))
    if rec["verdict"] == "PASS":
        again = f" (after {len(rec['attempts'])} earlier attempt(s))" if rec.get("attempts") else ""
        print(f"MORNING: PASS — {a.date}: {len(rec['steps'])} steps{again}; brief report/briefs/brief_{a.date}.md; record report/briefs/morning_{a.date}.json")
    else:
        first = next(s for s in rec["steps"] if s["verdict"] == "FAIL")
        print(f"MORNING: FAIL — {a.date}: step '{first['name']}' failed (exit {first['exit']}); later steps skipped; record report/briefs/morning_{a.date}.json")
    print_manifest(rec)   # owner 2026-10-26 (option 2A): the paths the runner commits, measured from the tree
    return 0 if rec["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
