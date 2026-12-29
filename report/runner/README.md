# The Runner's stored prompts (copies)

The two daily runs are scheduled tasks bound to one persistent session. Their prompts live in the scheduler, not in this
repository; these files are word-for-word copies, kept so a prompt can be read, compared and restored. **The scheduler's
copy is the live one.** A prompt is edited only from the Runner's own conversation, on the owner's word; when one is,
copy it here again in the same pull request or the next, with its new `updated_at`.

| file | scheduled task | schedule | scheduler `updated_at` | sha256 of the file |
|---|---|---|---|---|
| `morning_prompt.txt` | Fantasy kit morning run (persistent runner, can push), `trig_01V43JtVvW6teWGmwt17dPVw` | `CRON_TZ=America/Los_Angeles 40 4 * * *` | 2026-12-16T00:19:40Z | `177fdb7d4d14710b65e61fd650d4a7f76cf80e782b4a103f296c5e002a651e7b` |
| `afternoon_prompt.txt` | Fantasy kit afternoon roster + status check (persistent runner), `trig_015cHK6ECUvXA9TX1UNTT53r` | `CRON_TZ=America/Los_Angeles 0 15 * * *` | 2026-12-12T00:22:31Z | `d227967c1fc6539f181e16e2fde03b12b8bc7ea3dd7dc4af9d71968ddcec71a7` |

Copied 2026-11-17 from the scheduler's own record (`get_trigger`), extracted mechanically from the copying session's
transcript, never retyped. Each file is the prompt followed by one newline. Check a copy with `sha256sum report/runner/*.txt`.

Refreshed 2026-11-23 (owner, Monday list; Council 4-1): the morning copy now matches the scheduler's record of that
day (`updated_at` 2026-11-17T22:12:25Z), extracted mechanically from the copying session's `get_trigger` result. The
only change from the 2026-11-17 copy is the owner's own edit of 2026-11-17: the minutes line is described as the
minutes ratios applied to points, rebounds and assists in the live season lines, and its step line is quoted as printed.
The afternoon copy is unchanged (scheduler `updated_at` 2026-11-05T23:43:16Z).

Refreshed 2026-12-29 (00:02Z; owner 2026-12-28, "1"; `OPEN.md` D-HO-4): both copies match the scheduler's record of that
minute, written by `report/main/prompt_check.py write` from the session's own `get_trigger` results. What the owner's pastes
had changed since the last copies: the run watch at the end of both prompts (2026-12-12); in the morning one also the frozen
manager log with one dated call (2026-12-07 and 12-08) and the deck cloned with its full history (2026-12-15).
`manifest.json` holds both records, so `python3 report/main/prompt_check.py check-all report/runner` checks the two at once
(call `get_trigger` on both tasks first).
