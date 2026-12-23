"""P128 — when EURUSD and GBPUSD (or AUDUSD and NZDUSD) pull apart, does the gap close?

Spec: research/specs/P128_cross_divergence.md (APPROVED 2026-12-23, as written). Pure price,
HistData M1 (bid, fixed EST -> UTC). The gap is read from the two DOLLAR pairs, the trade is one
position in the CROSS (EURGBP / AUDNZD).

  check     every 15 min 03:00-05:00 and 07:00-10:00 New York time (22 checks a weekday)
  gap D     % move of the first pair minus % move of the second since 00:00 UTC, from the last M1
            bars that CLOSED at or before the check
  normal U  root-mean-square of D at the same clock time over the previous 60 weekdays (not today)
  trigger   |D| / U >= 2.0, first trigger only: one trade per cross per day
  entry     OPEN of the first cross M1 bar starting at or after the check
  1R        the stretch = |D| in pips of the cross; stop one stretch away; out at the 16:00 ET open
  sides     CONVERGE (against the gap) and CONTINUE (with it): same entry, stop distance and exit
  costs     ASSUMED spread 1.5 pips EURGBP / 2.0 pips AUDNZD + 0.5 entry slip + 0.5 more if stopped

Modes:  --selftest | --counts | --null | --power | (none) = the 2010-25 run
2026 IS THE HOLDOUT. No 2026 file is opened unless --holdout-2026 is given, and even then the
2010-25 run is scored first and 2026 is opened only for a side that passed every 2010-25 rule.
The real run refuses to score anything unless --null and --power passed with this exact file.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dollar_read_study as drs          # noqa: E402  (cl_mean: day-clustered SE)
from clock_vol_study import stylized_profile   # noqa: E402  (clock-time volatility shape)

ROOT = drs.ROOT
OUTDIR = os.path.join(ROOT, "data")
NY = drs.NY
PIP = 0.0001
CROSSES = {"EURGBP": ("EURUSD", "GBPUSD"), "AUDNZD": ("AUDUSD", "NZDUSD")}
SPREAD = {"EURGBP": 1.5, "AUDNZD": 2.0}          # ASSUMPTIONS, not the trader's account
SLIP_ENTRY = 0.5                                 # = config.SLIPPAGE_PIPS (pinned by the selftest)
SLIP_STOP = 0.5
THRESH = 2.0
U_DAYS = 60
U_MIN = 54                                       # 90% of the 60 weekdays must have a reading
FRESH_MIN = 5
MISMATCH_PIPS = 10.0
PLACEBO_LO, PLACEBO_HI = 0.5, 1.0
COIN_SEEDS = 500
SLOTS = list(range(3 * 60, 5 * 60 + 1, 15)) + list(range(7 * 60, 10 * 60 + 1, 15))     # ET minutes
EXIT_ET = 16 * 60
YEARS = list(range(2010, 2026))
HOLDOUT = 2026
PERIODS = [("2010-15", 2010, 2015), ("2016-21", 2016, 2021), ("2022-25", 2022, 2025)]
ALL = "2010-25"
SIDES = ("converge", "continue")
SHOCKS = [("2015-01-15", "2015-01-30"), ("2016-06-23", "2016-07-08"), ("2016-10-07", "2016-10-07"),
          ("2020-03-09", "2020-03-31"), ("2022-09-22", "2022-10-14")]
COVER_MIN = 0.90
MAX_LOST_YEARS = 2
SEEDS = list(range(10))                          # random-walk seeds, fixed before any run
PLANT = 0.15
COST_NOTE = ("**The spreads are ASSUMPTIONS (EURGBP 1.5 pips, AUDNZD 2.0 pips round trip), not checked "
             "against the trader's Exness account.** Plus 0.5 pip entry slippage and 0.5 more when stopped.")


def period_of(y):
    for nm, a, b in PERIODS:
        if a <= y <= b:
            return nm
    return str(y)


# ─────────────────────────────── loading ───────────────────────────────

def load_sym(sym, years, data=None, unlock_2026=False, ohlc=True):
    """M1 bars as arrays, t = bar START in UTC minutes. Files are named year by year (never
    globbed), so a 2026 file in the folder is not opened by accident."""
    import numpy as np
    import pandas as pd
    if any(y >= HOLDOUT for y in years) and not unlock_2026:
        raise RuntimeError("2026 is the holdout: not unlocked")
    data = data or drs.DATA
    parts = []
    for y in years:
        for f in sorted(glob.glob(os.path.join(data, f"{sym}_{y}.csv")) +
                        glob.glob(os.path.join(data, f"{sym}_{y}_??.csv"))):
            d = pd.read_csv(f, sep=";", header=None, names=["dt", "o", "h", "l", "c", "v"],
                            usecols=[0, 1, 2, 3, 4], dtype={"dt": str})
            tt = pd.to_datetime(d["dt"], format="%Y%m%d %H%M%S").values.astype("datetime64[m]").astype("int64")
            parts.append((tt + 300, *(d[k].values.astype(float) for k in "ohlc")))   # fixed EST -> UTC
    if not parts:
        return None
    t = np.concatenate([p[0] for p in parts])
    cols = [np.concatenate([p[k] for p in parts]) for k in range(1, 5)]
    _, u = np.unique(t, return_index=True)                    # sorted, duplicates dropped
    hi = int(np.datetime64(f"{max(years) + 1}-01-01", "m").astype("int64"))
    u = u[t[u] < hi]
    out = {"t": t[u], "c": cols[3][u]}
    if ohlc:
        out.update(o=cols[0][u], h=cols[1][u], l=cols[2][u])
    return out


def load_cross(cross, years, data=None, unlock_2026=False):
    a, b = CROSSES[cross]
    got = {"x": load_sym(cross, years, data, unlock_2026),
           "a": load_sym(a, years, data, unlock_2026, ohlc=False),
           "b": load_sym(b, years, data, unlock_2026, ohlc=False)}
    empty = _empty()
    for k in got:
        if got[k] is None:
            print(f"  {cross}: NO FILE for {dict(x=cross, a=a, b=b)[k]}", flush=True)
            got[k] = empty
    return got


def _empty():
    import numpy as np
    z = np.array([], dtype=float)
    return {"t": np.array([], dtype="int64"), "o": z, "h": z, "l": z, "c": z}


# ─────────────────────────────── clock ───────────────────────────────

def clock(years):
    """Weekdays of `years`; check times T [day, slot], 00:00 UTC and 16:00 ET, all in UTC minutes."""
    import numpy as np
    import pandas as pd
    d = pd.date_range(f"{min(years)}-01-01", f"{max(years)}-12-31", freq="D")
    d = d[d.dayofweek < 5]

    def utc(mins):
        x = (d + pd.Timedelta(minutes=mins)).tz_localize(NY).tz_convert("UTC").tz_localize(None)
        return x.values.astype("datetime64[m]").astype("int64")
    T = np.stack([utc(m) for m in SLOTS], axis=1)
    return dict(dates=d, dnum=d.values.astype("datetime64[D]").astype("int64"),
                year=np.asarray(d.year), dow=np.asarray(d.dayofweek),
                T=T, T0=d.values.astype("datetime64[m]").astype("int64"), X=utc(EXIT_ET))


def last_closed(t, T):
    """Index of the last bar CLOSED at or before minute T (bar start + 1 <= T), and whether it
    started within the last 5 minutes. The bar that starts at T is still forming: never read."""
    import numpy as np
    i = np.searchsorted(t, T, side="left") - 1
    if not len(t):
        return i, np.zeros(np.shape(T), dtype=bool)
    return i, (i >= 0) & (t[np.maximum(i, 0)] >= T - FRESH_MIN)


# ─────────────────────────────── signal ───────────────────────────────

ST = ["ok", "no 00:00 UTC price", "a series is stale (> 5 min)", "cross vs implied > 10 pips",
      "no cross bar to enter on"]


def features(S, K, drop_years=()):
    """D [day, slot] and a status per check. Nothing here looks past the check except the entry-bar
    existence test (an order that finds no quote within 5 minutes is not a trade)."""
    import numpy as np
    T, T0 = K["T"], K["T0"]
    st = np.zeros(T.shape, dtype=int)

    def take(s, i):
        return s["c"][np.maximum(i, 0)] if len(s["c"]) else np.full(np.shape(i), np.nan)
    ra, oka = last_closed(S["a"]["t"], T0)
    rb, okb = last_closed(S["b"]["t"], T0)
    ia, fa = last_closed(S["a"]["t"], T)
    ib, fb = last_closed(S["b"]["t"], T)
    ix, fx = last_closed(S["x"]["t"], T)
    pa, pb, px = take(S["a"], ia), take(S["b"], ib), take(S["x"], ix)
    D = (pa / take(S["a"], ra)[:, None] - 1.0) - (pb / take(S["b"], rb)[:, None] - 1.0)
    mis = np.abs(px - pa / pb) / PIP
    tx = S["x"]["t"]
    ent = np.searchsorted(tx, T, side="left")
    has = np.zeros(T.shape, dtype=bool)
    if len(tx):
        has = (ent < len(tx)) & (tx[np.minimum(ent, len(tx) - 1)] < T + FRESH_MIN)
    st[~has] = 4
    st[mis > MISMATCH_PIPS] = 3
    st[~(fa & fb & fx)] = 2
    st[~(oka & okb)] = 1
    ok = st == 0
    usable_day = ok.mean(axis=1) >= COVER_MIN            # weekday counts if >= 90% of its 22 checks do
    D = np.where(ok, D, np.nan)
    if len(drop_years):
        D[np.isin(K["year"], list(drop_years))] = np.nan
    return dict(D=D, st=st, ent=ent, usable=usable_day)


def normal_size(D):
    """RMS of D over the previous 60 weekday rows, same slot, today excluded; needs 54 readings."""
    import numpy as np
    sq = np.where(np.isnan(D), 0.0, D) ** 2
    n = (~np.isnan(D)).astype(float)
    cs = np.vstack([np.zeros((1, D.shape[1])), np.cumsum(sq, axis=0)])
    cn = np.vstack([np.zeros((1, D.shape[1])), np.cumsum(n, axis=0)])
    U = np.full(D.shape, np.nan)
    for i in range(U_DAYS, len(D)):
        cnt = cn[i] - cn[i - U_DAYS]
        with np.errstate(invalid="ignore", divide="ignore"):
            U[i] = np.where(cnt >= U_MIN, np.sqrt((cs[i] - cs[i - U_DAYS]) / cnt), np.nan)
    return U


def simulate(x, ie, side, dist, X):
    """One position in the cross: in at the open of bar ie, stop `dist` (price) away, out at the
    16:00 ET open X. A bar that opens beyond the stop fills at that open. Returns (pips, stopped,
    exit minute). No 16:00 bar (early close / thin minute) -> the last close before 16:00."""
    import numpy as np
    t, o = x["t"], x["o"]
    ix = int(np.searchsorted(t, X, side="left"))
    e = o[ie]
    sl = e - side * dist
    hit = (x["l"][ie:ix] <= sl) if side > 0 else (x["h"][ie:ix] >= sl)
    j = int(np.argmax(hit)) if len(hit) else 0
    if len(hit) and hit[j]:
        j += ie
        px = min(sl, o[j]) if side > 0 else max(sl, o[j])
        return side * (px - e) / PIP, True, int(t[j])
    if ix < len(t) and t[ix] == X:
        px = o[ix]
        return side * (px - e) / PIP, bool(side * (px - sl) < 0), int(X)     # opened beyond the stop
    return side * (x["c"][ix - 1] - e) / PIP, False, int(t[ix - 1])


def build(cross, S, K, drop_years=(), F=None, score=True):
    """The trade table of one cross. score=False stops before any outcome is computed (--counts)."""
    import numpy as np
    import pandas as pd
    F = F or features(S, K, drop_years)
    D, x = F["D"], S["x"]
    U = normal_size(D)
    with np.errstate(invalid="ignore"):
        ratio = np.abs(D) / U
        trig = ratio >= THRESH
        plain = (ratio >= PLACEBO_LO) & (ratio <= PLACEBO_HI)
    rows = []
    for i in np.nonzero(trig.any(axis=1))[0]:
        s = int(np.argmax(trig[i]))                                  # first trigger only
        ie = int(F["ent"][i, s])
        sg = 1 if D[i, s] > 0 else -1                                # +1 = the cross has gone up
        e = x["o"][ie]
        dist = abs(D[i, s]) * e
        r = dict(cross=cross, date=K["dates"][i], year=int(K["year"][i]), dnum=int(K["dnum"][i]),
                 week=int(K["dnum"][i] - K["dow"][i]), slot=SLOTS[s], T=int(K["T"][i, s]),
                 entry_min=int(x["t"][ie]), gap=float(D[i, s]), U=float(U[i, s]),
                 ratio=float(ratio[i, s]), sign=sg, entry=float(e), stretch=float(dist / PIP))
        if score:
            back = np.nonzero(plain[:i, s])[0]
            p = int(back[-1]) if len(back) else -1
            r["placebo_dnum"] = int(K["dnum"][p]) if p >= 0 else -1
            for nm, d in (("converge", -1), ("continue", 1)):
                pips, stopped, xm = simulate(x, ie, d * sg, dist, int(K["X"][i]))
                _book(r, nm, cross, pips, stopped, r["stretch"])
                r[f"{nm}_exit_min"] = xm
                r[f"{nm}_exit_mis"] = _implied_gap(S, xm)
                if p >= 0:
                    pe = int(F["ent"][p, s])
                    pd_ = ratio[i, s] * U[p, s] * x["o"][pe]          # same number of U away
                    psg = 1 if D[p, s] > 0 else -1
                    pp, pst, _ = simulate(x, pe, d * psg, pd_, int(K["X"][p]))
                    _book(r, f"pl_{nm}", cross, pp, pst, pd_ / PIP)
                else:
                    for k in ("gross_p", "net_p", "gross", "net", "net2"):
                        r[f"pl_{nm}_{k}"] = float("nan")
        rows.append(r)
    return pd.DataFrame(rows), U


def _book(r, nm, cross, pips, stopped, risk):
    cost = SPREAD[cross] + SLIP_ENTRY + (SLIP_STOP if stopped else 0.0)
    r[f"{nm}_stopped"] = bool(stopped)
    r[f"{nm}_gross_p"] = pips
    r[f"{nm}_net_p"] = pips - cost
    r[f"{nm}_gross"] = pips / risk
    r[f"{nm}_net"] = (pips - cost) / risk
    r[f"{nm}_net2"] = (pips - cost - SPREAD[cross]) / risk            # double spread


def _implied_gap(S, m):
    """Cross close minus pair-implied price (pips) at the exit minute: a bad-tick diagnostic."""
    import numpy as np
    v = []
    for k in "abx":
        i = int(np.searchsorted(S[k]["t"], m, side="right")) - 1
        if i < 0 or S[k]["t"][i] < m - FRESH_MIN:
            return float("nan")
        v.append(S[k]["c"][i])
    return (v[2] - v[0] / v[1]) / PIP


# ─────────────────────────────── statistics ───────────────────────────────

def mse(v, *groups):
    """Mean and the LARGEST of the clustered SEs over the given groupings (day, week, ...)."""
    import numpy as np
    v = np.asarray(v, dtype=float)
    m, s = float("nan"), []
    for g in groups:
        m, se = drs.cl_mean(v, np.asarray(g))
        s.append(se)
    return float(m), float(max(s))


def pf(v):
    import numpy as np
    v = np.asarray(v, dtype=float)
    v = v[~np.isnan(v)]
    if not len(v):
        return float("nan")
    g, b = v[v > 0].sum(), -v[v < 0].sum()
    return float(g / b) if b > 0 else float("inf")


def shock_mask(dnum):
    import numpy as np
    m = np.zeros(len(dnum), dtype=bool)
    for a, b in SHOCKS:
        lo, hi = (int(np.datetime64(z, "D").astype("int64")) for z in (a, b))
        m |= (dnum >= lo) & (dnum <= hi)
    return m


def coin(T):
    """500 seeded coins per trade. Returns the per-trade average over the coins and the matrix of
    choices (True = converge)."""
    import numpy as np
    pick = np.random.default_rng(128).random((COIN_SEEDS, len(T))) < 0.5
    a, b = T["converge_net"].values, T["continue_net"].values
    return np.where(pick, a, b).mean(axis=0), pick


def cell(T, side, cavg=None, pick=None, m=None):
    import numpy as np
    m = np.ones(len(T), dtype=bool) if m is None else m
    t = T[m]
    n = len(t)
    if n == 0:
        return dict(n=0)
    v = t[f"{side}_net"].values
    day, wk = t["dnum"].values, t["week"].values
    net, se = mse(v, day, wk)
    gr, gse = mse(t[f"{side}_gross"].values, day, wk)
    out = dict(n=n, days=int(len(np.unique(day))), win=float((v > 0).mean() * 100),
               stopped=float(t[f"{side}_stopped"].mean() * 100), stretch=float(t["stretch"].mean()),
               gross_p=float(t[f"{side}_gross_p"].mean()), net_p=float(t[f"{side}_net_p"].mean()),
               gross=gr, gross_se=gse, cost=gr - net, net=net, se=se, pf=pf(v),
               net2=float(t[f"{side}_net2"].mean()))
    srt = np.sort(v)
    out["minus3best"] = float(srt[:-3].mean()) if n > 3 else float("nan")
    out["minus3worst"] = float(srt[3:].mean()) if n > 3 else float("nan")
    if cavg is not None:
        c = cavg[m]
        dm, dse = mse(v - c, day, wk)
        ch = np.where(pick[:, m], t["converge_net"].values, t["continue_net"].values).mean(axis=1)
        out.update(coin=float(c.mean()), d_coin=dm, d_coin_se=max(dse, float(ch.std(ddof=1))),
                   coin_beat=float((net > ch).mean() * 100))
        p = t[f"pl_{side}_net"].values
        ok = ~np.isnan(p)
        if ok.any():
            pm, pse = mse((v - p)[ok], day[ok], wk[ok], t["placebo_dnum"].values[ok])
            out.update(plac=float(p[ok].mean()), n_plac=int(ok.sum()), d_plac=pm, d_plac_se=pse)
    return out


def evaluate(T):
    """Every number the 2010-25 pass rule reads, per side."""
    import numpy as np
    cavg, pick = coin(T)
    yr, dn = T["year"].values, T["dnum"].values
    R = {}
    for side in SIDES:
        d = {nm: cell(T, side, cavg, pick, (yr >= a) & (yr <= b)) for nm, a, b in PERIODS}
        d[ALL] = cell(T, side, cavg, pick)
        d["cross"] = {c: cell(T, side, cavg, pick, T["cross"].values == c) for c in CROSSES}
        d["no_shocks"] = cell(T, side, cavg, pick, ~shock_mask(dn))
        d["years"] = {int(y): cell(T, side, cavg, pick, yr == y) for y in YEARS}
        R[side] = d
    return R


def rules(d):
    """The pre-registered 2010-25 rules (spec section 5) for one side -> [(name, passed)]."""
    def ge(m, se):
        return bool(m > 0 and m >= 2 * se)
    nan = float("nan")
    out = []
    for nm, _, _ in PERIODS:
        c = d[nm]
        out.append((f"1 avg R > 0 by 2 SE, {nm}", ge(c.get("net", nan), c.get("se", nan))))
    for nm, _, _ in PERIODS:
        out.append((f"2 PF >= 1.3, {nm}", bool(d[nm].get("pf", nan) >= 1.3)))
    for k, w in (("coin", "coin flip"), ("plac", "ordinary-gap placebo")):
        for nm, _, _ in PERIODS:
            out.append((f"3 better than {w}, {nm}", bool(d[nm].get(f"d_{k}", nan) > 0)))
        out.append((f"3 better than {w} by 2 SE, {ALL}",
                    ge(d[ALL].get(f"d_{k}", nan), d[ALL].get(f"d_{k}_se", nan))))
    for c in CROSSES:
        out.append((f"4 {c} alone above zero, {ALL}", bool(d["cross"][c].get("net", nan) > 0)))
    for nm, _, _ in PERIODS:
        out.append((f"5a above zero without 3 best trades, {nm}", bool(d[nm].get("minus3best", nan) > 0)))
    ns = d["no_shocks"]
    out.append((f"5b 2 SE above zero without the shock dates, {ALL}", ge(ns.get("net", nan), ns.get("se", nan))))
    k = sum(1 for y in YEARS if d["years"][y].get("net", nan) > 0)
    out.append((f"5c above zero in >= 11 of 16 years (got {k})", k >= 11))
    return out


def passed(R):
    return [s for s in SIDES if all(ok for _, ok in rules(R[s]))]


# ─────────────────────────────── coverage and counts ───────────────────────────────

def coverage(feats, K):
    """{cross: {year: (usable weekdays, weekdays)}}, dropped cross-years, and the stop message."""
    cov, drop = {}, {c: [] for c in feats}
    for c, F in feats.items():
        cov[c] = {}
        for y in sorted(set(K["year"].tolist())):
            m = K["year"] == y
            u, n = int(F["usable"][m].sum()), int(m.sum())
            cov[c][y] = (u, n)
            if u / n < COVER_MIN:
                drop[c].append(y)
    stop = []
    for c in feats:
        for nm, a, b in PERIODS:
            lost = [y for y in drop[c] if a <= y <= b]
            if len(lost) > MAX_LOST_YEARS:
                stop.append(f"{c} loses {len(lost)} years in {nm} ({', '.join(map(str, lost))})")
    return cov, drop, stop


def coverage_md(cov, drop, stop, feats, K):
    import numpy as np
    L = ["## 1. Coverage (read before anything else)", "",
         "Usable weekday = a price at 00:00 UTC and at least 20 of the 22 checks with all three series fresh, "
         "the cross within 10 pips of the pair-implied price, and a cross bar to enter on. A cross-year under "
         "90% is dropped (its days are used for nothing); more than two dropped years of either cross in a long "
         "period stops the study.", "",
         "| year | " + " | ".join(cov) + " |", "|---|" + "---|" * len(cov)]
    for y in sorted(next(iter(cov.values()))):
        L.append(f"| {y} | " + " | ".join(
            f"{cov[c][y][0]}/{cov[c][y][1]} ({cov[c][y][0] / cov[c][y][1] * 100:.1f}%)" +
            (" **DROPPED**" if y in drop[c] else "") for c in cov) + " |")
    L += ["", "| check status | " + " | ".join(cov) + " |", "|---|" + "---|" * len(cov)]
    for k, nm in enumerate(ST):
        L.append(f"| {nm} | " + " | ".join(
            f"{int((feats[c]['st'] == k).sum())} ({(feats[c]['st'] == k).mean() * 100:.2f}%)" for c in cov) + " |")
    L += ["", "Dropped cross-years: " + ("; ".join(f"{c} {', '.join(map(str, v))}" for c, v in drop.items() if v)
                                         or "none") + ".", ""]
    if stop:
        L += ["**COVERAGE RULE FAILED — STUDY STOPPED. " + "; ".join(stop) +
              ". No trade was scored and no result was read. Return to the trader (spec section 10).**", ""]
    else:
        L += ["**Coverage rule: OK.**", ""]
    return "\n".join(L)


def counts_md(T, K):
    L = ["## 2. Trade counts, stretch and cost (before any profit figure)", "", COST_NOTE, "",
         "Cost in R assumes no stop; a stopped trade pays 0.5 pip more.", "",
         "| period | cross | trades | % of weekdays | mean / median stretch (pips) | cost (R), mean |",
         "|---|---|---|---|---|---|"]
    for nm, a, b in PERIODS + [(ALL, 2010, 2025)]:
        wd = int(((K["year"] >= a) & (K["year"] <= b)).sum())
        for c in list(CROSSES) + ["both"]:
            t = T[(T["year"] >= a) & (T["year"] <= b) & ((T["cross"] == c) | (c == "both"))]
            if not len(t):
                L.append(f"| {nm} | {c} | 0 | — | — | — |")
                continue
            cost = ((t["cross"].map(SPREAD) + SLIP_ENTRY) / t["stretch"]).mean()
            L.append(f"| {nm} | {c} | {len(t)} | {len(t) / wd / (2 if c == 'both' else 1) * 100:.1f}% | "
                     f"{t['stretch'].mean():.1f} / {t['stretch'].median():.1f} | {cost:.3f} |")
    L += ["", f"Session split: London {int((T['slot'] <= 300).sum())}, New York {int((T['slot'] > 300).sum())}. "
              f"The first {U_DAYS} weekdays of 2010 are warm-up for U. 2026: not loaded, not read.", ""]
    return "\n".join(L)


# ─────────────────────────────── report ───────────────────────────────

def f(v, d=3, plus=True):
    if v is None or v != v:
        return "—"
    return f"{v:+.{d}f}" if plus else f"{v:.{d}f}"


def table(R, side, null=None):
    L = [f"### {side.upper()}", "",
         "| period | trades / days | win % | stopped % | gross pips | net pips | gross R ± SE | cost R | "
         "**net R ± SE** (z) | PF | coin net R | vs coin ± SE | placebo net R | vs placebo ± SE | "
         "null plain net R ± SE | null noise net R ± SE |", "|" + "---|" * 16]
    for nm in [p[0] for p in PERIODS] + [ALL]:
        c = R[side][nm]
        if not c.get("n"):
            L.append(f"| {nm} | 0 |" + " — |" * 14)
            continue
        nn = []
        for k in ("plain", "noise"):
            z = ((null or {}).get(k) or {}).get(side, {}).get(nm)
            nn.append(f"{f(z['net'])} ± {z['se']:.3f}" if z else "—")
        L.append(f"| {nm} | {c['n']} / {c['days']} | {c['win']:.1f} | {c['stopped']:.1f} | {f(c['gross_p'], 2)} | "
                 f"{f(c['net_p'], 2)} | {f(c['gross'])} ± {c['gross_se']:.3f} | {c['cost']:.3f} | "
                 f"**{f(c['net'])} ± {c['se']:.3f}** ({c['net'] / c['se']:+.1f}) | {c['pf']:.2f} | {f(c.get('coin'))} | "
                 f"{f(c.get('d_coin'))} ± {f(c.get('d_coin_se'), 3, False)} | {f(c.get('plac'))} | "
                 f"{f(c.get('d_plac'))} ± {f(c.get('d_plac_se'), 3, False)} | {nn[0]} | {nn[1]} |")
    return L + [""]


def rules_md(R):
    L = ["## 4. Pass rule, 2010-25 stage (fixed in the spec before any result)", "",
         "| rule | CONVERGE | CONTINUE |", "|---|---|---|"]
    a, b = rules(R["converge"]), rules(R["continue"])
    for (na, oa), (nb, ob) in zip(a, b):
        nm = na if na == nb else na.split(" (got")[0]
        x = [("pass" if o else "FAIL") + (n[n.index(" (got"):] if " (got" in n else "")
             for n, o in ((na, oa), (nb, ob))]
        L.append(f"| {nm} | {x[0]} | {x[1]} |")
    v = []
    for s in SIDES:
        bad = [n for n, o in rules(R[s]) if not o]
        v.append(f"{s.upper()} " + ("PASSES the 2010-25 stage" if not bad else f"FAILS ({len(bad)} rules)"))
    L += ["", "**VERDICT (2010-25): " + "; ".join(v) + ".** " +
          ("2026 stays unread." if not passed(R) else
           "2026 has NOT been read; a pass still needs above zero and PF > 1.0 there."), ""]
    return L


def extras_md(T, R):
    import numpy as np
    L = ["## 5. Reported only — never pass cells", ""]
    cavg, pick = coin(T)
    yr, slot = T["year"].values, T["slot"].values
    cuts = [(c, T["cross"].values == c) for c in CROSSES] + \
           [("London (03:00-05:00)", slot <= 300), ("New York (07:00-10:00)", slot > 300),
            ("without 08:30 and 10:00 entries", ~np.isin(slot, [510, 600])),
            ("without the shock dates", ~shock_mask(T["dnum"].values))]
    for side in SIDES:
        L += [f"### {side.upper()} — net R ± SE (trades)", "",
              "| cut | " + " | ".join(p[0] for p in PERIODS) + f" | {ALL} |", "|---|---|---|---|---|"]
        for nm, m in cuts:
            row = [nm]
            for _, a, b in PERIODS + [(ALL, 2010, 2025)]:
                c = cell(T, side, cavg, pick, m & (yr >= a) & (yr <= b))
                row.append(f"{f(c['net'])} ± {c['se']:.3f} ({c['n']})" if c["n"] else "—")
            L.append("| " + " | ".join(row) + " |")
        for nm, k in (("double spread (3.0 / 4.0 pips)", "net2"), ("without the 3 best trades", "minus3best"),
                      ("without the 3 WORST trades (cannot rescue)", "minus3worst")):
            L.append(f"| {nm} | " + " | ".join(f(R[side][p].get(k)) for p in [q[0] for q in PERIODS] + [ALL]) + " |")
        L.append("")
    L += ["### By year — net R (trades)", "", "| year | CONVERGE | CONTINUE |", "|---|---|---|"]
    for y in YEARS:
        L.append(f"| {y} | " + " | ".join(
            f"{f(R[s]['years'][y]['net'])} ({R[s]['years'][y]['n']})" if R[s]["years"][y]["n"] else "—"
            for s in SIDES) + " |")
    lag = (T["dnum"] - T["placebo_dnum"])[T["placebo_dnum"] >= 0]
    bad = {s: int((T[f"{s}_exit_mis"].abs() > MISMATCH_PIPS).sum()) for s in SIDES}
    late = int((T["entry_min"] > T["T"]).sum())
    L += ["", f"Placebo: {len(lag)} of {len(T)} trades have an earlier ordinary-gap day, median {lag.median():.0f} "
              f"calendar days back (max {lag.max():.0f}). Coin: converge beats {R['converge'][ALL]['coin_beat']:.0f}% and "
              f"continue {R['continue'][ALL]['coin_beat']:.0f}% of {COIN_SEEDS} coins over {ALL}.",
          f"Bad-tick check at exit (cross close vs pair-implied > 10 pips): converge {bad['converge']}, continue "
          f"{bad['continue']} trades. Entries later than the check minute (thin quotes): {late}.", ""]
    return L


def report(T, R, title, null=None, head=""):
    L = [f"# {title}", "", COST_NOTE, "",
         "R = the stretch (entry to stop). SE = the larger of day-clustered and week-clustered. A random walk earns 0 "
         "gross and minus the cost net, so the bar is not 50% wins. 2026 is the holdout: not loaded, not read here.",
         "", head, "## 3. Results", "",
         "coin = same entries, side by coin (500 seeds). placebo = nearest earlier day, same clock time, gap 0.5-1.0 U, "
         "same side rule, stop the same number of U away. null = this same code on random walks (10 seeds pooled).", ""]
    for s in SIDES:
        L += table(R, s, null)
    return "\n".join(L + rules_md(R) + extras_md(T, R))


# ─────────────────────────────── random walks ───────────────────────────────

# Calibrated to the spec's section 7 plan (trigger on 12-16% of cross-days; mean stretch ~72 / 63 / 48
# pips). Only the trigger rate and the stretch were looked at when choosing these, never an outcome.
NULL_MOVE = {"EURGBP": (44.0, 37.0, 29.0), "AUDNZD": (60.0, 49.0, 38.0)}      # typical daily move, pips
NULL_SD = {k: tuple(1.12 * x for x in v) for k, v in NULL_MOVE.items()}
VOL_OF_VOL = 0.05                       # daily step of the slow volatility multiplier
PROFILE_POWER = 0.25                    # softens P127's clock shape (at 1.0 the trigger rate is ~22%)
NULL_BASE = {"EURGBP": (1.12, 0.85), "AUDNZD": (0.72, 1.08)}          # first dollar pair, cross


def walk(cross, K, seed, noise=False, plant=None):
    """Random walks for the cross and its two dollar pairs, tied together (cross = pair1 / pair2),
    with a clock-time volatility shape and a slow day-to-day volatility multiplier. Bar highs / lows
    are exact Brownian-bridge extremes (P127: a stepped walk overshoots levels and fakes an edge).
    noise = an independent +-0.2-0.5 pip quote shift on every M1 bar of every series.
    plant = {day index: (start minute, log drift)} spread evenly up to 16:00 ET."""
    import numpy as np
    r = np.random.default_rng([1280, seed, list(CROSSES).index(cross)])
    nd = len(K["T0"])
    M = 1280                                                    # 23:50 UTC the evening before .. 21:10 UTC
    t = K["T0"][:, None] - 10 + np.arange(M)[None, :]
    mod = (t - (K["X"][:, None] - EXIT_ET)) % 1440
    prof = stylized_profile() ** PROFILE_POWER
    prof = prof / math.sqrt((prof ** 2).sum())
    lm = np.zeros(nd)
    e = r.normal(0, VOL_OF_VOL, nd)
    for i in range(1, nd):
        lm[i] = 0.95 * lm[i - 1] + e[i]
    pb0, xb = NULL_BASE[cross]
    sd = np.array([NULL_SD[cross][[p[0] for p in PERIODS].index(period_of(y))] if y in YEARS
                   else NULL_SD[cross][-1] for y in K["year"]]) * PIP / xb
    sig = prof[mod] * (sd * np.exp(lm))[:, None]
    z = r.normal(size=t.shape) * sig
    u1, u2 = r.uniform(1e-12, 1, t.shape), r.uniform(1e-12, 1, t.shape)
    com = r.normal(size=t.shape) * prof[mod] * 0.005             # the dollar's own move, in both pairs
    if plant:
        for i, (m0, d) in plant.items():
            a, b = m0 - int(t[i, 0]), int(K["X"][i] - t[i, 0])
            z[i, a:b] += d / (b - a)
    hi = (z + np.sqrt(z * z - 2 * sig * sig * np.log(u1))) / 2
    lo = (z - np.sqrt(z * z - 2 * sig * sig * np.log(u2))) / 2
    del u1, u2, sig
    first = np.r_[True, K["year"][1:] != K["year"][:-1]]          # level reset each January
    def cum(w):
        s = np.cumsum(w.ravel()).reshape(w.shape)
        base = np.maximum.accumulate(np.where(first, np.arange(nd), 0))
        return s - (s[base, 0] - w[base, 0])[:, None]
    X1 = cum(z)
    X0 = X1 - z
    C1 = cum(com)
    ser = {"x": dict(o=xb * np.exp(X0), h=xb * np.exp(X0 + hi), l=xb * np.exp(X0 + lo), c=xb * np.exp(X1)),
           "a": dict(c=pb0 * np.exp(C1 + X1 / 2)), "b": dict(c=pb0 / xb * np.exp(C1 - X1 / 2))}
    del X0, X1, C1, hi, lo, z, com
    for k, miss in (("x", 0.02), ("a", 0.005), ("b", 0.005)):     # thin minutes, as in real files
        q = r.uniform(0.2, 0.5, t.shape) * r.choice([-1.0, 1.0], t.shape) * PIP
        keep = r.random(t.shape) >= miss
        for c in ser[k]:
            ser[k][c] = (ser[k][c] + (q if noise else 0.0))[keep]
        ser[k]["t"] = t[keep]
    return ser


def walk_trades(seed, noise, K, plant=0.0):
    """Both crosses for one seed through the real code path. plant > 0: a first pass finds the
    triggers, a second pass (same random numbers) gives `plant` of each stretch back by 16:00 ET."""
    import pandas as pd
    out = []
    for c in CROSSES:
        S = walk(c, K, seed, noise)
        T, _ = build(c, S, K, score=not plant)
        if plant:
            idx = {int(d): i for i, d in enumerate(K["dnum"])}
            P = {idx[r.dnum]: (r.entry_min, -plant * r.gap) for r in T.itertuples()}
            S = walk(c, K, seed, noise, P)
            T, _ = build(c, S, K)
        out.append(T)
        del S
    T = pd.concat(out, ignore_index=True)
    T["seed"] = seed
    return T


def pool(Ts):
    """Pool seeds, keeping their clusters apart."""
    import pandas as pd
    A = []
    for T in Ts:
        T = T.copy()
        for k in ("dnum", "week", "placebo_dnum"):
            T[k + "_c"] = T[k] + 10 ** 6 * (T["seed"] + 1)
        A.append(T)
    return pd.concat(A, ignore_index=True)


def pooled_cells(P):
    out = {}
    for s in SIDES:
        out[s] = {}
        for nm, a, b in PERIODS + [(ALL, 2010, 2025)]:
            t = P[(P["year"] >= a) & (P["year"] <= b)]
            g = (t["dnum_c"].values, t["week_c"].values)
            net, se = mse(t[f"{s}_net"].values, *g)
            gr, gse = mse(t[f"{s}_gross"].values, *g)
            out[s][nm] = dict(n=int(len(t)), net=net, se=se, gross=gr, gross_se=gse, cost=gr - net,
                              plac=float(t[f"pl_{s}_gross"].mean()))
    return out


def fingerprint():
    with open(os.path.abspath(__file__), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def checks_path(out):
    return os.path.join(out, "cross_divergence_checks.json")


def save_check(out, key, val):
    p, d = checks_path(out), {}
    if os.path.exists(p):
        with open(p) as fh:
            d = json.load(fh)
    d[key] = dict(val, code=fingerprint())
    with open(p, "w") as fh:
        json.dump(d, fh, indent=1)


def run_null(out):
    K = clock(YEARS)
    cells, ok, L = {}, True, []
    L += ["# P128 NULL — random walks through the same code", "", COST_NOTE, "",
          f"{len(SEEDS)} seeds x 16 years (2010-25), both crosses, exact Brownian bars with a clock-time volatility "
          "shape. `noise` adds an independent ±0.2-0.5 pip quote shift to every M1 bar of every series. There is nothing "
          "to find, so gross R must be 0 and net R must be minus the cost, each within 2 SE, for both sides and both walks. "
          "Seeds and this rule were fixed before the first run.", ""]
    for kind in ("plain", "noise"):
        Ts = [walk_trades(sd, kind == "noise", K) for sd in SEEDS]
        P = pool(Ts)
        cells[kind] = pooled_cells(P)
        L += [f"## {kind}", "", f"Trades per 16-year walk: {len(P) / len(SEEDS):.0f}; mean stretch "
              f"{P['stretch'].mean():.1f} pips.", "",
              "| side | period | trades | gross R ± SE (z, must be 0) | cost R | net R ± SE | net + cost (must be 0) | placebo gross R |",
              "|---|---|---|---|---|---|---|---|"]
        for s in SIDES:
            for nm, c in cells[kind][s].items():
                L.append(f"| {s} | {nm} | {c['n']} | {f(c['gross'], 4)} ± {c['gross_se']:.4f} "
                         f"({c['gross'] / c['gross_se']:+.1f}) | {c['cost']:.4f} | {f(c['net'], 4)} ± {c['se']:.4f} | "
                         f"{f(c['net'] + c['cost'], 4)} | {f(c['plac'], 4)} |")
            c = cells[kind][s][ALL]
            ok &= abs(c["gross"]) <= 2 * c["gross_se"] and abs(c["net"] + c["cost"]) <= 2 * c["se"]
        L += ["", "| seed | trades | converge gross R (z) | continue gross R (z) | sides passing the 2010-25 rule |",
              "|---|---|---|---|---|"]
        for T in Ts:
            R = evaluate(T)
            a, b = R["converge"][ALL], R["continue"][ALL]
            won = passed(R)
            ok &= not won
            L.append(f"| {T['seed'].iloc[0]} | {len(T)} | {f(a['gross'])} ({a['gross'] / a['gross_se']:+.1f}) | "
                     f"{f(b['gross'])} ({b['gross'] / b['gross_se']:+.1f}) | {', '.join(won) or 'none'} |")
        L.append("")
        print(f"null {kind} done", flush=True)
    L += [f"**NULL VERDICT: {'OK — both sides read zero before costs and minus their own cost after, and no walk passes' if ok else 'FAILED — the study is wrong, the real run must not be read'}.**", ""]
    txt = "\n".join(L)
    with open(os.path.join(out, "cross_divergence_null.md"), "w") as fh:
        fh.write(txt)
    save_check(out, "null", dict(ok=bool(ok), cells=cells))
    print(txt)
    return ok


def run_power(out):
    """Planted effect: 15% of the stretch given back by 16:00 ET, on the plain walks."""
    K = clock(YEARS)
    L = ["# P128 PLANTED EFFECT — 15% of the stretch is given back by 16:00 ET", "", COST_NOTE, "",
         "Plain random walks, same seeds as the null, with a steady drift from entry to 16:00 ET on each triggered day "
         "that returns 15% of the gap in BOTH the cross and the two dollar pairs. `lift` = planted minus the same walk "
         "without the plant. Found = CONVERGE after costs is above zero by 2 SE over 2010-25. The check passes if at "
         "least 9 of 10 walks are found, the pooled lift is positive for CONVERGE and negative for CONTINUE, and "
         "CONTINUE never passes. Fixed before the first run.", "",
         "| seed | trades | converge net R ± SE (z) | lift gross R | continue net R (z) | found | clears rule 1 | clears every 2010-25 rule |",
         "|---|---|---|---|---|---|---|---|"]
    found = r1 = full = 0
    bad = False
    A, B = [], []
    for sd in SEEDS:
        T0, T = walk_trades(sd, False, K), walk_trades(sd, False, K, PLANT)
        A.append(T0)
        B.append(T)
        R = evaluate(T)
        a, b = R["converge"][ALL], R["continue"][ALL]
        fo = a["net"] >= 2 * a["se"]
        rl = rules(R["converge"])
        one = all(o for n, o in rl if n.startswith("1 "))
        al = all(o for _, o in rl)
        found += fo
        r1 += one
        full += al
        bad |= "continue" in passed(R)
        L.append(f"| {sd} | {len(T)} | {f(a['net'])} ± {a['se']:.3f} ({a['net'] / a['se']:+.1f}) | "
                 f"{f(a['gross'] - T0['converge_gross'].mean())} | {f(b['net'])} ({b['net'] / b['se']:+.1f}) | "
                 f"{'yes' if fo else 'NO'} | {'yes' if one else 'no'} | {'yes' if al else 'no'} |")
        print(f"planted seed {sd} done", flush=True)
    c0, c1 = pooled_cells(pool(A)), pooled_cells(pool(B))
    L += ["", "| pooled | side | gross R, no plant | gross R ± SE, planted | lift | net R ± SE, planted |", "|---|---|---|---|---|---|"]
    lift = {}
    for s in SIDES:
        for nm in [p[0] for p in PERIODS] + [ALL]:
            lift[s] = c1[s][nm]["gross"] - c0[s][nm]["gross"]
            L.append(f"| {nm} | {s} | {f(c0[s][nm]['gross'], 4)} | {f(c1[s][nm]['gross'], 4)} ± {c1[s][nm]['gross_se']:.4f} | "
                     f"{f(lift[s], 4)} | {f(c1[s][nm]['net'], 4)} ± {c1[s][nm]['se']:.4f} |")
    n = len(SEEDS)
    ok = found >= 0.9 * n and lift["converge"] > 0 > lift["continue"] and not bad
    L += ["", f"Found in {found} of {n} walks; rule 1 cleared in {r1} of {n} (spec section 7 expects ~80%); every 2010-25 rule "
              f"cleared in {full} of {n}. The lift is below 0.15R because a trade that is stopped before 16:00 "
              "collects only part of the give-back.", "",
          f"**PLANTED-EFFECT VERDICT: {'OK — the study finds it' if ok else 'FAILED — the study cannot see a 15% effect'}.**", ""]
    txt = "\n".join(L)
    with open(os.path.join(out, "cross_divergence_power.md"), "w") as fh:
        fh.write(txt)
    save_check(out, "power", dict(ok=bool(ok), found=int(found), rule1=int(r1), full=int(full), n=n, lift=lift))
    print(txt)
    return ok


# ─────────────────────────────── real run ───────────────────────────────

TITLE = "P128 — when two dollar pairs pull apart, does the gap close? (EURGBP, AUDNZD), 2010-25"


def write_report(out, txt):
    with open(os.path.join(out, "cross_divergence_report.md"), "w") as fh:
        fh.write(txt + "\n")


def run_real(out, data=None, counts_only=False, holdout=False):
    import pandas as pd
    K = clock(YEARS)
    if not counts_only:
        chk = {}
        if os.path.exists(checks_path(out)):
            with open(checks_path(out)) as fh:
                chk = json.load(fh)
        for k in ("null", "power"):
            c = chk.get(k) or {}
            if not c.get("ok") or c.get("code") != fingerprint():
                msg = (f"REAL RUN NOT READ: the {k} check " +
                       ("failed" if c and not c.get("ok") else "has not been run with this version of the script") + ".")
                write_report(out, f"# {TITLE}\n\n{COST_NOTE}\n\n**{msg}**")
                print(msg)
                return 4
    S, F = {}, {}
    for c in CROSSES:
        S[c] = load_cross(c, YEARS, data)
        F[c] = features(S[c], K)
        print(f"loaded {c}: {len(S[c]['x']['t'])} cross bars", flush=True)
    cov, drop, stop = coverage(F, K)
    head = coverage_md(cov, drop, stop, F, K)
    print(head, flush=True)
    if stop:
        write_report(out, f"# {TITLE}\n\n{COST_NOTE}\n\n{head}")
        return 2
    cnt = {c: build(c, S[c], K, drop[c], score=False)[0] for c in CROSSES}
    cm = counts_md(pd.concat(cnt.values(), ignore_index=True), K)
    print(cm, flush=True)
    if counts_only:
        return 0
    T = pd.concat([build(c, S[c], K, drop[c])[0] for c in CROSSES], ignore_index=True)
    R = evaluate(T)
    pw = chk["power"]
    head2 = (head + "\n" + cm + "\n" +
             f"**Checks before this run:** random walks OK (null columns below). A planted 15% give-back was found in "
             f"{pw['found']} of {pw['n']} walks, cleared rule 1 in {pw['rule1']} and every 2010-25 rule in {pw['full']}. "
             f"See `cross_divergence_null.md` and `cross_divergence_power.md`.\n")
    txt = report(T, R, TITLE, chk["null"]["cells"], head2)
    if holdout:
        if passed(R):                                    # the 2010-25 text says 2026 is unread; it is read below
            txt = (txt.replace("2026 is the holdout: not loaded, not read here.", "2026 is read once, in section 6.")
                   .replace("2026: not loaded, not read.", "2026: section 6.")
                   .replace("2026 has NOT been read; a pass still needs above zero and PF > 1.0 there.",
                            "A full pass still needs 2026: section 6."))
        txt += "\n" + "\n".join(run_holdout(R, data))
    write_report(out, txt)
    T.drop(columns=["week"]).to_csv(os.path.join(out, "cross_divergence_trades.csv"), index=False,
                                    float_format="%.6g")
    print(txt[txt.index("## 3. Results"):])
    return 0


def run_holdout(R, data=None):
    """2026, read once, only for sides that passed every 2010-25 rule."""
    import numpy as np
    import pandas as pd
    L = ["## 6. Holdout 2026", ""]
    won = passed(R)
    if not won:
        return L + ["**--holdout-2026 REFUSED: no side passed every 2010-25 rule. No 2026 file was opened.**", ""]
    K = clock([2025, HOLDOUT])
    parts = []
    for c in CROSSES:
        S = load_cross(c, [2025, HOLDOUT], data, unlock_2026=True)
        T, _ = build(c, S, K)
        last = pd.Timestamp(int(S["x"]["t"][-1]), unit="m")
        end = last.normalize().replace(day=1)                       # drop the last month unless complete
        if last >= pd.offsets.BMonthEnd().rollforward(end) + pd.Timedelta(hours=20):
            end += pd.offsets.MonthBegin(1)
        m = (T["year"] == HOLDOUT) & (T["date"] < end)
        parts.append(T[np.asarray(m, dtype=bool)])
    T = pd.concat(parts, ignore_index=True)
    if not len(T):
        return L + ["No 2026 trades found. The holdout is NOT confirmed.", ""]
    L += ["Complete months only. Rule: average R after costs above zero AND PF above 1.0. It can veto, not confirm "
          "(spec: noise passes the sign ~20% of the time).", ""]
    for s in won:
        c = cell(T, s)
        ok = c["net"] > 0 and c["pf"] > 1.0
        L.append(f"- {s.upper()}: {c['n']} trades, net R {f(c['net'])} ± {c['se']:.3f}, PF {c['pf']:.2f} -> "
                 f"**{'PASS — the side passes the whole P128 rule' if ok else 'VETO — the side fails P128'}**")
    return L + [""]


# ─────────────────────────────── selftest ───────────────────────────────

def _fixture(gap_slot=None, gap=0.004, years=(2015,), quiet=0.001):
    """Flat cross quote; the gap alternates ±quiet every weekday (so U = quiet), except the last
    triggered day where it jumps to `gap` just before slot `gap_slot`."""
    import numpy as np
    K = clock(list(years))
    nd = len(K["T0"])
    t = (K["T0"][:, None] - 10 + np.arange(1280)[None, :])
    D = np.zeros(t.shape)
    for i in range(nd):
        D[i, 10:] = quiet * (1 if i % 2 else -1)
    i0 = 150
    if gap_slot is not None:
        a = int(K["T"][i0, SLOTS.index(gap_slot)] - t[i0, 0]) - 1        # the last bar closed at the check
        D[i0, a:] = gap
    x = 0.80 * (1 + D)
    tt = t.ravel()
    S = {"x": dict(t=tt, o=x.ravel().copy(), h=x.ravel().copy(), l=x.ravel().copy(), c=x.ravel().copy()),
         "a": dict(t=tt, c=(1.2 * (1 + D)).ravel()), "b": dict(t=tt, c=np.full(tt.shape, 1.5))}
    return K, S, i0


def selftest():
    import tempfile
    import numpy as np
    import pandas as pd
    sys.path.insert(0, ROOT)
    import config
    assert config.SLIPPAGE_PIPS == SLIP_ENTRY
    assert len(SLOTS) == 22 and SLOTS[0] == 180 and SLOTS[8] == 300 and SLOTS[9] == 420 and SLOTS[-1] == 600
    # clock: daylight saving
    K = clock([2015])
    at = {str(d.date()): i for i, d in enumerate(K["dates"])}
    for d, h in (("2015-01-14", 8), ("2015-07-15", 7)):
        assert K["T"][at[d], 0] - K["T0"][at[d]] == h * 60
    assert K["X"][at["2015-07-15"]] - K["T0"][at["2015-07-15"]] == 20 * 60
    # last closed bar: the bar starting at the check is forming
    t = np.arange(100, 110)
    i, ok = last_closed(t, np.array([105, 100, 114, 115]))
    assert i.tolist() == [4, -1, 9, 9] and ok.tolist() == [True, False, True, False]
    # the fixture trades once, at the right slot, at the NEXT bar's open, on both sides
    K, S, i0 = _fixture(gap_slot=420)
    nxt = int(np.searchsorted(S["x"]["t"], K["T"][i0, SLOTS.index(420)]))
    S["x"]["o"][nxt] = 0.8040                                         # differs from the close that triggered
    T, U = build("EURGBP", S, K)
    assert len(T) == 1, "gap stays wide for 13 checks but only ONE trade a day"
    r = T.iloc[0]
    assert r.slot == 420 and r.entry_min == r["T"] and r.entry == 0.8040 and r.dnum == K["dnum"][i0]
    assert abs(r.U - 0.001) < 1e-9, "today's gap must not be in U"
    assert abs(r.stretch - 0.004 * 0.8040 / PIP) < 1e-6
    # one bar later than the check: the trigger must wait for the next check
    K2, S2, _ = _fixture(gap_slot=420)
    a = int(np.searchsorted(S2["a"]["t"], K2["T"][i0, SLOTS.index(420)] - 1))
    S2["a"]["c"][a] = 1.2 * 1.001
    S2["x"]["c"][a] = 0.8 * 1.001
    assert build("EURGBP", S2, K2)[0].iloc[0].slot == 435
    # a junk forming bar changes nothing: every value the check could see in bars starting at >= T
    base = features(S, K)
    J = {k: {c: v.copy() for c, v in S[k].items()} for k in S}
    s7 = K["T"][i0, SLOTS.index(420)]
    for k in "ab":
        J[k]["c"][J[k]["t"] == s7] = 9.9
    J["x"]["c"][J["x"]["t"] == s7] = 9.9
    j = features(J, K)
    col = SLOTS.index(420)
    assert (j["D"][i0, :col + 1] == base["D"][i0, :col + 1]).all() and j["st"][i0, col] == 0
    TJ = build("EURGBP", J, K)[0].iloc[0]
    assert (TJ.slot, TJ.entry, TJ.stretch) == (r.slot, r.entry, r.stretch)
    # U needs 54 of the previous 60 and ignores today and later rows
    D = np.full((70, 1), 2.0)
    D[65] = 50.0
    U = normal_size(D)
    assert np.isnan(U[59, 0]) and U[60, 0] == 2.0 and U[65, 0] == 2.0 and U[66, 0] > 2.0
    D[10:16] = np.nan
    assert normal_size(D)[60, 0] == 2.0
    D[16] = np.nan
    assert np.isnan(normal_size(D)[60, 0])
    # simulate: exact mirrors, gap through the stop, time exit, nothing after 16:00
    r0 = np.random.default_rng(1)
    tt = np.arange(1000, 1400)
    for _ in range(200):
        c = np.cumsum(r0.normal(0, 2, 400)) * PIP
        o = np.r_[0.0, c[:-1]] + r0.normal(0, 1, 400) * PIP
        w = np.abs(r0.normal(0, 1, (2, 400))) * PIP
        up = dict(t=tt, o=1 + o, c=1 + c, h=1 + np.maximum(o, c) + w[0], l=1 + np.minimum(o, c) - w[1])
        dn = dict(t=tt, o=1 - o, c=1 - c, h=1 - (np.minimum(o, c) - w[1]), l=1 - (np.maximum(o, c) + w[0]))
        x, y = simulate(up, 5, 1, 30 * PIP, 1300), simulate(dn, 5, -1, 30 * PIP, 1300)
        assert abs(x[0] - y[0]) < 1e-6 and x[1:] == y[1:] and x[2] <= 1300
        z = simulate(up, 5, -1, 30 * PIP, 1300)
        if not x[1] and not z[1]:
            assert abs(x[0] + z[0]) < 1e-9
        for k in "ohlc":
            up[k] = np.where(up["t"] > 1300, 7.0, up[k])
        assert simulate(up, 5, 1, 30 * PIP, 1300) == x and simulate(up, 5, -1, 30 * PIP, 1300) == z
    flat = {k: np.full(400, 1.0) for k in "ohlc"}
    flat["t"] = tt
    g = {k: v.copy() for k, v in flat.items()}
    for k in "ohlc":
        g[k][50:] = 0.9950
    assert np.allclose(simulate(g, 5, 1, 30 * PIP, 1300)[0], -50) and simulate(g, 5, 1, 30 * PIP, 1300)[1]
    g["o"][50] = 0.9990
    assert np.allclose(simulate(g, 5, 1, 30 * PIP, 1300)[0], -30)
    g = {k: np.delete(v, 300) for k, v in flat.items()}                # no 16:00 bar
    g["c"][299] = 1.0010
    assert np.allclose(simulate(g, 5, 1, 30 * PIP, 1300)[0], 10)
    # stale / mismatch / missing entry bar are skipped with the right reason
    K, S, i0 = _fixture(gap_slot=420)
    T7 = K["T"][i0, col]
    m = (S["b"]["t"] >= T7 - 5) & (S["b"]["t"] < T7)
    Q = {**S, "b": {k: v[~m] for k, v in S["b"].items()}}
    assert features(Q, K)["st"][i0, col] == 2
    Q = {**S, "x": {k: v.copy() for k, v in S["x"].items()}}
    Q["x"]["c"][Q["x"]["t"] == T7 - 1] += 11 * PIP
    assert features(Q, K)["st"][i0, col] == 3 and build("EURGBP", Q, K)[0].iloc[0].slot == 435
    m = (S["x"]["t"] >= T7) & (S["x"]["t"] < T7 + 5)
    Q = {**S, "x": {k: v[~m] for k, v in S["x"].items()}}
    assert features(Q, K)["st"][i0, col] == 4
    # costs
    q = {}
    _book(q, "z", "AUDNZD", -40.0, True, 40.0)
    assert np.isclose(q["z_net"], -43.0 / 40) and np.isclose(q["z_net2"], -45.0 / 40)
    # placebo: an earlier day only, ordinary gap, same slot, same number of U away
    K, S, i0 = _fixture(gap_slot=420)
    r = build("EURGBP", S, K)[0].iloc[0]
    assert r.placebo_dnum == K["dnum"][i0 - 1] and np.isclose(r.pl_converge_gross_p, 0.0)
    assert np.isclose(r.pl_converge_net, -2.0 / (4 * 0.001 * 0.8 * (1 + 0.001 * (1 if (i0 - 1) % 2 else -1)) / PIP))
    # coverage rule: two dropped years carry on, three stop
    Kc = clock(YEARS)
    def fake(bad):
        u = ~np.isin(Kc["year"], bad)
        return dict(usable=u, st=np.zeros(Kc["T"].shape, dtype=int))
    ok_f = fake([])
    assert not coverage({"EURGBP": ok_f, "AUDNZD": fake([2010, 2011])}, Kc)[2]
    assert not coverage({"EURGBP": ok_f, "AUDNZD": fake([2010, 2011, 2016])}, Kc)[2]
    assert coverage({"EURGBP": ok_f, "AUDNZD": fake([2010, 2011, 2012])}, Kc)[2]
    # pass rule: a clean +0.2R converge edge passes, its mirror and a one-cross edge do not
    n = 1200
    r0 = np.random.default_rng(3)
    dn = np.sort(r0.choice(Kc["dnum"], n, replace=False))
    v = 0.2 + r0.normal(0, 0.5, n)
    P = pd.DataFrame(dict(cross=np.where(np.arange(n) % 2, "EURGBP", "AUDNZD"), dnum=dn,
                          year=[int(str(np.datetime64(int(d), "D"))[:4]) for d in dn], week=dn - dn % 7,
                          slot=420, stretch=60.0, placebo_dnum=dn - 1))
    for s, g in (("converge", 1), ("continue", -1)):
        for k in ("gross_p", "net_p", "gross", "net", "net2"):
            P[f"{s}_{k}"] = g * v
            P[f"pl_{s}_{k}"] = r0.normal(0, 0.5, n)
        P[f"{s}_stopped"] = False
    assert passed(evaluate(P)) == ["converge"]
    P1 = P.copy()
    P1.loc[P1.cross == "AUDNZD", "converge_net"] -= 0.35
    assert passed(evaluate(P1)) == []
    P2 = P.copy()
    m = (P2.year >= 2016) & (P2.year <= 2021)
    P2.loc[m, "converge_net"] -= 0.19
    assert passed(evaluate(P2)) == []
    assert shock_mask(np.array([int(np.datetime64(d, "D").astype("int64")) for d in
                                ("2015-01-14", "2015-01-15", "2016-10-07", "2016-10-08", "2022-10-14")])).tolist() == \
        [False, True, True, False, True]
    # holdout: refused unless a side passed; loader never opens 2026 while locked; EST -> UTC
    assert "REFUSED" in "\n".join(run_holdout(evaluate(P1), "/nonexistent"))
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "EURGBP_2025.csv"), "w") as fh:
            fh.write("20250602 030000;0.84;0.85;0.83;0.845;0\n20251231 200000;0.8;0.8;0.8;0.8;0\n")
        with open(os.path.join(d, "EURGBP_2026_01.csv"), "w") as fh:
            fh.write("THIS FILE MUST NOT BE OPENED\n")
        s = load_sym("EURGBP", YEARS, d)
        assert len(s["t"]) == 1 and s["t"][0] == int(np.datetime64("2025-06-02T08:00", "m").astype("int64"))
        try:
            load_sym("EURGBP", [2025, 2026], d)
            raise AssertionError("2026 opened while locked")
        except RuntimeError:
            pass
    # largest of the clustered SEs
    m, se = mse(np.array([1.0, 1.0, -1.0, -1.0]), [1, 2, 3, 4], [1, 1, 2, 2])
    assert m == 0 and np.isclose(se, math.sqrt(8) / 4)
    print("selftest OK")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--counts", action="store_true", help="coverage + trade counts, no outcome computed")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--power", action="store_true")
    ap.add_argument("--holdout-2026", action="store_true", help="read 2026, only if a side passed 2010-25")
    ap.add_argument("--data", default=None, help="folder of SYM_YYYY.csv (default data/histdata)")
    ap.add_argument("--out", default=OUTDIR)
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return 0
    os.makedirs(a.out, exist_ok=True)
    if a.null:
        return 0 if run_null(a.out) else 1
    if a.power:
        return 0 if run_power(a.out) else 1
    return run_real(a.out, a.data, counts_only=a.counts, holdout=a.holdout_2026)


if __name__ == "__main__":
    sys.exit(main())
