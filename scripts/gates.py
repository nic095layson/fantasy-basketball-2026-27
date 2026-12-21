#!/usr/bin/env python3
"""One gate runner → gates.json (plan 2026-10-15 §4 D3; RULES.md rule 7).

A gate PASSES only when it exits 0 AND prints its PASS line; an exit 0 with an empty log
is a FAIL (the 10/15 repeat-name near-miss, plan §1). The verdict file records each gate's
command, exit code and PASS line, plus the sha256 of every input it judged, so --verify
refuses a gates.json that is failing, missing, or older than the files it vouches for.

Default gates for an after-report (the three report gates the kit's after-report contract
names): kit report/check_report.py, deck judgment_open_items.py --check-report, deck
repeat_market_check.py --check-report. Item-specific checks are added with --gate. The claim
registry (scripts/check_claims.py --gate, D-CLAIM-1) runs last on every invocation unless
--no-claims. Every gate's verdict is also appended to the run-ledger (scripts/run_ledger.py).

    python3 scripts/gates.py --report report/after-reports/X.md \\
        [--gate 'NAME::kit|deck::PASS_REGEX::COMMAND' ...] [--input PATH ...] [--redteam SWEEP_JSON] \\
        [--out gates.json] [--deck ../yahoo-fantasy-basketball]
    python3 scripts/gates.py --quote [--out gates.json]     # PR-body block
    python3 scripts/gates.py --verify [--report R] [--out gates.json]  # exit 1 unless PASS, fresh, covering R

Where the record goes (owner pick 2026-12-18, "Per-branch file", red-team B1): with --out left at its default or
given as the kit's own gates.json, a run writes gates/<branch>/gates.json, so no two pull requests share the file
and a merge into main never leaves the others conflicting on it. --verify and --quote read this branch's file;
on a detached checkout (a scheduled task's checkout of a head) they read the per-branch file, or a legacy root
gates.json, whose base commit is HEAD or HEAD's first parent, never another branch's record. Any other --out path
is used as given.

Exit codes: 0 PASS, 1 FAIL, 2 usage error.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_ledger  # noqa: E402

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DECK_DEFAULT = os.environ.get("DECK_REPO") or os.path.join(KIT, "..", "yahoo-fantasy-basketball")


LEGACY_OUT = os.path.join(KIT, "gates.json")
GATES_DIR = os.path.join(KIT, "gates")


def _git(*args):
    p = subprocess.run(["git", "-C", KIT] + list(args), capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else ""


def kit_branch():
    """The kit checkout's branch, or None on a detached HEAD or outside git."""
    b = _git("rev-parse", "--abbrev-ref", "HEAD")
    return b if b and b != "HEAD" else None


def branch_out(branch):
    """gates/<branch>/gates.json: one record per branch, so pull requests never edit the same file (red-team B1)."""
    return os.path.join(GATES_DIR, *[part for part in branch.split("/") if part not in ("", ".", "..")], "gates.json")


def _base(path):
    try:
        with open(path, encoding="utf-8") as f:
            return str(json.load(f).get("base_commit") or "")
    except (OSError, ValueError):
        return ""


