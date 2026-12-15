#!/usr/bin/env python3
"""Scheduled-task prompt copies, made and checked mechanically (the report/runner/ convention: a copy is the
prompt followed by one newline, taken from the scheduler's own record, never retyped).

The scheduler's record is read from the session's transcript: the last get_trigger result for the task (or, if the
session never called get_trigger on it, the last create_trigger, update_trigger or list_triggers result that holds it).

    python3 report/main/prompt_check.py write TRIGGER_ID FILE [--jsonl PATH]   # make a copy; adds it to manifest.json
    python3 report/main/prompt_check.py check TRIGGER_ID FILE [--jsonl PATH]   # MATCH exit 0, else MISMATCH + diff, exit 1
    python3 report/main/prompt_check.py check-all DIR [--jsonl PATH]           # every manifest.json entry in DIR
    python3 report/main/prompt_check.py --selftest

--jsonl defaults to the newest *.jsonl under ~/.claude/projects (in a cloud session, its own transcript; call
get_trigger on the task first, so the newest record is in it).
"""
import difflib
import glob
import hashlib
import json
import os
import sys
import tempfile


def newest_jsonl():
    files = glob.glob(os.path.expanduser("~/.claude/projects/*/*.jsonl"))
    return max(files, key=os.path.getmtime) if files else None


def _walk(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)


