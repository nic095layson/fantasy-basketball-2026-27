#!/usr/bin/env python3
"""The morning's facts against the box scores (owner 2026-12-29, "1": fix plus warning; D-FC-1).

The notes and clubs in the player pool are typed by hand, and nothing re-read them: Jusuf Nurkic's October note said "never
plays" for a month after his first game back. Each morning this names what the box scores contradict and changes nothing:

  notes   a player the tool counts as never playing (an out or recovery tag, hoops.availability 0) who played a
          regular-season game in the last PLAYED_DAYS days, on or after the day his note was set
  clubs   a player whose club in the season pool or in the Board's file is not the one he last played for, when that game
          was on or after the day his club was last set (team_updates.standing). A row built this morning from Yahoo's list
          ("auto:") carries today's club already and is passed over
  idle    a player the tool counts on who has no game in IDLE_DAYS days while his club played IDLE_CLUB_GAMES or more (or who
          has no club) and has not been on ESPN's injury feed in the last PLAYED_DAYS days. Not checked on a day the feed was
          not read

Writes data/season/fact_check_<date>.json. The brief prints it under its header and at the end of the waiver scan's status
line (which the morning report quotes), and the deck's Today tab shows it. A named fact is corrected by hand on the owner's
word: data/tag_overrides.csv or data/club_overrides.csv. The three windows are hand-set and registered (D-FC-1).

    python3 scripts/fact_check.py --date 2026-12-30
Prints 'FACT CHECK: PASS — ...' (the check ran; the line names what it found) and exits 0, or FAIL and exits 1.
"""
import argparse
import csv
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import box_pull as BP  # noqa: E402
import co_gm as CG  # noqa: E402
import season_lines as SL  # noqa: E402
import team_updates as TU  # noqa: E402

KIT = os.path.dirname(HERE)
SEASON = os.path.join(KIT, "data", "season")
STATUS = os.path.join(KIT, "data", "status")
PLAYED_DAYS = 7
IDLE_DAYS = 30
IDLE_CLUB_GAMES = 10
AUTO = "auto:"      # how a row the season lines built from Yahoo's list or the box scores opens its note
TAIL = 6            # names the status line prints before it counts the rest
UNREAD = "Players who stopped playing were not looked for: ESPN's injury feed was not read today."


def played(records, before):
    """(find, club_days): find(name) gives a player's regular-season games before `before` as [(date, club, minutes), oldest
    first], under any spelling the box scores or the pool used; club_days {club: {dates it played}}. Clubs in pool codes. A
    team the season schedule does not list is no club: ESPN files the All-Star games as regular season too."""
    log, key_of, club_days = {}, {}, {}
    nba = CG.games_left(CG.load_games(), "", "9999")      # {club: games}: the thirty clubs of the schedule
    for a in sorted(records, key=lambda r: r.get("date") or ""):
        if not a.get("date") or a["date"] >= before:
            continue
        regular = {g["espn_id"] for g in a.get("games") or [] if g.get("season_type") == 2}
        for p in a.get("players") or []:
            if p.get("game") not in regular:
                continue
            club = CG.TEAM_CODE.get(p["team"], p["team"])
            if club not in nba:
                continue
            club_days.setdefault(club, set()).add(a["date"])
            if p.get("dnp") or not (p.get("min") or 0) > 0:
                continue
            names = [n for n in (p["name"], p.get("pool_name")) if n]
            key = next((key_of[n] for n in names if n in key_of), names[0])
            for n in names:
                key_of.setdefault(n, key)
            t = log.setdefault(key, dict(names=set(), games=[]))
            t["names"].update(names); t["games"].append((a["date"], club, p["min"]))
    find = SL.finder(log)
    return (lambda n: (find(n) or {}).get("games") or []), club_days


