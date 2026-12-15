#!/usr/bin/env python3
"""Handover check for report/main/ (the MAIN-session handover of 2026-12-15): the note, its records and the
task copies are complete, consistent and clean.

    python3 report/main/check_handover.py              # HANDOVER CHECK: PASS|FAIL, exit 0|1
    python3 report/main/check_handover.py --selftest   # four planted defects must each FAIL

Checks:
  files    the note, the first message, the 11-16 prompt, the task manifest, SHA256SUMS and the attacker README exist
  sums     every line of tasks/SHA256SUMS verifies, and every manifest copy is in it
  tasks    every manifest copy and its task id are named in the note
  ids      every OPEN.md id the note or the first message names is an OPEN.md row
  clean    no model identifier, no email address and no scratch path in the handover files, OPEN.md or the
           attacker folder (the task copies are exempt from the scratch-path test only: they are byte-exact
           scheduler records, and one names the old session's scratch folder)
"""
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAIN = os.path.join("report", "main")
ATTACKER = os.path.join("report", "after-reports", "avail-fallback-2026-12-15", "attacker")
REQUIRED = [os.path.join(MAIN, p) for p in ("README.md", "first_message.md", "handoff-prompt-2026-11-16.md",
                                            "prompt_check.py", os.path.join("tasks", "manifest.json"),
                                            os.path.join("tasks", "SHA256SUMS"))] + [os.path.join(ATTACKER, "README.md")]
ID_RE = re.compile(r"(?<![\w-])(?:D|X|V)-[A-Z0-9]+(?:-[A-Z0-9]+)*(?![\w-])")
# The bracketed letters keep this file from matching its own patterns, and SCRATCH is split for the same reason
# (its folder name would read as a numbered model id). The model test runs on the text with the scratch path removed:
# that path is the scratch test's to judge.
MODEL_RE = re.compile(r"(?i)(?<![\w-])(o[p]us|s[o]nnet|h[a]iku|f[a]ble)(?![\w-])"
                      r"|claude-(o[p]us|s[o]nnet|h[a]iku|f[a]ble|[0-9])")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
SCRATCH = "/tmp/claude" + "-0"


def _read(root, rel, binary=False):
    with open(os.path.join(root, rel), "rb" if binary else "r", **({} if binary else {"encoding": "utf-8"})) as f:
        return f.read()


def check(root):
    problems, counts = [], {}
    missing = [p for p in REQUIRED if not os.path.exists(os.path.join(root, p))]
    problems += [f"files: missing {p}" for p in missing]
    if missing:
        return problems, counts
    tasks = os.path.join(MAIN, "tasks")
    sums = {}
    for line in _read(root, os.path.join(tasks, "SHA256SUMS")).splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            sums[name.strip().lstrip("*")] = digest
    for name, digest in sums.items():
        path = os.path.join(root, tasks, name)
        if not os.path.exists(path):
            problems.append(f"sums: {name} is listed but missing")
        elif hashlib.sha256(_read(root, os.path.join(tasks, name), True)).hexdigest() != digest:
            problems.append(f"sums: {name} does not match its SHA256SUMS line")
    manifest = json.loads(_read(root, os.path.join(tasks, "manifest.json")))
    note = _read(root, os.path.join(MAIN, "README.md"))
    first = _read(root, os.path.join(MAIN, "first_message.md"))
    for m in manifest:
        if m["file"] not in sums:
            problems.append(f"sums: {m['file']} is in the manifest but not in SHA256SUMS")
        if m["file"] not in note or m["trigger_id"] not in note:
            problems.append(f"tasks: the note does not name {m['file']} with {m['trigger_id']}")
    counts["copies"] = len(manifest)
    counts["sums"] = len(sums)
    open_md = _read(root, "OPEN.md")
    row_ids = set()
    for line in open_md.splitlines():
        if line.startswith("| "):
            row_ids.update(ID_RE.findall(line.split("|")[1]))
    named = sorted(set(ID_RE.findall(note)) | set(ID_RE.findall(first)))
    problems += [f"ids: {i} is named in the note but is not an OPEN.md row" for i in named if i not in row_ids]
    counts["ids"] = len(named)
    scanned = 0
    files = ["OPEN.md"]
    for base in (MAIN, ATTACKER):
        for dirpath, _, names in os.walk(os.path.join(root, base)):
            for n in names:
                if "__pycache__" in dirpath:
                    continue
                files.append(os.path.relpath(os.path.join(dirpath, n), root))
    for rel in sorted(files):
        text = _read(root, rel, True).decode("utf-8", "replace")
        scanned += 1
        m = MODEL_RE.search(text.replace(SCRATCH, ""))
        if m:
            problems.append(f"clean: {rel} names a model ({m.group(0)!r})")
        m = EMAIL_RE.search(text)
        if m:
            problems.append(f"clean: {rel} holds an email address")
        exempt = rel.startswith(os.path.join(MAIN, "tasks") + os.sep) and rel.endswith(".txt")
        if SCRATCH in text and not exempt:
            problems.append(f"clean: {rel} names a scratch path")
    counts["files"] = scanned
    return problems, counts