def find(jsonl, trigger_id):
    """The latest scheduler record of trigger_id: (record dict, prompt, tool name, timestamp) or None."""
    names, found = {}, []
    with open(jsonl, encoding="utf-8") as f:
        for line in f:
            if trigger_id not in line and '"tool_use"' not in line:
                continue
            try:
                e = json.loads(line)
            except ValueError:
                continue
            content = (e.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for b in content:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use":
                    names[b.get("id")] = b.get("name", "")
                if b.get("type") != "tool_result":
                    continue
                parts = b.get("content")
                texts = [parts] if isinstance(parts, str) else [p.get("text", "") for p in parts or []
                                                                 if isinstance(p, dict)]
                for t in texts:
                    if trigger_id not in t:
                        continue
                    try:
                        obj = json.loads(t)
                    except ValueError:
                        continue
                    for d in _walk(obj):
                        if d.get("id") != trigger_id:
                            continue
                        prompt = d.get("prompt")
                        if prompt is None:
                            prompt = (d.get("derived_state") or {}).get("prompt")
                        if isinstance(prompt, str):
                            found.append((d, prompt, names.get(b.get("tool_use_id"), ""), e.get("timestamp", "")))
    if not found:
        return None
    exact = [x for x in found if x[2].endswith("get_trigger")]
    return (exact or found)[-1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(trigger_id, path, jsonl):
    rec = find(jsonl, trigger_id)
    if rec is None:
        print(f"PROMPT WRITE: FAIL — no record of {trigger_id} in {jsonl}")
        return 1
    d, prompt, tool, ts = rec
    data = (prompt + "\n").encode("utf-8")
    with open(path, "wb") as f:
        f.write(data)
    man_path = os.path.join(os.path.dirname(os.path.abspath(path)), "manifest.json")
    man = []
    if os.path.exists(man_path):
        with open(man_path, encoding="utf-8") as f:
            man = json.load(f)
    man = [m for m in man if m.get("file") != os.path.basename(path)]
    man.append({"file": os.path.basename(path), "trigger_id": trigger_id, "name": d.get("name"),
                "cron_expression": d.get("cron_expression") or None, "run_once_at": d.get("run_once_at") or None,
                "next_run_at": d.get("next_run_at"), "enabled": d.get("enabled"),
                "scheduler_updated_at": d.get("updated_at"), "record_tool": tool.split("__")[-1],
                "record_time": ts, "sha256": sha(data)})
    man.sort(key=lambda m: m["file"])
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump(man, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(f"PROMPT WRITE: {path} sha256 {sha(data)} ({trigger_id}, {tool.split('__')[-1]} result at {ts}, "
          f"scheduler updated_at {d.get('updated_at')})")
    return 0


def check(trigger_id, path, jsonl, quiet=False):
    rec = find(jsonl, trigger_id)
    if rec is None:
        print(f"PROMPT CHECK: FAIL — no record of {trigger_id} in {jsonl} (call get_trigger on it first)")
        return 1
    want = (rec[1] + "\n").encode("utf-8")
    try:
        with open(path, "rb") as f:
            have = f.read()
    except OSError as e:
        print(f"PROMPT CHECK: FAIL — {e}")
        return 1
    if have == want:
        if not quiet:
            print(f"PROMPT CHECK: MATCH {trigger_id} = {path} (sha256 {sha(have)})")
        return 0
    print(f"PROMPT CHECK: MISMATCH {trigger_id} vs {path} (scheduler sha256 {sha(want)}, file {sha(have)})")
    diff = difflib.unified_diff(have.decode("utf-8", "replace").splitlines(), rec[1].splitlines(),
                                "file", "scheduler", lineterm="")
    for line in list(diff)[:40]:
        print("  " + line)
    return 1


def check_all(folder, jsonl):
    try:
        with open(os.path.join(folder, "manifest.json"), encoding="utf-8") as f:
            man = json.load(f)
    except (OSError, ValueError) as e:
        print(f"PROMPTS MATCH: FAIL — cannot read {folder}/manifest.json: {e}")
        return 1
    if not man:
        print(f"PROMPTS MATCH: FAIL — {folder}/manifest.json lists no copies")
        return 1
    bad = [m["file"] for m in man if check(m["trigger_id"], os.path.join(folder, m["file"]), jsonl, quiet=True)]
    if bad:
        print(f"PROMPTS MATCH: FAIL — {len(bad)} of {len(man)} copies differ from the scheduler: {bad}")
        return 1
    print(f"PROMPTS MATCH: PASS — {len(man)} of {len(man)} copies equal the scheduler's record byte for byte")
    return 0


def selftest():
    prompt = "Line one.\n\"Quoted\" text, “curly”, café, 2026-12-23T15:00:00Z."
    rec = {"trigger": {"id": "trig_SELFTEST", "name": "t", "updated_at": "x", "derived_state": {"prompt": prompt}}}
    lines = [
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "u1",
                                                       "name": "mcp__x__get_trigger", "input": {}}]}},
        {"type": "user", "timestamp": "t1", "message": {"content": [
            {"type": "tool_result", "tool_use_id": "u1", "content": [{"type": "text", "text": json.dumps(rec)}]}]}},
    ]
    caught = 0
    with tempfile.TemporaryDirectory() as td:
        jl = os.path.join(td, "s.jsonl")
        with open(jl, "w", encoding="utf-8") as f:
            for x in lines:
                f.write(json.dumps(x) + "\n")
        copy = os.path.join(td, "copy.txt")
        out = sys.stdout
        sys.stdout = open(os.devnull, "w")
        try:
            ok_write = write("trig_SELFTEST", copy, jl) == 0
            ok_match = check("trig_SELFTEST", copy, jl) == 0
            with open(copy, "rb") as f:
                data = bytearray(f.read())
            data[5] ^= 0x01
            with open(copy, "wb") as f:
                f.write(bytes(data))
            caught += check("trig_SELFTEST", copy, jl) == 1
            caught += check("trig_MISSING", copy, jl) == 1
            with open(copy, "wb") as f:
                f.write(prompt.encode("utf-8"))  # the trailing newline left off
            caught += check("trig_SELFTEST", copy, jl) == 1
        finally:
            sys.stdout.close()
            sys.stdout = out
    ok = ok_write and ok_match and caught == 3
    print(f"SELFTEST: {'PASS' if ok else 'FAIL'} — write {'ok' if ok_write else 'FAILED'}, exact copy "
          f"{'matches' if ok_match else 'DOES NOT match'}, {caught} of 3 bad copies caught")
    return 0 if ok else 1


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    jsonl = None
    if "--jsonl" in argv:
        i = argv.index("--jsonl")
        jsonl = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    jsonl = jsonl or newest_jsonl()
    if not jsonl:
        print("PROMPT CHECK: FAIL — no transcript found under ~/.claude/projects; pass --jsonl")
        return 1
    if len(argv) == 3 and argv[0] == "write":
        return write(argv[1], argv[2], jsonl)
    if len(argv) == 3 and argv[0] == "check":
        return check(argv[1], argv[2], jsonl)
    if len(argv) == 2 and argv[0] == "check-all":
        return check_all(argv[1], jsonl)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
