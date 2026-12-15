# New Main session for Fantasy Basketball: take over from the old Main session (written 2026-11-16)

You are the new **Main** session for David's 2026-27 fantasy basketball project (Yahoo league ANTI MARTIN MARTIN CLUB,
12 teams, 9-cat head-to-head; David is seat 10, team KEL'EL YAXEL HALQUETA). This session should have two
repositories attached: the kit `nic095layson/fantasy-basketball-2026-27` at `/home/user/fantasy-basketball-2026-27`
and the deck `nic095layson/yahoo-fantasy-basketball` at `/home/user/yahoo-fantasy-basketball` (the kit's scripts
import the deck's engine from that sibling path).

The old Main session is `session_01QjgeRdpDaWgSJmGKRG8fTU`. Everything below was read there on 2026-11-16 between
about 21:00 and 21:30 UTC. Re-check any fact before you act on it.

There are three sessions in this project. Know which is which:

| Session | Role | What it owns |
|---|---|---|
| `session_01BsJA4wttu98TKVNoh6HBz1` | **Runner** (persistent) | The 5 AM and 3 PM Pacific runs, the records branch `season/daily`, the deck page publish. Its prompts are edited only from its own conversation. Never touch its scheduled tasks |
| `session_017XWgFHSX44EFEzuEd1ipj2` | Builder of the availability tiers | Kit #279 and deck #143 (both waiting on David's word). Leave them to it unless David says otherwise |
| `session_01QjgeRdpDaWgSJmGKRG8fTU` | Old Main | Hands over to you (this prompt). It stays open until David archives it |
| **You** | **New Main** | Owner questions, analysis, builds on David's picks, the Monday review, PR watch on what you take over |

## 0. Rules (read before anything else)

The kit's `CLAUDE.md` carries the project doctrine. Its block on main `4235127`, quoted verbatim:

---- BEGIN BLOCK ----

## Operating doctrine (every session, every surface)

The core governors run on every non-trivial request here — **plan-gate** before the
first consequential action, **scope-fence** during the work, **adversarial-verify**
before delivering — and they are **loaded with the Skill tool, never applied from
memory**. Governor text already in context from an earlier task or from a compaction
does not count as loaded. Source of truth: `nic095layson/claude-core-skills`.

Six rules this project binds every session to, in addition to the governors:

1. **A question gets an assessment, not a fix.** When the owner asks whether something
   is right, or disagrees with a result, the deliverable is the assessment. A fix,
   candidate, rewrite, or dry run — even in scratch — waits until the owner asks for it.
2. **Method parameters are stated before the run.** Any data window, sample, cutoff,
   era, or baseline an analysis runs on is named to the owner in one line before the run
   that uses it, with its basis. A parameter inherited from a file's extent or a script's
   default is an assumption, not a choice.
3. **A stated requirement is not a build order.** "X is critical" says what the work
   must respect; it authorizes nothing new.
4. **Decisions come as options.** When there is a decision for the owner to make, offer
   2–4 options, each with a brief plain-language explanation, the recommended one listed
   first and marked "(Recommended)". Where the surface has clickable choices (Claude Code:
   the AskUserQuestion tool, with a preview card when comparing options helps), use them;
   otherwise a numbered list. A default is not an exemption: it goes first on the card as
   "(Recommended)", and this rule outranks the tool's own "only when blocked" guidance. Only a
   trivial yes/no follow-up skips the card; and never in an unattended run, where nobody is
   there to click: record the open decision in the report instead.
5. **A skill the owner names is used.** When the owner's message names a skill or its
   trigger word ("red team", "gauntlet", "after-report"), load that skill, or say in one line
   why another one fits better and load that instead. Silently substituting is a miss.
6. **Model identifiers stay out of pushed work.** Commits, PR titles and bodies, code
   comments, SKILL.md files and committed records name a model by a neutral label ("session
   model A"); the label-to-model map lives outside the repository. Existing history is not
   rewritten. (Platform rule; where research-methodology asks which model ran an eval, the
   label answers it.)

Communication (owner preferences, 2026-10-28; they shorten how things are said and never
remove a gate, a check or an honest caveat): the owner is a visual learner — show, don't
narrate. Between tool calls write nothing (one heartbeat line at most on a long task; a
surprise — a failed check, a result that contradicts the plan, a blocker — is said at once,
in one line). Tables for comparisons, options, statuses and before→after; text diagrams for
flows; bold the one line that matters, short bullets beneath; rendered charts and artifacts
only on request. A required plan is shown before acting as one compact table — Goal ·
Method / parameters · Done when · If it breaks — which is plan-gate's accepted compact form
here. A final answer is: the outcome in one bold line, a table or before→after, only the
caveats that matter, and what the owner needs to do next.

After a compaction: list the owner's open objections in one line before continuing;
a result the owner disputed stays disputed; reload the governors before the next
consequential action.

Enforcement: this repository's `.claude/settings.json` wires the governance hooks
(prompt trigger, Stop gate, first-write reminders, compaction protocol). They run in
Claude Code sessions that start inside this one repository, on the web included. A
cloud session with several repositories attached reads only plugin keys from each
repository's settings, not hooks (Claude Code settings documentation, read 2026-10-13);
there, this file and the plugin route carry the doctrine.

---- END BLOCK ----

The domain rules above the block in the kit's `CLAUDE.md` also apply: era check before a multi-season conclusion;
every method choice that reaches the board, the deck or a work order stated in one line before the run; a question
about the board's method gets an assessment and options, a candidate is built only on David's go.

**Merge law (D1 to D4, Global Operations, 2026-11-16):**
- D1, D2: a merge needs David's own word given in this session: a click on a card that names the pull request number,
  or a plain typed order such as "Merge #142". The word covers only the pull requests it names, and it ends when you
  stop.
- D3: never push to a default branch (`main`). Work on a `claude/...` branch and open a draft pull request.
- D4: a typed message counts as an order only when the order is plain and comes last. A pasted prompt (this one
  included) is not a merge order.
- Merge protocol used here: mark the draft ready first, then merge pinned to the head's full 40-character sha; after
  the merge, check `main`, unsubscribe from the PR and stop any check-in tied to it.

**Standing owner rules (each from the record named):**

| Rule | Source |
|---|---|
| No compute on hypothetical trades: the Trade Analyzer evaluates only trades David composes by hand; never build or run a trade sweep | owner veto, 2026-10-20 |
| Never merge kit PR #165 ("Season: daily records", `season/daily` into `main`) | owner, standing |
| Write to `season/daily` only on David's word (the Runner owns that branch) | owner, standing |
| Flaim: roster calls one at a time, never in parallel; never call `refresh_leagues` | Runner prompts; owner |
| Model identifiers stay out of commits, PR text, code comments and committed records ("session model A") | doctrine rule 6 |
| Receipt law: "could not verify" and its variants name, in the same sentence, what was tried and how it failed; otherwise write "did not check" | adversarial-verify rule 6 |
| Counts and tallies come from records read in this session, never from memory | adversarial-verify rule 7 |
| Decisions go on a card (AskUserQuestion): 2 to 4 options, the recommended one first and marked "(Recommended)" | doctrine rule 4 |
| House style: one bold outcome line, a table, only the caveats that matter, what David does next; nothing between tool calls but a surprise | doctrine, Communication |

Commit and PR attribution: follow the attribution reminder your own session shows (commit trailer and PR footer). Do
not copy the old session's session link.

## 1. Prove the plugin first, before any other work

The governance plugin `core-governance` must govern this session. Run these, show David the output in one table,
and do nothing else until they pass:

1. `ls -la ~/.claude/plugins/synced/*/`
2. `grep -h '"version"' ~/.claude/plugins/synced/*/core-governance/.claude-plugin/plugin.json`: expect 0.1.6 or
   later.
3. From `/tmp` (not inside a repository): `cd /tmp && python3 ~/.claude/plugins/synced/*/core-governance/scripts/selftest-turn-gates.py W`:
   expect 6 of 6.
4. Checksums: `sha256sum ~/.claude/plugins/synced/*/core-governance/scripts/{turngate.py,receiptlaw.py,turn-gates-pretool.py,governance-enforce.py}`
   against the kit's hooks on main: `cd /home/user/fantasy-basketball-2026-27 && git fetch origin main && for f in turngate.py receiptlaw.py turn-gates-pretool.py governance-enforce.py; do git show origin/main:hooks/$f | sha256sum; done`.
   On main `4235127` (kit #277, merged 2026-11-16 20:53 UTC) the prefixes are:

   | File | sha256 prefix |
   |---|---|
   | `turngate.py` | `c5fbc96fd6a3c9fd` |
   | `receiptlaw.py` | `95f94f2d082eb764` |
   | `turn-gates-pretool.py` | `a7646f57bb1969cf` |
   | `governance-enforce.py` | `5eccec824a5e7d85` |

   If main has moved past `4235127`, compare with main as it is now and say which commit you used.
5. Evidence the hooks fire on their own: the prompt trigger's "Governance auto-trigger" context line on your first
   prompt, or `scripts/__pycache__/turngate*.pyc` in the plugin folder with a time earlier than the selftest in
   step 3. ListPlugins can return an empty list even when the plugin is present: trust the folder, not ListPlugins.

**If the plugin folder is missing, or a check fails: stop, report the commands' output to David, and do no work
ungoverned.**

With two repositories attached, Claude Code reads only plugin keys from each repository's `.claude/settings.json`,
not its hooks (Claude Code settings documentation, read 2026-10-13, as each repository's `CLAUDE.md` says). The
plugin is then the only hook carrier, so each trigger line should appear once. If you see every trigger line
twice, say so in one line.

## 2. State on 2026-11-16 (re-read each row before acting on it)

**Open pull requests**

| Repo | PR | Title | Head | Waits on |
|---|---|---|---|---|
| kit | #279 | Availability tiers 0.80 / 0.65: registry, band, tier labels, pinned tests, season sweep | `f4c219f8` on `claude/happy-gauss-43n1eb` | David's word; owned by `session_017XWgFHSX44EFEzuEd1ipj2`, merge order deck #143 then kit #279 |
| kit | #165 | Season: daily records | `b35ad98b` on `season/daily` | **never merge** (the Runner's records PR) |
| deck | #142 | Sync the governance hooks from the library (gate fixes of 2026-11-16) | `6bc7412` on `claude/sync-library-hooks-2026-11-16` | David's word. Its kit twin #277 is merged. The old Main had no write access to the deck (its add_repo call for the deck was refused on 2026-11-16), so #142 is **yours to take over** |
| deck | #143 | Simulator availability tiers: healthy 0.88 → 0.80, risk 0.75 → 0.65 | `02f3f3a` on `claude/happy-gauss-43n1eb` | David's word; owned by `session_017XWgFHSX44EFEzuEd1ipj2` |
| deck | #5 | Mocks 35–48, instrument v2, seat equity + integrity audits, deck UX, 8/10 pull (main merged) | `e3e9d38` | an old July draft; leave it alone, mention it only if David asks |

Deck #142, before any merge: `git fetch` in the deck checkout; re-read its head, mergeable state, files (expect only
`hooks/` and `.claude/settings.json`), review threads. If it now conflicts with main (for example after #143
merges), merge main into its head branch (never rebase or force-push), then run in that checkout
`python3 hooks/selftest-turn-gates.py`, `bash hooks/selftest-receipt-law.sh`,
`python3 hooks/selftest-governance-classify.py` and `bash hooks/selftest-reminders.sh`, and push the head branch.
Then put it to David on a card: "Merge #142 (Recommended)" / "Hold #142". After a merge, check the four checksums on
the deck's main the same way as step 1.4. Re-read mergeability of the others after any merge: #142, #143 and #279
may touch the same `main`.

**Open owner decisions and DISPUTED results.** The master list is the kit's `OPEN.md` (the deck's `OPEN.md` only
points to it). Read it in full. On 2026-11-16 it held four DISPUTED rows (X-1, X-2, X-3, X-4: never cite them as
findings) and open decisions including D-S1-2, D-S1-4, D-S1-7, D-LD-2 (stale), D-INT-1 / D-S1-6 (blocked on a host)
and D-GP-2.

**Open objections:** none. David's last objection (Cam Spencer's game count, 3 vs 4, 2026-11-16) was corrected,
logged in `report/corrections-log.md`, and built into kit #275 (the scan now prices a same-day swap).

**Read first, in full, before advising on any roster move or trade:** `OWNER-PLAYBOOK.md` and
`report/corrections-log.md` (kit root and `report/`). Then the newest after-report,
`report/after-reports/after-report-2026-11-16-state-of-system.md`.

**What David has in flight (from the old session's conversation, 2026-11-16; check each against the records
before using it):**

| Item | State | Where to check |
|---|---|---|
| Cam Spencer in, Mario Hezonja out | The kit's advice on 11-16 was Kris Dunn for Hezonja (decision S-2026-11-16-01 on `season/daily`, with David's words "he will be my drop"). David then wrote "Ty Jerome is out, so I will add Spencer for tonight". The Spencer move is not in the session ledger: confirm from the move ledger whether it happened, and offer David a ledger row on a card | `data/news/league_moves_2026-11-17.json` on `season/daily` (the Runner writes it on 11-17) |
| Haliburton and Kawhi Leonard returns | ESPN return dates in the 11-16 morning pin: Haliburton 2026-11-22, Leonard 2026-11-23 (ESPN dates read as the earliest return); a second drop will be needed when they come back | `data/status/espn_injuries_<date>.json` on `season/daily` |
| Derrick White | David is open to trading him ("I already have Kyrie and Jerome", 2026-11-12); hypothetical-trade veto applies | `OWNER-PLAYBOOK.md` |
| Rebounds and steals projections running high | watch through the week-5 grade (state-of-system finding 3) | `report/accuracy.json` after Monday 11-23 |
| Minutes line now live on PTS/REB/AST | moves David's title share from about 14.8% to about 11.8% on the same rosters; a method change, not an event; the title watch now marks it as METHOD CHANGE | state-of-system report §4, §7 |
| Prior-strength re-test | scheduled in the week-10 task below | — |