def resolve_out(out, mode):
    """(path, root) for a run (mode "write") or a read ("verify" / "quote"). Only the kit's own gates.json path is
    redirected; any other path is used as given, its folder being the root its inputs are recorded against."""
    if os.path.abspath(out) != LEGACY_OUT:
        return out, os.path.dirname(os.path.abspath(out))
    branch = kit_branch()
    if branch:
        mine = branch_out(branch)
        if mode == "write" or os.path.exists(mine):
            return mine, KIT
    if mode == "write":
        return LEGACY_OUT, KIT                  # detached HEAD: no branch to name the file after
    heads = {h for h in (_git("rev-parse", "HEAD"), _git("rev-parse", "HEAD^1")) if h}
    found = []
    for dirpath, _dirs, files in os.walk(GATES_DIR):
        if "gates.json" in files:
            found.append(os.path.join(dirpath, "gates.json"))
    found.append(LEGACY_OUT)
    for cand in found:
        if os.path.exists(cand) and _base(cand) in heads:
            return cand, KIT
    return (branch_out(branch) if branch else LEGACY_OUT), KIT    # nothing of this head's: verify says so


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def run_gate(spec):
    """Run one gate; PASS iff exit 0 and a line matches spec['pass_re']."""
    p = subprocess.run(spec["cmd"], cwd=spec["cwd"], capture_output=True, text=True)
    lines = (p.stdout + "\n" + p.stderr).splitlines()
    rx = re.compile(spec["pass_re"])
    hits = [ln.strip() for ln in lines if rx.search(ln)]
    pass_line = hits[-1] if hits else ""
    verdict = "PASS" if p.returncode == 0 and pass_line else "FAIL"
    why = "" if verdict == "PASS" else (
        f"exit {p.returncode}" if p.returncode != 0 else "exit 0 but no PASS line")
    return {"name": spec["name"], "cmd": " ".join(shlex.quote(c) for c in spec["cmd"]),
            "cwd": os.path.relpath(spec["cwd"], KIT) if os.path.isabs(spec["cwd"]) else spec["cwd"],
            "pass_re": spec["pass_re"], "exit": p.returncode, "pass_line": pass_line,
            "verdict": verdict, "why": why,
            "tail": [ln for ln in lines if ln.strip()][-3:]}


def run_all(specs, inputs, root, ledger=None):
    """Run every gate in order. With `ledger` (the run-ledger path; main passes run_ledger.LEDGER), each gate's
    verdict is appended as it finishes, so a later gate in the same run (check_claims) can read it."""
    gates = []
    for s in specs:
        g = run_gate(s)
        gates.append(g)
        if ledger:
            run_ledger.safe_record(g["name"], g["verdict"], g["pass_line"] or g["why"], ledger=ledger)
    rec = {
        "ran_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "inputs": {os.path.relpath(p, root): sha256(p) for p in inputs},
        "gates": gates,
        "verdict": "PASS" if gates and all(g["verdict"] == "PASS" for g in gates) else "FAIL",
    }
    try:
        rec["base_commit"] = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                                            capture_output=True, text=True).stdout.strip()
    except OSError:
        rec["base_commit"] = ""
    return rec


def verify(path, root, report=None):
    """(ok, problems): the record exists, every gate PASSED, every input is unchanged, and (with
    `report`) the record judged that report — a stale gates.json from an earlier item is refused."""
    try:
        with open(path, encoding="utf-8") as f:
            rec = json.load(f)
    except (OSError, ValueError) as e:
        return False, [f"no readable gates.json at {path}: {e}"]
    problems = []
    if rec.get("verdict") != "PASS":
        problems.append(f"verdict is {rec.get('verdict')!r}")
    if not rec.get("gates"):
        problems.append("no gates recorded")
    for g in rec.get("gates", []):
        if g.get("verdict") != "PASS" or g.get("exit") != 0 or not g.get("pass_line"):
            problems.append(f"gate {g.get('name')}: {g.get('why') or g.get('verdict')}")
    for rel, digest in rec.get("inputs", {}).items():
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            problems.append(f"input {rel} missing")
        elif sha256(p) != digest:
            problems.append(f"input {rel} changed since the gates ran")
    if report is not None:
        rel = os.path.relpath(os.path.abspath(report), root)
        if rel not in rec.get("inputs", {}):
            problems.append(f"gates.json does not cover {rel}")
    return not problems, problems


def quote(rec):
    out = [f"gates.json — ran {rec.get('ran_at_utc')} on base {rec.get('base_commit', '')[:7]}"]
    for g in rec["gates"]:
        out.append(f"- {g['verdict']} · {g['name']} · exit {g['exit']} · "
                   f"{g['pass_line'] or '(no PASS line: ' + g['why'] + ')'}")
    for rel, d in rec.get("inputs", {}).items():
        out.append(f"- input {rel} sha256 {d[:12]}")
    out.append(f"verdict: {rec['verdict']}")
    return "\n".join(out)


