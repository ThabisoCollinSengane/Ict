# P128 NULL — random walks through the same code

**The spreads are ASSUMPTIONS (EURGBP 1.5 pips, AUDNZD 2.0 pips round trip), not checked against the trader's Exness account.** Plus 0.5 pip entry slippage and 0.5 more when stopped.

10 seeds x 16 years (2010-25), both crosses, exact Brownian bars with a clock-time volatility shape. `noise` adds an independent ±0.2-0.5 pip quote shift to every M1 bar of every series. There is nothing to find, so gross R must be 0 and net R must be minus the cost, each within 2 SE, for both sides and both walks. Seeds and this rule were fixed before the first run.

## plain

Trades per 16-year walk: 1314; mean stretch 61.6 pips.

| side | period | trades | gross R ± SE (z, must be 0) | cost R | net R ± SE | net + cost (must be 0) | placebo gross R |
|---|---|---|---|---|---|---|---|
| converge | 2010-15 | 4891 | -0.0054 ± 0.0096 (-0.6) | 0.0338 | -0.0392 ± 0.0096 | -0.0054 | +0.0139 |
| converge | 2016-21 | 4984 | +0.0102 ± 0.0093 (+1.1) | 0.0409 | -0.0307 ± 0.0094 | +0.0102 | -0.0038 |
| converge | 2022-25 | 3267 | -0.0093 ± 0.0115 (-0.8) | 0.0515 | -0.0607 ± 0.0115 | -0.0093 | -0.0084 |
| converge | 2010-25 | 13142 | -0.0005 ± 0.0058 (-0.1) | 0.0409 | -0.0413 ± 0.0058 | -0.0005 | +0.0016 |
| continue | 2010-15 | 4891 | +0.0140 ± 0.0096 (+1.5) | 0.0338 | -0.0198 ± 0.0097 | +0.0140 | -0.0118 |
| continue | 2016-21 | 4984 | -0.0102 ± 0.0093 (-1.1) | 0.0410 | -0.0512 ± 0.0093 | -0.0102 | +0.0055 |
| continue | 2022-25 | 3267 | +0.0183 ± 0.0116 (+1.6) | 0.0514 | -0.0331 ± 0.0116 | +0.0183 | +0.0025 |
| continue | 2010-25 | 13142 | +0.0059 ± 0.0058 (+1.0) | 0.0409 | -0.0350 ± 0.0058 | +0.0059 | -0.0017 |

| seed | trades | converge gross R (z) | continue gross R (z) | sides passing the 2010-25 rule |
|---|---|---|---|---|
| 0 | 1325 | -0.011 (-0.6) | +0.005 (+0.3) | none |
| 1 | 1304 | -0.008 (-0.4) | +0.009 (+0.5) | none |
| 2 | 1292 | -0.012 (-0.6) | +0.026 (+1.3) | none |
| 3 | 1302 | -0.016 (-0.9) | +0.029 (+1.5) | none |
| 4 | 1323 | +0.008 (+0.4) | -0.000 (-0.0) | none |
| 5 | 1352 | +0.023 (+1.3) | -0.023 (-1.3) | none |
| 6 | 1316 | +0.003 (+0.1) | -0.011 (-0.6) | none |
| 7 | 1328 | +0.018 (+0.9) | -0.009 (-0.5) | none |
| 8 | 1298 | -0.010 (-0.5) | +0.025 (+1.4) | none |
| 9 | 1302 | +0.000 (+0.0) | +0.010 (+0.5) | none |

## noise

Trades per 16-year walk: 1317; mean stretch 61.6 pips.

| side | period | trades | gross R ± SE (z, must be 0) | cost R | net R ± SE | net + cost (must be 0) | placebo gross R |
|---|---|---|---|---|---|---|---|
| converge | 2010-15 | 4886 | -0.0078 ± 0.0095 (-0.8) | 0.0338 | -0.0417 ± 0.0096 | -0.0078 | +0.0135 |
| converge | 2016-21 | 4999 | +0.0096 ± 0.0093 (+1.0) | 0.0409 | -0.0313 ± 0.0093 | +0.0096 | -0.0011 |
| converge | 2022-25 | 3286 | -0.0080 ± 0.0114 (-0.7) | 0.0514 | -0.0594 ± 0.0114 | -0.0080 | -0.0035 |
| converge | 2010-25 | 13171 | -0.0013 ± 0.0057 (-0.2) | 0.0409 | -0.0422 ± 0.0058 | -0.0013 | +0.0037 |
| continue | 2010-15 | 4886 | +0.0142 ± 0.0096 (+1.5) | 0.0338 | -0.0195 ± 0.0097 | +0.0142 | -0.0074 |
| continue | 2016-21 | 4999 | -0.0105 ± 0.0093 (-1.1) | 0.0410 | -0.0515 ± 0.0093 | -0.0105 | +0.0008 |
| continue | 2022-25 | 3286 | +0.0150 ± 0.0115 (+1.3) | 0.0514 | -0.0364 ± 0.0115 | +0.0150 | -0.0029 |
| continue | 2010-25 | 13171 | +0.0050 ± 0.0058 (+0.9) | 0.0409 | -0.0359 ± 0.0058 | +0.0050 | -0.0032 |

| seed | trades | converge gross R (z) | continue gross R (z) | sides passing the 2010-25 rule |
|---|---|---|---|---|
| 0 | 1331 | -0.012 (-0.7) | +0.006 (+0.3) | none |
| 1 | 1319 | -0.006 (-0.4) | +0.006 (+0.3) | none |
| 2 | 1295 | -0.015 (-0.8) | +0.026 (+1.4) | none |
| 3 | 1294 | -0.016 (-0.9) | +0.022 (+1.1) | none |
| 4 | 1333 | +0.008 (+0.4) | -0.005 (-0.3) | none |
| 5 | 1355 | +0.023 (+1.3) | -0.023 (-1.3) | none |
| 6 | 1320 | +0.002 (+0.1) | -0.013 (-0.7) | none |
| 7 | 1332 | +0.008 (+0.5) | -0.001 (-0.0) | none |
| 8 | 1297 | -0.006 (-0.3) | +0.022 (+1.2) | none |
| 9 | 1295 | -0.000 (-0.0) | +0.013 (+0.7) | none |

**NULL VERDICT: OK — both sides read zero before costs and minus their own cost after, and no walk passes.**