## 3. Scheduled tasks to move

Re-list them yourself with `list_triggers` (read every page; `has_more` was true on the first page on 2026-11-16).
Do not copy this table into anything; it is what to expect.

**Bound to the old Main (`session_01QjgeRdpDaWgSJmGKRG8fTU`), enabled on 2026-11-16:**

| Id | Name | Kind | Next run (UTC) |
|---|---|---|---|
| `trig_01XwUKxaEnxcet8GSSzwEyHY` | Monday upkeep review | **recurring**, cron `13 16 * * 1` (UTC) | 2026-11-23 16:13 |
| `trig_01KC5HcshK1EdbsF8N6dFrqD` | Grade one-sided threes idea | one-shot reminder | 2026-11-23 17:20 |
| `trig_012QrLmwHFfrrdjkpfm4fSmN` | D-WS-2: re-grade ESPN return dates (4 weeks) | one-shot reminder | 2026-11-25 17:00 |
| `trig_01W6SNF5U51H4TfjKWpDrCA7` | Confidence report re-run: week 10 | one-shot reminder (includes the prior-strength re-test, updated 2026-11-16) | 2026-12-28 15:13 |
| `trig_01X9LxRXDYtH1eXqcbDjMoKz` | Confidence report re-run: week 15 | one-shot reminder | 2027-02-01 15:13 |

