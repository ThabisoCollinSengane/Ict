# P128 — when two dollar pairs pull apart, does the gap close? (EURGBP, AUDNZD), 2010-25

**The spreads are ASSUMPTIONS (EURGBP 1.5 pips, AUDNZD 2.0 pips round trip), not checked against the trader's Exness account.** Plus 0.5 pip entry slippage and 0.5 more when stopped.

R = the stretch (entry to stop). SE = the larger of day-clustered and week-clustered. A random walk earns 0 gross and minus the cost net, so the bar is not 50% wins. 2026 is the holdout: not loaded, not read here.

## 1. Coverage (read before anything else)

Usable weekday = a price at 00:00 UTC and at least 20 of the 22 checks with all three series fresh, the cross within 10 pips of the pair-implied price, and a cross bar to enter on. A cross-year under 90% is dropped (its days are used for nothing); more than two dropped years of either cross in a long period stops the study.

| year | EURGBP | AUDNZD |
|---|---|---|
| 2010 | 256/261 (98.1%) | 257/261 (98.5%) |
| 2011 | 256/260 (98.5%) | 256/260 (98.5%) |
| 2012 | 258/261 (98.9%) | 258/261 (98.9%) |
| 2013 | 258/261 (98.9%) | 258/261 (98.9%) |
| 2014 | 258/261 (98.9%) | 258/261 (98.9%) |
| 2015 | 259/261 (99.2%) | 259/261 (99.2%) |
| 2016 | 259/261 (99.2%) | 258/261 (98.9%) |
| 2017 | 258/260 (99.2%) | 258/260 (99.2%) |
| 2018 | 259/261 (99.2%) | 259/261 (99.2%) |
| 2019 | 258/261 (98.9%) | 258/261 (98.9%) |
| 2020 | 258/262 (98.5%) | 258/262 (98.5%) |
| 2021 | 258/261 (98.9%) | 257/261 (98.5%) |
| 2022 | 258/260 (99.2%) | 258/260 (99.2%) |
| 2023 | 143/260 (55.0%) **DROPPED** | 142/260 (54.6%) **DROPPED** |
| 2024 | 256/262 (97.7%) | 256/262 (97.7%) |
| 2025 | 259/261 (99.2%) | 259/261 (99.2%) |

| check status | EURGBP | AUDNZD |
|---|---|---|
| ok | 88593 (96.48%) | 88493 (96.37%) |
| no 00:00 UTC price | 2728 (2.97%) | 2574 (2.80%) |
| a series is stale (> 5 min) | 483 (0.53%) | 598 (0.65%) |
| cross vs implied > 10 pips | 8 (0.01%) | 136 (0.15%) |
| no cross bar to enter on | 16 (0.02%) | 27 (0.03%) |

Dropped cross-years: EURGBP 2023; AUDNZD 2023.

**Coverage rule: OK.**

## 2. Trade counts, stretch and cost (before any profit figure)

**The spreads are ASSUMPTIONS (EURGBP 1.5 pips, AUDNZD 2.0 pips round trip), not checked against the trader's Exness account.** Plus 0.5 pip entry slippage and 0.5 more when stopped.

Cost in R assumes no stop; a stopped trade pays 0.5 pip more.