def build(date, pool, board, records, standing=None, tag_days=None, listed=(), rosters=None):
    """The day's record. pool / board: the rows of pool_season.csv and projections_season.csv; standing: {player: (club, day
    set)}; tag_days: {folded player: day his tag was set by hand}; listed: the names on ESPN's injury feed (injured()), None
    when it was not read; rosters: {player: fantasy team}."""
    back = lambda n: (datetime.date.fromisoformat(date) - datetime.timedelta(days=n)).isoformat()
    aliases = BP.load_aliases()
    find, club_days = played(records, date)
    set_on = {BP.name_key(n): day for n, (_, day) in (standing or {}).items()}
    on_team, fed = BP.name_index(list(rosters or {}), aliases), None if listed is None else BP.name_index(list(listed), aliases)
    who = lambda n: dict(player=n, fantasy_team=(rosters or {}).get(BP.match_name(n, on_team)))
    auto = {SL.fold(r["player"]) for r in pool if (r.get("note") or "").startswith(AUTO)}
    notes, clubs, idle = [], {}, None if fed is None else []
    for r in pool:
        n, games = r["player"], find(r["player"])
        if CG.hoops.availability(r) <= 0:
            since = max(back(PLAYED_DAYS), (tag_days or {}).get(SL.fold(n), ""))
            recent = [g for g in games if g[0] >= since]
            if recent:
                notes.append(dict(who(n), tag=SL.note_tag(r.get("note")), games=len(recent), last=recent[-1][0], minutes=recent[-1][2],
                                  club=recent[-1][1]))
        elif idle is not None and not any(g[0] >= back(IDLE_DAYS) for g in games):
            k = sum(1 for d in club_days.get(r["team"], ()) if d >= back(IDLE_DAYS))
            if (k >= IDLE_CLUB_GAMES or r["team"] == TU.NO_CLUB) and BP.match_name(n, fed) is None:
                idle.append(dict(who(n), club=r["team"], club_games=k, last=games[-1][0] if games else None))
    for file, rows, key in (("pool", pool, "player"), ("board", board, "name")):
        for r in rows:
            n, games = r[key], find(r[key])
            if SL.fold(n) in auto or not games:
                continue
            day, club, _ = games[-1]
            if club != r["team"] and day >= set_on.get(BP.name_key(n), ""):
                clubs.setdefault(BP.name_key(n), dict(who(n), club=club, last=day, listed={}))["listed"][file] = r["team"]
    order = lambda x: (x["fantasy_team"] is None, x["player"])
    return dict(date=date, windows=dict(played_days=PLAYED_DAYS, idle_days=IDLE_DAYS, idle_club_games=IDLE_CLUB_GAMES),
                notes=sorted(notes, key=order), clubs=sorted(clubs.values(), key=order), idle=None if idle is None else sorted(idle, key=order))


def injured(status, date):
    """The names on ESPN's injury feed on `date` or in the PLAYED_DAYS days before it: a player just off the feed is on his way
    back. None when the day's own feed was not read (status_feed.py writes the file only when it was)."""
    names = None
    for n in range(PLAYED_DAYS + 1):
        path = os.path.join(status, f"espn_injuries_{(datetime.date.fromisoformat(date) - datetime.timedelta(days=n)).isoformat()}.json")
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                names = (names or []) + [r["player"] for r in json.load(f)["rows"]]
        elif n == 0:
            return None
    return names