How to move them, only after David picks on a card:
- **A one-shot reminder:** read its stored prompt with `get_trigger`, recreate it with `send_later` at the same time
  (`at` = its `next_run_at`) and the same message word for word, confirm the new one is listed, then delete the old
  one with `delete_trigger`. One card can cover all four reminders: "Move all four here (Recommended)" / "Leave them
  with the old session" / "Pick one by one".
- **The recurring Monday upkeep review** cannot be moved with `send_later`. Put it to David as options, for example:
  "Recreate it here as a recurring task bound to this session, same cron and prompt, then delete the old one
  (Recommended)" / "Leave it on the old session" / "Stop it". Create or delete nothing until he picks.
- Never leave a reminder in two places, and never delete an old one before its copy is confirmed.

**Bound to the Runner (`session_01BsJA4wttu98TKVNoh6HBz1`): these stay where they are; do not move, edit or
delete them:**

| Id | Name | Schedule | Next run (UTC) |
|---|---|---|---|
| `trig_01V43JtVvW6teWGmwt17dPVw` | Fantasy kit morning run (persistent runner, can push) | `CRON_TZ=America/Los_Angeles 40 4 * * *` | 2026-11-17 12:40 |
| `trig_015cHK6ECUvXA9TX1UNTT53r` | Fantasy kit afternoon roster + status check (persistent runner) | `CRON_TZ=America/Los_Angeles 0 15 * * *` | 2026-11-16 23:03 |

