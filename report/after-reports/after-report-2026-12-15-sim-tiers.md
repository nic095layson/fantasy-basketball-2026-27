# After-report 2026-12-15: simulator availability tiers to the measured 0.75 / 0.59 (D-AV-1, Fix 2)

Updated 2026-12-28 (§3c): the minor-knock tier (mild) merges at 0.64, not the 0.75 of 12-15. No pull that day either:
kit main a2bea2d5 and season/daily 13e5c72d, records read only.

Pull window: 2026-12-15 → 2026-12-15 (no pull: kit main ae0642f5; season/daily 69de01fe records read only).

Runner impact: code-only. The tiers change when the deck PR merges (not before Monday 2026-12-28). Neither prompt changes.

Pool rows touched: none

**Request (owner, 2026-12-15):** "Can you please also proceed with Fixes #'s 2 - 6?" On the cards the owner picked
"Re-fit to measured, Monday" (tiers to 0.75 / 0.59, a method change that lands Monday 2026-12-28), then "Deck push,
draft PRs" (the deck re-attached with push rights).

**What was analysed:** deck main 4fcd92b (engine files ecb60cb). The deck branch `claude/sim-tiers-0p75-0p59`:
b10f07f (the tiers) and f664f5b (the references). Kit main ae0642f5. The 12-15 morning inputs (season/daily 69de01fe).

**Method and verification, as stated to the owner before the runs:**
- **Values:** fit_week7 healthy 0.754 (SE 0.005, n 6,932) → 0.75; risk 0.588 (SE 0.017, n 822) → 0.59; no floor.
- **References:** 10k seasons × seeds 2026 / 2027 × draft and season CV, tag `_t7559_s11` (the 2026-11-16 precedent).
- **Known answer:** the new engine patched back to 0.80 / 0.65 must reproduce the live `_t8065_s11` files seat for seat.
- **Band:** per tier, the old value and its mirror around the fit, one tier at a time (healthy 0.80 / 0.70, risk 0.65 / 0.53).
  This was my choice, the analogue of the 2026-11-16 rule; stated in the plan.
- **Headline:** the 12-15 title share run the brief's way (10,000 seasons × 2 seeds), old tiers vs new.
- **Sweep:** 6,000 seasons × 2 seeds on the 12-15 inputs, on the committed engine, plus a control sweep on the old
  tiers with the same inputs.

**Headline (updated 2026-12-28, §3c): the owner's title share is 21.4% on the 12-28 inputs, and the chance to reach the
final is 36.7%, on the tiers that now merge: healthy 0.75, risk 0.59, mild 0.64.** On the live settings (0.80 / 0.65 /
0.79) the same rosters read 23.3% and 38.8%. Mild at 0.64 replaces the owner's 12-15 pick of 0.75, by the council the
owner convened on 12-28 (4-1). `TEAM_WEEK_SHOCK` is FRAGILE: +3.1 (no shock) / +1.5 (shock at the old 0.06) / -1.2
(shock at the fit + 2 SE, 0.13). `weekly_availability` is SENSITIVE: -0.5 (healthy 0.80) / -0.3 (healthy 0.70) / -1.8
(risk 0.65) / +0.8 (risk 0.53). Mild, outside that sweep, moves the figure by +2.7 (0.75) / -2.5 (0.53), all of it
through Kyrie Irving. The headline 21.4 ± 0.2 (MC, four seeds at 10,000 seasons) lies within those bands. The headlines
below are kept as first reported and are superseded.

**Headline of 2026-12-16 (after the mild pick, §3b):** on the 12-15 inputs the owner's title share is 27.3% on
the tiers as they stood then (healthy 0.75, mild 0.75, risk 0.59): 27.1 → 28.5 for healthy and risk, then → 27.3 for
mild, which only Kyrie Irving carries. The figures below are the healthy-and-risk step alone, as first reported.