| period | cross | trades | % of weekdays | mean / median stretch (pips) | cost (R), mean |
|---|---|---|---|---|---|
| 2010-15 | EURGBP | 336 | 21.5% | 39.1 / 35.6 | 0.066 |
| 2010-15 | AUDNZD | 201 | 12.8% | 79.0 / 73.2 | 0.035 |
| 2010-15 | both | 537 | 17.2% | 54.1 / 51.1 | 0.054 |
| 2016-21 | EURGBP | 319 | 20.4% | 41.8 / 35.2 | 0.061 |
| 2016-21 | AUDNZD | 184 | 11.7% | 62.9 / 56.2 | 0.044 |
| 2016-21 | both | 503 | 16.1% | 49.5 / 45.5 | 0.055 |
| 2022-25 | EURGBP | 139 | 13.3% | 34.6 / 32.2 | 0.075 |
| 2022-25 | AUDNZD | 95 | 9.1% | 52.1 / 49.4 | 0.052 |
| 2022-25 | both | 234 | 11.2% | 41.7 / 40.4 | 0.066 |
| 2010-25 | EURGBP | 794 | 19.0% | 39.4 / 34.7 | 0.066 |
| 2010-25 | AUDNZD | 480 | 11.5% | 67.5 / 61.4 | 0.041 |
| 2010-25 | both | 1274 | 15.3% | 50.0 / 46.0 | 0.056 |

Session split: London 903, New York 371. The first 60 weekdays of 2010 are warm-up for U. 2026: not loaded, not read.

**Checks before this run:** random walks OK (null columns below). A planted 15% give-back was found in 10 of 10 walks, cleared rule 1 in 5 and every 2010-25 rule in 4. See `cross_divergence_null.md` and `cross_divergence_power.md`.

## 3. Results

coin = same entries, side by coin (500 seeds). placebo = nearest earlier day, same clock time, gap 0.5-1.0 U, same side rule, stop the same number of U away. null = this same code on random walks (10 seeds pooled).

### CONVERGE

| period | trades / days | win % | stopped % | gross pips | net pips | gross R ± SE | cost R | **net R ± SE** (z) | PF | coin net R | vs coin ± SE | placebo net R | vs placebo ± SE | null plain net R ± SE | null noise net R ± SE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2010-15 | 537 / 478 | 46.0 | 19.6 | +2.10 | -0.19 | +0.024 ± 0.037 | 0.058 | **-0.034 ± 0.037** (-0.9) | 0.90 | -0.045 | +0.011 ± 0.034 | -0.088 | +0.054 ± 0.053 | -0.039 ± 0.010 | -0.042 ± 0.010 |
| 2016-21 | 503 / 454 | 47.5 | 22.7 | +0.56 | -1.73 | -0.005 ± 0.039 | 0.059 | **-0.064 ± 0.039** (-1.6) | 0.81 | -0.064 | +0.001 ± 0.036 | -0.031 | -0.033 ± 0.057 | -0.031 ± 0.009 | -0.031 ± 0.009 |
| 2022-25 | 234 / 206 | 41.9 | 22.6 | +0.48 | -1.83 | -0.028 ± 0.056 | 0.070 | **-0.098 ± 0.057** (-1.7) | 0.73 | -0.037 | -0.061 ± 0.053 | -0.058 | -0.041 ± 0.094 | -0.061 ± 0.012 | -0.059 ± 0.011 |
| 2010-25 | 1274 / 1138 | 45.8 | 21.4 | +1.20 | -1.10 | +0.003 ± 0.024 | 0.061 | **-0.058 ± 0.024** (-2.4) | 0.83 | -0.051 | -0.006 ± 0.022 | -0.060 | +0.002 ± 0.036 | -0.041 ± 0.006 | -0.042 ± 0.006 |

### CONTINUE