def load(date, season=SEASON):
    """The day's record, or None."""
    try:
        with open(os.path.join(season, f"fact_check_{date}.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _club(c):
    return "no club" if c == TU.NO_CLUB else c


def _listed(x):
    pool, board = x["listed"].get("pool"), x["listed"].get("board")
    if pool is None:
        return f"{_club(board)} on the Board"
    return _club(pool) + (f" ({_club(board)} on the Board)" if board not in (None, pool) else "")


def rows(rec):
    """One row per find: who, what the tool says of him, what the box scores show."""
    w, day, out = rec["windows"], lambda d: d[5:], []
    who = lambda x: f"{x['player']} ({x['fantasy_team'] or 'free agent'})".replace("|", "/")
    for x in rec["notes"]:
        one = x["games"] == 1
        out.append([who(x), "never plays", f"{x['games']} game{'' if one else 's'} in the last {w['played_days']} days, "
                                           f"{'' if one else 'the latest '}on {day(x['last'])} ({x['minutes']} minutes)"])
    out += [[who(x), f"with {_listed(x)}", f"played for {x['club']} on {day(x['last'])}"] for x in rec["clubs"]]
    for x in rec["idle"] or []:
        out.append([who(x), "is playing", (f"no club and no game in {w['idle_days']} days" if x["club"] == TU.NO_CLUB
                                           else f"no game in {w['idle_days']} days ({x['club']} played {x['club_games']})") + "; ESPN lists no injury"])
    return out


def brief_lines(rec):
    """The brief's lines under its header."""
    if rec is None:
        return ["**Notes and clubs not checked:** no fact-check record for the day."]
    r, unread = rows(rec), " " + UNREAD if rec["idle"] is None else ""
    if not r:
        return ["Notes and clubs agree with the box scores." + unread]
    return [f"**Notes or clubs to check ({len(r)}).** MAIN corrects them on the owner's word; no figure here was changed for them." + unread,
            "", "| player | the tool says | the box scores show |", "|---|---|---|"] + ["| " + " | ".join(x) + " |" for x in r]


def page_note(rec):
    """The card on the deck's Today tab: a heading, the rows and a line below; None when all is well."""
    if rec is None:
        return dict(head="Notes and clubs were not checked against the box scores this morning.", rows=[], foot="")
    r, unread = rows(rec), UNREAD if rec["idle"] is None else ""
    if r:
        return dict(head=f"Notes or clubs to check ({len(r)})", rows=r, foot=" ".join(["No figure on this page was changed for them."] + ([unread] if unread else [])))
    return dict(head=unread, rows=[], foot="") if unread else None


def status_tail(rec):
    """What the waiver scan's status line ends with; the morning report quotes that line. Empty when nothing was found."""
    if rec is None:
        return " Notes and clubs were not checked today."
    s = [f"{x['player']} (noted as never playing, played {x['last'][5:]})" for x in rec["notes"]]
    s += [f"{x['player']} (listed with {_listed(x)}, plays for {x['club']})" for x in rec["clubs"]]
    s += [f"{x['player']} (counted as playing, no game in {rec['windows']['idle_days']} days)" for x in rec["idle"] or []]
    if not s:
        return ""
    return " Notes or clubs to check: " + ", ".join(s[:TAIL]) + (f", and {len(s) - TAIL} more in the brief" if len(s) > TAIL else "") + "."


def _rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _day(cell):
    """The date a decided cell opens with; '' when it opens with none, so that such a row never hides a game."""
    try:
        return datetime.date.fromisoformat(cell[:10]).isoformat()
    except ValueError:
        return ""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", required=True)
    ap.add_argument("--season", default=SEASON); ap.add_argument("--actuals", default=SL.ACTUALS); ap.add_argument("--status", default=STATUS)
    ap.add_argument("--state", default=SL.STATE); ap.add_argument("--ledger", default=TU.LEDGER)
    ap.add_argument("--clubs", default=TU.OVERRIDES); ap.add_argument("--tags", default=SL.OVERRIDES)
    a = ap.parse_args(argv)
    try:
        pool, board = (_rows(os.path.join(a.season, f)) for f in ("pool_season.csv", "projections_season.csv"))
        tags = {SL.fold(r["player"]): _day(r["decided"]) for r in _rows(a.tags)} if os.path.exists(a.tags) else {}
        rosters = {}
        if os.path.exists(a.state):
            with open(a.state, encoding="utf-8") as f:
                rosters = {p["player"]: t["name"] for t in json.load(f)["teams"] for p in (t.get("players") or []) + (t.get("unpooled") or [])}
        rec = build(a.date, pool, board, SL.load_actuals(a.actuals), standing=TU.standing(TU.read(a.ledger), TU.overrides(a.clubs)),
                    tag_days=tags, listed=injured(a.status, a.date), rosters=rosters)
    except (OSError, ValueError, KeyError) as e:
        print(f"FACT CHECK: FAIL — {type(e).__name__}: {e}"); return 1
    with open(os.path.join(a.season, f"fact_check_{a.date}.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1, ensure_ascii=False); f.write("\n")
    count = lambda k, word: f"{len(rec[k])} {word}{'' if len(rec[k]) == 1 else 's'}"
    found = [x["player"] for k in ("notes", "clubs", "idle") for x in rec[k] or []]
    print(f"FACT CHECK: PASS — {a.date}: {count('notes', 'note')} and {count('clubs', 'club')} to check, "
          + ("idle players not looked for (ESPN's injury feed not read)" if rec["idle"] is None else f"{len(rec['idle'])} idle")
          + (": " + ", ".join(found) if found else "") + f"; wrote fact_check_{a.date}.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