def _pool_exempt(report):
    """report/check_report.py's own rule (council verdict 2026-11-12): the report states "Pool rows touched: none"
    and no projection file differs from main."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("check_report", os.path.join(KIT, "report", "check_report.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    try:
        return m.pool_exempt(report)[0]
    except OSError:
        return False


def report_gates(report, deck, exempt=None):
    """The kit's report gate, and the deck's two receipt gates unless the report touched no pool row (they verify
    the content of sections such a report does not owe)."""
    py = sys.executable
    kit = {"name": "kit check_report", "cwd": KIT, "pass_re": r"^REPORT GATE: PASS",
           "cmd": [py, "report/check_report.py", report]}
    if _pool_exempt(report) if exempt is None else exempt:
        return [kit]
    return [
        kit,
        {"name": "deck judgment_open_items --check-report", "cwd": deck,
         "pass_re": r"^receipts check PASS", "cmd": [py, "scripts/judgment_open_items.py",
                                                       "--check-report", report]},
        {"name": "deck repeat_market_check --check-report", "cwd": deck,
         "pass_re": r"^REPEAT-NAME CHECK: PASS", "cmd": [py, "scripts/repeat_market_check.py",
                                                          "--check-report", report]},
    ]


def redteam_gates(report, sweep, deck):
    """The three standing red-team gates (post-mortem 2026-10-19 D-PM-1; scripts/redteam/): the constants
    registry against the live engine, the report quoting every FRAGILE band of the sweep record, and the attack
    list's records present and on the live engine."""
    py = sys.executable
    rt = os.path.join(KIT, "scripts", "redteam")
    return [
        {"name": "redteam constants", "cwd": KIT, "pass_re": r"^CONSTANTS CHECK: PASS",
         "cmd": [py, os.path.join(rt, "check_constants.py"), "--deck", deck]},
        {"name": "redteam bands", "cwd": KIT, "pass_re": r"^BANDS CHECK: PASS",
         "cmd": [py, os.path.join(rt, "check_bands.py"), "--report", report, "--sweep", sweep]},
        {"name": "redteam attacks", "cwd": KIT, "pass_re": r"^ATTACKS CHECK: PASS",
         "cmd": [py, os.path.join(rt, "run_attacks.py"), "--check", "--deck", deck]},
    ]


def default_gates():
    """Gates every report run carries. Owner pick 2026-12-10 ("Add gates.py check"): the head must merge into the
    records branch season/daily with no conflict (the 12-07 incident, report/corrections-log.md)."""
    return [{"name": "kit records_merge_check", "cwd": KIT, "pass_re": r"^RECORDS MERGE: PASS",
             "cmd": [sys.executable, os.path.join(KIT, "scripts", "records_merge_check.py")]}]


def claims_gate():
    """D-CLAIM-1 (b), owner "build council's fixes" 2026-10-21: the claim registry as a gate — it passes only when
    every claim's verdict equals its recorded `expected`, so a known-false claim does not block, a CHANGE does. Runs
    last, so its ledger_pass claims can read the rows this run's earlier gates just wrote."""
    return {"name": "kit check_claims --gate", "cwd": KIT, "pass_re": r"^CLAIM GATE: PASS",
            "cmd": [sys.executable, os.path.join(KIT, "scripts", "check_claims.py"), "--gate"]}