| period | trades / days | win % | stopped % | gross pips | net pips | gross R ± SE | cost R | **net R ± SE** (z) | PF | coin net R | vs coin ± SE | placebo net R | vs placebo ± SE | null plain net R ± SE | null noise net R ± SE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2010-15 | 537 / 478 | 44.9 | 20.9 | -1.89 | -4.18 | +0.002 ± 0.036 | 0.058 | **-0.056 ± 0.036** (-1.5) | 0.83 | -0.045 | -0.011 ± 0.034 | -0.060 | +0.004 ± 0.053 | -0.020 ± 0.010 | -0.020 ± 0.010 |
| 2016-21 | 503 / 454 | 40.2 | 21.9 | -0.90 | -3.19 | -0.003 ± 0.039 | 0.058 | **-0.061 ± 0.039** (-1.5) | 0.83 | -0.064 | +0.003 ± 0.036 | -0.078 | +0.018 ± 0.057 | -0.051 ± 0.009 | -0.051 ± 0.009 |
| 2022-25 | 234 / 206 | 45.7 | 15.4 | +0.40 | -1.88 | +0.090 ± 0.059 | 0.069 | **+0.022 ± 0.058** (+0.4) | 1.07 | -0.037 | +0.059 ± 0.054 | -0.119 | +0.141 ± 0.093 | -0.033 ± 0.012 | -0.036 ± 0.012 |
| 2010-25 | 1274 / 1138 | 43.2 | 20.3 | -1.08 | -3.37 | +0.017 ± 0.024 | 0.060 | **-0.043 ± 0.024** (-1.8) | 0.87 | -0.051 | +0.008 ± 0.022 | -0.078 | +0.035 ± 0.036 | -0.035 ± 0.006 | -0.036 ± 0.006 |

## 4. Pass rule, 2010-25 stage (fixed in the spec before any result)

| rule | CONVERGE | CONTINUE |
|---|---|---|
| 1 avg R > 0 by 2 SE, 2010-15 | FAIL | FAIL |
| 1 avg R > 0 by 2 SE, 2016-21 | FAIL | FAIL |
| 1 avg R > 0 by 2 SE, 2022-25 | FAIL | FAIL |
| 2 PF >= 1.3, 2010-15 | FAIL | FAIL |
| 2 PF >= 1.3, 2016-21 | FAIL | FAIL |
| 2 PF >= 1.3, 2022-25 | FAIL | FAIL |
| 3 better than coin flip, 2010-15 | pass | FAIL |
| 3 better than coin flip, 2016-21 | pass | pass |
| 3 better than coin flip, 2022-25 | FAIL | pass |
| 3 better than coin flip by 2 SE, 2010-25 | FAIL | FAIL |
| 3 better than ordinary-gap placebo, 2010-15 | pass | pass |
| 3 better than ordinary-gap placebo, 2016-21 | FAIL | pass |
| 3 better than ordinary-gap placebo, 2022-25 | FAIL | pass |
| 3 better than ordinary-gap placebo by 2 SE, 2010-25 | FAIL | FAIL |
| 4 EURGBP alone above zero, 2010-25 | FAIL | FAIL |
| 4 AUDNZD alone above zero, 2010-25 | pass | FAIL |
| 5a above zero without 3 best trades, 2010-15 | FAIL | FAIL |
| 5a above zero without 3 best trades, 2016-21 | FAIL | FAIL |
| 5a above zero without 3 best trades, 2022-25 | FAIL | FAIL |
| 5b 2 SE above zero without the shock dates, 2010-25 | FAIL | FAIL |
| 5c above zero in >= 11 of 16 years | FAIL (got 5) | FAIL (got 3) |

**VERDICT (2010-25): CONVERGE FAILS (17 rules); CONTINUE FAILS (16 rules).** 2026 stays unread.

## 5. Reported only — never pass cells

### CONVERGE — net R ± SE (trades)

