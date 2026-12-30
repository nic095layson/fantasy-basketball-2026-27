# Morning report 2026-12-30

**MORNING: PASS — 2026-12-30: 24 steps; brief report/briefs/brief_2026-12-30.md; record report/briefs/morning_2026-12-30.json**

| Item | Result |
|---|---|
| T0 · path | 2026-12-30T12:41:06Z · `morning.py --since` |
| Repos | Kit present; deck repo present, up to date, not shallow; no stash; main merged in (up to date) |
| Flaim | 12 of 12 rosters, matchups, free agents (100), standings and the dated team-11 roster for 2026-12-29 all returned; no retries |
| FantasyBot | Outlook only (1 call) |
| LEAGUE LIVE | PASS — rosters from Flaim (Yahoo), pinned data/source/flaim/pull_2026-12-30.json; 4 not in the deck pool: Kenrich Williams (ANONG, BN), Matisse Thybulle (Cade n em, UTIL), Morez Johnson Jr. (Thompson Telepathy, BN), Charles Bassey (Podz, C) |
| WEEK MATCHUP | PASS — week 10 vs Scottie’s Thotties; to date from Yahoo (rebuild agrees); 2 days, 0 missing; projected 7-2-0; best pickup: add Cameron Johnson (DEN), drop Yaxel Lendeborg, after tonight's games; stream, this week only (−0.07 categories a week if kept); promises +0.27 categories this week, about +0.14 likely; 3 of 4 pickups left |
| Matchup live | Games left 28 mine / 24 Scottie’s Thotties |
| TAG OUTCOMES | PASS — 2026-12-29: 41 flagged, 15 no game, 11 played, 15 sat |
| Box scores 12-29 | 9 games, 231 lines, two outlets, 0 disputed cells |
| Decision log | R-2026-12-30-01 add_drop Alex Caruso for Derik Queen |
| Deck | Updated to v176 (version 1798634831-47ff) at https://claude.ai/artifact/Az6vPGzG6TLWrPjdAWL2pe. Spot check: the live build stamp (12:46:38Z) matches the built file. A full byte check isn't possible because the live page isn't saved to disk. Render: 7 tabs, 0 page errors |
| WROTE | 46 paths |

**League moves (2026-12-29 → 2026-12-30):**
- Snowtime: −Jordan Goodwin; Luka Doncic off IL.
- Joker: +Max Strus, −Rui Hachimura (Hachimura on waivers until 12-31, O today).
- Podz: +Dennis Schroder, −Cameron Johnson (on waivers until 12-31).
- Cade n em: Jalen Duren to IL, Moussa Diabate off IL.
- ROOKS: Jusuf Nurkic to IL, CJ McCollum off IL.
- No move by you.

**Title fell 2.9 points with no method change.** TITLE WATCH: 17.2% (was 20.1%), −2.9 against a band of ±0.8: MOVED. No kit merge and no method change since yesterday; five other teams changed rosters (above). The kit's walk did not split this move (walk: null), and I did not split it myself. Luka Doncic coming off IL for the first-place team is the most likely main cause, but that is an inference, not a measurement. The return-world figure rose, 22.3% → 23.0%.

**Brief**
- **Week 10 vs Scottie's Thotties, after 2 days: 4-5 on Yahoo.** They lead FG%, FT%, 3PTM, ST, TO. The kit projects 7-2 (6.10 expected categories, 94.1% for 5+). Games left: 28 mine, 24 theirs.
- **Tonight's lineup:** Yahoo already matches the kit's daily-fill. All 8 of your players with games are active: Gillespie, White, Durant, Bridges, Lendeborg, Queta, Queen, Poeltl. No swap is needed.
- **Top waiver pair (season):** add Alex Caruso, drop Derik Queen: +0.063 cats/week; title 18.0% (+0.8, just outside the ±0.7 sampling error). Caruso is now a free agent: today's Yahoo list shows no waiver date. Return-on-time world +0.9. Holds in 4 of 4 availability settings (+0.3 to +0.9). This week +2.5 points for 5+ (+0.23 categories), after tonight's games.
  - Collins back for Queen: +0.039; title +0.5, inside sampling error. O today; ESPN's earliest return 01-05.
  - Hachimura for Queen: +0.039; title +0.4, inside sampling error. O today; on waivers until 12-31.
- **Hold check:** the brief flags Poeltl "HOLD?": he started his last 15 games, a run that would put a free player on the starts watch.
- **Title.** 17.2% ± 0.5. If IL players return on ESPN's dates, ≈23.0% (scenario, not a forecast). Playoffs 99.9%.
  - Band from the brief (sweep of 2026-12-28, deck f261e37): TEAM_WEEK_SHOCK is FRAGILE: +3.2 / +1.7 / −0.6.
  - ROOM_RULE_ON is FRAGILE: +4.5 (rule off), on the return-world figure.
  - **Caveat (carried from 12-29):** that sweep ran before the weekly_availability change of 12-29 (engine now 8fac0ed). The brief still prints no weekly_availability band. I did not check whether any sweep has run on the new constants. Treat the bands as from the old configuration.

**Decision for David (record only, nothing done):**
1. **Add Caruso, drop Queen after tonight's games (Recommended).** He is the top season pair and the best of the three for this week. His title gain is at the edge of sampling error, so treat it as a modest gain, not a sure one. This uses the 2nd of 4 adds.
2. **Stream Cameron Johnson for Lendeborg (the week card's pick).** It's worth about +0.14 categories this week and costs −0.07 a week if kept. Playbook §3 says to hold the last add for Sat/Sun, and this one would leave 2.
3. **No move.** You are projected 7-2 with 94% for 5+. That keeps all 3 adds for the weekend.

**Open (unchanged):** a corrections-log row for my overstated week figures of 12-26. It is offered and not answered.
