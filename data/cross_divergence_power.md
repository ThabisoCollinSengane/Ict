# P128 PLANTED EFFECT — 15% of the stretch is given back by 16:00 ET

**The spreads are ASSUMPTIONS (EURGBP 1.5 pips, AUDNZD 2.0 pips round trip), not checked against the trader's Exness account.** Plus 0.5 pip entry slippage and 0.5 more when stopped.

Plain random walks, same seeds as the null, with a steady drift from entry to 16:00 ET on each triggered day that returns 15% of the gap in BOTH the cross and the two dollar pairs. `lift` = planted minus the same walk without the plant. Found = CONVERGE after costs is above zero by 2 SE over 2010-25. The check passes if at least 9 of 10 walks are found, the pooled lift is positive for CONVERGE and negative for CONTINUE, and CONTINUE never passes. Fixed before the first run.

| seed | trades | converge net R ± SE (z) | lift gross R | continue net R (z) | found | clears rule 1 | clears every 2010-25 rule |
|---|---|---|---|---|---|---|---|
| 0 | 1382 | +0.088 ± 0.018 (+4.9) | +0.140 | -0.173 (-10.0) | yes | no | no |
| 1 | 1357 | +0.091 ± 0.018 (+5.0) | +0.139 | -0.168 (-9.7) | yes | no | no |
| 2 | 1337 | +0.087 ± 0.019 (+4.5) | +0.141 | -0.155 (-8.3) | yes | yes | yes |
| 3 | 1357 | +0.083 ± 0.018 (+4.5) | +0.140 | -0.152 (-8.3) | yes | yes | no |
| 4 | 1372 | +0.099 ± 0.019 (+5.2) | +0.132 | -0.168 (-9.6) | yes | yes | yes |
| 5 | 1398 | +0.122 ± 0.018 (+6.8) | +0.140 | -0.198 (-12.0) | yes | no | no |
| 6 | 1360 | +0.104 ± 0.018 (+5.9) | +0.142 | -0.188 (-11.3) | yes | yes | yes |
| 7 | 1377 | +0.116 ± 0.019 (+6.2) | +0.138 | -0.186 (-10.7) | yes | no | no |
| 8 | 1345 | +0.093 ± 0.019 (+5.0) | +0.143 | -0.155 (-8.9) | yes | no | no |
| 9 | 1346 | +0.100 ± 0.018 (+5.5) | +0.139 | -0.167 (-9.7) | yes | yes | yes |

| pooled | side | gross R, no plant | gross R ± SE, planted | lift | net R ± SE, planted |
|---|---|---|---|---|---|
| 2010-15 | converge | -0.0054 | +0.1325 ± 0.0097 | +0.1379 | +0.0990 ± 0.0097 |
| 2016-21 | converge | +0.0102 | +0.1527 ± 0.0093 | +0.1426 | +0.1122 ± 0.0093 |
| 2022-25 | converge | -0.0093 | +0.1275 ± 0.0114 | +0.1367 | +0.0764 ± 0.0115 |
| 2010-25 | converge | -0.0005 | +0.1389 ± 0.0058 | +0.1394 | +0.0984 ± 0.0058 |
| 2010-15 | continue | +0.0140 | -0.1236 ± 0.0092 | -0.1376 | -0.1576 ± 0.0092 |
| 2016-21 | continue | -0.0102 | -0.1439 ± 0.0087 | -0.1337 | -0.1851 ± 0.0087 |
| 2022-25 | continue | +0.0183 | -0.1181 ± 0.0109 | -0.1364 | -0.1700 ± 0.0110 |
| 2010-25 | continue | +0.0059 | -0.1299 ± 0.0055 | -0.1358 | -0.1712 ± 0.0055 |

Found in 10 of 10 walks; rule 1 cleared in 5 of 10 (spec section 7 expects ~80%); every 2010-25 rule cleared in 4 of 10. The lift is below 0.15R because a trade that is stopped before 16:00 collects only part of the give-back.

**PLANTED-EFFECT VERDICT: OK — the study finds it.**