**First headline (healthy and risk only):** on the 12-15 inputs the owner's title share moves from 27.1% to 28.5% on the new tiers (+1.4).
`weekly_availability` stays FRAGILE: +0.7 (healthy at the old 0.80) / -0.2 (healthy at the mirror 0.70) / -1.5 (risk
at the old 0.65) / +2.2 (risk at the mirror 0.53). `TEAM_WEEK_SHOCK` is FRAGILE: +9.2 (no shock) / +5.0 (shock at the
old 0.06) / -1.2 (shock at the fit + 2 SE, 0.13). The headline 28.5 ± 0.3 (MC, the two-seed mean at 10,000 seasons)
sits inside those bands. The shock band, not the tiers, is the larger uncertainty: it grew with the 12-15 inputs, not
with this change (§3).

## 1. The change

| Where | Before | After |
|---|---|---|
| deck `arena/arena.py` `weekly_availability` | healthy 0.80, risk 0.65 | healthy 0.75, risk 0.59; mild 0.79, recovery and out 0.0 unchanged |
| deck `docs/draft-deck.html` `weeklyAvail` (page twin) | 0.80 / 0.65 | 0.75 / 0.59 |
| deck `arena/patches.py` avail patch keys | 0.80 / 0.65 | 0.75 / 0.59 (a stale key turns every avail variant into a silent no-op) |
| deck references | `_t8065_s11` | `_t7559_s11` added; the old files kept |
| kit `scripts/redteam/sweep.py` `REFERENCE` | `_t8065_s11` | `_t7559_s11` |
| kit `constants_registry.json` `weekly_availability` | 0.80 / 0.65, band 0.88 / 0.78 / 0.75 / 0.56 | 0.75 / 0.59, band 0.80 / 0.70 / 0.65 / 0.53, record appended |
| kit `accuracy_week.py` | rows keyed by assumed value only | each row also names its tier (`tier_names`, read from the live engine) |
| kit `fit_constants.availability_pool` | value map only | a row's `tier` wins; the value map is kept for weeks 1-9 |
| kit `season_deck.py` Health group | value map only | a row's `tier` wins (`groupOf`) |

**Blocking dependency (stated in the plan):** healthy 0.75 is the value risk carried in weeks 1-3. With rows keyed by
value alone, week 10's healthy games would pool into the risk fit and show as "Injury risk" on the Week tab, with no
error raised. The red-first deck test showed exactly that: Healthy read 0.88, and week 10's 0.75 row sat under
Injury risk. Rows now name their tier, and the value map is used only for rows that don't.

## 2. Verification (EVIDENCE)