| cut | 2010-15 | 2016-21 | 2022-25 | 2010-25 |
|---|---|---|---|---|
| EURGBP | -0.068 ± 0.055 (336) | -0.106 ± 0.058 (319) | -0.160 ± 0.090 (139) | -0.100 ± 0.036 (794) |
| AUDNZD | +0.023 ± 0.036 (201) | +0.010 ± 0.031 (184) | -0.008 ± 0.053 (95) | +0.012 ± 0.022 (480) |
| London (03:00-05:00) | -0.037 ± 0.050 (383) | -0.063 ± 0.051 (354) | -0.107 ± 0.074 (166) | -0.060 ± 0.032 (903) |
| New York (07:00-10:00) | -0.026 ± 0.035 (154) | -0.064 ± 0.041 (149) | -0.078 ± 0.078 (68) | -0.051 ± 0.026 (371) |
| without 08:30 and 10:00 entries | -0.030 ± 0.038 (520) | -0.062 ± 0.041 (482) | -0.097 ± 0.058 (231) | -0.055 ± 0.025 (1233) |
| without the shock dates | -0.024 ± 0.038 (523) | -0.054 ± 0.040 (482) | -0.100 ± 0.059 (221) | -0.049 ± 0.024 (1226) |
| double spread (3.0 / 4.0 pips) | -0.075 | -0.105 | -0.149 | -0.101 |
| without the 3 best trades | -0.059 | -0.083 | -0.148 | -0.069 |
| without the 3 WORST trades (cannot rescue) | -0.027 | -0.057 | -0.084 | -0.055 |

### CONTINUE — net R ± SE (trades)

| cut | 2010-15 | 2016-21 | 2022-25 | 2010-25 |
|---|---|---|---|---|
| EURGBP | -0.025 ± 0.053 (336) | -0.025 ± 0.061 (319) | +0.111 ± 0.094 (139) | -0.002 ± 0.036 (794) |
| AUDNZD | -0.106 ± 0.034 (201) | -0.122 ± 0.032 (184) | -0.109 ± 0.057 (95) | -0.113 ± 0.022 (480) |
| London (03:00-05:00) | -0.060 ± 0.049 (383) | -0.086 ± 0.052 (354) | +0.014 ± 0.074 (166) | -0.056 ± 0.032 (903) |
| New York (07:00-10:00) | -0.046 ± 0.036 (154) | -0.001 ± 0.049 (149) | +0.040 ± 0.081 (68) | -0.012 ± 0.028 (371) |
| without 08:30 and 10:00 entries | -0.061 ± 0.038 (520) | -0.063 ± 0.041 (482) | +0.024 ± 0.059 (231) | -0.046 ± 0.025 (1233) |
| without the shock dates | -0.057 ± 0.037 (523) | -0.074 ± 0.040 (482) | +0.019 ± 0.059 (221) | -0.050 ± 0.024 (1226) |
| double spread (3.0 / 4.0 pips) | -0.097 | -0.103 | -0.029 | -0.087 |
| without the 3 best trades | -0.078 | -0.089 | -0.020 | -0.056 |
| without the 3 WORST trades (cannot rescue) | -0.049 | -0.054 | +0.039 | -0.041 |

### By year — net R (trades)

| year | CONVERGE | CONTINUE |
|---|---|---|
| 2010 | +0.015 (62) | -0.082 (62) |
| 2011 | +0.110 (79) | -0.231 (79) |
| 2012 | +0.064 (84) | -0.135 (84) |
| 2013 | -0.134 (112) | +0.069 (112) |
| 2014 | -0.072 (104) | -0.014 (104) |
| 2015 | -0.112 (96) | -0.015 (96) |
| 2016 | +0.058 (70) | -0.178 (70) |
| 2017 | -0.049 (94) | -0.090 (94) |
| 2018 | -0.069 (98) | -0.035 (98) |
| 2019 | -0.227 (73) | +0.121 (73) |
| 2020 | -0.006 (93) | -0.096 (93) |
| 2021 | -0.102 (75) | -0.082 (75) |
| 2022 | -0.057 (101) | -0.014 (101) |
| 2023 | — | — |
| 2024 | +0.027 (54) | -0.001 (54) |
| 2025 | -0.237 (79) | +0.083 (79) |

Placebo: 1274 of 1274 trades have an earlier ordinary-gap day, median 4 calendar days back (max 30). Coin: converge beats 39% and continue 63% of 500 coins over 2010-25.
Bad-tick check at exit (cross close vs pair-implied > 10 pips): converge 1, continue 0 trades. Entries later than the check minute (thin quotes): 0.