def report(root):
    problems, counts = check(root)
    if problems:
        print(f"HANDOVER CHECK: FAIL — {len(problems)} problem(s)")
        for p in problems:
            print("  - " + p)
        return 1
    print(f"HANDOVER CHECK: PASS — {counts['copies']} task copies, {counts['sums']} checksums, "
          f"{counts['ids']} OPEN ids named and present, {counts['files']} files clean")
    return 0


def selftest():
    base_ok = not check(KIT)[0]
    caught = 0
    with tempfile.TemporaryDirectory() as td:
        def fresh():
            root = os.path.join(td, "kit")
            if os.path.exists(root):
                shutil.rmtree(root)
            os.makedirs(os.path.join(root, "report", "after-reports", "avail-fallback-2026-12-15"))
            shutil.copy(os.path.join(KIT, "OPEN.md"), root)
            shutil.copytree(os.path.join(KIT, MAIN), os.path.join(root, MAIN),
                            ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(os.path.join(KIT, ATTACKER), os.path.join(root, ATTACKER),
                            ignore=shutil.ignore_patterns("__pycache__"))
            return root
        # 1: an id the note names is taken out of OPEN.md
        root = fresh()
        named = sorted(ID_RE.findall(_read(root, os.path.join(MAIN, "README.md"))))
        if named:
            text = _read(root, "OPEN.md").replace(f"| {named[0]} |", "| ZZ-REMOVED |")
            with open(os.path.join(root, "OPEN.md"), "w", encoding="utf-8") as f:
                f.write(text)
            caught += bool(check(root)[0])
        # 2: one byte of a task copy changed
        root = fresh()
        man = json.loads(_read(root, os.path.join(MAIN, "tasks", "manifest.json")))
        p = os.path.join(root, MAIN, "tasks", man[0]["file"])
        data = bytearray(open(p, "rb").read())
        data[10] ^= 0x01
        open(p, "wb").write(bytes(data))
        caught += bool(check(root)[0])
        # 3: a model name written into the note
        root = fresh()
        with open(os.path.join(root, MAIN, "README.md"), "a", encoding="utf-8") as f:
            f.write("\nrun on " + "son" + "net\n")
        caught += bool(check(root)[0])
        # 4: a numbered model id written into the note (the scratch path's removal must not hide it)
        root = fresh()
        with open(os.path.join(root, MAIN, "README.md"), "a", encoding="utf-8") as f:
            f.write("\nrun on claude" + "-3-5\n")
        caught += bool(check(root)[0])
    ok = base_ok and caught == 4
    print(f"SELFTEST: {'PASS' if ok else 'FAIL'} — the real tree {'passes' if base_ok else 'DOES NOT pass'}, "
          f"{caught} of 4 planted defects caught")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv[1:] else report(KIT))