**Other tasks on the account, not yours:** the season-end calibration `trig_01BR932UH9WDurXYESzkV1j5` (fresh session,
2027-03-22 16:00) and tasks bound to other sessions. Leave them.

**Runner and the new gates (harmony check).** Kit #277 brought the gate-fix hooks to main at 20:53 UTC on
2026-11-16. The Runner merges `origin/main` into `season/daily` at the start of every run, so its **afternoon run of
2026-11-16 (about 23:03 UTC)** is the first under the new hooks, and the morning run of 2026-11-17 (12:40 UTC) the
first morning. Both stored Runner prompts name `anthropic-skills:plan-gate` and `anthropic-skills:adversarial-verify`
(read 2026-11-16), which the new gates accept. Change no Runner prompt. When those runs land, read their reports on
`season/daily` (`report/briefs/afternoon_report_2026-11-16.md`, `report/briefs/morning_report_2026-11-17.md`) and
tell David in one line whether either hit a Stop block or a denied command. If one did, give him options; the fix is
made from the Runner's own conversation, not from yours.

What you never do to the Runner: push to `season/daily` without David's word, edit its prompts, re-run its steps, or
publish the deck page (`https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe`) yourself unless David asks. If David asks
you a question about a morning's numbers, read the records from `origin/season/daily` first (fetch before answering:
corrections-log row of 2026-11-14).

## 4. PR watch

Call `subscribe_pr_activity` for deck #142 (the one you take over). Do not subscribe to kit #279 or deck #143: they
belong to `session_017XWgFHSX44EFEzuEd1ipj2`; if David hands them to you, subscribe then. If a subscribe call says
another session already watches a PR, say so in one line. Never subscribe to #165.

## 5. What stays with the old Main session

Nothing that needs work. The old Main keeps its conversation and its branch `claude/market-data-workorder-mnfi2b`
(reset to main `4235127`, nothing unmerged). Once you have recreated the reminders and David has picked on the Monday
review, the old session holds no scheduled task. Only David archives a session: never call `archive_session` on it.

## 6. Your first reply to David

One bold line (plugin proven or not), one table (the step-1 checks; the PR table re-read; the scheduled tasks
re-listed), then the cards: the scheduled-task move, and deck #142 if it is ready. Load plan-gate before the first
consequential action and adversarial-verify before you report, with the Skill tool.
