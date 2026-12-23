# ICT Intermarket Algorithm — Project Brief

## What this is

A fully-automated ICT 2022 day-trading algorithm for forex. Trades **EURUSD, GBPUSD, NZDUSD** using
the AMD (Accumulation → Manipulation → Distribution) cycle, gated by a 3-layer intermarket model:

```
DXY (USD direction)
  └─ EURGBP (selects EUR vs GBP family)   → EURUSD or GBPUSD
  └─ AUDNZD (selects NZD vs AUD family)   → NZDUSD (AUDUSD excluded: poor WR)
```

**Live account target:** Exness ZAR-denominated, R1,000 start, manual funding. Leverage 1:2000 (trader, 2026-10-15); gold and indices tradeable at 0.01 lot.
**⚠️ VOID (P115-P119): the result below came from a forming-bar lookahead; on the honest default engine the strategy has no edge.** **Backtest result (4 years, 2022–2025, realistic income mode):** 736 trades, WR 43.9%, PF 4.01,
MaxDD -13.24%, R1,000 start → R132k withdrawn (37 withdrawals) + R8.6k working balance.
(Two entry models: Judas reversal + intermarket breakout continuation — see §5. Includes P9
HTF-FVG 1.25× sizing bump, P16 fractal structural stop, P17 H4/D/W ITH/ITL liquidity-draw
targets, P18 score≥4 confluence sizing (1.25×), P19 H4-CRT Turtle Soup sizing (1.25×),
P20 high-conviction target escalation, P21 pyramid gate fix, P22 pyramid gate relaxation,
P23 milestone trailing stop, P26 v2 session+daily-open dual pattern, P44 golden rule sizing
(1.25×). Scheduled monthly withdrawals keep equity at R6k working capital. See P18 for the
cache-bug post-mortem.)

---

## 🔴 P128 RESULT (RAN 2026-12-23) — EUR/GBP and AUD/NZD divergence is a coin flip minus costs (dollar cancelled)
`scripts/cross_divergence_study.py` (workflow `cross-divergence-study.yml` -> `data/cross_divergence_report.md`, `_null.md`,
`_power.md`, `_trades.csv`). First time each day (03-05, 07-10 ET) the EURUSD-GBPUSD (or AUDUSD-NZDUSD) gap since 00:00 UTC is
>= 2x normal for that clock time, trade EURGBP / AUDNZD; stop = the gap, out 16:00 ET. 2010-25, 1,274 trades, ASSUMED spreads
1.5 / 2.0 pips. CONVERGE WR 45.8% PF 0.83 gross +0.003±0.024R net −0.058R; CONTINUE 43.2% / 0.87 / +0.017±0.024 / −0.043R. Net R
2010-15 | 2016-21 | 2022-25: converge −0.034 / −0.064 / −0.098, continue −0.056 / −0.061 / +0.022. Both fail; neither beats the
coin. 2026 NOT read. AUDIT CLEAN (lookahead, sign, stops, costs, SEs, holdout). Caveats: the spec's "80% power at a 15% effect"
was wrong (real trades vary 0.84R, not 0.52R: rule 1 would pass only ~7% of the time) — but the measured average itself rules out
effects above ~0.05-0.06R, about the size of the cost. AUDNZD converge +0.054±0.022 gross, +0.012±0.022 net: one report-only cut,
do not act. **HistData 2023 files are thin** (~322k rows vs ~372k, no 00:00 UTC price on many days): 2023 was dropped here, and
older studies that used 2023 were never checked for it.
**Meaning:** an unusual gap between sister pairs neither closes nor runs on enough to trade. Closed; no other threshold or exit.

## 🔴 P127 RESULT (RAN 2026-11-07) — clock-time volatility does not pay without direction: 0 of 16 cells
`scripts/clock_vol_study.py` (workflow `clock-vol-study.yml` -> `data/clock_vol_report.md`, `_null.md`, `_power.md`). EU/GU/NZ,
hourly 00-12 ET, range = last 8 M15 bars; A = OCO bracket k x seas20 beyond the range in the busy tercile (stop mid, 2R or
time exit); B = fade the edges in the quiet tercile (target mid / opposite edge); seas20 and seas20/ATR16 variants; 1 pip
spread + 0.5 pip on every stop order. avg R IS | OOS | 2026: best bracket (seas20 k0.25) −0.11 / −0.21 / n<20, ratio
bracket −0.15 / −0.16 / −0.21 (PF ~0.7); fades −0.25..−0.88 (PF 0.35-0.71). Busy-tercile bracket beats other slots by only
+0.05±0.03; bracket ≈ its cost-only random-walk expectation (−0.14 vs −0.16). Selftest/nulls/power OK (planted follow-through
detected, z +3..+6, but even phi 0.4 stays negative after costs). Caveats: seas20 terciles fixed in pips on IS shrink OOS
(volatility fell: n 2825 -> 377 -> 49); Null B shows a quote-bounce lift on fades. Formal auditor not run (null result,
all cells deeply negative). **Meaning:** seas20 predicts SIZE, not follow-through; breakouts and fades at any clock slot
behave like a random walk minus costs. Use the clock pattern only for timing/sizing, not as a profit source.

## 🔴 P126 RESULT (RAN 2026-11-07) — nothing on the chart predicts where the current hour's DXY candle closes
`scripts/dollar_hour_forecast.py` (workflow `dollar-hour-forecast.yml` -> `data/dollar_hour_forecast_report.md`, `_null.md`).
Every 5 min in the killzones, closed M1/M5/M15 bars only, target = sign(DXY close of the current H1 candle minus price now;
coin 50%). Hit % IS | OOS | 2026: dxy_hour 50.0/49.0/50.3, dxy_m5_bos 49.0/48.4/47.8, dxy_m15_bos 50.2/48.7/46.8,
cross_hour 50.5/50.4/50.1, gold_hour 48.6/51.3/49.8, index_hour 49.6/49.2/47.8, vote 49.6/49.8/49.2 — **0 of 7 pass** (bar 55%
same sign beyond 2 day-clustered SE every period). Nulls calibrated (both random walks ~50%; bid-bounce trap fixed: "now" =
next minute's open). Stage 0 (from P125 dumps): the leaky forming-H1 read calls the hour 83-85% right, the honest closed-bar
read 48-51%; straight line ≈ +0.4 WR pts per accuracy pt, so 42% needs roughly what the leak had (~80%; the line is near-circular
since 42% IS the leaky arm). Stage 2 not run. AUDIT CLEAN (2026-11-07): alignment, 'now', lookahead (1e6 future-bar fixture),
Stage 0 = engine read (0/230 mismatches), power (planted effects found 55-81%). Caveats: the leaky read's 84% is mostly
geometry (nulls 84-87%); R4 sums EURGBP and AUDNZD with one sign, which can cancel a per-cross effect (not acted on).
**Meaning:** the original 42% needed near-perfect knowledge of the dollar's next 30-60 min; no honest read gets above a coin.

## 🔍 P125 PHASE A RESULT (RAN 2026-11-07) — the DOLLAR's H1 read alone carried the 42%
`data/p125_phaseA_report.md`. Leaky engine in measurement mode, one symbol group's H1 on completed candles at a time
(`DROP_SYMS`). n / WR / PF / first-leg avg R, 2022-23 | 2024-25: reference 472/42.2%/1.97/+0.66 | 478/44.1%/4.83/+0.90;
pairs honest 455/41.1%/2.12 | 466/41.2%/3.53; EURGBP/AUDNZD honest 465/39.1%/1.84 | 463/42.5%/4.05; **DXY honest
298/28.5%/1.17/+0.15 | 308/29.9%/1.46/+0.25**; all H1 honest 296/26.4%/1.18 | 304/28.9%/1.34. Leaky R1k regression
exact (424 / 42.2% / 3.13). The edge = knowing where the CURRENT hour's DXY candle closes; the pair and cross H1
reads and the rest of the stack add almost nothing. MM trades 27-38% WR in every arm. P120 already showed no honest
DXY read predicts the next 1-4h, so recovering 42% needs a new honest forecast of the hour's dollar move.

## 🤖 AI RESEARCH TEAM (set up 2026-11-07) — how every new idea is now handled
Five subagents in `.claude/agents/`: **researcher** (added 2026-11-21: finds NEW untested edge sources —
papers, practitioners, non-price data — checks them against CLAUDE.md, returns a ranked list, rows in
`research/ideas.md` as "proposed") -> **spec-writer** (idea -> falsifiable spec, pass rule fixed first,
`research/specs/P<n>_*.md`, from `research/SPEC_TEMPLATE.md`) -> **trader approves** -> **builder**
(study / default-OFF flag + workflow, random-walk null first) -> **auditor** (assumes a bug: lookahead,
circularity, baseline, geometry, multiple comparisons, costs, plumbing, defaults) -> **reporter**
(plain verdict, CLAUDE.md entry, `research/ideas.md` row). The trader is the gate before build and
after the verdict; nothing changes defaults, trades live or spends money without approval.
**Project 1 = P125** (`research/specs/P125_honest_rebuild.md`): honest rebuild of the original base + MM
strategy toward >= 42% WR with profit, vs the coin-flip control. Status: APPROVED 2026-11-07 (WR >= 42% AND
PF >= 1.3 after costs in IS/OOS/2026 + beats coin; FX base + MM only; 2026 used once at the end). Phase A
RUNNING: `DROP_SYMS` (default "" = byte-identical) makes H1 completed-bars per symbol group; arms mleaky /
md60 / mdxyH1 / mcrossH1 / mpairH1 × is/oos (measurement mode, all other TFs leaky) + leaky IS regression
-> `data/mm_golden_*_p125_*`.

## 🎯 NEXT SESSION START HERE — 🔴 P128: sister-pair divergence (EURGBP / AUDNZD, dollar cancelled) = coin flip minus costs, 2010-25. 🔴 P127: clock-time volatility bracket/fade loses in every cell (0 of 16, PF 0.35-0.80). 🔴 P126: no honest read predicts the current hour's DXY close (0 of 7, all 47-51%); 42% would need ~80% accuracy. P125 recovery path closed unless a new direction source appears; trader to decide next. 🔴 P125 Phase A: the DXY H1 read alone carried the 42% (honest DXY -> 28-30% WR); Phase B choice pending with trader. 🔴 P124: ICT session position (open side, Judas/PO3, Asia sweep, PDH/PDL sweep, discount, vote) does NOT predict whether the day or hour closes above the price now — 0 of 12 cells pass (Polymarket idea closed). 🔴 P123: Kronos's expansion read is mostly a longer volatility window — after 64h ATR + daily range + same-clock seasonal it reads +0.04/+0.05 (≈ the pure-noise placebo +0.03), OOS R² gain +0.004, its own-opinion tercile flips sign. Engine expansion filter NOT built. Kronos line CLOSED (P121 direction, P122 Q2, P123 expansion). 🟡 P122 (superseded): resid corr +0.14 after ATR16+hour only. 🔴 P121 engine: Kronos filter/side LOWERS the honest WR (agree trades worse); P121 direction study: coin flip (clean +0.1 / −1.5pp). 🔴 P120: no DXY read (10 tried, completed bars) beats a coin on the pairs; the gate's edge was the lookahead. 🔒 P119: HONEST ENGINE IS NOW THE DEFAULT (old 876/R176k numbers = lookahead). 🚨 P118: on the leak-free engine a COIN FLIP does as well as the strategy's direction (no bug — no edge). P115c: clean PF 0.2-0.73. Next: redesign on completed bars, every idea vs the coin-flip control. Do NOT trade live. with honest (partial) HTF bars the strategy LOSES (PF 0.45-0.81). Verify `_partial_bar`, locate which HTF reads carry the leak, rebuild on completed bars. Do NOT fund live. P116 Nill CLOSED (no edge).
Trader decisions still open: stop20h default? FX+indices NY vs all three? Live account: R3,000
start considered. `DS_ENABLED=0` stays (P112/P112b/P112c below).

## 🔴 P124 RESULT (RAN 2026-10-21) — ICT session position does not predict the close (Polymarket idea)
Trader: predict whether price closes up or down from where it sits in the session (ICT), for Polymarket-style
up/down contracts (no leverage, pay $1/0, break-even = hit rate > price paid + fees). `scripts/close_direction_study.py`
(workflow `close-direction-study.yml` -> `data/close_direction_report.md`, `_null.md`). EU/GU/NZ 2022-Oct 2026,
every 15 min 03:00-11:45 ET, completed M1 bars, 125,537 decisions / 1,226 days. Rules: open_side (vs midnight NY
open), judas (PO3: >= 5 pips through the open then back across), asia_sweep, pd_sweep, discount (bottom/top 30% of
today's range), vote. Targets: day (17:00 ET) / hour close vs the price NOW (gated; random walk = 50%) and vs the
window OPEN (how contracts settle; ungated — on random walks 'already above the open' alone scores 70-76% and
open_side/judas/sweeps 56-73%, and a live contract price already contains that). Null: 0 of 12 vs-now cells pass.
- **Real: 0 of 12 pass.** day_vs_now hit% IS | OOS | 2026: open_side 49.4 / 49.4 / 52.0, judas 49.9 / 48.1 / 51.3,
  asia 50.1 / 49.8 / 49.7, pd 47.9 / 49.9 / 53.6, discount 51.4 / 51.3 / 48.2, vote 50.8 / 49.1 / 50.4 — all within
  ~1.5 SE of a coin. London vs NY: nothing.
- hour_vs_now: everything ~48-51% except discount 50.7 / 52.9 / 51.9 (+0.7±0.6 / +2.9±0.5 / +1.9±0.8) — same sign
  but IS fails 2 SE, and it is worth +0.2-0.3 pip (bid-quote minute bounce near the range low, not a tradeable
  move; a 1-pip spread erases it; Polymarket lists no FX hourly contracts).
- vs_open: real B0 70.5-72.6% (day) / 75.7-76.1% (hour) = the null's 70-73 / 75 — pure geometry. Rules that
  DISAGREE with B0 are right only 20-43% of the time.
**Meaning:** where price sits in the session (open, Judas, Asia/PD sweep, discount) carries no information about
the close beyond what a random walk gives. Polymarket on this logic = coin flip minus fees. Closed.

## 🔴 P123 RESULT (RAN 2026-10-21) — Kronos's expansion read does not survive longer volatility baselines
`scripts/kronos_expansion_check.py` (workflow `kronos-expansion-check.yml` -> `data/kronos_expansion_report.md`,
`_null.md`). Re-scores the same 3,823 P122 check events (no Kronos re-run) against baselines from completed M15
bars <= the decision bar: atr16, atr256 (= Kronos's 64h window), rv256, adr20, prior-day range, seas20 (mean
realised 4h range from the same clock time over the prior 28 days), range width, + hour and pair dummies.
- Alone, rank corr with the realised 4h range: Kronos +0.51 / +0.50; seas20 +0.61 / +0.51 (best single
  predictor), atr16 +0.52, atr256 +0.49 / +0.46, adr20 +0.49 / +0.41.
- Kronos on the residual (2024-07..2025 | 2026): atr16+hour+pair +0.091 / +0.096; + atr256 +0.050 / +0.063;
  **everything +0.037±0.027 / +0.050±0.032** — the pure-noise placebo reads +0.033 / +0.031 on the same rows.
- Out-of-sample R² gain from adding log Kronos to the full baseline: +0.004 / +0.003 (0.33 -> 0.33).
- Filter test (Kronos's own opinion = log k_range residualised on the baseline, terciles fixed on period 1):
  leave-the-range rate top minus bottom third −3.3±2.8pp / +2.2±4.0pp — flips sign; realised range 27.7 vs
  26.1 / 25.8 vs 23.4 pips.
- Null (random walk, fake Kronos = log atr256 + noise): every column (c) cell within ~1 SE of 0 — calibrated.
**Meaning:** ~2/3 of P122's +0.14 was the longer window it reads; what is left is noise-sized. The engine
expansion filter (`KRONOS_EXP_MODE`) is NOT built. Same-clock-time seasonality (seas20) is the strongest
expansion predictor here — free, no model — if a volatility/timing filter is ever tested, start from it.

## 🔴 P114 / P114b RESULT (RAN 2026-10-19) — no timeframe ladder has an entry edge; alignment adds nothing
`data/tf_combo_report.md` (5 familiar combos, UTC candles) + `data/tf_combo2_report.md` (10 combos incl.
H2/H3/H6/H8/H12/M10/M30, killzone-anchored NY-clock candles: H2/H4 open 03:00 + 07:00 ET, H3 04/07/10,
H6 01-07 / 07-13, H8 23-07 / 07-15 / 15-23, H12 07-19). EURUSD/GBPUSD/NZDUSD Jan 2022 - Oct 2026,
~10.9k setups. WITH-bias avg R per trade net of 1 pip (IS / OOS / 2026): every combo negative except
C2 OOS +0.03, C6 OOS +0.01, C10 2026 +0.20 — none in two periods. ~41-49% reach 1R, ~23-35% reach 2R,
the same as any candle (P112c). Median M1 stop 6.5-8.4 pips, 19-33% stopped inside 15 min; the 1-pip
cost alone is ~0.13R. Fixed 2R target: no combo PF > 1 in two periods. WITH-minus-AGAINST gap: 30
cells, 2 beyond 2 SE (C2 OOS +0.30 ± 0.13, C10 2026 +0.56 ± 0.18), neither repeats — chance expects
~1.5. Discount/premium vs the bias candle's open and London vs NY flip sign. **No winning combo to
carry into the engine.** The algo's edge (PF ~3.6 on the same pairs) is in what this recipe leaves out:
the DXY x EURGBP gate, consolidation + Judas sweep, and the managed exits. Closed; P113 (alignment
INSIDE the algo's own trades) is the remaining test.

## 🧪 P114 — which timeframe COMBO (W1 -> M1) gives the best intraday entries? (BUILT 2026-10-19, RUNNING)
Trader: put time + candlestick theory into it, loop 5 combos from W1 to M1, find the best for entries
and risk management; THEN run the full strategy with the winner. M1 is always the execution layer.
`scripts/tf_combo_study.py` (workflow `tf-combo-study.yml` -> `data/tf_combo_report.md`, `_null.md`),
pure price, EURUSD/GBPUSD/NZDUSD 2022-2026 (loader reads `SYM_YYYY.csv` AND `SYM_YYYY_MM.csv` — the
P112c loader missed the 2026 monthly files). Combos (bias > draw > setup > M1): C1 W>D>H1, C2 D>H4>M15,
C3 D>H1>M5, C4 H4>H1>M15, C5 H1>M15>M5. Recipe, completed bars only: bias = last completed bias candle
vs the one before (HH+HL / LH+LL / outside = body / inside = none); setup = FIRST touch of an unfilled
setup-TF FVG inside a killzone (London 03-05, NY 07-10 ET); exec = first M1 close through the last M1
swing formed after the touch (<= 60 bars, before the killzone ends; invalid on a close through the
gap's far side), stop = pullback extreme ∓ 1 pip, entry + 1 pip cost; draw = nearest unfilled draw-TF
gap ahead (>= 1R) = target; exit by 16:00 ET. Control = AGAINST (same machinery, setup against the bias).
Also a fixed-2R target on the same entries, discount/premium vs the forming bias candle's open, and
London vs NY. Null (random walk, 3 seeds × 4 yr): every WITH-AGAINST gap within ~1.5 SE, mixed signs;
avg R ≈ −0.3 on noise because a 1-pip cost on ~4-pip M1 stops is 0.25R. **Next:** put the winning
draw->setup pairing into the engine via `TFA_ALIGN` (P113 now covers MM trades too: setup TF = the rung
zone TF `_pd_tf`, M1 = execution) and run the full strategy arms.

## 🧩 P122 — Kronos on the CONSOLIDATION -> BREAKOUT cycle (BUILT 2026-10-20, RUNNING)
Trader: can Kronos identify consolidations / time the breakout (the AMD cycle)? `scripts/kronos_consol_study.py`
(workflow `kronos-consol-study.yml`: 12 jobs pair x half-year from 2024-07 = CLEAN window only, Kronos-mini
+ Tokenizer-2k, 256 completed M15 bars, 12 sampled paths, 16-bar = 4h horizon -> `data/kronos_consol/`,
report -> `data/kronos_consol_report.md`). `kronos_bridge.paths()` returns the INDIVIDUAL sampled futures
(calls `auto_regressive_inference` with the module's numpy swapped for a shim that skips the path average).
- Q1 expansion timing: at 03/04/07/08/09 ET with a live unbroken range (engine `_find_best_range`, 8-96
  bars, <= 35 pips, 2 touches), Kronos's median path range vs the realised 4h range; baselines ATR (last 16
  bars) and HOUR; key number = Kronos's rank corr with the residual after log ATR + hour. Day-block bootstrap.
- Q2 Judas vs breakout: first killzone M15 bar through one range edge (16-bar cooldown); outcome = close
  half a range back inside (fakeout) vs half a range beyond (breakout), first; Kronos p_fake = share of
  paths resolving fakeout. Baselines BASE / RULE (break bar closed back inside) / **NEAR (geometry — which
  level the close is nearer; what a random walk gives)**. Trade sim fade vs follow, 2R, 1 pip.
- ⚠️ v1 outcome was 'any close back inside' vs 'a full range beyond' — a random walk read 93% fakeouts;
  fixed to equidistant levels + NEAR baseline. Stand-in random-path model on random walks: KRONOS - NEAR
  −1.8 ± 7.8 (correct null).

**P122 RESULT (RAN 2026-10-20, 6,050 events, clean 2024-07..2026-10) — 🟡 Kronos SEES EXPANSION, 🔴 cannot call Judas vs breakout.**
- Q1 expansion (3,823 checks with a live unbroken range): rank corr with the realised 4h range Kronos +0.51 vs
  ATR +0.52 vs HOUR +0.27 — alone it is no better than recent bar size. But **what is LEFT after ATR + hour
  correlates +0.145 ± 0.027 (2024-07..2025) and +0.136 ± 0.033 (2026) with Kronos** — ~5 SE, same size both
  periods: the first honest, repeatable positive in the rework. Price leaves the range within 4h 83-84% of
  the time in Kronos's top third vs 61-64% in its bottom third. ⚠️ Untested confound: Kronos sees 256 bars
  (64h) while the ATR baseline is 16 bars (4h) — a longer-window ATR / daily-range baseline must be added
  before calling it Kronos-specific.
- Q2 Judas vs breakout (1,627 resolved breaks, fakeout share 47-49%): RULE 63.3 / 62.2%, NEAR (geometry)
  identical, KRONOS 59.1 / 59.1% — Kronos is WORSE than plain geometry (−4.2 ± 1.8, −3.1 ± 2.5). Its p_fake
  does order outcomes (fakeout 31-38% low tercile -> 56-58% high) but less well than where the close sits.
- Trade sim (2R, 1 pip): every chooser loses; always FADE −0.25 / −0.23R beats always FOLLOW −0.30 / −0.30R in
  both periods; Kronos picks −0.25 / −0.23 ≈ fade; coin −0.28. No positive cell.
**Next:** (1) add a 64h/daily ATR baseline to Q1; (2) if Kronos still adds, use it as an expansion FILTER in the
engine (trade only when Kronos's predicted 4h range is in the top third) vs the coin-flip control, 2025/2026.

**P121 DIRECTION STUDY RESULT (RAN 2026-10-20, 13,878 forecasts) — 🔴 Kronos calls direction like a coin.**
Race lift pp ± day-clustered SE / fwd 4h pips (all pairs): contaminated 2022-01..2024-06 +0.9±0.7 / +0.1;
**CLEAN 2024-07..2025-12 +0.1±1.2 / +0.5±0.8; CLEAN 2026 −1.5±1.3 / −0.6±0.6.** Confident third: +2.9±2.2 /
+2.4±1.8 then −0.9±2.5 / −0.6±1.5 — flips. No pair beyond 2 SE. By year +1.0 / +0.5 / +0.3 / +0.6 / −1.5.
(2025 job hit its time budget at ~193 days per pair.) Kronos has no direction edge on these pairs at 1-4h.

**P121 ENGINE RESULT (all 28 runs, 2026-10-20; OOS mk2 92/20.7%/0.59) — 🔴 Kronos does not lift the honest win rate.**
n / WR / PF (IS | OOS | 2025 | 2026), measurement mode: honest no-Kronos `mhdef` 316/21.2%/0.69 | 338/23.4%/0.73
| 148/23.0%/0.72 | 103/18.4%/0.81 (`mk1` record-only = identical, as it must be). `mk2` skip-disagree: 75/16.0%/
0.48 | (pending) | 38/18.4%/0.26 | 22/9.1%/0.30. `mk3` follow Kronos's side: 318/21.1%/0.67 | 326/18.1%/0.60 |
147/14.3%/0.36 | 103/19.4%/0.75. R1k accounts k2/k3 all halve to ~R490-695. Leaky reference 43-44% / PF 3.1-3.9.
Inside `mk1`, trades Kronos AGREES with are WORSE every period (avg R −0.39 / −0.30 / −0.50 / −0.74) than
those it disagrees with (−0.08 / −0.13 / −0.04 / −0.07). Why: Kronos-small is strongly mean-reverting vs the
strategy's entries AND carries an upward bias (forecast up on 211 of 308 IS trades, mean +3..+6 pips) —
short entries get "up" forecasts 159 vs 18; agreement is rare (22-27%) and lands on the worse trades.
Following Kronos (mk3) is worse than the strategy. Not a lever.

## 🤖 P121 — KRONOS (K-line foundation model) as the direction source (BUILT 2026-10-20, RUNNING)
Trader: test Kronos (github.com/shiyu-coder/Kronos, MIT; Kronos-small 24.7M params, HF
`NeoQuasar/Kronos-small` + `Kronos-Tokenizer-base`, context 512) against the original 43% strategy and use
it to lift the honest engine's ~20% WR. ⚠️ Pretraining corpus (12B candles, 45 exchanges, incl. FX)
reportedly ends **June 2024** (third-party paper; arxiv/HF unreachable from the sandbox) -> anything
before 2024-07 may be memorised; **only 2024-07+ (y25 arm, 2026) is a clean test.** The original 43% is
the leaky engine — compared for reference only (`leaky` arm).
- `kronos_bridge.py`: lazy load (repo cloned to KRONOS_REPO=/tmp/kronos, CPU), `forecast(frames, pred_len,
  samples)` -> predicted close minus last close; `scripts/setup_kronos.sh` installs CPU torch + deps and
  runs a smoke forecast (HF is proxy-blocked in this container — runs only on GitHub's runner).
- Study `scripts/kronos_study.py` (workflow `kronos-study.yml`, one job per year -> `data/kronos_fc/`,
  report -> `data/kronos_report.md`): P120 harness (race / 1h / 4h, day-clustered SE) at 03/04/07/08/09 ET,
  400 completed H1 bars -> 4h forecast; rows split contaminated / CLEAN 2024-07..2025 / CLEAN 2026, plus a
  confident-third cut. Stand-in model on random walks reads coin.
- Engine: `_after_open` hook (both base + MM opens, BEFORE day/week counters): `_coin_flip`, then
  `KRONOS_MODE` 1 record / 2 withdraw trades Kronos disagrees with / 3 mirror to Kronos's side
  (`_mirror_side`, shared with P118). `_kronos_dir` = completed `KRONOS_TF` (60T) bars only, cached per bar.
  Columns `kronos_dir/_pips/_agree/_flipped` (both close whitelists); counters `kronos_*`. Fixture-checked
  all three modes with a stub model; live stub clean.
- Arms `mhdef`, `leaky`, `mk1/mk2/mk3` (measurement mode), `k2/k3` (R1k account) × is / oos / **y25** / y26
  -> `data/mm_golden_*_p121_*`. Read y25 + y26 first; kept-vs-disagree inside `mk1` is the direct test.

## 🔴 P120 RESULT (RAN 2026-10-20) — rework step 1: NO dollar read predicts the pairs on completed bars
`scripts/dollar_read_study.py` (workflow `dollar-read-study.yml` -> `data/dollar_read_report.md`, `_null.md`).
Every 15 min in the killzones, 10 DXY readers on COMPLETED bars (engine `htf_bias` on H1/H4/D, a 24-bar
latch of it, 6h momentum, EMA50, prior daily candle, d2s), scored on EU/GU/NZ: +10/-10 race (coin 50%),
1h / 4h forward pips (coin 0). **Day-clustered SE** — the naive SE let the random-walk null read +5..+14pp.
Gate: same sign beyond 2 SE in IS, OOS AND 2026. Pooled lift (race pp ± SE) IS | OOS | 2026:
- bos_h1 (the engine's gate) −4.0±1.6 | +1.8±2.2 | −2.2±3.9 — if anything backwards in 2022-23.
- latch_h1 +0.1 | +0.5 | −1.3; bos_h4 −1.5 | −0.8 | −0.2; bos_d +0.3 | +1.3 | −1.6; mom_h1 −0.3 | 0.0 | +1.6;
  ema_h1 −0.7 | 0.0 | +0.5; prev_d +0.1 | −0.4 | −0.5; d2s +0.4 | +1.0 | −1.2 — all within ~1 SE of a coin.
- No reader x pair x measure cell is beyond even 1.5 SE with one sign in all three periods.
- Pair selection (DXY x EURGBP quadrant, chosen minus other pair, 4h pips): nothing passes; latch_h4 picks
  the WORSE pair in all three (−1.6±1.0 | −0.8±0.6 | −2.1±0.8), one cell of ~24 read — not acted on.
**Meaning:** the dollar's own recent structure carries no information about the next 1-4h of the pairs.
The intermarket gate was only ever "predictive" through the forming-bar lookahead. Exits/entries cannot
create an edge with no direction edge underneath — the rework needs a NEW direction source, tested in
this same harness against the coin.

## 🔒 P119 — THE HONEST ENGINE IS THE DEFAULT (trader, 2026-10-20)
`config.py` defaults now: `HONEST_HTF=1`, `HONEST_TFS=15T,240T,D` (forming bar truncated to open..now),
`DROP_TFS=60T` (H1 on completed bars), `SAMEBAR_EXIT=1`, `STOP_SLIP_PIPS=0.5`. **Every number above P115
that quotes 876 / R176k / PF 3.6 (and 736 / R132k) was produced by the forming-bar lookahead — read it as
history, not as evidence.** Old engine on demand: `HONEST_HTF=0 DROP_TFS= SAMEBAR_EXIT=0 STOP_SLIP_PIPS=0`
(regression arm `leaky` must still give 876 / R176,034). Live MT5 unaffected (`LiveTrader.bars_up_to`
is its own; live already reads completed bars, which is STRICTER than this default for M15/H4/D).
Trader: the whole strategy will be reworked on this engine; every idea must beat the P118 coin-flip
control (`COIN_FLIP=1`, kept-vs-flipped within the run) in IS, OOS and 2026. New anchors: workflow
arms `hdef` (default) / `mhdef` (measurement mode) × is/oos/full/y26 -> `data/mm_golden_*_p119_*`.
**P119 ANCHORS (RAN 2026-10-20)** — n / WR / PF / end equity / DD (IS | OOS | full | 2026):
- `hdef` (default, R1k): 59 / 13.6% / 0.38 / R498 / −48.1 | 176 / 22.7% / 0.74 / R488 / −51.1 | = IS (halts
  at the R500 floor in 2022) | 103 / 18.4% / 0.78 / R595 / −56.0.
- `mhdef` (measurement, R100k, breakers off): 316 / 21.2% / 0.69 | 338 / 23.4% / 0.73 | 660 / 22.1% / 0.69,
  R100k -> R3.9k, DD −96 | 103 / 18.4% / 0.81. ~3 trades/week; breakout 344, MM 190, judas 117 (full);
  reach 1R 45.5%, median stop 10 pips. THIS is the honest starting point for the rework.
- `leaky` regression: 876 / 43.3% / 3.64 / R176,034 withdrawn exactly — the default flip changed nothing else.

## 🎲 P118 RESULT (RAN 2026-10-20) — coin flip = your direction on the leak-free engine; no bug, no edge
`COIN_FLIP=1` (`_coin_flip`, after both base and MM opens): same entry moment, stop and target distance,
side picked by a seeded coin, spread paid on the flipped side; `coin_flipped` column. Measurement mode =
breakers/floor/withdrawals off, R100k start (`MAX_DRAWDOWN_HALT_PCT`, `MAX_DAILY_LOSS_PCT`,
`MAX_CONSECUTIVE_LOSSES` now env-overridable). Workflow modes `mclean`, `mcf<seed>`, `cfclean1`, `cfp93`
-> `data/mm_golden_*_p118_*`. First leg, avg R ± SE (IS | OOS | 2026):
- `mclean` (real direction, no breakers): n 309 / 337 / 101, WR 18.8 / 21.7 / 16.8%, avgR −0.21 / −0.22 / −0.19,
  PF 0.61 / 0.65 / 0.73; reach 1R 45 / 48 / 39%, 2R 21 / 26 / 17% = what random entries do after costs.
- `mcf1` same run, KEPT side vs FLIPPED side: IS −0.34±0.11 vs −0.22±0.11 | OOS −0.15±0.11 vs −0.07±0.13 |
  2026 −0.35±0.19 vs −0.23±0.22. Flipped is never worse, every gap < 1 SE: **the side-picking adds nothing.**
- Sanity `cfp93` (leaky default, flipped): kept PF 2.31 / 2.60 / 2.60 (reach 1R 72-84%), flipped PF 0.06 /
  0.17 / 0.05 (reach 1R 13-16%, far BELOW random) — the leaky read predicts the next hour almost perfectly.
**Verdict:** the honest engine is a random-direction entry with a 10-pip stop, BE at +10, lock at +20; it
loses ~0.2R/trade = costs (~0.13R) + management. The 10-20% WR is that management on no-edge entries, not
a backwards read. `_partial_bar` re-checked: correct (only flaw: missing M5 data keeps the full forming bar,
which leaks in OUR favour). ⚠️ v1 used crc32 for the coin — linear, so seeds 1/2/3 gave the identical coin;
fixed to sha256, `mcf2`/`mcf3` re-run: KEPT minus FLIPPED avg R, seed 2 / 3: IS +0.14 / +0.03, OOS −0.07 / +0.02, 2026 −0.18 / +0.09 — mean over 3 seeds ≈ 0 in every period. Confirmed: no direction edge. Next: rebuild the dollar/cross gate on completed bars and test new
entry ideas against this coin-flip control.

## 🚨 P115c RESULT (all 12 runs, 2026-10-19) — LEAK-FREE, THE STRATEGY HAS NO EDGE
n / WR / PF / P&L from R1k / headline DD (IS | OOS | full | 2026):
- `d60` (H1 reads on COMPLETED bars, other TFs still leaky): 295/26.1%/0.99/−R36/−33.9 | 304/28.9%/1.27/+R1.0k/
  −26.7 | 612/28.3%/1.18/+R1.6k/−33.9 | 95/21.1%/0.76/−R229/−25.0 — about break-even over 4 years.
- **`clean` (no lookahead anywhere: H1 completed + honest 15T/240T/D): 52/9.6%/0.20/−R537/−51.8 |
  135/20.0%/0.63/−R510/−49.1 | halts | 101/16.8%/0.73/−R435/−57.1.**
- `clean15` (H1+M15 completed, honest 240T/D): 53/11.3%/0.29 | 137/17.5%/0.62 | halts | 110/19.1%/0.61.
**Verdict:** without future data the current design loses money; with only the H1 fixed it is break-
even. ⚠️ `clean` WR 10-20% is WORSE than random entries at these R multiples (~25%), so before
concluding, (1) run a RANDOM-DIRECTION control through the clean engine (same entries, coin-flip side)
— if random beats it, some honest read is systematically picking the wrong side (e.g. the partial M15
"closed back inside" firing mid-move) or there is still a mechanical bug; (2) compare the clean engine
bar-by-bar with the live MT5 path (`live/run_live.py` uses completed bars via get_bars). Live trading
on the current design is NOT supported by any honest number.

## 🚨 P115b RESULT (all 20 runs, 2026-10-19) — the H1 forming bar is THE leak
n / WR / PF / P&L / DD (IS | OOS | full | 2026), honest forming bar on ONE timeframe only:
- **hon60 (H1): 113/16.8%/0.62/−R514/−51 | 263/23.6%/0.81 | halts | 144/19.4%/0.69 — collapse.**
- hon15 (M15): 397/35.8%/1.58/+R14.3k/−37.5 | 409/35.7%/2.15/+R34.3k | 798/36.2%/2.09/+R71.4k | 147/25.2%/1.22.
- hon240 (H4): 404/39.4%/2.08/+R32.4k/−20.1 | 411/39.4%/2.43 | 812/39.5%/2.38/+R98.0k | 135/39.3%/2.37/+R7.2k.
- honD (D): 417/42.2%/3.32 | 438/44.3%/3.91 | 866/43.3%/3.65/+R177.9k | 144/34.7%/1.73 — no leak.
- honHTF (H1+H4+D): same collapse as hon60.
The H1 read (DXY / EURGBP / AUDNZD `htf_bias` on the forming H1 close + H1 FVG entries) carries the
leak; M15 and H4 shave PF ~3.6 -> ~2.1-2.4 but stay profitable; D is clean.
**P115c (BUILT, RUNNING):** `DROP_TFS` (config) = completed bars only on listed TFs. Arms `d60` (H1 on
completed bars, rest as before), `clean` (H1 completed + honest 15T/240T/D = no lookahead anywhere),
`clean15` (H1+M15 completed, honest 240T/D) × is/oos/full/y26 -> `data/mm_golden_*_p115c_*`. `clean` is
the first fully honest version of the strategy.

## 🎯 P115b FIRST READ — THE CORE INTERMARKET GATE READS THE FUTURE (found 2026-10-19)
`hon60` (honest H1 only) IS: 113 tr / 16.8% / PF 0.62 / account halved — the H1 bar alone collapses it.
Mechanism, confirmed in code: `ict.bias.htf_bias` returns BOS from `candles[-1].Close`; the DXY H1 gate
(`_dxy_bias("60T", t)` -> HistdataBacktester -> `bars_up_to("UDXUSD","60T",t)`) and the EURGBP /
AUDNZD H1 gates (`_sym_bias(...,"60T",t)`) pass the FORMING H1 bar, whose Close in the backtest is the
price up to ~55 minutes LATER. So the dollar direction every trade is gated on = "will DXY close this
hour beyond its swing" — known only in the future. Also H1 FVG entries (`bars1h`, lines ~2846/4011/
7221/7860) and the MM IFVG 60T rung. Every result since P1 sits on this.

## 🔧 P115b — WHICH timeframe carries the leak (BUILT 2026-10-19, RUNNING; trader: fix the leak first)
`HONEST_TFS` (config) limits HONEST_HTF to listed TFs. Arms (suffix `_p115b`): `hon15` (M15 only),
`hon60`, `hon240`, `honD`, `honHTF` (60T+240T+D, i.e. everything except M15) × is/oos/full/y26.
Prime suspect: M15 — `detect_amd_setup` judges the Judas sweep "closed back inside" on the FORMING
M15 bar whose close is up to 10 min in the future of the M5 entry. If hon15 alone collapses and
honHTF holds, the fix is local to the M15 AMD read; if honD/hon240 collapse, it is the draw gate.
Then: rebuild the leaking read on completed / truncated bars and make HONEST_HTF the default.

## 📋 P117 — order flow on the algo's own trades (trader chose FREE tick data, 2026-10-19; DATA RUNNING)
Pipeline built: `scripts/fetch_histdata.py --tick` (HistData tick-data-quotes, monthly
`HISTDATA_COM_ASCII_<PAIR>_T<YYYYMM>.zip`), `p39_volume_analysis.aggregate_month(zip, out.csv.gz,
bin_secs=60)` -> per-minute ticks / buy (bid up-tick) / sell / neutral. Workflow `tick-agg.yml`
(pair x year matrix, month by month, zip deleted) -> `data/tick_agg/<PAIR>_<YYYYMM>_m1.csv.gz`.
Analysis script NOT written yet (needs the honest engine's trade dumps). Trader (2026-10-19): Nill uses a VOLUME profile in places — once tick bins land, (a) re-run P116
with a weekly TICK-VOLUME profile (each minute's ticks spread over its high-low) instead of the TPO
time profile, (b) add VAH/VAL/POC from that profile to the P117 order-flow features.
Test Nill's missing piece (footprint / order flow at the level) ON THE ALGO, not on the price skeleton.
**Data reality:** HistData FX/CFD has NO exchange volume. Its free TICK product (bid/ask quotes, monthly
zips, `timeframe=T`, ~50-100 MB/month/pair) gives tick COUNT + up/down-tick direction only — the
P39 pipeline (`scripts/p39_volume_analysis.py aggregate`) already turns ticks into M5 tick-count +
Lee-Ready delta, and P39 found it RED on the algo's sweeps (no low-volume bucket, delta flips IS/OOS).
Real footprint (bid/ask volume per price) needs CME futures data (6E / 6B / GC / ES / NQ) from a paid
vendor (e.g. Databento) — trader's call on cost.
**Build:** (1) extend `scripts/fetch_histdata.py` with `--tick` (form timeframe=T, monthly), stream
each month -> per-M1 features (tick count, up/down ticks, delta, footprint by price bucket) -> delete
the zip (runner disk ~14 GB; matrix by year, 6h job cap). (2) features AT each algo entry: delta in
the trade direction over the sweep/retrace, absorption (high ticks, small range at the zone), delta
divergence at the sweep extreme, cumulative-delta vs price SMT. (3) Score the algo's trades by them
(record-only), IS/OOS/2026, vs control; **only on the HONEST engine (`HONEST_HTF=1`)** — on the leaky
p93 engine any result is meaningless. Prerequisite: fix / locate the P115 leak first.

## 🔴 P116 RESULT (RAN 2026-10-19) — mechanical Nill P/b has no edge; the weekly value area adds nothing
`data/nill_report.md`, EU/GU/NZ/gold/SPX/NSX 2022-Oct 2026, ~5,900 setups. n / WR / avg R (spread
incl.) / PF, AT VA vs ELSE (IS | OOS | 2026): fade-all 618/17%/−0.29 vs 2053/15%/−0.36 | 676/16%/−0.37 vs
2160/15%/−0.38 | 276/15%/−0.38 vs 849/15%/−0.40 — gaps +0.07 / +0.01 / +0.01R, inside the null's
+0.00..+0.12 noise. Breakout-pullback 31-34% WR, avg −0.08..−0.15R, AT VA −0.04 / −0.04 / +0.02 vs ELSE.
Every cell negative; no instrument positive in any period. Caveat: no order flow / footprint (his
entry tool) and third-party rules — this tests the price-only skeleton, which has no edge. Closed.

## 🧪 P116 — Patrick Nill "P/b" impulse->range at the WEEKLY VALUE AREA (BUILT 2026-10-19, RUNNING)
Trader asked to investigate Patrick Nill (Robbins World Cup forex: 2025 202.1% 2nd, 2026 YTD 305.1% 1st
per search; NOT the 672%/115% 2008-09 figures — those are Andrea Unger's). Method (third-party
summaries of his videos/course "World Class Edge"; pages unreachable from the sandbox): big IMPULSE
then a RANGE ("P" up / "b" down), traded either (a) ping-pong off the range edges back toward the
impulse origin (counter-trend; "counter-trader") or (b) breakout + pullback continuation; strongest
when the range sits at the WEEKLY Market Profile value area high/low; entry refined on 15m +
footprint order flow (we have NO order flow — HistData has no real volume); stop beyond the zone
fixed before entry; target near the impulse origin; hold 4h-3 days; risk 0.2-1% (2-3% in contests);
expects 50-60% WR, 10-20 loss streaks, stops to review after ~15 losses; no >10-20% DD systems.
Our algo has only a daily percentile VAH/VAL proxy (`_market_profile`), no weekly TPO value area.
**Study** `scripts/nill_study.py` (workflow `nill-study.yml` -> `data/nill_report.md`, `_null.md`):
prior-week TPO value area (time-at-price, 70%, M5 closes binned), impulse = M15 move >= K x daily ATR
within N bars, then a range (>= R bars, width <= W x impulse); fade-edge and breakout-pullback trades,
stop beyond the range, target impulse origin (fade) / range height x1 (breakout), max hold 3 days,
spread cost. Split AT weekly VAH/VAL vs ELSEWHERE (the control) x IS/OOS/2026, EU/GU/NZ/gold/SPX/NSX.
Ship gate: AT-VA beats ELSEWHERE in every period; then an engine channel / 1.25x size-up.

## 🚨 P115 RESULT (all 20 runs, 2026-10-19) — THE BACKTEST EDGE IS THE FORMING-BAR LOOKAHEAD
n / WR / PF / P&L / headline DD (IS | OOS | 2026); p93 = current default:
- p93:   424 / 42.2% / 3.13 / +R66.7k / −15.66 | 445 / 44.0% / 3.95 / +R93.2k / −9.87 | 131 / 36.6% / 1.90 / +R3.6k / −19.4
- **hon** (forming HTF bar truncated to open..now = what live sees): **71 / 14.1% / 0.45 / −R516 / −51.6** |
  **232 / 21.6% / 0.79 / −R502 / −48.8** | **121 / 21.5% / 0.64 / −R512 / −51.4** — the account halves and
  the engine stops trading (full run = IS run: halted in 2022). Same collapse as STRICT_BAR_CLOSE=1
  (PF 0.33) by a different, fair method -> two independent fixes agree.
- **audit** (all three fixes): 73 / 13.7% / 0.52 | 241 / 23.2% / 0.81 | 127 / 21.3% / 0.68 — same.
- sbx (same-bar stop fix alone): 429 / 46.2% / 3.92 / +R106.2k | 433 / 47.6% / 4.69 / +R117.7k | 138 / 36.2% /
  1.54, DD −34.5 — the same-bar issue was NOT inflating results (fix helps IS/OOS, hurts 2026). Full: 868 / 46.8% / 4.24 / R236.9k withdrawn / DD −13.79 / working 19.0.
- slip (0.5 pip on stops): 396 / 40.9% / 2.44 / +R45.5k / −31.7 | 438 / 43.6% / 3.47 | 145 / 35.9% / 1.75. Full: 840 / 42.4% / 3.06 / R144.7k / DD −31.7.
**Meaning: the HTF reads (draw cascade 0/3 gate + 2x/3x sizing, htf_bias/DXY gate, CRT, HTF FVG, M15
AMD sweep, MM D/H4 SMT…) were reading the rest of the candle. The live MT5 bot sees partial bars, so
LIVE ≈ the `hon` arm, not p93. DO NOT FUND on the p93 numbers.** Next: verify `_partial_bar` once more
(it is the only change in `hon`), find WHICH reads carry the edge (turn HONEST_HTF on per timeframe /
per function), and rebuild the gates on completed bars only. All 20 runs in.

## 🔎 P115 — HONESTY AUDIT of the base engine (BUILT 2026-10-19, RUNNING) — trader: "it can't be that good"
The strategy beat every theory tested (P112-P114) — but those studies used COMPLETED bars and
1-pip costs, while the engine has three known optimistic biases. Audit flags, all default off:
1. **`HONEST_HTF=1`** — `bars_up_to` replaces the still-forming HTF bar (15T/60T/240T/D and MM
   extras; not W, not 1T/5T) with the bar TRUNCATED to open..now (`_partial_bar`: running
   within-bucket high/low on the M5 index, close = the M5 close at t). This is the "truncated"
   state STRICT_BAR_CLOSE's note said was never built. Fixture: at 08:20 the D bar with the flag
   OFF already held a 12:30 jump (High 1.11307, Close 1.11287); ON = 1.1012 / 1.101 = the live
   price. Reads that already slice `[:-1]` are unchanged. STRICT_BAR_CLOSE=1 (drop it) gave
   PF 0.33 — this is the fair version of that test. Affects the draw cascade 0/3 gate + 2x/3x sizing,
   htf_bias / DXY H1 gate, CRT, HTF FVG, market structure, M15 AMD sweep detection, MM SMT D/H4.
2. **`SAMEBAR_EXIT=1`** — `_update_orders` moved BE / +10 lock / milestone stops on THIS bar's
   close, then checked THIS bar's low/high against the moved stop: a bar that dipped through the
   original stop and closed +20 exited at +10 instead of −1R. Now the hit is checked against the
   stop carried INTO the bar (`_stop0`).
3. **`STOP_SLIP_PIPS=0.5`** — stop fills were at the exact stop price.
Also: 2024-25 "OOS" has been used for ~100 decisions, so it is no longer out-of-sample; 2026
(p93 PF 1.90 / WR 36.6% vs 3.64 / 43.3% in 2022-25) is the only untouched holdout.
Arms `p93`, `hon`, `sbx`, `slip`, `audit` (all three) × is/oos/full/y26 -> `data/mm_golden_*_p115_*`.

## 🔴 P113 RESULT (RAN 2026-10-19, 22 of 24 runs; tfa3/tfa1ob full still running) — alignment adds nothing
Inside the FULL engine (DXY x EURGBP gate, MSS 2-of-3, AMD, and the MM channel's HTF EU/GU SMT gate
all applied first). `tfa1` record-only = p93 exactly (876 / R176,034). First legs, n / WR / PF, IS | OOS | 2026:
- aligned 203/46%/3.87 | 224/48%/5.67 | 67/31%/1.71; misaligned 35/51%/5.20 | 30/40%/2.18 | 6/17%/6.12;
  target not on any gap 106/42%/3.74 | 122/41%/4.75 | 37/49%/3.09. Aligned-vs-misaligned flips sign.
- By draw TF: **H1 draw is the weakest** — 18/44%/1.13 | 18/50%/4.67 | 4/25%/0.36 (H1 draw + M5 entry
  0.67 | 3.03 | 0.41); D draw best IS/OOS (5.85 / 7.04) but weakest in 2026 (1.15); W 3.35/5.40/5.18;
  H4 5.88/2.59/3.83; no gap 2.44/3.04/2.07. Small n on H1 (18 per half).
- By entry TF: none fails (M5 4.15/4.44/1.97, M15 3.31/5.98/3.20, H1 3.78/5.67/3.84).
- MM trades (only `tfa1ob` IS ran with the MM extension, OB draws included): aligned 37/27%/1.66,
  misaligned 18/33%/2.03, no gap 15/33%/1.90 — no edge, tiny n.
- Engine arms, withdrawn R k IS / OOS / full: p93 60.8 / 85.0 / 176.0; `tfa2` (aligned 1.25x)
  42.4 / 73.0 / 137.6 — the size-up converted into risk-cap SKIPS (181 -> 388, 876 -> 789 trades,
  the P70 ARM-1 shape); `tfa3` (skip misaligned) 47.6 / 77.6 / 142.3; `tfa4` (aligned only)
  43.9 / 38.4 / 110.7, DD −17.8. **Every arm loses money. Keep TFA_MODE=0.**
- `tfa1ob` full (record, FVG + OB draws) = p93 exactly. Counting OBs as draws, **aligned beats
  misaligned in BOTH halves**: aligned 257/47%/4.40 | 313/48%/6.10, misaligned 31/35%/2.82 | 28/36%/2.03,
  no draw 56/39%/2.71 | 33/27%/2.18 — but misaligned is small (59 trades in 4 yr) and still PF > 2, and
  the algo is ALREADY aligned on ~80% of checks (713 of 899). Removing / up-sizing on it lost money
  (tfa2/tfa3/tfa4). The current timeframe structure (entries M5/M15/H1, targets on H4/D/W gaps, M1 stop)
  is what the data supports. `tfa3` full: 793 trades, PF 3.52, R142.3k (vs 176.0k), DD −15.62 — loses R33.7k.

## ⏱️ P113 — JadeCap timeframe alignment on the FX core (BUILT 2026-10-19, RUNNING)
Trader: test the case study's timeframe alignment on the real algo's FVG draws + entries.
Pairing (case study): day trading HTF 4H/1H (or D) -> LTF 15M/5M; short-term D -> 1H; swing
W -> 4H. `_tfa_read`: does the TARGET sit on an unfilled W/D/H4/H1 gap (COMPLETED bars only for
detection AND mitigation; `TFA_KINDS` fvg,ifvg[,ob]) whose TF pairs with the entry TF (from
`entry_type`: _h1/_m15/_m5/m1_)? -> aligned / misaligned / no_draw. `TFA_MODE` 0 off (byte-
identical), 1 record, 2 size aligned x1.25 (R3k floor), 3 skip misaligned, 4 skip unless aligned.
Columns `tfa_draw_tf/_kind/_entry_tf/_align` (plumbed open + both close whitelists + MM block),
counters `tfa_<align>`, `tfa_sized`, `tfa_skipped`. Fixture-verified incl. a forming bar that
closes through the gap (ignored); live stub clean with TFA_MODE=2. Base `_maybe_open` only (MM
trades not classified). Arms `p93`, `tfa1` (must = 876 / R176,034), `tfa2`, `tfa3`, `tfa4`,
`tfa1ob` × is/oos/full/y26 -> `data/mm_golden_*_p113_*`.
**Pre-read on the p93 dumps (old `target_pd_tf`, which reads the FORMING W/D/H4 bar — treat as
indicative only):** first legs aligned IS 169 / 41% / PF 4.21, OOS 199 / 48% / 5.50, 2026 60 /
33% / 2.26; misaligned 82 / 52% / 4.76, 98 / 40% / 4.20, 31 / 32% / 2.67; no draw 163 / 39% /
2.11, 143 / 42% / 2.77, 34 / 47% / 1.56. Aligned vs misaligned flips sign; target-not-on-a-PD-
array is the weakest bucket in all three periods. The algo has NO H4 entry, so a Weekly draw
can never align (the case study's swing pairing is unreachable).
**⚠️ `_target_pd_array` (analytics) reads the forming HTF bar** — gap detection and mitigation
both see the rest of the day/week. Analytics-only (computed after sizing), so trades are
unaffected, but every `target_pd*` table is contaminated. P113 uses completed bars.

## 🔴 P112 / P112b RESULT (RAN 2026-10-19) — Daily Sweep loses in every arm, both targets
Withdrawn R k IS / OOS / full, headline DD full / OOS; daily_sweep trades full n / WR / PF / rand.
Comparisons: p93 60.8 / 85.0 / 176.0 (−15.66 / −9.87); P109 ix1 164.2k; P107 g1 182.3k; all3 199.8k.
- `ixds` (liq target): 69.7 / 66.0 / 170.4, −17.09 / −23.78; DS 403 / 23% / 0.87 / −2.0k.
- `ixds1r` (1R): 65.9 / 66.6 / 175.4, −17.85 / −13.05; DS 511 / 42% / 0.67 / −5.2k.
- `gds`: 71.3 / 31.7 / 166.8, −27.81 / −49.3; DS 146 / 25% / 0.56. `gds1r`: 171.4k, DS 45% / 0.66.
- `allds`: 80.0 / 37.2 / 167.8, −28.13 / −58.83; DS 532 / 24% / 0.77. `allds1r`: 173.1k, DS 40% / 0.61.
- `allfvg` (M5 FVG entry): 183.9k, DD −20.92 / −34.12; DS 187 / 29% / 0.82 (2026 PF 0.17).
- `alltime` (noon exit): 172.6k; DS 585 / 28% / 0.61.
- `dseu` (DS on EU/GU): 47.9 / 85.0 / 149.7, −10.66 / −12.7; DS 331 / 26% / **1.04** (1.00 / 1.11)
  — the only break-even arm, and it costs the book R26k. `dseu1r`: 158.4k, DS 48% / 0.83.
- `ixdsonly` (R3k): DS 440 / 23% / 0.86, ~2.2/week; `ixdsonly1r` 545 / 42% / 0.66.
- `gdsonly` (R3k): DS 156 / 24% / 0.55, DD −40.9; `gdsonly1r` 193 / 44% / 0.71, DD −45.5.
- 2026 every arm: DS PF 0.0-0.63.
**1R raises WR to 40-49% but PF FALLS** (0.55-0.83): at 1:1 you need > 50% plus costs. Matches P112c:
the SFP reaches 1R ~45% of the time, the same as any candle. Level kind is not recorded in
`stop_reason` (close-record whitelist); `im_scenario` carries it (DS-london / -asia / -pd / -pdsw).

## 🔍 P112c — does the SFP PICK THE REVERSAL? (RAN 2026-10-19) — 🔴 no better than an ordinary candle

Trader: "how good is it at picking reversals — this is mainly a Judas swing; win rate later."
`scripts/ds_reversal_study.py` (workflow `ds-reversal-study.yml` -> `data/ds_reversal_report.md`,
`_null.md`). Pure price, 2022-25, SPX/NSX/gold/EU/GU. Every H1 SFP closing 08:00-12:00 ET (same
levels/freshness/bias as `_ds_*`), entered at the close, stop beyond the wick; measured = how far
price runs our way BEFORE reclaiming the wick (hit1/hit2 = 1R/2R first; held = wick intact to
16:00 ET). Control = every other window H1 candle, same construction (stop beyond its own
extreme), matched on R/ATR quintiles. Null (random walk) reads hit-lift ~0, held ~−4 (geometry).
- **All SFPs (n ≈ 2,000 per half): lift hit1 −0.3 ± 1.2 IS / +0.2 ± 1.1 OOS; hit2 −0.2 / +0.8.**
  A sweep-and-close-back candle turns exactly as often as any candle with the same stop. Raw
  rates 45% / 26% for BOTH.
- With the bias (the traded set): hit1 −2.0 IS / +3.9 OOS — sign flips. Against the bias:
  −3.4 / −2.3. The d2s bias adds nothing measurable either.
- Held: −2.0 / −4.3 = the null's geometric −4. No level kind (pd/pdsw/asia/london) or hour holds
  a positive lift in both halves (London OOS +6.6, IS −2.6). NSX no-bias +5.6 / +4.8 is one cell
  of ~60 read. 2026 rows missing (2026 download did not land).
**The SFP has no reversal-picking edge on these markets.** Why P112's trades lose: ~43% reach
1R and ~26% reach 2R — the same as any candle — so every target is break-even before costs.

## 🎯 P112 JadeCap "Daily Sweep" / SFP model (BUILT 2026-10-19, RUNNING)

**Build:** `_daily_sweep_entry` / `_ds_signal` / `_ds_bias` / `_ds_levels` / `_ds_target` /
`_ds_try_fvg_fill` / `_ds_open` in backtest.py, flags `DS_*` in config.py (default OFF, FX
byte-identical). Runs after the other channels with its OWN window (`DS_WINDOW` 08:00-12:00 ET =
the SFP candle's close), shared circuit breakers + news gate, P107/P109 broker-min sizing, max 1
per instrument per day. Bias `DS_BIAS` d2s (default) = yesterday vs day before (HH+HL / LH+LL;
outside bar = its body direction; inside bar = no trade) AND the daily Ep-12 swing structure not
opposed; d2 = pass 2 only; h4 = Ep-12 on completed H4. Levels `DS_LEVELS` all = PDH/PDL +
prior-day H1 swing points + today's Asia (20:00-03:00 ET) and London (03:00-07:00 ET) high/low;
a level only counts if nothing traded through it between when it formed and the SFP candle
(fresh). SFP = the last COMPLETED `DS_TF` (H1) candle wicks past the level and closes back
inside, in the bias direction; deepest swept level wins. Entry `DS_ENTRY` close (SFP close +
spread) / fvg (first M5 FVG after the SFP, filled on a completed-bar touch, waits
`DS_FVG_WAIT`=24 M5 bars, cancelled if the stop trades first). Stop = SFP wick ∓ `DS_STOP_BUF`
(1 pip). Target `DS_TARGET` liq = PDH/PDL if ≥ `DS_MIN_RR` (1R) away, else the nearest marked
level that is (skip if none) / rr (`DS_RR`=2) / time (exit at `DS_EXIT_ET` 12:00 ET). Fixed exit
(no FX pip trailing). Counters `ds_*` (outside_window, no_bias, no_sfp, sfp_<kind>, news,
no_target, risk_cap, armed, fvg_expired/invalid, opened, time_exit); `entry_model`=daily_sweep,
`stop_reason`/`im_scenario` carry the swept level kind. Fixture-driven end to end (synthetic gold
day: bullish d2s bias, 09:00 ET candle sweeps the London low and closes back above -> long on the
close, stop under the wick, target hit; short = exact mirror; fvg fill; time exit at noon; rr).
Live stub clean (`python -m live.test_live_stub --days 2`). Not in the live loop yet.
Arms (workflow `mm-golden-isoos.yml`, suffix `_p112`; 1R arms `*1r` suffix `_p112b`): `p93` control (876 / R176,034), `ixds`
(FX + indices P109 ix1 + DS on indices; compare P109 ix1 R164.2k), `gds` (FX + gold 1 oz + DS on
gold; compare P107 g1 R182.3k), `allds` (all3 + DS on gold+indices; compare all3 R199.8k),
`allfvg`, `alltime`, `dseu` (DS on EURUSD/GBPUSD), `ixdsonly` / `gdsonly` (alone from R3,000)
× is/oos/full/y26. Read the `daily_sweep` rows of each dump (trades/week, WR, PF by instrument,
by level kind) and the book delta vs its comparison arm.

### Original spec (saved 2026-10-19)

Trader sent ~28 screenshots of JadeCap (ICT-style, NQ trader) "Module 7 · Model 01 — The Daily
Sweep" and asked to cross-reference it with our algo and build it. Trader: "this is more of the
Judas swing in depth." **Full rule set, as shown on his slides/charts:**

1. **Identification (bias) — the instrument's OWN chart, not DXY.** Day trading: HTF = 4H/1H (or
   Daily), LTF = 15M/5M; short-term: Daily bias / 1H execution; swing: Weekly / 4H. Two passes:
   (a) bigger picture: HH+HL = up, LH+LL = down, neither = ranging; (b) recent candles: yesterday vs
   the day before (HH+HL bullish, LH+LL bearish; outside bar = strong confirmation, inside bar =
   indecision). On the daily he marks the last **bullish swing point** (3-candle swing low) and
   **bearish swing point** (swing high). Bullish -> only hunt a sweep of a LOW; bearish -> only a
   sweep of a HIGH (trade WITH the trend). Ranging/unclear -> no bias -> **no trade**.
2. **Confirmation — mark levels, then wait for a Swing Failure Pattern (SFP).** Day trading:
   previous daily high/low (PDH/PDL) + all intra-day swing highs/lows of the prior day; scalping:
   previous session high/low + intra-session swings; swing: previous week. Outer extremes = primary
   targets, internal levels = what price picks off on the way. **SFP = a candle (1H in his NQ
   examples) wicks through the swing level and CLOSES back inside.** "No sweep, no trade. Expect
   it a few times a week, not every session."
3. **Execution — "you don't need an entry model."** Enter at the **close of the SFP candle**; stop
   beyond the **wick that made the SFP**. If price reclaims that wick, the premise is gone.
   (Variant in his live NQ replays, 9 Feb / 27 Jan 2026: 1H SFP of the London/Asia low around
   09:30-10:00 ET, then a 5M FVG retrace entry (blue box), stop under the sweep low, ~2.0-2.2R.)
4. **Take profit — pick ONE before entry:** time-based (enter AM session, manage/exit around lunch —
   "volume drops, trends stall") or liquidity-based (previous daily high/low or next resting pool —
   "the level you marked in step two is the target"). Worked example (30 Apr 2026 NQ 1H, bullish):
   1H SFP of an intraday low, entry 27,652 on the close, stop 27,455 below the wick, target PDH 27,918.
5. His theme slide: "Your strategy doesn't refuse anything" — the edge is what it REFUSES (no bias,
   no sweep -> no trade), not stacking ICT concepts.

**Cross-reference with our algo (already told the trader):** PDH/PDL liquidity = our targets + P41
(sweep of PDH/PDL sized 1.25x, our best both-years sweep signal); previous-session H/L = P45; SFP =
our Judas sweep on an M15 range and P19 H4/D CRT Turtle Soup (sizing only); FVG entry = ours; stop
beyond sweep ≈ our M1 structural stop (ours capped at 10 pips, often tighter than his wick).
**Main difference: his bias is the instrument's own HH/HL structure; ours is DXY H1 + EURGBP, plus
consolidation + MSS 2-of-3 + draw gate.** That stack is why US100/gold rarely fire (they go through
the FX chain). Caution from our own record: raw raids are ~50% (P65/P66); P110 mechanical gold
pullback lost money (bought the top). Test in the FULL engine with the default untouched.

**P112 build plan (default OFF, FX byte-identical):** new channel `_daily_sweep_entry`, for indices
(SPXUSD/NSXUSD) + gold first (optionally FX as a separate arm). Bias = own completed H4 (and Daily)
HH/HL vs LH/LL via the Ep-12 classifier (`ict.market_structure`) or last two completed daily bars;
levels = PDH/PDL + prior-day intraday 1H swing points (+ previous session H/L); trigger = a
COMPLETED 1H candle wicks beyond the level and closes back inside, in the bias direction; entry =
that close (arm A) or the first 5M FVG retrace after it (arm B); stop = beyond the SFP wick + buffer;
target = opposite PDH/PDL / next swing level (arm L) or close at 12:00 ET (arm T); NY session only
(P106: indices/gold move in NY); index/gold sizing from P107/P109 (0.01 lot floors). Counters per
step so the funnel shows WHY it refuses. Arms vs control p93 × is/oos/full/y26 + an indices-alone
and gold-alone arm (R3k start) to read trades/week, WR, PF. **Read completed bars only** (the
forming-bar lookahead has bitten this project 9 times).

## 📅 P111 — single-month backtest from R3,000 (RAN 2026-10-18)

`TRADE_FROM` (config, default "" = off) = no entries before that UTC date; earlier bars are
history only. Workflow `.github/workflows/month-backtest.yml` (2026 Jun-Oct loaded) ->
`data/month_<win>26_<fx|all3>_p111_*`. HistData's October file ends **Fri 9 Oct 2026**.
- **October 1-9, FX alone:** 9 trades, 4 wins (44%), PF 2.99, R3,000 -> R4,234 (+41%), max DD −9.4%.
- **October 1-9, FX + gold + indices:** 10 trades (+1 SPX win, no gold), R4,363 (+45%), DD −9.4%.
- September (fallback window, 1 Sep - 9 Oct): FX 14 Sep trades, WR 36%, +R103 in Sep; indices
  5 Sep trades 4 wins +R72; full window FX R4,337, all3 R4,538.

## 🥇 P110 — gold's OWN entry model: trend pullback (BUILT 2026-10-15, RUNNING)

**Exness XAUUSDm spec (trader screenshot 2026-10-15):** contract 100 (0.01 lot = 1 oz), min
0.01, step 0.01, digits 3, swap long −500 points / short 0 (triple Wednesday), market execution,
fill FOK/IOC, stop level 0, ZAR account 1:2000. Symbol name `XAUUSDm`.

**Why gold traded so little (gold-only funnel, P107 gonlyny full):** 26,158 in-killzone news-clear
checks -> `intermarket_signal` 662 (DXY + silver + AUD all agree) -> MSS 223 -> consolidation 41
-> 57 entries. The FX AMD path (all-agree gate + tight consolidation + Judas sweep) starves gold,
which trends. Trader expects >= 3 gold trades a week.

**Build:** `_gold_pullback_entry` / `_gold_pb_signal` / `_rsi` — a separate channel (runs after
the other channels, gold only, same killzone/news/circuit breakers, P107 broker-min sizing):
trend = close vs a rising/falling EMA(`GOLD_PB_EMA`=50) of completed H4 bars (NOT `htf_bias`,
which reads flat during a pullback — it only fires on a fresh break); pullback = M15 RSI(14)
<= 40 (long) / >= 60 (short) in the last 8 completed bars; trigger = a completed M5 close
through the last M5 3-bar swing in the trend direction, first break (fresh); stop = extreme
of the last 12 M5 bars ∓ $0.5, min $3, skip if > $20; target `GOLD_PB_RR`=2R; skip if DXY H1
bias runs WITH gold (`GOLD_PB_DXY`); max `GOLD_PB_MAX_PER_DAY`=2. Counters `gold_pb_checked`,
`gold_pb_<reason>`, `gold_pb_opened`; `entry_model` = `gold_pb`. Fixture-verified long, short
(mirror), no-pullback, no-trigger, stale trigger, forming bar ignored. Default off.
Arms `gpbny`, `gpb2`, `gpbnodxy`, `gpbonly` (gold alone R10k, NY), `gpbonly2` (both) ×
is/oos/full/y26 -> `data/mm_golden_*_p110_*`. Not in the live loop yet (backtest first).

**P110 v1 RESULT (RAN 2026-10-15) — 🔴 crashed + v1 entries lose.** 16 of 20 runs crashed:
`self._dxy_bias(t)` — the HistdataBacktester override is `_dxy_bias(tf, t)`; the documented
override trap again (must be `_dxy_bias_1h(t)`). Only `gpbnodxy` ran: gold_pb 141 IS / 159 OOS /
16 2026 trades (~1.5/week), **WR 18%, PF 0.46 / 0.48 / 0.30**, book headline DD −49%. Diagnosis
(300 trades): 243 stops / 54 targets; median stop $5.35; **losers' median MFE $1** — straight
against us; spread+slippage $1.50 = ~30% of risk. The M5-extreme stop sat inside gold's noise.
**v2 (P110b):** DXY call fixed (`_dxy_bias_1h`), stop = extreme of the last 8 COMPLETED M15 bars
(`GOLD_PB_STOP_TF`/`_BARS`) ∓ $1, min $8, max $25, plus a wrong-side-stop guard
(`gold_pb_stop_wrong_side`). **P110b RESULT (5 of 20 runs in, gold-only arms) — 🔴 still loses:**
gpbonly2 full 130 gold_pb trades in 4 yr (~0.6/week, NOT 3), WR 23%, PF 0.70; gpbonly (NY) full 47 /
15% / 0.44; OOS 61-62 tr, PF 0.40-0.47; 2026 46 tr, PF 0.35. Median stop = the $8 floor. MFE in R:
only 37-40% of entries ever reach +1R, 11-23% reach +2R, and **26-39% never get +0.25R** — so even a
1R target would be ~38% WR, about −0.3R per trade after costs. Worse than a random entry: buying the
M5 close through the swing buys the local top of the bounce. The mechanical trend-pullback entry
has no edge here. **All 20 runs in (FX + gold book):** gpbny full 259 gold_pb trades WR 21% PF 0.56,
book withdrawn R132.4k (vs p93 R176.0k), OOS headline DD −50.9%; gpb2 397 tr PF 0.58, R128.1k, OOS
DD −49.6%; gpbnodxy 275 tr PF 0.58, R126.9k, OOS DD −46.2%; 2026 all arms 11-16 gold_pb, 0 wins.
Costs R44-48k and triples the drawdown. **Closed — keep `GOLD_PB_ENABLED=0`.** Whole `_gold_pullback_entry` driven end-to-end on a stub this time
(opens 1 oz long, $8.6 stop, R159 risk, 2R target; DXY-same-way path blocks). Same 5 arms ->
`data/mm_golden_*_p110b_*`.

**P109 RESULT (RAN 2026-10-15) — indices at 0.01-lot sizing.** Control p93 IS 60.8 / OOS 85.0 /
full 176.0k, DD −15.66 / −9.87, working 31.6, 2026 +3,596 / −19.4. Withdrawn R k IS/OOS/full,
DD full / OOS, working DD, 2026 P&L / DD; index trades n / WR / PF / P&L (full):
- `ix1` ($1/pt): 65.0 / 72.1 / 164.2, −16.1 / −13.5, 26.2, +5,372 / −32.8; idx **416** / 44% /
  4.04 / +15.7k (IS PF 5.51, OOS 1.95, 2026 73 tr PF 2.68).
- `ix10` ($10/pt): 71.0 / 71.2 / **179.5**, −14.4 / −9.9, 28.0, +5,882 / −29.5; idx 417 / 44% / 2.85.
- `ix1ny` (NY only): 64.1 / 75.2 / 178.4, −15.0 / **−9.25**, **working 16.6**, +5,204 / −33.1;
  idx 248 / 42% / 4.49 (IS 5.66, OOS 2.22, 2026 42 tr PF 11.6).
- `ixonly` (indices alone, R1k): 460 tr (~2.2/wk) / 43.5% / PF 2.64 (IS 3.80, OOS 2.23, 2026 3.88),
  DD −10.3%, +R4.9k from R1k (never reached R6k — 1 unit sizing is small).
- `all3` (FX + gold 1 oz both sessions + idx): **94.2** / 71.7 / **199.8** (+R23.8k vs p93),
  DD −19.9 / −12.2, working 31.7, 1,373 trades (~6.6/wk), 2026 +5,346 / −28.9.
Index edge real in every period but fades (PF ~5.5 IS -> ~2 OOS). Index sizing now trades
(`index_own_sized`, risk_cap_skip back to 88-291). 2026 DD deeper (−29..−33) in all index arms.

**P108b RESULT (RAN 2026-10-15) — wider stop, size down instead of skip (`RISK_CAP_HALVE=1`).**
- `stop20h`: WR **46.8%**, PF 3.80; 69.4 / 87.0 / 175.7 (= p93), **headline DD −10.25** (vs
  −15.66) / −9.86, **working DD 20.5** (vs 31.6); 2026 **+5,643** / −29.7; halved 157 trades.
- `stop15h`: WR 45.3%, 65.8 / 79.7 / 165.1, DD −14.84, working 23.9; 2026 +4,773 / −36.2.
- `tx8s15h`: 69.1 / 74.2 / 164.8; 2026 +6,598 / −32.8.
**stop20h = same money, a third less drawdown over 4 years, higher WR** — the cleanest risk
improvement of the session; but the 2026 (R1k start) drawdown is deeper (−29.7 vs −19.4).

## 🔀 P109 — three systems (FX / gold / indices) + session allocator (BUILT 2026-10-15, RUNNING)

Trader's design: FX, gold and indices are the three systems; the algo should pick the most
probable one per session. **Index numbers so far (P104 idx05 = 1 unit/point, i.e. wrong
size):** 183 trades, WR 39.3%, PF 3.77, +R31.4k; by year 48 / 64 / 42 / 26 / **3 (2026)**;
London 93 tr WR 38.7% PF 3.40, NY 90 tr WR 40.0% PF 4.09; SPX NY best (69 tr, WR 43.5%,
PF 4.00), NSX London 27 tr WR 51.9%. **Why index trades shrink every year:** `risk_cap_skip`
1,328 vs 304 in the plain bot — at 1 unit = $1/point a 30-point stop is over the 8% cap at
R6k, and stops in points grew as SPX 3.8k -> 7.4k and NSX 12k -> 30k. Same class of bug as
gold (P107): wrong size, not a weak market.

**Fix:** `risk.unit_value(sym)` / `INDEX_UNIT_VALUE` ($ per point per unit) lets one unit be
a fraction of a contract; applied in position_size, the P&L, every risk-cap check and the
live /positions P&L. `INDEX_LOT_UNITS=100, INDEX_UNIT_VALUE=0.01` = 0.01 lot = 1 unit on a
$1/point contract. `INDEX_MIN_LOT` (broker floor, not the FX tier lot), `INDEX_SESSIONS`.
Default 1.0 / 0 / "" -> byte-identical. Every leg now records `init_stop` (true R from P109
on). Live stub clean with gold + indices on. Account: ZAR, 1:2000 (margin never binds;
risk is lot x stop). Arms `ix1`, `ix10` ($10/pt), `ix1ny`, `ixonly` (R1k), `all3`
(FX + gold 1 oz + indices) × is/oos/full/y26 -> `data/mm_golden_*_p109_*`.

**Allocator study (`scripts/system_allocator_study.py` -> `data/system_allocator_report.md`,
first read on the OLD dumps, R by proxy):** keeping only one system per session (by the IS
prior or by setup quality) earns LESS than taking every system's trades in IS, OOS and 2026,
and does not beat a random pick. Daily correlation FX-indices +0.16, FX-gold 0.0 — the
systems mostly win on DIFFERENT days, so the value of three systems is running them together.
Sizing UP the session's best system (indices) instead of excluding the others: +17% R IS,
+4% OOS, flat 2026, slightly deeper drawdown. Re-run on the `all3` dumps (true R, correct
sizes) before concluding.

## 🏆 P108 — Robbins winners' ideas INTEGRATED into the FX core (BUILT 2026-10-15, RUNNING)

Trader (2026-10-15): the mission is to take what the championship winners do and build it
into this strategy (trader confirms gold trades at 0.01 lot on their account). Already in the
book from them: intermarket/currency strength (DXY x EURGBP), pullback entries, adding to
winners (pyramids), several systems (judas/breakout/MM, weekly corr ~0), gold (P107).
Tried earlier as filters (P100/P101, lost money): Unger wide-range-bar skip, compression
size-up, Serafini volatility size-down. New, all default off (FX byte-identical):
- **Magala currency strength** `CS_MULT` (`_ccy_strength` / `_cs_aligned`): strength of
  USD/EUR/GBP/NZD/AUD from the six FX pairs over `CS_BARS` COMPLETED `CS_TF` bars (forming bar
  dropped; fixture-verified incl. a junk forming bar ignored). Size 1.25x when the traded pair
  is the strongest expression of the move (largest d x (X - USD) of the four, and > 0).
  Column `cs_aligned` (plumbed 3x), counter `cs_sized`.
- **Unger time exit** `TIME_EXIT_HOURS`: close at market once the first leg is that old.
  Counter `time_exit_closed`, exit reason `time_exit`.
- **Unger wider fixed stop**: `FIXED_STOP_PIPS` now env-overridable (his best FX stop was a
  fixed 40 pips; ours is a 10-pip cap).
Arms `p93` (control 876 / R176,034), `cs`, `csd` (D x5), `tx24`, `tx8`, `stop15`, `stop20`
× is/oos/full/y26 -> `data/mm_golden_*_p108_*`.

**P108 RESULT (RAN 2026-10-15).** Control p93 exact (876 / R176,034; IS 60.8k / OOS 85.0k; 2026
+R3,596). Withdrawn R k IS / OOS / full, headline DD full / OOS, working DD full, 2026 P&L / DD:
- `cs` (H4 strength 1.25x): 55.5 / 80.5 / 166.6, −15.66 / −15.29, 32.3, +3,531 / −21.4. 🔴
- `csd` (daily strength): 57.8 / 85.8 / 174.6, −15.66 / −13.04, 31.9, +1,929 / −26.1. 🔴
  **Finding:** trades on the pair that is the STRONGEST expression of the dollar move are WORSE
  in every period (cs aligned vs not: IS PF 2.82 vs 3.15, OOS WR 38% / PF 2.97 vs 45% / 4.08,
  2026 WR 18% / PF 0.56 vs 41% / 2.02; csd same shape). Fits a reversal book: the strongest pair
  has already run. Magala's rule is a TREND-pullback rule and inverts here. Not shipped.
- `tx24` (24h time exit): fires 5x in 4 yr, R174.6k; 2026 +1,998 / DD −13.1. Neutral.
- `tx8` (8h time exit): 29 trades closed; 61.5 / 84.3 / **177.1**, −15.66 / −14.16, 31.6;
  **2026 +R5,507 / DD −15.6** (vs +3,596 / −19.4). Small plus in full + IS + 2026, small minus OOS.
- `stop15` (15-pip cap): WR 45.6%, PF 3.79, **63.7** / 75.0 / 156.3, **−14.84** / −9.78,
  **working DD 19.8** (vs 31.6); 2026 +4,133 / −36.4. `risk_cap_skip` 181 -> 591.
- `stop20`: WR 45.9%, PF 3.87, 50.5 / 69.8 / 142.8, **−11.82** / −9.73, working DD 21.8; 2026
  +5,016 / −27.9. `risk_cap_skip` 715.
  **Finding:** Unger's wider stop raises WR (+2.5pp) and cuts the account's own drawdown by a
  third, but the wider stop at the FX tier lot breaks the 8% cap and SKIPS ~400-530 trades, so
  income falls. P108b re-runs it with `RISK_CAP_HALVE=1` (size down instead of skip):
  `stop15h`, `stop20h`, `tx8s15h` -> `data/mm_golden_*_p108b_*`.

Not yet built: Perdices's gold trend-pullback
+ RSI system (gold-specific, after P107 sizing results); Misino's "pause once leading" (a
month-target lock; P105 says pausing on form does not help, but pausing on a TARGET is
different and untested).

## 🥇 P107 — gold sized as GOLD, not as FX (BUILT 2026-10-15, RUNNING)

**Trader (2026-10-15): stop "failing" things on FX settings; the plan is multiple systems
interacting with FX as the core.** Correct — the P103/P104b gold "RED" was a sizing artifact:
gold's floor was the FX tier lot (0.02/0.05/0.09 lot = 2/5/9 oz), so at R6k a $21 structural
stop = ~R3.5k risk and the 8% cap skipped nearly every setup. Gold's 1% risk size is < 1 oz,
so it ALWAYS sat on that wrong floor. At the real Exness min (0.01 lot = 1 oz) a $21 stop is
~R390 = 6.5% of R6k — inside the cap. **Rule going forward: a new instrument gets its own
sizing / session / stop before any verdict; a verdict on FX defaults is not a verdict.**

Flags (default off, FX byte-identical): `GOLD_MIN_LOT` (broker floor, 0.01), `GOLD_RISK_PCT`,
`GOLD_MAX_RISK_PCT`, `GOLD_SESSIONS` (ny/london; P106 says gold moves far more in NY),
`GOLD_STOP_MAX` ($ cap). Gold pyramid legs use the first leg's size. Counters `gold_own_sized`,
`gold_stop_capped`. Live stub clean. Arms (FX + gold unless noted): `g1` both sessions,
`g1ny`, `g1ny10` (10% cap), `g1ny15s` ($15 stop cap), `g1ny075` (2-of-3 gate), `gonlyny`
(gold alone from R10k) × is/oos/full/y26 -> `data/mm_golden_*_p107_*`. Control = p93.

**P107 RESULT (RAN 2026-10-15) — 🟢 gold is a real system once sized as gold.** Gold P&L
positive in EVERY arm, both halves, and 2026. Withdrawn R k IS / OOS / full, headline DD
full / OOS, working DD full, 2026 P&L; gold trades n / WR / PF / P&L (full):
- p93 control: 60.8 / 85.0 / 176.0, −15.66 / −9.87, 31.6, +R3,596.
- `g1` (both sessions): **77.4** / 77.9 / **182.3**, **−22.76** (IS) / −12.35, 29.5, +R3,737;
  gold 104 / 35% / 3.22 / +R17.8k (IS PF 4.89, OOS 1.33). London gold 53 tr WR 25% PF 1.50;
  **NY gold 51 tr WR 45% PF 6.38 +R15.2k**. By year PF 2.98 / 6.98 / 1.16 / 3.15.
- `g1ny` (NY only): 63.1 / 85.7 / 182.1, −15.66 / −19.12, 30.8, +R2,849; gold 57 / 39% /
  3.53 / +R9.7k (IS PF 6.94, OOS 1.88); by year PF 4.81 / 9.49 / 1.74 / 2.36. **Only arm with
  more money in BOTH halves AND the full-run headline DD unchanged** — but OOS headline DD
  −9.87 -> −19.12 and 2026 −R747.
- `g1ny10` (10% cap) / `g1ny15s` ($15 stop cap): ≈ g1ny (the cap and stop cap barely bind).
- `g1ny075` (2-of-3 gate): 144 gold trades but PF 2.47, book withdraws less (171.7k). Keep im 1.0.
- `gonlyny` (gold ALONE from R10k): 61 trades / WR 38% / PF 3.12 (IS 3.56, OOS 2.39, 2026 9 tr
  PF 6.06), headline DD −4.6 / −6.2%, R12.9k withdrawn over 4 yr — real edge, ~15 trades a year.
Weekly P&L corr gold vs FX +0.12-0.13 (adds diversification). Gold avg win R613-718 vs avg loss
R109-118. `risk_cap_skip` 181 -> 211-279 (gold setups still skipped at small equity).
**Not shipped (trader's call).** Next: Perdices gold trend-pullback entries to raise gold
frequency; gold NY-only is the session to build on (London gold PF 1.5).

## 🎲 P100 — Monte Carlo drawdown study + Unger wide-range-bar filter (2026-10-14)

**Monte Carlo (`scripts/monte_carlo.py` -> `data/monte_carlo_report.md`, RAN).** 876 p93 trades
(P99 re-run reproduced 876 / R176,034 exactly), re-sized to the simulated account's equity tier,
monthly withdrawals above R6k, 10k shuffles + 10k bootstraps. Calibration: replaying the real
order gives total-value MaxDD **15.66% (= engine headline, exact)** and working-balance 30.70%
(engine `working_max_drawdown_pct` 31.59%). **⚠️ The headline −15.66% is on TOTAL value
(balance + all banked withdrawals); the money in the MT5 account fell 31.6% from its high in
the real backtest order.** Distribution (shuffle / bootstrap near-identical): total-value DD
median 18%, 90th 29%, 95th 33%, 99th 41%; working-balance DD median 28%, 90th 36%, 95th 39%,
99th 46%, worst ~63-65%; P(working DD > 30%) ≈ 33%; longest losing streak median 11, 95th 15.
The backtest's −15.66% is a LUCKY ordering: 66% of random orders are worse. Withdrawals stay
robust (bootstrap 5th pct R148k). Never fell below R500. Circuit breakers not simulated (in a
random order a pause only removes random trades, so it does not change the distribution much).

**Wide-range-bar filter (BUILT, RUNNING):** Unger's published rule — skip a BREAKOUT entry right
after a bar wider than the reference. `WRB_FILTER=1`, `WRB_TF`, `WRB_MULT`, `WRB_LOOKBACK`;
helper `_wide_range_bar` (completed bars only, fixture-verified incl. forming bar ignored);
counter `wrb_breakout_skipped`. Arms: `wrbd` (yesterday's range > day before), `wrb15` / `wrb60`
(last M15 / H1 bar > 1.5x mean of prior 20) × is/oos/full/y26 -> `data/mm_golden_*_p100_*`.
Control = p93 anchors (876 / R176,034; IS R60.8k, OOS R85.0k; 2026 131 trades +R3,596).

**WRB RESULT (RAN 2026-10-14) — 🔴 RED in every period; less money in all 12 runs. Keep off.**

| run | trades full | withdrawn IS / OOS / full (R k) | DD full / OOS | working DD full | breakouts full n / WR / PF | 2026 P&L / DD |
|---|---|---|---|---|---|---|
| p93 control | 876 | 60.8 / 85.0 / 176.0 | −15.66 / −9.87 | 31.6 | 408 / 44.4% / 4.32 | +3,596 / −19.4 |
| wrbd (daily) | 676 | 34.7 / 47.5 / 112.0 | −28.83 / −12.3 | 28.8 | 187 / 50.8% / 4.52 | +2,115 / −13.1 |
| wrb15 (M15) | 776 | 44.0 / 75.5 / 138.3 | −15.36 / −9.24 | 33.3 | 297 / 43.4% / 4.17 | +1,920 / −13.4 |
| wrb60 (H1) | 790 | 45.5 / 57.6 / 132.5 | −15.46 / −19.99 | 16.8 | 311 / 44.7% / 3.91 | +1,967 / −16.1 |

Daily version is the only one that lifts breakout WR (44 -> 51%) but it halves the breakouts and
costs R64k with a −28.8% headline DD. Skips (`wrb_breakout_skipped`, checks not trades): full
1,409 / 800 / 636. Same lesson as P8/P10/P70: a removal filter on a profitable bucket loses the
compounding path. 2026 drawdowns are smaller in every arm, but profit is ~45% lower.

## 🗒️ SESSION LOG 2026-10-14 — everything since the Robbins Cup discussion (READ FIRST)

**Trader context / decisions**
- Funding the Exness ZAR account (R1,000) soon; demo smoke-test first is the agreed plan.
- Telegram stays for push alerts. A web dashboard was discussed: options were Streamlit on the
  VPS or a Floot-hosted app fed by a 5-min status push from the bot. **Floot connector is
  installed on the account but the sign-in was never completed** (claude.ai/customize/
  connectors -> Floot -> Connect, then start a NEW session). Not built yet.
- Bot cannot be hosted on GitHub (Actions = 6h ephemeral Linux; MT5 Python needs Windows +
  logged-in terminal). Free hosting research (Oct 2026): Exness free VPS needs ~US$1,000
  balance (or $500 + $500k volume/30d) — not free at R1k; MetaQuotes MQL5 VPS ~$10/mo runs
  EAs only, NO Python, no analysis advantage; Azure B1s Windows free 12 months (1 GB RAM,
  tight); Oracle free = Linux only (Wine + mt5linux workaround). Trader chose: keep current
  setup (own machine). MetaTrader5 Python pkg latest 5.0.5735 (Apr 2026), still Windows-only.
- Discretionary vs algo: agreed structure = algo runs untouched (overrides only for listed
  reasons, each logged), discretionary trades on DEMO first with a pre-trade journal, one
  shared risk budget (no manual trade in the same dollar direction as an open bot trade,
  combined 6% daily loss cap), decide after ~40 trades.
- **Killzone Journal** artifact: https://claude.ai/artifact/ET4yLz4Q9BvJSobNXddU6R
  (source `dashboard/journal.html`, db collection `journal`, private). Pre-trade form
  (pair, dir, session, DXY/EURGBP -> quadrant check, draw, swept liquidity, setup, PD array,
  confirmations, entry/stop/target -> R:R, news, bot-in-trade, mood, confidence, thesis),
  post-trade form (result, plan followed, touched trade, early-vs-wrong, lesson), bot-override
  mode, stats breakdowns, "Bot vs me" tab with the bot's 2026 Jan-Sep backtest (131 trades).
- "mantos" in the trader's messages = **Monte Carlo** (typo), not a trader.
- Robbins contest entry rules were asked out of curiosity only — the trader is NOT entering.

**Research (secondary sources; official Robbins pages unreachable from the sandbox)**
- Andrea Unger (Italy): 4x World Cup futures champion (2008 +672%, 2009 +115%, 2010 +240%,
  2012). Automated; three base models (breakout / counter-trend / time-bias) + bar-pattern
  FILTERS; many systems on many futures; published rules: skip breakout after a wide-range
  bar, volatility-compression filter (8h bar body < half range), money stop, BE stop, time
  exit ~3 sessions; best forex stop in his tests a fixed 40 pips. Says contest sizing is not
  for real accounts. Stefano Serafini (Italy, Unger student) 2017 +217%: intraday commodity
  trend systems, time windows, HTF filters, "avoid high volatility".
- Forex division: Misino 2021 +405.5% (Bisceglie shop owner, ex-crypto, Unger mentee,
  automated systems, PAUSED systems once leading in Nov; sells "Misino System" courses: 5
  robots for prop challenges / AI system building; no rules, platform, risk or verified
  record published); Pareschi 2017 (COT + macro, discretionary); Smolen 2019/20; Magala
  2023/24 (currency strength FOTSI + EMA pullbacks + ATR stops); Ventre 2024-25 (automated);
  Perdices 2025 +600.9% record (discretionary, almost all gold, trend pullback + RSI, adds to
  winners). Kevin Davey (algo, 2nd/1st 2005-07): walk-forward, Monte Carlo, incubation,
  several systems. Larry Williams 1987 11,376% had a ~65% intra-contest drawdown.
- Contest rules: calendar Forex min $5,000; Global Cup $5,000; Quarterly $2,500; Monthly
  $500; real money at authorised broker only (FOREX.com US / ATC Brokers non-US) — Exness
  not eligible; return = (ending equity incl. withdrawals − deposits) / deposits; EAs allowed.
- REA ("Reverse Engineer Anything") tool from an X post: reverse-engineers software without
  source; not useful here (we own our code); never point it at MT5/Exness (licence).

**Results this session**
- P99 re-run of default p93 reproduced exactly (876 / R176,034; 2026 131 / +R3,596).
- P100 Monte Carlo: headline −15.66% is TOTAL-value; account balance fell 31.6% in the real
  order; median working DD 28%, 95th 39%. Unger wide-range-bar filter RED (all 12 runs).
- P101 Unger compression size-up / Serafini volatility size-down: RED (results below).
- P102 first-live-year Monte Carlo (`scripts/monte_carlo_live.py` ->
  `data/monte_carlo_live_report.md`): history pool median 12-month total R40k; **2026 pool
  (plan on this) median R9.1k, 10th pct R4.1k, 25% chance R6k not reached in 12 months**;
  missing 20% of trades costs ~25%, +1 pip cost <10%; never below R500. Live alarm levels:
  account −35% from high, 13-15 losses in a row, >4 months without a new high -> stop and review.
- P103/P104 gold + indices (below); P105 switching (below).

**Open items:** demo smoke test; Floot sign-in; gold/indices results (P103/P104/P104b);
live-vs-backtest gaps (weekly AMD, session-range fallback, extra dropped candle); FVG target
fix decision; 2025 FOMC dates; main.py out of date.

## 📊 P103/P104/P106 RESULTS (RAN 2026-10-14) — gold 🔴, indices 🟡, market selector 🔴 (session wins)

**Gold on the current engine — 🔴.** Gold trades are almost always blocked by the 8% risk cap
(min 0.02 lot = 2 oz; the structural M5 gold stop is usually > $21, i.e. > R800 even at R10k):
`goldonly` from R1k AND from R10k (P104b) = 0 trades (risk_cap_skip 381 IS / 656 full). In the
book: `gold` 4 trades full (all lose), `gold075` 12 (PF 0.26), `gold05` 43 (WR 14%, PF 0.68,
−R3.0k; London −R3.2k, NY +R0.2k). Every gold arm withdraws LESS than p93 (172.9 / 171.6 / 150.3k
vs 176.0k) and IS headline DD −22.76% vs −15.66%. Weekly corr gold vs FX −0.08. The August PF 3.5
result does not reproduce on this engine. Gold stays OFF.

**Indices — 🟡 real edge, sizing unresolved.** ⚠️ Sizing quirk: `INDEX_LOT_UNITS=1` makes the
floor `int(0.02 x 1) = 0`, so at `INDEX_SIZE_MULT=1.0` every index setup sizes to 0 units (`idx`
and `idxonly` = 0 index trades, `units_nonzero 0`); only `idx05` traded, because the multiplier
branch floors at `max(1, ...)` = 1 unit. So `idx05` = "indices at 1 unit/trade", not "half size".
Its result (FX + SPXUSD/NSXUSD):

| | p93 | idx05 |
|---|---|---|
| withdrawn IS / OOS / full (R k) | 60.8 / 85.0 / 176.0 | **71.7** / 82.2 / **189.6** |
| headline DD IS / OOS / full | −15.66 / −9.87 / −15.66 | −15.66 / **−25.98** / −15.66 |
| working DD IS / OOS / full | 31.6 / 16.1 / 31.6 | **22.4** / 20.9 / **22.9** |
| index trades (WR, PF) IS / OOS / full | — | 112 (40%, 4.39) / 56 (38%, 2.34) / 180 (39%, 3.86, +R31.5k) |
| 2026 | +R3,596 / −19.4 | +R3,323 / −23.2 (3 index trades) |

Index trades profitable every year (2022 +11.7k, 2023 +11.0k, 2024 +5.1k, 2025 +3.8k — fading);
SPXUSD NY best (+16.9k), SPX London +8.5k, NSX +6.1k. Weekly corr index vs FX +0.16. Full run:
+R13.6k and working DD 31.6 -> 22.9%; but OOS headline DD −9.87 -> −25.98 and OOS money −2.8k.
**Not shipped.** Next: confirm the Exness US500/US100 contract (min lot, $/point) and set
`INDEX_LOT_UNITS` properly, then re-run at a real size; live stays `INDEX_SEMI_AUTO_ONLY=1`.

**P106 market selector (pure price, 11,906 instrument-sessions) — 🔴 no prediction beyond SESSION.**
Session dominates and is stable in every period: indices and gold in NY far outperform London
(NY `amd` SPX 34/41/41%, NSX 40/43/45%, gold 31/28/29% vs London 1-15%); FX London ≈ NY (17-25%).
`past` (own recent move) ranks future move on indices/gold (+0.14..+0.31 both halves; null ~0) =
volatility clustering — real, but it predicts SIZE of move, not which market the bot wins on.
`coil` vs amd −0.20..−0.26 = the geometric artifact (null −0.25). `er5` / `edge` ≈ 0. Selector
OOS move 0.309 vs fixed rule (London -> GBPUSD, NY -> XAUUSD) 0.302 (+2%, inside the null's +2-3%
noise) and its amd rate is LOWER than the fixed rule (19% vs 23%). Verdict: trade each market in
its best session (indices/gold = NY); no extra switching signal found.

**P105 rerun with index trades (`data/system_switch_idx_report.md`):** form still does not persist
(K=20 corr SPX −0.50, GBP −0.25, EUR +0.11); pause/half rules −2..−8% vs always-on and lose to
random. (Index trades are over-weighted in that tool's fixed-size scaling — read the persistence
table, not the totals.)

## 🧭 P106 — which MARKET will deliver today? FX vs gold vs indices (BUILT 2026-10-14, RUNNING)

Trader's clarification of "switching": not between the bot's internal models, but between
INSTRUMENTS (FX / gold / indices), predicted from past performance + market structure (dealing
range / consolidation) + session (each instrument has a best session).
`scripts/instrument_selector_study.py`, workflow `.github/workflows/instrument-selector.yml`
-> `data/instrument_selector_report.md` (+ `_null.md`). Pure price, EURUSD / GBPUSD / XAUUSD /
SPXUSD / NSXUSD, 2022-2026, London (from 03:00 ET) and NY (from 07:00 ET) sessions.
Outcomes over 5h: `move` = directional travel / 20-day ADR; `amd` = ran one side of the
pre-session range then the other. Predictors (only bars before the session): `coil` (pre-
session range vs its 20-session median), `er5` (5-day efficiency ratio, trend vs range),
`edge` (open's distance from the middle of the prior 5-day dealing range), `past` (own last
10 sessions' move). Selector = linear model fitted on IS, picks one instrument per session;
must beat the best FIXED instrument-per-session rule learned in IS, out of sample.
**Random-walk null (same code): selector OOS move 0.241 vs average 0.235 vs fixed 0.233 —
that +2-3% is the noise floor; coil vs amd reads −0.25 on pure noise (bigger pre-range is
geometrically harder to cross) — real results must beat these, not zero.**
Next layer once P103/P104 dumps exist: the same question on the BOT's own trade P&L per
instrument x session.

## 🔀 P105 — switching between sub-systems by recent form (RAN 2026-10-14) — 🔴 no rule helps

Trader's idea: each system has losing periods; switch between systems for those periods.
`scripts/system_switch_study.py` (p93 full + 2026 dumps, 1,007 trades: breakout 485, judas 364,
MM 158; fixed R6k-tier size; paused systems tracked on paper). Rules per system on its own last
K trades: pause / half size when the last K summed < 0, half size below the K-trade equity
average, PF-based 0.5x/1.25x, contrarian 1.25x after a slump. **Control: the same weights
shuffled at random within each system, 500 times.**
- **Form does not persist:** corr(last-K sum, next-K sum) K=10: breakout +0.09, judas +0.01,
  MM −0.00; K=20: +0.07 / −0.22 / −0.23. By pair: −0.06..+0.10 (NZD +0.24 on 60 trades).
- Every pause / half / MA rule earns LESS than always-on in every half (−1% to −14%) and mostly
  loses to random de-weighting. PF-rule gains (+6..+17%) come from the 1.25x upsizing, not
  timing (beats random 8-15% IS, 0-9% 2026). Contrarian: +0..+4%, inconsistent vs random.
- Conclusion: the systems' losing stretches are not predictable from their own recent results,
  so switching cannot add value; the protection comes from running them TOGETHER (weekly corr
  ~0). Re-test with gold/index trades added once P103/P104 dumps exist
  (`--dumps ... --group pair`).

## 📈 P104 — US indices as another system + a second live init crash (2026-10-14, RUNNING)

Arms `idx` (FX + SPXUSD/NSXUSD, `INDEX_AMD_MAX_RANGE_PCT=0.8`, `INDEX_MAX_TRADES_PER_DAY=3`),
`idx05` (`INDEX_SIZE_MULT=0.5`), `idxonly` (`TRADE_PAIRS="SPXUSD NSXUSD"`) × is/oos/full/y26 ->
`data/mm_golden_*_p104_*`. Backtest uses the AUTO index gate (DXY inverse + sibling; US30 ref is
not in HistData so it reads flat -> 2-of-3 im 0.75). Live default stays `INDEX_SEMI_AUTO_ONLY=1`.
`INDEX_LOT_UNITS=1` is provisional — check the Exness US500/US100 contract before trusting rand.

**Live bug found by the stub (same class as P98):** with `INDICES_ENABLED=1` every live check
raised `AttributeError: _day_idx_total`. An AST diff of `Backtester.__init__` vs
`LiveTrader.__init__` found six missing attrs (`_day_idx_total`, `_mm_day_dir/_range/_count`,
`_last_withdraw_date`, `_cur_loop_date`); all now initialised. Re-run that AST diff after any
`Backtester.__init__` change.

## 🥇 P103 — gold as a second system + how independent the current models are (2026-10-14, RUNNING)

**The book is ALREADY a multi-system.** Weekly P&L correlation (p93 full dump, rand per 1 lot so
sizing growth is removed): judas vs breakout −0.05, judas vs MM −0.05, breakout vs MM −0.10;
pairs EU/GU 0.10, EU/NZ 0.12, GU/NZ −0.08. P&L share: breakout R80.8k, judas R79.8k, MM R23.5k.
32% of trading days have >1 trade; on those, all trades lose together on 25% of days. So the
"three pairs = one dollar bet" description (P101 notes) is true of the GATE (every model reads
DXY), not of realised P&L — the models' weekly results are uncorrelated.

**Gold was built 2026-08-09** (`GOLD_ENABLED`, `_is_point_instrument`, DXY + XAGUSD + AUDUSD
2-of-3 gate, structural M5 stop, 100-oz contract, `GOLD_MIN_IMSCORE`, `GOLD_SIZE_MULT`) on the
pre-MM engine: first clean run 167 trades PF 3.71 / 2.95 / 3.49 (full/IS/OOS), MaxDD full −15.67%,
OOS −20%; the tightened im 1.0 gate was never re-run. Now re-run on the current p93 engine
(gold path driven through the live stub first: no exceptions). Arms: `gold` (im 1.0),
`gold075`, `gold05` (GOLD_SIZE_MULT 0.5), `goldonly` (TRADE_PAIRS=XAUUSD) × is/oos/full/y26 ->
`data/mm_golden_*_p103_*`. Workflow now fetches XAUUSD + XAGUSD. **Small-account caveat:** the
broker min lot is 0.01 = 1 oz, so a $10 structural stop = ~R185, 18% of R1,000 — gold cannot be
sized properly until the account is several thousand rand; read `risk_cap_skip` on every arm.
Indices (US500/US100, `INDICES_ENABLED`, `INDEX_SEMI_AUTO_ONLY=1`) are also built; untested on
the current engine; US30 confirmer is not in HistData.

## 🏆 P101 — what the Robbins winners do, mapped onto this book (2026-10-14, RUNNING)

Research (secondary sources only; official standings page unreachable): forex-division winners
include Misino 2021 +405.5% (automated, Unger mentee, paused systems once leading; no rules
published), Magala 2023/24 (rules-based currency strength FOTSI + EMA pullbacks + ATR stops),
Perdices 2025 +600.9% (discretionary, almost all GOLD, trend pullback + RSI, adds to winners),
Pareschi 2017 (COT + macro, discretionary), Smolen 2019/20 (unpublished). Recurring practices:
currency strength / intermarket (we have: DXY x EURGBP), trend-pullback entries (we have),
adding to winners (we have: pyramids P21/P22), several systems/markets (we DON'T: 3 pairs =
one dollar bet), gold in the book (we DON'T). None publish drawdown or a verified record.

Year-by-year check of p93 (full + 2026 dumps), trades / WR / PF: 2022 219/42%/3.47,
2023 205/42%/2.98, 2024 225/45%/4.18, 2025 227/44%/3.92, 2026 131/37%/1.90. Judas, breakout and
MM each PF > 1 in every year; 2026 is the weakest year for every model.

Arms (default off, `_compressed_bar` / `_extreme_vol`, completed bars, fixture-verified):
`COMPRESS_MULT=1.25` with `COMPRESS_TF` 240T (`cmp4`) / D (`cmpd`) — Unger's coil filter as a
breakout size-up, body < `COMPRESS_BODY_FRAC` 0.5 x range; `VOLX_MULT=0.75` when the last daily
range > `VOLX_RATIO` 1.8 (`volx`) / 1.5 (`volx15`) x the 20-day mean — Serafini's volatility
lesson as a size-down. Counters `compress_sized`, `volx_sized`. × is/oos/full/y26 ->
`data/mm_golden_*_p101_*`. Control = p93 anchors.

**P101 RESULT (RAN 2026-10-14) — 🔴 both RED; keep off.** Withdrawn R k (IS / OOS / full),
2026 P&L, risk_cap_skip full:
p93 60.8 / 85.0 / 176.0, +R3,596, 181 · cmp4 53.3 / 84.1 / 159.2, +R2,296, 299 ·
cmpd 52.5 / 84.3 / 167.3, +R2,284, 257 · volx 58.6 / 84.1 / 174.4, +R3,548, 165 ·
volx15 59.6 / 79.0 / 168.8, +R3,493, 150. The compression 1.25x converts into risk-cap SKIPS
(181 -> 299, the P70 ARM-1 shape) and cuts money; the volatility 0.75x barely fires (63-113
trades) and costs R1.6-7k.

## 🔧 P98 — LIVE ENGINE: base-strategy crash fixed + MM channel ported (2026-10-09)

**Critical live bug found and fixed.** `LiveTrader` (live/run_live.py) inherits all signal code
but never calls `Backtester.__init__`, and P45/P47 added state there that the live class never
got: `_narrative_ctx` (P47, 2026-09-05) and `_session_range_cache` (P45). Every base setup that
reached the narrative score raised `AttributeError` inside `_maybe_open` — caught by the run
loop's catch-all, so **the live bot could not open a base trade at all from 2026-09-05 until this
fix**, and the rest of that cycle (heartbeat etc.) was skipped. Fixed by initialising the missing
state in `LiveTrader.__init__` (list kept in step with `Backtester.__init__`).

**How it was found:** `live/test_live_stub.py` — replaces `live.mt5_connector` with an in-memory
fake (random-walk M1 for every symbol, any timeframe, orders always fill), builds `LiveTrader`
and walks the real `_run_once` loop bar by bar, then calls the MM helpers directly. Before the
fix: 3/3 setups crashed. After: clean, a base order is sent. **Run it after any change to
Backtester.__init__ or the live class:** `python -m live.test_live_stub --days 4`.

**MM channel in the live loop (MM_PRESET p93):** `_run_once` now calls `_mm_golden_entry` after
`_maybe_open` finds nothing, exactly as `Backtester.run` does. `MM_LIVE_ENABLED=1` (default; 0 =
base only). Three live-specific pieces:
1. **UDXUSD** — brokers do not carry the Dollar Index; the backtest reads HistData's real one.
   `_synthetic_dxy_bars` builds it bar-by-bar from the six ICE constituents (same formula,
   aligned on bar time, per-minute cache). Without it the quadrant read DXY flat and MM never fired.
2. **Forming bar** — `mt.get_bars` drops the forming bar; the backtest MM code slices `[:-1]` to
   mean "completed", which needs the forming bar present. MM reads use `include_forming=True`
   (the live forming bar holds only data so far — no lookahead). Base-strategy reads unchanged.
3. Orders via the shared `_place_new_position` (comment `ict_mm`); the Telegram `/bias` /
   `/levels` filter applies to MM setups too. Management = the existing `_trail_stops` (BE +10,
   lock +20, milestone) — the same as p93's MM exits.

Verified on the fake feed: MM gates run end to end with synthetic DXY (quadrants 1a/1b/2a/2b
all reached), a forced MM setup sends one `ict_mm` order, `/bias` blocks it, forming-bar mode is
on only inside the call. Backtest untouched (no backtest.py change).

**Known live-vs-backtest gaps NOT fixed here (affect the base strategy, pre-existing):**
`_get_weekly_amd` returns None and `_session_range_amd` / `_prev_session_range` find no data live
(they read backtest-only frames), so live skips the P45 session-range fallback and weekly-AMD
conviction; base reads that slice `[:-1]` drop one extra closed candle live. **Smoke-test on the
Exness DEMO before funding.**

## 🚨 DEFAULT UPDATED AGAIN (2026-10-08, trader's decision) — `MM_PRESET=p93`

`p93` = `p92` + the pair's own M1 trigger must break the swing that caused the impulse (P93b,
`MM_GOLDEN_M1_MSS_DISP=1`). **Expected anchor (from the P93b `disp` run): 876 trades / PF 3.64 /
MaxDD −15.66% / R176.0k withdrawn (IS R60.8k, OOS R85.0k).** The P94 `p93` control arm must
reproduce this exactly. `MM_PRESET=p92` and `MM_PRESET=base` still reproduce their anchors.

**P94 RESULT (RAN 2026-10-08) — break-even at halfway: more money, does NOT fix the 2024-25 drawdown.**
Controls exact: p93 876 / R176,034 (new default confirmed); base 736 / R132,020.

| run | book trades | MM PF IS/OOS | withdrawn IS / OOS / full | DD full / OOS |
|---|---|---|---|---|
| p93 (default) | 876 | 1.82 / 1.93 | 60.8 / 85.0 / 176.0 | −15.66 / −9.87 |
| h1be50 (H1 Judas target + BE at 50%) | 880 | 1.59 / 2.67 | 62.2 / **97.0** / **188.6** | −15.59 / **−20.29** |
| be50 (normal target + BE at 50%) | 851 | 1.69 / 2.78 | 63.4 / 91.8 / 184.3 | −15.59 / **−22.07** |

MM exits IS / OOS: p93 full losses 38 / 28, BE exits 11 / 11, target hits 13 / 5; h1be50 46 / 36,
5 / 16, 21 / 24. More targets reached, more full losses (avg R−357..−372 vs R−309..−337). The
OOS drawdown is the same Apr-May 2024 cluster as P93c. Best total of any variant (R188.6k), but
the risk trade-off is unchanged: managed exits keep OOS DD ~−10%, any fixed/late-BE exit ~−20%.

### P95 — SMT the trader's way: top-down, anchored on the swing that attacked the zone (BUILT 2026-10-08, RUNNING)

Trader (2026-10-08): SMT starts on the bigger TF and goes lower; "the last swing that attacked the
liquidity zone is the key factor to start hunting the SMT, watching the next swings that form";
**M1 is for entries only, not for deciding which trade to take.** `_htf_smt_anchor`: D -> H4 -> H1
-> M15 (`MM_GOLDEN_HSMT_TFS`), completed bars only; anchor = the traded pair's DEEPEST 3-bar swing
(long: low) inside the zone (union of rung zone + IFVG zone, ±5 pips); after it, EU / GU / DXY each
"took it" if their extreme after the anchor beat their own extreme at the anchor (DXY inverse);
SMT = 1-2 of 3 took it; first TF that fires wins. Column `htf_smt_tf` (e.g. `60T:sister`, or
`no_anchor` / `no_div`); counters `mm_golden_hsmt_<tf|why>`, `_blocked`. `MM_GOLDEN_HSMT`: 1 record,
2 require (with `MM_GOLDEN_OB_SMT_REQUIRED=0` to replace the old check). Fixture-verified
(sister-only took -> fires on 60T; all three / none took -> no_div; no swing in zone -> no_anchor).
Loops: `p93` (control 876 / R176.0k), `hsmt1` (record only, must = p93), `hsmt2` (new SMT replaces
old), `nosmt` (old SMT gate off, nothing instead) -> `data/mm_golden_*_p95_*`.

**P95 RESULT (RAN 2026-10-08) — 🔴 the new anchored SMT as a requirement loses money; removing SMT
altogether also loses money; the OLD any-rung EU/GU gate stays.** Controls exact: `p93` 876 /
R176,034; `hsmt1` (record only) byte-identical to it.

| run | book trades | MM IS/OOS | MM PF IS/OOS | withdrawn IS / OOS / full | DD full / OOS |
|---|---|---|---|---|---|
| p93 (old SMT gate, default) | 876 | 70 / 64 | 1.82 / 1.93 | 60.8 / 85.0 / 176.0 | −15.66 / −9.87 |
| hsmt2 (new SMT replaces old) | 815 | 47 / 46 | 1.63 / 1.64 | 50.5 / 72.4 / 154.3 | −15.66 / −17.7 |
| nosmt (no SMT at all) | 881 | 74 / 76 | 1.83 / 1.37 | 57.0 / 77.2 / 162.4 | −15.66 / −14.08 |

- Removing the old gate adds 22 MM trades (143 -> 165 full) and costs R13.6k, nearly all OOS (PF 1.93 -> 1.37, OOS DD
  −9.87 -> −14.08): the old gate is filtering real junk.
- The new gate cuts MM to 103 (full) and loses R21.7k. Full-run anchor reads: no_div 2,884, 60T 1,742,
  15T 1,141, 240T 992, D 478, no_anchor 88 — it says "no SMT" on most setups.
- Per rung, record-only on actual MM trades (n / WR / PF, IS | OOS): 15T 15/33%/2.10 | 12/33%/0.65;
  240T 7/43%/3.67 | 5/40%/1.34; 60T 19/21%/0.83 | 15/60%/3.27; D 3/100% | 3/33%/16.9;
  no_div 26/23%/1.59 | 28/32%/2.14. No rung is consistent across halves; cells n = 3-28.
- ⚠️ Caveat on the old gate's value: it reads the FORMING bar on D/H4 (see the next section), so part
  of its +R13.6k could be lookahead. Untested: the old gate on completed bars only.

### P96 — three SMT follow-ups to P95 (BUILT 2026-10-08, RUNNING)

All default no-op. (1) `MM_GOLDEN_OB_SMT_CLOSED=1` — the existing any-rung EU/GU SMT gate
(`_htf_pair_smt`) drops the still-forming bar, so the D/H4 rungs cannot see the rest of the day:
tests whether the old gate's +R13.6k is real or lookahead. (2) `MM_GOLDEN_OB_SMT_DXY=1` — the same
gate reads EU / GU / DXY three-way (`_smt3_took`: per instrument, did the recent half of the last
20 bars run the prior half's extreme; SMT = 1-2 of 3; rungs with no DXY series, i.e. M30, fall back
to the two-pair test). (3) `MM_GOLDEN_HSMT=1 MM_GOLDEN_HSMT_MULT=1.25` — old gate kept, the P95
anchored top-down SMT sizes MM trades 1.25× (R3k floor) instead of filtering; counter
`mm_golden_hsmt_sized`. New counter `mm_golden_smt_rung_<tf>` records WHICH rung the old gate fired
on. `_smt3_took` fixture-verified (1 of 3 / all 3 / none / short). Loops: `p93` control (876 /
R176,034), `closed`, `dxy3`, `closeddxy3`, `hsize` -> `data/mm_golden_*_p96_*`.

**P96 RESULT (RAN 2026-10-08) — none beats p93; the old SMT gate's value is mostly REAL (not
lookahead); keep p93.** Control exact (876 / R176,034).

| run | book trades | MM IS/OOS | MM PF IS/OOS | withdrawn IS / OOS / full | DD full / OOS |
|---|---|---|---|---|---|
| p93 (default) | 876 | 70 / 64 | 1.82 / 1.93 | 60.8 / 85.0 / 176.0 | −15.66 / −9.87 |
| closed (old gate, closed bars) | 861 | 67 / 65 | **1.91 / 2.07** | 61.9 / 74.1 / 165.1 | −16.42 / −13.65 |
| dxy3 (old gate + DXY) | 870 | 70 / 69 | 1.81 / 1.79 | 60.7 / 80.9 / 169.9 | −15.66 / −13.64 |
| closeddxy3 | 877 | 69 / 70 | 1.90 / 1.80 | 61.8 / 83.2 / 172.1 | −15.66 / −13.63 |
| hsize (anchored SMT 1.25× size) | 845 | 60 / 60 | 1.51 / 1.99 | 54.7 / 71.6 / 156.8 | −15.66 / −9.88 |

- **closed**: removing the forming bar did NOT weaken the gate — MM count unchanged (143) and MM PF
  went UP in both halves. So the old gate's edge is real. The money fell (OOS −R10.9k) through a
  path effect, not MM quality: MM P&L OOS +R1.5k, base P&L −R12.5k — a different MM sequence pushed
  the account into the drawdown breaker more often (`drawdown_halt` bar-checks 1,906 -> 3,720,
  `daily_loss_halt` 453 -> 696), which blocked ~25 profitable base trades. Same P8/P10 lesson: the
  compounding path, not the bucket, decides the money.
- **dxy3 / closeddxy3**: adding DXY lets more setups through (`mm_golden_no_smt` 2,739 -> 1,782 /
  1,666) and the extra ones are weaker OOS (PF 1.93 -> 1.79/1.80). Not an improvement.
- **hsize**: 1.25× on 130 anchored-SMT trades converted into skips (`risk_cap_skip` 181 -> 211, MM
  143 -> 128) and lost R19.3k; IS MM PF 1.51. The P70 ARM-1 failure shape again.
- Where the old gate passes (full p93, counts are gate CHECKS not trades): D 2,045, H4 1,609,
  H1 1,521, M15 1,287, M5 1,090, M1 886 — it is mostly a Daily/H4/H1 read already.

### P97 — MM exits by session clock and news calendar + news/session target-reach study (BUILT 2026-10-08, RUNNING)

Trader asked for option 1 (MM exits) with news impact on target reach, news + session, going
back as far as possible, "even if it's just for this year". **Data limit, stated plainly:** the
news calendar (`data/news_events.csv`) holds 354 events 2022-2026, ~6 per month (Critical
NFP/CPI/FOMC 160, High 79, Medium 115) — no earlier history in the repo. So news can be studied
2022-25 plus 2026; the workflow now also downloads **2026 Jan-Sep** (arm `y26`) as a this-year test.

**Study (`scripts/news_session_reach.py`, selftest ok; `data/news_session_report.md` on the
P94 dumps):** per trade, highest-impact news released while open, minutes from entry to the next
event, session, entry hour; target %, full-loss %, WR, PF, median MFE by half. First read:
**only 1 of 143 (p93) and 6 of 156 (h1be50) MM trades had any news release while open** — the
entry gate already blocks ±15 min of Medium/Critical news and the calendar is thin, so news
cannot explain the MM drawdown. Session: NY beats London for MM in OOS (p93 PF 3.02 vs 1.34;
h1be50 3.88 vs 1.48) but not IS (2.00 vs 1.62; 1.23 vs 2.12). 03:00 ET entries weakest OOS.
h1be50 losers: 19 had MFE > 20 pips and 20 were held 2h+ (p93: 5 and 7) — the extra damage of
break-even-at-halfway is long-held trades that went well in favour and came all the way back.

**Engine exits (`_mm_time_exit`, MM trades only, default off, fixture-verified):**
`MM_GOLDEN_SESSION_EXIT` 1 = stop to entry if in profit once the entry session is over (London
trades 08:00 ET, NY trades 12:00 ET; `MM_GOLDEN_SESS_END_LONDON/_NY`), 2 = close at market;
`MM_GOLDEN_NEWS_EXIT` 1/2 = same when a High-impact event (incl. NFP/CPI/FOMC) is due within
`MM_GOLDEN_NEWS_EXIT_MIN` (15). Counters `mm_exit_session/_news/_be/_closed`; exit reason
`time_exit`. Loops: `p93`, `h1be50`, `h1be50sbe`, `h1be50scl`, `h1be50nws` × is/oos/full/y26 ->
`data/mm_golden_*_p97_*` (+ `_news_report.md` per run).

**P97 RESULT (RAN 2026-10-08) — no exit rule fixes the 2024-25 drawdown; 2026 Jan-Sep is the
first this-year test.** Controls exact: p93 876 / R176,034; h1be50 880 / R188.6k.

| run | MM IS/OOS | MM PF IS/OOS | withdrawn IS / OOS / full | DD full / OOS | 2026 P&L / DD / MM n, PF |
|---|---|---|---|---|---|
| p93 (default) | 70 / 64 | 1.82 / 1.93 | 60.8 / 85.0 / 176.0 | −15.66 / −9.87 | +R3,596 / −19.37 / 15, 1.14 |
| h1be50 | 72 / 76 | 1.59 / 2.67 | 62.2 / 97.0 / 188.6 | −15.59 / −20.29 | +R4,391 / −28.0 / 16, 0.81 |
| h1be50sbe (BE at session end) | 72 / 76 | 1.46 / 2.83 | 60.1 / 97.8 / 187.2 | −15.59 / −20.29 | +R3,563 / −26.79 / 15, 1.22 |
| h1be50scl (close at session end) | 69 / 68 | 1.51 / 2.16 | 59.4 / 90.7 / 177.3 | −15.59 / −20.29 | +R5,367 / −27.52 / 15, 0.64 |
| h1be50nws (close before High news) | 72 / 76 | 1.57 / 2.99 | 62.2 / 100.3 / **191.0** | −15.59 / −20.29 | +R1,947 / −21.62 / 16, 1.39 |

- Session-end rules touched 18 MM trades in 4 years; news exit 5. None moves the OOS −20.29%
  (the Apr-May 2024 cluster). nws is the best total (+R2.4k over h1be50) off 5 trades — path noise
  as much as edge. Session close costs R11.3k.
- 2026 (R1,000 start, Jan-Sep, no withdrawals because equity never reached R6k): every version
  profitable (+195% to +537%), but the year is harder: base WR 36% (history ~44%), base target
  hits 10%. **The 2026 drawdown is the BASE strategy, not MM**: p93 trough −19.37%, 24 Jun ->
  20 Jul 2026, 10 trades, 9 losers, 0 MM. Only 15-16 MM trades in 9 months; MM PF 0.81-1.39 —
  far too few to judge.
- 2026 news/session read (`data/mm_golden_y26_p93_p97_news_report.md`): 0 of 15 MM trades had
  news while open; MM London 5 / PF 2.09, NY 10 / PF 0.45 — the reverse of 2024-25, n tiny.

### ⚠️ HOW SMT IS MEASURED TODAY (checked 2026-10-08, trader asked) — read before any SMT work

The MM channel ALREADY requires a bigger-timeframe SMT on every trade: `MM_GOLDEN_OB_SMT_REQUIRED=1`
(default) -> `_htf_pair_smt` (backtest.py ~4828), cascade `MM_SMT_TFS` = D, H4, H1, M30, M15, M5, M1,
**EURUSD vs GBPUSD only (no DXY)**, block-half method (`ict.smt.smt_divergence`, last
`MM_HTF_SMT_LOOKBACK`=20 bars of each TF, prior half vs recent half), passes if ANY rung shows it.
All MM trades carry `golden_smt=True` (P93b disp: 70 IS / 64 OOS). So "SMT on the bigger TF, M1 only
shifts" is roughly what runs now. Known gaps: (1) DXY not in it; (2) ANY rung incl. M5/M1 counts —
not top-down, and which rung fired is NOT recorded; (3) it reads the FORMING bar (`bars_up_to`, no
`[:-1]`) — on D1/H4 that is the forming-bar lookahead class (P67/P73); (4) not anchored to the
liquidity pool, just the last 20 bars at entry time. The M1-only SMT checks of P88/P90/P91/P92 were
ON TOP of this. Proposed next: record the rung, completed bars only, add DXY, test HTF-only (D/H4/H1/M15).

### P94 — MM break-even only at HALFWAY to target (BUILT 2026-10-08, RUNNING)

`MM_GOLDEN_BE_FRAC=0.5`: on MM trades the stop moves to entry only once price has covered 50%
of the distance to the target; no +10 BE, no +20 lock, no milestone trail. Aim: keep the extra
target hits of the fixed exit (P93c R184.3k) without its full-stop losses (OOS −20.29%).
Fixture: +15 of a 40-pip target leaves the stop; +21 moves it to entry; +25 stays at entry.
Loops: `p93` (new default control), `base` (736), `h1be50` (H1 Judas target + BE at halfway),
`be50` (normal target + BE at halfway) -> `data/mm_golden_*_p94_*`.

## 🚨 NEW DEFAULT BASELINE (2026-10-08, trader's decision) — MM channel ON via `MM_PRESET=p92`

`config.MM_PRESET` now defaults to **`p92`**: MM channel on + M1 structure shift (fresh 20 bars)
+ 2-of-3 key-swing shift on EURUSD / GBPUSD / DXY (P92). **The regression anchor is now
869 trades / WR 42.8% / PF 3.56 / MaxDD −15.66% / R167.1k withdrawn (full 4yr)**, IS 432 /
R60.5k, OOS 430 / R76.8k. `MM_PRESET=base` reproduces the OLD anchor (736 / 43.9% / 4.01 /
−13.24% / R132.0k) — every run must still be able to reproduce both. Individual env vars
override the preset. **Live note:** `live/run_live.py` calls only `_maybe_open`, never the MM
channel, so the live/MT5 path is unchanged by this default — porting MM to live is separate.
**Reporting rule from the trader (2026-10-08): explain findings thoroughly and plainly — what
was measured, how, what each number means, what it does and does not show. Short summaries
with my own conclusions were not enough.**

## 🧭 SESSION HANDOFF — READ FIRST (updated 2026-10-07)

**Where the MM model stands (all default OFF; base 736 / 43.9% / 4.01 / −13.24% untouched):**
- P81 fixed 3 bugs that blocked the MM channel (IFVG inversion slicing, live scanner slice,
  OB equilibrium forming-bar lookahead). MM went from 1 trade/4yr to 240.
- P82 opposing-liquidity target: RED. MM trades only travel ~10 pips; target irrelevant.
- **P83 M1 structure shift (`MM_GOLDEN_M1_MSS=1`): BEST MM VARIANT.** MM PF 1.41 IS / 1.71 OOS;
  withdrawn full R148.6k vs base R132.0k; MaxDD −15.59% (all in 2022). Decision pending with
  trader: ship P83 as new baseline (842 / 42.5% / 3.33 / −15.59%) or test wider stop first.
- P84 H4/H1/M15 FVG/IFVG/OB reaction vs mirror control: RED all 9 cells (zone alone = no edge).
- P85 shadow study of trades the M1 gate skips: mostly bad fills (−1.6R / −28.6R). Reasons:
  blew_through 97 (46%), no_break 33, stale 29, no_swing 27 (worst), no_touch 26.
- P86 "keep watching" arm: RED in full engine — late entries weak AND they displace the good
  immediate M1 entries via daily cap / one-pair slot.

**Trader's current ask (2026-10-07):** keep QUANTITY high while filtering quality. Proposed
exception: an HTF (H1/H4) IFVG — once price has CLOSED halfway into it (its 50% / CE), let M1
market structure decide the entry. Build "different loops" (variants) and test in the FULL
engine (killzones, news, breakers, caps, quadrant all on). This is P87 below.

**How runs work:** this container cannot reach HistData. Push a workflow change; GitHub's
runner downloads data, runs, commits `data/mm_golden_<arm>_<mode>_*` back to this branch.
Workflow: `.github/workflows/mm-golden-isoos.yml` (matrix arm × mode). Always include a
control arm that must reproduce the previous numbers exactly.

**Trader preferences:** plain explanations, no jargon; never close a line of research early;
full-engine tests only; drawdown 15-30% acceptable if the strategy is sound.

## ⚠️ WORKING AGREEMENT — surgical edits only (agreed 2026-09-09)

**The algorithm as it stands is correct and validated. Do not rebuild it.**
Baseline: 736 trades / WR 43.9% / PF 4.01 / MaxDD -13.24% / R132k withdrawn.
Any change whose default run does not reproduce that exactly is a regression,
regardless of how good its own numbers look.

### Three independent models contribute trades

| Model | Entry | Status |
|---|---|---|
| **ICT 2022** (Judas reversal + breakout continuation) | FVG / OB / breaker after AMD sweep | shipped, the workhorse |
| **CRT** (Candlestick Range Theory / Turtle Soup) | H4-CRT sizing lever, P19 | shipped |
| **MM model** (Market Maker) | IFVG after a tag on liquidity | in development |

Because the first two produce trades on their own, **MM-model work must not move
the account's overall drawdown much.** If a change to the MM model swings MaxDD by
several points, it is not an MM change — it is a change to something shared.

### The rule that was broken, and must not be again

**Never modify the shared intermarket gate to serve the MM model.** DXY bias,
EURGBP bias, `htf_bias`, `_sym_bias`, `_dxy_bias`, the MSS 2-of-3 threshold and
`resolve_pair_direction` are read by EVERY trade in the base strategy. The MM model
is a SEPARATE channel and belongs in `_mm_golden_entry` / `_mm_standalone`, measured
against an untouched baseline.

On 2026-09-08/09 the bias reader was swapped three times (BOS latch, dealing range,
in-range FVG lean) in an attempt to improve the MM channel. Each swap rewrote the
core gate, so no result could be attributed to the MM idea or to the rewrite. Costs:
MaxDD -26.84%, then -19.36%, then WR 15.2% / MaxDD -51.99%. All reverted; every flag
is default OFF. See "Failed approaches" below before proposing any of it again.

### `bars_up_to` / `_dxy_bias` — check for subclass overrides FIRST

`HistdataBacktester` (run_backtest_histdata.py:96) **overrides `_dxy_bias`** and calls
`htf_bias` directly on real UDXUSD. Four consecutive builds edited
`Backtester._dxy_bias` in backtest.py and none of them ever executed in a backtest.
The tell was visible and misread for hours: `eurgbp_flat` responded to changes
(444 -> 85) while `dxy_flat` never moved off ~78% across three different readers,
because `_sym_bias` is NOT overridden and `_dxy_bias` is.

**Before editing any base-class method, grep run_backtest_histdata.py for an
override of it.** Also note `_dxy_bars` and `_dxy_bias_1h` are overridden there.

### The model, as the trader describes it

1. **AMD predicts direction.** Knowing where the algo is in the cycle is step one.
2. **Market structure** is the consolidation zone: ITH/ITL and STH/STL on the sides,
   with FVGs and IFVGs forming inside the range. Bias determines which side it goes.
3. **FVG and IFVG are DIFFERENT MODELS**, not two spellings of one PD array:
   - **FVG** — ICT 2022 continuation WITH the trend, taken after a confirmed reversal
     (a body close through the IFVG, or an MSS when there is no FVG).
   - **IFVG** — the Market Maker model, a combination of both, entered after a **tag
     on liquidity**.
   Only their ORDER of formation is uninformative. Their ROLES are distinct.
4. **Price is fractal** — the same dealing-range / OB / gap structure reads identically
   on D1, H4, H1, M15 and M5. Read top-down; step down a timeframe when a rung is flat.
   The rung that fires sets how far the target sits.
5. **DXY leads direction, EURGBP confirms strength.** Whichever pair shows the MM model
   alongside the dollar is the one likely to move; EURGBP confirms whether it really will.

### 🎯 THE FOUR TRUE MM GOLDEN CONDITIONS (definitive, 2026-09-09)

**The MM model activates ONLY in these four cases. Nothing else.**

| DXY | EURGBP | Trade | Scenario |
|---|---|---|---|
| UP | UP | **SELL GBPUSD** | 1a — sell the weaker |
| UP | DOWN | **SELL EURUSD** | 1b — sell the weaker |
| DOWN | DOWN | **BUY GBPUSD** | 2b — buy the stronger |
| DOWN | UP | **BUY EURUSD** | 2a — buy the stronger |
| either FLAT | | **no MM setup** | — |

DXY and EURGBP jointly select BOTH the pair AND the direction. This is not the
old "golden rule" (EURUSD long / GBPUSD short only) — **EURUSD SHORT and GBPUSD
LONG are valid** when the cross says so. These map exactly onto the existing ICT
scenario table, so the MM channel and the base cheat-sheet agree on pair selection.

On a DXY-down + EURGBP-down day the MM model should be breaking IFVGs and
respecting them with buy signals on GBPUSD — that is the model activating, and the
absence of those signals is what tells you the condition is not really present.

**The MM ENTRY sequence (P59) — the quadrant picks the pair, the IFVG is the trigger:**
1. consolidation (dealing range / market structure)
2. an FVG sits just ABOVE or BELOW that range — not necessarily inside it
3. price closes through the gap, **inverting it into an IFVG**
4. price returns **INSIDE the IFVG** → that is the entry moment
5. the quadrant says which pair actually breaks and moves — quadrant reads 1a, so
   watch GBPUSD respecting its IFVGs/FVGs

**Worked example — GBPUSD sell, 9 Sep 2026 (user charts, quadrant 1a):** EURGBP
bullish + DXY bullish -> sell GBPUSD, exactly the 1a row of the table above. The
setup then read, in order: an **H1 order block that took out a prior high from
the past** (a liquidity raid), **displacement away from it leaving an FVG**, and
that gap later inverting into the IFVG which price reached and passed. This is
the full sequence in one chart — quadrant picks the pair, the raided HTF block is
the zone, the displacement FVG becomes the IFVG.

**P63 — the block must have RAIDED liquidity.** `detect_order_blocks` already
requires the displacement + imbalance (Ep 18 `_has_fvg_between`), but only asks
that the displacement candle close beyond the OB candle's OWN high/low — far
weaker than running a prior swing. `_ob_raided_liquidity` adds the missing half.
**TWO things count as the pool, because price is fractal:**

1. **A prior swing** — a sell block exceeded a prior swing HIGH, a buy block ran a
   prior swing LOW. **The swing may be from the current day OR from previous
   days**, so the lookback is sized PER TIMEFRAME to span several days on every
   rung (`MM_GOLDEN_OB_RAID_LOOKBACK_TF`: D 90 / H4 120 / H1 240 / M15 480). A
   flat 60 bars was wrong — on H1 that is 2.5 days and on M15 only 15 hours, so
   pools from previous days were invisible.
2. **A visited BIGGER-timeframe FVG** — the high and low of an HTF gap read as a
   swing high and low one timeframe down, so reaching into one IS an attack on a
   swing. A sell block qualifies when it pushed UP into a gap above it; a buy
   block when it pushed DOWN into a gap below (`MM_GOLDEN_OB_RAID_HTF` maps each
   OB timeframe to the rungs above it). The direction constraint also means a
   block can never qualify on the gap its OWN displacement created — that gap is
   always on the far side.

`min_gap` (3 bars) keeps the swing reference genuinely in the past rather than
part of the same leg. Applied in `_golden_ob_pairing`, which steps DOWN a
timeframe when a rung's blocks have not raided. Config
`MM_GOLDEN_OB_RAID_REQUIRED=1`. Counter `mm_golden_ob_no_raid`.

**⚠️ The gate counter dict is `self.gate` — NOT `self.gate_counts`.** P63 shipped
with `self.gate_counts[...]`, an attribute that does not exist on the class.
Subscript-assigning a missing attribute evaluates the attribute FIRST, so this
raises `AttributeError` — the IS run would have crashed on the first block that
failed the raid check. Caught by a static audit before the run, not by the run.
Third plumbing bug of this shape in the project (after the `_dxy_bias` override
and the P47/P48 close-record whitelist): **new code that only writes a counter or
a column is never exercised by `py_compile` or by a unit test of the pure logic.**
Drive the actual call path on a stub, or grep that the name exists elsewhere in
the file, before spending a run on it.

**⚠️ NO IFVG = NO MM MODEL (P61, definitive 2026-09-09).** The inverted gap is
the model's PRECONDITION, not merely one entry option, and it is one of the
major influences on WHICH pair is taken: the DXY x EURGBP quadrant names a
pair, and that pair must ALSO be showing an IFVG inverted our way and belonging
to the consolidation. If it isn't, the MM model is not active — no trade, no
fallback. `_mm_ifvg_present` (existence only, price need NOT be inside it yet)
runs before the ladder; counter `mm_golden_no_ifvg`, and
`mm_golden_ifvg_zone_<tf>` says which rung the qualifying gap lives on.

Presence is separate from FILL. Once the model is live, where we get filled is
the ladder below — the fill may land at the order block without price ever
re-entering the gap.

**The entry is a LADDER, not a set of gates (P60, corrected 2026-09-09).** The
M15 retracement is a retest of the original consolidation, which CONTAINS the
order block or IS the order block. The block is the first choice — but price
does not always retrace far enough to reach it. These are STAGES of one
sequence:

| Stage | Rung | When it takes over |
|---|---|---|
| 1 | **OB** (`_ob_retrace_trigger`) | price returned INTO the block |
| 2 | **IFVG** (`_mm_ifvg_entry`) | price left / never reached the block |
| 3 | **FVG** (`_mm_fvg_entry`) | a gap running our way — inside the IFVG or not |
| 3 | **OB2** (`_mm_ob_in_zone`) | a second block housed inside the IFVG |

**The IFVG HOUSES PD arrays (P62).** An FVG can sit inside the IFVG, and so can
a second order block — which of the two you call it makes no difference to the
entry. So the FVG rung does NOT exclude inverted gaps (that exclusion was
wrong), and a PD array qualifies when it belongs to the consolidation OR is
housed in the IFVG zone. Stages 2/3 are labelling for the analytics, not a
hierarchy of validity; the only real hierarchy is that the original order block
is the first place we look.

P59 briefly made the IFVG a second hard gate ON TOP of the OB retrace, so a
setup had to satisfy two stages of one sequence simultaneously. Fixed in P60:
a failed OB retrace falls THROUGH to the next rung. Every rung still requires
price INSIDE a zone (entering on the sweep leg stays excluded), and a gap only
qualifies when it belongs to the consolidation being retested — inside the
dealing range or within `MM_GOLDEN_IFVG_ADJ_PIPS` (20) of it.

`_mm_gap_entry` shares the scan across stages 2 and 3 (60T→15T→5T cascade);
stage 3 excludes inverted gaps (those ARE stage 2), mitigated gaps, and gaps
pointing the wrong way. Column `mm_pd_stage` + report table "MM entry stage —
PD-array ladder (P60)" split stage × timeframe, so which rung actually pays is
measurable. `MM_GOLDEN_IFVG_ENTRY=0` restores the pre-P59 single-rung
behaviour for A/B.

**Implemented:** `_mm_quadrant(t)` + `_MM_QUADRANT` in backtest.py (P58).
`MM_GOLDEN_QUADRANT=1` (default; unreachable while `MM_GOLDEN_ENABLED=0`).
Both instruments are read LOCALLY via `_dealing_range_cascade` — the shared
intermarket gate is NOT touched, per the working agreement above.

**Instrumentation (built for "where do these conditions fail?"):**
`mm_quad_1a` / `1b` / `2b` / `2a` (how often each condition occurs),
`mm_quad_none_dxy_flat`, `mm_quad_none_eurgbp_flat`, `mm_quad_other_pair`,
`mm_quad_selected`. Column `mm_scenario` on every trade splits WR/PF per quadrant.

**Still to do:** run IS and OOS with `MM_GOLDEN_ENABLED=1 MM_GOLDEN_QUADRANT=1`
and read the quadrant counters — specifically whether 1b/2b (the newly reachable
half) fire at all, and whether dxy_flat or eurgbp_flat is the dominant blocker.

### P64 — Dollar REVERSAL day on DXY H1 (BUILT 2026-09-10, analytics-only)

**The gap it fills.** DXY H1 structure was ALREADY read — `_structure_conviction`
classifies UDXUSD with the Ep-12 fractal on W/D/H4/H1 (`_DXY_MSTRUCT_TFS`) and
records `dxy_mstruct_align` / `dxy_mstruct_sweep` (both correctly plumbed to the
report). But `dxy_mstruct_sweep` uses `is_minor_sweep`, whose contract is
explicit: it returns **False the moment the intermediate level actually breaks**,
"that would be a real structural shift, not a minor sweep." So the existing read
captures CONTINUATION Judas swings only, and a dollar reversal day — DXY driving
THROUGH a prior ITL, taking the sell-side, and closing back above it — is the
exact complement of what was detected. Verified on a fixture: on the setup where
`_dxy_reversal_day` returns +1, `is_minor_sweep` returns False.

**`_dxy_reversal_day(t)`** — finds the most recent SWEPT intermediate swing,
checks the sweep is fresh (per-TF horizon: 24 H1 bars = one day, 5 D1 bars = a
week), and requires price to have CLOSED BACK through the level. Returns
`(+1/-1/0, tf, level)`: **+1 = dollar reversed UP** (swept an ITL, reclaimed →
pairs down), **-1 = dollar reversed DOWN** (swept an ITH → pairs up). H1 first —
the trader's timeframe for DAILY dollar structure — then D1 for the weekly-scale
version. Config `DXY_REV_ENABLED=1`, `DXY_REV_TFS="60T,D"`,
`DXY_REV_LOOKBACK_TF={"60T":24,"D":5}`.

**Analytics only — gates nothing.** Columns `dxy_rev_day` / `dxy_rev_tf`, written
on the open side and in BOTH `_close_leg` whitelists plus the mm_golden default
block (asserted 4 occurrences end-to-end). Report table "Dollar reversal day
(P64)" splits WR/PF by direction x timeframe, and — the question that matters —
**with-the-reversal vs against-it** (dollar up implies pairs down, so agreement is
`direction == -dxy_rev_day`).

**Day-of-week: NOT related.** P47's weekly profile reads `weekly_amd_dir` from the
TRADED PAIR, never from DXY, and that factor measured RED (PF inverts OOS).
Dollar reversal days are not recorded against the DOW bias anywhere.

### P65 — Triple liquidity raid study (MEASURED 2026-09-10) — 🔴 RED, no edge

**What:** EURUSD + GBPUSD take HIGHS while DXY takes LOWS (and the mirror), then
structure shifts and price reverses. Measured on RAW H1 price via
`scripts/triple_sweep_study.py`, independent of the strategy's entries, with the
control that decides the question: a SINGLE-pair raid where the trio did NOT
align. Coverage IS 9,682 / OOS 10,804 bars; 1,541 short trios, 1,504 long trios.

| | triple IS | single IS | triple OOS | single OOS |
|---|---|---|---|---|
| short | 52.3% | 50.6% | 50.5% | 49.1% |
| long | 48.7% | 47.8% | 51.7% | 52.3% |

**Everything is ~50%.** Every bucket, both directions, both splits, 47.5-52.3%.
The short lift (+1.7pp IS / +1.4pp OOS) is inside the ±1.9pp standard error of a
difference at n≈1,400; the long side flips sign. **Excursions are symmetric**
(medFav vs medAdv 48.6/41.3, 32.8/32.3, 43.6/44.9, 35.6/31.4) — no asymmetry to
trade. `trip+MSS` is no better than anything else, and a trio makes a structure
shift no more likely than a lone sweep (MSS ~40% vs ~43%).

**Why:** 1,541 trios over 4 years is ~1.5/day. A three-way H1 raid is not a rare
institutional fingerprint — it is what the dollar complex does most days,
mechanically, BECAUSE the pairs are inverse to DXY. The "triple confirmation" is
one event counted three times. Same landing as P39/P47/P48: real phenomenon, no
orthogonal edge. **Nothing shipped.**

**⚠️ Two bugs of mine invalidated the first two runs — both instructive:**

1. **Circular trip+MSS (P65c).** `mss_after` used the SAME 24-bar horizon the
   excursion was measured over, so "structure shifted our way" and "price moved
   our way" were the same statement — a 100-pip favourable move has necessarily
   broken the prior swing. The bucket scored 100% (short) / 83% (long) by
   construction. Fixed: the shift must confirm in a short window (default 6 bars)
   and the excursion is measured from the MSS bar FORWARD, so the windows never
   overlap. Post-fix the bucket is ~50% like everything else.
2. **Dead-latch in sweep detection (P65d) — the bigger one.** `sweep_events`
   re-armed only at a MORE EXTREME level, so in a trend every new fractal low sat
   higher than the stale armed one and the detector stayed latched on a level
   price never returned to. It went permanently dead: **101 low-sweeps in 2022-23
   and exactly ZERO in 2024-25 on balanced bar counts.** Trio counts were 6 and 30
   instead of 1,541 and 1,504. The tell was the impossible IS/OOS asymmetry, and
   the **bar-coverage line added to the report header is what disproved the
   "missing UDXUSD data" hypothesis** and forced the search into the code.

**Lesson for future studies:** print per-split COVERAGE next to per-split results.
An empty bucket is ambiguous between "no data" and "no events"; the coverage line
disambiguates it in one glance and turned a wrong guess into a found bug. And
never measure a confirmation over the same window as the outcome it predicts.

### P66 — Triple raid CONDITIONED on the quadrant (MEASURED 2026-09-11) — 🔴 RED

**The question P65 never asked:** P65 measured the raid stripped bare and found
~50%. But the traded model has the DXY x EURGBP quadrant around it. So: is the
raid a fine TRIGGER once the dollar and the cross have already chosen the pair?

**Bias read = the PREVIOUS completed DAILY candle** (trader's spec: standard
timeframes for top-down, H1/M15 for entries, the current day's close says what is
likely next). Body must exceed 15% of the day's range or the day reads flat.

| | QUAD-ok vs QUAD-no (IS / OOS) |
|---|---|
| H1 short | −4.8pp / −0.0pp |
| H1 long | −3.2pp / +2.1pp |
| M15 short | −0.5pp / −0.1pp |
| M15 long | −2.3pp / +0.6pp |

**RED in all four cells.** Knowing the prior day's bias does not make a raid more
likely to reverse; every IS cell is negative. `medFav ≈ medAdv` in EVERY bucket on
both timeframes (43.4/41.3, 33.8/30.8, 24.6/22.6, 18.4/16.8) — symmetric
excursions, a near-martingale. The quadrant does not even change how often
structure shifts afterwards (MSS ~33-40% everywhere).

**Scope:** condemns the quadrant as a FILTER ON THIS PATTERN — raw price, H1/M15,
fixed horizon, no killzone, no PD-array entry, no costs. NOT the quadrant inside
the full strategy, which is a different claim.

**⚠️ The first two runs were void — my measurement, not the market:**
1. **Circular MSS** — the shift was detected over the SAME horizon the reversal
   was measured across, so "structure shifted our way" and "price moved our way"
   were one statement. The bucket scored 100%/83% by construction.
2. **Bias read off the MANIPULATION LEG.** A same-bar BOS latch never went flat
   (9 flat bars in 81,446 — the STRUCT_BIAS_ENABLED failure) AND a short trio is
   DEFINED as DXY taking a low, so the latch necessarily read DXY down while the
   quadrant needs it up. Trio and quadrant were anti-correlated by construction:
   QUAD-ok held 1-3% of trios where independence gives ~25%.

After the daily-close fix: flat occupancy **29%** on both timeframes, QUAD-ok
sample up 6-20x (44→268 on H1 short, 121→1,044 on M15). THEN the answer was
trustworthy. **Lesson: when a conditioned subset holds a wildly wrong share of
the population, suspect the conditioning variable before reading the result.**

**Third clean negative on the ANALYSIS axis** — raid alone, raid+MSS, raid+quadrant.
Consistent with the project-wide pattern: the analysis layer measures null; the
predictive part is the DRAW (see P67).

### P67 — Target rung + path obstruction (BUILT 2026-09-11, analytics-only)

**Why:** effort in this project has skewed heavily to ANALYSIS (detecting the
setup) over the DRAW (where price is going) — and the draw is the part that
actually measured predictive. The pure-price cascade study is the strongest
forward result here (3-day pool **58% IS / 61% OOS**, 30-day 21%/20%, 60-day
15%/13%, all three pairs agreeing), yet **it was never connected to target
selection.** Targets are classified by SOURCE FAMILY (fib / FVG / OB / PDH-PDL /
ITH-ITL) and never by cascade RUNG, so the engine could not tell whether it was
aiming at the pool price reaches three times in five or one time in eight.
Nothing checked the PATH either — `_htf_fvg_opposing` asks only whether an
opposing gap exists AHEAD, unbounded, so a gap far beyond the target counts.

**`_target_rung(ladder, target_pips)`** — classifies the chosen target by the
furthest cascade rung it clears, reusing `_draw_ladder`: `near` (inside the
3-day pool) / `d3` / `d30` / `d60`. Pure, static, no state.

**`_path_obstruction(pair, direction, entry, target, t)`** — is an unmitigated
OPPOSING HTF gap sitting strictly BETWEEN entry and target? Scans
`PATH_OBSTRUCTION_TFS` (H4, D). Returns `(blocked, tf)`.

**⚠️ This is NOT an argument for aiming further.** Every attempt at that failed:
`HTF_TARGET_PREF` −22% MaxDD, `TRAIL_AT_TP` −49%, TP-runner −75%. The cascade
rates point the OTHER way — a target at the 30/60-day rung is one price rarely
delivers to, so the candidate lever is **skip or resize**, not hold longer.

**Columns:** `target_rung`, `path_blocked`, `path_block_tf` — plumbed 4× each
(base open + mm_golden open + BOTH `_close_leg` whitelists), asserted end to end
per the counter/column lesson. Two report tables. Config
`PATH_OBSTRUCTION_ENABLED=1`, `PATH_OBSTRUCTION_TFS="240T,D"`.

**Verified:** rung boundaries (25→near, 40→d3 exactly at the pool, 60→d3,
100→d30, 200→d60), missing rungs early in the series, and the null target; path
obstruction blocks an opposing gap inside the path but NOT one beyond the target
(the case distinguishing it from `_htf_fvg_opposing`), nor behind entry, nor one
pulling our way, nor a mitigated one — long side mirrored, flag-off respected.

**Analytics only — gates nothing.** Read the two tables before proposing a lever.

### ⛔ P67/P68 IS+OOS RESULT (RAN 2026-09-12) — ***RETRACTED 2026-09-13.***
### Every rung number below came from a LOOKAHEAD. See the retraction after it.

**⛔ DO NOT ACT ON ANYTHING IN THIS SECTION.** `_draw_ladder` read the
still-forming daily bar, so `near` was largely a label for "today moved in my
favour." The corrected table is below under "THE HONEST RUNG TABLE". The numbers
here are preserved only as the record of what a lookahead looks like when it is
mistaken for a finding.

Both splits reproduce baseline exactly (IS 355 / 43.1% / 3.37 / -13.24%;
OOS 385 / 44.4% / 4.28 / -10.21%), `dxy_real_used` absent — clean runs.

**P67 target rung — a textbook not-curve-fit pass:**

| Rung | IS trades / WR / PF | OOS trades / WR / PF |
|---|---|---|
| near | 270 / 49.6% / **5.31** | 236 / 55.5% / **9.15** |
| d3 | 60 / 25.0% / 0.78 | 114 / 29.8% / 0.80 |
| d30 | 8 / 25.0% / 0.80 | 19 / 15.8% / 0.32 |
| d60 | 17 / 11.8% / 0.23 | 16 / 18.8% / 0.45 |

Near clears PF 5 in both splits; **every** far rung is below 1.0 in **both**
splits; magnitudes are the same ballpark. 234 of 740 trades (**32%**) aim at a
rung that loses in both halves. This is the strongest IS/OOS-consistent result
on the target side of the book.

**The cross-tab answers the question the rung table could not — and the answer
is the opposite of what P68 assumed.** The worry was that far rungs lose because
they are fib PROJECTIONS, not because they are far. They do not:

- **Within the fib family** (the only family with volume at both ends, so the
  comparison controls for family): PF runs **6.83 / 11.09 near → 0.59 / 0.84 d3
  → 0.84 / 0.36 d30 → 0.23 / 0.36 d60** (IS / OOS). Distance is the variable.
- **At the near rung fib is among the strongest families and carries by far the
  most volume** (160 tr PF 6.83 IS, 122 tr PF 11.09 OOS, vs pdh_pdl 3.81/3.82
  and swing 4.12/4.30). "A fib extension is a projection, so nothing is pulled
  to it" is **not** what the data says — a NEAR fib is an excellent target.
- Far non-fib is mixed, not uniformly bad (OOS d3: round_number PF 5.92, pdh_pdl
  1.85, swing 1.23 against equal_hl 0.53, pwh_pwl 0.00), which is what breaks the
  far≡fib confound the IS half alone could not separate.

**P68 PD-array classification — RED, fails criterion #3:**

| target_pd | IS trades / PF | OOS trades / PF |
|---|---|---|
| FVG | 212 / 4.41 | 236 / 4.48 |
| OB | 47 / 2.80 | 66 / 4.25 |
| none (projection) | 96 / **1.99** | 83 / **3.81** |

Ordering is right in IS and the direction survives, but the EDGE collapses:
FVG-over-projection is **2.2× in IS and 1.18× in OOS** (WR +5.2pp → +0.7pp).
That is the same failure shape as P48's HTF OB (+10.0pp → +0.9pp) — positive in
both splits, magnitudes nowhere near each other. **No lever ships off `target_pd`.**
The trader's ranking of the draws is directionally supported; it is not
measurable enough here to gate or size on.

**Path obstruction — consistent sign, worth keeping as analytics:** blocked
2.84 / 3.05 vs clear 3.78 / 5.61. Blocked is worse in both splits (0.75× IS,
0.54× OOS) on n=130/191. The D1-vs-H4 sub-split no longer inverts (IS 240T 3.31 /
D 1.89; OOS 240T 3.16 / D 2.73) — both rungs sit below `clear` in both halves.

**⚠️ The far-rung lever is NOT obvious, and the precedent is against it.** The
instinct is to skip or downsize the 32% aiming at d3/d30/d60. But **P8's
`breakout_eligible` was PF 0.13 IS / 0.16 OOS — far more clearly losing than
these — and gating it still cost ~R31M of compounding**, because its wins landed
at high-equity points. P10's 0.5× downsize failed the same way. A PF<1 bucket is
not automatically safe to remove in a compounding path. Any far-rung lever must
be measured on the FULL continuous run, not per-split PF, and the P8/P10 outcome
is the base rate to expect.

### P68b — "the FVG calls price to it": FIRST RUN VOID, rebuilt with a control

The first run reported reach 90% D / 95% H4 and **MSS = 100.0% in every bucket
and both splits**, and would have read GREEN. Both headline numbers were
artifacts. Nothing was concluded from it; the study was rebuilt.

**Defect 1 — the MSS confirmation contained its own outcome (3rd time).**
`structure_shift_toward` took `ref = min(lows[start-3 .. start])`. For a bullish
gap the gap's bottom edge IS `highs[start-2]`, and `lows[start-2] <= highs[start-2]`,
so **ref <= the gap's bottom edge, always** — breaking it geometrically requires
trading through the gap. Checked on 62,797 gaps: **zero exceptions.** The MSS
bucket therefore read 100% reached by construction, exactly as in P65c (MSS over
the same horizon as the excursion) and P66 (bias read off the manipulation leg).

**Defect 2 — there was no control, and that alone invalidated the headline.**
A band a few pips from price is traded into whether or not a gap is there. The
demonstration: on a **random walk**, gaps are reached **93.5%** and an identical
band on the other side of price is reached **93.6%**. The old method would have
declared the random walk GREEN. A reach rate without a baseline is not evidence —
the same lesson as P65's single-pair control, missed here.

**The rebuild:**
- `mirror_band(close, bottom, top)` — the placebo: same width, same distance,
  opposite side of price, pooled over bullish and bearish gaps so drift cancels.
  Reported as `control IS/OOS`, and the verdict is now **lift over control** (≥5pp
  in BOTH splits), not the raw rate. A high rate with a flat lift now reads RED.
- `mss_toward_gap` — the reference must be a swing price can break WITHOUT
  entering the gap (for a gap below price, a swing LOW strictly above its top
  edge). No such swing exists when the gap forms, so the reference is armed
  FORWARD and re-armed on the most recent qualifying fractal (P65d dead-latch
  lesson). The shift must strictly PRECEDE the arrival: gaps reached at or before
  the shift bar are dropped — 37% of shifts on the fixture landed in the gap on
  the shift bar itself, which is arrival, not prediction.
- The MSS rows get their OWN control (`MSS ctrl`) — a conditioned number needs a
  conditioned baseline, or the same mistake just moves one row down.
- `fast%` now prints `n/a` on W: one weekly bar spans 5 days, so "reached within
  2 days" could never fire and the honest 0.0% read as a finding.

Post-fix on the random-walk null: all 93.5% vs control 93.6% (lift -0.1pp) → RED,
and MSS falls from a forced 100% to 85.2%. **The study now reproduces "no edge"
on data that has none** — which is the property the first version lacked.

Verified by driving `run()` end-to-end on a stubbed data module (W, D and H4),
per the project rule that pure-logic tests never exercise plumbing.

**RESULT (RAN 2026-09-12, rebuilt study) — 🔴 RED on every timeframe and both
splits. The reach rate is real; the PULL is not.**

| TF | gap reach IS/OOS | control IS/OOS | **lift** |
|---|---|---|---|
| W | 69.7% / 78.8% | 71.2% / 80.3% | **−1.5pp / −1.5pp** |
| D | 90.2% / 87.2% | 91.0% / 86.4% | **−0.7pp / +0.8pp** |
| H4 | 95.2% / 95.3% | 95.0% / 95.3% | **+0.2pp / +0.0pp** |

**An unfilled gap IS reached 90-95% of the time — and so is an identical band the
same distance away on the OTHER side of price.** Six lift cells, none above
+0.8pp, two negative. No speed edge either: `fast%` is flat (H4 82.2/80.5 vs
80.7/81.3) and `median days` is identical to the control on every rung (0.3 H4,
1.0 D). The claim "price always gravitates to the FVG" is literally TRUE and
carries **no directional information** — which is the one thing a draw must have.
A bias held toward the gap is a coin flip on which side you were holding.

**The two confirmations do not rescue it — the MSS reads NEGATIVE.** On H4, the
only bucket with usable n (94 IS / 100 OOS), a structure shift toward the gap
gives **85.1% / 86.0% against its own control's 92.6% / 96.0%** — worse in both
splits — and it takes LONGER (median 0.7-0.8 vs 1.0). Intermarket support is flat
(96.8% / 95.4% vs 95.2% / 95.3% unconditional). The trader's full condition
(`both`) is 88.1% / 88.9% on n=42/54 — still under the plain control.

**⚠️ SCOPE — this does NOT condemn the FVG.** It measures ONE claim: the gap as a
MAGNET on raw price over 30 days. It says nothing about the gap as an ENTRY ZONE
(how price behaves once it arrives), which is a different question and is what
P9's shipped HTF-FVG 50% sizing lever actually rests on. Nor does it touch the
IFVG's role as the MM model's precondition (P61) — an inverted gap that price
returns into is a trigger, not a target.

**What it does close:** "note the bias and trade toward the FVG until it is
reached, for days if necessary" is not supported. The measured pull is zero, so
holding that bias adds risk and time without adding expectancy — consistent with
P67, where the near rung (PF 5.31/9.15) beats every far one and a multi-day draw
is exactly the far rung. **Nothing shipped.**

**Method note worth keeping:** the control is the whole result. The identical
study without it read 90%/95% and GREEN. On a random walk it also reads 93.5%
GREEN. Any future "does price go to X" study must carry a placebo at the same
distance, or it measures proximity and calls it prediction.

### P69 — the REACTION at the gap (BUILT 2026-09-12, measurement-first, NOT run)

**The trader's model, stated 2026-09-12:** trade toward these areas; once visited
and structure shifts, flip bias and look for new gaps on the opposing side; and
**if the FVG is broken that is a breakaway — treat it as an IFVG.**

**One half of that is already answered RED.** "Trade TOWARD the gap" is exactly
what P68b measured: arrival carries no directional information (lift ≤ +0.8pp on
every rung, both splits), and P67 independently says far targets lose in both
splits (near PF 5.31/9.15 vs every far rung < 1.0). Aiming at the gap is the one
piece the evidence argues against, and no lever should be built on it.

**The other half is untested and is the better question.** P68b measured whether
price ARRIVES. The trader is describing what happens AT and AFTER arrival —
respect vs break, the shift, the flip, the broken gap as an IFVG. None of that
needs the gap to be a magnet: price gets there regardless (90-95%). If there is
an edge here it is in the reaction, and the reaction is measured AT a level price
has already reached, so the directional problem disappears.

**`scripts/fvg_reaction_study.py`** — for every W/D/H4 gap that price touches:
- `classify_reaction` → **respect** (a full BODY closes back out the side price
  came from) / **break** (a body closes through the far side) / unresolved.
  Whichever comes first within `--react-window` (3). A wick through is not a
  break, per the project's full-body-close inversion rule.
- `excursion` from the CONFIRMATION bar forward (`--horizon` 12), reporting
  medFav AND medAdv — symmetric medians are a coin flip whatever the rate says
  (P65/P66). Confirmation and outcome windows never overlap (P65c/P66/P68b).
- `retest_holds` → the **breakaway → IFVG** claim: once broken, does the zone
  reject price when it comes back?
- **Every rate carries a control** (`control_zone`): same width, same distance,
  opposite side of price — the reaction rows AND the breakaway rows.

**Two wiring bugs, both caught by the random-walk null, neither by unit tests:**
1. `reaction_direction` was inlined and INVERTED (respect read as `-gdir`). A
   bullish gap is support: respecting it means bouncing back UP, its own
   direction. This would have flipped every fav/adv column while every pure-logic
   test still passed. Now a named function with its mapping pinned in the
   selftest.
2. **The control was handed the gap's own orientation.** A bullish gap sits below
   price and is approached DOWNWARD (near side = its top); the mirror sits ABOVE
   price and is approached UPWARD (near side = its bottom). Scoring the control
   with the gap's orientation turned its rejections into breaks and produced
   **respect 58% vs control 23%, a +35pp "edge", ON A RANDOM WALK.** `control_zone`
   now returns the inverted gdir with the band.

Post-fix the null reads **RED, lift −1.6pp IS / −1.7pp OOS**, and the breakaway
lift −1.2pp IS. The study reproduces "no edge" on data that has none — the
property P68b's first version lacked. (The null's +14.3pp OOS breakaway on n=29
is a live demonstration of why both splits are required.)

**Read the LIFT, never the rate.** Raw respect runs ~65% and raw breakaway-holds
~64-72% on a random walk; both are geometry. Verified end-to-end by driving
`run()` on a stubbed data module across D and H4.

**RESULT (RAN 2026-09-12) — 🔴 RED on all three timeframes. The gap is not
the actor, and the one cell that looks like a signal loses money.**

| TF | gap respect IS/OOS | control IS/OOS | lift | significance |
|---|---|---|---|---|
| W | 69.6% / 69.2% | 63.8% / 73.6% | +5.7pp / **−4.4pp** | 0.6 / −0.5 SE |
| D | 70.2% / 66.9% | 60.5% / 63.4% | **+9.7pp** / +3.5pp | **2.7** / 1.0 SE |
| H4 | 64.2% / 66.4% | 63.7% / 64.3% | +0.6pp / +2.1pp | 0.4 / 1.4 SE |

Price DOES usually bounce at an HTF gap — 64-70% of the time. It also bounces at
a mirror band the same distance away 60-74% of the time. **"The gap held" is a
description of how price behaves at any nearby level, not evidence the gap did
anything.** W flips sign; H4, on n≈2,000 per split where the standard error is
only 1.5pp, is flat.

**D1 is the only cell above noise (+9.7pp, 2.7 SE) and it does not survive.**
OOS drops to +3.5pp (1.0 SE — indistinguishable from zero), the same
IS≈+10pp → OOS≈+1-3pp collapse as P48's HTF OB and P68's `target_pd`. And the
**payoff kills it outright: D1 OOS respect pays medFav 86.3 vs medAdv 98.4 —
the branch loses.** A higher reversal rate that loses money is not a lever.

**The excursions are the real verdict, and they flip sign on every rung:**
resFav vs resAdv is 132.9/101.7 IS but **86.3/98.4 OOS** (D), 47.2/52.0 IS but
38.8/36.5 OOS (H4), 268.0/277.5 IS but 304.1/169.3 OOS (W). Symmetric,
sign-unstable medians — the P65/P66 martingale signature. Nothing to trade in
either direction.

**Breakaway → IFVG: null, and this is the SECOND independent test.** Raw hold
rates look strong (63-78%) but the control does 61-75%; every lift is under 1 SE
and D flips sign (+3.0pp IS / −3.9pp OOS). `scripts/backtest_ifvg.py` already
found IFVG-as-standalone-entry RED (PF 0.80 IS / 0.76 OOS, every TF, both target
variants). Different construction, same answer: **the full-body-close inversion
is a real market-structure event that carries no measurable edge on its own.**

**Where this leaves the proposed state machine.** Every link is now measured
null: trade TOWARD the gap (P68b, zero lift), the gap HOLDS on arrival (here),
the broken gap acts as an IFVG (here + the earlier standalone test). It has no
foundation as a standalone mechanism and should not be built.

**⚠️ SCOPE — what this does NOT condemn.** This measures gaps STRIPPED BARE:
raw price, every gap on the chart, no quadrant, no DXY/EURGBP context, no
killzone, no liquidity raid, no costs, a mechanical 3-bar confirm. The MM model's
precondition (P61) is an IFVG *on the quadrant-selected pair, in a killzone,
after a raided order block* — a far narrower population this study never
isolates. It also does not touch P9's shipped HTF-FVG 50% sizing lever, which is
IS/OOS-validated on its own terms.

**The pattern across the whole book is now unmistakable.** Eight studies on the
ANALYSIS axis — P39, P40, P47, P48, P65, P66, P68b, P69 — have measured null,
while every result that VALIDATED sits on the TARGET axis (P67 rung near PF
5.31/9.15 vs far <1.0 both splits; the pure-price cascade 58%/61%). **Detecting
the setup is not where this edge lives; choosing the draw is.** The strongest
unexploited finding in the project is P67's 234 trades (32% of the book) aiming
at rungs that lose in both splits — that, measured on the FULL continuous run
against the P8/P10 path-dependency precedent, is the test worth spending a run
on. Not more gap semantics.

**Run:** `python scripts/fvg_reaction_study.py` (auto-pushes
`data/fvg_reaction_report.md`).

### P70 — the target-rung lever (BUILT 2026-09-12, all arms default OFF)

**The finding it acts on (P67, the strongest IS/OOS-consistent result in the
book):** near PF **5.31 / 9.15**, d3 0.78/0.80, d30 0.80/0.32, d60 0.23/0.45 —
every far rung below 1.0 in BOTH splits, on **234 of 740 trades (32%)**.

**What a far rung actually MEANS — read this before proposing a fix.**
`_find_target` already takes the NEAREST qualifying candidate. So a far target is
not the engine choosing to aim far; it means **nothing nearer cleared
`MIN_PIPS_TARGET` (30) and the RR floor**. There is no nearer target to retarget
to. The single exception is **P20 escalation**, which filters swing/round_number
candidates out and can therefore push a target further. That is why the first
thing to read is the new cross-tab, not a lever.

**Built:**
- `_draw_ladder` / `_target_rung` MOVED to just after `rr_ok`, before the sizing
  block — previously computed after sizing purely for the report, which is why no
  lever was possible. The later call site now reuses them, so the recorded rung is
  guaranteed to be the one the lever acted on.
- **Report: "Far rung × P20 escalation (P70)"** — rung × escalated × WR/PF, plus
  the headline share. High escalation share in the far bucket ⇒ de-escalation is
  the surgical fix. Low ⇒ the far target was simply the only one available, and
  only skip or resize can touch it.
- Three arms, each default a no-op (`TARGET_RUNG_SKIP_FAR=0`,
  `TARGET_RUNG_FAR_MULT=1.0`, `TARGET_RUNG_NEAR_MULT=1.0`), so the shipped run is
  byte-identical. Counters `target_rung_far` / `_skipped` / `_near_sized` /
  `_far_sized` / `_far_floored`.

**⚠️ The downsize arm is STRUCTURALLY UNABLE to fix the drawdown it targets.**
`MIN_LOT_SIZE == PYRAMID_LOTS[0]` (0.02), so the broker floor and the tier floor
coincide at 2,000 units. In the small-account phase — which is exactly where the
worst drawdown lives — `units` is ALREADY at that floor, so a 0.5× multiplier
changes nothing. Verified by driving the arithmetic: units 2,000 → floored,
5,000 → 2,500, 20,000 → 10,000. `target_rung_far_floored` counts every trade
where it could not bite, so "no effect" can never be misread as "no signal" (the
MM standalone throttle died of exactly this and it took a run to notice).
**Therefore only SKIP can touch the small-account phase — and skip has the worst
precedent in the project.**

**Precedent, stated plainly so the result is not a surprise:** no removal has
ever survived the full continuous run here. P8 gated a PF **0.13/0.16** bucket —
far more clearly losing than these far rungs — and it still cost **~R31M** of
compounding, because those wins landed at low-equity points and compounded
forward. P10's 0.5× downsize lost equity in all three runs while improving MaxDD
in none. P9's reversal filter passed both splits on MaxDD and then hit **−20.15%**
on the full run. **Per-split PF cannot see path dependency; only the full 4yr run
can.** NEAR-UP is the arm this project's history actually supports — every shipped
lever (P9/P18/P19/P41/P44) sizes UP a good bucket, and it removes nothing.

**Verified:** static audit that `_ladder`/`_tgt_rung`/`_rung_far` are assigned
before every use (the UnboundLocalError class), that `g` is `self.gate` inside
`_maybe_open` (the `self.gate_counts` lesson), that all five counters and four
config names resolve, that both sizing arms compute as designed against real
config values including the floored case, and that the cross-tab renders on a stub
frame — including a missing `target_escalated` column, an all-empty rung column,
and a frame with no far rows.

**RUN ORDER — diagnostic first, and every arm on the FULL 4yr run:**
```
$env:RANGE_BIAS_ENABLED=$null; $env:STRUCT_BIAS_ENABLED=$null; $env:MSS_REQUIRE_DXY=$null; $env:TARGET_RUNG_SKIP_FAR=$null; $env:TARGET_RUNG_FAR_MULT=$null; $env:TARGET_RUNG_NEAR_MULT=$null
python run_backtest_histdata.py                      # 1. read the cross-tab
$env:TARGET_RUNG_NEAR_MULT=1.25; python run_backtest_histdata.py   # 2. near-up
$env:TARGET_RUNG_NEAR_MULT=$null; $env:TARGET_RUNG_FAR_MULT=0.5; python run_backtest_histdata.py
$env:TARGET_RUNG_FAR_MULT=$null;  $env:TARGET_RUNG_SKIP_FAR=1;    python run_backtest_histdata.py
```
Ship gate: full-4yr equity UP with MaxDD held, and both splits still positive.
Baseline to beat: 736 / 43.9% / PF 4.01 / MaxDD −13.24%.

### P70 DIAGNOSTIC RESULT (RAN 2026-09-12, full 4yr) — escalation is the culprit

Baseline reproduced exactly (736 / 43.9% / PF 4.01 / −13.24%), so the P70 arms
are byte-identical when off, as designed.

| Rung | Trades | WR | P&L ZAR | PF |
|---|---|---|---|---|
| near | 505 | 52.5% | +146,234 | **7.20** |
| 3-day | 168 | 28.0% | −2,258 | 0.84 |
| 30-day | 27 | 22.2% | −923 | 0.71 |
| 60-day | 36 | 13.9% | −3,477 | 0.32 |

**The cross-tab is the result, and it says the lever is not what anyone expected:**

| Rung | Escalated | Trades | WR% | PF |
|---|---|---|---|---|
| near | yes | 342 | 51.8% | **7.45** |
| near | no | 163 | 54.0% | 6.45 |
| d3 | yes | 106 | 24.5% | **0.73** |
| d3 | no | 62 | 33.9% | **1.39** |
| d30 | yes | 21 | 28.6% | 0.75 |
| d60 | yes | 29 | 13.8% | 0.31 |

**156 of 231 far-rung trades (68%) were escalated.** P20 escalation HELPS at the
near rung (7.45 vs 6.45) and HURTS at d3 (0.73 vs 1.39). So P20 is not wrong —
it is wrong **only when it pushes the target onto a rung price rarely delivers
to**. Blanket-disabling it would throw away the near-rung benefit.

**Scale check, so this is not oversold:** the whole far bucket is −R6,658 across
4 years on a run that made R139,576 — about 4.8% of P&L, on 31% of trades. The
prize is modest; the reason to pursue it is that it is a target-SELECTION fix,
the only class of change that has ever worked here.

### ⛔ P67/P70/P72 ARE VOID — `_draw_ladder` read the still-FORMING daily bar

**Found 2026-09-12 while auditing the skip arm's result. Every rung number in this
file below P67 is contaminated and must be re-measured.**

`_draw_ladder` sliced `d[-3:]` / `d[-30:]` / `d[-60:]` from `bars_up_to(pair,"D",t)`.
`STRICT_BAR_CLOSE` is **off by design**, so `bars_up_to` returns the still-forming
bar — and a forming DAILY bar carries the **whole day's High and Low, including the
hours that have not happened yet.** So for a long, `lad_d3` was the highest high of
the last two completed days **and today's eventual high**.

**That makes the rung a function of the trade's own outcome.** Demonstrated on a
fixture: identical entry, identical 40-pip target — if the day later ran 500 pips
up, `lad_d3` = 500 and the target scores **`near`**; if the day went nowhere,
`lad_d3` = 30 and the SAME target scores **`d3`**. **"near" was substantially a
label for "today moved in my favour."**

`_market_profile` had it right all along — `d_bars[-4:-1]`, commented *"last 3
completed daily candles"*. `_draw_ladder` was the single place in the file that
disagreed, and it is the one the rung lever was built on.

**What this voids:**
- **P67's headline** (near PF 5.31/9.15 vs every far rung <1.0, both splits). I
  called this "the strongest IS/OOS-consistent result on the target side of the
  book" — it is near-tautological, and its IS/OOS consistency is exactly what a
  structural artifact looks like, not evidence against one.
- **The P70 diagnostic cross-tab** and its escalation split.
- **ARM 1 near-up (RED), ARM 2 far-downsize (PF 4.81), ARM 3 skip (PF 7.64,
  MaxDD −6.83%).** The skip arm was skipping trades on days price did not move —
  knowable only afterwards. That is why it looked extraordinary.
- **P72's whole premise.**

**Fixed:** `_draw_ladder` now takes `dc = d[:-1]` and slices completed bars only.
Verified by AST (comments excluded) plus the fixture above. Weekly was already
correct (`w[-2]` is the last completed week) and `_prev_session_hl` documents
"only bars strictly before t".

**The lesson, which is not the obvious one.** The documented `bars_up_to` lookahead
was known and filed under "affects every HTF read, biases the backtest
optimistically." That framing made it sound uniform and therefore ignorable. It is
not: **a contaminated signal that is merely RECORDED costs nothing, but the moment
it GATES entries the recording bias becomes a performance bias.** P67 recorded the
rung for three builds and was harmless; P70 acted on it and manufactured a +3.6 PF.
Before any future lever, check whether its signal touches a forming HTF bar.

**Everything must be re-run after the fix** — the diagnostic and all three arms.
Expect the near/far gap to shrink sharply; if it vanishes, P67 was never a finding
and the far-rung work closes.

### POST-FIX CONFIRMATION (RAN 2026-09-12, IS 2022-23) — the skip arm is 🔴 RED
### and the lookahead accounted for ALL of it

An accidental run — `TARGET_RUNG_SKIP_FAR=1` was still set in the window (the
documented PowerShell persistence hazard) — but on the FIXED ladder, verified by
unparsing `_draw_ladder` from that exact revision (`dc = d[:-1]` present,
`d[-3:]` absent). It is the most informative run of the sequence.

| IS 2022-23 | Baseline | skip-far, post-fix |
|---|---|---|
| Trades | 355 | 297 |
| WR | 43.1% | 41.1% |
| PF | **3.37** | **2.62** ❌ |
| Equity | R48,421 | **R27,911 (−42%)** ❌ |
| Withdrawn | R41,433 | **R20,373** ❌ |
| MaxDD | −13.24% | −13.38% ❌ |
| Working MaxDD | 21.89% | **31.60%** ❌ |

**Worse on every metric.** The contaminated version of this same arm read PF 7.64
/ MaxDD −6.83% / equity +17%. **The entire result was the lookahead** — nothing
survives the fix.

And the precedent I kept citing was right after all: removing trades destroys the
compounding path (P8 −R31M, P10, P9's −20.15%). I had started to doubt it on the
strength of the contaminated far-downsize and skip numbers, and wrote that the
P8/P10 lesson might not transfer to realistic-income mode. **That doubt was
founded on the artifact; the precedent stands unamended.**

**What this means for the far bucket.** On honest levels the far-rung trades are
net-POSITIVE to the path — removing them costs 42% of IS equity. So the far rungs
are not a losing bucket at all; they only looked like one because "near" was
silently selecting days that had already moved.

**Still outstanding:** a CLEAN baseline run (every arm off) to see the honest
four-rung table. That table decides whether `target_rung` retains any analytic
value or should be dropped entirely. Expect near/far to be close.

### ✅ THE HONEST RUNG TABLE (RAN 2026-09-13, full 4yr, post-fix, clean)
### P67 IS DEAD — the finding did not shrink, it INVERTED

Verified clean before reading: post-fix ladder (fix is an ancestor of the run's
base), header `2022–2025 (4 yr)`, baseline exact at **736 / 43.9% / PF 4.01 /
−13.24%**, and NO arm counters in the funnel.

| Rung | Contaminated | **Honest** |
|---|---|---|
| near | 505 / 52.5% / PF **7.20** | 517 / 43.7% / PF **3.65** |
| 3-day | 168 / 28.0% / PF **0.84** | 151 / 45.7% / PF **5.72** |
| 30-day | 27 / 22.2% / PF 0.71 | 27 / 44.4% / PF **5.69** |
| 60-day | 36 / 13.9% / PF **0.32** | 41 / 39.0% / PF **2.60** |

**Every far rung is now PF > 1, and d3 (5.72) and d30 (5.69) BEAT near (3.65).**
Win rate is flat across all four rungs — 43.7 / 45.7 / 44.4 / 39.0 — so there is
no rung effect in WR at all. The PF ordering that remains runs the OPPOSITE way
to the claim, on small n at d30 (27) and d60 (41), and is best read as noise plus
path effects rather than a new finding in the other direction. **Do not build the
mirror-image lever.**

**`target_rung` has no discriminating power. P67 closes.** The entire "far rungs
lose in both splits" result — which I called the strongest IS/OOS-consistent
finding on the target side of the book — was the forming daily bar.

**The escalation cross-tab inverts too**, which is what a dead variable looks
like: d3 escalated 6.26 vs un-escalated 4.00 (was 0.73 vs 1.39), and at `near`
escalated 3.37 vs 4.72 (was 7.45 vs 6.45). Nothing stable underneath. **P70's
three arms and P72 are all closed** — every one is default-OFF, and their premise
is gone. `TARGET_RUNG_*` and `TARGET_RUNG_DEESCALATE` stay at their no-op
defaults.

**The fix was surgical, as intended.** `target_pd` (FVG 4.64 / OB 3.91 /
projection 2.64) and path obstruction (blocked 3.08 vs clear 4.84) are unchanged
in character — neither reads `_draw_ladder`. Only the rung moved.

**Scoreboard for this session, stated plainly.** Six studies were built; the
count of them killed by a lookahead or circularity in my own measurement is
**five** — P65c, P66, P68b, P69 (twice), P71 §3 (twice), and now P67/P70/P72. In
every case the broken version produced a CLEANER, more publishable result than
the truth. **An unusually clean result is evidence of a bug before it is evidence
of an edge**, and the single most productive habit in this whole session was
running each study against a random-walk null and asking why it did not read
zero.

### P70 ARM 1 — near-rung upsize 1.25× (RAN 2026-09-12, full 4yr) — 🔴 RED

| Metric | Baseline | `TARGET_RUNG_NEAR_MULT=1.25` |
|---|---|---|
| Trades | 736 | **696** |
| WR | 43.9% | 42.8% |
| PF | **4.01** | **3.58** ❌ |
| Equity | R140,576 | R137,472 ❌ |
| Withdrawn | R132,020 | R128,173 ❌ |
| MaxDD | −13.24% | −13.24% ✓ |

**Two reasons it failed, both worth keeping:**

1. **The near bucket is 69% of the book (505 of 736).** Sizing up two-thirds of
   all trades is LEVERAGE, not selection — it lifts winners and losers together,
   so PF can only fall. Every sizing lever that has ever shipped here targeted a
   small, distinctive subset: P9 fired 15 times, P41 91, P19 122. **A 1.25× is a
   selection tool; applied broadly it is just a bigger lot size.**
2. **`risk_cap_skip` = 414.** The larger positions breach
   `MAX_RISK_PER_TRADE_PCT`, and with `RISK_CAP_HALVE` off those entries are
   SKIPPED — which is why a pure sizing multiplier moved the trade count 736→696.
   **A broad sizing lever in this engine silently converts into a removal**, and
   removals have never survived the full run. Any future multiplier applied to a
   large bucket must be read against `risk_cap_skip`, or the sizing and the
   skipping cannot be told apart.

The rung table under the arm (near PF 7.20→5.89, d3 0.84→1.08) shifted only
because the equity path and therefore the trade set changed — the lever never
touched the far rungs.

**Verdict: do not ship.** `TARGET_RUNG_NEAR_MULT=1.0` stays. This also lowers the
prior on the remaining broad arms (far-downsize, skip) and raises it on P72,
which is surgical by construction: it changes the TARGET on ~156 trades and
removes nothing.

### P70 ARM 2 — far-rung downsize 0.5× (RAN 2026-09-12, full 4yr) — 🟢 PROMISING

| Metric | Baseline | `TARGET_RUNG_FAR_MULT=0.5` |
|---|---|---|
| Trades | 736 | **767** |
| WR | 43.9% | 43.8% |
| PF | 4.01 | **4.81** ✓ |
| Equity | R140,576 | **R148,861 (+5.9%)** ✓ |
| Withdrawn | R132,020 | **R139,760 (+R7.7k)** ✓ |
| MaxDD | −13.24% | −13.42% (+0.18pp) |
| Working MaxDD | 21.89% | **18.24%** ✓ |

**⚠️ NOT YET SHIPPABLE — one full run is not the protocol.** IS and OOS must both
stay positive before this goes anywhere.

**Two things I predicted wrong, corrected here so the record is accurate:**

1. **"The downsize cannot bite — `units` is already at the floor."** Wrong in
   practice: `target_rung_far_floored` is only **16 of 249** (6%). The
   small-account phase is short, so by the time most far-rung trades occur the
   risk-based size sits well above the min lot and a 0.5× has real room. The
   counter existed precisely so this could be checked rather than assumed, and
   it says the arm bit on 94% of the bucket.
2. **"A downsize is a removal, and removals always fail here."** It is not a
   removal, and the trade count went UP (736→767) — smaller positions clear
   `MAX_RISK_PER_TRADE_PCT` more often, so `risk_cap_skip` fell to 131 (the
   near-up arm's was 414). The far bucket is kept in full, just smaller.

**What I predicted correctly:** it does NOT fix the drawdown. MaxDD went
−13.24% → −13.42%, slightly worse, exactly as the floor argument implied — the
worst drawdown is in the small-account phase where the multiplier has least room.
**The gain is not risk control, it is losing less on a bucket that loses**
(the far rungs are −R6,658 over 4yr, PF<1 in both splits). Working MaxDD, which
measures the post-withdrawal trading balance, improved 21.89% → 18.24%.

**Why this differs from P10's failed downsize.** P10 shrank the NY-echo bucket,
which was net-POSITIVE to the compounding path — removing size from winners.
This shrinks a bucket that is net-negative in both splits. *The distinction is
not "sizing down is bad", it is "do not size down something that pays."*

### P72 — de-escalate a far-rung target (BUILT 2026-09-12, default OFF)

When P20 escalation produces a target on a far rung, take the nearer
**un-escalated** target instead. The trade is KEPT — this is target selection,
not removal, and every removal tried here has failed the full continuous run.

`TARGET_RUNG_DEESCALATE=1`. Counters `target_deescalated` /
`target_deescalate_none`. The swap happens BEFORE the RR gate (asserted), so a
nearer target is still validated against `MIN_PIPS_TARGET`; if it falls below the
floor the existing gate skips the trade and `entry_blocked_min_target` records
it. `_draw_ladder` is now computed once per entry and reused (asserted: exactly
one call site).

**⚠️ The cross-tab does NOT estimate this effect.** A de-escalated trade takes a
nearer target, so it moves into the `near` bucket — it does not become a "d3
not-escalated" trade. The 0.73-vs-1.39 gap says escalation CORRELATES with worse
far-rung outcomes; only the run measures what de-escalating does.

**RUN ORDER:**
```
python run_backtest_histdata.py --years 2022 2023      # 1. cross-tab, IS
python run_backtest_histdata.py --years 2024 2025      # 2. cross-tab, OOS
$env:TARGET_RUNG_DEESCALATE=1; python run_backtest_histdata.py   # 3. full 4yr
$env:TARGET_RUNG_DEESCALATE=$null; $env:TARGET_RUNG_NEAR_MULT=1.25; python run_backtest_histdata.py
```
(1) and (2) decide whether the escalation split holds in BOTH halves before any
lever is trusted — the full run alone cannot show that. Ship gate unchanged:
full-4yr equity up with MaxDD held, both splits positive.

### P71 — What the DAILY timeframe does (BUILT 2026-09-12, measurement-only)

Deliberately on the TARGET axis, where every validated result in this project
sits, rather than the analysis axis, where eight consecutive studies have
measured null. `scripts/daily_anatomy_study.py`, five sections:

1. **Shape** — daily range p25/median/p75 per pair per split, `body/range` (how
   much of its travel a day keeps) and where the close sits in the range.
2. **Timing** — the ET session in which the daily HIGH and the daily LOW print,
   against the clock-time share each session would get if it were flat (asia 9h,
   london 4h, ny_am 5h, ny_pm 4h) so concentration is read against hours, not
   against the other sessions.
3. **The daily Judas** — did price run the 00:00 UTC open early and close back
   through it.
4. **What is LEFT** — from the close of each ET hour, the median pips price still
   travels before the UTC day ends, up / down / better-of.
5. **Target demand** — every real target from `trades_dump.csv` divided by the
   median "left" for its pair, split and entry hour, scored on WR/PF and crossed
   against `target_rung`.

**§4/§5 are the point.** They are a MECHANISM for P67: a far target may not be
low-quality so much as unreachable in the time available. If demand explains
outcomes better than distance does, the lever is choosing targets against what
is left — a target-SELECTION change, not a removal, and removals have never
survived the full run here (P8 −R31M, P10, P9's −20.15%).

**Timezone, stated because a time-of-day study lives or dies on it.** HistData is
fixed EST; `run_backtest_histdata.py` adds 5h for UTC and the engine's daily bars
are UTC days, with killzones read in New York time. This file mirrors that
exactly and does NOT reuse `triple_sweep_study._load`, which omits the
conversion — so the "D" bars in P68b/P69 are EST-days rather than the engine's
UTC-days. Harmless there (gap and control share the same bars, so the lift is
internally valid) but wrong for this.

**⚠️ §3 needed a placebo, and the unconditional rate is NOT one.** Two separate
failure modes surfaced on the random-walk fixture, both caught before any real
run:
1. Measured across the FULL day, "ran the low" merely selects days that ENDED
   down — the condition contains its outcome. Read **−43pp** on the null. Fixed
   with an early window (default 12 UTC hours = Asia + London; the close it
   predicts comes after).
2. Even windowed, a driftless walk that ran the low early tends to STAY there, so
   the lift against the unconditional close rate was still **−30pp** with no
   institution involved. The unconditional rate cannot control this statistic.
   `placebo_level` asks the identical question of a meaningless level — a quarter
   of the previous day's range from the open, side alternating by date,
   deterministic, no RNG. Post-fix the null reads **−0.2pp**.

That is the fourth and fifth time this class of error has appeared here (P65c,
P66, P68b, P69, now twice in one section). **A conditional rate needs a control
built the same way as the condition; an unconditional base rate is almost never
it.**

**Verified:** selftest covers the session map, close position, all four Judas
cases including the both-sides day and the late-low day the early window must
reject, the placebo's determinism and alternation, demand buckets, quantiles and
lift. Driven end-to-end on synthetic M1 across all five sections, including §5
against a stub `trades_dump.csv`. Three plumbing bugs only the end-to-end run
could find: `.dt.tz_convert(...).hour` needs a second `.dt`, `itertuples` renames
leading-underscore columns so `r._eth` is an AttributeError, and the extreme-hour
columns were assigned positionally while `d` was being filtered.

**Run (the dump must exist for §5, so do the backtest first):**
```
python run_backtest_histdata.py
python scripts/daily_anatomy_study.py
```

### P73 — the ALGO measured against reachable zones (BUILT 2026-09-13, NOT run)

**Premise correction, because the framing matters.** P68b is often remembered as
"price is drawn to FVGs almost 100% of the time." What it found is that unfilled
W/D/H4 gaps are reached 90-95% — **and that an identical band, same width, same
distance, on the OPPOSITE side of price is reached 90-95% too** (six lift cells,
none above +0.8pp). So the durable fact is **"price reaches nearby bands at that
rate"**, not "gaps pull price." This study therefore treats a zone as a REACHABLE
LEVEL, never a magnet.

**The question that survives — and it is a good one.** If price reaches a nearby
level ~95% of the time and the algo wins 43.9% of the time, **where are our trades
sitting relative to levels price demonstrably gets to?** Nothing here has measured
the engine against the price path that way.

**`scripts/algo_vs_zones_study.py`** — joins `trades_dump.csv` to raw price:

- **§1 Geometry** — at entry, distance to the nearest unfilled zone AHEAD (purely
  positional: above price for a long, below for a short — whether the gap formed
  bullish or bearish is irrelevant to whether price must travel to it), and
  whether our TARGET sits `short of` / `at` / `beyond` it. WR/PF per bucket, plus
  median zone distance for winners vs losers.
- **§2/§3 EARLY vs WRONG — the headline**, and the direct test of the trader's
  standing claim *"if our SL is hit then we entered early before the real move."*
  From the bar after each trade CLOSED, which comes first: the zone we aimed at,
  or a **MIRROR level the same distance on the other side of our exit**?

**The mirror is the whole test.** "Price eventually got there" is worthless —
price eventually gets everywhere, which is exactly what P68b proved. Against an
equidistant mirror the reading is unambiguous:
- **~50% → we were WRONG about direction.** No stop or entry tuning recovers it.
- **>>50% → we were RIGHT and EARLY.** The thesis held and the timing did not —
  and that would be the first result in this project pointing at a FIX rather than
  a null.

Bars touching BOTH levels are reported separately, never assigned (the `ran_both`
lesson: folding ambiguity into one side is how a rate inflates).

**Verified:** selftest covers `zone_ahead` on both sides plus the straddle and
empty cases, the target bucket, first passage including the both-touched bar and
horizon expiry, and the verdict thresholds. Driven end-to-end on a **random walk**,
where the race reads **51.9% / 49.3% — coin flip, as it must.** A biased
measurement would have shown its hand there.

**One bug the null caught:** `itertuples` renames leading-underscore columns, so
`r._open` was an AttributeError on the first row. That exact failure is documented
three sections up in P71 and I reintroduced it anyway — which is precisely why the
end-to-end drive is not optional.

**⚠️ The trade dump lives in `data/histdata/`, not `data/`.**
`run_backtest_histdata.py` writes it with `os.path.join(DATA_DIR, ...)` and
`DATA_DIR` IS the histdata folder. Six existing scripts — `mm_analysis`,
`amd_analysis`, `amd_range_analysis`, `amd_tickvol_analysis`,
`p39_volume_analysis`, `pair_bias_analysis` — already resolve it with a candidate
list covering both paths. P71 and P73 hardcoded `data/trades_dump.csv` and both
reported **MISSING after a backtest that had written the dump perfectly well**.
Fixed: both now use `_find_dump()` with the same candidate list, print which path
they resolved, and name BOTH paths when genuinely absent. **When a project
already has a convention for finding a file, use it — six call sites is a
convention, not a coincidence.**

**Run (needs the dump, so the backtest first):**
```
python run_backtest_histdata.py
python scripts/algo_vs_zones_study.py
```

### P73 RESULT (RAN 2026-09-13) — 🔴 the losses were WRONG, not EARLY

**§2 is the answer, and it is robust to the §1 problem below.** The race is
between the zone and a mirror EQUIDISTANT FROM THE EXIT, so even a mis-measured
distance leaves the contest symmetric — only which side wins matters.

| split | outcome | ours | mirror | both | neither | ours% | verdict |
|---|---|---|---|---|---|---|---|
| IS | **lost** | 57 | 50 | 1 | 48 | **53.3%** | coin flip |
| IS | won | 51 | 34 | 2 | 36 | 60.0% | (IS only) |
| OOS | **lost** | 71 | 74 | 0 | 40 | **49.0%** | coin flip |
| OOS | won | 61 | 55 | 4 | 32 | 52.6% | coin flip |

**The losing rows are 53.3% and 49.0%.** At n=107/145 resolved the standard error
is ~4.5pp, so both sit inside ±1 SE of a coin flip. **After a stop is hit, price
is as likely to reach an equidistant level in the OPPOSITE direction as the zone
we aimed at.**

**This closes the standing claim that "if our SL is hit we entered early before
the real move."** The losses are wrong-way trades, not early ones — so no stop
placement, entry-timing or patience change recovers them. That is a real answer
to a real question, and it is negative. (The IS-won row reads 60.0% but the
OOS-won row is 52.6%, so it does not survive the split — not a finding.)

**⚠️ §1 (target vs zone) IS CONTAMINATED — do not act on it.** It read a clean
monotonic both-splits ordering — short-of-zone PF 4.36/6.54, at-zone 2.44/4.46,
beyond-zone 0.69/1.01 — which is exactly what P67 looked like. `_unfilled_gaps_at`
sliced `[lo:upto_pos]`, and `searchsorted(t,"right")` lands PAST the bar
CONTAINING t, so the last bar in the scan was the still-forming one with the whole
period's High/Low. Demonstrated on a fixture. **The mechanism is the P67
mechanism**: a big-range day fills nearby gaps and pushes the nearest zone
further, so "target short of zone" is partly a label for "today moved a lot".
Fixed to `upto_pos - 1`; AST-verified with comments stripped; **§1 must be
re-run**. §2 is unaffected and stands.

**Seventh occurrence of this class.** The tell is the same every time: an
unusually clean, monotonic, both-splits result.

### P71 RESULT (RAN 2026-09-13) — one real finding, one RED, one useful table

**§1 Shape — the finding, and it is not a pattern claim.** Daily ranges SHRANK
~25% from IS to OOS: EURUSD median 81.0 → 61.9 pips, GBPUSD 99.9 → 77.3, NZDUSD
64.1 → 46.6. `body/rng` is ~0.46 throughout — **the average day keeps under half
its travel, i.e. it goes somewhere and comes back.** Pure descriptive statistics
on completed daily candles; no lookahead is possible.

**This matters for a fixed floor.** `MIN_PIPS_TARGET=30` asks for 37% of a median
2022-23 EURUSD day and 48% of a 2024-25 one. The same parameter is a materially
different demand across the two halves, which is a plausible mechanism for the
shipped 20→30 change reading RED on the strict gate.

**§3 Daily Judas vs the 00:00 UTC open — 🔴 RED.** Against the placebo level the
lifts are +2.1/−4.4 (EURUSD ran_low), −3.2/+3.7 (GBPUSD ran_high), −5.9/+0.2
(NZDUSD ran_low) — **every cell small and sign-unstable across splits.** The
daily open is not a special level. Consistent with P68b/P69: a reference level
carries no directional information a mirror does not.

**§4 What is LEFT — the useful table.** Median pips price still travels from each
ET hour (EURUSD IS): hour 3 (London KZ) **56.3**, hour 7 (NY AM open) **46.3**,
hour 9 **41.1**, hour 11 **29.4**, hour 13 **17.7**, hour 16 **8.2**. Monotonic
decay, resetting at 20:00 ET (00:00 UTC).

**A 30-pip target at ET 11 asks for MORE than the median remaining daily travel** —
and the NY AM killzone runs to 10:00 ET, so late-killzone entries are asking for
nearly all of what a typical day has left. This is a reachability statement, not
a quality one, and it is the mechanism P67 was reaching for before the lookahead
destroyed it.

**§5 Target demand — suggestive OOS, UNTESTABLE in IS.** OOS declines monotonically
(≤1.0× WR 51.1% / PF 5.37 → 1.0-1.5× 37.4% / 4.13 → >1.5× 21.1% / **0.53**), but
IS is non-monotonic on tiny cells (n=19/26/5) because **86% of IS trades sit in one
bucket** — IS days were big enough that almost nothing was high-demand. One split
with a pattern and one split with no variation is not a validated finding. The
population shift IS the finding, and it is §1's.

### P74 — every ENTRY measured against the DAILY FVG / PD array (BUILT 2026-09-13)

**The gap it fills.** Everything on the draw axis so far classified the TARGET
(`_target_pd_array` — fvg/ob/projection) or the distance to price EXTREMES
(`_target_rung`, now dead). Nothing ever asked the entry-side question: **at the
moment we pull the trigger, how far is the fill from the DAY's gap, and are we
trading WITH that daily draw or AGAINST it?**

**`_entry_pd_context(pair, direction, entry, t)`** — scans the daily series for
unmitigated FVGs (classifying inverted ones as `ifvg` via `latest_inversion`) and
order blocks, and reports the NEAREST of each against the actual fill price:

| Column | Meaning |
|---|---|
| `d1_fvg_dist_pips` | pips from entry to the nearest unmitigated daily FVG (**0.0 when inside it**) |
| `d1_fvg_align` | `with` — the gap points the way we trade / `against` — it points the other way |
| `d1_fvg_pos` | `inside` / `ahead` (we travel toward it) / `behind` |
| `d1_pd_type` | nearest daily PD array of ANY kind: `fvg` \| `ifvg` \| `ob` (the gap wins a tie, per the trader's ranking) |
| `d1_pd_dist_pips`, `d1_pd_align` | its distance and alignment |

**`align` and `pos` are independent and both are reported.** A gap can point our
way yet sit BEHIND us (a spent draw), or oppose us and sit AHEAD (the thing we are
trading into). Collapsing them into one "aligned" flag would hide exactly the case
the trader asked about.

**⚠️ COMPLETED daily candles only — `d = bars[:-1]`.** `bars_up_to` returns the
still-FORMING bar (`STRICT_BAR_CLOSE` is off by design) and a forming DAILY bar
carries the whole day's High and Low, including hours that have not happened yet.
A gap read off it — or worse, a MITIGATION judged by it — would make the column a
function of the trade's own outcome. That is the lookahead that voided P67/P70/P72
and P73 §1 (seven occurrences this session); `_market_profile`'s `d_bars[-4:-1]`
is the convention that was always right. Verified by `ast.unparse` with comments
stripped: the slice is code, and neither scanner is ever handed the raw series.

**Analytics only — gates nothing, sizes nothing.** `ENTRY_PD_ENABLED=1`,
`ENTRY_PD_TF="D"`. Computed once per opened trade, after the entry is committed.

**Report: "Entry vs the DAILY FVG / PD array (P74)"** — four tables: the headline
`with` vs `against` share ("how much we align") with WR/PF/median distance; WR/PF
by distance bucket (inside / 0-10 / 10-25 / 25-50 / 50-100 / >100 pips);
`align × pos`; and the nearest PD array of any kind split by type × alignment.

**Verified:** fixture drive of the method (gap ahead / behind / inside, long and
short, the empty case, and that appending a huge forming bar changes NOTHING);
static audit that all six columns are plumbed **4×** each (base open, mm_golden
open, BOTH `_close_leg` whitelists) per the P47/P48 column lesson; and the report
block driven end-to-end on a stub frame — a build whose only output is a column
is never exercised by `py_compile`.

**⚠️ `_publish_backtest_report` did NOT honour `NO_PUSH=1`** though its docstring
claimed it. Driving it on a stub frame to test the new table therefore **committed
and pushed a fake 300-row report over the real one** (`c1c20a0`, reverted in
`915c0a9`). Now fixed — the writer returns before the git block when `NO_PUSH=1`.
Any future stub-drive of that function would have done the same thing.

**NOT RUN — `data/histdata/` is empty in this session and `www.histdata.com` is
blocked by the egress policy**, so the M1 series cannot be self-served here. Run
where the data lives:

```
$env:RANGE_BIAS_ENABLED=$null; $env:STRUCT_BIAS_ENABLED=$null; $env:MSS_REQUIRE_DXY=$null; $env:TARGET_RUNG_SKIP_FAR=$null; $env:TARGET_RUNG_FAR_MULT=$null; $env:TARGET_RUNG_NEAR_MULT=$null
python run_backtest_histdata.py                  # full 4yr — must reproduce 736 / 43.9% / PF 4.01 / -13.24%
python run_backtest_histdata.py --years 2022 2023
python run_backtest_histdata.py --years 2024 2025
```

Baseline must reproduce exactly (the build is analytics-only, so anything else is
a regression) and `dxy_real_used` must be ABSENT from the gate funnel.

**Read the LIFT between `with` and `against`, not the raw WR.** The base strategy
is a REVERSAL model, so a large `against` share is expected, not a defect — the
question is only whether the two buckets separate, and whether they separate the
same way in BOTH splits. The precedent here is unkind: eight studies on this axis
have measured null, and every one that looked clean first turned out to be a bug.

### P74 RESULT (RAN 2026-09-13, full 4yr) — the align split is NULL; `align` and `pos`
### turn out to be COLLINEAR, which reframes what the columns actually measure

Verified clean before reading: header `2022–2025 (4 yr)`, baseline exact at
**736 / 43.9% / PF 4.01 / −13.24%**, `dxy_real_used` absent, no P70/P72 arm
counters. 731 of 736 entries had a daily gap on the chart (5 did not), so the
scan is working.

**The headline, and it answers the question asked:**

| Align | Trades | WR | PF | med dist |
|---|---|---|---|---|
| **with** the daily FVG | 287 (**39.3%**) | 42.2% | **4.09** | 44.5 pips |
| **against** it | 444 (**60.7%**) | 45.3% | **4.03** | 11.4 pips |

**PF 4.09 vs 4.03 and the WR runs the OTHER way (+3.1pp to `against`).** As a
binary, daily-FVG alignment has no discriminating power. The 60.7%-against share
is not a defect — this is a reversal model, so delivering into the day's opposing
gap is what it is built to do.

**⚠️ The build's own claim was wrong: `align` and `pos` are NOT independent.**
They are logically independent and empirically COLLINEAR:

| Align | Pos | Trades | WR% | PF |
|---|---|---|---|---|
| with | behind | 250 | 40.0% | 3.44 |
| against | ahead | 236 | 47.9% | **5.10** |
| against | inside | 156 | 42.9% | 3.14 |
| with | inside | 36 | 58.3% | **14.32** |
| against | behind | 52 | 40.4% | 2.69 |
| with | ahead | **1** | — | — |

The single `with`+`ahead` trade is GEOMETRY, not a bug. A bullish FVG forms on an
up-displacement so it sits BELOW price, and a close back under it marks it
mitigated — an unmitigated bullish gap ABOVE price is nearly impossible. So
`with` ≈ `behind me` and `against` ≈ `ahead of me`, and the median-distance split
(44.5 vs 11.4) follows from the same fact: a gap behind us has been travelled away
from, one ahead is the one we are approaching. **Both columns mostly restate "did
the last daily displacement go my way, or am I travelling into it."** Two
"independent" readings of the same geometry is not two readings.

**Distance is non-monotonic** — inside 4.24 / 0-10 **2.66** / 10-25 5.15 / 25-50
6.54 / 50-100 3.97 / >100 **2.37**. The only clean read is that >100 pips from the
day's gap is the worst cell (WR 32.6%). The 0-10 dip breaks any "closer is better"
story.

**Nearest PD array of any kind:** `ob`+`against` at median distance **0.0 pips**
runs PF **7.25** on 104 trades — entering right at a daily order block that opposes
us. `fvg` splits 3.57 / 3.67 with/against (null, as above).

**Two buckets worth splitting — caveat FIRST.** PF on the full compounding run is
PATH-WEIGHTED: a bucket that happens to fire at high equity looks better
regardless of quality. Per-split PF is the test, and even that has failed here
(P48's HTF OB: +10.0pp IS → +0.9pp OOS; P68's `target_pd`: 2.2× → 1.18×).

1. **`with`+`inside`** — 36 tr, WR 58.3%, PF 14.32. Exactly the trader's idea:
   filled INSIDE a daily gap pointing our way. Small, distinctive, high-PF — the
   shape of every lever that ever shipped here (P9 fired 15×, P41 91×). But 36
   trades splits to ~18 per half: **too few to validate.** Expect unresolvable,
   not confirmed.
2. **`against`+`ahead`** — 236 tr, PF 5.10 vs 4.01 overall. Large enough to split.
   This is the reversal delivering INTO the opposing daily gap — the gap is the
   draw, which is coherent with the model. But it is **32% of the book**, and P70
   ARM 1 showed a multiplier on a bucket that size is leverage, not selection.
   (`risk_cap_skip` is absent in this run — `risk_cap_ok` 722 = `entry_opened` 722
   — so there IS headroom, but read that counter on any arm that sizes it.)

**NEXT — the splits decide all of it:**
```
python run_backtest_histdata.py --years 2022 2023
python run_backtest_histdata.py --years 2024 2025
```
Read `with`/`against`, the align × pos cells, and the `ob`/`against` row in each
half. A bucket must hold PF > 1 in BOTH **and keep its magnitude** (criterion #3),
or nothing comes of it.

### P74 IS/OOS (RAN 2026-09-13) — alignment CLOSES null. The only structure that
### survives is DISTANCE, and it was not the thing being tested.

Both splits clean and exact: IS **355 / 43.1% / 3.37 / −13.24%**, OOS
**385 / 44.4% / 4.28 / −10.21%**, no arm counters, `dxy_real_used` absent.

**The alignment headline INVERTS across the halves:**

| | IS (40.0% `with`) | OOS (41.5% `with`) |
|---|---|---|
| with | WR 43.0% / PF **3.72** | WR 40.5% / PF 4.07 |
| against | WR 43.2% / PF 3.09 | WR **47.2%** / PF **4.63** |

`with` wins on PF in IS, `against` wins in OOS, and the WR gap runs 0.2pp one way
then 6.7pp the other. Sign-unstable — the P47 `narrative_rate` signature.
**Daily-FVG alignment has no discriminating power. P74's question is answered null,
the ninth on the analysis axis.**

**Both full-run candidates failed, and the caveat that killed them was the right one
(PF on the compounding run is path-weighted, not a bucket property):**

| Bucket | Full 4yr | IS | OOS |
|---|---|---|---|
| `against`+`ahead` | PF 5.10 | PF **3.06** (BELOW its 3.37 baseline) | PF 7.43 |
| `ob`/`against` | PF 7.25 | WR **30.4%** / PF 2.04 | WR **71.1%** / PF 22.00 |
| `with`+`inside` | PF 14.32 | n=13, WR 53.8% | n=22, WR 54.5% |

`ob`/`against` swings **30.4% -> 71.1% WR on comparable n (46 vs 45)**. That is not
an edge degrading, it is a coin landing differently twice — and it was the
highest-PF cell on the full run. `with`+`inside` keeps its win rate across halves
but on 13 and 22 trades, where the standard error is ~14pp: unresolvable, exactly
as predicted. **Nothing ships off `align`, `pos`, or `d1_pd_type`.**

**⚠️ The one cell with structure that survives is DISTANCE — not alignment:**

| Dist from daily FVG | IS WR / PF | OOS WR / PF |
|---|---|---|
| inside | 48.1% / 4.25 | 43.0% / 3.48 |
| 0-10 | 31.0% / **2.15** | 44.7% / **2.45** |
| 10-25 | 50.0% / 4.41 | 50.0% / 5.75 |
| **25-50** | 44.0% / **6.62** | 50.8% / **7.46** |
| 50-100 | 46.2% / 3.22 | 43.5% / 5.06 |
| >100 | **28.6%** / 0.94 | **32.5%** / 3.96 |

A sweet band at 10-50 pips with both extremes weaker, in BOTH halves: 25-50 is the
top PF bucket in both (6.62 / 7.46, same ballpark), >100 the worst WR in both
(−14.5pp / −11.9pp vs baseline), 0-10 near-worst PF in both. On its face that
passes all three not-curve-fit criteria — the first cell in this study to do so.

**Two reasons NOT to act on it yet, stated so a future session does not overread it:**
1. **Multiple comparisons.** Roughly twenty cells were read across four tables and
   two splits. One lining up is near what chance delivers, and **no hypothesis
   predicted "25-50 pips" in advance** — it was found by looking. A pre-registered
   band would be worth more than this one.
2. **`>100` is NOT a skip candidate.** OOS PF is 3.96 — a profitable bucket with a
   low win rate, not a losing one. P8 gated a PF 0.13/0.16 bucket and still cost
   ~R31M of compounding; removing a PF-3.96 bucket has a far worse prior.

If anything is tested here it is a SIZE-UP on 25-50 (134 trades, 18% of the book —
the P19/P41 scale, not P70 ARM 1's 69%), and it must be read against `risk_cap_skip`
per the ARM 1 lesson, on the FULL continuous run.

**Minor:** `ifvg` as the nearest daily PD array fired 3 times in 4 years (all OOS,
all losers). That branch essentially never occurs — the daily gap is either live or
mitigated, rarely inverted-and-nearest.

### ⚠️ THE PUSHED REPORT WAS A SUBSET OF THE RUN (FOUND + FIXED 2026-09-13)

**The user had to send a screenshot to show me tables the backtest had already
measured.** That is a defect in the tooling, not in how they reported it.

`data/backtest_report.md` is built by `_publish_backtest_report` from an explicit
list of sections. But a large block of analytics in `main()` is **`print`-only** and
was never written into it:

- `=== Draw on liquidity (target type) — all trades ===`
- `=== Draw on liquidity — initial vs pyramid legs (winners) ===`
- `=== Winning trades — totals by session ===`
- `=== Session-open side breakdown (above/below open) ===`
- `=== P26 — Session-open + daily-open pattern ===`

So every pushed report since these were added has been a SUBSET of what the run
measured, and the only way to see the rest was the terminal. Same shape as the
P47/P48 column bug and the P63 counter bug: **output that exists only at one call
site is invisible until something forces it end-to-end.**

**Fix — tee the whole run, don't enumerate sections.** `main()` now installs a
`_Tee` on `sys.stdout` as its first action and delegates to `_main()`; the full
transcript is written to **`data/backtest_console.txt`** and `git add -f`-ed
alongside the report. Enumerating the missing tables would have fixed today's gap
and re-opened it the next time someone adds a `print`. The tee carries every future
block automatically. `_Tee.__getattr__` delegates to the real stdout so `isatty`,
`encoding` and `fileno` still behave; the swap is in a `try/finally`.

**Read `data/backtest_console.txt` alongside `data/backtest_report.md` from now on.**

**Two things visible in that block for the first time (OOS 2024-25 only — single
split, NOT findings):**
- **Session-open side:** `below open` 33 tr / WR **54.5%** / avg R396 vs
  `above open` 347 tr / WR 43.5% / avg R177. Large gap, tiny minority bucket.
- **P26 SOJ inverts:** dual (+2) 100 tr / 41.0% / PF 3.71, single (+1) 246 tr /
  45.1% / PF 4.24, **no SOJ pattern 39 tr / 48.7% / PF 6.46.** More session-open
  confirmation reads WORSE, monotonically — the opposite of P26's premise.

Both need the IS half before they mean anything, and both are now in the pushed
transcript so the comparison is possible without a screenshot.

### P26 SOJ + session-open side, BOTH SPLITS (RAN 2026-09-13) — perfect mirror
### images across the halves. NOISE, not an inversion. Nothing to revert.

First reading made possible by the console transcript (see the fix above) — these
tables have never been in a pushed report. IS run clean and exact: **355 / 43.1% /
3.37**, no arm counters, `dxy_real_used` absent.

| Bucket | IS trades / WR / PF | OOS trades / WR / PF |
|---|---|---|
| SOJ dual (+2) | 123 / **48.0%** / 3.35 | 100 / **41.0%** / 3.71 |
| SOJ single (+1) | 188 / 41.5% / 3.07 | 246 / 45.1% / 4.24 |
| no SOJ pattern | 44 / **36.4%** / 4.87 | 39 / **48.7%** / 6.46 |

**IS is monotonically DOWN as confirmation decreases — exactly P26's premise. OOS
is monotonically UP — exactly against it.** Both halves perfectly ordered, in
opposite directions, on comparable n.

**I flagged this as a possible inversion off the OOS half alone and that was
wrong.** P26 is not inverted; it is NON-PREDICTIVE, and the OOS ordering was one
side of a coin flip. Nothing to revert. It would have been operationally moot in
any case: P26 is conviction-saturation-inert (`low_conviction: 0` in every run),
so the factor changes no entries unless it is ever made a gate or a sizing lever —
which this result says it must not be.

**Session-open side breakdown — same shape:** `below open` is the WORSE bucket in
IS (36 tr / 36.1% / avg R127) and the BETTER one in OOS (33 tr / 54.5% / avg R396);
`above open` 300 / 45.3% IS vs 347 / 43.5% OOS. Sign-unstable on ~35 trades a side.

**One thing that DOES hold: `no session` is the worst cell on the board** — IS
19 tr / **WR 21.1%**, confirming the note carried from the P26 draw-on-liquidity
tables. That label is consistently bad in both halves.

**Draw-on-liquidity by target family (IS, first time in a pushed artifact):**
`equal_hl` 25 tr / **60.0%** / avg R217 · `pdh_pdl` 28 / 42.9% / R176 ·
`swing` 41 / 43.9% / R122 · `fib_extension` 220 / 41.8% / R131 (the volume) ·
`ith/itl_liquidity` 6 trades, negative. The `equal_hl` cell is the standout but
sits on 25 trades — treat it exactly like the 36-trade `with`+`inside` cell in P74:
interesting, not validated. Pair it against the OOS transcript before reading
anything into it.

**Method note.** This is the third time in one session that a monotonic
single-split ordering dissolved on the other half (P67's rung, P74's `ob`/`against`,
now SOJ). A clean ordering in one split is worth roughly nothing on its own; the
mirror-image case is the cheapest possible reminder of that.

### ⚠️ TARGET-FAMILY CLAIM CORRECTED (RAN 2026-09-13, both splits, clean)
### `pdh_pdl` is NOT the best target family — it is beaten by `fib_extension` OOS

First per-split reading of the draw-on-liquidity family table, now that the console
transcript is pushed. Both runs clean and exact (IS 355 / 43.1% / 3.37; OOS 385 /
44.4% / 4.28), no arm counters. The OOS transcript's SOJ table matches the earlier
screenshot to the decimal — the tee is faithful.

| Target family | IS trades / WR / avg P&L | OOS trades / WR / avg P&L |
|---|---|---|
| fib_extension | 220 / 41.8% / R131 | 193 / **48.7%** / **R232** |
| equal_hl | 25 / **60.0%** / R217 | 45 / 44.4% / R307 |
| pdh_pdl | 28 / 42.9% / R176 | 54 / **37.0%** / R126 |
| swing | 41 / 43.9% / R122 | 49 / **38.8%** / **R85** |
| round_number | 30 / 43.3% / R108 | 21 / 52.4% / R156 |
| pwh_pwl | 5 / 40.0% / R28 | 6 / **0.0%** / −R236 |
| ith/itl_liquidity | 6 / 17% / negative | 17 / 41% / R175 |

**The claim carried in the P49-P56 analytics note — "`pdh_pdl` is the best target
family, 47 trades / 53.2% WR / +R261 avg, roughly triple `fib_extension`" — does
NOT survive the split.** `pdh_pdl` runs 42.9% → **37.0%** and is beaten by
`fib_extension` in OOS on BOTH win rate (48.7% vs 37.0%) and average P&L (R232 vs
R126). The original figure came from the P26-era full-4yr table on a different
config and trade population; **as a per-split claim it is false and should not be
cited.** Nothing was ever built on it, so nothing needs reverting — but it was
sitting in the brief as an established fact.

**`equal_hl` behaved exactly as a 25-trade cell should:** 60.0% IS → 44.4% OOS.
Flagged as unvalidated when first seen; confirmed unvalidated. Same lesson as P74's
`with`+`inside` (36 tr) and `ob`/`against` (30.4% → 71.1%).

**The one family claim that DOES hold in both halves:** `swing` is the weakest
large bucket — lowest average P&L of the big families in both splits (R122 / R85),
consistent with what the brief already said.

**`fib_extension` is not the poor relation it is sometimes described as.** It
carries most of the volume (220 / 193) AND has the best OOS average P&L of any
family with real n. Consistent with the (now-corrected) P67 finding that a NEAR fib
is an excellent target.

### P75 — THE FVG HAS NEVER BEEN A SELECTABLE TARGET (FOUND 2026-09-13, fix default OFF)
### Raised by the trader: "nothing was said about fvg for internal liquidity."

**The observation that found it:** the draw-on-liquidity target table has **no `fvg`
row and no `ob` row** — in EITHER split. Not zero-win: ABSENT. Across all 740 trades
the engine has never once selected a fair value gap as its target. I read that table
twice and reported on the families that DID fire without noticing the one that
didn't. The families are registered (`_targets_in_series`, backtest.py:2626/2629);
they simply never survive.

**Two independent bugs, stacked. Either alone is enough to starve it.**

1. **Mitigation rule contradicts the project's own ICT Ep-9 rule.**

| Scanner | Rule | Used by |
|---|---|---|
| `_scan_htf_fvgs` | full body **CLOSE through the FAR side** | P9, P74, `target_pd` |
| `_targets_in_series` | a **WICK touching the NEAR edge** | target selection |

   Verified on a fixture: a bar whose low kisses the top of a bullish gap and closes
   well above it reads **mitigated=True** under the target rule and **False** under
   Ep-9. **Reaching a gap as a target requires travelling INTO it**, which trips the
   near-edge rule by construction — the rule is self-nullifying for its one purpose.

2. **`nearest_unmitigated` requires `g.direction == direction`** — for a LONG, a
   BULLISH gap ABOVE price. P74 measured that exact configuration at **1 occurrence
   in 731 trades**: a bullish gap forms on up-displacement so it sits BELOW price,
   and a close back under it marks it spent. For a TARGET the formation direction is
   irrelevant — what matters is that the gap is UNFILLED and AHEAD (the `zone_ahead`
   reasoning already validated in P73).

**Why this is structural, not cosmetic.** In ICT the highs/lows are EXTERNAL range
liquidity and the FVG is INTERNAL range liquidity; the draw alternates between them.
Every family the engine can currently select is external (`equal_hl`, `pdh_pdl`,
`pwh_pwl`, `ith/itl_liquidity`, `swing`) or a pure projection (`fib_extension`,
`round_number`). **The one internal-liquidity family is silent, so the engine has
only ever been able to aim at external liquidity.** No study in this book would have
surfaced that, because every one of them read the families that fired.

**The sharpest supporting number:** P68's `target_pd` classifier — which uses the
CORRECT Ep-9 scanner and asks only whether the chosen price happens to LAND on a
gap — puts FVG at **PF 4.64 vs 2.64 for a bare projection** on the honest 4yr run.
So a gap is the best thing a target can coincide with, and the engine cannot
deliberately choose one.

**Built behind `FVG_TARGET_FIX=0` (default OFF → byte-identical).** When ON,
`_targets_in_series` uses Ep-9 close-through-far-side mitigation AND selects the
nearest unfilled gap POSITIONALLY ahead, regardless of how it formed. `ob` is left
alone deliberately — `nearest_unmitigated_ob` carries the same `direction ==`
constraint, but one variable at a time.

**Verified:** fixture comparing both mitigation rules on the kiss and the
trade-into cases; and an end-to-end drive of `_targets_in_series` where an unfilled
gap below price yields `families: ['round_number']` with the flag off and
`['fvg', 'round_number']` with it on (a BULLISH gap selected on a SHORT — exactly
the case the direction filter excluded).

**⚠️ This CHANGES THE TRADE SET — it is target SELECTION, not analytics.** Full
protocol required; the nearest-qualifying rule still applies, so a gap only wins when
it is the nearest candidate clearing `MIN_PIPS_TARGET` and the RR floor.

```
python run_backtest_histdata.py                              # baseline: must be 736 / 43.9% / 4.01 / -13.24%
$env:FVG_TARGET_FIX=1; python run_backtest_histdata.py       # full 4yr
python run_backtest_histdata.py --years 2022 2023
python run_backtest_histdata.py --years 2024 2025
$env:FVG_TARGET_FIX=$null
```
Read the `fvg` row in the draw-on-liquidity table (it should EXIST for the first
time), and `risk_cap_skip` per the P70 ARM-1 lesson. Ship gate unchanged: full-4yr
equity up with MaxDD held, both splits positive and same-ballpark.

**⚠️ Precedent cuts both ways here.** Changing target selection toward FURTHER draws
has failed repeatedly (`HTF_TARGET_PREF` −22% MaxDD, `TRAIL_AT_TP` −49%, TP-runner
−75%). But this does NOT force a further target — it adds a candidate to the
nearest-qualifying pool, which is how P17 added ITH/ITL successfully (+R4.86M, MaxDD
unchanged). The gap may well be NEARER than the fib that currently wins.

### P75 RESULT (RAN 2026-09-13, all three runs) — 🟡 PASSES THE GATE, MARGINALLY.
### Decision pending: shipping it re-anchors the documented baseline.

All runs clean (no arm counters, `dxy_real_used` absent). **The `fvg` row EXISTS in
the draw-on-liquidity table for the first time in the project's history.**

| Metric | Baseline full 4yr | `FVG_TARGET_FIX=1` | |
|---|---|---|---|
| Trades | 736 | 730 | −6 |
| WR | 43.9% | 43.7% | −0.2pp |
| **PF** | 4.01 | **4.01** | identical |
| **MaxDD** | −13.24% | **−13.24%** | **identical to the decimal** ✓ |
| **Equity** | R140,576 | **R142,283** | **+R1,707 (+1.2%)** ✓ |
| Withdrawn | R132,020 | R133,793 | +R1,773 ✓ |
| Working MaxDD | 21.89% | **21.58%** | improved ✓ |

**Both splits positive:** IS equity R48,421 → R48,960 (+1.1%), MaxDD −13.24% held,
PF 3.37 → 3.31. OOS equity R75,333 → R76,631 (+1.7%), MaxDD **−10.21% → −9.59%**,
PF 4.28 → **4.33**. Equity up in ALL THREE runs with MaxDD held or improved — the
clean-lever signature of P18/P19/P41.

**NOT a silent removal** (the P70 ARM-1 failure mode): `risk_cap_skip` 304 → **310**
full-4yr, 139 → 149 OOS. ARM 1's was 414 against a baseline of ~0 — that is what a
lever converting into a mass skip looks like. This is +6.

**⚠️ The magnitude is an order of magnitude below anything shipped on merit here.**
P41 +57%, P23 +36%, P18 +135%, this **+1.2%** — well inside the range a slightly
different trade set can produce by walking a slightly luckier compounding path.

**And the FVG bucket is NOT the source of the gain.** It is the weakest-hit-rate
family in all three runs:

| | full 4yr | IS | OOS |
|---|---|---|---|
| fvg trades | 62 | 35 | 27 |
| **WR** | **35.5%** | 34.3% | 37.0% |
| vs book WR | −8.2pp | −8.4pp | −7.3pp |
| avg P&L | R154 | R130 (fib R138) | **R97** (fib R250) |

62 trades producing 8.5% of the book but only **6.8% of P&L** — slightly UNDER its
weight. The low hit rate is the one thing consistent across all three runs and at
the same magnitude: **gaps are materially harder to reach than what they displaced**,
i.e. the gap tends to win selection by sitting FURTHER out, not nearer. So the +1.2%
comes from the altered trade set's path, not from FVG targets being good — which is
exactly the kind of gain that can flip on different data.

**THE DECISION, stated because it is not mine to make.** Shipping means flipping the
default, which changes the documented baseline from **736 / 43.9% / 4.01 / −13.24%**
to **730 / 43.7% / 4.01 / −13.24%** — and the working agreement treats that baseline
as the regression anchor for every future change. Re-anchoring the whole book for
+1.2% is a real cost.

- **For shipping:** this is a CORRECTNESS fix, not a tuning knob. With the flag off,
  internal range liquidity remains structurally invisible as a draw no matter what
  future work is done on it, because of two bugs — a mitigation rule contradicting
  the project's own ICT Ep-9 standard, and a direction filter demanding a
  configuration that occurs once in 731 trades. It also passes all three gate
  conditions on its own numbers.
- **Against shipping:** +1.2% is not a demonstrated edge, the fvg bucket
  under-performs its weight, and the anchor has value.

`FVG_TARGET_FIX=0` remains the default until the trader decides.

### P76 — the daily FVG as a STANDING DRAW (BUILT 2026-09-13, NOT run)
### I measured the wrong unit in P75 and the trader had to say so twice.

**The correction, stated plainly.** P75 reported that FVG-targeted trades win
35.5% and called the gap "the weakest-hit-rate family". **That is arithmetic, not
evidence.** A daily gap sits tens to hundreds of pips away and a single intraday
trade carries a ~10-pip structural stop, so of course one trade rarely reaches it.
Judging a multi-day objective by one intraday trade's hit rate answers a question
nobody asked, and I presented it as though it counted against the gap.

**What the trader actually asked for, twice:** treat the gap as a DRAW ON
LIQUIDITY that persists until filled, and count **how many entries the algo made
AIMING at it across that window**. The unit is the EPISODE, not the trade.

**`scripts/fvg_draw_episodes.py`** — for every daily FVG, from formation to fill:
- duration in days, and whether it was ever filled at all
- `toward` entries (direction aims at the gap POSITIONALLY — gap above ⇒ a long
  aims at it), `away` entries, `inside` entries (price within the gap, so no
  direction aims at it)
- **§2 is the headline:** episodes with ≥1 aimed entry, total/median/max toward
  entries per episode — the number P75 never produced.

**The control is internal and needs no mirror band.** `toward` vs `away` are both
the algo's own entries, same pair, same episode, same gates. If aiming at the
day's gap is worth anything, the two buckets separate. (A mirror band was the
right control for P68b, which asked whether RAW price is pulled; it is the wrong
one here, where the population is already the algo's filtered entries.)

**⚠️ COMPLETED daily candles only**, and fill = full body CLOSE through the FAR
side (ICT Ep 9) — the engine's `_scan_htf_fvgs` rule, NOT the near-edge wick rule
P75 found in `_targets_in_series`. A forming daily bar would make both the gap and
its fill a function of the outcome; that exact bug has appeared seven times here.

**⚠️ RETROSPECTIVE BY CONSTRUCTION — and that IS the question.** "Until it was
eventually reached" uses the fill date, unknowable at entry. So the episode
framing DESCRIBES how entries distributed around a draw; it is not a tradeable
signal by itself. The half that IS knowable live is the toward/away split at entry
— the gap's existence and position are known then. **Any lever must be built on
that half only.**

**Scope limit worth stating:** this counts entries the algo TOOK, not opportunities
it declined. Counting the latter needs `reject_log`, which is a separate build.

**Verified:** selftest covers gap detection both directions plus the size floor,
`fill_index` including the case that must NOT fill (a close INSIDE the gap), and
`aim` on both gap sides × both trade directions × the inside/edge case. Driven
end-to-end on synthetic M1 with a stubbed loader and dump, where the gap sits
BELOW the entry so the shorts must land in `toward` and the longs in `away` — and
they do, with the P&L splitting exactly as constructed.

**Run (needs the dump, so the backtest first):**
```
python run_backtest_histdata.py
python scripts/fvg_draw_episodes.py
```

### P76 RESULT (RAN 2026-09-13) — the algo BARELY TRADES the daily gap as a draw.
### 4 of 5 episodes get ZERO aimed entries. That is the answer, and it is structural.

**§1 — the gaps behave exactly as the trader's model says.**

| split | gaps | filled | fill% | med days | p90 days |
|---|---|---|---|---|---|
| IS | 409 | 391 | **95.6%** | **9.0** | 151.0 |
| OOS | 389 | 352 | **90.5%** | **5.5** | 63.8 |

A daily FVG is a persistent objective: it fills ~90-96% of the time and takes a
median 5.5-9 days, with a long tail.

**§2 — THE HEADLINE, and it is the number P75 never produced:**

| split | episodes | with ≥1 aimed entry | toward | med/ep | max/ep |
|---|---|---|---|---|---|
| IS | 409 | **93 (23%)** | 164 | **1.0** | 7 |
| OOS | 389 | **79 (20%)** | 109 | **1.0** | 6 |

**Roughly 4 of every 5 daily gaps form, live for days, fill — and the algo never
once points at them.** Where an aimed entry does occur the MEDIAN is ONE, across an
episode lasting 5-9 days. The engine is not trading the daily gap as a draw in any
meaningful sense. That is a COVERAGE fact, not a verdict on the gap, and P75's
"35.5% hit rate" obscured it completely by measuring the wrong unit.

**§3 — toward vs away: WR is consistent, PF is not.**

| split | bucket | trades | WR | PF |
|---|---|---|---|---|
| IS | toward | 126 | **45.2%** | 2.95 |
| IS | away | 157 | 40.1% | **3.22** |
| OOS | toward | 147 | **47.6%** | **4.73** |
| OOS | away | 129 | 43.4% | 4.32 |

**Win rate favours `toward` in BOTH splits at the same magnitude — +5.1pp and
+4.2pp.** Same sign, same ballpark: criteria 2 and 3 satisfied on WR, which very
little in this book has managed. **But PF inverts** (toward worse in IS, better in
OOS). Trades pointing at an unfilled daily gap win MORE OFTEN and do not make MORE
MONEY — the direction is right, the payoff does not follow.

**⚠️ CAVEAT 1, and it is serious: 605 of 736 entries (82%) were STRADDLED** — an
unfilled daily gap above AND below. For four entries in five, "toward" is close to
an arbitrary label, since the trade aims at one gap and away from another. The
+5pp WR is measured on a classification that is ambiguous most of the time.
**The next cut is the UNAMBIGUOUS subset** — entries with a live gap on one side
only, or where one gap is materially nearer than the other. Until that is run, §3
is suggestive, not a finding.

**⚠️ CAVEAT 2 — my own reporting inconsistency.** §2 splits episodes by when the
GAP FORMED; §3 splits trades by TRADE DATE. An episode formed in Dec 2023 that
receives entries in 2024 lands in IS in §2 and OOS in §3. Totals reconcile
(431+305 = 355+381 = 736) but the two tables are NOT directly comparable, and the
script should use one convention.

**What this opens.** If the gap is a valid draw, the untapped population is large —
~80% of episodes currently get nothing. But P68b measured the gap's pull on RAW
price at zero lift against a mirror band, so "aim at more gaps" is NOT supported by
that evidence. The one thing pointing the other way is §3's WR consistency, and it
sits on an 82%-ambiguous classification. **Resolve the straddle before building
anything.**

### P76b — the UNAMBIGUOUS subset (BUILT 2026-09-13, NOT run)
### The cut that decides whether P76 §3's +5pp win-rate gap is real

**The problem it fixes.** P76 §3 found `toward` beating `away` on win rate in BOTH
splits at the same magnitude (+5.1pp IS / +4.2pp OOS) — criteria 2 and 3 satisfied,
which very little in this book has managed. But **605 of 736 entries (82%) were
STRADDLED**: an unfilled daily gap above AND below. For four entries in five the
trade aims at one gap and away from another, and which one counts as "the" draw is
settled by a few pips of distance. A both-splits result measured on a label that is
ambiguous most of the time is not a finding; it is a finding-shaped thing.

**`ambiguity(d_above, d_below, dominance)`** — pure, unit-tested, classifies every
entry by how trustworthy its `toward`/`away` label is:

| bucket | meaning |
|---|---|
| `one_sided` | a live unfilled daily gap on ONE side only — no competing draw |
| `dominant` | gaps both sides, but the near one is ≤ `DOMINANCE`× the far one's distance (default 0.5, i.e. at least 2× closer) |
| `ambiguous` | two comparable draws — the label is a coin flip |
| `inside` | price is within a gap; **excluded from both cuts** — no direction aims at a gap you are already in |

**§4 reports all four, and `ambiguous` is the internal control.** If aiming at the
day's gap carries information, the `one+dominant` cut should be SHARPER than §3 and
`ambiguous` flatter. If the lift is flat everywhere — or lives only in the ambiguous
bucket — §3 was the straddle, and the answer is null. A `WRlift` column makes the
toward-minus-away gap readable per subset per split without arithmetic.

**Caveat 2 from the first run is fixed: ONE split convention.** §2 previously dated
episodes by GAP FORMATION while §3 dated trades by TRADE DATE, so the two tables
could not be compared even though their totals reconciled. Now every table dates a
thing by its own date — an episode by when its gap became knowable, a trade by its
own open time — and §2 counts only entries from the episode's own half, printing
how many cross-boundary entries that excludes.

**Verified:** selftest covers the dominance threshold in both directions, exactly AT
the threshold vs just over it, the symmetric case, a non-default threshold, the
degenerate pair, and the split map. Then driven END-TO-END on a synthetic fixture
whose gaps are asserted before the drive is trusted — one pair carrying exactly ONE
gap (so every entry is genuinely one-sided) and one carrying a gap above AND below
at controlled distances, producing hand-computed `dominant`, `ambiguous`, `inside`,
`no_gap` and cross-boundary cases. **Every cell in the report matched the
hand-computed answer**, including the distance tie and the cross-boundary count.
Per the project rule that pure-logic tests never exercise plumbing.

**Run (needs the dump, so the backtest first):**
```
python run_backtest_histdata.py
python scripts/fvg_draw_episodes.py
```
Read §4's `WRlift` column in BOTH splits before anything else in the file.

### P76b RESULT (RAN 2026-09-13) — 🔴 NOT RESOLVED, and it CANNOT BE on this dataset.
### The straddle was not the whole story, but nothing here clears one standard error.

Dump is the clean 736-trade book (355 IS / 381 OOS). The split-convention fix behaved
exactly as designed: **76 cross-boundary entries**, all of them OOS trades against
IS-formed gaps (an OOS gap cannot receive an IS trade), so §2's IS `toward` fell
164 → 126 and now reconciles to §3's IS `toward` of 126 exactly, with OOS 109 + 38 = 147.

**§4, the cut that was supposed to decide it:**

| subset | n | IS WRlift | OOS WRlift |
|---|---|---|---|
| `one_sided` | 116 | +9.1pp | +14.5pp |
| `dominant` | 262 | **−3.2pp** | +7.1pp |
| **`one+dominant`** | 378 | **+3.0pp** | **+7.7pp** |
| `ambiguous` (control) | 181 | **+10.6pp** | −1.8pp |
| §3 all entries | 736 | +5.1pp | +4.2pp |

**Every single cell is under ~1 standard error.** Computed on the pooled-proportion SE
of a difference: one+dominant 0.42 / 1.01 SE, dominant −0.34 / 0.87, one_sided 0.83 /
0.67, ambiguous 0.95 / −0.18, and §3 itself 0.86 / 0.70. **Not one result in this study,
including the original +5.1/+4.2 that motivated it, is distinguishable from zero.**

**The cut failed its own pre-registered prediction.** The build said: if aiming at the
gap is real, `one+dominant` should be SHARPER than §3 and `ambiguous` FLATTER. What
happened:
- IS got **weaker**, not sharper (+5.1 → +3.0), and the OOS/IS spread WIDENED
  (§3 was +5.1/+4.2, tight; the clean cut is +3.0/+7.7, a 2.6× spread — criterion #3
  is worse after the cut, not better).
- The `ambiguous` control is the **LARGEST IS lift on the board (+10.6pp)** — the
  opposite of flat, and by construction that bucket cannot be about aiming at the right
  gap, because there isn't one.
- `dominant`, the biggest clean bucket at 262 trades, **flips sign** (−3.2 / +7.1).

**One thing did improve, and it is worth recording.** §3's PF inversion — the reason
P76 stopped short of calling it a finding — DISAPPEARS in the clean cut. `toward` beats
`away` on PF in BOTH halves (IS 3.14 vs 2.80, OOS 5.55 vs 4.12), where §3 had IS running
the wrong way (2.95 vs 3.22). So the straddle WAS corrupting something. But PF on a
compounding run is path-weighted (the P74 caveat), and the WR cells it sits beside are
all sub-1-SE, so this is a coherence improvement, not evidence.

**⚠️ THE REAL FINDING, and it closes the line: this question is unanswerable here.**
For a 5pp win-rate difference at p≈0.44 to reach 2 SE you need **~790 trades per bucket,
~1,580 in total.** The entire 4-year book is 736 trades and the clean cut is 378. **The
measurement needs roughly four times the whole dataset.** No amount of re-cutting fixes
that — every further subset makes it worse, which is exactly what §4 demonstrated by
splitting 736 into cells of 10 to 115 trades. Do not spend another run narrowing this.

**Verdict: nothing ships off `toward`/`away`.** P76 and P76b both close. The durable
outputs are the two COVERAGE facts, which are large, unambiguous, and need no
significance test:
- **4 of 5 daily gap episodes receive ZERO aimed entries** (84/409 IS, 79/389 OOS), and
  where one does fire the median is ONE across a 5-9 day episode.
- **24% of all entries (177) are filled INSIDE a live daily gap** — a quarter of the
  book, first measured here. They perform mid-pack (IS WR 45.8% / PF 4.53, OOS 41.9% /
  4.39), so it is a description of where the algo trades, not a lever.

**Method note.** The `ambiguous` bucket earned its keep: without it the clean cut's
+3.0/+7.7 reads as a survived result, and the tell that it is noise — a bigger lift in
the bucket where the mechanism cannot operate — would have been invisible. A control
built the same way as the condition, again (P65, P68b, P69, P71 §3). The new lesson is
the arithmetic one: **check the n a hypothesis needs BEFORE building the cut that
splits it.** Six cells of 10-115 trades was never going to resolve a 5pp effect, and
that was computable in advance.

### P77 — WHICH gap fills first (BUILT 2026-09-14, NOT run on real data)
### ⚠️ P76b's closure was WRONG-HEADED. The trader caught it; the correction is theirs.

**What I did and why it was a strawman.** P76 asked whether trades aimed at an
unfilled daily gap do better. 82% of entries had a gap ABOVE *and* BELOW, and I
broke that tie by raw DISTANCE — nearest wins — then called the label
"ambiguous" and closed the line on a sample-size argument.

**The trader's actual rule, which I never tested:**

> "the algo should look at the closest gap not the furthest. The closest
> depending on past price action where we saw a shift in market structure and
> the overall direction — look at the intermarket analysis. We only consider the
> furthest after the closest is reached and we see a shift in market structure."
>
> "You can't tell me the only excuse is theres always 2 gaps. Yes that is the
> case but the market structure tells you which gap will likely be filled first."

**"Closest" never meant geometrically nearest.** It means the one STRUCTURE says
is next, confirmed by the dollar. Two gaps is not ambiguity — it is a question
structure answers, and I substituted a coin flip for the answer.

**Both of P76b's closing arguments fall with it:**
1. *"A 5pp effect needs ~1,580 trades, we have 736."* Required n falls with the
   SQUARE of the effect — 5pp needs ~790/bucket, **15pp needs ~88.** A better
   label means a bigger effect, and the arithmetic stops being fatal.
2. *"Unanswerable on this dataset."* **It does not need the trade set at all.**
   "Which of two gaps fills first" is a pure PRICE question; every bar that
   straddles two unfilled gaps is an observation — thousands, not 736.

**`scripts/gap_race_study.py`** — at every bar where an unfilled daily gap sits
above AND below price, two rules predict which fills first: `structure` (Ep-12
intermediate trend) and `distance` (the nearer gap — what P76 used). `dollar`
(UDXUSD structure, INVERSE: dollar up -> pairs down -> lower gap) is carried as
the intermarket overlay. Outcome = which actually fills (full body close through
the far side) within the horizon.

**⚠️ 50% IS NOT THE BAR — the first null run would have been misread.** The nearer
level is reached first on geometry alone: on a random walk `distance` scores
**~62%**, so on the disagree subset (where structure names the FARTHER gap) a
useless structure reads **~38%**. Against 50% that looks like a strong negative
finding. It is arithmetic.

**The calibrated test, which needs no external baseline:** compare DISTANCE's own
accuracy on the AGREE cases vs the DISAGREE cases. Disjoint subsets, clean
two-proportion comparison. If structure carries information it is flagging
exactly where distance fails, so **distance must score WORSE when structure
contradicts it.**

**Independence:** consecutive days straddle the SAME two gaps, so the verdict is
read off `unique` — the first bar each distinct gap pair straddles price — never
the per-day count.

**Null verified:** random walk reads 🔴 RED, drop **+5.6pp (+0.7 SE)**, and the
halves contradict (IS −2.2 / OOS +30.4 on n=13/24) — a live demonstration of why
both splits are mandatory. Gap fills are precomputed per gap (a gap above price
can only stop being above by filling), so the scan is O(gaps x bars).

**⚠️ SECOND CORRECTION — WHICH TIMEFRAME (trader, 2026-09-14).** The first build
read structure on DAILY candles. The trader:

> "The shift in market structure matters more on the H1 for the daily sentiment.
> The previous days price action always tells the story."

So the daily SENTIMENT is read from **H1** structure as of the previous day's
close, not from the daily candle sequence. The brief already said this twice and
I did not apply it — P64 uses H1 first as "the trader's timeframe for DAILY
dollar structure", and P66's bias is the PREVIOUS completed day. The study now
carries `struct_h1` (primary), `struct_d` (kept so the timeframe claim is
MEASURED, not assumed) and `dollar_h1` (UDXUSD H1, inverse). `--primary` selects
which drives the decider.

**The fixture drive vindicated the correction before any real run.** On 30 days
of synthetic two-scale zigzag the H1 read is +1 on every day and **the DAILY read
is 0 on every day** — a month of daily candles does not produce enough
intermediate swings for `structure_direction` to have an opinion at all. On the
daily rung the read is frequently absent; on H1 it is live. That is a mechanical
reason the trader's timeframe is the right one, independent of any result.

**Two plumbing bugs caught by driving it, neither by the pure-logic tests:**
1. `_acc` indexed `r[rule]` for a rule whose series could not be built for that
   pair (no H1 file, no UDXUSD) -> `KeyError` mid-report. Now `.get`. Found by
   the null run, where only `struct_d` exists. Fourth bug of this shape in the
   project after the `_dxy_bias` override, the P47/P48 close-record whitelist and
   the P63 counter.
2. **A fixture bug that masqueraded as a code bug.** The first two fixtures read
   0 and I nearly went looking in `market_structure`. Cause: bars built with
   `High = max(prev_close, close) + k` make `High[j] == High[j+1]` at every
   turning point, and the 3-bar fractal needs a STRICT `>`, so **zero** STH/STL
   formed. Envelope on the CLOSE only and all three tiers appear (sth 40 / stl 39
   / ith 5 / itl 4, dir +1 / -1 / 0 across up, down and flat drift). Related but
   distinct: a perfectly MONOTONE ramp also reads 0, correctly — a trend with no
   pullbacks has no intermediate swings. **Before blaming the classifier, print
   the swing counts.**

**⚠️ THIRD BUG — crashed the real run, and the null could not have caught it.**
`_load_h1` used `df.resample("60T")`. **pandas 3.x REMOVED the "T" minute alias**
(`ValueError: Invalid frequency: T ... Did you mean min?`), so the first real run
died before producing anything. Two separate failures, both mine:

1. **The repo already had the answer and I did not use it.**
   `triple_sweep_study._freq` exists precisely for this and its docstring says so:
   *"pandas removed the 'T' minute alias in favour of 'min', so a bare '60T'
   raises"*. `backtest.py` and `run_backtest_histdata.py` both carry explicit
   `("60T", "60min")` mappings. I wrote `"60T"` anyway. **Second occurrence of
   this exact class** after P73's hardcoded dump path against six existing
   `_find_dump` call sites. Now `H1_RULE = "60min"` / `DAY_RULE = "1D"` module
   constants with the reason pinned in a comment.
2. **The null SKIPPED the broken path entirely.** `--null` synthesised DAILY bars
   directly, so `_load_h1` was never called and neither `struct_h1` nor
   `dollar_h1` was ever computed under the null — the very rules the second
   correction added. **A null that does not execute a code path cannot vouch for
   it**, and mine had been reporting RED on a study that could not run.
   Fixed: the null now generates H1 bars, derives the daily series from them via
   `_daily_from_h1`, and runs `_h1_dir_per_day` for both the pair and an
   INDEPENDENT second walk standing in for the dollar (seed 99, so the overlay is
   exercised without being correlated to the pair by construction). The null run
   now prints `[dollar_h1, struct_d, struct_h1]` — all three rules live.

Belt and braces: the SELFTEST now calls `.resample()` with both rules on a
one-row frame. That is a plumbing assertion inside a pure-logic test on purpose —
`"60T"` passed every logic test and still killed the real run.

**Post-fix null:** 🔴 RED, drop **10.2pp (+1.1 SE)**, halves contradicting
(IS −2.2 / OOS +29.6) — correct behaviour on data with no edge, now measured
through the full H1 path.

**Ship gate:** drop >= 8pp, >= 2 SE, positive in BOTH halves. A GREEN here is a
TARGET-SELECTION rule — the only class of change that has ever worked in this
project (P17 +R4.86M; every analysis-axis study has measured null).

**Run (pure price — no trade dump, no backtest needed):**
```
python scripts/gap_race_study.py
```

**Still untested (the second half of the rule):** "only consider the furthest
after the closest is reached AND we see a shift in market structure." That is a
sequencing claim and needs its own section — build it only if the first result
is GREEN, since it presupposes structure can pick the gap at all.

### ⛔ P77 FIRST RUN (2026-09-14) — read 🟢 GREEN. IT IS AN ARTIFACT.
### My own null produced the SAME effect size. The gate was miscalibrated, not the market.

The run completed clean (3,157 straddle bars, 785 unique gap pairs, 774 resolved)
and §5 reported **GREEN: drop 10.1pp, +2.2 SE, positive in both halves
(+15.8 / +4.7)**. It is not a finding. Placing the real numbers beside the
random-walk null settles it:

| | REAL | NULL (random walk) |
|---|---|---|
| agree-vs-disagree drop | **10.1pp** | **10.2pp** |
| in SE | +2.23 | +1.13 |
| n agree / disagree | 347 / 160 | 75 / 44 |
| `struct_h1` accuracy | 60.4% | 58.8% |
| `struct_d` accuracy | 46.5% | 40.9% |
| `dollar_h1` accuracy | 56.7% | 52.4% |
| `distance` accuracy | 67.7% | 66.8% |

**Every cell reproduces on data with no structure in it.** The effect SIZE is
identical (10.1 vs 10.2); the real run only cleared 2 SE because it has ~4x the
observations. My gate tested the drop against ZERO — and the null clears that
bar — so it could only ever have passed. **A threshold that the null exceeds is
not a threshold.**

**⚠️ THE MECHANISM — a selection artifact, diagnosed not guessed.** Structure
only disagrees with distance when the two gaps are near EQUIDISTANT. Measured on
the null, the share of disagree cases by near/far ratio:

| near/far ratio | 0.00-0.25 | 0.25-0.50 | 0.50-0.75 | 0.75-1.01 |
|---|---|---|---|---|
| share DISAGREE | **19.4%** | 37.5% | 64.3% | **66.7%** |

Median ratio is 0.07 on agree vs 0.11 on disagree. So the disagree bucket is
pre-loaded with geometrically balanced setups — exactly where "take the nearer
one" is weakest — and distance scores worse there **with no structural
information involved at all.** The raw drop measures how OFTEN structure
disagrees, not whether it is RIGHT.

**This also deflates §2's timeframe result.** `struct_h1` 60.4% vs `struct_d`
46.5% looks like a clean confirmation of the trader's H1 claim — but the null
gives 58.8% vs 40.9%, an even BIGGER gap. The H1 read tracks recent price
direction more closely than the daily read, and recent direction correlates with
which gap is nearer. H1 beats daily because it agrees with DISTANCE more often,
not because it carries more information. (The separate, real point from the
fixture drive still stands: on a month of daily candles `structure_direction`
often has no opinion at all, while H1 always does. Availability, not accuracy.)

**FIX — §6, matched on geometry.** Within each near/far band the two gaps are
equally balanced, so distance faces the same problem on both sides. A real effect
survives; a selection artifact collapses. `ratio` is now carried on every
observation. **Corrected ship gate: the matched drop must average >=8pp, be
positive in EVERY band, and reach 2 SE in at least one.**

**The null was enlarged to ~4,200 days** because §6 splits the sample four ways
and at real-run size the null landed on INCONCLUSIVE — which cannot demonstrate
anything. **A null must be big enough to FAIL, not merely to abstain.** Post-fix
it reads 🔴 RED: matched drop +6.4pp, positive in 3 of 4 bands (−6.3 / +12.4 /
+16.1 / +3.6), correctly rejected.

**P77 must be RE-RUN.** Read §6 only; §5 is retained solely as the record of what
the confound looks like.

**The lesson, and it is a new one for this book.** Every previous trap here was a
lookahead or a circular confirmation. This one is neither: the windows never
overlap and nothing reads a forming bar. It is **CONDITIONING ON A VARIABLE THAT
IS ITSELF SELECTED BY THE GEOMETRY.** The null caught it only because I compared
effect SIZES rather than reading its verdict label — the null said RED and the
real run said GREEN, and I nearly took that at face value. **Put the null's
numbers in the same table as the real ones; do not just read its verdict.**

### ✅ P77 FINAL (RAN 2026-09-14, geometry-matched + both halves) — 🔴 CLOSED
### Not refuted as a trading rule. UNMEASURABLE on this dataset, and the one
### surviving cell is exactly what chance delivers from four bands.

Clean run: 3,157 straddle bars, 785 unique gap pairs, 774 resolved.

| near/far band | pooled drop | in SE | IS | OOS | |
|---|---|---|---|---|---|
| 0.00-0.25 | +1.0 | +0.11 | +10.9 | **−6.4** | flips |
| 0.25-0.50 | +8.7 | +0.81 | **−3.0** | +21.3 | flips |
| **0.50-0.75** | **+26.7** | **+2.07** | **+33.9** | **+17.1** | **holds** |
| 0.75-1.01 | +3.8 | +0.29 | +19.2 | **−5.1** | flips |
| average | **+10.1** | | **+15.2** | **+6.7** | |

**Three of four bands FLIP SIGN between the halves.** One holds in both — and it
is the same band that carried the pooled result, at n=41/23 (≈20/12 per half).

**⚠️ ONE BAND OF FOUR IS PRECISELY THE NULL EXPECTATION.** If each band's sign in
each half were a coin flip, P(a band is positive in both) = 0.25, so across four
bands the expected count is **exactly 1.0**, and P(at least one survives) = **68%**.
We observed 1. **There is no excess over chance to explain.** This is the P74
multiple-comparisons trap in its purest form — and unlike P74 I can state the
expected count in advance rather than hand-wave "roughly twenty cells".

**The other two reasons it does not stand:**
1. **Only +3.7pp above noise.** Pooled +10.1pp against the random-walk null's
   +6.4pp on comparable n. The bar was never zero.
2. **Geometry matching did not move the split.** Raw §5 was +15.8 / +4.7; matched
   §6 is +15.2 / +6.7. The confound §6 removes is real, but the IS-heavy
   character survives it intact — so the split was never about geometry.

**⚠️ What this does NOT say.** It does not refute the trader's rule as a trading
method. The claim tested is narrow and mechanical: *does the Ep-12 intermediate
structure read, on H1 as of the previous day's close, predict which of two
straddling daily gaps fills first, beyond what raw distance already predicts.*
A discretionary trader reading structure in context is doing something this
classifier does not do. **The honest finding is UNMEASURABLE-HERE, not WRONG.**

**Why it is unmeasurable, stated once so it is not re-litigated.** 774 resolved
episodes is the entire population in four years of three pairs. §6 splits it four
ways by geometry and then two ways by half — eight cells of ~15-60. At those
sizes a real 10pp effect and pure noise are indistinguishable. Every refinement
proposed from here SUBDIVIDES further and makes it worse. **This is the same wall
P76b hit, reached now from the opposite direction and with the trader's own
model properly tested rather than a strawman.**

**Honourable mention — the timeframe claim is half-vindicated.** `struct_h1`
(60.4%) beats `struct_d` (46.5%) on raw accuracy, and the fixture drive showed
the daily read is often ABSENT entirely where H1 always has an opinion. But the
random-walk null gives 58.8% vs 40.9% — a BIGGER gap — so H1 wins by tracking
recent price direction (which correlates with which gap is nearer), not by
carrying more information. **H1 is the better rung for AVAILABILITY; that is real
and worth keeping. It is not demonstrated to be better for ACCURACY.**

**Nothing ships. P77 closes.** `scripts/gap_race_study.py` is retained: it is the
only tool here that measures structure against a calibrated baseline, and its §6
+ both-halves gate is the template for any future study on this axis.

**Method note — the gate was wrong TWICE and the null caught both.** v1 compared
the drop against zero, which the null clears (10.2pp). v2 pooled the halves,
hiding a 2:1 split. Both were caught by putting the null's numbers in the same
table as the real ones rather than reading its verdict label. **The verdict label
is the least informative thing a null produces.**

### P78 — the institutional FX clock (BUILT 2026-10-06, NOT run on real data)

**What:** the trader asked what banks and interbank desks actually research. Nine
research loops. The surviving, persistent finding is **mechanical flow tied to the
clock**, not macro prediction: the dollar is bid INTO each benchmark fix and offered
AFTER it — ECB 14:15 Frankfurt, WMR 16:00 London, Tokyo 09:55 — every day for 20+
years (Krohn, Mueller & Whelan, J. Finance 2024), plus currencies weakening during
their own working hours (Ranaldo; Breedon & Ranaldo — EURUSD net-profitable after
costs). FOMC days favour short-dollar (Mueller et al., JF 2017); month-end hedging
at the WMR fix is predictable from the month's equity returns (Melvin & Prins).

**What is dead (do not build):** carry/momentum/value as signals (post-publication
OOS Sharpe +0.39 -> -0.32; nothing net of costs since 2008); COT extremes for FX
(not significant). Settlement windows (CLS 07:00-12:00 CET, Fedwire, CHAPS, T2) say
WHEN liquidity is busy — no evidence they set DIRECTION. Our killzones lining up
with these windows is partly circular (both built around London/NY opens).

**`scripts/fx_clock_study.py`:** §1 ET-hour USD profile, §2 fix reversal R = dollar
pre-fix minus post-fix move vs 52 placebo clock times (GREEN needs R>0 both halves,
pooled t>=2, beats >=95% of placebos both halves), §3 daylight-saving natural
experiment (~70 days where Europe is 5h ahead: European events land ONE HOUR LATER
in ET — London open 04:00, ECB fix 09:15, WMR 12:00 inside the noon block), §4 our
trades with/against the post-fix flow (descriptive unless §2 GREEN; prints n needed).

**Calibration, verified before any real run:** random walk reads RED on 6 seeds
(every cell inside ±1.9t); a planted 3bp ECB effect reads GREEN t+12.8, pctl 100
both halves, and §3 picks the right clock (+4.96 at the Euro time vs +0.13 at the
usual ET time). **The first gate was wrong** — YELLOW was "right sign both halves",
which a null clears ~half the time; it now also needs pooled t>=2. **ECB and WMR
are not independent tests**: windows overlap and the planted ECB effect leaked into
WMR at t -3.5 (still -2.5 at a 1.375h window) — a negative WMR alongside a GREEN ECB
is the echo, not a second finding.

**Morning brief:** `scripts/fundamental_brief.py` now prints the institutional clock
in ET for the date, flags mismatch weeks, month-end and FOMC days, and shows the P78
verdict (or says plainly that the clock is NOT YET MEASURED on our data).

**⚠️ CALENDAR BUG FOUND:** `data/news_events.csv` had the Oct and Dec FOMC a week
late in BOTH 2025 and 2026, and every FOMC at 19:00 UTC (summer decisions are 18:00
UTC). 2022-2024 verified correct. **2026 fixed** (live-only, cannot touch the
backtest). **2025 left WRONG on purpose** (11-05/12-17, real 10-29/12-10): it sits
in the OOS backtest and changing it needs a baseline re-run. Likely low impact —
the decision is at 14:00 ET, outside both killzones, and `fomc_whipsaw_date` is
never armed — but it feeds the P47 `narrative_rate` factor. Decide, then re-run.

```
python scripts/fx_clock_study.py          # auto-pushes data/fx_clock_report.md
```

### P78 RESULT (RAN 2026-10-07, 4 years, ~1,000 trading days/pair, on GitHub's runner)

`.github/workflows/fix-clock-4yr.yml` downloads HistData M1 on GitHub's runner (this
container cannot reach histdata.com), runs the study, then the full backtest.

| fix | R 2022-23 / 2024-25 (bp/day) | beats placebo | reversal (direction-free) |
|---|---|---|---|
| **ECB 08:15 ET** | **+0.83 / +0.38** (t 0.5 / 0.4) | 85% / 58% | ~0 both halves |
| WMR 11:00 ET | +1.01 / -0.94 (flips) | 88% / 10% | **+1.04 / +0.41, pctl 96 / 75, t 1.1** |
| Tokyo 20:55 ET | -1.20 / -1.40 (t -2.6 pooled) | 10% / 6% | negative |

- **ECB: the published direction holds in BOTH halves, but at under 1bp/day** — about a
  tenth of a 10-pip stop, inside what any 2-hour window does. Real, too small to trade.
- **WMR: leans REVERSAL at the London fix in both halves** (beats 96% of placebo times
  IS). Under the bar; the one reading worth watching. The 58-day Yahoo window had
  suggested continuation — short windows were not trustworthy, as stated.
- **Tokyo "result" is almost certainly a DATA artifact:** §1 shows a dollar "jump" at
  17:00 ET, t +3.8 / +3.3 both halves, then giveback. That is the NY-close spread
  blow-out on HistData's BID quotes, not flow. Tokyo's window sits right after it.
  Outside every killzone anyway.
- **DST natural experiment: underpowered** — 68 mismatch days, MDE 6-8bp vs a sub-1bp
  effect. Cannot say which clock drives it.
- **§4 our trades:** with-flow vs against: IS WR 45.9% vs 38.5% (PF 3.83 vs 3.18), OOS
  WR 41.4% vs 44.7% (PF 5.01 vs 3.79). PF favours "with" both halves, WR flips; +7.4pp
  IS is 0.96 SE and needs ~355 trades/bucket. Not resolvable at this n.

**Baseline CONFIRMED on real data (first full run since the pre-funding config flips):**
736 trades, P&L R139,575.71 to the cent (per-year 181/174/193/188), report byte-identical,
`dxy_real_used` absent. The `RANGE_BIAS_USE_LEAN` 1->0 flip is now empirically, not just
statically, proven inert.

### P78 16-YEAR RESULT (RAN 2026-10-07, 2010-17 vs 2018-25, ~4,100 days/pair)

`.github/workflows/fix-clock-long.yml` -> `data/fx_clock_long_report.md`.

| fix | R 2010-17 / 2018-25 (bp/day) | beats placebo | legs (before / after) |
|---|---|---|---|
| ECB 08:15 ET | -0.14 / +0.32 | 67% / 69% | 2010-17: dollar UP before (t 2.0) AND after (t 1.7) — a morning bid, no reversal |
| **WMR 11:00 ET** | **+1.21 (t 1.9) / -0.28** | **100% / 27%** | 2010-17: dollar SOLD after the fix (t -2.4) |
| Tokyo | +0.54 / -1.45 | 90% / 4% | 2018-25 "before" t -8.4 = NY-close spread artifact (17:00 ET t +6.6) |

**Reading:** the London fix reversal was REAL in 2010-17 — beat every placebo clock
time, dollar sold off after 11:00 ET exactly as Krohn/Mueller/Whelan describe — and it
has FADED in 2018-25 (27% of placebo). Consistent with the post-2015 fix reforms (5-min
WMR window, enforcement after the fix-rigging cases). ECB never showed the reversal on
these pairs. Direction-free reversal: nothing at any fix. DST experiment still
underpowered (273 days, MDE 3.3bp vs a sub-1bp effect).

**For the trader:** the fix clock today is a timetable of WHEN desks are busy, not a
direction call. The brief's clock section now says exactly this. Untested and the
strongest remaining version: the MONTH-END WMR fix (Melvin & Prins — direction
predictable from the month's equity returns), ~190 month-ends in 16 years.

### P80 — month-end WMR fix hedging flow (RAN 2026-10-07, 2010-2025) — 🔴 nothing

`scripts/month_end_fix_study.py`, `.github/workflows/month-end-fix.yml` ->
`data/month_end_fix_report.md`. Melvin & Prins mechanism: signal = foreign index minus
S&P 500 month-to-date (to the day BEFORE the fix day); prediction = foreign currency
sold into the last 16:00 London fix if foreign stocks outperformed. Measured the 4h
before the fix; placebo = same method two weeks earlier. Calibrated first: null
"nothing" on 3 seeds, planted 8bp recovered at +7.1bp t +15 (detectable ~1.2bp).

| | 2010-17 | 2018-25 |
|---|---|---|
| pooled FOLLOW bp (t), hit | -1.60 (-0.7), 49% | +0.27 (+0.2), 51% |
| placebo | +0.30 | -1.90 |
| big-signal months only | +3.01 (+0.9) | +1.46 (+0.5) |

Pooled -0.69bp, t -0.5, n 562, hit 50%. EURUSD and GBPUSD lean the WRONG way in both
halves; NZDUSD leans right in both (+0.7 / +4.3bp, 62% hit 2018-25, t 1.4) and the
big-signal months lean right in both — all under the bar, one pair of three.
**The month-end hedging flow is not visible in the 4h before the fix on these pairs.**
Untested: hedging spread over the final days rather than the final hours.

### P81 — the MM model could not see an IFVG (FIXED 2026-10-07, MM channel default OFF)

**First-ever MM run on IS+OOS+full (`.github/workflows/mm-golden-isoos.yml`) opened
1 / 2 / 1 MM trades.** The funnel showed why: `mm_golden_ob_failed` killed 74% of
AMD-ok setups and `mm_golden_no_ifvg` killed 97% of what was left. Three bugs:

1. **`latest_inversion` was handed the whole series** (`_mm_gap_entry`,
   `_golden_cascade_ok`, plus analytics `_target_pd_array` / `_entry_pd_context` and
   dead `_pd_array_in_range` / `_ifvg_cascade`). It needs a TOUCH before a full-body
   close can invert the box, and the gap's own formation candles provided it — so a
   genuine IFVG (gap traded into, then closed through) read **0** every time.
   Fixed with `_gap_inversion(bars, g)` = slice from `g.bar_index + 2` (bar_index is
   the MIDDLE candle). Fixture: true IFVG old 0 -> new −1.
2. **The opposite slice bug** in the P43 path, `scripts/mm_scanner.py` (the live
   Telegram MM alerts) and `mm_weekly_replay.py`: `bars[bi:]` where `_fvgs` returns
   the 3rd (displacement) candle, so EVERY fresh gap read as an IFVG its own way.
   Now `bars[bi + 1:]`.
3. **`_ob_equilibrium_state` read the forming bar** — a future close in a backtest —
   and marked blocks "failed". Completed candles only (`[... : -1]`).

**Control:** MM off reproduces **736 / 43.9% / 4.01 / −13.24%, P&L R139,575.71 to
the cent** — the fixes do not touch the base path.

**RESULT with MM on (P81 fixed):**

| | IS 2022-23 | OOS 2024-25 | Full 4yr |
|---|---|---|---|
| MM trades / WR / PF | 104 / 30.8% / **1.61** | 123 / 24.4% / **1.17** | 240 / 29.2% / 1.46 |
| Book trades / PF | 439 / 2.65 (base 3.37) | 477 / 2.98 (base 4.28) | 921 / 2.92 (base 4.01) |
| MaxDD | −13.14% (base −13.24) | **−18.65%** (base −10.21) | −13.14% (base −13.24) |
| Withdrawn | R48.3k (base R41.4k) ✓ | **R63.9k (base R66.7k)** ❌ | R139.1k (base R132.0k) ✓ |

**Verdict: 🟡 alive, weak, NOT shippable.** Positive PF both halves but it decays
1.61 -> 1.17, OOS withdrawals fall and OOS MaxDD worsens 8.4pp. `MM_GOLDEN_ENABLED=0`
stays.

**Splits (read with the multiple-comparisons caveat — ~30 cells, n 18-63):**
- **Quadrant flips completely between halves**: 1a PF 3.04 -> 0.49, 2b 0.61 -> 2.23.
  Shorts carry IS (PF 2.24 vs 0.94), longs carry OOS (1.67 vs 0.57) — that is the
  dollar's trend in each half, not a property of any quadrant. Do not filter on it.
- Positive in BOTH halves: stage `ifvg` 1.61/1.32 (n 57/58) and `fvg` 1.83/1.34;
  route `cascade` 1.61/1.28 (n 80/84); session `london` 1.59/1.92 (n 55/59).
- Flips: stage `ob` 1.65 -> 0.84, route `own_ob` 1.61 -> 0.89, `ny` 1.63 -> 0.66.
- WR 24-31% everywhere: the channel reuses base targets, built for a 44%-WR reversal.

**Lesson (fourth of its kind):** a gate that only ever SUBTRACTS cannot be told apart
from a correct strict gate by its counter alone — 97% rejection looked like "the
model is rare". Drive the predicate on a fixture of the thing it is meant to accept.

### P82 — MM target = opposing liquidity pool (RAN 2026-10-07) — 🔴 worse, closes

`MM_GOLDEN_TARGET_OPPOSING=near|far` (default `0`) swaps the MM channel's target from the
base nearest fib/level to the unswept H4/D/W ITH/ITL beyond entry (`_opposing_liquidity`,
now with `nearest=`). Falls back to the base target when no pool qualifies.

| MM channel | base target (P81) | opposing NEAR | opposing FAR |
|---|---|---|---|
| IS trades / WR / PF | 104 / 30.8% / **1.61** | 116 / 30.2% / 1.37 | identical to near |
| OOS trades / WR / PF | 123 / 24.4% / **1.17** | 130 / 24.6% / 1.06 | 132 / 24.2% / 1.05 |
| OOS book MaxDD | −18.65% | −18.54% | −18.54% |
| median target distance | 33 / 33 pips | 72 / 61 pips | 777 / 216 pips |
| exits at target (IS / OOS) | 10 / 7 | 4 / 1 | — |

**Near and far are near-identical despite targets 10× apart** (verified: 86/116 IS targets
differ). The reason is the real finding: **the median MM trade reaches only 8-13 pips of
favourable excursion (MFE) before reversing**, on a ~6-7 pip stop. ~75% of MM trades are
full stop-outs and the rest exit on the trailing/break-even stop. A target 30, 72 or 777
pips away is irrelevant to a trade that travels 10. Aiming further only removes the
handful of 30-pip target hits, so PF falls.

**What this says about the MM channel:** the problem is not WHERE it aims, it is that the
entries do not travel — wrong-way or too-early fills, the same shape P73 found for the base
book's losers. Target work on the MM channel is closed; the remaining lever is the entry
(which rung fills, and whether price has actually left the consolidation). Default stays `0`.

### P83 — MM entry waits for an M1 structure shift (RAN 2026-10-07) — 🟢 first MM variant to beat baseline OOS. Decision pending.

`MM_GOLDEN_M1_MSS=1` (default 0). After the OB/IFVG/FVG ladder picks a zone, the pullback
must print its extreme INSIDE the zone (±2 pips) and a completed M1 close must break the
last M1 fractal swing before that extreme — the first break, within 10 M1 bars. The shift
is the trigger; stop beyond the pullback extreme +1 pip (min 3, capped at 10). In this mode
the rungs accept a recent M1 touch of the zone, since the shift comes after price leaves it.
Fixture-verified both directions plus no-shift / no-touch / stale / blown-through cases.

| | Base (MM off) | MM, no M1 shift (P81) | **MM + M1 shift** |
|---|---|---|---|
| IS MM trades / WR / PF | — | 104 / 30.8% / 1.61 | 66 / 25.8% / **1.41** |
| OOS MM trades / WR / PF | — | 123 / 24.4% / 1.17 | 68 / **35.3%** / **1.71** |
| IS withdrawn / MaxDD | R41.4k / −13.24% | R48.3k / −13.14% | R47.4k / **−15.59%** |
| OOS withdrawn / MaxDD | R66.7k / −10.21% | R63.9k ❌ / −18.65% | **R73.7k ✓** / −11.72% |
| Full withdrawn / MaxDD | R132.0k / −13.24% | R139.1k / −13.14% | **R148.6k (+12.5%)** / **−15.59%** |
| Full book trades / PF | 736 / 4.01 | 921 / 2.92 | 842 / 3.33 |

Per year vs base: 2022 +R8.2k, 2023 −R3.4k, 2024 +R10.8k, 2025 +R3.4k. The extra
drawdown is all in **2022** (−15.6% vs −13.8%), the small-account phase. Working MaxDD
25.0% vs 21.9%.

**What changed:** the shift halves the MM trade count (227 -> 134 across the halves) and
removes the OOS collapse — OOS PF 1.17 -> 1.71 and OOS MaxDD −18.65% -> −11.72%. MM median
MFE rose to 14.4 pips OOS (was 7.6). Both halves PF > 1; OOS BETTER than IS, which is the
not-curve-fit shape.

**Caveats:** (1) median MM stop is exactly 10.0 pips — the cap binds on most trades, so the
pullback extreme is usually >10 pips away and the stop sits INSIDE it. A wider/structural
stop is untested. (2) The IFVG rung carries ~75% of MM trades (IS PF 1.12, OOS 2.04);
OB/FVG/OB2 cells are n=3-9, ignore. (3) MaxDD −15.59% crosses the −15% breaker parameter;
the trader's stated tolerance is 15-30%, so this is reported, not rejected.

**Not shipped:** `MM_GOLDEN_ENABLED=0` / `MM_GOLDEN_M1_MSS=0` stay the defaults until the
trader decides. Shipping both re-anchors the baseline to 842 / 42.5% / 3.33 / −15.59%.

### P85 — the MM trades the M1 shift SKIPS (RAN 2026-10-07) — mostly bad fills, not continuations

`MM_GOLDEN_M1_SHADOW=1` (default 0) trades the MM channel WITHOUT the M1 gate and labels
every MM trade with what the gate would have said (`m1_diag`) plus its zone
(`mm_zone_lo/hi`). Shadow run reproduces P81 exactly (MM 104 / PF 1.61 IS, 123 / 1.17
OOS) — analytics only. `scripts/m1_skip_study.py` (`.github/workflows/m1-skip-study.yml`
-> `data/m1_skip_report.md`) then walks forward on completed M1 bars from each skipped
entry for a later valid shift and simulates a late entry (same stop rule, original
target, R units, stop-first on a shared bar).

**Why the gate rejected them (immediate-entry result, sum R IS / OOS):**

| m1_diag | n IS/OOS | orig PF (R) IS / OOS | sum R IS / OOS |
|---|---|---|---|
| blew_through (pullback went through the zone) | 49 / 48 | 1.05 / 1.19 | +1.1 / +3.5 |
| no_break (swing formed, not broken yet) | 14 / 19 | 1.04 / 0.35 | +0.4 / −9.2 |
| **no_swing (V-turn, no M1 swing)** | 10 / 17 | **0.22 / 0.46** | −6.7 / −7.1 |
| no_touch (zone not reached on M1) | 9 / 17 | 1.42 / 0.20 | +1.8 / −11.2 |
| stale (broke, but >10 bars ago) | 13 / 16 | 2.55 / 0.52 | +1.7 / −4.6 |
| ok (gate would have taken it then) | 9 / 6 | 2.76 / 0.92 | +5.7 / −0.3 |

All skipped: **−1.6R IS / −28.6R OOS**. The trader's hypothesis — "the skipped trades are
usually continuation trades" — does NOT hold: the V-turn (`no_swing`) group, the
continuation shape, is the WORST group in both halves. Only **22 of 212** skipped trades
ran to the original target before ANY M1 shift formed (the true continuations the gate
cannot catch): +7.8R IS / +3.8R OOS — positive both halves, but n=13/9.

**Late catch — the finding that holds in both halves:** a valid M1 shift formed later
within 60 M1 bars on 29 / 34 skipped setups. Entering THERE instead of at the first
touch: **+13.0R vs −8.6R IS, +18.6R vs −16.0R OOS** on exactly the same setups (late PF
1.69 / 1.77). Waiting for the M1 turn converts losing first-touch fills into winners in
both halves. Per-label cells are n=2-11 — read the ALL row, not the cells.

**What it means:** the P83 gate is skipping mostly bad fills, and the right move on a
skipped setup is to KEEP WATCHING for the M1 turn, not to take the first touch. The P83
engine already re-evaluates every M5 bar, so part of this late catch is already in its
trade set (P83 opened 66 / 68 MM trades vs 9 / 6 `ok` here). Simulated outside the
engine (R units, no sizing/path) — a lever built on it must be measured in the engine.

### P88 — intermarket confirmation ON M1: DXY shift + sister-pair SMT (BUILT 2026-10-07, RUNNING)

Trader: "these are very very important." Until P88 the M1 trigger read only the traded
pair's M1 (the quadrant/SMT/draw gates upstream are H1+ reads). Two checks, applied right
after the pair's own M1 shift, both default 0:
- `MM_GOLDEN_M1_DXY=1` — UDXUSD M1 must shift OPPOSITE to the trade (dollar up for a pair
  short): a completed close through the last M1 fractal swing beyond the lookback extreme,
  first break within `MM_GOLDEN_M1_DXY_FRESH` (15) bars. `_m1_mss_any`. UDXUSD M1 is now
  registered by `run_backtest_histdata.py` ONLY when this flag is on (default run unchanged).
  Counters `mm_golden_m1_dxy_ok / _no / _nodata` — `_nodata` > 0 means the DXY M1 feed is
  missing and the run is invalid.
- `MM_GOLDEN_M1_SMT=1` — EURUSD<->GBPUSD M1 SMT via `ict.smt.smt_divergence` over
  `MM_GOLDEN_M1_SMT_LOOKBACK` (40) completed M1 bars. `_m1_smt`. Counters `mm_golden_m1_smt_ok/_no`.
Fixture-verified both (shift fires/opposite/stale/no-data; SMT fires / both made LL).
Loops: `m1` control, `dxy`, `smt`, `dxysmt` x IS/OOS/full -> `data/mm_golden_*_p88_*`.
Ship gate as P87. Next: combine the winner with the P87 winner.

**P88 RESULT (RAN 2026-10-07) — 🟢 DXY M1 confirmation is the best MM variant to date.**
Control reproduced P83 exactly (407 / 433 / 842).

| | P83 M1 only | **+ DXY M1** | + SMT M1 | + both |
|---|---|---|---|---|
| MM trades IS / OOS | 66 / 68 | 51 / 44 | 10 / 15 | 6 / 9 |
| MM WR IS / OOS | 25.8 / 35.3% | **33.3 / 40.9%** | 10.0 / 40.0% | 16.7 / 44.4% |
| MM PF IS / OOS | 1.41 / 1.71 | **2.38 / 2.11** | 0.71 / 1.73 | 1.23 / 1.67 |
| Book PF IS / OOS / full | 2.76 / 3.68 / 3.33 | **3.39 / 4.02 / 3.82** | 3.10 / 4.02 / 3.75 | 3.22 / 4.15 / 3.78 |
| Withdrawn IS / OOS / full | R47.4k / 73.7k / 148.6k | **R62.0k / 71.9k / 163.1k** | R40.4k / 65.2k / 129.4k | R41.2k / 67.4k / 131.1k |
| MaxDD IS / OOS / full | −15.59 / −11.72 / −15.59 | −15.59 / **−9.99** / −15.59 | −13.43 / −10.07 / −13.43 | −13.24 / −9.67 / −13.24 |

DXY M1: MM PF up ~0.5-1.0 in BOTH halves, full withdrawn R163.1k (base R132.0k, +24%),
OOS MaxDD BETTER than the untouched base (−9.99 vs −10.21). Cost: ~25% fewer MM trades,
OOS withdrawn R71.9k vs P83's R73.7k (still above base R66.7k). DXY confirms ~half of M1
shifts (ok 262 / no 255). **M1 SMT (block-half, 40 bars) is too restrictive** — rejects
~85% of shifts, leaves 10-15 MM trades, below base on withdrawals; not usable as built.
Next: `dxyf20` (DXY + fresh-20) to win back quantity.

**P89 RESULT (RAN 2026-10-07) — `dxyf20` (DXY M1 + fresh 20): P83's QUANTITY with better money/DD.**

| | P83 M1 only | P88 DXY | **P89 DXY + f20** |
|---|---|---|---|
| MM trades IS / OOS / full | 66 / 68 / 140 | 51 / 44 / 100 | **67 / 58 / 134** |
| MM PF IS / OOS | 1.41 / 1.71 | 2.38 / 2.11 | 1.98 / 1.71 |
| Book PF full | 3.33 | 3.82 | 3.58 |
| Withdrawn IS / OOS / full | R47.4k / 73.7k / 148.6k | R62.0k / 71.9k / **163.1k** | R60.2k / **74.9k** / 160.0k |
| MaxDD IS / OOS / full | −15.59 / −11.72 / −15.59 | −15.59 / −9.99 / −15.59 | −15.66 / −9.98 / −15.66 |

DXY+f20 keeps P83's trade count (134 vs 140) and beats it on withdrawals in BOTH halves and
on OOS MaxDD. P88 DXY alone is still the top on MM PF and full withdrawals. **Candidates to
ship: P88 (max quality) or P89 (quality + quantity) — trader's call.** `dxyf20ce` (adds the
CE exception) still running.

**P89b RESULT — `dxyf20ce`: the CE exception STILL never fires (closed).** Byte-identical to
`dxyf20` (414 / 430 / 846, R160.0k), `mm_golden_m1_htf_ce` absent. Tried 4,615, price had
closed halfway into the H1 IFVG 452 times, and in none of them did a valid M1 turn form
inside the IFVG that the normal rung had not already caught. Mechanism: the rung zone is
usually the H1 IFVG itself or sits inside it, so any M1 turn inside the IFVG is already a
normal entry; the rest fail M1 structure outright. **The idea is correct ICT but adds no
entries in this engine.** `MM_GOLDEN_M1_HTF_CE` stays 0. Closed.

**DECISION PENDING (trader):** ship P88 (`MM_GOLDEN_ENABLED=1 MM_GOLDEN_M1_MSS=1
MM_GOLDEN_M1_DXY=1`, full 817 / PF 3.82 / −15.59% / R163.1k) or P89 (same + 
`MM_GOLDEN_M1_MSS_FRESH=20`, full 846 / PF 3.58 / −15.66% / R160.0k, more trades).
Either re-anchors the documented baseline. Open ideas: a looser M1 SMT (vs DXY, or shorter
window) — the 40-bar sister-pair version rejected ~85% of shifts.

### P90 — THREE-WAY M1 SMT (EURUSD / GBPUSD / DXY) + MM presets (BUILT 2026-10-08, RUNNING)

Trader's rule: SMT is read across ALL THREE — DXY, EURUSD, GBPUSD. If one or two of
them take the liquidity and the rest fail to confirm, that is the signal.
`MM_GOLDEN_M1_SMT3=1` (`_m1_smt3`, lookback `MM_GOLDEN_M1_SMT3_LOOKBACK`=30 completed M1
bars, split in two halves). Long: EU/GU "took it" = recent-half lower low, DXY "took it"
= recent-half higher high (inverse). Short mirrored. Signal = 1 or 2 of 3 took it; all
three or none = no SMT. Counters `mm_golden_m1_smt3_<ok|no>_<who>` (e.g. `ok_eu+dxy`)
say WHICH instruments diverged. Fixture-verified (single, double, all, none, short, no
data). Replaces the P88 sister-pair-only SMT, which rejected ~85%.

**`MM_PRESET=p88|p89`** locks in a tested configuration with one switch (individual env
vars still override). Unset = the 736-trade baseline, unchanged. Which preset becomes
the default is decided after this run.

Loops: `p88` / `p89` controls (must reproduce 817 / 846), `p88smt3`, `p89smt3`,
`m1smt3` (M1 shift + SMT3, no DXY) x IS/OOS/full -> `data/mm_golden_*_p90_*`.

**P90 RESULT (RAN 2026-10-08) — 🔴 three-way SMT as a hard gate: better trades, far fewer, less money.**
Controls exact: `MM_PRESET=p88` 817 / R163.1k, `p89` 846 / R160.0k (presets proven).

| | p88 | p88+SMT3 | p89 | p89+SMT3 | M1+SMT3 (no DXY) |
|---|---|---|---|---|---|
| MM trades IS / OOS / full | 51 / 44 / 100 | 19 / 16 / 36 | 67 / 58 / 134 | 31 / 29 / 63 | 31 / 29 / 63 |
| MM WR full | 37.0% | **47.2%** | 32.8% | 42.9% | 34.9% |
| MM PF IS / OOS | 2.38 / 2.11 | 3.30 / 2.25 | 1.98 / 1.71 | 2.95 / 1.62 | 1.56 / 1.68 |
| Withdrawn IS / OOS / full | 62.0k / 71.9k / **163.1k** | 47.1k / 67.7k / 139.1k | 60.2k / **74.9k** / 160.0k | 49.1k / 68.2k / 140.3k | 45.3k / 68.0k / 137.3k |
| MaxDD full / OOS | −15.59 / −9.99 | −15.65 / −9.81 | −15.66 / −9.98 | −15.65 / −9.85 | −15.65 / −9.81 |

Why: most rejections are "all three took the liquidity" (173 of ~313 full-run checks on
p88) — EURUSD, GBPUSD and DXY usually move together on M1 because they are one dollar
trade; real divergence is the minority. Divergence is mostly `eu+dxy` (44) — EURUSD and
the dollar both took it while GBPUSD held. SMT3 without DXY is weaker than DXY alone, so
**the DXY M1 shift is the stronger intermarket check; SMT adds quality but costs ~2/3 of
MM trades.** Not a gate. Untested next: SMT3 as a SIZE-UP (1.25×) on top of p88/p89
instead of a filter — it removes nothing, which is the only lever shape that has shipped.

**Default NOT flipped** — `MM_PRESET` still defaults to unset (736 baseline). Trader to
choose p88 (most money, R163.1k) or p89 (+29 trades, best OOS money R74.9k).

### P91 — SMT read AT THE ZONE TAP (BUILT 2026-10-08, RUNNING)

**Trader's correction to P90:** "SMT is only looked at where we anticipate a reversal,
inside a FVG, OB, breaker or previous important high/low. If they all take out the lows or
highs on M1 together then that's a continuation. On the M1 SMT is always there before a
move begins." P90 measured the last 30 M1 bars ending AT ENTRY — after the turn had
started — so it never read the tap itself. P90's numbers do not test the trader's rule.

`_m1_smt_zone(direction, t, off)`: `_m1_shift` now stores `self._m1_ext_off` (bars from
the end to the pullback extreme INSIDE the zone). For EU, GU and DXY: tap window = that
bar ±`MM_GOLDEN_M1_SMTZ_TAP` (3); reference = last M1 fractal swing in the
`MM_GOLDEN_M1_SMTZ_PRIOR` (30) bars before the tap. Long: EU/GU took = tap low < previous
low, DXY took = tap high > previous high; short mirrored. 1-2 took = `smt`, all 3 =
`cont`, none = `none`. `MM_GOLDEN_M1_SMTZ=1` records column `m1_smtz` (e.g. `smt:eu+dxy`)
on every MM trade without gating; `=2` requires `smt`. Counters
`mm_golden_m1_smtz_<kind>:<who>`, `_blocked`. Fixture-verified.

Loops: `p88z` / `p89z` (record only — MUST reproduce 817 / 846, and give WR by SMT
reading on the real trades), `p88smtz` / `p89smtz` (require SMT) -> `data/mm_golden_*_p91_*`.
Read first: MM WR/PF split by `m1_smtz` kind in the `*z` trade dumps — does `smt` beat
`cont` in BOTH halves?

**P91 RESULT (RAN 2026-10-08) — reading is NOT decisive; the reference low was too minor.**
Record-only arms reproduced controls exactly (p88z 817 / R163.1k, p89z 846 / R160.0k).
At the tap, ~80% of checks read `cont` (all three took it) and `none` NEVER occurred:
the traded pair's tap IS the pullback extreme, so it always breaks the last minor M1
fractal of the leg that just ran into the zone — and EU/GU/DXY move together on that leg.
The reference was a wiggle, not "a previous important low".

| MM trades by reading | p88 IS | p88 OOS | p89 IS | p89 OOS |
|---|---|---|---|---|
| `cont` (all 3) n / WR / PF | 43 / 33% / 2.85 | 36 / 36% / 1.88 | 54 / 31% / 2.48 | 47 / 34% / 1.56 |
| `smt` (1-2) n / WR / PF | 8 / 38% / 0.54 | 8 / 62% / 3.28 | 13 / 31% / 0.44 | 11 / 45% / 2.53 |

`smt` beats `cont` on WR in OOS only, loses PF in IS; n=8-13 per cell — unresolved. `cont`
trades are profitable (PF 1.6-2.9) on this definition. Requiring SMT (`p88smtz` /
`p89smtz`) leaves 20 / 27 MM trades over 4yr, withdrawn R136.3k / R133.4k — below
P88/P89. **Next (P91b):** compare the tap to the extreme of the whole prior window
(`MM_GOLDEN_M1_SMTZ_REF=min`, PRIOR 60 / 120 / 240 M1 bars = the session's important
low/high), record-only on p89 -> `data/mm_golden_*_p91b_*`.

**P91b RESULT (RAN 2026-10-08) — at the session's important low/high, SMT trades did WORSE than
"all three took it" trades.** Record-only on p89; all 9 runs reproduced 846 / R160.0k exactly.
Tap compared with the extreme of the prior 60 / 120 / 240 M1 bars (`MM_GOLDEN_M1_SMTZ_REF=min`).

| reading (MM trades) | 60 bars IS | 60 bars OOS | 120 IS | 120 OOS | 240 IS | 240 OOS |
|---|---|---|---|---|---|---|
| `cont` all 3 took it | 30 / 37% / **3.77** | 19 / 53% / **3.20** | 14 / 43% / 4.06 | 8 / 50% / 1.49 | 5 / 60% / 5.57 | 5 / 60% / 2.21 |
| `smt` 1-2 took it | 30 / 30% / 1.27 | 30 / 27% / 1.03 | 35 / 26% / 1.34 | 28 / 39% / 1.67 | 24 / 25% / 1.24 | 16 / 56% / 4.54 |
| `none` took it | 7 / 14% / 0.45 | 9 / 33% / 1.44 | 18 / 33% / 2.00 | 22 / 27% / 1.95 | 38 / 32% / 2.05 | 37 / 24% / 0.93 |

(n / WR / PF.) The 60-bar window is the only one with usable n in every cell, and there
`cont` beats `smt` in BOTH halves on WR and PF — the OPPOSITE of the trader's rule as
mechanised here. 120/240 are mixed or tiny. Three windows were read, so one consistent
column is weak evidence; but nothing here supports SMT-at-the-tap as a filter. Reading:
when EURUSD, GBPUSD and DXY all run the last hour's low/high together at the zone, the
whole dollar complex has been raided — the reversal from there paid better. Candidate
(untested): size UP `cont` (60 bars) 1.25×, removing nothing. Trader to decide.

### P92 — Episode-22 framing: 2-of-3 key-swing shift at the tap, then SMT (BUILT 2026-10-08, RUNNING)

**Trader's rule (2026-10-08):** frame key swings with Episode-22 market structure. When price
taps a liquidity zone and at least 2 of EURUSD / GBPUSD / DXY shift structure, a reversal is
about to appear; then look back the past 30 min for SMT supporting it. No SMT -> price will
likely keep going. Trader's choices: key swing = **a swing price DISPLACED away from**; no SMT
-> skip AND test the continuation; the 2-of-3 shift **replaces** the DXY-only M1 check.

- `_disp_swing_idx`: 3-bar fractal swing followed by an FVG in the move away within
  `MM_GOLDEN_M1_SMTX_DISP_SPAN` (4) bars.
- `_disp_mss(sym, d, t)`: from the lookback extreme (the tap), the last key swing on the other
  side (the one the leg into the zone displaced away from) is closed through, first close,
  within `MM_GOLDEN_M1_MSS_FRESH`. Applied to the pair, the sister and DXY (opposite way).
- `_smtx(direction, t)`: per instrument, the most recent key swing in the prior 240 M1 bars
  still intact when the 30-bar window opened; took = window ran it. 1-2 took = `smt`,
  3 = `cont`, 0 = `none`, an instrument without a key swing = `noref`.
- `MM_GOLDEN_M1_SMTX`: 1 record (column `m1_smtx` = `s<shifts>:<kind>:<who>`, events dump
  `mm_smtx_events.csv`), 2 require shift>=2 + SMT, 3 require shift>=2 only. Counters
  `mm_golden_m1_smtx_s<n>`, `_s2p_<kind>`, `_blocked_shift`, `_blocked_smt`.
- `scripts/smtx_study.py`: on every logged setup, simulates the reversal AND the
  continuation (2R, stop 3-10 pips) and splits by bucket x half. Selftest + end-to-end stub.

Loops: `p89` control (846), `f20x1` (record only, must reproduce P87 f20: R157.4k), `f10x2`,
`f20x2` (shift + SMT), `f20x3` (shift only) -> `data/mm_golden_*_p92_*`.

**P92 RESULT (RAN 2026-10-08) — 🟢 the 2-of-3 key-swing SHIFT is the best MM variant yet; requiring
SMT on top of it fails again.** Controls exact: p89 846 / R160.0k; f20x1 (record only) = P87 f20 R157.4k.

| | P88 | P89 | **2-of-3 shift (f20x3)** | shift + SMT f20 | shift + SMT f10 |
|---|---|---|---|---|---|
| Book trades full | 817 | 846 | **869** | 774 | 747 |
| MM trades IS / OOS / full | 51 / 44 / 100 | 67 / 58 / 134 | **74 / 61 / 144** | 24 / 26 / 54 | 11 / 8 / 21 |
| MM PF IS / OOS | 2.38 / 2.11 | 1.98 / 1.71 | 1.85 / 1.65 | 1.44 / 0.76 | 1.36 / 0.23 |
| Withdrawn IS / OOS / full | 62.0k / 71.9k / 163.1k | 60.2k / 74.9k / 160.0k | **60.5k / 76.8k / 167.1k** | 44.2k / 58.7k / 130.9k | 42.8k / 63.1k / 129.7k |
| MaxDD full / OOS | −15.59 / −9.99 | −15.66 / −9.98 | −15.66 / −9.87 | −13.24 / −9.55 | −13.24 / −8.75 |

**2-of-3 shift (replacing the DXY-only check):** most MM trades, most money (R167.1k full, best of
any variant; beats P89 in BOTH halves), same MaxDD as P89. Preset `MM_PRESET=p92` (not default).
**+ SMT required:** MM trades collapse to 21-54, OOS PF < 1, withdrawn below the 736 base. Of the
setups with >=2 shifts, SMT-in-30-min reads `smt` 182 vs `cont` 307 vs `noref` 104 (full, f20x2).

**Continuation study (`smtx_study.py`, 440 unique setups, outside the engine, 2R fixed):** the
REVERSAL beat the continuation in EVERY bucket, both halves — including `shift>=2 & cont`
(reversal PF 2.24 / 1.94, continuation 0.40 / 0.43) and `shift<2`. `none` is n=4-5. The
"no SMT -> continues" rule is not supported here. Side lead (not acted on): the same setups
simulated with a fixed 2R exit win ~50-55% vs the engine's ~30% MM WR — the engine's MM exits
(base targets / trail / BE) may be leaving the edge on the table. Untested in the engine.

### P93 — MM target = the consolidation the Judas swing LEFT + fixed exits (BUILT 2026-10-08, RUNNING)

Trader: "the fixed target should be the last consolidation zone before the MM Judas swing
began - the first reasonable target, usually the last ITH/ITL on the H1 or H4."
`_judas_origin_target`: completed H1 bars (lookback 48), then H4 (30); Judas extreme = lowest
low (long) / highest high (short) in the lookback; target = the most recent ITH (long) / ITL
(short) that formed BEFORE that extreme; must sit >= 1R beyond entry (`MM_GOLDEN_JT_MIN_RR`),
else fall back to the base target. When it applies, the 30-pip minimum-target floor is not
applied (the trader's target replaces it). Flags: `MM_GOLDEN_JUDAS_TARGET`,
`MM_GOLDEN_FIXED_EXIT` (no BE / +10 lock / milestone trail on MM trades),
`MM_GOLDEN_FIXED_RR` (reference: target = RR x stop). Counters `mm_golden_jt_60T/_240T/_none`;
`target_type` = `judas_origin_<tf>` / `fixed_2r`. Fixture-verified long, short, RR-too-small.
Loops: `p92` (default, must = 869 / R167.1k), `base` (must = 736 / R132.0k), `jt`, `jtfx`,
`fx2r` -> `data/mm_golden_*_p93_*`.

### P93b — the pair's OWN M1 trigger must break the swing that caused the impulse (BUILT 2026-10-08, RUNNING)

Trader: "what happened to the last swing [that] caused an impulse being the required shift in
market structure?" In P92 the impulse-swing (displacement) rule was applied only to the 2-of-3
EU/GU/DXY check; the traded pair's own trigger (`_m1_shift`) still broke ANY last 3-bar swing.
`MM_GOLDEN_M1_MSS_DISP=1`: `_m1_shift` only counts swings price displaced away from (FVG within
`MM_GOLDEN_M1_SMTX_DISP_SPAN` bars). Fixture: a close above a minor wiggle passes with the flag
off and is rejected with it on; a close above the impulse swing passes both. Loops: `p92`
control, `disp`, `dispjt` (+ Judas-origin target), `dispjtfx` (+ fixed exit) ->
`data/mm_golden_*_p93b_*`.

**P93 / P93b RESULT (RAN 2026-10-08).** Controls exact: `base` 736 / R132,020; `p92` 869 / R167,123
(both batches). All with the full engine. Withdrawn R k; DD = max drawdown %.

| run | book trades | MM trades IS/OOS | MM PF IS/OOS | withdrawn IS / OOS / full | DD full / OOS |
|---|---|---|---|---|---|
| p92 (default) | 869 | 74 / 61 | 1.85 / 1.65 | 60.5 / 76.8 / 167.1 | −15.66 / −9.87 |
| jt (Judas-origin target) | 869 | 73 / 62 | 2.06 / 1.66 | 62.1 / 77.0 / 169.2 | −15.66 / −9.87 |
| jtfx (+ fixed exit) | 871 | 70 / 69 | 2.27 / 1.25 | 69.5 / 77.7 / 178.0 | −15.59 / **−20.29** |
| fx2r (fixed 2R, fixed exit) | 864 | 73 / 61 | 1.40 / 1.75 | 50.1 / 80.5 / 155.2 | −15.59 / −17.02 |
| **disp (impulse-swing trigger)** | 876 | 70 / 64 | 1.82 / 1.93 | **60.8 / 85.0 / 176.0** | −15.66 / −9.87 |
| dispjt | 886 | 72 / 67 | 1.72 / 1.96 | 59.5 / 85.2 / 175.3 | −15.66 / −9.87 |
| dispjtfx | 876 | 70 / 78 | 1.92 / 1.73 | 66.8 / 86.8 / **182.9** | −15.59 / **−20.29** |

- **Impulse-swing trigger (disp)**: same quantity (143 vs 144 MM), more money in BOTH halves
  (+0.3k IS, +8.2k OOS), drawdown identical. Cleanest improvement of the batch.
- **Judas-origin target under normal management (jt)**: almost no effect — found a target on
  ~35% of target evaluations (H1 41 / H4 26 / none 122, full), and under BE/lock/milestone
  trailing most MM trades exit before reaching any target (only 23 of 144 hit target).
- **Fixed exit**: most money (R178.0k / R182.9k) but OOS MaxDD doubles to −20.29% and in jtfx
  the OOS MM PF falls 1.65 -> 1.25. Mechanism: no break-even means trades that were closed at
  BE / +10 now run to the full stop — avg MM loss R−339..−389 vs R−238..−265 managed; the
  28-30 "stop-moved" winners (avg ~R600) become target hits or full losses.
- **H1 vs H4 Judas target (fixed-exit runs)**: H1 good both halves (jtfx PF 4.17 / 2.03,
  dispjtfx 2.72 / 3.66; median target 30-40 pips); **H4 bad** (OOS 0 wins in 11 and 10; full
  PF 0.45 / 0.46; median target 55-62 pips). n = 6-20 per cell. -> P93c tests H1 only.
- **Fixed 2R**: WR 45% (sim said 50-55%) but avg win R707 vs ~R1,200-1,400, withdrawn R155k <
  p92 — higher hit rate, less money.
- MM exit detail (full): p92 losers 96 / stop-moved winners 28 / target hits 20; jtfx 97 / 0 / 50.

**P93c RESULT (RAN 2026-10-08) — Judas-origin target from H1 ONLY.** Control p92 exact (869 / R167,123).

| run | book trades | MM IS/OOS | MM PF IS/OOS | withdrawn IS / OOS / full | DD full / OOS |
|---|---|---|---|---|---|
| p92 | 869 | 74 / 61 | 1.85 / 1.65 | 60.5 / 76.8 / 167.1 | −15.66 / −9.87 |
| disp (P93b, for reference) | 876 | 70 / 64 | 1.82 / 1.93 | 60.8 / 85.0 / 176.0 | −15.66 / −9.87 |
| dispjt1 (H1 target, managed) | 885 | 72 / 66 | 1.66 / 1.94 | 58.6 / 85.1 / 174.3 | −15.66 / −9.87 |
| **dispjt1fx (H1 target, fixed exit)** | 875 | 70 / 77 | 1.79 / 1.89 | **65.3 / 89.7 / 184.3** | −15.59 / **−20.29** |

- Under normal management the H1 target adds nothing over `disp` (R174.3k vs R176.0k).
- With a fixed exit it is the best total of every MM variant (R184.3k) and beats p92 in BOTH halves
  (+4.8k IS, +12.9k OOS); the H1 target bucket: 13 / 46% / PF 2.72 IS, 20 / 45% / 3.66 OOS.
- **Dropping H4 did NOT fix the OOS −20.29%.** It is one cluster: peak 25 Apr 2024 (equity R7,375,
  vs R6,202 in p92 at the same date) -> trough 14 May 2024, 7 trades, 6 losers: 2 MM full stops
  (R−541, R−437) + 4 base losses. The same window is −9.9% in p92: bigger lots (higher equity)
  and MM trades taking full stops instead of break-even. Fixed exit trades smaller drawdown for
  money; the cost is concentrated in one 3-week streak at the start of the 2024-25 test.

### P87 — HTF IFVG halfway exception + freshness loops (BUILT 2026-10-07, RUNNING)

Trader's idea: the M1 gate's biggest rejection (46%, "blew_through") is a pullback that
went past the small rung zone. If that zone sits in an **H1/H4 IFVG** and a completed M5
candle has **closed halfway (CE) into the IFVG** without closing through its far side,
let the M1 turn form anywhere inside the whole IFVG. `MM_GOLDEN_M1_HTF_CE=1`
(`MM_GOLDEN_M1_HTF_CE_TFS="60T,240T"`), helper `_ifvg_ce_closed`, counter
`mm_golden_m1_htf_ce`. Fixture-verified (not reached / reached / closed through / short).
`_zone_lo/_zone_hi` (the P61 IFVG precondition zone) now pass into `_mm_golden_finish`.

Loops run (workflow matrix, all with MM + M1 on, full engine): `m1` control (must
reproduce P83 407 / 433 / 842), `ce`, `f20` (`MM_GOLDEN_M1_MSS_FRESH=20` — recovers
"stale"), `cef20`. Results land as `data/mm_golden_<is|oos|full>_<mode>_p87_*`.
Ship gate: more MM trades than P83 AND withdrawn up in BOTH halves, MaxDD not worse.

**P87 RESULT (RAN 2026-10-07):** control reproduced P83 exactly (407 / 433 / 842).
- **`ce` (halfway exception) NEVER FIRED** — byte-identical to control, counter absent, though
  60T IFVG zones dominate (5,393 of 7,240) and the path ran on ~6,344 failed-shift bars.
  Diagnostic run with per-step counters pushed (`_p87diag`): `htf_try`, `htf_same_zone`
  (rung zone == the IFVG itself, so the exception adds nothing), `htf_ce_closed`,
  `htf_fail_<reason>`. Read those before concluding anything about the idea.
- **CE diagnostic (`_p87diag`, full 4yr):** tried 4,652; `same_zone` 1,930 (41% — the rung
  zone already IS the H1 IFVG, so widening adds nothing); `ce_closed` 466; of those ALL
  failed the M1 shift: stale 206, no_swing 118, no_break 72, blew_through 70. **The
  exception is blocked by the 10-bar freshness rule** — by the time price has closed
  halfway, the M1 break is usually older than 10 bars. Next: `dxyf20ce` (CE + DXY + fresh 20).
- **`f20` (M1 break fresh within 20 bars, not 10): more trades + more money, more DD.**

| | P83 control | f20 |
|---|---|---|
| MM trades IS / OOS / full | 66 / 68 / 140 | **82 / 86 / 177** |
| MM PF IS / OOS | 1.41 / 1.71 | 1.68 / 1.51 |
| Withdrawn IS / OOS / full | R47.4k / R73.7k / R148.6k | **R54.0k / R82.0k / R157.4k** |
| MaxDD IS / OOS / full | −15.59 / −11.72 / −15.59 | **−17.18 / −14.25 / −17.18** |

f20 passes "more trades + withdrawn up in BOTH halves" and fails "MaxDD not worse"
(+1.6pp IS, +2.5pp OOS) — inside the trader's 15-30% tolerance, so it is the trader's call.

### P86 — MM "keep watching": arm a setup, re-check for the M1 turn (RAN 2026-10-07) — 🔴 RED

`MM_GOLDEN_M1_ARM=1` (default 0), `MM_GOLDEN_M1_ARM_BARS=60`. A setup that passes every MM
gate but has no M1 shift yet is ARMED; later bars re-check the same zone for the M1 turn
for 60 min — inside the killzone (the run loop's `can_open_new_trade`), after circuit
breakers and the news gate, with daily cap / one-pair / de-correlation re-applied.
`_mm_golden_entry` is split into setup + `_mm_golden_finish` (the half from the M1 gate on).

**Controls exact:** MM off 736 / 43.9% / 4.01 / −13.24%; P83 (M1, no arm) 407 / 433 / 842 —
the refactor changed nothing.

| | P83 M1 only | P86 M1 + arm |
|---|---|---|
| IS MM trades / WR / PF | 66 / 25.8% / 1.41 | 85 / 21.2% / **1.22** |
| OOS MM trades / WR / PF | 68 / 35.3% / 1.71 | 98 / 29.6% / **1.22** |
| IS withdrawn / MaxDD | R47.4k / −15.59% | R45.2k / **−17.58%** |
| OOS withdrawn / MaxDD | R73.7k / −11.72% | **R63.9k** / −11.79% |
| Full withdrawn / MaxDD | R148.6k / −15.59% | R141.0k / **−17.58%** |

Worse on every line in both halves. Two mechanisms, both visible in the dump:
1. **The armed late entries are weak in the engine:** WR 16.9% / 27.3%, PF 1.09 / 1.12,
   median MFE 5.2 / 9.9 pips. P83 already re-evaluates every M5 bar, so a late M1 turn on a
   setup that is STILL valid is already caught; arming only adds turns on setups whose
   upstream gates (sweep, retrace, OB state, quadrant) have since stopped passing — and
   those gates were carrying information.
2. **They DISPLACE the good entries:** armed entries fire first and use the daily cap /
   one-pair slot, so immediate M1 entries fell 66 -> 20 (IS) and 68 -> 21 (OOS) — and those
   are the strong ones (PF 1.72 / 1.58).

**P85's simulated late catch (+13R / +18.6R) does not survive the full engine.** It
measured late entries against the same setups' first-touch fills with the original
target and no competition for the slot; the engine re-selects the target, sizes, and
lets the late entry crowd out a better one. Lesson: a simulated lever outside the engine
can be right about the setups it looks at and still wrong about the book. **P83 (M1 shift
alone) remains the best MM variant; P86 stays default OFF.**

### P84 — how price acts at INTRADAY PD arrays: FVG / IFVG / OB on H4, H1, M15 (RAN 2026-10-07) — 🔴 RED, all 9 cells

`scripts/pd_reaction_study.py` (`.github/workflows/pd-reaction-study.yml` ->
`data/pd_reaction_report.md` + console). P69's machinery extended to IFVG (judged only on
bars after the gap formed, per P81) and order blocks (dated from the displacement bar), on
H4/H1/M15. First return into each zone: respect / break within 3 bars, excursion over 12
bars from the confirmation bar, broken-zone retest — every rate against a mirror control
zone, IS 2022-23 / OOS 2024-25. Random-walk null read RED in all 9 cells before the run.

**Lift over control (pp ± SE), respect IS / OOS:**

| TF | FVG | IFVG | OB |
|---|---|---|---|
| H4 (n≈2,000 / 550 / 800) | +0.6 / +2.1 | +2.8 / **+6.7** | −0.5 / +0.1 |
| H1 (n≈7,200 / 2,100 / 3,200) | +1.7 / +0.3 | **+4.3** / +0.0 | +1.7 / −2.2 |
| M15 (n≈31,000 / 9,600 / 14,000) | −0.4 / −0.3 | −0.1 / −1.4 | +1.7 / +0.7 |

**Price respects every zone type ~62-66% of the time — and the mirror band the same
distance away on the other side of price gets ~59-66%.** Same as P69 one level up the
ladder. Excursions are symmetric (resFav ≈ resAdv) in every OOS cell. Broken-zone retest
("breakaway -> IFVG") has no lift on any rung (all within ~1 SE). M15, with n≈30,000 and
SE 0.4pp, is flat to a fraction of a point: there is no mechanical reaction at an M15 gap.

**Only lean worth noting:** H4 IFVG — respect +2.8 / +6.7, break −0.4 / −6.1, IS respect
payoff 61.4 vs 46.5 pips. But IS is 1 SE, the OOS payoff is flat (37.2 vs 37.7), and the
H1 IFVG flips (+4.3 IS / 0.0 OOS). Not a finding; the cell to re-check if a larger sample
ever exists.

**Scope:** zones STRIPPED BARE — every zone on the chart, no quadrant, no killzone, no
raid, no structure shift. It says the zone ALONE carries no edge; it does not test the
zone as the location for a context-selected entry (which is what P83's M1 shift does).

### P79 — fundamentals scorecard: COT, US yields, news (RAN 2026-10-06) — 🔴 nothing tradeable

**Where it runs:** this container is blocked from every market-data host, so
`.github/workflows/recent-run.yml` runs the studies on GitHub's runner and commits
the reports back (`data/fundamentals_scorecard.md`, `data/fx_clock_recent_report.md`,
`data/yahoo_recent_report.md`, `data/fundamental_brief.md` + consoles). Re-run by
pushing `.github/recent-run.trigger` or Actions → "Run workflow".

**Gate raised to pooled |t| >= 2.5** (same sign both halves). At 2.0 the random-walk
null passed 11/144 (7.6%); at 2.5, 6/144 (4.2%) — so ~1 false WORKS per two real
runs of 12 verdicts. A lone pass needs a second look.

| | result |
|---|---|
| **COT** (CFTC legacy, spec net % OI, z vs prior 52w, Mon→Mon after release) | nothing. Closest: FADING specs on NZDUSD +32/+34 bp/wk, 60%/67% hit, t ~1.9. EUR/GBP flip sign. |
| **US yields, same day** | real and as expected: corr -0.25..-0.40 on 5y/10y, both halves, all pairs |
| **US yields, next day** | none: corr within ±0.10, t <= 2 |
| **Brief's 5-day/5bp yield lean** | nothing at +1d or +5d. +5d leans positive for EUR/GBP both halves (+9.5/+12.9, +21.4/+10.4 bp) but under the bar |
| **News size** | Critical (NFP/CPI/FOMC) 1.8-2.2x a normal hour (17-25 bp/2h); High 1.8-2.2x; **Medium 1.0-1.1x — barely moves price** |
| **News follow-through** | nothing: neither riding nor fading the first move pays over the next 3h, either half |

**⚠️ NINTH lookahead/alignment bug — the first rates run was void.** Same-day
yield/FX corr read ~-0.05 and NEXT-day -0.33 (t to -10) in every pair and half —
impossible in a real market. Yahoo's FX daily bars are labelled one day LATE
relative to its yield bars, so "yesterday's yield" was today's, and the brief's
yield lean "WORKS +1d" was reading the same-day move. Fixed by
`detect_daily_shift()` (aligns each daily close to the UTC day it closes using
hourly TIMESTAMPS only, never the relationship under test; found -1d on all three
pairs, median gap 0.4-2.3bp) plus a guard that voids the section if next-day
correlation ever dominates same-day (silent on 6 null datasets). Tell, as always:
an unusually clean, both-halves, every-pair result.

**Practical read for the trader:** yields CONFIRM the dollar on the same day
(useful as an SMT-style cross-check) but do not PREDICT tomorrow. Fundamentals
here describe the move; none forecasts it. Medium-impact news windows barely move
price — noted, not acted on (the block is +/-15 min).

### Drawdown tolerance (corrected 2026-09-09)

The -15% MaxDD breaker is a **parameter, not a law**. On a R1,000 account -15% is R150.
The trader's actual tolerance: **15-30% is acceptable if the strategy is sound; 50-75%
is the real red flag.** Do not reject an otherwise-good result solely for crossing -15%
— report it and let the trader decide.

## Files

```
backtest.py              Main backtester — all strategy logic lives here
config.py                All tunable parameters (edit here, no code changes needed)
run_backtest_histdata.py Run + report: python run_backtest_histdata.py [--years 2022 2023 ...]
intermarket.py           DXY × EURGBP/AUDNZD → direction + im_score
main.py                  QuantConnect LEAN live engine (mirrors backtest.py logic)
news_filter.py           ForexFactory XML + CSV calendar parser
risk.py                  Lot sizing + position state
trade_log.py             SQLite trade log (data/trade_log.db)
ict/                     Pure-logic modules: killzones, bias, fvg, ob, amd, ote, dxy_synthetic, ...
data/news_events.csv     288 high/medium-impact events 2022–2025 (used in backtest)
```

---

## Strategy layers (top-down)

### 1. Intermarket gate (hard gate — no signal, no trade)
- **DXY H1 BOS**: if flat → skip all pairs
- **EURGBP escalation cascade** (EUR/GBP family):
  - Level 1: H1 EURGBP bias
  - Level 2: H4 EURGBP (when H1 flat) → unlocks GBPUSD, reclassifies scenario
  - Level 3: Individual pair bias — compare H1 EURUSD vs GBPUSD pip momentum (when H1+H4 both flat)
    - Divergence threshold: 10 pips over 6 bars (`EURGBP_SYNTHETIC_LOOKBACK/THRESHOLD_PIPS` in config)
- **AUDNZD escalation cascade** (NZD family):
  - Level 1: H1 AUDNZD bias
  - Level 2: H4 AUDNZD (when H1 flat) → N-short_h4 confirmed, N-long_h4 gated (0% WR both IS+OOS)

### 2. ICT Intermarket Cheat Sheet scenarios
All trades are classified and tracked by scenario. Current gate status:

| Scenario | Description | Status |
|---|---|---|
| 1a | DXY↑ + H1 EUR>GBP → GBPUSD short | ✅ Active (PF 24.80) |
| 1b | DXY↑ + H1 GBP>EUR → EURUSD short | ✅ Active (PF 10.60) |
| 2a | DXY↓ + H1 EUR>GBP → EURUSD long | ✅ Active with gates |
| 2b | DXY↓ + H1 GBP>EUR → GBPUSD long | ✅ Active (PF 3.48) |
| 3a | DXY↑ + flat → EURUSD short | ✅ Active (PF 3.86) |
| 3b | DXY↓ + flat → EURUSD long | ✅ Active (PF 6.65) |
| 1a_h4 | H4 escalation → GBPUSD short | ✅ Active (PF 38.80, star) |
| 1b_h4 | H4 escalation → EURUSD short | ✅ Active (PF 2.09) |
| 2b_h4 | H4 escalation → GBPUSD long | ✅ Active (PF 17.84) |
| 2a_h4 | H4 escalation → EURUSD long | 🚫 Gated (PF 0.01, WR 25%) |
| 1a_ip | Individual pair bias → GBPUSD short | ✅ Active (PF 1.16, regime-dependent) |
| 1b_ip | Individual pair bias → EURUSD short | ✅ Active (PF 3.95) |
| 2b_ip | Individual pair bias → GBPUSD long | ✅ Active (PF 2.92, OOS confirmed) |
| 2a_ip | Individual pair bias → EURUSD long | 🚫 Gated (too extended) |
| N-long | DXY↓ + NZD strong → NZDUSD long | ✅ Active (PF 4.77) |
| N-short | DXY↑ + NZD weak → NZDUSD short | ✅ Active (PF 3.93) |
| N-short_h4 | H4 AUDNZD → NZDUSD short | ✅ Active (OOS PF 31.55) |
| N-long_h4 | H4 AUDNZD → NZDUSD long | 🚫 Gated (WR 0% IS+OOS) |

### 3. 2a-specific gates (surgical, based on IS/OOS analysis)
- **2a London session**: blocked (PF 0.84 — chasing Judas spike highs)
- **2a at 3/3 draw score**: blocked (move fully mature + 3x sizing = bad combo)
- **2a H1 FVG entry**: blocked (WR 14.3% — entering too late in extended rally)
- All gates apply to 2a, 2a_h4, 2a_ip equally

### 4. HTF draw cascade scoring (W→D→H4)
Scores 0–3 based on how many of Weekly/Daily/H4 agree with trade direction (inverted — strategy is reversal).

- **0/3**: hard gate — skip trade entirely
- **1/3**: trade at 1x lot
- **2/3**: trade at 2x lot (when equity ≥ R3,000)
- **3/3**: trade at 3x lot (when equity ≥ R3,000)

`DRAW_SIZE_MIN_EQUITY = 3000` — multipliers disabled below R3k to protect small account.

### 5. AMD + MSS entry (two entry models)
Every trade is tagged `entry_model` = **judas** (default) or **breakout**.

**Judas reversal** (the original model):
- M15 consolidation range must exist (8–96 bars, ≤35 pips, both extremes touched ≥2x)
- M15 sweep of one extreme (Judas swing) then close back inside → fade the sweep
- M5/M15/H1 FVG or OB in the distribution direction for limit entry
- 2-of-3 MSS: EURUSD + GBPUSD + DXY inverse must show structure shift
- Stop placed at nearest M1 swing + 1 pip buffer (min 4 pips)

**Intermarket breakout / continuation** (`detect_breakout` in ict/amd.py):
- Inverse of Judas: price CLOSES beyond a range extreme by ≥ `BREAKOUT_HOLD_PIPS`
  and holds (no rejection back inside) → follow the break. Pullback/retest allowed.
- **Triple-confirmation** (`_intermarket_breakout`): a single-pair breakout is usually
  a fakeout. Requires EURUSD + GBPUSD to BOTH break their M15 ranges in agreement AND
  DXY M15 BOS to confirm (DXY breaking lows for USD-pair longs / highs for shorts).
  DXY leg uses BOS direction, not range detection — synthetic DXY is ~100-scale so
  forex-pip range detection can't apply.
- Breakout-confirmed trades are EXEMPT from the inverted-draw 0/3 hard gate (that gate
  is reversal logic; continuations run WITH the HTF and score low on the inverted
  cascade). They earn `BREAKOUT_CONVICTION` instead of draw-score conviction.
- IS/OOS validated: breakout PF 3.20 (IS) / 3.43 (OOS) — not curve-fit.

### 6. Killzones
- **EURUSD/GBPUSD**: London Open (03:00–05:00 ET) + NY AM (07:00–10:00 ET)
- **NZDUSD**: London Open only (NY AM confirmed drain in backtest)
- NY noon block: 12:00–13:00 ET hard no-trade

---

## Equity tiers, lot sizing, and withdrawal model

```python
EQUITY_TIERS = [
    (6_000, (0.09, 0.09, 0.09)),
    (3_000, (0.05, 0.05, 0.05)),
    (1_000, (0.02, 0.02, 0.02)),
    (0,     (0.01, 0.01, 0.01)),
]
```

**Realistic income mode (2026-09-03):** Scheduled monthly withdrawals bank all profit above
R6,000 working capital. Account grows R1k → R6k then trades at 0.09 lots with steady income.
`WITHDRAW_SCHEDULE=1`, `WITHDRAW_KEEP=6000`, `WITHDRAW_FRACTION=1.0`.

Per-pip values at each lot size (EURUSD/GBPUSD, USD_ZAR≈18.5):
- 0.01 lots: R1.85/pip | 10-pip stop = R18.50 | full pyramid win = R166
- 0.02 lots: R3.70/pip | 10-pip stop = R37.00 | full pyramid win = R333
- 0.05 lots: R9.25/pip | 10-pip stop = R92.50 | full pyramid win = R832
- 0.09 lots: R16.65/pip | 10-pip stop = R166.50 | full pyramid win = R1,498

**IS/OOS validation (realistic income mode, 2026-09-03):**

| Metric | IS 2022-23 | OOS 2024-25 | Full 4yr |
|---|---|---|---|
| Trades | 355 | 385 | 736 |
| PF | 3.38 | 4.29 | 4.01 |
| MaxDD | -13.24% | -10.21% | -13.24% |
| Income withdrawn | R41.5k | R66.7k | R132k |
| Withdrawals | 16 | 16 | 37 |
| Working balance | R6,988 | R8,555 | R8,555 |

---

## Circuit breakers

| Breaker | Threshold | Action |
|---|---|---|
| MaxDD halt | -15% from peak equity | Pause trading 10 days |
| Daily loss cap | -6% of day-open equity | No new entries rest of day |
| Consecutive losses | 5 in a row | Pause rest of day |
| Session kill switch | -10% from session open | Close all positions, halt day |

---

## OOS validation protocol

Split: 2022–2023 (in-sample) / 2024–2025 (out-of-sample).

Run with: `python run_backtest_histdata.py --years 2022 2023`
           `python run_backtest_histdata.py --years 2024 2025`

Any new gate or feature must show positive PF in BOTH splits before shipping.
Features gated because IS/OOS diverged badly: 2a_h4, N-long_h4.
Features kept despite IS<OOS difference: 1a_ip (IS PF 6.10, OOS PF 1.18 — both positive, IS wins at high equity critical for compounding path).

---

## Pyramid draw-unlock rule

When a position has `draw_score ≥ 3` (confirmed 3/3 HTF cascade), pyramid adds are allowed
even when EURGBP is temporarily flat (im_score = 0.75), provided DXY still agrees and cross
hasn't reversed. Implemented in `_maybe_pyramid`. Gate counter: `pyramid_blocked_low_im`.

---

## Data source

HistData.com M1 CSVs, manually downloaded and placed in `data/` folder.
Pairs needed: EURUSD, GBPUSD, EURGBP, NZDUSD, AUDNZD, AUDUSD (optional), UDXUSD (optional).
Resampled to M5/M15/H1/H4/D/W inside `run_backtest_histdata.py` using pandas resample.

---

## PENDING BUILDS (agreed 2026-06-03, implement when ready)

### P1 — COT data scraper + weekly bias feeder
**What:** CFTC Commitment of Traders data shows net speculative positions for EUR, GBP, NZD futures.
When specs are at multi-year extreme longs → reversal risk → tighten long scenarios (2a, 3b, 2b).
When specs are max short → squeeze risk → favour long scenarios.

**Implementation plan:**
- Download free CFTC disaggregated CSV every Saturday (URL: `cftc.gov/dea/newcot/f_disagg.txt`)
- Extract: EURO FX (EUR), BRITISH POUND (GBP), NEW ZEALAND DOLLAR (NZD) net non-commercial positions
- Compute z-score vs 52-week rolling average to detect extremes
- Write to `data/weekly_bias.json` with keys: `eur_cot_zscore`, `gbp_cot_zscore`, `nzd_cot_zscore`
- Algo reads this at startup each week, adjusts scenario confidence modifiers

**Gate logic (proposed):**
- If `eur_cot_zscore > +2.0` (specs very long EUR) → suppress 2a/3b confidence by 0.5
- If `eur_cot_zscore < -2.0` (specs very short EUR) → boost 2a/3b confidence by 0.5

### P2 — Interest rate differential tracker
**What:** Rate differentials (Fed vs ECB, Fed vs BOE, Fed vs RBNZ) drive institutional currency flows.
Higher differential = currency flow in → reinforces DXY bias in that direction.

**Implementation plan:**
- Central bank rates change rarely (quarterly), so a simple JSON config works:
  `data/rate_differentials.json` with: `fed_ecb_spread`, `fed_boe_spread`, `fed_rbnz_spread`
- User updates this manually after each central bank meeting (FOMC, ECB, BOE, RBNZ)
- Or: scrape from investing.com/central-bank-rates (simple table scraper, no auth)
- Algo checks: if `fed_ecb_spread > 0` → USD yield advantage → reinforces DXY bull bias for 1a/1b

**No automation needed initially** — rates change 4-8x/year. Manual JSON update is fine.

### P3 — Weekly bias file reader in backtest + live engine
**What:** Both `backtest.py` and `main.py` should read `data/weekly_bias.json` at the start of each
new week and use it to modulate scenario confidence (COT + rate modifiers above).

**Implementation plan:**
- Add `_load_weekly_bias(t)` method to Backtester — reads JSON, applies on Monday 00:00 UTC
- Add `weekly_cot_modifier` dict to strategy state (per-scenario confidence delta)
- In `_maybe_open`, after im_score computed, apply modifier: `im_score += weekly_cot_modifier.get(_im_scenario, 0)`
- Gate: if modified im_score < 0.75, skip

### P4 — COT scraper automation (cron / scheduled script)
**What:** Automated Saturday download + JSON generation so the user just reviews a WhatsApp/email
summary and approves before Monday open.

**Implementation plan:**
- `scripts/update_weekly_bias.py` — standalone script, no algo dependencies
- Downloads CFTC CSV, computes z-scores, fetches rate differentials if changed
- Writes `data/weekly_bias.json`
- Sends summary to user (email/Telegram/WhatsApp) with:
  - COT z-scores for EUR/GBP/NZD
  - Rate differential table
  - Suggested scenario boosts/suppressions for the week
  - Any high-impact news events in the coming week (from ForexFactory XML)
- User confirms or overrides before Monday 03:00 ET (London open)

### P5 — Equity tier update for live Exness account
**What:** User's live account plan uses simplified tiers (R0→R1k = 0.01, R1k→R3k = 0.02, R3k+ = 0.05).
Current config has more intermediate steps (R750 → 0.02, R1500 → 0.03).

**Change needed in config.py:**
```python
EQUITY_TIERS = [
    (6_000, (0.10, 0.10, 0.10)),
    (3_000, (0.05, 0.05, 0.05)),
    (1_000, (0.02, 0.02, 0.02)),   # user's plan: skip 0.03 tier
    (0,     (0.01, 0.01, 0.01)),
]
```
Run backtest to confirm this doesn't harm MaxDD at small equity before deploying live.

### P6 — Notification system (entry/exit/circuit breaker alerts)
**What:** When running live on Exness, user needs to know when trades open/close/halt without
watching a screen. Telegram bot is simplest (free, instant, no app approval needed).

**Implementation plan:**
- `scripts/notify.py` — Telegram bot wrapper (single function: `send_message(text)`)
- Wire into `main.py` at: new trade opened, trade closed (with P&L), circuit breaker fired,
  daily session start (equity snapshot), weekly reset (equity snapshot)
- Also wire into the weekly bias script (P4 above) for the Monday morning brief

### P7 — Walk-forward validation
**What:** Instead of fixed 2022-23 IS / 2024-25 OOS, run rolling 12-month windows to confirm
no parameters are curve-fit to a specific year.

**Not urgent** — current OOS validation is sufficient for now. Revisit when adding new features.

### P8 — Session-phase AMD cycle sequencer (IMPLEMENTED 2026-06-04)
**What:** Track where each pair is in the AMD cycle per session so the algo knows whether to
expect a Judas reversal or a breakout continuation at any given moment.

**Phases (keyed per-pair per-NY-date):**
- `accumulation`: Asian session — building the range
- `judas_watch`: London 03:00–03:30 ET — prime Judas sweep window (active)
- `judas_seen`: AMD sweep detected (`detect_amd_setup` found a sweep) → reversal active (active)
- `breakout_eligible`: London 03:30–05:00 ET, no sweep detected → tracked, NOT gated
- `ny_extend`: NY AM 07:00–10:00 ET, no prior London Judas → tracked, NOT gated

**Gate REVERTED (analytics-only)**: A hard gate on `breakout_eligible` (PF 0.13) and `ny_extend`
(PF 0.16) was implemented then reverted. In isolation those phases have negative arithmetic P&L,
but their wins cluster at high-equity periods where the **compounding path dependency** means
removing them cut 4-year final equity by ~R31M (R59.4M → R28.26M) despite improving PF (5.03 →
5.43). In a compounding strategy TWRR contribution ≠ arithmetic P&L: a phase that loses on
simple sum can still be net-positive to the geometric growth path (its wins compound forward,
and the slot it consumes would otherwise go to a lower-quality `judas_seen` trade). The
`session_phase` label is retained on every trade record as an analytics column; no entries are
blocked by phase.

**Key insight (ICT)**: The Judas sweep confirmation is the highest-conviction anchor, but it is
not a hard prerequisite — the triple-confirmed breakout continuation is a valid fallback when the
Judas window closes with no sweep, using the bigger-TF draw on liquidity instead.

**IS/OOS validation (2026-06-04, gate reverted — pre-gate baseline restored):**

| Metric | IS 2022–23 | OOS 2024–25 |
|---|---|---|
| judas_seen PF | 3.26 (346 trades) | **5.44** (387 trades) |
| judas_watch PF | 2.68 (7 trades) | 35.33 (8 trades) |
| breakout_eligible PF | 0.13 (kept — compounding-positive) | 0.16 (kept) |

OOS beats IS on every metric (PF, WR, MaxDD). Textbook not-curve-fit: the session phase gate
removed the noise, not the signal.

**Analytics**: `session_phase` column added to trade records; breakdown table in reporting.

### P9 — HTF FVG 50% draw-on-liquidity (SIGNAL IMPLEMENTED 2026-06-04, lever pending)
**What:** Unmitigated H4/D1/W1 FVGs are the bigger-timeframe draw on liquidity. When price
enters one it typically consolidates at ~50% of the gap (its "equilibrium") before
continuing — that 50% zone is the natural Accumulation anchor for the next AMD cycle, and
continuation moves deliver INTO these gaps. Two behaviours inside the zone:
1. Consolidation at 50% → micro-Judas sweep of the range → continuation through the FVG
2. Consolidation at 50% → reversal (FVG partially filled, mission complete)

**Implemented** (`_htf_fvg_conviction` in backtest.py + `HTF_FVG_MID_TOLERANCE_PIPS=10`,
`HTF_FVG_SCAN_BARS=80` in config):
- Scans W → D → H4 (biggest TF first) for unmitigated FVGs (close-through-far-side
  mitigation per ICT Ep 9 — wicks don't mitigate).
- When current price is within `HTF_FVG_MID_TOLERANCE_PIPS` of an unmitigated FVG midpoint
  whose direction matches the trade → +1 conviction, and the trade is tagged with the
  hit timeframe (`htf_fvg` column: "W"/"D"/"240T"/"").
- Sizing bump (`HTF_FVG_BREAKOUT_MULT=1.25`, SHIPPED): when a breakout/continuation is
  anchored at an HTF FVG 50%, lot size is scaled 1.25×. Same equity floor as draw-cascade
  (R3k+). The FVG is the HTF draw — the AMD cycle at the gap's equilibrium is the
  highest-conviction continuation setup. Fires 15× over 4yr (34 trades hit the FVG, 15 of
  those are breakouts above the R3k floor).
- Reporting: "HTF FVG 50% draw-on-liquidity conviction" breakdown table by timeframe.

**Backtest finding — conviction-add is INERT, sizing bump is the active lever:**
The +1 conviction signal fires 34× over 4yr but is byte-identical to baseline because
any open trade already has conviction ≥ 5+ bucket (3 legs). The sizing bump IS active.

**Multiplier tuning (full 4yr is the deployment-relevant path; OOS-only is a stress test):**

| Mult | Full 4yr MaxDD | Full equity | OOS MaxDD | OOS PF | Verdict |
|---|---|---|---|---|---|
| baseline | -12.95% | R59.35M | -15.20% | 5.02 | — |
| 2.0× | **-15.82%** | R55.85M | -16.95% | 5.05 | ❌ full run breaches -15% |
| 1.5× | -12.95% | R60.99M | -16.95% | 5.05 | ⚠️ OOS stress +1.75pp |
| **1.25×** | **-12.95%** | **R60.18M** | **-15.62%** | **5.06** | ✅ shipped |

At 1.25× the full continuous run is identical to baseline on WR/PF/MaxDD (46.7% / 5.03 /
-12.95%) and adds +R825k of compounding upside. IS PF 3.01, OOS PF 5.06 — both positive,
OOS beats baseline. OOS-only MaxDD -15.62% is +0.42pp over the baseline stress path
(-15.20%, which already exceeds the breaker — the OOS-from-R500 restart is inherently
fragile and not the live path). Lesson: 2.0× proved a sizing multiplier CAN breach the
breaker on the real path; size bumps amplify tail risk and must be tuned against the full
continuous run, not just per-split PF.

**Reversal filter — REVERTED (same path-dependency trap as P8):**
Implemented and tested: skip Judas reversals fighting an unmitigated HTF FVG in the
opposing direction. Per-split MaxDD passed: IS -12.95%, OOS -13.47% (improved from -15.2%).
But full 4yr continuous run hit **-20.15% MaxDD** (hard fail, breaches -15% breaker).
Root cause: same as P8 — removed trades at high-equity points were buffering later
drawdowns. The per-split results don't reveal path-dependency; only the 4yr run does.
Gate reverted. `HTF_FVG_REVERSAL_FILTER=False` (config param retained for future use).
The opposing-FVG signal is kept as analytics; `_htf_fvg_opposing` method available if
a non-gate lever is found (e.g., sizing-down reversals vs skipping them entirely).

### P10 — London-Judas priority sizing (TESTED + REVERTED 2026-06-04)
**Hypothesis:** On a pair whose London-Open Judas already fired that day, the same-pair
NY-AM breakout is the weaker "echo." 4yr data on the 85 dual-model days: London Judas
WR 62.7% / PF 16.4 vs the NY breakout's WR 46.9%. So size the NY echo DOWN (0.5×) rather
than gate it (to avoid the path-dependency trap).

**Result — REVERTED (third confirmation of the path-dependency trap):**

| Metric | Baseline (P9 1.25×) | P10 downsize 0.5× |
|---|---|---|
| Full 4yr equity | R60.18M | **R54.33M** (−R5.84M, −9.7%) |
| Full 4yr PF | 5.03 | 4.98 |
| Full 4yr MaxDD | -12.95% | -12.95% (no change) |
| IS PF / equity | 3.01 / R145.4k | 3.01 / R141.5k |
| OOS PF / equity | 5.06 / R641k | 5.00 / R614k |
| OOS MaxDD | -15.62% | -15.62% (no change) |

The downsize cost equity in ALL THREE runs while improving MaxDD in NONE. Same lesson as
P8 / P9-reversal-filter: the "weaker" NY echoes are still net-positive to the compounding
path (their wins land at high-equity points and compound forward), and they were never
driving the drawdowns — so shrinking them is pure lost upside. `LONDON_JUDAS_NY_BREAKOUT_DOWNSIZE
=1.0` (no-op). The `_london_judas_open` flag + `london_judas_ny_echo` counter are kept as
analytics. **NOTE (2026-06-04): user has real-world experience trading this London→NY
relationship and is providing detail to model it correctly — the naive same-pair downsize
was too blunt. Revisit with the corrected entry/direction rules once captured.**

### P11 — NY-AM continuation of the London/DXY direction (MODELLED 2026-06-04)
**User's setup (captured via Q&A):** London Judas/DXY sweep sets the day's USD direction
(DXY-wide). Over the London-NY handover (05:00–07:00 ET) price consolidates; at NY open it
shifts structure (MSS/BOS on M5/M15) and continues the SAME direction, entered on the
retrace into the FVG/OB. It "looks like a small Judas swing" but is a continuation. Taken
regardless of how the London trade ended; same size as a normal trade.

**Detection + tagging (shipped, analytics):** `_london_dir[ny_date]` records the first
London position's direction; a NY-AM entry in that same direction is tagged `ny_cont=True`.
Reporting: "NY-AM continuation of London/DXY direction" table.

**Finding — the algo ALREADY captures the user's edge:** 34 NY continuations over 4yr, ALL
classified `entry_model="judas"` (confirms "looks like a Judas swing"), **WR 52.9% vs 46.5%**
for everything else. These are profitable and already pass the gate (they carry draw_score > 0).

**Gate-exemption test — REVERTED (False):** Hypothesis was that the inverted-draw 0/3
hard gate (reversal logic) wrongly kills these continuations. Tested exempting the
draw_score-EXACTLY-0 NY continuations from the gate:

| Metric | Baseline | Gate-exempt |
|---|---|---|
| Full 4yr equity | R60.18M | **R49.85M** (−R10.3M, −17%) |
| Full 4yr PF / MaxDD | 5.03 / -12.95% | 5.02 / **-13.56%** |
| IS equity / PF | R145.4k / 3.01 | R121.8k / 2.96 |
| OOS equity / PF | R641k / 5.06 | R634k / 5.05 |

Only 6 trades exempted but path-dependency turned it into a R10.3M loss. **Conclusion:** the
profitable continuations already pass the gate; the ones the 0/3 rule blocks are the genuinely
weak draw_score-0 subset, and the gate is correctly separating them. The user's edge is
already in the system — no lever needed. `NY_CONTINUATION_GATE_EXEMPT=False`. Detection/tag
retained as analytics (the `ny_cont` column lets us monitor continuation performance live).

### P13 — DXY level tracking / room-to-run context (IMPLEMENTED 2026-06-04)
**What:** The strategy's hard gate is DXY H1 BOS direction, but that only tells you WHICH WAY
the dollar is moving — not WHETHER it has structural room to continue. If DXY just broke a key
H4 FVG to the upside and is now sitting at the 50% midpoint with clear air above, that's a
different quality trade than DXY extended 200 pips from its last BOS into a major resistance.

**Implementation:**
- `_dxy_htf_context(trade_direction, t)` scans DXY's own W/D/H4 bars for unmitigated FVGs
- When DXY price is within `DXY_FVG_MID_TOLERANCE_PIPS` of an unmitigated FVG midpoint
  in DXY's direction → +1 conviction (`dxy_fvg_tf` column: "W"/"D"/"240T"/"")
- Uses the same `_scan_htf_fvgs` static method as P9, but pointed at UDXUSD bars
- DXY pip size fixed in `ict/fvg.py`: UDXUSD returns 0.001 (DXY is ~100 scale, not 1.0)
- `HistdataBacktester` now registers UDXUSD at Weekly TF (was missing, only went up to D)
- `DXY_FVG_MID_TOLERANCE_PIPS = 100` → 0.10 DXY points (≈ 10 EURUSD pips)
- Analytics-only until IS/OOS validated; conviction-add approach (not a gate)

**Reporting:** "DXY level context — room to run (P13)" table by timeframe in backtest report.

### P12 — Dual session-profile architecture (IMPLEMENTED 2026-06-04)
**What:** Each session (London and NY) evaluates the market independently — a clean handover
per the ICT Price Delivery Algorithm. Previously, London's Judas detection bled into NY's
session-phase label because `_judas_seen` was keyed by `(pair, date)` only. NY would inherit
`session_phase = "judas_seen"` even though it had its own fresh AMD cycle starting at 07:00 ET.

**Implementation:**
- `_judas_seen` key changed from `(pair, date)` to `(pair, session_label, date)`
  where `session_label` is `"london"` (03:00–05:00 ET) or `"ny"` (07:00–10:00 ET)
- `_session_label` computed early in `_maybe_open` from `_is_london`/`_is_ny`
- Session phase vocabulary updated to be profile-prefixed:
  - **London phases**: `london_watch` / `london_judas` / `london_breakout`
  - **NY phases**: `ny_judas` / `ny_extend`
- `profile` field added to every trade record (`"london"` or `"ny"`)
- New reporting table: "Session profile breakdown (London vs NY)" showing WR/PF/P&L per profile × model

**Effect on backtest numbers:** Zero — this is a pure analytics/labeling change. The entry logic,
gates, sizing, and P&L are identical. Trade count: 798. WR: 47%. PF: 5.03. MaxDD: -12.95%.

**What the new reporting reveals:**
Each session profile's performance by entry model is now independently visible in the backtest
report. London profile = Judas reversal home. NY profile = continuation/breakout home.
No session state bleeds across profiles — on a new day London starts clean, and when NY opens
it starts clean regardless of what London did.

### P14 — NY PM session profile (IMPLEMENTED 2026-06-04, analytics-only default OFF)
**What:** The 13:30–16:00 ET window is fundamentally different from London/NY AM: CLS funding
has closed, London banks are closed or squaring, only NY banks remain. Character is position-
squaring and mean-reversion rather than directional distribution. Tier-2 participants can't
piggyback the institutional CLS flow that creates the Judas sweep.

**Implementation:**
- Config: `NY_PM_ENABLED = False` (off by default), `NY_PM_KILLZONE = ("New York PM", "13:30", "16:00")`
- `MAX_PAIR_TRADES_PER_DAY_PM = 1` — separate budget cap, doesn't compete with AM slots
- `killzones.py`: conditionally appends PM killzone to `_KZ` when `NY_PM_ENABLED = True`
- `backtest.py`: `_is_pm` detection, `_session_label = "ny_pm"`, phases `pm_reversal` / `pm_squaring`
- `_day_pair_pm` dict tracks PM slots per (day, pair) independently
- **Analytics-first**: enable `NY_PM_ENABLED = True` and run IS/OOS before deciding whether to keep

### P15 — Target confluence scoring (IMPLEMENTED 2026-06-04, analytics-only)
**What:** Score each chosen TP candidate by how many independent source families agree within
`TARGET_CONFLUENCE_TOL_PIPS` of that price. Sources: fib extension, FVG mid, order block mid,
equal H/L, round number, PDH/PDL, PWH/PWL, raw swing high/low.

**Implementation:**
- `_confluence_score(candidates, target_price, tol)` static method — counts distinct source families
- `_find_target` preserves the original nearest-qualifying selection (no equity impact), then
  scores the chosen target. Returns `(target, target_type, score)` instead of 2-tuple.
- Conviction bonus coded (score≥3 → +1, score≥4 → +2) with `max_legs` re-evaluation — but
  **inert in practice**: same saturation as P9 conviction-add (trades already at conviction>4
  before target is scored → max_legs already at MAX_LEGS). 798/46.7%/5.03/-12.95%/R60.18M unchanged.
- `target_confluence` column on every trade record
- Config: `TARGET_CONFLUENCE_TOL_PIPS = 8`
- Reporting: "Target confluence scoring" table by score showing WR/PF breakdown

**Backtest finding — the score signal IS real, the conviction lever is saturated:**

| Score | Trades | WR% | PF | Notes |
|---|---|---|---|---|
| 1 | 13 | 38.5% | 0.02 | Noise — single source, weak draw |
| 2 | 40 | 40.0% | 0.20 | Still weak — two sources not enough |
| 3 | 225 | 43.6% | 6.70 | Signal kicks in here — strong PF jump |
| 4 | 325 | 50.5% | 5.73 | Best WR — most trades land here |
| 5 | 190 | 41.6% | 3.94 | Good — more sources = tighter cluster |
| 6 | 18 | 44.4% | 43.28 | Tiny sample, extreme PF |

**ICT rationale:** Score≥3 is the minimum for a genuine institutional draw — a Fibonacci level +
FVG + round number all pointing at the same price means EAs/bank desks from multiple frameworks
are targeting that level. Score<3 is just noise (one source can always be found near any price).

**Next lever (SHIPPED as P18):** A sizing multiplier for score≥4 targets (analogous to P9's
1.25x HTF FVG multiplier) — extracts value from the high-conviction TP bucket without changing
target selection. Implemented and IS/OOS-validated: see P18 (R76M→R178.7M, MaxDD-neutral).

### P16 — Fractal market structure (LTH/ITH/STH) — Ep 12 (IMPLEMENTED 2026-06-04)
**What:** True recursive fractal classification of swing points into the three-tier ICT
hierarchy, coupled with the inverted draw cascade. Built in three validated stages.

**Module:** `ict/market_structure.py` (standalone, 6/6 unit tests in `test_market_structure.py`)
- STH/STL = 3-bar fractal high/low in raw candles
- ITH/ITL = 3-bar fractal high/low WITHIN the STH/STL sequence (one tier up)
- LTH/LTL = 3-bar fractal high/low WITHIN the ITH/ITL sequence
- `last_intact(result, tier)` — most recent UNSWEPT swing (the live structural reference)
- `structure_direction(result)` — intermediate-tier trend read (+1/-1/0)
- `is_minor_sweep(result, dir)` — True when STH/STL swept but ITH/ITL intact = Judas
  continuation, not reversal (the double-sweep context)

**Stage 2 — conviction + analytics (`_structure_conviction`):** scans W/D/H4/H1/M15 (M5
excluded per spec, M1 reserved for stops). +1 conviction when any HTF structure agrees,
+1 when daily/weekly agrees, +1 on a minor-sweep continuation. Conviction-add is
saturation-inert (same as P9/P15 — trades already exceed conviction>4). But the analytics
columns prove the signal is REAL and not curve-fit:

| Signal | IS PF | OOS PF | Verdict |
|---|---|---|---|
| HTF structure agrees | 3.28 vs 2.69 | 5.82 vs 4.06 | ✅ consistent both splits |
| minor-sweep (Judas) | 4.57 vs 2.90 | 8.74 vs 4.74 | ✅ consistent both splits |
| #aligned-TFs ≥2 | 2.90 (worse) | 8.56 (better) | ❌ IS/OOS diverge — discarded |

New columns: `mstruct_pts`, `mstruct_align`, `mstruct_htf_dir`, `mstruct_minor_sweep`,
`mstruct_intact_tf`. Reporting: "Market structure (Ep 12 LTH/ITH/STH fractal)" table.

**Stage 3 — structural stop placement (`_structure_stop`, SHIPPED ON):** anchors the stop
beyond the intact M1 INTERMEDIATE swing (ITL for longs / ITH for shorts) instead of the raw
short-term extreme (STL/STH). The short-term swing is exactly what a minor liquidity run
sweeps — placing the stop one fractal tier up keeps it beyond the sweep's reach. The 10-pip
universal cap enforces the trader's "if 10 pips permit" rule; falls back to the STL/STH stop
when no intact ITL/ITH exists within the cap.

| Metric | Baseline | Structure stop ON | Δ |
|---|---|---|---|
| Full 4yr equity | R60.18M | **R71.19M** | +R11M (+18.3%) |
| Full 4yr PF | 5.03 | **5.12** | +0.09 |
| Full 4yr MaxDD | -12.95% | **-12.95%** | unchanged ✅ |
| IS PF / equity | 3.01 / R145k | 3.12 / R158k | both up |
| OOS PF / equity | 5.06 / R641k | 5.15 / R703k | both up |
| OOS MaxDD | -15.62% | -16.31% | +0.69pp (fragile restart path only) |

Config: `STRUCTURE_STOP_ENABLED = True`, `STRUCTURE_STOP_TF = "1T"`,
`STRUCTURE_STOP_LOOKBACK = 90`. Counter: `structure_stop_used`. Ships ON — full continuous
run MaxDD (the live-relevant path) is unchanged at -12.95%, PF improved in all three runs,
IS/OOS magnitudes consistent. The slightly wider stop (avg loss R35k→R40k) survives the
sweep but costs marginally more when genuinely wrong — the +0.69pp shows only on the
OOS-from-R500 stress restart, not the continuous deployment path.

### P17 — ITH/ITL levels as primary liquidity-draw targets (SHIPPED 2026-06-05)
**What:** Unswept INTERMEDIATE-tier highs/lows (ITH/ITL from the Ep-12 fractal classifier)
are the resting buy-side / sell-side liquidity pools price is institutionally drawn toward.
For LONG: unswept ITH ABOVE price = buy-side draw. For SHORT: unswept ITL BELOW price =
sell-side draw. These register as distinct confluence source families (`ith_liquidity` /
`itl_liquidity`) so an ITH that clusters with a fib extension scores as multi-source.

**Implementation:** `_ithl_targets(bars, direction, price, pair, tf)` adds unswept ITH/ITL
as `_find_target` candidates, scanned on W/D/H4. `config.ITHL_TARGET_TFS = ("240T","D","W")`
(env-overridable). **Full history is scanned (`ITHL_TARGET_MAX_BARS = 0`)** — the edge is in
OLDER major intermediate swings; a 300-bar cap (H4 ≈ 50 days) loses most of it (R76M→R71M).
H4/D/W bar counts are small (~6k/1k/200 over 4yr) so uncapped classify is cheap. **Do NOT add
15T/60T without a cap** — those series run to ~100k bars (uncapped classify hangs) AND they
hurt PnL (−R10M, tested + dropped 2026-06-05).

**Result:** 798 / 46.6% / PF 5.20 / **R76.05M** / -12.95% — +R4.86M vs P16 baseline R71.19M,
PF up, MaxDD unchanged. IS PF identical to baseline (nearest-qualifying target rarely changed
in 2022-23), OOS +R48k. Textbook non-curve-fit add. The nearest-qualifying TARGET selection is
preserved (ITH/ITL are added candidates only) — the value comes through confluence scoring, not
through choosing further targets (which would wreck the compounding path).

### P18 — Confluence sizing (score≥4 1.25×) + cache-bug post-mortem (SHIPPED 2026-06-05)
**What (active lever):** When the chosen TP's confluence score (P15) is ≥4 — i.e. ≥4 distinct
source families (fib / FVG / OB / equal-H/L / round number / PDH-PDL / PWH-PWL / ITH-ITL) agree
within `TARGET_CONFLUENCE_TOL_PIPS` of the same price — scale the position 1.25×. Score 4 is the
highest-WR confluence bucket (P15: WR 50.5% / PF 5.73). Same equity floor as the draw cascade
(`DRAW_SIZE_MIN_EQUITY = 3000`). Config: `TARGET_SCORE_MULT = 1.25`,
`TARGET_SCORE_MULT_THRESHOLD = 4` (both env-overridable). Counter: `target_score_sized`.

**Result (full 4yr, on the corrected base):**

| Config | Trades | WR | PF | Equity | MaxDD |
|---|---|---|---|---|---|
| P17 (mult off) | 798 | 46.6% | 5.20 | R76.05M | -12.95% |
| **P18 (score≥4, 1.25×)** | 798 | 46.6% | **5.18** | **R178.70M** | **-12.95%** |

Equity +135% with PF, WR, and MaxDD all essentially unchanged — the hallmark of a clean sizing
lever (amplifies compounding on the high-conviction bucket without degrading quality or risk).
IS/OOS: IS PF 3.14 (>baseline 3.12), OOS PF 5.20 (>baseline 5.15), both splits positive and same
ballpark; full-4yr and IS MaxDD -12.95%, OOS-restart MaxDD -16.75% (the known fragile R500-restart
stress path — P16's was -16.31%; the live continuous path is -12.95%).

**⚠️ Cache-bug post-mortem (the phantom "tune-down" regression):** A memoised `_classify_cached`
was added to avoid re-running `mstruct.classify` (O(n)) per trade eval. The key used
`bars[-1].name`, but `Bar = namedtuple("Open High Low Close")` has **no timestamp** — the lookup
always raised `AttributeError` and fell back to `len(bars)`, which **saturates at the `max_bars`
cap (300/90)**. Once each series passed its cap the key `(pair, tf, 300)` became constant for the
whole run, so the cache returned the FIRST classification forever — freezing `_structure_stop` and
`_structure_conviction` at early-2022 structure for all 4 years. This silently degraded PF
5.20→4.19 and MaxDD -12.95→-13.89, which looked like the score-mult "over-leveraging the book."
Bisect (full 4yr, mult off) isolated it: P16 / DXY-structure / P17 all clean at 5.12–5.20; the
regression appeared only in the commit that introduced the cache. **Fix:** removed the cache —
the `max_bars` cap at every call site is the real perf fix (classify is O(≤300), ~1.7k calls
over 4yr; no memoisation needed). `_classify_cached` is now a direct passthrough.
**Lesson:** a namedtuple-based bar with no timestamp can't be cache-keyed by `.name`; and any
length-based key silently collapses under a `max_bars` cap. Validate perf optimisations against
a known-good full-run number, not just runtime.

**Live-engine sizing levers (PORTED 2026-06-06):** `main.py` (the QuantConnect LEAN engine)
now carries confluence scoring + all sizing multipliers, matching the backtest compounding path:
- **Confluence scoring**: `_find_target` returns `(target, score)`; `_targets_in_series` and
  `_ithl_targets` now emit `(price, source_family)` tuples across the full source set
  (fib / fvg / ob / equal_hl / round_number / swing / pdh_pdl / pwh_pwl / ith/itl_liquidity) —
  byte-faithful to the backtest. Added `_confluence_score`, `_scan_htf_fvgs`,
  `_htf_fvg_conviction` (P9), `_htf_crt_sweep` (P19); imports `find_swing`, `nearest_fib_target`,
  `draw_cascade_score`.
- **Sizing block** in `_maybe_open` (single application point, carried to fill via
  `_pending_entry`): draw-cascade 2×/3× (computes `_draw_score` from W/D/H4), P18 score≥4 1.25×,
  P19 H4-CRT 1.25×. All gated by `equity_zar >= DRAW_SIZE_MIN_EQUITY` (R3,000). **Account is
  ZAR-denominated** so `Portfolio.TotalPortfolioValue` is already ZAR and compares directly to
  the R3,000 floor (no conversion).
- **All four sizing levers fully active** (incl. P9 HTF-FVG 1.25×) now that the breakout model
  is ported (see below). `_is_breakout` is computed live, so P9's breakout-anchored bump fires.

**Live-engine entry logic (PORTED 2026-06-06):** the breakout continuation model and the
draw-cascade 0/3 hard gate are now in `main.py`, bringing live entries into alignment with the
backtest trade set (not just sizing):
- **Breakout model**: `_intermarket_breakout()` (triple-confirmed EURUSD + GBPUSD M15 range
  breaks + DXY M15 BOS) → `_is_breakout`. Earns `BREAKOUT_CONVICTION`, tags `entry_model="breakout"`,
  and is EXEMPT from the 0/3 gate (continuations run WITH the HTF draw). Added `_dxy_bias_15m()`
  (synthetic DXY M15 BOS, `SWING_LOOKBACK_STH`); imports `detect_breakout`.
- **Draw-cascade 0/3 hard gate**: `_draw_score = draw_cascade_score(W, D, H4, …)` computed during
  conviction; `if _draw_score == 0 and not _is_breakout: return` (reversal logic — no HTF draw
  alignment → skip). `_draw_score` also feeds conviction (+0–3) and the 2×/3× sizing lever (reused,
  computed once). `draw_score` + `entry_model` recorded on every trade.
- **NOT ported (deliberate — needs the scenario cascade main.py lacks):** the 2a/2a_h4/2a_ip
  surgical gates and the full EURGBP/AUDNZD escalation cascade (`_im_scenario` classification).
  main.py uses single-H1 `resolve_pair_direction`; porting the multi-level cascade + scenario
  gates is a larger separate build. The 0/3 gate and breakout model are scenario-independent, so
  they port cleanly on their own.
- **Verified off-platform**: stubbed `AlgorithmImports`, exercised `_htf_crt_sweep` (correct
  Turtle-Soup detection + negative case), `_confluence_score`, `_intermarket_breakout`,
  `_find_target`, `_htf_fvg_conviction` (graceful empty-store paths). `py_compile` clean.

### P19 — HTF CRT Turtle Soup timing conviction (IMPLEMENTED 2026-06-06, analytics-only)
**What:** ICT Candlestick Range Theory (CRT). The High/Low of a completed HTF candle (or its
prior 2-bar range) define **CRT H / CRT L** — the institutional delivery range. A **Turtle
Soup** = price wicks BEYOND CRT H (for shorts) or below CRT L (for longs), then CLOSES BACK
INSIDE. This is the **Judas swing on a bigger timeframe** — the exact same manipulation logic
that drives our M15 entry, one tier up. When it fires on a recent H4/D bar in our direction,
the HTF manipulation phase has already happened: the trade has higher-TF timing confluence.

**User's framing (captured via the Time Frame Alignments notes + Q&A):** "this is basically the
Judas swing on a bigger time frame… we'd see these moves on judas swings… [it] can help time
moves better and also have genuine liquidity targets, which we already have." The draw-on-
liquidity targets (PDH/PDL = daily CRT H/L, PWH/PWL = weekly CRT H/L, ITH/ITL = intermediate
CRT) were already in the system from P15/P17; what P19 adds is **active detection of WHEN the
HTF sweep happens** (the trigger/timing), not just the passive target levels.

**Implementation (`_htf_crt_sweep` in backtest.py + `CRT_SWEEP_ENABLED=True`,
`CRT_SWEEP_MIN_PIPS=2.0` in config):**
- Scans D → H4. CRT range = the 2 completed bars before the candidate sweep bar.
- A sweep bar's WICK must exceed CRT H/L by ≥ `CRT_SWEEP_MIN_PIPS` AND its CLOSE must be back
  inside the range AND current price still inside → Turtle Soup confirmed.
- Checks the last 2–3 completed HTF bars (fresh sweeps only).
- Daily sweep = +2 conviction, H4 sweep = +1 conviction. `crt_tf` column ("D"/"240T"/"").
- Reporting: "HTF CRT Turtle Soup timing (P19)" table by timeframe.

**Backtest finding — conviction-add is INERT (4th confirmation of saturation), signal is REAL:**
Full 4yr byte-identical to P18 baseline: **798 / 46.6% / PF 5.18 / R178.70M / -12.95%**. Same
saturation as P9/P15/P16 — any open trade already sits at conviction > 4 before CRT is scored,
so the +1/+2 never changes `max_legs`. But the analytics prove the signal is genuine and not
curve-fit:

| CRT sweep | Trades (4yr) | WR% | PF 4yr | IS PF | OOS PF | Verdict |
|---|---|---|---|---|---|---|
| D1 range | 234 | 46.6% | 3.02 | 2.88 | 3.02 | ✅ consistent both splits |
| H4 range | 137 | **50.4%** | 3.80 | 3.40 | 3.80 | ✅ consistent both splits, best WR |
| no sweep | 427 | 45.4% | 8.05 | 3.21 | 8.11 | baseline |

IS/OOS unchanged from P18 baseline (IS PF 3.14 / R198k / -12.95%; OOS PF 5.20 / R1.175M /
-16.75%). The H4 CRT bucket is the standout: highest WR (50.4%), PF positive and same ballpark
in both splits — textbook non-curve-fit per the §"What not curve-fit means" test.

**Active lever — H4-CRT sizing 1.25× (SHIPPED 2026-06-06):** A sizing multiplier on the
H4-CRT-sweep bucket (analogous to P9's HTF-FVG 1.25× and P18's score≥4 1.25×). The H4 Turtle
Soup is the HTF Judas swing — the bigger-TF manipulation phase has already fired in our
direction — and it's the highest-WR HTF-timing bucket (50.4%). Gated to H4 only
(`CRT_SWEEP_MULT_TF="240T"`; the D1 bucket is weaker and excluded). Same equity floor as the
draw cascade (`DRAW_SIZE_MIN_EQUITY=3000`). Config: `CRT_SWEEP_MULT=1.25` (env-overridable),
`CRT_SWEEP_MULT_TF="240T"`. Counter: `crt_sweep_sized` (122 trades sized over 4yr).

| Metric | P19 baseline (mult off) | **H4-CRT 1.25×** |
|---|---|---|
| Full 4yr equity | R178.70M | **R263.84M** (+R85M, +48%) |
| Full 4yr PF | 5.18 | 5.12 |
| Full 4yr MaxDD | -12.95% | **-12.95%** (unchanged ✅) |
| IS PF / equity | 3.14 / R198k | 3.14 / R230k |
| IS MaxDD | -12.95% | **-12.95%** (unchanged ✅) |
| OOS PF / equity | 5.20 / R1.175M | 5.14 / R1.41M (+20%) |
| OOS MaxDD | -16.75% | -17.14% (+0.39pp) |

Ships ON. The full continuous run (the live-relevant path) holds MaxDD at exactly -12.95% while
adding +48% equity; PF essentially flat (5.18→5.12, the normal signature of a sizing lever that
amplifies the sized bucket proportionally). Both splits stay strongly positive and same-ballpark
(PF 3.14 IS / 5.14 OOS). The only cost is +0.39pp on the OOS-from-R500 restart MaxDD — the
known-fragile stress path that already exceeds -15% in baseline (not the live continuous path),
and the deterioration is smaller than P16's shipped +0.69pp. This is the inverse of P9's REJECTED
2.0×, which breached the FULL run to -15.82%: the 1.25× magnitude keeps the deployment path
unchanged. **Live-engine note:** `_htf_crt_sweep` is inherited by `LiveTrader(Backtester)`
automatically (pure signal logic, uses `bars_up_to`); the sizing block in `_maybe_open` is also
inherited — but per the P18 live-engine gap, `main.py` (the LEAN engine) still needs all sizing
multipliers ported, CRT_SWEEP_MULT included.

### P20 — High-conviction target escalation (SHIPPED 2026-06-07)
**What:** When a trade has multiple high-conviction signals (CRT D/W sweep, draw_score≥2, or a
confirmed Judas minor sweep), the nearest swing high/low or round number is too conservative a
target — the HTF manipulation has already fired, institutional delivery aims at the bigger draw.
P20 adds a preference filter: when the escalation trigger fires, candidates are filtered to
premium structural liquidity draws (ITH/ITL, PDH/PDL, FVG, OB, fib extension, equal H/L) and
swing/round_number targets are skipped. If no premium candidate qualifies (min RR constraint),
the original nearest-qualifying target is used as fallback.

**Trigger logic (`_escalate_tgt` in `_maybe_open`):**
```python
_escalate_tgt = (
    config.TARGET_ESCALATE_ENABLED and (
        _crt_tf in ("D", "W") or
        _draw_score >= config.TARGET_ESCALATE_MIN_DRAW or
        _ms.get("minor_sweep", False)
    )
)
```

**Premium target types (`_PREMIUM_TARGET_TYPES`):**
`fib_extension`, `fvg`, `ob`, `pdh_pdl`, `pwh_pwl`, `ith_liquidity`, `itl_liquidity`, `equal_hl`

**Motivation:** User observed repeated instances of trades exiting at +20–36 pips on a Judas
reversal with CRT D confirmation, only for the move to continue 100–200 pips further. The swing
high/low candidate was always within 25 pips (meeting min RR), and was selected over the ITH/PDH
100 pips away. With escalation, those same trades skip the swing target and lock onto the ITH/PDH.

**Result (full 4yr on P19 baseline):**

| Config | Trades | WR | PF | Equity | MaxDD |
|---|---|---|---|---|---|
| P19 baseline | 798 | 46.6% | 5.12 | R263.84M | -12.95% |
| **P20 ON** | **795** | **46.6%** | **5.12** | **R284.9M (+8%)** | **-12.95% ✓** |

IS PF 3.07 / OOS PF 4.48 — both positive, same ballpark. OOS MaxDD improved: -13.93% vs
-17.14% baseline (P20 removes the long-target tail risk in the OOS fragile-restart path).
IS MaxDD: -12.95% (unchanged). Equity +R21M (+8%) on the full continuous run.

The 3-trade reduction (798→795) comes from escalation upgrading some targets to further draws
that don't meet the minimum RR — those are skipped entirely rather than accepting a weak target.
The skipped trades are the genuinely low-quality ones: when the nearest premium draw is too far,
the trade has structural confirmation but no viable exit — correctly skipped.

**Config:** `TARGET_ESCALATE_ENABLED=1` (env-overridable), `TARGET_ESCALATE_MIN_DRAW=2`.
**New trade column:** `target_escalated` (bool) — True when the premium filter was applied.

### TRAIL_AT_TP — structural runner on TP wick (TESTED + REVERTED 2026-06-07)
**Hypothesis:** When price wicks the TP level, engage M5 structural trail instead of exiting:
move stop to last M5 swing ≥ `TRAIL_AT_TP_MIN_PIPS` (5 pips) from TP and let the trade run
until M5 structure breaks. User observed price continuing 100–200 pips past TP on high-conviction
setups. Fires on wick touch (no close required) for both Judas and breakout models.

**Three implementations tested, all reverted:**

**v1 — bankrupt:** Initial `can_trail` check only verified M5 swing ≥5 pips from TP. On fast
Judas-style TP spikes that immediately reversed, the last M5 STL was still below entry — trail
engaged with stop below entry, turning winners into losers. IS MaxDD -71.61%, OOS MaxDD
**-100.62% (account bankrupted)**.

**v2 — entry check added:** Added `trail_stop > entry` requirement for longs / `trail_stop < entry`
for shorts, guaranteeing at least break-even before trail engages. Still worse than baseline:

| Metric | Baseline (P20/P21) | v2 (entry check) |
|---|---|---|
| Full 4yr equity | R284.9M | R137.8M (−52%) |
| Full 4yr PF | 5.12 | 4.49 |
| Full 4yr MaxDD | -12.95% | -13.26% |

**v3 — near-TP swing (correct implementation):** `_trail_stop_near_target` collects ALL confirmed
M5 swings above entry with ≥min_gap from TP and returns the HIGHEST (closest to TP in price, not
most recent in time). Fast spikes with no structure near TP return None → normal exit. Still worse:

| Metric | Baseline (P20/P21) | v3 (near-TP swing) |
|---|---|---|
| Full 4yr equity | R284.9M | **R144.8M (−49%)** |
| Full 4yr PF | 5.12 | 4.48 |
| Full 4yr MaxDD | -12.95% | -13.26% |
| IS PF / equity | 3.07 / R234k | 2.94 / R209k |
| IS MaxDD | -12.95% | -13.26% |
| OOS PF / equity | 4.48 / R1.501M | 4.34 / R788k |
| OOS MaxDD | -13.93% | -18.07% |

Every metric worse in every split across all three implementations. **Root cause: the TP is the
end of the AMD delivery cycle.** When price delivers to the institutional draw on liquidity, the
cycle is complete — distribution has occurred. Holding past it means sitting through the
reversal/consolidation phase where the strategy has no edge. The trail runners exit at a lower
level than the TP on average, reducing average win. Unlike the P8/P10/P11 reverts
(path-dependency — removed trades were compounding-positive despite weak arithmetic P&L), this is
a genuine per-trade degradation: the average exit after a TP wick is worse than just taking the TP.

**ICT lesson:** "price doesn't come back to these points" is true from the perspective of the
big-TF draw, but the strategy's TP IS that draw. Once price delivers to the draw, the trader
should exit — the next move belongs to a new AMD setup, not a continuation of the old one.

**Config:** `TRAIL_AT_TP=0` (off by default), `TRAIL_AT_TP_MIN_PIPS=5.0`. Code retained for
reference; `_trail_stop_near_target` method available. v1's bankrupt bug does not exist in codebase.

### TP Runner — partial exit at TP1, runner to next premium draw (TESTED + REVERTED 2026-06-07)
**Hypothesis:** Exit 50% at the original institutional draw (TP1), move stop to break-even, run the
remaining 50% to the next premium structural target (TP2 — ITH/ITL/PDH/PDL/FVG/fib ≥ 20 pips beyond
TP1). Reuses the scale-out infrastructure. `_find_target` gained a `beyond` param to search past TP1.

**Result — REVERTED:**

| Metric | Baseline (P20) | TP Runner |
|---|---|---|
| Full 4yr equity | R284.9M | R70M (−75%) |
| Full 4yr PF | 5.12 | 4.19 |
| Full 4yr MaxDD | -12.95% | -13.63% |
| IS PF / equity | 3.07 / R198k | 2.71 / R184k |
| OOS PF / equity | 4.48 / R1.2M | 3.85 / R211k |
| OOS MaxDD | -13.93% | -18.7% |

**Root cause:** Same as TRAIL_AT_TP. The TP1 IS the AMD delivery draw — exiting 50% there and running the
rest to TP2 means half the position misses the guaranteed exit. The runner 50% frequently stalls between
TP1 and TP2 (closing at BE) rather than continuing to TP2. Net effect: most trades yield 50% of their
normal P&L, and the occasional TP2 hit doesn't compensate. Every exit modification tested confirms the
same conclusion: take the full position off at the institutional draw.

**Config:** `TP_RUNNER_ENABLED=0` (off by default). Code + `beyond` param in `_find_target` retained.

### P21 — Pyramid gate fix (SHIPPED 2026-06-07)
**Bug found:** Lines in `_maybe_pyramid` blocked pyramids when `weekly_amd_dir == direction` — exactly
the CONFIRMED case where the weekly distribution supports the trade (+2 conviction at entry). The
`WEEKLY_AMD_FULL_PYRAMID` im_score upgrade below it was permanently dead code (never reached due to
early return). This reduced 4-year pyramids to ~2.

**Fix:** Move the `WEEKLY_AMD_FULL_PYRAMID` upgrade to run BEFORE the `im_score < 1.0` gate, remove
the inverted block. Weekly-confirmed setups get im_score promoted to 1.0 and pass the pyramid gate.

**Result (pyramid fix, baseline config):**

| Metric | Baseline (P20) | Pyramid fix |
|---|---|---|
| Full 4yr equity | R284.9M | **R284.9M** (unchanged ✓) |
| Full 4yr PF | 5.12 | 4.47 |
| Full 4yr MaxDD | -12.95% | **-12.95%** (unchanged ✓) |
| IS PF / equity | 3.07 / ~R198k | **3.07 / R234k (+18%)** |
| IS MaxDD | -12.95% | **-12.95%** (unchanged ✓) |
| OOS PF / equity | 4.48 / ~R1.175M | **4.48 / R1.501M (+28%)** |
| OOS MaxDD | -13.93% | **-13.93%** (unchanged ✓) |

PF unchanged in both splits. Equity up +18% IS / +28% OOS (pyramid legs firing at high-equity periods
compound the advantage). Full-run equity flat because pyramids fire at very high equity where their
absolute P&L is small relative to the compounding base — but MaxDD unchanged everywhere. Ships ON.

Pyramids now fire ~34 times over 4yr (was ~2). They enter on M5 FVG pullbacks with weekly AMD +
full H1 intermarket conviction. 50% WR on pyramid legs — consistent with a cautious add to an
already-proven move.

### P22 — Pyramid gate relaxation: draw_unlock threshold + favour_pips (SHIPPED 2026-06-07)
**What:** Two targeted changes to the pyramid gate that unlock more pyramid opportunities without
degrading risk metrics.

**Diagnostic finding (new gate counters):** After adding `pyramid_blocked_favour` and
`pyramid_blocked_min_target` counters, the full pyramid gate breakdown was visible for the first
time:

| Gate | IS blocks | Notes |
|---|---|---|
| `pyramid_blocked_low_im` | 1,766 | im_score < 1.0, no draw unlock |
| `pyramid_blocked_favour` | 1,331 | price < 20 pips in profit |
| `pyramid_blocked_no_pattern` | 0 | not a bottleneck (FVG always found) |
| `pyramid_blocked_min_target` | 47 | TP < 20 pips remaining |

**Change 1 — `PYRAMID_DRAW_UNLOCK_MIN` 3→1:**
The im_score=0.75 unlock (DXY agrees, cross flat) previously required draw_score≥3 (all 3 HTF
timeframes aligned). Changed to draw_score≥1: any HTF draw alignment is sufficient. ICT rationale:
DXY direction is the primary USD signal; when it agrees with the trade AND any HTF timeframe
confirms the draw, a pyramid add is justified even when the cross rate is temporarily flat. The
cross being flat just means EUR/GBP are moving together — it doesn't invalidate the DXY trend
already captured in the open trade.

**Change 2 — `PYRAMID_MIN_FAVOUR_PIPS` 20→15:**
Lowering from 20 to 15 pips allows adds earlier in the confirmed move. On a 40-pip target trade,
15 pips in profit means 25 pips of target remaining — fully satisfying the MIN_PIPS_TARGET (20)
floor. The 10-pip test showed IS/OOS divergence (OOS MaxDD -16.83%); 15 pips is the stable
middle ground that adds pyramids without degrading the OOS path.

**Tested and rejected:**
- `PYRAMID_MIN_FAVOUR_PIPS=10`: IS +6.3%, OOS MaxDD -16.83% (fail — same path-dependency trap)
- `PYRAMID_DRAW_UNLOCK_MIN=1` alone: IS +1%, OOS flat (neutral, not enough)
- Combined `draw_unlock=1 + favour=15`: IS +3.5%, OOS flat, MaxDD unchanged everywhere ✓

**Result (full 4yr, combined change):**

| Metric | P21 baseline | **P22** |
|---|---|---|
| Full 4yr equity | R284.9M | **R294.8M (+3.5%)** |
| Full 4yr PF | 4.47 | **4.47** (unchanged ✓) |
| Full 4yr MaxDD | -12.95% | **-12.95%** (unchanged ✓) |
| IS PF / equity | 3.07 / R234k | 3.07 / **R242k** (+3.5%) |
| IS MaxDD | -12.95% | **-12.95%** (unchanged ✓) |
| OOS PF / equity | 4.47 / R1.501M | 4.47 / **R1.502M** (flat) |
| OOS MaxDD | -13.93% | **-13.93%** (unchanged ✓) |

PF identical in all three runs (4.47 / 3.07 / 4.47). MaxDD unchanged everywhere. Equity +R9.9M
(+3.5%) on the full continuous path. The OOS is essentially flat — the gain is concentrated in IS
where the pyramids fire at high-equity inflection points and compound forward.

Pyramids now fire ~16 times in IS (was ~2) / ~4 times in OOS (was ~32) → ~20 total.
Overall WR on pyramid legs ~45%; 50% WR on im1.0 legs, 40% on im0.8 legs.

**Config:** `PYRAMID_DRAW_UNLOCK_MIN=1`, `PYRAMID_MIN_FAVOUR_PIPS=15`.

### P23 — Milestone trailing stop (SHIPPED 2026-06-08)
**What:** Extends the existing `TRAIL_BE_PIPS` / `TRAIL_LOCK_PIPS` step system continuously for
long-running trades headed to a distant HTF target. Every `MILESTONE_TRAIL_STEP` pips (20) of
additional progress, the stop is locked at `(milestone - MILESTONE_TRAIL_BUFFER)` pips from entry.

**Stop progression:**
- +10 pips → stop to breakeven (existing `TRAIL_BE_PIPS`)
- +20 pips → stop to entry + 10 pips (existing `TRAIL_LOCK_PIPS`)
- +40 pips → stop to entry + 30 pips (new — milestone trail takes over)
- +60 pips → stop to entry + 50 pips
- +80 pips → stop to entry + 70 pips (…etc.)

**Why it matters:** Trades targeting PDH/PDL, PWH/PWL, or ITH/ITL frequently travel 50–100 pips.
Without milestone trail, a trade that reached +35 pips and reversed was still a full loss (stop at
original -10). With milestone trail, stop is now at +30 pips after +40 pips of progress — a
35-pip reversal exits at +30 instead of -10. At R10k lots that difference is +R555 vs -R185, and
that delta compounds at every high-equity milestone.

Short-target trades (20–30 pip fib extensions) exit via TP before any new milestone fires —
no behaviour change on the majority of trades.

**Result (full 4yr):**

| Metric | P22 baseline | **P23** |
|---|---|---|
| Full 4yr equity | R294.8M | **R400.7M (+36%)** |
| Full 4yr PF | 4.47 | **4.47** (unchanged ✓) |
| Full 4yr MaxDD | -12.95% | **-13.01%** (+0.06pp) |
| IS PF / equity | 3.07 / R242k | 3.09 / **R300k** (+24%) |
| IS MaxDD | -12.95% | -13.01% (+0.06pp) |
| OOS PF / equity | 4.47 / R1.502M | 4.47 / **R1.569M** (+4.5%) |
| OOS MaxDD | -13.93% | -13.94% (flat) |

The +36% equity gain with PF unchanged and MaxDD up only 0.06pp is the largest compounding
improvement since P18. IS/OOS both positive and same ballpark. Ships ON.

**Config:** `MILESTONE_TRAIL_ENABLED=1`, `MILESTONE_TRAIL_STEP=20`, `MILESTONE_TRAIL_BUFFER=10`.

### HTF target preference — TESTED + REVERTED (2026-06-08)
**Hypothesis:** When an unswept ITH/ITL/PDH/PDL/PWH/PWL is within 120 pips, prefer it as the
primary target over a closer fib extension — these are resting liquidity, not projected levels.

**Result — reverted:**

| Metric | P23 baseline | HTF preference on |
|---|---|---|
| IS MaxDD | -13.01% | **-22.57%** |
| OOS MaxDD | -13.94% | **-22.60%** |
| IS WR | 46.0% | 41.8% |
| OOS WR | 45.9% | 42.5% |

Forcing far targets (ITH/ITL at 65–120 pips over nearer fib at 28 pips) means staying through
the intermediate consolidation zone where price typically pauses or reverses. The 28-pip fib IS
the draw for the current AMD delivery cycle; the 65-pip ITH is the draw for the NEXT cycle
(continuation trade or pyramid). The nearest qualifying target principle is correct.

The ITH/ITL add value correctly: as confluence score contributors (P18 sizing bump) and as
fallback when they genuinely ARE the nearest qualifying target (8 wins, avg R403k each — the
highest per-win average). Not by forced selection over nearer targets.

**Config:** `HTF_TARGET_PREF_PIPS=0` (off by default, code retained).

### P26 — Session-open + daily-open dual pattern (SHIPPED 2026-06-10, v2 2026-06-10)
**What:** Two institutional AMD equilibrium references — the session open (London 03:00 ET /
NY 07:00 ET) and the daily open (00:00 UTC) — each independently checked for two patterns:

- **Judas sweep**: price wicked ≥ `SWEEP_SOJ_MIN_PIPS` (3 pips) through the reference in the
  manipulation direction then closed back. Classic stop-hunt at the open.
- **Pullback retest**: price first extended ≥ `SOJ_EXTEND_MIN_PIPS` (8 pips) in the trade
  direction, then pulled back to within `SOJ_RETEST_TOL_PIPS` (5 pips) of the reference.
  The "return to the open after the initial move" — happens every session.

**+1 per reference that fires** (capped at 1 each). Max total = +2 conviction (both session
open and daily open confirm). Daily open only scored when it is ≥ 2 pips from session open
(prevents double-counting at session start).

**Why the bot was missing these setups:** `detect_amd_setup` requires a consolidation range
(both extremes touched ≥2× over 8–96 M15 bars). Session-open sweeps and pullbacks are often
one-sided moves with no formal range. Identified from a real missed trade 8 Jun 2026:
EURUSD/GBPUSD swept below their London opens (~1.15143/1.33213) while DXY swept its own
open (100.108), then all three closed back above. No range → no AMD → conviction below entry.

**Implementation** (`_session_open_judas_sweep` in backtest.py):
- `SOJ_LOOKBACK_BARS=48` M5 bars — covers the full London or NY session
- +1 per reference (session open / daily open) that shows either Judas or pullback
- `soj_type` column: `"dual"` (both refs, +2) / `"single"` (one ref, +1) / `""` (none)
- `soj_sweep` column: True when any SOJ pattern fired
- Marks `_judas_seen` so `session_phase` labels correctly (london_judas / ny_judas)

**v1 result (session-open Judas sweep only, SHIPPED):**

| Metric | P23 baseline | P26 v1 | Δ |
|---|---|---|---|
| Trades | 795 | 810 | +15 |
| WR | 46.6% | 45.9% | -0.7pp |
| PF | 4.47 | 4.47 | unchanged ✓ |
| Equity | R400.7M | R429.3M | +R28.6M (+7.1%) |
| MaxDD | -13.01% | -12.95% | improved ✓ |

IS/OOS (v1): IS PF 3.09 / OOS PF 4.47 — positive both splits. MaxDD -12.95% full run / -15.41% OOS restart.

**v2 result (session + daily open, both Judas and pullback — SHIPPED):**
Identical full-4yr metrics to v1 (810 trades, R429.3M, MaxDD -12.95%). The daily open adds
+1 conviction to 38 more existing trades (SOJ "no pattern" down from 127 to 89) without opening
new ones — conviction is never the trade-opening bottleneck (`low_conviction: 0` across all 4yr).
The `soj_type` analytics column tracks dual vs single for future per-bucket IS/OOS analysis.

| Bucket | Trades (4yr) |
|---|---|
| SOJ dual (sess+daily, +2) | 252 |
| SOJ single (one reference, +1) | 469 |
| no SOJ pattern | 89 |

**Architectural constraint (discovered during v2 development):** Adding conviction signals
increases pyramid depth on existing trades but does NOT open new trades, because the
entry-blocking bottleneck is always a structural hard gate earlier in the pipeline (MSS
2-of-3, draw cascade ≠ 0, M5 FVG pattern). The user's goal of 3–4 trades/week requires
bypassing one of those structural gates for the session/daily-open pullback context, which
is a separate build (tested approaches: SOJ draw bypass → MaxDD -17%, reverted).

**Multi-TF breakout test history (all reverted):**
- v1/v2 (H1→M15 cascade): MaxDD -15.74%, R302M ❌
- v3 (D1→H4→H1→M15, M15 params): MaxDD -18.89%, R390M ❌
- v4 (D1→H4→H1→M15, per-TF calibrated): MaxDD -15.32%, R396M ❌
M15-only triple-confirmed breakout is optimal.

**Config:** `SOJ_SWEEP_ENABLED=1`, `SWEEP_SOJ_MIN_PIPS=3.0`, `SOJ_EXTEND_MIN_PIPS=8.0`,
`SOJ_RETEST_TOL_PIPS=5.0`, `SOJ_LOOKBACK_BARS=48`.

### P39 — Volume-as-confidence analysis (PIPELINE BUILT 2026-07-25, measurement-only, NOT run on real data yet)
**What:** Measures whether tick volume — a data dimension the algo never consults — adds
orthogonal edge as a per-trade **confidence** signal on sweeps (not a gate, not a size-up above
baseline; at most a size *reducer* on noise-driven sweeps). Two hypotheses, per the P39 handover:
- **H1 friction ratio**: ticks on the sweep/entry M5 bar ÷ mean ticks of the previous 20 M5 bars.
  Bucketed low <0.65× / normal 0.65–1.2× / high 1.2–1.8× / spike >1.8×.
- **H2 directional delta**: Lee-Ready bid-move classification (up=buy, down=sell, flat=neutral);
  does net delta on the sweep bar align with the trade direction?

**Data:** HistData **Tick** product (not the M1 Bar product — that strips volume to zeros). Real
tick volume = tick COUNT per M5 bin. Timestamps are ET (UTC-5), converted the same way as
`run_backtest_histdata.py`. Tubs's Drive folder "Tick data, fx eurusd and gbpusd 2022 and 2024"
holds EURUSD+GBPUSD tick zips for 2022 (IS) and 2024 (OOS); some months are 0-byte failed
downloads (e.g. EURUSD 202204/202209) and GBPUSD 202210 is a .txt placeholder — the pipeline
flags these in the coverage table rather than silently skipping.

**Pipeline:** `scripts/p39_volume_analysis.py` (stdlib-only — no pandas — so it runs on a bare
Python and is unit-testable). Two phases: `aggregate` (stream tick zips → compact per-month M5
tick/delta counts in `data/p39_agg/`, memory-safe line-by-line) then `analyse` (join to the
backtest trade dump, measure, write `data/p39_volume_report.md`). True R is computed from
`entry`/`stop`/`exit` in the trade dump (this branch's records carry them). Reports every table
split IS vs OOS, plus by entry_model (judas vs breakout — the two opposite volume priors), per
pair, and all three handover controls (control-1 non-signal bars, control-2 entry-type
robustness, control-3 hour-of-day confound). Verdict GREEN/YELLOW/RED per the handover rules.

**Status: built + validated on synthetic fixtures, NOT yet run on real data.** Verified
end-to-end: ET→UTC tick alignment (the handover's #1 failure mode), friction bucketing, true-R,
IS/OOS + model splits, pyramid-leg exclusion, delta alignment, and control-1 sampling
(sweep-friction distinguishable from control bars). Cannot run in the cloud session — the tick
set is 3–5 GB across dozens of Drive zips and can't transfer through the connector; the run
happens locally where the data lives.

**Run locally:**
```
python scripts/p39_volume_analysis.py aggregate <tick_zip_folder>   # slow, once
python run_backtest_histdata.py --years 2022 2024                   # produces the trade dump
python scripts/p39_volume_analysis.py analyse                       # writes the report
```
Then read `data/p39_volume_report.md` and act on its verdict. **Measurement only — nothing ships
to the engine from this branch.** Sweep-bar identification is a documented tick-density *proxy*
(the engine doesn't log the sweep bar); exact attribution needs a sweep-timestamp column in the
engine, the clean fix if P39 goes GREEN.

**⚠️ Repo-lineage note (2026-07-25):** the P39 handover assumes P1–P38 shipped
(`live/trade_score_log.py`, PF 3.34 / 842 trades / MaxDD -11.5%). This branch
(`claude/algorithm-ict-2022-alignment-9kkLi`, from which `p39-volume-analysis` was cut) is at
**P26** (810 trades, PF 4.47, MaxDD -12.95%); `main` has no CLAUDE.md P-history, and **no branch
in this remote contains P27–P38 or `trade_score_log`**. The P39 pipeline is written to consume
whichever trade log exists (`trades_dump.csv`, else `trade_score_log.csv`, else `trade_log.db`),
so it runs regardless — but the "current state" numbers in the handover describe a lineage not
present in this repo. Flagged to Tubs.

**P39 RESULT (RAN 2026-07-26, on real EURUSD+GBPUSD 2022/2024 ticks):** verdict **RED — no
shippable edge.** The friction-ratio H1 could not even be tested: the strategy's sweeps have
**zero low-friction bucket** (all sweeps fire on elevated volume — control-1: sweep bars median
1.55× vs random bars 0.97×), so there is no "low-volume noise" subgroup to shrink. Among the
populated buckets, WR clusters ~44–58% with no consistent ordering across IS/OOS. H2 directional
delta hinted at a counter-flow (absorption) effect — "against" flow WR 66.7% IS / 50.0% OOS vs
"aligned" 46.2% / 44.4% — same sign both splits, but small-n and secondary. **Nothing shipped.**
The measurement's real value: the strategy already selects for high-participation bars, so volume
adds no orthogonal filter. Full-4yr backtest reproduced in the Codespace (2022–2024 only, 2025
tick/M1 not fetched): 602 trades / WR 45.3% / PF 3.45 / **MaxDD -12.95% (exact match)** / R8.74M —
MaxDD-exact confirms the algo behaves as documented.

### AMD × tick-volume signature (RAN 2026-07-26, measurement-only)
**What:** joins the P39 tick aggregation to per-trade AMD phase timestamps (backtest now logs the
accumulation window + Judas sweep-bar UTC via `tf_index`, plus range width/duration/touches and
sweep depth). Profiles tick volume as a ratio to each trade's own pre-accumulation baseline across
accumulation / manipulation / distribution / PD-array(entry). Code: `scripts/amd_analysis.py`
(price-only setup quality), `scripts/amd_tickvol_analysis.py` (tick-volume by phase),
`run_amd.sh` / `run_amd_tickvol.sh`.

**Finding 1 — the fingerprint is REAL and matches ICT (275 trades EU+GU 2022/2024):**

| Phase | median | mean | ICT |
|---|---|---|---|
| Accumulation (coil) | 0.66× | 0.82× | quiet ✅ |
| Manipulation (Judas sweep) | 1.26× | 1.74× | spike ✅ |
| Distribution (entry→exit) | 1.22× | 1.81× | elevated ✅ |
| PD array (OB/FVG fill) | 1.28× | 1.90× | reaction ✅ |

Volume dries up in the coil (~⅔ normal), ~doubles on the stop-run, holds elevated in distribution,
and reacts hardest at PD-array mitigation. Holds on both pairs (GBPUSD spikes harder, 1.93× vs
1.63× sweep). Empirically validates the strategy is trading genuine AMD structure.

**Finding 2 — volume does NOT predict winners (NULL):** winners vs losers carry essentially the
same fingerprint. 2022 tiny edge to winners (+0.10× PD array); 2024 **flips** (losers higher, −0.20×
PD/dist) — IS/OOS disagree on sign every phase. Absorption at the sweep is **50% win / 50% lose**
(IS) and 48%/48% (OOS) — no discrimination. Same discipline as P39: **nothing shipped.**

**Caveats:** sweep bar = deepest-excursion M15 bar (structural, not volume-selected — better than
P39's density proxy, but still M15-resolution); EU+GU 2022/2024 only. **Next (option B, in
progress):** log the exact M5 sweep bar + MSS(M5/M15) timing + PD-array type/side + session +
PDH/PDL, all winners-vs-losers, to see precisely what losers do that winners don't.

### P40 — Conditional-volume position-size modulator (TESTED + REVERTED 2026-07-27)
**What:** Turn the AMD tick-volume winner/loser gap into a live sizing lever. From the descriptive
study, high-volume FVG entries were more often losers (size DOWN) and high-volume OB entries more
often winners (size UP). `ict/volume_modulator.get_volume_modifier(entry_type, friction_ratio)`
applies `VOL_MOD_FVG_DOWN=0.80` / `VOL_MOD_OB_UP=1.15` when the entry-bar friction ratio (ticks ÷
mean of prior 20 M5 bins) ≥ `VOL_MOD_HIGH_RATIO=1.2`; neutral (1.0×) when tick data is absent.
Wired into the `_maybe_open` sizing block, gated by `USE_CONDITIONAL_VOLUME`.

**Validation (EU+GU only, 2022 & 2024 as two separate tick-volume tests):** the modulator sized
~half of all trades each year (vmod 90/190 and 108/195 — broad, not a small sample).

| | 2022 | 2024 |
|---|---|---|
| PF | 5.26 → 5.35 (+0.09) | 3.32 → 3.11 (−0.21) ❌ |
| Equity ZAR | 30,016 → 29,473 (−543) ❌ | 26,778 → 24,388 (−2,390) ❌ |
| MaxDD | −11.55% → −11.89% ❌ | −11.60% → −11.95% ❌ |
| WR | 48.9% → 48.9% | 44.9% → 44.6% ❌ |

**Verdict RED — reverted.** Fails the ship gate (PF+equity up, MaxDD held) in BOTH years. 2024 is
worse on every metric; 2022's PF bump is illusory (equity down + MaxDD worse in the same year →
the modifier shrank winners more than it saved on losers). Same lesson as P39 and the P8/P10/P11
reverts: **a measurable winner/loser difference is not a tradeable edge** — the high-volume FVG
"losers" it shrinks are still net-positive to the compounding path. `USE_CONDITIONAL_VOLUME=0`
(default off). Code + config retained for reference; nothing ships to the engine.

**Two bugs found + fixed during the run (both would silently zero the modulator):** (1) `os` was
never imported at module level in `backtest.py` though `_load_tickvol()` uses it → `NameError` at
init; (2) `entry_type` was referenced in the P40 sizing block ~40 lines before its definition →
`UnboundLocalError` on the first trade. Both produced empty (`—`) modulator columns that looked
like "no effect." `run_p40_validation.sh` now stamps the run's git sha and embeds any crashed
arm's traceback into the pushed report so a crash can't masquerade as a null result again.

### IFVG (Inversion FVG) backtest — D1-only edge (MEASURED 2026-08-05)
**What:** `scripts/backtest_ifvg.py` (flag `RUN_IFVG_BACKTEST=1`, `run_ifvg.sh`) tests the theory
that a FVG violated by a **full-body close outside it** inverts into a S/D zone. Detect on
D1/H4/H1/M15, hunt the entry one TF lower (D1→H4, H4→H1, H1→M15, M15→M5): M15/H1/H4 on a >40%-wick
rejection candle, D1 at the zone edge. **Stop = market structure capped at 10 pips on EVERY entry**
(R off that stop, 2R target), spread+slippage on both fills. IS 2022 / OOS 2024, EU+GU+NZD.

**Result — blanket RED, D1 the lone survivor:**

| TF | IS PF | OOS PF | WR IS/OOS | n |
|---|---|---|---|---|
| M15 | 0.79 | 0.63 | 34/30% | ~2000 | 🔴 |
| H1 | 0.77 | 0.71 | 32/31% | ~590 | 🔴 |
| H4 | 1.03 | 0.81 | 38/33% | ~165 | 🔴 loses OOS |
| **D1** | **1.98** | **1.38** | 54/46% | ~50 | 🟢 both splits + |

Overall PF 0.81 IS / 0.66 OOS → nothing ships broadly. The **raw** (no-cost, zone-height-stop)
version looked tradeable on every TF (edge scaled up with TF: D1 PF 3.0/1.9 raw); adding the
**structural 10-pip stop + costs** killed M15/H1/H4, leaving only a small-sample D1 positive.

**FINAL — RED everywhere (re-run 2026-08-05, confirmation-close entry, full 4yr):** per user
review, the LTF stop-outs were premature entries — replaced the 40%-wick/edge triggers with a
unified **confirmation close** (candle wicks into the zone AND closes back OUT in the trade
direction), keeping the 10-pip structural stop + costs, run on **all 3 pairs × 2022-2025**:

| TF | IS PF | OOS PF | WR IS/OOS | n IS/OOS |
|---|---|---|---|---|
| M15 | 0.78 | 0.73 | 33/32% | 4022/4543 |
| H1 | 0.83 | 0.85 | 33/34% | 1243/1122 |
| H4 | 0.97 | 0.89 | 37/35% | 378/292 |
| D1 | 0.86 | 0.67 | 34/28% | 89/78 |

Overall 0.80 IS / 0.76 OOS — **negative on every timeframe.** The earlier D1 positive (PF 1.98/1.38)
was **n≈50 noise + the looser zone-stop**; at n≈89/78 with the corrected rules it collapsed to
0.86/0.67. The confirmation-close entry worked (cut the shallow-poke stop-outs, WR up to ~33-37%)
but the edge still isn't there: a **2R target off a 10-pip stop needs >33% WR**, IFVG lands right at
~33% (breakeven pre-cost), and spread/slippage sink it — `median R = -1.11` everywhere (most trades
stop out). Root cause: the inversion *rejects* but doesn't reliably *run* a fixed 2R after a
(correctly) later confirmation entry. **Verdict: IFVG-as-standalone with a structural stop + fixed
2R has no tradeable edge. Nothing ships.**

**HTF-liquidity target variant (tested 2026-08-05 — also RED, book closed):** targeting the nearest
prior-day/prior-week high-low (≥1R, no lookahead) instead of fixed 2R made it slightly WORSE — WR
fell to ~28-32% (far draws hit less often than a fixed 2R before the 10-pip stop is swept), overall
PF 0.81 IS / 0.75 OOS, negative every TF both splits; D1 dropped to 0.81/0.48 (a distant draw + a
10-pip stop is the worst combo). `median R=-1.11` everywhere. **Two target variants (2R + HTF), both
negative in both splits, all TFs → IFVG has no tradeable edge with a realistic structural stop +
costs. Closed.** The full-body-close inversion is a real market-STRUCTURE phenomenon but a ~30%-WR
standalone entry can't clear the >33% breakeven a 10-pip/2R needs. `scripts/backtest_ifvg.py`
retained (`--target 2r|htf`, flag `RUN_IFVG_BACKTEST=1`) for reference; nothing in the engine.

### P41 — PDH/PDL-sweep sizing lever (SHIPPED 2026-07-27)
**What (active lever):** When the AMD manipulation swept **prior-day liquidity** — the Judas sweep
ran within ~5 pips of PDH or PDL — size the position **1.25×**. Same mechanism, magnitude, and R3k
equity floor (`DRAW_SIZE_MIN_EQUITY`) as the shipped P18/P19 sizing bumps. Config:
`PDLIQ_SWEEP_MULT=1.25` (env-overridable; 1.0 = off). Counter: `pdliq_sweep_sized`.

**Where it came from — a PRICE byproduct of the (RED) tick-volume work, not a volume feature:** the
AMD × tick-volume study (`data/amd_tickvol_report.md`) profiled, as a side output, *what liquidity
each Judas sweep ran*. §9 was the one both-years-consistent setup-quality signal: sweeps that ran
PDH/PDL won **55% (2022) / 53% (2024)** vs the ~45% baseline. It is pure price structure
(`_amd_swept_pdliq` via `_market_profile`; no tick data), so unlike P39/P40 it applies to all pairs
and all years. NB this is the **entry/sweep** side — PDH/PDL were already used as **target** levels
and confluence sources (P15/P17/P18); using "did the *sweep* run PDH/PDL" as an entry-quality read
is the new part.

**Validation (`run_pdliq_validation.sh`, baseline 1.0× vs lever 1.25×):**

| run | trades | WR | PF | MaxDD | equity ZAR | sized |
|---|---|---|---|---|---|---|
| Full (2022–24)* base | 602 | 45.3% | 3.45 | -12.95% | 8,743,319 | — |
| Full lever | 602 | 45.3% | **3.49** | **-12.95%** | **11,702,904 (+34%)** | 91 |
| IS 2022-23 base | 389 | 45.8% | 3.09 | -12.95% | 313,759 | — |
| IS lever | 389 | 45.8% | 3.04 | -12.95% | **343,444 (+9.5%)** | 48 |
| OOS 2024 base | 210 | 44.3% | 3.47 | -15.41% | 32,293 | — |
| OOS lever | 209 | 44.0% | 3.50 | -15.41% | **34,690 (+7.4%)** | 31 |

Equity up in ALL THREE runs, PF flat (±0.05), **MaxDD identical to the decimal** everywhere, WR
unchanged — the clean-sizing-lever signature (same as P18/P19). Both splits stay strongly positive
and same-ballpark (PF 3.04 IS / 3.50 OOS). Ships ON.

**CONFIRMED on the true 810-trade 4yr path (2026-07-28):** after `scripts/fetch_histdata.py`
self-served the missing `UDXUSD_2025` + EUR/GBP 2025 data into the Codespace, the full run
reproduced the documented **810 trades** (OOS now the real 2024-25 = 418 trades, was 210):

| run | trades | WR | PF base→lever | MaxDD base→lever | equity ZAR base→lever | sized |
|---|---|---|---|---|---|---|
| Full 4yr | 810 | 45.9% | 4.47 → 4.46 | -12.95% → **-12.95%** | 429.3M → **675.6M (+57%)** | 122 |
| IS 2022-23 | 389 | 45.8% | 3.09 → 3.04 | -12.95% → -12.95% | 313.8k → 343.4k (+9.5%) | 48 |
| OOS 2024-25 | 418 | 45.9% | 4.47 → 4.46 | -15.41% → -15.41% | 1.59M → **2.01M (+26%)** | 62 |

Equity up in all three, PF flat (±0.05), **MaxDD held to the decimal everywhere** — the clean-
sizing-lever signature, now on the full documented path. P41 fully confirmed.

**Live-engine note (PORTED 2026-07-28):** `main.py` now carries P41 — `_amd_swept_pdliq` is
computed in `_maybe_open` from the AMD `rng`/`sweep_dir` vs the prior completed daily candle
(`bars1d_full[-1].High/.Low`, ±5 pips), and `PDLIQ_SWEEP_MULT` is applied in the sizing block
alongside draw-cascade/P9/P18/P19, gated by the same R3k `DRAW_SIZE_MIN_EQUITY` floor. Recorded as
`amd_swept_pdliq` on the trade record. The LEAN engine's sizing block is now complete (all four
1.25× levers + draw-cascade 2×/3×). `py_compile` clean; smoke-test on DEMO before funding.

### PWH/PWL reaction study — the P41 question one TF up (MEASURED 2026-07-28, INCONCLUSIVE)
**What:** does sweeping a WEEKLY pool (PWH/PWL) predict a better reversal, the way sweeping a
DAILY pool (PDH/PDL, P41) did? `scripts/pwliq_analysis.py` + `run_pwliq_analysis.sh` bucket all
810 trades by `amd_liq_run` (the pool the AMD sweep ran) and report WR/PF/mean-R split IS/OOS.

**Result — INCONCLUSIVE (structural, not a null):** only **8 of 810 trades** (2 IS / 6 OOS) had a
sweep that ran a weekly pool. Intraday Judas sweeps run the session range (tens of pips); PWH/PWL
sit a week's range away (100-300 pips), so an intraday sweep essentially never originates at a
weekly level. Sweep-reach on the full set: equal-H/L **397**, daily PDH/PDL **115** (why P41 works),
weekly PWH/PWL **8**, value-area 9. The 8 weekly trades lean positive (WR 50/50, +0.68/+1.27R) but
n=8 is noise — no lever. **Weekly levels matter here as TARGETS/draws (P17/P18), not sweep origins**
— price is drawn *to* the weekly pool, it doesn't *sweep* it intraday. Bonus: the run re-confirmed
P41 on the full set (daily-pool sweeps WR 50/45 vs no-pool baseline 45.3/45.8, both years).

### Draw-on-liquidity ladder study (MEASURED 2026-07-28, analytics-only)
**What:** how price reacts to each liquidity rung — previous session H/L, 3-day, weekly, 30-day,
60-day — as TARGETS and as DRAWS price delivers to. Instrumentation (logging only, 810/PF 4.47/
MaxDD -12.95% unchanged): `_prev_session_hl` (previous ET session block extreme), `_draw_ladder`
(pip-distance to nearest UNSWEPT pool ahead at each rung), MFE tracking in `_update_orders`.
Confirmed the "past 3 days H/L" is ALREADY the PDH/PDL target basis (`d_bars[-4:-1]`); added the
30/60-day rungs that weren't built. Code: `scripts/draw_ladder_analysis.py` + `run_draw_ladder.sh`.

**Finding A (targets):** fib extensions are the workhorse (217/218 trades). Weekly/ITH targets are
rare big-R lottery tickets — PWH/PWL 4/8 trades, PF 26.78/7.55; huge payoff when hit, low hit-rate.
Hit-rates low everywhere (21-41%) — most trades exit via trail/BE/scale, not the nominal target.

**Finding B (ladder) — the key result + its limit:** within-trade delivery: previous session
78%/87% (at 6-7 pips), 3-day 0%/0% (42-62 pips), weekly 7%/8% (105-167 pips), 30-day/60-day 0%.
The 0%s are an EXIT-CAP artifact, not "price never goes there": the strategy exits at the nearest
fib (~25 pips), and MFE is only tracked while the trade is open, so it can't reach a 42-pip 3-day
pool. This CONFIRMS the strategy delivers to the nearest draw and exits — the far pools are the
NEXT cycle's draw (why HTF_TARGET_PREF forcing far targets = -22% MaxDD). It does NOT test whether
price CONTINUES to the far pools after our exit — that cascade plays out across trades/days and
needs a PURE PRICE-PATH study (raw M1, independent of entries), the clean next test.

### Minimum-target floor 20 → 30 pips (SHIPPED 2026-07-28, user preference)
**What:** `MIN_PIPS_TARGET` raised 20 → 30 (env-overridable). Higher floor forces further, higher-RR
targets. Validated 20 vs 25 vs 30 on full + IS/OOS (`run_mintarget_validation.sh`):

| floor | full PF | full MaxDD | full equity | IS PF/eq | OOS PF/MaxDD/eq |
|---|---|---|---|---|---|
| 20 | 4.46 | -12.95% | R675.6M | 3.04 / R343k | 4.46 / -15.41% / R2.01M |
| 30 | **4.95** | **-12.76%** | R567.6M | 2.88 / R273k | **4.95 / -12.55% / R2.24M** |

**Strict gate = RED** (full-4yr equity down -16%, IS weaker) — the compounding-path effect: the
smaller 20-pip winners hit more often and compound forward, so raw geometric growth is higher at 20
even as PF rises at 30. **Shipped anyway at the user's explicit preference (2026-07-28):** 30 buys
higher PF (4.95), better MaxDD everywhere (notably OOS -12.55% vs -15.41%), and higher OOS equity —
the equity "loss" is only on the idealized R500→4yr compounding fantasy, not the live R1k path. The
trade-off is a genuine risk/quality-vs-raw-growth preference, not a defect. Weaker IS (small-account)
phase is the known cost. `MIN_PIPS_TARGET=20` env-restores the old behavior.

**Equity-scaled floor (BUILT 2026-07-28, default OFF, pending validation):** the theoretically-best
hybrid — 20-pip floor below R3k (`DRAW_SIZE_MIN_EQUITY`; more frequent hits = small-account
compounding fuel), 30-pip floor above it (higher PF + lower DD). `_min_pips_target()` in both
backtest.py and main.py; wired into `_find_target` (fib min-distance + RR selection) and both the
entry and pyramid gates. Config: `MIN_TARGET_SCALED=0` (off → byte-identical to flat
`MIN_PIPS_TARGET`), `MIN_PIPS_TARGET_SMALL=20`, `MIN_PIPS_TARGET_LARGE=30`. Validate with
`run_scaledtarget_validation.sh` (flat-20 vs flat-30 vs scaled, full+IS/OOS) — ship only if it beats
flat-30 on full-4yr equity with MaxDD held; the IS (small-account) split is the one to watch since
that's the live R1k starting phase.

**Result — 🔴 RED, kept OFF (validated 2026-08-04):** scaled full-4yr R563.6M vs flat-30 R567.6M
(slightly worse), OOS R1.83M / MaxDD -16.12% vs flat-30 R2.24M / -12.55% (worse), and it did NOT
recover flat-20's small-account IS edge (scaled IS R271k ≈ flat-30 R273k, not flat-20's R343k). The
hybrid fails because the account crosses R3k too fast for the 20-pip regime to matter — scaled ≈
flat-30 with OOS-path noise making it marginally worse. `MIN_TARGET_SCALED=0` stays.

**Pyramiding × 30-pip floor (measured same run):** the 30-pip floor blocks ~2× more pyramid
ATTEMPTS (full 4yr: 1124 blocked vs flat-20's 514) but actual adds were UNCHANGED (18 vs 17). The
hypothesis that MIN_PIPS_TARGET=30 starves pyramiding was WRONG — successful adds sit on long-target
moves that clear the floor easily. No separate PYRAMID_MIN_TARGET needed; measure-first avoided an
unnecessary lever. (~17-19 pyramids/4yr is just how rare these high-conviction adds are by design.)

### Pure-price draw cascade study (MEASURED 2026-07-28, validates design)
**What:** the clean test of the ICT draw hierarchy on RAW M1 price, independent of the strategy's
entries/exits (fixes the exit-cap limitation of the draw-ladder study). `scripts/price_cascade.py`
+ `run_price_cascade.sh`: detect every prior-day-liquidity sweep, follow price forward 2 trading
days, record which pools it reaches (3d≤30d≤60d ascending + weekly). 3,637 sweep events (1844 IS /
1793 OOS), vectorized ffill-reindex level alignment (no lookahead), O(n).

**Result — cascade CONFIRMED, rock-solid IS/OOS + per-pair:**

| next pool | reach IS | reach OOS |
|---|---|---|
| 3-day | 58% | 61% |
| 30-day | 21% | 20% |
| 60-day | 15% | 13% |
| weekly | 25% | 27% |

All 3 pairs match (~60/20/14). Conditional: daily→3d 60%, 3d→30d 49%, 30d→60d 70% (deep moves
cascade, but are rare). **Interpretation — validates the design, not a new lever:** the 3-day pool
is the dependable next draw and the strategy ALREADY targets it (PDH/PDL = last 3 daily candles).
The 30/60-day pools are reached only ~20%/13% in 2 days — extension-only, which is the empirical
proof of why `HTF_TARGET_PREF` (forcing far targets) = -22% MaxDD: ~80% of the time price doesn't
get there. Far-pool momentum (30d→60d 70%) is real but sits in rare deep moves an intraday
exit-at-nearest strategy isn't positioned to hold (TRAIL_AT_TP / TP-runner already reverted). No
lever — the algo is already built around the reliable rung.

### Draw-to-liquidity continuation entry (TESTED + REVERTED 2026-07-27)
**What:** the "trade TOWARD the unhit pool" idea — open a CONTINUATION toward an unswept PDH/PDL
(price is drawn to the resting pool) and exit AT it, instead of only fading the sweep. Built as a
targeted gate exemption: a `draw_score==0` trade (normally killed by the inverted-draw 0/3 reversal
gate) is let through ONLY when `_unswept_pdliq_target` finds an unswept PDH/PDL in the trade
direction within `[MIN_PIPS_TARGET, DRAW_CONT_MAX_PIPS]` (a NEAR pool = this cycle's draw, never a
far one — the `HTF_TARGET_PREF` revert already showed far pools = -22% MaxDD). MSS 2-of-3 kept;
earns breakout-style conviction; tagged `entry_model="draw_cont"`.

**Result — REVERTED (4th continuation-bypass to fail):**

| metric | baseline | draw-cont ON |
|---|---|---|
| Full 4yr MaxDD | -12.95% | **-16.73%** (breaches -15% breaker) ❌ |
| Full 4yr PF | 3.49 | 3.30 ❌ |
| Full 4yr WR | 45.3% | 44.6% ❌ |
| Full 4yr equity | 11.70M | 12.27M (illusory — bought with -16.73% DD) |
| IS MaxDD / PF | -12.95% / 3.04 | -16.73% / 2.90 ❌ |
| OOS MaxDD / equity | -15.41% / 34,690 | -11.86% / **33,958 (down)** ❌ |

72 continuation entries added; they win LESS often (WR + PF down in all three splits) and cluster
their losses (full+IS MaxDD blows past the -15% breaker). IS/OOS also disagree on MaxDD sign
(IS -3.78pp, OOS +3.55pp) → fails the not-curve-fit test independently. **Root cause (same as
TRAIL_AT_TP / TP-runner from the exit side):** the pool is where the AMD cycle ENDS — riding
continuation INTO it means buying exactly where smart money sells into the resting liquidity.
PDH/PDL are correct as TARGETS/exits (already used, P15/P17/P18/P41), wrong as continuation ENTRIES.
`DRAW_CONT_ENABLED=0` (default off; byte-identical to shipped when off). Code + `_unswept_pdliq_target`
+ `run_drawcont_validation.sh` retained for reference. Fourth confirmation that the strategy's
reversal DNA beats every continuation-bypass (P11 NY-exempt, SOJ-draw bypass, now this).

### P42 — Bonds/yields dollar-bias (BUILT 2026-08-12, measurement-first, default OFF, NOT run on real data yet)
**What:** brings the RATES market — the one genuinely orthogonal dimension the algo never consults —
into the dollar read. US Treasury yields lead the dollar (higher yields → capital inflow → USD bid),
so yields (DGS2/5/10) are POSITIVELY correlated with the dollar. Every pair is X/USD (inverse to the
dollar), so **pair vs yields is INVERSELY correlated** — the exact SMT relationship the algo already
runs intraday between EURUSD/GBPUSD and index/DXY, pointed at rates instead of another dollar proxy.
The 2Y is the Fed-policy anchor, the 10Y is growth/inflation, and their divergence from the dollar is
the reversal tell. **Sign gotcha (pinned in code):** bond PRICE is inverse to YIELD — we fetch yields
(positive to the dollar); bond futures would be negative. The SMT uses yields as the INVERSE reference.

**Measurement pipeline (`scripts/bonds_analysis.py` + `run_bonds.py`, measurement-only):**
- `scripts/fetch_fred.py` — stdlib-only FRED daily-yield fetcher (DGS2/DGS5/DGS10) → `data/bonds_src/`.
  No API key; handles "." holiday markers + both header variants. `--selftest` parse-only.
- `scripts/bonds_analysis.py` — three measurements, split IS 2022-23 / OOS 2024-25, per pair × tenor:
  - **Foundation** — yield↔dollar correlation (daily −pair return vs daily yield change). Must be
    POSITIVE in both splits or the thesis is void (reported first; gates the verdict).
  - **Test A (headline)** — SMT divergence reversal rate: pair sweeps an extreme (a dollar move) that
    yields FAIL to confirm → measure whether the pair reverses over the horizon vs the unconditional
    baseline (`lift` in pp). Reuses `ict.smt.smt_divergence(inverse=True)`.
  - **Test B** — structure-agreement continuation: yield intermediate structure (Ep-12 classifier)
    vs the pair's dollar read → agree-days vs disagree-days continuation reliability.
  - Writes `data/bonds_report.md` with a **GREEN/YELLOW/RED** verdict (GREEN needs a >3pp reversal
    lift in BOTH splits on a majority of cells, on top of a positive foundation correlation).
- **Status: built + validated on synthetic fixtures, NOT yet run on real data.** `--selftest` passes
  (pearson, reversal walk, lift, verdict gating, SMT inverse wiring); full pandas pipeline exercised
  end-to-end on a synthetic dollar↔yield fixture (foundation corr +0.89 as constructed; random Test A
  correctly lands mixed → YELLOW). FRED is proxy-blocked in the cloud session — the run happens in the
  Codespace via `python run_bonds.py`.

**Engine hook (SHIPPED default-OFF, byte-identical when off):** `--emit-bias` writes
`data/bond_bias.json` (per-date DGS10 intermediate-structure read: +1 dollar-bullish / −1 bearish / 0
flat). `backtest.py._load_bond_bias` lazy-loads + caches it; in `_maybe_open` a trade whose dollar
direction (short an X/USD pair = dollar-up +1) AGREES with the yield structure on its date sets
`_bond_confirm`, and the sizing block scales it `BONDS_SIZE_MULT×` (same 1.25× magnitude + R3k
`DRAW_SIZE_MIN_EQUITY` floor as P18/P19/P41). Config: `BONDS_BIAS_ENABLED=0`, `BONDS_SIZE_MULT=1.0`
(both env-overridable) → the file is never read and the multiplier is a no-op, so the default run is
byte-identical. `bond_confirm` recorded on every trade. Counter: `bond_bias_sized`. **NOT ported to
main.py** (the LEAN engine) — deliberately, until it ships; the live-engine port follows a GREEN
validation, as P41 did.

**Ship gate:** `python run_bonds.py` → read the verdict. Only a GREEN warrants
`python run_bonds_validation.py` (baseline vs 1.25× on full 4yr + IS/OOS; ships only if full-4yr equity
up + MaxDD held and both splits stay positive). YELLOW/RED → nothing ships; the study stands as the
record of why — same measure-first discipline as P39/P40.

### P43 — Market Maker IFVG continuation to opposing liquidity (BUILT 2026-08-13, backtester, default OFF, NOT validated yet)
**What (user's model, captured from 12 Aug EU/GU charts + Q&A):** the DISTRIBUTION leg. After the
Judas sweep + reversal (which the base strategy already trades), price delivers to the OPPOSING
liquidity pool, retracing into **inversion FVGs (IFVGs)** along the way — each an M15→M5→M1 re-entry /
pyramid add — **until the opposing pool is reached**. The base strategy fades the sweep ONCE and exits
at the nearest fib (~30 pips); it does not re-enter down the distribution. The reversal is confirmed by
**H1 EURUSD↔GBPUSD SMT** (one pair sweeps a higher high, the correlated pair fails to confirm →
bearish SMT — exactly the 12 Aug setup: GU took 1.35292, EU failed its 1.15792 high, both distributed
to sell-side).

**The four gaps found (why the algo "doesn't take these entries at all"):** the Market Maker model was
~60% built but **live-only and inert**: (1) `_mm_scan`/`_mm_auto_entry` in `live/run_live.py` require the
trader to arm it by hand via Telegram `/mm PAIR sell auto` — never autonomous; (2) it watches D1/H4/H1
IFVGs only, not the intraday M30→M1 cascade the setup lives on; (3) it's **absent from the backtester**,
so never validated (the RED `scripts/backtest_ifvg.py` was standalone IFVG w/ fixed 2R + 10-pip stop — a
different construction); (4) the H1 EU/GU SMT that STARTS the model isn't in the FX entry path (`smt.py`
is wired for the index book only).

**Implementation (`_mm_continuation` in backtest.py + config `MM_*`, default OFF):**
- Fires only on an already-open position (the reversal defines model direction + opposing pool).
- `_mm_ifvg_zone`: **cascades the FVG ladder HIGHEST→lowest** (`MM_IFVG_TFS` = D1, H4, H1, M30, M20,
  M15, M10, M5, M1) and takes the FIRST TF with a valid inverted+retraced-into IFVG in the trade
  direction. **The full-body-close inversion is judged on that TF AND the next-lower rung** (the
  trader's cross-TF rule) via `ict.ifvg.latest_inversion` — a box defined on M30 can be inverted by a
  full-body close seen on M20. M30/M20/M10 aren't in the default resample set; they're built (from M5)
  ONLY when MM is enabled, so the default backtester is byte-identical.
- `_mm_structure_confirm`: fresh, still-intact retracement swing (high/low) in the trade direction,
  hunted on the TF(s) **PROPORTIONAL to the IFVG timeframe** (`MM_SWING_TF_MAP`): a W1/D1 gap's swing
  forms on **H4/H1**, an H1 gap's on M30/M15, an M15 gap's on M5/M1. Reading an M1 swing for an HTF gap
  is noise and ruins the model. (W1 is in the FVG hunt too, since HTF gaps are the biggest draws.)
- `_mm_entry_pattern`: the entry TRIGGER + stop, on **M5 first, dropping to M1** (`MM_ENTRY_TFS`) — the
  small TF is entry-precision/risk ONLY. Trigger is a normal **FVG / OB / breaker** (the base
  strategy's PD arrays); where a **normal FVG OVERLAPS the IFVG zone, that normal FVG is the entry**
  (IFVG = zone context, overlapping normal FVG = precise trigger), OB/breaker the fallback.
- `_htf_pair_smt`: EU/GU SMT divergence **cascaded D1→H4→H1→M30→M15→M5→M1** (`MM_SMT_TFS`), fires on
  any rung — tag on every trade (`htf_smt`); hard gate only when `MM_HTF_SMT_REQUIRED=1`.
- `_opposing_liquidity`: furthest unswept H4/D/W ITH/ITL pool — used as the target ONLY when
  `MM_TARGET_OPPOSING=1` (kept a separate flag: the far-target change is the piece that repeatedly
  failed — HTF_TARGET_PREF −22%, TRAIL_AT_TP −49%, TP_RUNNER −75% — so it's opt-in ON TOP of the adds).
- Adds a leg via the same lot/stop machinery as `_maybe_pyramid` (M1 structural stop capped at
  FIXED_STOP_PIPS), tagged `mm_ifvg_<tf>`. Columns: `htf_smt`, `mm_adds`. Counters: `mm_added`,
  `mm_target_escalated`, `mm_blocked_*`.
- **Why it's distinct from the reverted far-target holds:** those held ONE position THROUGH the
  consolidation (where the strategy has no edge). This BANKS and re-enters on a fresh IFVG + M1 shift,
  so it's flat during the chop — the exact failure mode the reverts died on.

**Config:** `MM_CONTINUATION_ENABLED=0`, `MM_TARGET_OPPOSING=0`, `MM_HTF_SMT_REQUIRED=0`,
`MM_IFVG_TFS=(W,D,H4,H1,M30,M20,M15,M10,M5,M1)`, `MM_SWING_TF_MAP` (IFVG-TF→swing-TF), `MM_ENTRY_TFS=("5T","1T")`,
`MM_MIN_FAVOUR_PIPS=3`. Default OFF → the loop hook
returns immediately and `htf_smt` is never computed, so the default run is byte-identical.

**Frequency diagnosis + STANDALONE entry (2026-08-13):** the continuation above is a pyramid ADD —
`_mm_continuation` returns early when `self.active.get(pair) is None`, so it ONLY fires while a base
position is open. That caps it at the base strategy's ~4-trades/week frequency (why the faithful-entry
run produced just **14 adds over 4yr**, and why leg-level economics — meanR +1.05, PF 3.65 after the
precision fix — couldn't move the R567M compounding path: too few, equity sign-flipped IS −1% / OOS
+7.5% = noise, MaxDD held at baseline −12.76%). The daily Judas sweep → distribution happens every day
regardless of whether the base strategy trades, so the model must open its OWN trades. `_mm_standalone`
(config `MM_STANDALONE_ENABLED=0`, default OFF) does this using the **EXTERNAL/INTERNAL range-liquidity
model** (`ict.dealing_range`): the dealing range's two swept extremes are EXTERNAL liquidity (ERL).
`_mm_day_model` locks the day's direction when price takes out ONE external side (sweeps the DR high or
low, per `MM_SWEEP_MIN_PIPS`) and closes back inside — the Judas — reversing to deliver toward INTERNAL
liquidity. **The highs/lows are the DRAW, not the entry** (user correction): the external extreme is the
sweep trigger, the entry is a PD array in the correct **premium/discount half** (`is_valid_entry_zone` —
sell in premium after sweeping the high, buy in discount), and the **DRAW/target is INTERNAL** (nearest
qualifying draw via `_find_target`, clamped to the range **equilibrium** so it never overshoots the
opposite external — the far-external target `MM_STANDALONE_TARGET_OPPOSING` is kept only for A/B and is
the repeatedly-failed config). Opens via `_mm_open_position` (same IFVG cascade / proportional swing /
M5-FVG entry / SMT as the add path). Same direction as the base Judas reversal, just not gated by
MSS-2of3 / consolidation / draw-cascade. **HIGH RISK — standalone gate-bypass entries have failed
before (SOJ bypass −17%); default OFF, validate with `python run_mm_validation.py --standalone [--smt]`
before shipping.** Fib-alignment finding worth harvesting independently: MM adds targeting LIQUIDITY
draws beat fib-target adds (WR 60% vs 44%, PF 6.24 vs 2.71) — the distribution wants the liquidity pool,
not the nearer fib. `scripts/mm_analysis.py` reports avg stops (win/loss), good cascades (H4 the only
robust one), sessions, pairs, fib alignment; auto-pushes its report.

**STANDALONE RESULT (RAN 2026-08-13) — real money edge, unfilterable DD, NOT shipped autonomous.**
The standalone daily-sweep entry SOLVED the frequency (1091–1158 opens/4yr ≈ 5.5/week vs the add path's
14) and is genuinely profitable: full-4yr money-PF 2.98, equity +105–354% (R567M→R1.16B at de-corr+0.6×
throttle, R2.86B at full size), consistent IS/OOS. The base gates WERE strangling a real daily edge.
**But its drawdown is intrinsic and cannot be brought under the −15% breaker by any autonomous lever:**
- MaxDD −23.4% full size → −21.2% (de-corr + 0.6× throttle). **Full-4yr MaxDD = IS MaxDD exactly** — the
  worst DD is in the 2022-23 small-account phase, AT THE MIN LOT, so the size throttle floors out there
  (can't size below 0.01 on a real broker). Circuit breakers (added — were bypassed) moved it only 0.5pp.
- De-correlation (`MM_STANDALONE_ONE_PER_DIR`, default ON) lifted PF 2.47→2.98 by blocking concurrent
  same-direction dollar risk (EU/GU/NZD are one dollar bet) — a clean improvement, KEPT ON.
- The winner profiler (`mm_analysis.py`, standalone dump) is decisive: **"Good timeframe cascades (PF>1
  BOTH splits): None."** WR 21% is UNIFORM across every tag (cascade TF, pattern, pair, half) — no robust
  subset to filter to. The edge is **pip-positive (+1.19/leg) but R-negative (−0.45R, R-PF 0.46)**: 845
  losers at tight −4-pip stops, 230 winners at wide 15-pip stops, fat tail to +114 pips. It makes money
  the risk-inefficient way (rare lottery winners), and the winners are UNPREDICTABLE in advance.
**Verdict:** `MM_STANDALONE_ENABLED=0` (default). A real, validated, money-making setup whose autonomous
FILTERING fails — the fat-tail winners need a human to pick them, which is exactly the live `/mm` watcher's
job (discretionary). Not a null like P39/P40 — the setups are profitable; the autonomous risk profile is
what doesn't fit a compounding-from-R500 account. Full build retained behind the default-off flags.

**Status: built + helper-unit-tested (IFVG zone containment, M1 structure confirm, H1 EU/GU SMT
direction mapping, sweep-direction detection, dealing-range external-sweep + range-clamp, de-correlation
gate all verified on fixtures); continuation arms RED (real but neutral); standalone arm RED (real money
edge, unfilterable DD — discretionary, not autonomous).** Validate with
`python run_mm_validation.py` (3 arms — baseline / adds-only / adds+opposing-target — × full 4yr + IS/OOS;
`--smt` to also require H1 SMT). Ships only if an arm lifts full-4yr equity with MaxDD held and both
splits stay positive. **NOT wired into `live/run_live.py`'s auto-loop** — the live port follows a GREEN
validation (as P41 did); the manual `/mm ... auto` path is untouched.

### Semi-auto MM decision (2026-08-30)
**User decision:** trade the MM model semi-automatically, NOT fully autonomous. Autonomous standalone
had genuine money edge (PF 2.98, R1.16B at 0.6× throttle) but unfilterable -21-23% MaxDD (breaches
-15% breaker at the min lot). The winners are unpredictable in advance — but the USER can pick them
discretionally. Setup:

- **Dollar UP → SELL GBPUSD only** (GBP is weaker than EUR in the user's intermarket read)
- **Dollar DOWN → BUY EURUSD only** (EUR is stronger than GBP)

**Pair constraint:** MM buy model = EURUSD only, MM sell model = GBPUSD only. No cross-pairing.

**Entry detectors (semi-auto alerts):**
1. IFVG zone — price retraced into an inverted FVG (cascade H4→H1→M30→M15→M5)
2. MSS — market structure shift on M5/M15 (opposing swing swept = structure shifted)
3. SMT — EURUSD↔GBPUSD divergence on H1/H4 (one pair sweeps, the other fails to confirm)
4. Full body close above/below IFVG — the inversion confirmation

Signal strength: 3+ confirmations = STRONG, 2 = MODERATE, 1 = WATCH

**Scripts:**
- `scripts/mm_scanner.py` — real-time scanner (Yahoo data), outputs alerts to `data/mm_scan_alerts.md`
  and auto-pushes. Run on the Windows VM: `python scripts/mm_scanner.py`
- `scripts/mm_directional_study.py` — backtest study of SELL GU + BUY EU through MM standalone on
  4-year histdata. Run locally: `python scripts/mm_directional_study.py --years 2022 2023 2024 2025`

**News events CSV updated:** `data/news_events.csv` extended through December 2026 (was H1 only).

### P44 — Golden rule sizing lever (SHIPPED 2026-09-03)
**What:** SELL GBPUSD for shorts, BUY EURUSD for longs. GBP is structurally weaker (distributes
harder on downside), EUR is structurally stronger (distributes harder on upside). When a trade
follows the golden rule, scale 1.25×. Same equity floor as draw cascade (`DRAW_SIZE_MIN_EQUITY`).

**IS/OOS validation (realistic income mode):**

| Metric | IS 2022-23 | OOS 2024-25 |
|---|---|---|
| Golden WR | 47.5% | 50.0% |
| Golden PF | 4.07 | 4.39 |
| Against WR | 39.7% | 42.2% |
| Against PF | 2.84 | 4.06 |

Positive both splits, same ballpark — textbook not-curve-fit. OOS beats IS.
Config: `GOLDEN_RULE_MULT=1.25`. Counter: `golden_rule_sized`.

**PD array setup type (analytics, confirmed both splits):**
- OB GBPUSD: IS WR 60.0% / PF 15.42, OOS WR 64.3% / PF 10.71 — standout combo
- OB overall: IS PF 3.72, OOS PF 5.18 (outperforms FVG in both splits)
- FVG: workhorse volume (484 trades), IS PF 3.31, OOS PF 3.54

**SMT pair preference:** FAILED IS/OOS — "opposing" flips from weakest IS to strongest OOS. Not actionable.

### P45 — Session-range consolidation fallback (BUILT 2026-09-03, default ON, pending IS/OOS validation)
**What:** `detect_amd_setup` requires an M15 consolidation range with both extremes touched ≥2×
(8-96 bars, ≤35 pips). This misses ~50% of valid setups (`consolidation_found` fires only ~965
out of ~1926 MSS-confirmed checks). The root cause: the algo builds ranges from live M15 bars
only — it doesn't look at the PREVIOUS session's range as the accumulation zone.

**ICT model:** each session's accumulation IS the previous session's range. Asian session creates
the range → London sweeps one side (Judas) → distributes. London creates a range → NY sweeps →
distributes. The session H/L is the consolidation zone that the next session's manipulation targets.

**Implementation (`_session_range_amd` + `_prev_session_range` in backtest.py):**
- Fires ONLY when `detect_amd_setup` returns None (fallback, not a replacement)
- **London entries**: use overnight/Asian range (17:00 ET prev day → 03:00 ET) as the zone
- **NY entries**: use London range (03:00 → 07:00 ET) as the zone
- **PDH/PDL fallback**: if session range doesn't show a sweep, check prior-day H/L as zone
- Sweep detection: any M15 bar after the range ended swept beyond one extreme AND price closed
  back inside = Judas (same logic as `detect_amd_setup`, applied to the session range)
- Returns `(Range, sweep_dir)` — fully compatible with the downstream AMD analytics, conviction
  scoring, P41 PDH/PDL sweep check, and Judas marking
- Session range cached per (pair, session, date) — computed once per session
- `SESSION_RANGE_MAX_WIDTH_PIPS=80` filters out extreme days (session range > 80 pips = trending,
  not accumulating)

**Analytics:** `amd_source` column on every trade: `"m15_range"` (existing), `"session_range"`
(new fallback), `""` (no AMD). Gate counter: `session_range_found`. Reporting: "AMD consolidation
source" table by source showing WR/PF breakdown.

**Config:** `SESSION_RANGE_ENABLED=1` (default ON, env-overridable), `SESSION_RANGE_MAX_WIDTH_PIPS=80`.

**IS/OOS RESULT (RAN 2026-09-06) — 🟡 KEPT ON, but weaker than baseline in BOTH splits:**

| Source | IS trades / WR / PF | OOS trades / WR / PF |
|---|---|---|
| m15_range | 315 / 43.2% / **3.54** | 353 / 44.8% / **4.48** |
| session_range | 29 / 41.4% / **2.08** | 25 / 48.0% / **2.34** |
| (no AMD) | 11 / 45.5% / 2.91 | 7 / 14.3% / 0.62 |

The fallback underperforms the M15-range baseline by ~40-45% on PF in both splits — the full-4yr
aggregate (session_range PF 3.92 vs m15 4.08) masked this, because OOS was carrying it. **Kept ON
anyway:** PF stays > 1 in both splits, so per the P8/P10/P11 path-dependency lesson, gating a
weak-but-positive bucket costs compounding without saving drawdown. Not expanded either.

**Actionable hint — the width cap is too loose.** OOS session ranges were far tighter than IS
(median 28.6 / p90 52.7 pips vs IS 57.3 / 95.8) and performed better (48.0% vs 41.4% WR). Both
run far above the M15 consolidation cap of 35 pips. `SESSION_RANGE_MAX_WIDTH_PIPS=80` looks too
permissive; a tightening toward ~50 is a single-parameter test, not a curve-fit. Untested.

### P46 — Golden Rule MM Channel (BUILT 2026-09-04, default OFF, pending IS/OOS validation)
**What:** A second entry channel that fires MORE trades by bypassing the two biggest
bottlenecks — the EURGBP cascade (95% rejection) and MSS 2-of-3 (65% rejection) — for
golden rule pairs only. EURUSD long when DXY↓, GBPUSD short when DXY↑. Uses the base
strategy's proven consolidation+sweep AMD cycle, not the dealing range + IFVG cascade
(which hit -21-23% MaxDD in the standalone MM).

**How it differs from the base strategy:**
- **Bypasses:** EURGBP/AUDNZD cascade, MSS 2-of-3, im_score threshold, scenario classification
- **Keeps:** DXY direction (hard gate), consolidation+sweep (AMD structure), draw cascade 0/3,
  FVG/OB entry, target selection with confluence scoring, all circuit breakers, kill zones,
  news filter, daily caps

**Why it should work where MM standalone failed:**
1. Consolidation+sweep requirement (proven AMD structure) vs dealing range + IFVG (WR 21%)
2. DXY gate (directional conviction) vs no gate
3. Golden rule constraint (P44: WR 50%, PF 4.40) vs all pairs
4. Draw cascade 0/3 (HTF draw alignment) vs no draw gate
5. Standard FVG/OB entry + targets vs IFVG retrace

**Implementation (`_mm_golden_entry` in backtest.py):**
- Called from `run()` after `_maybe_open` fails, before `_mm_standalone`
- Only EURUSD (+1) and GBPUSD (-1), only in the golden rule direction
- Daily cap `MM_GOLDEN_MAX_PER_DAY` (default 1) per pair, separate from base slots
- De-correlation: one same-direction golden rule trade at a time
- Tagged `entry_model="mm_golden"`, `golden_rule="golden"`, `im_scenario="golden"`
- Sizing: golden rule 1.25× + draw cascade 2×/3× + target score 1.25× (same levers)

**Config:** `MM_GOLDEN_ENABLED=0` (default OFF, env-overridable), `MM_GOLDEN_MAX_PER_DAY=1`.

**IS/OOS validation (2026-09-04, FIRST RUN — RED, tightening applied):**
IS 2022-23: 587 trades (275 mm_golden), WR 41.7%, PF 3.42, **MaxDD -21.96%** (breaches -15%).
OOS 2024-25: GREEN — MaxDD -7.79%, PF 4.17, +186 trades. The model has genuine edge; the IS
failure is correlated dollar exposure: the de-correlation gate only checked other mm_golden
trades, NOT base strategy positions. EU base long + GU golden short = double dollar exposure.

**Tightening (2026-09-05):** two fixes applied together:
1. **Cross-model de-correlation** (`MM_GOLDEN_DECORR_ALL=1`, default ON): blocks mm_golden when
   ANY active position (base or golden) has the same dollar direction (`-direction` for all
   X/USD pairs). Previously only checked `entry_model == "mm_golden"`.
2. **Draw score minimum ≥ 2** (`MM_GOLDEN_MIN_DRAW=2`, default 2): requires at least 2 of 3
   HTF timeframes (W/D/H4) to agree with the trade. Previously only blocked draw_score == 0.

**Status:** tightened, compiles clean, default OFF. Needs IS/OOS re-validation with tightened
gates: `MM_GOLDEN_ENABLED=1 python run_backtest_histdata.py --years 2022 2023` and
`--years 2024 2025`. Ships only if both splits stay positive PF and MaxDD holds ≤ -15%.

### P47 — Narrative context scoring (BUILT 2026-09-05, analytics-only conviction contributor)
**What:** contextual "story" layer for WHY a move should happen. Five factors, each contributing
0 or 1 to conviction (total 0-5). Analytics-only on first deployment — proves the signal in
IS/OOS analytics tables before any gate or sizing lever. Same measurement-first discipline as
P9/P15/P16/P19.

**Module:** `ict/narrative.py` — `NarrativeContext` class, pure-logic, no backtest state.

**Factors:**
1. **ICT Weekly Profile** (`narrative_weekly_profile`): replaces the old DOW tendency (Tue/Wed
   always). Context-dependent day roles using `weekly_amd_dir` from `detect_weekly_amd`, covering
   three ICT weekly archetypes (Classic Expansion, Consolidation Reversal, Midweek Reversal).
   - **Tuesday**: +1 always (the key manipulation day — all profiles agree)
   - **Monday/Wednesday**: +1 when no weekly AMD yet (manipulation/range-building window —
     Monday IS tradeable per user directive), +1 when weekly AMD confirms direction, 0 when
     AMD opposes
   - **Thursday**: +1 when weekly AMD confirms direction (distribution / Consolidation Reversal),
     0 when no AMD (no profile confirmation)
   - **Friday**: +1 when weekly AMD confirms direction (late-profile expansion — Consolidation
     Reversal 5/5 + Midweek Reversal 4.5/5), 0 when no AMD or opposing (Classic Expansion TGIF)
   Config: `NARRATIVE_WEEKLY_PROFILE_ENABLED=1`. Old `NARRATIVE_DOW_DAYS` removed.
2. **NFP week consolidation** (`narrative_nfp`): Mon/Tue of NFP week — tight accumulation range
   = high-quality Judas sweep. +1 on Mon/Tue of NFP week. Wed-Fri already gated by existing
   `is_nfp_week_low_probability`.
3. **Rate decision context** (`narrative_rate`): day-after-FOMC/ECB/BOE = post-decision
   continuation (+1). FOMC day itself = whipsaw context (-1, penalizes conviction). Otherwise 0.
4. **Prior-session PD array provenance** (`narrative_pd_prov`): previous session's AMD sweep
   direction agrees with current trade direction → narrative is "continuation of established
   distribution." +1 when previous sweep aligns.
5. **Seasonal/monthly tendency** (`narrative_seasonal`): monthly directional lean per pair from
   `data/seasonal_bias.json` (generated by `scripts/build_seasonal.py`). +1 when month's tendency
   (grade ≥ "moderate") agrees with trade direction. Gracefully handles missing file.

**Integration:** conviction contributor in both `_maybe_open` and `_mm_golden_entry`.
`weekly_amd_dir` is passed to `NarrativeContext.score()` — already computed in `_maybe_open`
(line ~2797); now also computed in `_mm_golden_entry` via `_get_weekly_amd`. Expected to be
saturation-inert on first deployment (same as P9/P15/P16/P19 — trades already at conviction > 4).
The value is in the analytics columns proving whether narrative context predicts trade quality.

**Trade record columns:** `narrative_score` (int 0-5), `narrative_weekly_profile`, `narrative_nfp`,
`narrative_rate`, `narrative_pd_prov`, `narrative_seasonal`.

**Reporting:** "Narrative context scoring (P47)" table by score (WR/PF) + per-factor fired vs
absent breakdown (WR/PF each). In both console output and `data/backtest_report.md`.

**Config:** `NARRATIVE_ENABLED=1` (master switch), per-factor `NARRATIVE_*_ENABLED=1`, all
env-overridable. `NARRATIVE_SEASONAL_FILE=data/seasonal_bias.json`.

**IS/OOS RESULT (RAN 2026-09-06, after the P48 column-plumbing fix — see P48) — 🔴 mostly RED.
One factor passes, one is consistently INVERTED, one never fires:**

| Factor | IS fired WR / PF (vs absent) | OOS fired WR / PF (vs absent) | Verdict |
|---|---|---|---|
| NFP week Mon/Tue | 62.5% / 4.66 (41.2% / 3.25) | 52.1% / 6.12 (43.3% / 4.03) | ✅ **only pass** |
| PD prov (sweep) | 43.1% / 3.19 (43.2% / **5.35**) | 42.0% / 3.65 (**57.4% / 8.43**) | ⚠️ **inverted, both splits** |
| Weekly Profile | 44.8% / 4.04 (39.8% / 2.19) | 45.3% / 4.13 (42.1% / **4.85**) | ❌ PF inverts OOS |
| Rate decision | 36.7% / **1.20** (43.7% / 3.73) | 53.6% / **10.02** (43.7% / 4.12) | ❌ sign flips — noise |
| HTF OB (P48) | 51.2% / 5.14 (40.6% / 2.84) | 45.0% / 4.81 (44.1% / 3.92) | ❌ magnitude collapses |
| D1 Draw (P48) | 43.3% / 3.40 (41.9% / 3.18) | 44.6% / 4.28 (42.9% / 4.35) | ❌ non-selective (~90%) |
| Seasonal lean | **0 fires** | **0 fires** | ❌ file never generated |

**Three findings:**

1. **`data/seasonal_bias.json` does not exist** — the factor degrades gracefully to 0 exactly as
   designed, so it silently contributed nothing to all 740 trades across both splits. The effective
   score ceiling is 6, not 7. `scripts/build_seasonal.py` exists but has never been run. Either
   generate the file or drop the factor from the score.
2. **PD provenance is backwards.** It is the ONLY factor consistent across both splits — and in
   both, the trades where it does NOT fire are materially better (PF 5.35 vs 3.19 IS; 8.43 vs 3.65
   and WR 57.4% vs 42.0% OOS). "Prior session's sweep agrees with my direction" is a mild NEGATIVE
   signal. It also fires on ~90% of trades, so as a +1 it is near-useless in either polarity.
   Inverting it is a candidate, but conviction is saturation-inert so it changes nothing until/unless
   narrative becomes a gate or sizing lever.
3. **The aggregate score is not ordinal** and should not be used as a lever. IS: score 1 → PF 0.93,
   2 → 4.17, 3 → 2.94, 4 → 3.82, 5 → 15.01. OOS: 1 → 3.35, 2 → 4.55, 3 → 4.63, 4 → 3.53, 5 → 5.40.
   Score 1 is the only losing bucket in IS but is fine in OOS. Unsurprising when three of seven
   factors are dead, inverted, or non-selective — fix the factors before trusting the total.

**Nothing shipped.** Same measure-first discipline as P39/P40/P42.

### P48 — HTF Order Block narrative + D1 draw awareness (BUILT 2026-09-06, analytics-only)
**What:** top-down H4 order block detection with liquidity pairing + D1 narrative draw on
liquidity — two new factors in the narrative engine (P47), bringing the total from 5 to 7
(score 0-7). Implements the ICT three-layer hierarchy: D1/W = NARRATIVE (FVGs + equal
lows/highs = draws), H4 = ORDER BLOCK (setup zone), H1/M15 = ENTRY (AMD/Judas fractal).

**Factor 6 — HTF Order Block context (`_htf_ob_context` in backtest.py):**
- Scans H4 bars (`HTF_OB_LOOKBACK=200`) for unmitigated order blocks via `detect_order_blocks`
- **Golden rule filter**: GBPUSD → bearish OBs only (sell GBP), EURUSD → bullish OBs only
  (buy EUR). Other pairs accept both directions.
- **Liquidity pairing requirement**: the H4 OB must overlap (within `HTF_OB_LIQ_TOL_PIPS=5`)
  with at least one prior liquidity source:
  - Unmitigated D1/W FVG (via `_scan_htf_fvgs`)
  - PDH/PDL (via `_market_profile`)
  - Breaker zone (mitigated H4 OB that swept a prior OB = breaker)
  - Prior D1 OB (via `detect_order_blocks` on D1 bars)
- **Context classification**:
  - `"inside"`: price is within the H4 OB wick range (high–low) — the accumulation zone
  - `"continuation"`: price is past the OB in the trade direction, within `HTF_OB_CONT_MAX_PIPS=150`
  - `""`: no qualifying OB found
- Returns `(context, ob_tf, liq_type)` — e.g. `("inside", "240T", "d1_fvg")`
- +1 narrative conviction when context is `"inside"` or `"continuation"`

**Factor 7 — D1 narrative draw (`_d1_narrative_draw` in backtest.py):**
- Scans D1 bars (`D1_DRAW_LOOKBACK_BARS=120`) for swing-level draws ahead in the trade direction
- **Unmitigated D1 FVGs**: bullish FVG above price (for longs) or bearish FVG below (for shorts)
  — the bigger-timeframe draw on liquidity that the current AMD cycle delivers INTO
- **Relative equal lows/highs**: 2+ daily extremes within `D1_EQUAL_HL_TOL_PIPS=10` — resting
  buy-stop (equal highs) or sell-stop (equal lows) liquidity pools. Scanned over
  `D1_EQUAL_HL_LOOKBACK=60` daily bars.
- Returns `(has_draw, draw_type, draw_price)` — e.g. `(True, "d1_fvg", 1.1250)`
- +1 narrative conviction when a qualifying draw exists ahead

**ICT Market Maker Model mapping (confirmed 2026-09-06 from 7 MM Model screenshots):**
Every stage of the ICT Buy/Sell Model maps to an existing algo component:

| MM Model Stage | Algo Component | Build |
|---|---|---|
| +OB [1st Stage Accumulation] | `_htf_ob_context` | P48 |
| +FVG C.E. [2nd Stage Reaccum.] | `_htf_fvg_conviction` (50% midpoint) | P9 |
| Smart Money Reversal | MSS 2-of-3 gate | base |
| -Breaker [1st Stage Distribution] | `find_breaker_zone` | base |
| -OB [2nd Stage Redistribution] | `detect_order_blocks` + IFVG cascade | P43 |
| Buyside/Sellside Liquidity raid | AMD Judas sweep | base |
| Return To Original Consolidation | Draw cascade + target selection | P15/P17 |
| 60 Minute FVG (SIBI/BISI) | `_htf_fvg_conviction` H1 scan | P9 |

**Wiring:** both `_maybe_open` and `_mm_golden_entry` compute HTF OB context and D1 draw
before calling `NarrativeContext.score()`, passing `htf_ob_ctx=` and `d1_draw=` params.
Expected to be conviction-saturation-inert on first deployment (same as P9/P15/P16/P19/P47
— trades already at conviction > 4). The value is in the analytics columns proving whether
HTF OB context and D1 draws predict trade quality in IS/OOS.

**Trade record columns:** `narrative_htf_ob` (bool), `narrative_d1_draw` (bool),
`htf_ob_context` ("inside"/"continuation"/""), `htf_ob_liq_type` ("d1_fvg"/"pdhl"/"breaker"/
"d1_ob"/""), `d1_draw_type` ("d1_fvg"/"equal_hl"/""), `d1_draw_price` (float or "").

**Reporting:** two new tables in console + markdown:
- "HTF OB context breakdown (P48)": inside/continuation/none × WR/PF, with liquidity type
  sub-breakdown (d1_fvg, pdhl, breaker, d1_ob)
- "D1 narrative draw breakdown (P48)": d1_fvg/equal_hl/none × WR/PF

**Config:** `NARRATIVE_HTF_OB_ENABLED=1`, `NARRATIVE_D1_DRAW_ENABLED=1`, `HTF_OB_LOOKBACK=200`,
`HTF_OB_CONT_MAX_PIPS=150`, `HTF_OB_LIQ_TOL_PIPS=5`, `D1_EQUAL_HL_TOL_PIPS=10`,
`D1_EQUAL_HL_LOOKBACK=60`, `D1_DRAW_LOOKBACK_BARS=120` (all env-overridable).

**⚠️ Column-plumbing bug (FOUND + FIXED 2026-09-06, commit `3c226e8`):** the closed-trade record
in `_close_leg` (both the full-close and TP1-partial paths) is built from an explicit whitelist of
`st.get()` keys. All twelve P47/P48 fields were written into the OPEN-side position dict but were
missing from that whitelist, so they never reached `backtester.trades` → `DataFrame` → the report
writer, which gates its three tables on `narrative_score` / `htf_ob_context` / `d1_draw_type`
being in `df.columns`. All three were absent, so the tables were **silently omitted from every
report**. Since P47/P48 are conviction-saturation-inert by design (`low_conviction: 0` in the gate
funnel across all runs), the analytics WERE their entire deliverable — both builds produced nothing
measurable from ship date until the fix. **Lesson:** a build whose only output is an analytics
column needs its column asserted end-to-end, not just written at the call site. An absent column
makes the report section vanish rather than error.

**IS/OOS RESULT (RAN 2026-09-06, post-fix) — 🔴 RED, no lever ships:**

| Signal | IS | OOS | Verdict |
|---|---|---|---|
| HTF OB continuation | 83 tr / 50.6% / PF 5.08 | 129 tr / 45.0% / PF 4.81 | — |
| HTF OB none (baseline) | 271 tr / 40.6% / PF 2.84 | 256 tr / 44.1% / PF 3.92 | — |
| **HTF OB WR edge** | **+10.0pp** | **+0.9pp** | ❌ magnitude collapses |
| D1 Draw (equal_hl) | 311/355 = 88% fire | 348/385 = 90% fire | ❌ non-selective |

The HTF OB edge is positive in both splits but **+10.0pp → +0.9pp fails not-curve-fit criterion #3**
(magnitudes must be same-ballpark). Liquidity sub-buckets confirm instability: `pdhl` flips 33.3% /
PF 0.56 (IS) → 56.2% / 1.46 (OOS); `breaker` WR 52.6% → 41.2%. The `inside` context fired **once in
355 IS trades** — effectively dead; all P48 OB value sits in `continuation`. D1 Draw fires on ~90%
of trades (`D1_EQUAL_HL_TOL_PIPS=10` over 60 daily bars is loose enough that nearly any price has
relative equal H/L ahead), so it cannot discriminate; the `d1_fvg` branch fired 1× IS / 2× OOS.

**Future levers — CANCELLED on this evidence:**
- ~~OB-confirmed sizing 1.25×~~ — the OOS edge (+0.9pp) does not justify a sizing bump
- ~~MM standalone filter via OB context~~ — signal too unstable to filter on
- ~~Swing target unlock on inside+D1 draw~~ — `inside` fires ~0× ; premise doesn't occur

---

### P49-P56 — MM golden-rule channel + bias-reader attempts (2026-09-07/09)

**Everything here is default OFF. The shipped path is untouched.**

**Built and working (MM channel, `MM_GOLDEN_ENABLED=1`):**
- `_golden_ob_pairing` — pairs the consolidation to an HTF order block, cascading
  D1 -> H4 -> H1 -> M15 and stepping DOWN when a rung has no paired block. Fixed
  `mm_golden_ob_none` 533 -> 1.
- `_ob_equilibrium_state` — respect vs failure at the block's equilibrium
  (`body_mid`, Ep 35), read on the BLOCK's own timeframe. Read on M15/M5 instead and
  the wick into the zone is misscored as the block failing.
- `_ob_retrace_trigger` (P50) — price must RETURN INTO the block on M15/M5. Without
  it the channel entered on the sweep leg, the wrong side of the move.
- `_golden_cascade_ok` — the interchangeable-pair rule: a failed block means the
  opposite direction took control, and that direction belongs to the other pair
  (GBPUSD sell zone invalidated -> dollar falling -> EURUSD golden buy).
- `MM_GOLDEN_ONE_PAIR_ONLY` — never hold EURUSD and GBPUSD at once.
  `MM_GOLDEN_DECORR_ALL` only ever blocked the SAME dollar direction, so EU long +
  GU short (opposite directions, two spreads for one bet) passed straight through.
  It was firing 1,272 times.

**Best MM result so far (IS 2022-23):** 367 trades / WR 44.4% / PF 3.55 / MaxDD
-10.24%, vs baseline 355 / 43.1% / 3.37 / -13.24%. Only 12 golden trades opened.
`MM_GOLDEN_MIN_DRAW=2` is load-bearing — relaxing it to 1 tripled entries but bought
+R1k of equity for 3.28pp of drawdown. **OOS has never been run on any P49/P50 variant.**

**Failed approaches — do not repeat:**

| Attempt | Result |
|---|---|
| BOS-latch bias reader (`STRUCT_BIAS_ENABLED`) | never returns flat -> MSS DXY leg became a rubber stamp, pass rate 34.8% -> 75.7%, **MaxDD -26.84%** |
| Dealing-range bias wired into the gate (`RANGE_BIAS_ENABLED`) | MaxDD -15.75%, then -19.36% with MSS_REQUIRE_DXY |
| + in-range FVG lean (`RANGE_BIAS_USE_LEAN`) | **WR 15.2% / PF 0.64 / MaxDD -51.99%** — the lean's polarity was guessed, never specified, and is probably inverted |
| `STRICT_BAR_CLOSE` (drop the forming bar) | 60 trades / WR 11.7% / -51.7%. `detect_amd_setup` runs on M15, so dropping its forming bar delayed sweep detection up to 15 min while entries still priced off the current M5 bar |

**The lookahead finding is REAL and still unfixed.** `bars_up_to` returns the bar that
is still forming, and in a backtest that bar carries its whole window -- at 09:00 an
08:00-12:00 H4 bar already holds its 11:00 high. Verified empirically. The remedy is
NOT to drop the bar (that makes signals staler than live); it is to TRUNCATE it to
data up to `t`, rebuilt from the M5 series. Not built. Affects every H4/D/H1/M15 read
and biases the backtest optimistically relative to live.

**Analytics worth keeping (from the P26 draw-on-liquidity tables):** `pdh_pdl` is the
best target family — 47 trades / **53.2% WR** / +R261 avg, roughly triple the average
of `fib_extension` (255 trades / 41.2%), which carries most of the volume. `swing` is
the weakest large bucket (62 / 35.5%). `ith/itl_liquidity` are 8 trades and negative.
Trades tagged "no session" (23 / 17.4% WR / -R705) are the worst cell on the board.

### P57-P58 — MM intermarket read + quadrant (2026-09-09, current work)

**P57 clean IS result (`MM_GOLDEN_ENABLED=1 MM_GOLDEN_INTERMARKET=1`):**

| | Baseline | P50 | **P57** |
|---|---|---|---|
| Trades | 355 | 367 | 363 |
| WR | 43.1% | 44.4% | **44.4%** |
| PF | 3.37 | 3.55 | **3.73** |
| MaxDD | -13.24% | -10.24% | **-13.24%** |
| Equity | R48,421 | R55,388 | **R56,239** |
| golden opened | — | 12 | **5** |

Better than baseline on WR, PF and equity (+16%) with MaxDD identical to the
decimal. **But only 5 golden trades** — a +16% equity gain off 5 entries is
path-dependency, not a demonstrated edge. Do not ship on this alone.

This run also RETIRES P50's -10.24%: MaxDD here landed on exactly the baseline
-13.24% because 5 extra trades barely move the equity path. P50's -10.24% was 12
trades happening to buffer a drawdown, not risk control.

P57 counters: `via_own_ob` 284, `via_cascade` 12 (up from 5 — freeing the
other-pair requirement worked), `im_dxy_opposes` 59, `im_eurgbp` 97, `im_ok` 61.
**EURGBP is the heavier filter** (97 vs 59) — the cross does more work than the
dollar, consistent with "EURGBP is the real golden rule".

**P58 replaced P57's EURGBP requirement** — it demanded EURGBP bullish for every
entry, which only covers 1a and 2a. See the four-quadrant table at the top.

**⚠️ PowerShell env vars persist for the life of the window.** A run on
2026-09-09 came back 912 trades / WR 26.4% / PF 1.49 / MaxDD -45.35% purely
because `RANGE_BIAS_ENABLED=1` and `MSS_REQUIRE_DXY=1` were still set from earlier
experiments. Clear them explicitly before any MM run:

```
$env:RANGE_BIAS_ENABLED=$null; $env:STRUCT_BIAS_ENABLED=$null; $env:MSS_REQUIRE_DXY=$null; $env:RANGE_BIAS_USE_LEAN=$null; $env:STRICT_BAR_CLOSE=$null; $env:DXY_PREFER_REAL=$null; $env:MM_GOLDEN_MIN_DRAW=$null
```

**Clean-run check:** `dxy_real_used` must be ABSENT from the gate funnel. If it
appears, a bias flag is still set and the run is contaminated.

**NEXT STEPS (in order):**
1. IS + OOS with `MM_GOLDEN_ENABLED=1` (quadrant is default on). Read the
   `mm_quad_*` counters: do 1b/2b fire at all, and is dxy_flat or eurgbp_flat the
   dominant blocker?
2. Split WR/PF by `mm_scenario` — are all four quadrants equally good, or is the
   edge concentrated in one or two?
3. OOS is the decider. P46 looked fine IS then died OOS at -16.88%. No MM variant
   has EVER been run OOS.

## 3-month live account scenarios (R1,000 start, updated 2026-09-03)

| Scenario | Conditions | End equity (3 months) |
|---|---|---|
| Best case | Trending USD, 48 trades, WR 54% | R3,200–R3,800 |
| Normal case | Mixed market, 40 trades, WR 48% | R2,200–R2,800 |
| Rough start | Choppy, circuit breakers fire 1-2x | R1,200–R1,500 |
| Worst case | Max adversity, halts multiple times | R800–R1,000 |

**Key milestones:** R3,000 = 0.05 lots + draw multipliers engage. R6,000 = 0.09 lots + withdrawals start.
At 0.01 lots, maximum single-day loss = 3 trades × R18.50 = R55.50. Account cannot blow up at this size.

**Realistic annual income (from 4yr backtest):** ~R33k/year average once the account reaches R6k working capital.

---

## What "not curve-fit" means (context for future sessions)

A feature is NOT curve-fit when:
1. It has a logical ICT/intermarket reason for existing (not just "it worked in the data")
2. It holds positive PF in BOTH in-sample (2022-23) AND out-of-sample (2024-25) periods
3. The IS and OOS performance magnitudes are in the same ballpark (not IS=10 / OOS=0.5)

Features gated because they failed this test: `2a_h4` (IS PF 0.83, OOS PF 0.01), `N-long_h4` (WR 0% both).
Features kept despite IS < OOS: `1a_ip` (IS PF 6.10 at small equity critical for compounding path).
Breakout model is a textbook pass: PF 3.20 (IS) / 3.43 (OOS) — near-identical magnitude both periods.

---

## Development branch

`claude/algorithm-ict-2022-alignment-9kkLi` → PR #2 on GitHub (draft, open).
All strategy changes go to this branch. Never push directly to main without user approval.
