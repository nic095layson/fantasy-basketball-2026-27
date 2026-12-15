# Old MAIN chat, 2026-12-14T15:45:57.929Z (verbatim)

Context: The owner asked: "What about system operations and procedures? Were we having weekly targets floor certain calculations that we were monitoring before deciding to improve / change anything?" (2026-12-14 15:44Z).

Extracted mechanically from the old MAIN session's transcript (message uuid `150e70cb-6ac1-4f07-b647-e15854e62911`); the text below the line is byte for byte what the session showed the owner, sha256 `2ab47ef84637a30f8ab2b2e3830896afaef098c1c0d1580fad30c4e33c7e4cbb`. It is a chat answer, not a gated record: its numbers were not re-run for this copy. Known errors in it are listed in OPEN.md row D-CL-1, not fixed here.

---

**Yes. Each change to the model had a rule set in advance, and we checked it against the finished weeks (the Monday fits record) before changing anything. One rule was met and acted on today. Two settings are drifting past their floors. And one new jump, from week 7, needs explaining before anyone acts on it.**

### The standing monitors (as of 12-14)

| Monitor | Rule set in advance | Status now | Action taken |
|---|---|---|---|
| **D-RG-1**: forecast using real games vs flat 3.5 games | Switch only after real games scores better for 4 weeks in a row, and only on your word | Met in weeks 3–6. Week 7 broke the streak: 0.280 real vs 0.279 flat | **Switched today (#324), on your order** |
| **D-TS-1**: new threes-made line vs the current line | Switch only if it's more accurate in 3 of 4 weeks in a row | Week 7 a tie (0.54 vs 0.54) | Stays off |
| **Minutes line** | Your switch, 11-16 | Points miss shrank from 3.46 to 3.13 and bias from 8.7% to 2.7% (weeks 2–6) | In force |
| **Availability**: share of games players actually play, refit each Monday | You picked "fit with a floor" on 11-16; floor set at **0.80 healthy / 0.65 injury risk** | Measured **0.754 healthy (n 6,932) / 0.588 risk (n 822)**. Both are below their floors and still falling (0.779 / 0.559 at week 4) | None. The floor is holding the setting up |
| **Shared games shock**: one random factor that changes how many games a team gets in a given week | Refit each Monday; changed from 0.06 to 0.11 on 11-16 (Council 4–1) | Fit was 0.123 through week 6, then **jumped to 0.232 (± 0.023) through week 7**. The model's weekly level ran 1.18 (was 1.10) | None |
| **Weekly stress test** | Tier rule: under 1 point robust, 1–2 sensitive, 2 or more fragile | Shock and availability went from sensitive (12-07) to **fragile (12-14)** | Reported this morning |
| **Your weekly win forecast** | Graded each week | Week 7: 61.9% to win; you won 8 categories. Your forecast's error score (Brier, where 0.25 is a coin flip and lower is better) is 0.161 vs 0.264 for the comparison baseline | — |

### What this means
- **Availability:** players have played fewer games than the model assumes, in every week so far. The floor you chose is now the only thing holding the model's assumption at 0.80/0.65. That's why moving it swings your title chance by about ±2.2 points.
- **Shock:** the jump from 0.123 to 0.232 came in a single week. Week 7 was a two-week matchup (11-30 to 12-13) that included Cup-window games, and the dated schedule is known to miss those (corrections log, 12-05). That's a likely cause of the jump, but **I haven't traced it**, so it's a suspicion, not a finding.
- **The league forecast scored worse than a coin flip two weeks running** (week 6: 0.297 / 0.281; week 7: 0.279 / 0.280). That's a watch item, not yet a trend.
- **Season-end calibration** (2027-03-22) is when the 25 hand-set constants get measured properly.

### Procedures
- The manager-log step was taken out of the morning run on 12-10, so the watchdog's daily false alarm is gone.
- **Still open:** pasting the run-watch text into the Runner (your 12-12 "fold into Runner" pick).

### Options
1. **Trace the week-7 shock jump first (Recommended):** check whether two weeks and Cup games inflated it. Read only, no change. The availability floor stays.
2. **Hold until season-end calibration:** keep both settings as they are and keep reporting the fragile bands.
3. **Re-fit availability now:** lower the floor toward the measured 0.75/0.59. That's a method change, so it lands on a Monday and needs your word.

How do you want to handle the two drifting settings?