def audit_gates(report, replay=False, last=3):
    """Independent-audit adoption (owner 2026-10-21; library skill claude-core-skills independent-audit):
    claim receipts on the report — ADVISORY, it lists 'it runs / it changes nothing' sentences with no receipt and
    never fails the build (precision 3 of 7 on the kit's own 10/19–10/21 reports, below the 0.5 gate bar) — and,
    with replay=True (`--replay`), the Season Deck rebuilt and render-checked on the last `last` real mornings that
    produced a deck. Replayed on the real 10/21 records, the code before #152 and before #154 both FAIL."""
    ia = os.path.join(KIT, "scripts", "independent_audit")
    specs = [{"name": "claim receipts", "cwd": KIT, "pass_re": r"^CLAIM RECEIPTS: (PASS|ADVISORY)",
              "cmd": [sys.executable, os.path.join(ia, "claim_receipts.py"), report]}]
    if replay:
        specs.append({"name": "deck replay", "cwd": KIT, "pass_re": r"^REPLAY: PASS",
                      "cmd": [sys.executable, os.path.join(ia, "replay_gate.py"), "--last", str(last),
                              # owner 2026-11-06 (runner finding, pick "skip _pm records"): morning records only — the
                              # replay rebuilds a date's morning deck, and an afternoon record would replay as a morning
                              "--inputs", os.path.join(KIT, "report", "season", "deck_record_????-??-??.json"),
                              "--cmd", f"bash {os.path.join(KIT, 'scripts', 'replay_deck.sh')} {{input_date}}",
                              "--pass-re", r"^SEASON DECK: PASS"]})
    return specs


def parse_gate(text, deck):
    parts = text.split("::", 3)
    if len(parts) != 4 or parts[1] not in ("kit", "deck"):
        raise ValueError(f"--gate wants 'NAME::kit|deck::PASS_REGEX::COMMAND', got {text!r}")
    name, where, rx, cmd = parts
    return {"name": name, "cwd": KIT if where == "kit" else deck, "pass_re": rx,
            "cmd": shlex.split(cmd)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report")
    ap.add_argument("--gate", action="append", default=[])
    ap.add_argument("--input", action="append", default=[])
    ap.add_argument("--out", default=os.path.join(KIT, "gates.json"))
    ap.add_argument("--deck", default=DECK_DEFAULT)
    ap.add_argument("--redteam", metavar="SWEEP_JSON",
                    help="add the three red-team gates (constants, bands vs this sweep record, attacks)")
    ap.add_argument("--replay", action="store_true",
                    help="also rebuild and render-check the Season Deck on the last 3 real mornings (independent-audit, 2026-10-21)")
    ap.add_argument("--no-claims", action="store_true",
                    help="omit the claim-registry gate (it is on by default, D-CLAIM-1)")
    ap.add_argument("--ledger", default=run_ledger.LEDGER,
                    help="run-ledger to append each gate's verdict to ('' to skip)")
    ap.add_argument("--quote", action="store_true")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    a.out, root = resolve_out(a.out, "verify" if a.verify else "quote" if a.quote else "write")

    if a.verify:
        ok, problems = verify(a.out, root, report=a.report)
        print(f"GATES VERIFY: PASS — {os.path.relpath(a.out, KIT)} is PASS and its inputs are unchanged" if ok
              else "GATES VERIFY: FAIL\n  " + "\n  ".join(problems))
        sys.exit(0 if ok else 1)
    if a.quote:
        with open(a.out, encoding="utf-8") as f:
            print(quote(json.load(f)))
        sys.exit(0)

    deck = os.path.abspath(a.deck)
    try:
        specs = [parse_gate(g, deck) for g in a.gate]
    except ValueError as e:
        print(e)
        sys.exit(2)
    inputs = [os.path.abspath(p) for p in a.input]
    if a.report:
        report = os.path.abspath(a.report)
        specs = report_gates(report, deck) + audit_gates(report, replay=a.replay) + default_gates() + specs
        inputs = [report] + inputs
    if a.redteam:
        if not a.report:
            print("--redteam needs --report (the bands check reads the report)")
            sys.exit(2)
        sweep = os.path.abspath(a.redteam)
        specs = specs + redteam_gates(report, sweep, deck)
        inputs = inputs + [sweep]
    if not specs:
        print("no gates: pass --report and/or --gate")
        sys.exit(2)
    if not a.no_claims:
        specs = specs + [claims_gate()]
    rec = run_all(specs, inputs, root, ledger=a.ledger or None)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
        f.write("\n")
    print(quote(rec))
    sys.exit(0 if rec["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
