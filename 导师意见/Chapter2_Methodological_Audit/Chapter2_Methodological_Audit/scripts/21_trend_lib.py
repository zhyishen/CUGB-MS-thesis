# -*- coding: utf-8 -*-
"""MK/Sen/AR(1)-prewhitening functions and validation against the archived trend_matrix."""
import numpy as np, pandas as pd, math


def sen_slope(x, t=None):
    x = np.asarray(x, float)
    n = len(x)
    if t is None:
        t = np.arange(n, dtype=float)
    i, j = np.triu_indices(n, 1)
    return float(np.median((x[j] - x[i]) / (t[j] - t[i])))


def mk_test(x):
    x = np.asarray(x, float)
    n = len(x)
    # S with ties handled by sign sum
    diff = x[None, :] - x[:, None]
    s = float(np.sign(diff[np.triu_indices(n, 1)]).sum())
    _, counts = np.unique(x, return_counts=True)
    tie = float(np.sum(counts * (counts - 1) * (2 * counts + 5)))
    var = (n * (n - 1) * (2 * n + 5) - tie) / 18.0
    if var <= 0:
        return s, 0.0, 1.0
    # continuity correction (matches the archived trend_matrix exactly)
    if s > 0:
        z = (s - 1) / math.sqrt(var)
    elif s < 0:
        z = (s + 1) / math.sqrt(var)
    else:
        z = 0.0
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    return s, z, p


def ar1_prewhiten(x):
    x = np.asarray(x, float)
    r1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    xp = x[1:] - r1 * x[:-1]
    return r1, xp


def trend_for_series(x):
    r1, xp = ar1_prewhiten(x)
    s, z, p = mk_test(xp)
    return dict(ar1_r1=r1, MK_S=s, MK_Z=z, MK_P=p, sen_slope=sen_slope(x))


if __name__ == "__main__":
    tm = pd.read_csv("data/trend_matrix.csv")
    long = pd.read_csv("data/standardized_long_dataset.csv", parse_dates=["date"])
    res = []
    for ind in ["WT", "DO", "TN", "TP"]:
        for site, q in long.groupby("Site"):
            q = q.sort_values("date")
            x = q[ind].to_numpy(float)
            r = trend_for_series(x)
            r["Site"] = site; r["indicator"] = ind
            res.append(r)
    res = pd.DataFrame(res)
    m = tm.merge(res, on=["Site", "indicator"], suffixes=("_orig", "_ours"))
    for a, b in [("ar1_r1_orig", "ar1_r1_ours"), ("MK_Z_orig", "MK_Z_ours"), ("sen_slope_orig", "sen_slope_ours")]:
        d = (m[a] - m[b]).abs()
        print(a, "max abs diff", d.max(), "median", d.median(), "share <1e-6", (d < 1e-6).mean())
    print(m[["Site", "indicator", "MK_Z_orig", "MK_Z_ours", "sen_slope_orig", "sen_slope_ours", "ar1_r1_orig", "ar1_r1_ours"]].head(8).to_string())
