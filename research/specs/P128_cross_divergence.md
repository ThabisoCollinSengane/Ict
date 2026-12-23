# P128 — When EURUSD and GBPUSD pull apart, does the gap close? (EURGBP, and AUDNZD the same way)

Status: APPROVED 2026-12-23 (trader, as written) — DONE 2026-12-23: both sides FAILED on 2010-25, 2026 not read, audit CLEAN
Correction after the run: section 7's power table is wrong. Real trades vary ~0.84R each, not 0.52R, so a true 15% effect would clear rule 1 only ~7% of the time (audit estimate). No rule was changed.
Author: spec-writer · Approved by: trader (2026-12-23; Q1 multi-day dropped, Q2 use the assumed spreads 1.5 / 2.0 pips and say so, Q3 crosses judged together)

**Four words used throughout:**
- **Gap:** how much further one pair has moved than its sister since the day's start.
- **Converge:** bet that the gap closes. **Continue:** bet that it keeps widening.
- **Stretch:** the size of the gap at entry, in pips of the cross.
- **R:** the risk on the trade, entry to stop. Here 1R = the stretch.

## 1. The idea
- **In the trader's words (2026-12-23):** "Let's do forex and intermarket analysis."
- **Why this version:** every intermarket test so far tried to call the DOLLAR, and failed. This one takes the
  dollar out. Long EURUSD + short GBPUSD is the same position as long EURGBP, so the gap is traded as ONE
  EURGBP position with one spread. AUDUSD vs NZDUSD is AUDNZD in the same way.
- **Said plainly:** this is the SMT idea in relative form, but mechanically it is a "does the cross snap back or
  run on after an unusual move" test. Nothing more mysterious than that.
- **Mechanical rule (one sentence):** in the killzones, the first time today's gap reaches 2x its normal size for
  that clock time, trade the cross at the next minute's open, stop one stretch away, out at 16:00 ET.

**Already tested? Nothing equivalent, but one test comes close.** EURGBP and AUDNZD appear in CLAUDE.md as gates
and pair selectors, never as something traded.

| P | What it tested | What it found |
|---|---|---|
| **P120, pair selection** (closest) | Does EURGBP's own recent direction pick the better of EURUSD / GBPUSD over 4h? That is "the gap continues", at any gap size, 2022-2026 | Nothing passed. One read of eight (`latch_h4`) picked the WORSE pair every period: −1.6±1.0, −0.8±0.6, −2.1±0.8 pips. A faint lean to converge, about the size of the cost |
| P120, P124, P126 | Dollar or pair direction from structure, session position, the current hour | All coin flips. P126's cross read: 50.5 / 50.4 / 50.1% |
| P65, P66 | EURUSD, GBPUSD and DXY raiding together vs one pair alone | All ~50%, including one pair alone |
| P88-P96 | SMT as a filter on EURUSD / GBPUSD trades | Mixed to negative, and run on the engine later found to read the future. They tested the dollar pairs, never the gap |
| P44 note, P108 | SMT pair preference; trading the strongest currency | Preference flipped sign between halves; strongest-currency trades did worse (same faulty engine) |
| P79 | US yields | Confirm the dollar the same day, do not predict the next |

**What is new:** only unusually large gaps, the cross itself as the trade, and 2010-2021 data.

## 2. What is known at decision time
Checks every 15 min, 03:00-05:00 and 07:00-10:00 ET (22 checks a day). First trigger only: one trade per cross per day.

| Read | Timeframe | How the forming bar is excluded |
|---|---|---|
| Gap D | M1 closes of the two dollar pairs | % move of EURUSD minus % move of GBPUSD since 00:00 UTC (AUDUSD minus NZDUSD). Uses the last M1 bar that CLOSED at or before the check. No higher timeframe is read |
| Normal size U | same gap, same clock time | root-mean-square of D over the previous 60 weekdays. Today is not in it |
| Trigger | — | absolute D / U >= **2.0**. One threshold, fixed now |
| Entry price | M1 of the cross | the OPEN of the first M1 bar that starts at or after the check, never the close that triggered (the bounce trap from P124 / P126) |

- The gap is read from the two dollar pairs, the trade is priced on the cross. A flicker in the cross quote
  therefore cannot create both the signal and the profit. This matters most for a snap-back test.
- If any of the three series has no bar in the last 5 minutes, or the cross quote and the pair-implied price differ by
  more than 10 pips, the check is skipped and counted.
- Everything is closed by 16:00 ET, before the 17:00 ET spread blow-out (P78). No swap is paid.

## 3. The trade, outcome and baseline
- **Two sides, exact mirrors:** CONVERGE trades against the gap, CONTINUE trades with it. Same entry, same stop
  distance (1 stretch), same exit (stop, or the 16:00 ET open). No target, no trailing.
  In words: converge is wrong if the gap doubles; continue is wrong if the gap fully closes.