| Check | Result (evidence: the command output, this session) |
|---|---|
| Deck tests red first | test_patches failures=1; test_card 2 of 103 (`MILD` and the page twin) |
| Deck tests after | test_bracket, test_patches, test_pool, test_schedule, test_season_cv, test_windows OK; test_card 103 of 103; test_draft 67 of 67 |
| Engine fingerprint (`test_season_cv`) | failed as expected (models sha 3d65e38a2a74c817 → 3aaeb258fdf9bb1a); re-pinned, the old values kept in the comment |
| Known answer | the new engine with `{"avail": [0.80, 0.65]}` reproduces all four `_t8065_s11` files: `teams` identical (seeds 2026, 2027 × draft, season CV) |
| New references, seat 10 title | draft CV 22.90 / 22.98 → 24.05 / 25.11; season CV 22.53 / 22.55 → 22.83 / 23.98 (draft configuration) |
| Kit tests red first | TierNames errors=2, TierField errors=1, AvailabilityTierNames failures=1 |
| Kit tests pinned to the old tiers | test_fit_constants (risk/healthy 0.65/0.80 → 0.59/0.75), test_tag_overrides (healthy 0.80 → 0.75), test_weekly_preview (band labels and the fake engine's values recomputed) |
| Kit full suite | 1,403 OK (2 skipped) |
| 12-15 title share, old tiers (the patch) | 27.27 / 26.89, mean 27.08: the morning brief's figure, reproduced exactly |
| 12-15 title share, new tiers | 28.29 / 28.66, mean 28.48 |
| Sweep on the committed engine (deck f664f5b) | baseline 27.37 / 28.28, within 3 SE of its 10k reference on both seeds; MC SE 0.54 |

The first new-tier sweep ran on the uncommitted tree and recorded itself as deck 4fcd92b, a fingerprint that does not
name the engine it ran on. It was rerun on the committed f664f5b. That rerun reproduced every figure and is the record
kept here (`redteam-2026-12-15-tiers/sweep.json`).

## 3. Bands, and why the shock band grew (EVIDENCE, then INFERENCE)

| Constant / variant (source: each column's sweep.json; 12-14 on season/daily) | 12-14 sweep (12-14 inputs, old tiers) | control (12-15 inputs, old tiers) | this change (12-15 inputs, new tiers) |
|---|---|---|---|
| baseline (6,000 × 2) | — | 26.62 / 26.70 | 27.37 / 28.28 |
| TEAM_WEEK_SHOCK no shock | +5.28 | +8.16 | +9.20 |
| TEAM_WEEK_SHOCK old 0.06 | +3.19 | +4.53 | +4.98 |
| TEAM_WEEK_SHOCK 0.13 | -0.55 | -1.02 | -1.18 |
| risk, the old value (0.75 → 0.65 now) | -2.31 | -2.20 | -1.49 |
| risk, the lower variant (0.56 → 0.53 now) | +2.16 | +2.46 | +2.23 |
| healthy, the old value (0.88 → 0.80 now) | -0.34 | +0.50 | +0.71 |
| healthy, the other variant (0.78 → 0.70 now) | +0.17 | +0.00 | -0.17 |

- EVIDENCE: the shock's no-shock shift went from +5.3 to +8.2 on the old tiers once the inputs moved from 12-14 to
  12-15, then to +9.2 on the new tiers. The difference between the last two is +1.0. Its MC error is about 0.76
  (0.54 × √2), so that step is 1.4 SE.
- INFERENCE: the inputs drive the larger shock band, the tier change at most a little. This is the same day the title
  share jumped 22.6 → 27.1 (after-report-2026-12-15-title-jump.md): SNOWTIME's IL moves and the week-7 schedule.
- Not attempted: which 12-15 input moves the shock band. That would take a sweep per input, the trace's method.

`weekly_availability` is FRAGILE: +0.7 (healthy at the old 0.80) / -0.2 (healthy at the mirror 0.70) / -1.5 (risk at
the old 0.65) / +2.2 (risk at the mirror 0.53); the title share of 28.5 ± 0.3 (MC) lies within that band.
`TEAM_WEEK_SHOCK` is FRAGILE: +9.2 (no shock) / +5.0 (old 0.06) / -1.2 (0.13); the same headline lies within it.
`PCT_MIX_INFL` is SENSITIVE (+1.2 / -0.7) and `GAMES_PER_WEEK` is SENSITIVE (-0.4 / +1.1).

## 3a. The 12 red-team attacks, rerun on the new engine (owner, 2026-12-15: "Rerun attacks now")

Each attack was rerun as on 2026-11-16, on deck f664f5b. The old records are kept as `*_pre-2026-12-15-tiers.json`
and each attack has a history row in `scripts/redteam/attacks.json`. A-1, A-3, A-5, A-6 and A-9 were repointed to the
new tiers or the `_t7559_s11` references; the other seven ran unchanged.

| Attack (evidence: each record, this session) | Before (0.80 / 0.65) | Now (0.75 / 0.59) |
|---|---|---|
| A-1 known answers | exact | exact to the last digit |
| A-2 board join | 0 line differences | 0 (309 joined) |
| A-3 card vs simulator | max gap 0.0029 / 0.0036, rank 1.0 | 0.0031 / 0.0037, rank 1.0 |
| A-4 ties per matchup | 0.162 / 0.162 | 0.165 / 0.167 |
| A-5 harness baseline | within 3 SE | within 3 SE (24.65 / 24.80 vs 24.05 / 25.11) |
| A-6 Jalen Johnson for Durant | positive everywhere (smallest +0.67) | positive everywhere (smallest +0.25) |
| A-6 Draymond Green for Braun | conditional (negative only with no shock) | conditional, the same way (-0.05 / +0.22) |
| A-7 constants | 53 = 53 | 54 = 54 |
| A-8 draft sweep | shock FRAGILE, tiers SENSITIVE | the same tiers (shock +6.3 / +2.9 / -0.3) |
| A-9 spec-built attacker | PASS | FAIL on pwins (12 of 12 seats), then PASS on every section after the spec amendment below |
| A-10 IL-return known answers | 4 of 4 PASS | 4 of 4 PASS (never = brief 21.36 / 20.95) |
| A-11 drop-order robustness | rule's pick last | rule's pick last; top two pairs swapped, still a near-tie |
| A-12 availability consistency | 0 contradictions | 0 contradictions; week_matchup differs (recomputed on the new engine) |

**A-9 (EVIDENCE):**
- The FAIL comes from the 2026-11-16 card change, not from this one. The kit's `co_gm.pwins` gained the shared-shock
  variance term in 193d1b4 (2026-11-16 22:59 UTC), and SPEC.md §5 never did.
- A-9's last PASS ran on kit 7ba438d at 21:32 UTC, 87 minutes before that change. Its record stayed CURRENT because
  the attack runner reads each record's engine fingerprint, and the change was to the kit, not the deck engine.
- The same comparison with the engine's shock term switched off passes pwins 12 of 12 exactly.
- The tier numbers in SPEC.md §2 and attacker.py were edited by this session, so the attacker's independence is not
  fresh for them (as on 11-16).

**A-10:** my first run used the kit worktree, which read today's `league_schedule.json` instead of the 11-12 one, and it
failed `never_equals_brief_headline` (19.97 / 20.54 vs 21.36 / 20.95). Run from the 11-12 records checkout, as on
11-16, it passes exactly. The failed run is not kept.

**A-9 amended (owner, 2026-12-15: "Amend A-9 spec"):**
- SPEC.md §5 now gives `pwins` the card's shared-shock term: each counting category's variance plus
  0.11²·(mu_m² + mu_o²). `pcat` is unchanged. attacker.py was edited to match by this session, so independence is not
  fresh for that term.
- Rerun on f664f5b: every section PASS, pwins 12 of 12 within 1e-9 (the tolerance unchanged), season max |z| 2.14.
- The FAIL records are kept as `*_pre-2026-12-15-pwins.json`.

**The attacks gate (`run_attacks --check`) reads PASS, 12 CURRENT.** It judges each record's engine, not its verdict:
before the amendment it passed with A-9's record saying FAIL. That gap in the checker is not fixed here (decision 3).

## 3b. Mild 0.79 → 0.75, equal to healthy (owner, 2026-12-15: "Set to 0.75, = healthy")

**Method, as stated to the owner before the runs:**
- Mild is set equal to healthy's 0.75. fit_week7 measured mild at 0.771 (SE 0.061, n 48), within 1 SE of healthy.
- Every place that grouped a tier by its value now keys it by name, because two tiers now share 0.75. The engine names
  each player's tier (deck `arena.WEEKLY_TIERS`, `arena.weekly_tier`, 9a924f2). The places changed are the accuracy
  rows (week 10 on), the fit pool, the sweep's avail patch and A-5's patch.
- References are 10k seasons × seeds 2026 / 2027 × draft and season CV, tag `_t7559_m75_s11` (deck bf1e140).
- Known answer: patched back to 0.80 / 0.65 / 0.79, the engine must reproduce `_t8065_s11` seat for seat.
- Headline and sweep run on the same 12-15 inputs as §3 (`redteam-2026-12-15-mild/`); then all 12 attacks are rerun.

**Results (EVIDENCE: the records named, this session):**

| Check (evidence: the record or run named, this session) | Result |
|---|---|
| Known answer, four reference files | **exact**: teams identical, seat for seat |
| Deck tests (test_patches, test_card 103, test_season_cv re-pinned, test_gates 54) | all pass |
| Kit suite, 1,405 tests | pass, after two pinned expectations were updated (registry ignore, hover text) |
| Rostered `-mild` players on 12-15 | **one: Kyrie Irving, the owner's** (12-15 league state) |
| Owner title share, 12-15 inputs, 10,000 seasons × 2 seeds | **28.48 → 27.32** (28.29 / 28.66 → 27.06 / 27.59) |
| Same, the sweep's baseline (6,000 × 2) | 27.37 / 28.28 → 26.22 / 27.12; within 3 SE of its 10k reference |
| Draft-day reference, seat 10 (draft CV, then season CV) | 24.05 / 25.11 → 22.66 / 24.11; 22.83 / 23.98 → 22.54 / 22.85 |

The title share drops by 1.2 points (MC SE about 0.3 on each figure), all of it from one player. Irving's simulated
games fall about 5% (0.79 → 0.75), and no other team carries a mild player. The two runs agree on the size (−1.16
and −1.15); they share their inputs, so this is consistency, not an independent replication.

**Bands on the 12-15 inputs (`redteam-2026-12-15-mild/sweep.json`, deck bf1e140):**

- `TEAM_WEEK_SHOCK` is FRAGILE: +8.8 (no shock) / +4.5 (shock at the old 0.06) / -0.9 (0.13).
- `weekly_availability` is FRAGILE: +0.8 (healthy at the old 0.80) / +0.1 (healthy at the mirror 0.70) / -1.1
  (risk at the old 0.65) / +2.2 (risk at the mirror 0.53).
- Headline 27.3 ± 0.3 (MC); it sits inside both bands.
- `PCT_MIX_INFL` and `GAMES_PER_WEEK` are SENSITIVE. The rest are ROBUST.

Mild is not swept: it covers one player, and the band moves healthy and risk only.

**The 12 attacks, rerun on deck bf1e140** (old records `*_pre-2026-12-15-mild.json`; a history row each in
`scripts/redteam/attacks.json`): `run_attacks --check` gives PASS, 12 CURRENT.

| Attack (evidence: each record, this session) | Before (mild 0.79) | Now (mild 0.75) |
|---|---|---|
| A-1 known answers | exact | exact (spec mild 0.75) |
| A-2 board join | 0 differences | 0 |
| A-3 card vs simulator | max gap 0.0031 / 0.0037 | 0.0031 / 0.0035, rank 1.0 |
| A-4 ties per matchup | 0.165 / 0.167 | 0.167 / 0.167 |
| A-5 harness baseline | within 3 SE | within 3 SE (23.03 / 23.65 vs 22.66 / 24.11) |
| A-6 Jalen Johnson for Durant | positive everywhere | **conditional**: one seed negative at shock 0.13 (−0.23 / +0.63) |
| A-6 Draymond Green for Braun | conditional (no shock) | conditional, the same way (−0.42 / +0.25) |
| A-7 constants | 54 = 54 | 54 = 54 |
| A-8 draft sweep | shock FRAGILE, tiers SENSITIVE | the same tiers (shock +5.1 / +2.7 / −0.9) |
| A-9 spec-built attacker | PASS | PASS (spec rule 2 amended; edited by this session, independence not fresh for that line) |
| A-10 IL-return checks | 4 of 4 PASS | 4 of 4 PASS (headline 20.53 / 19.62) |
| A-11 drop band | PASS | PASS, order unchanged |
| A-12 page consistency | 0 contradictions | 0 contradictions |

A-6 now flips sign under one variant, so the Durant swap reads as conditional (red-team rule: never a verdict). It is
a draft-day decision and changes nothing now. A difference of 0.23 sits within a single seed's MC noise.

## 3c. Mild 0.75 → 0.64 (council 4-1, 2026-12-28, on the owner's word)

**Why it changed again.** The 12-15 pick ("Set to 0.75, = healthy") rested on fit_week7: mild 0.771 (SE 0.061, n 48).
Two weeks later fit_week9 (season/daily, weeks 1-9) measures mild at **0.613 (SE 0.062, n 62)**: Kyrie Irving played 20
of 30 of his team's games and Damian Lillard 18 of 32, and they are the tier's only two players. fit_week9 leaves the
other two tiers where they are (healthy 0.745, SE 0.005, n 8,968; risk 0.598, SE 0.015, n 1,050). The 12-28 upkeep report
gave the owner three choices; the owner answered "Invoke council to deliberate. Proceed with their decisions". The
council voted 4-1 for 0.64. The dissent (hold 0.75: 62 games of two players are few) flips if the two are still under
0.68 after 30 more games.

**Method, as stated to the owner before the runs:**
- 0.64 = October's rule (owner 2026-10-13) on the re-fitted tiers: mild takes 0.15 / 0.22 of the healthy-to-risk gap,
  0.75 - 0.16 × (0.15 / 0.22). The measured 0.613 is 0.4 SE below it; the old 0.75 is 2.2 SE above the measurement.
- References are 10k seasons × seeds 2026 / 2027 × draft and season CV, tag `_t7559_m64_s11` (deck f261e37).
- Known answers: patched to 0.80 / 0.65 / 0.79 the engine must reproduce `_t8065_s11`, and patched to 0.75 / 0.59 / 0.75
  it must reproduce `_t7559_m75_s11`, seat for seat.
- Headline: the 12-28 morning's rosters, lines and schedule (season/daily 13e5c72d), 10,000 seasons × seeds 2026-2029.
  Sweep: the same inputs, 6,000 × 2 (`redteam-2026-12-28-mild64/`). Then all 12 attacks are rerun.

**Results (EVIDENCE: the records named, this session):**

| Check (evidence: the record or run named, this session) | Result |
|---|---|
| Known answers, eight reference files | **exact**: teams identical, seat for seat |
| Deck tests | red first (test_patches 2, test_card 2 of 103), then all pass; test_season_cv re-pinned, and patching mild back to 0.75 reproduces the pin before it |
| Kit tests | red first (constants registry against the engine; the page's legend), then all pass (counts in gates.json) |
| Owner title share, 12-28 inputs | **24.1 → 21.4** (0.75 → 0.64), MC SE 0.2; reach the final 39.6 → 36.7 |
| Same rosters on the live settings (0.80 / 0.65 / 0.79) | 23.3 title, 38.8 final |
| Mild at 0.53, the mirror of 0.75 around 0.64 | 18.9 title, 33.8 final |
| Draft-day reference, seat 10 (draft CV, then season CV) | 22.66 / 24.11 → 20.34 / 21.11; 22.54 / 22.85 → 20.20 / 21.44 |

Mild moves the title share by +2.7 / -2.5 points across 0.75 / 0.53. That is a FRAGILE size by the kit's own line (2
points), carried by one rostered player: Irving. Lillard sits on another team's IL and the headline leaves him out.

**Bands on the 12-28 inputs (`redteam-2026-12-28-mild64/sweep.json`, deck f261e37; MC SE 0.54):**

- `TEAM_WEEK_SHOCK` is FRAGILE: +3.1 (no shock) / +1.5 (shock at the old 0.06) / -1.2 (0.13).
- `weekly_availability` is SENSITIVE: -0.5 (healthy at the old 0.80) / -0.3 (healthy at the mirror 0.70) / -1.8 (risk
  at the old 0.65) / +0.8 (risk at the mirror 0.53). Mild is not one of its variants; its band is the table above.
- The rest are ROBUST. Headline 21.4 ± 0.2 (MC); it sits inside these bands.

**The 12 attacks, rerun on deck f261e37** (old records `*_pre-2026-12-28-mild64.json`; a history row each in
`scripts/redteam/attacks.json`): `run_attacks --check` gives PASS, 12 CURRENT.

| Attack (evidence: each record, this session) | Before (mild 0.75) | Now (mild 0.64) |
|---|---|---|
| A-1 known answers | exact | exact (spec mild 0.64) |
| A-2 board join | 0 differences | 0 |
| A-3 card vs simulator | max gap 0.0031 / 0.0035 | 0.0028 / 0.0035, rank 1.0 |
| A-4 ties per matchup | 0.167 / 0.167 | 0.166 / 0.167 |
| A-5 harness baseline | within 3 SE | within 3 SE (20.62 / 20.93 vs 20.34 / 21.11) |
| A-6 Jalen Johnson for Durant | conditional (-0.23 / +0.63 at shock 0.13) | positive in every variant (smallest +0.25) |
| A-6 Draymond Green for Braun | conditional (no shock) | conditional (shock 0.13: -0.55 / +0.72) |
| A-7 constants | 62 = 62 | 62 = 62 |
| A-8 draft sweep | shock FRAGILE, tiers SENSITIVE | shock FRAGILE (+3.1 / +1.8 / -0.8), tiers SENSITIVE, PCT_MIX_INFL SENSITIVE |
| A-9 spec-built attacker | PASS | PASS, pwins 12 of 12 (spec rule 2 amended; edited by this session, independence not fresh for that line) |
| A-10 IL-return checks | 4 of 4 PASS | 4 of 4 PASS (headline 17.71 / 16.62) |
| A-11 drop order | the two pairs that drop Queta best; the rule's pick last | the same two best in every variant; the rule's pick third in 6 of 11 |
| A-12 page consistency | 0 contradictions | 0 contradictions |

A-6 and A-11 rest on decisions already taken (draft day, 11-12), so their changes alter nothing now.

## 4. Bounds

- **Out of scope by design:**
  - a separate mild fit: mild keeps October's rule (§3c). Its sample is two players (n 62 through week 9), and the
    council's dissent asks for another look after 30 more of their games.
  - the shock constant itself.
  - the draft-day tools (`hoops.availability`, the board's 1.0 / 0.78), which the simulator does not read.
- **In scope and unverified:**
  - healthy and risk rest on weeks 1-7. CHECKED 2026-12-28: fit_week9 leaves both within 1.2 standard errors of the
    values here (healthy 0.745 ± 0.005 against 0.75; risk 0.598 ± 0.015 against 0.59), so they stand.
  - the deck's `test_gates.py` was cut short twice by my own branch switching; its result on the branch is given in
    the PR body.

## 5. Decisions for the owner

1. **Merge on 12-28 at 0.75 / 0.59 / mild 0.64 (Recommended)**, or hold to Monday 2027-01-04. The merge goes by your
   word, the deck PR first and then the kit PR.
2. **Mild: DECIDED 2026-12-28 (council 4-1, "Proceed with their decisions"): 0.64, done (§3c).** It replaces your
   12-15 pick ("Set to 0.75, = healthy", §3b), which never reached main.

3. **A-9's spec: DECIDED 2026-12-15 ("Amend A-9 spec"), done (§3a).** Still open: the attack runner could also read
   each record's verdict, so a FAIL cannot sit under a PASS line. That is a checker change, not built.

## 6. Provenance

The main session of 2026-12-15, session model A. Records in `report/after-reports/redteam-2026-12-15-tiers/`:
- `sweep.json` and `sweep.log`: the sweep on deck f664f5b, with its pinned inputs;
- `control-old-tiers/`: the same sweep on deck 4fcd92b;
- `title_old_tiers.json` and `title_new_tiers.json`, from `title_ab.py`.
The known-answer runs were compared in scratch and not committed; the comparison is the table in §2.
Records in `report/after-reports/redteam-2026-12-15-mild/` (§3b):
- `sweep.json` and `sweep.log`: the sweep on deck bf1e140, with its pinned inputs (the same files as §3);
- `title_mild_075.json`, from `title_ab.py` on the 12-15 records.
The mild known answer was compared in scratch against the four `_t8065_s11` files (teams identical).
Records in `report/after-reports/redteam-2026-12-28-mild64/` (§3c), the main session of 2026-12-28, session model A:
- `sweep.json` and `sweep.log`: the sweep on deck f261e37, with its pinned inputs (season/daily 13e5c72d);
- `title_mild_ab.json`, from `title_ab.py`: title and reach-the-final share on four seeds for 0.64, 0.75, 0.53 and the
  live settings.
The §3c known answers were compared in scratch against the eight reference files (teams identical). fit_week9 is
`report/fits/fit_week9.json` on season/daily.
