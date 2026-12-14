#!/usr/bin/env python3
"""Records-merge check (owner pick 2026-12-10, "Add gates.py check"): does this head merge into the records branch
with no conflict?

The 12-07 incident (report/corrections-log.md, row 2026-12-07): a PR that appended to report/corrections-log.md was
merged into main while season/daily held its own row at the end of the same table. Every Runner merge of origin/main
then conflicted; the 12-07 afternoon check stopped at its merge step and the 12-08 morning landed 2.5 hours late. The
corrections-log rule ("run git merge-tree before merging") was written down but nothing enforced it; this check is
the mechanism, run by scripts/gates.py on every report.

    python3 scripts/records_merge_check.py                    # fetch origin season/daily, test HEAD against it
    python3 scripts/records_merge_check.py --ref records --no-fetch

PASS: `git merge-tree --write-tree <ref> HEAD` exits 0. FAIL: it exits 1 (the conflicted files are named), or the
ref cannot be read, or git errors — never a silent skip. A snapshot: season/daily moves every morning, so a PR gated
days before its merge is re-gated before merging. Reads only; writes no file and no ref beyond the fetch.
Exit codes: 0 PASS, 1 FAIL.
"""
import argparse
import os
import subprocess
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REMOTE, BRANCH = "origin", "season/daily"


def _git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def check(cwd=KIT, ref=f"{REMOTE}/{BRANCH}", fetch=True):
    """(ok, one line)."""
    if fetch:
        f = _git(cwd, "fetch", "-q", REMOTE, f"{BRANCH}:refs/remotes/{REMOTE}/{BRANCH}")
        if f.returncode:
            return False, f"RECORDS MERGE: FAIL — could not fetch {REMOTE} {BRANCH}: {(f.stderr or '').strip()[-200:]}"
    r = _git(cwd, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}")
    if r.returncode:
        return False, f"RECORDS MERGE: FAIL — {ref} is not a commit here (fetch it first)"
    full = r.stdout.strip()
    ref_sha = "" if full.startswith(ref) else f"({full[:8]})"   # a sha given as the ref is not printed twice
    head_sha = _git(cwd, "rev-parse", "HEAD").stdout.strip()[:8]
    m = _git(cwd, "merge-tree", "--write-tree", "--name-only", "--no-messages", ref, "HEAD")
    if m.returncode == 0:
        return True, f"RECORDS MERGE: PASS — HEAD {head_sha} merges into {ref} {ref_sha} with no conflict"
    if m.returncode == 1:
        files = [ln for ln in m.stdout.splitlines()[1:] if ln.strip()]
        return False, (f"RECORDS MERGE: FAIL — HEAD {head_sha} conflicts with {ref} {ref_sha} in "
                       f"{', '.join(sorted(set(files))) or '(unnamed files)'}; carry the records branch's rows into "
                       f"this branch first")
    return False, f"RECORDS MERGE: FAIL — git merge-tree exit {m.returncode}: {(m.stderr or '').strip()[-200:]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ref", default=f"{REMOTE}/{BRANCH}")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args()
    ok, line = check(os.getcwd(), ref=a.ref, fetch=not a.no_fetch)
    print(line)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