- **Outcome:** average R per trade after costs. Average pips, before and after costs, shown next to it.
- **Correct baseline:** on a random walk both sides earn zero before costs and minus the cost after. So the bar is
  not 50% wins, it is "better than minus the cost", and to be worth trading it must be above zero.
- **Costs (ASSUMPTIONS, not checked against the trader's account):**

| | EURGBP | AUDNZD |
|---|---|---|
| Spread, round trip | 1.5 pips | 2.0 pips |
| Entry slippage (config `SLIPPAGE_PIPS`) | 0.5 | 0.5 |
| Extra slippage if stopped | 0.5 | 0.5 |
| **Typical total** | **~2.0** | **~2.5** |

  `config.PAIR_SPREAD_PIPS` has no entry for either cross; its default of 1.0 looks too kind for them. A
  double-spread row is reported, not gated.
- **Win rate is reported, not gated.** It is set by where the exits sit: a close target with a far stop wins often and
  can still lose money. Average R and PF are what pay.

## 4. Controls
1. **Random walks, two kinds:** plain, and with 0.2-0.5 pip quote noise on every series. Same code. Both sides must read
   their own cost within 2 SE, and zero with costs off. If not, the real run is not read.
2. **Coin-flip side** (P118): same entries, side by seeded coin, 500 seeds.
3. **Ordinary-gap placebo:** for each trade, the nearest earlier day at the same clock time with a gap of 0.5-1.0 U, same
   side rule, stop the same number of U away. Shows whether the UNUSUAL gap matters or any gap does the same.
4. **Planted effect:** random walks where 15% of the stretch is given back by 16:00 ET. The study must find it.

## 5. Pass rule (fixed before any result is seen)
Periods: **2010-15, 2016-21, 2022-25**, then **2026** (all complete months available) read last.
A side passes only if ALL hold:
1. Average R after costs above zero by at least 2 SE in each of 2010-15, 2016-21 and 2022-25; above zero in 2026.
   SE = the larger of day-clustered and week-clustered.
2. PF >= 1.3 after costs in each of the three long periods, and above 1.0 in 2026.
3. Beats the coin flip AND the ordinary-gap placebo: better in each long period, and by 2 SE over 2010-25 together.
4. Each cross on its own is above zero after costs over 2010-25. One cross may not carry the other.
5. **Not a few lucky events:**
   - still above zero in each long period after deleting its 3 best trades;
   - still 2 SE above zero over 2010-25 after deleting the known shocks: 15-30 Jan 2015 (Swiss franc), 23 Jun - 8 Jul
     2016 (Brexit), 7 Oct 2016 (pound flash crash), 9-31 Mar 2020, 22 Sep - 14 Oct 2022 (UK gilt crisis);
   - above zero in at least 11 of the 16 years 2010-25.
   - Deleting the WORST trades is reported too, but can never rescue a side that failed.

- **Why 2026 is sign-only:** about 66 trades gives an SE near 0.07R, so 2 SE needs +0.13R after costs. A real effect of the
  size we could trade would clear that only about 3 times in 10. The sign alone is weak proof (noise passes it ~20% of the
  time), so 2026 can veto a pass but cannot make one.
- **2026 stays unread** unless a side has already passed everything on 2010-25.
- **How clean is each period?** 2010-21 has never been used for this question (P78 / P80 used those years for
  time-of-day studies on dollar pairs). 2022-25 and 2026 have been used for many other ideas, and P120 already looked at
  the EURUSD-minus-GBPUSD move there. Treat 2010-21 as the main evidence.

## 6. Cells read and chance passes
- **2 pass cells:** converge and continue, both crosses pooled, same day. They are mirrors, so at most one can pass.
- Chance: 2.3% per period for clearing 2 SE, cubed, times one half for 2026, times 2 sides = about 1 in 100,000 even with no costs.
  **Expected chance passes: zero.** The real dangers are a pricing artifact and a kind cost assumption, not luck.
- Reported, never pass cells: each cross alone, London vs NY, by year, double spread, and entries at 08:30 / 10:00 ET left
  out (news spreads are wider than assumed).

## 7. Sample size: can the data answer it?
**These are planning estimates, not measurements.** Assumed: a trigger on ~14% of cross-days (range 12-16%), outcome spread
~0.52R per trade, and typical daily moves of 29-44 pips (EURGBP) and 38-60 pips (AUDNZD) in the long periods. The build prints the
real trade count, stretch and cost BEFORE any profit figure is computed.

| | 2010-15 | 2016-21 | 2022-25 | 2026 |
|---|---|---|---|---|
| Trades, both crosses | ~410 | ~430 | ~285 | ~66 |
| Average stretch (1R), pips | ~72 | ~63 | ~48 | ~42 |
| Cost, R | 0.03 | 0.04 | 0.05 | 0.055 |
| SE, R | 0.027 | 0.026 | 0.032 | 0.067 |
| Needed after costs for 2 SE, R | 0.054 | 0.053 | 0.065 | 0.13 |
| **Needed before costs: share of the stretch given back (or added)** | **~9%** | **~9%** | **~12%** | ~19% |
| The same in pips | ~6 | ~6 | ~5.5 | ~8 |

**Chance of clearing rule 1 if the effect is real and this big:**

| True effect, share of stretch by 16:00 ET | Chance |
|---|---|
| 5% | ~0% (costs eat it) |
| 10% | ~10% |
| 15% | ~80% |
| 20% | ~95% |

- **Answerable** for an effect of 15% or more, roughly 7-11 pips. **Not answerable** at 10% or less. That is acceptable: after
  costs a 10% effect leaves about 2-5 pips a trade, too thin to survive a wider real spread.
- P120's faint lean was 1-2 pips over 4 hours. Large gaps would have to behave very differently from ordinary ones.

**Cells dropped because the data cannot answer them:**
- **Multi-day (5-day gap, hold up to 5 days).** Only ~5-6 trades per cross per year: about 66 / 66 / 44 / 10 with both crosses.
  SE ~0.06-0.075R, plus ~0.5 pip a night of swap (assumed), so 17-20% of the stretch must come back just to reach 2 SE.
  With a true 15% effect the chance of passing is ~3%; it takes ~25% to reach a coin flip. A lower threshold (1.5) gives
  more trades but smaller stretches, and does not fix it. A run would most likely say "fail" whatever the truth.
- **Each cross as its own pass cell.** Half the trades: with a true 15% effect the chance falls from ~80% to ~35%.

## 8. Honest expectation
- **Odds of a pass: about 10%.** These are among the most closely watched prices anywhere, and a snap-back after a big move is the
  first thing everyone checks.
- **A pass would mean** unusually large gaps really do close (or run on) enough to pay, on 16 years plus 2026. It would NOT mean
  42% wins, a dollar forecast, or readiness for live money. Next step would be checking real spreads, then a separate spec.
- **It would trade about 70 times a year** across both crosses: an add-on, not a full strategy.
- **A fail closes it:** no second threshold, window or exit on the same data. "Real, but smaller than the cost" is also a fail.

## 9. Out of scope
- No change to config.py defaults, no edit to backtest.py, no engine integration without a separate approval.
- No live trading, no paid data. 2026 is the holdout and is not tuned on.
- No other crosses, no dollar direction read, no news filter (our calendar starts in 2022).

## 10. Build plan (for the Builder, after approval)
- `scripts/cross_divergence_study.py` (`--selftest`, `--null`, `--power`, `--counts`), pure price on HistData M1. The loader reads
  both `SYM_YYYY.csv` and `SYM_YYYY_MM.csv`; HistData is fixed EST, the clock is New York time; pandas `"15min"`, never `"T"`.
- **Data:** EURUSD, GBPUSD, AUDUSD, NZDUSD, EURGBP, AUDNZD, 2010-2026. All six are in `scripts/fetch_histdata.py`.

| Series | 2010-21 | 2022-26 |
|---|---|---|
| EURUSD, GBPUSD, NZDUSD | confirmed (P78's 16-year run) | confirmed |
| EURGBP, AUDNZD | **unverified** | confirmed (P126) |
| AUDUSD | **unverified** | fetched by earlier workflows; coverage not checked here |

- **Coverage check first.** A cross-year with under 90% usable weekdays is dropped and listed. If a long period loses more than
  two years of either cross, stop and return to the trader before any result is read.
- **Order:** selftest -> coverage -> counts -> random walks -> planted effect -> 2010-25 -> 2026 only if earned.
- **Selftest must pin:** a junk forming bar changes nothing; today is not in U; entry is the next bar's open; one trade per cross
  per day; converge and continue are exact mirrors before costs; a gap through the stop fills at the worse price; nothing is open after 16:00 ET.
- **Workflow** `.github/workflows/cross-divergence-study.yml` -> `data/cross_divergence_report.md`, `_null.md`, `_power.md`, console
  transcript. Null numbers sit in the same tables as the real ones.

## 11. Open questions for the trader
1. **Drop the multi-day version?** Recommended: yes. Sixteen years still gives too few trades to tell a real effect from luck (section 7).
2. **What spreads does your Exness account show on EURGBP and AUDNZD during London and New York hours?** Recommended: send a
   screenshot before the run. If they are above 1.5 and 2.0 pips, the real ones replace them before any result is seen.
   Without one, the run uses the assumed figures and says so.
3. **Judge the two crosses together, with each also needing to be positive?** Recommended: yes. Apart, neither has enough trades.
