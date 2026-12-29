# -*- coding: utf-8 -*-
"""Spatial autocorrelation of A-scheme seasonal Sen slopes.

Primary weights: inverse-distance, row-standardised 5-nearest-neighbour (K5).
Sensitivity: K3/K5/K8/K10 and a same-basin-restricted K5 graph.
Global Moran's I uses permutation inference.  Exploratory LISA uses 999
conditional permutations of the other sites' slopes, with BH-FDR within each
indicator; quadrants are assigned from the sign of the site's slope and its
neighbour-weighted lag.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]
RNG = np.random.default_rng(20261227)
GLOBAL_PERM = 1999
LISA_PERM = 9999


def haversine(coords):
    lon, lat = np.radians(coords.T)
    dlon = lon[:, None] - lon
    dlat = lat[:, None] - lat
    v = np.sin(dlat / 2) ** 2 + np.cos(lat[:, None]) * np.cos(lat) * np.sin(dlon / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(v, 0, 1)))


def make_weights(D, k, basin=None):
    dd = D.copy()
    np.fill_diagonal(dd, np.inf)
    if basin is not None:
        basin = np.asarray(basin)
        dd[basin[:, None] != basin] = np.inf
    W = np.zeros_like(dd)
    for i in range(len(dd)):
        ids = np.argsort(dd[i])[:k]
        ids = ids[np.isfinite(dd[i, ids])]
        if len(ids):
            vals = 1.0 / np.maximum(dd[i, ids], 1e-9)
            W[i, ids] = vals / vals.sum()
    return W


def moran_global(z, W, permutations=999):
    z = np.asarray(z, dtype=float)
    v = z - z.mean()
    n = len(v)
    den = float(v @ v)
    I = float(n / W.sum() * (v @ W @ v) / den)
    sim = np.empty(permutations)
    for b in range(permutations):
        u = RNG.permutation(v)
        sim[b] = n / W.sum() * (u @ W @ u) / den
    expected = -1.0 / (n - 1)
    p = (1 + np.sum(np.abs(sim - expected) >= abs(I - expected))) / (permutations + 1)
    return I, float(p)


def bh(p):
    p = np.asarray(p, dtype=float)
    order = np.argsort(p)
    vals = p[order]
    ranks = np.arange(1, len(vals) + 1)
    adj = np.minimum.accumulate((vals * len(vals) / ranks)[::-1])[::-1]
    adj = np.clip(adj, 0, 1)
    q = np.empty_like(p)
    q[order] = adj
    return q


def lisa(z, W, permutations=999):
    z = np.asarray(z, dtype=float)
    v = (z - z.mean()) / z.std(ddof=1)
    lag = W @ v
    local_i = v * lag
    pvals = np.empty(len(v))
    for i in range(len(v)):
        nbrs = np.flatnonzero(W[i] > 0)
        if len(nbrs) == 0:
            pvals[i] = 1.0
            continue
        sims = np.empty(permutations)
        for b in range(permutations):
            sims[b] = np.dot(W[i, nbrs], RNG.permutation(np.delete(v, i))[: len(nbrs)])
        pvals[i] = (1 + np.sum(np.abs(sims) >= abs(lag[i]))) / (permutations + 1)
    q = bh(pvals)
    quad = np.select(
        [(v > 0) & (lag > 0), (v < 0) & (lag < 0), (v > 0) & (lag < 0)],
        ["HH", "LL", "HL"],
        "LH",
    )
    return v, lag, local_i, pvals, q, quad


def main():
    trend = pd.read_csv(OUT / "trend_seasonal_sen_A.csv", encoding="utf-8-sig")
    meta = pd.read_csv(OUT / "sample_lakes_A.csv", encoding="utf-8-sig")
    meta = meta.sort_values("waterbody_id").reset_index(drop=True)
    lakes = meta["waterbody_id"].tolist()
    D = haversine(meta[["Longitude", "Latitude"]].to_numpy())
    basin = meta["Basin"].to_numpy()
    weights = {
        "K3": make_weights(D, 3),
        "K5": make_weights(D, 5),
        "K8": make_weights(D, 8),
        "K10": make_weights(D, 10),
        "K5_same_basin": make_weights(D, 5, basin=basin),
    }
    weight_rows = []
    for name, W in weights.items():
        nz = np.argwhere(W > 0)
        dist = np.array([D[i, j] for i, j in nz])
        cross = np.array([basin[i] != basin[j] for i, j in nz])
        weight_rows.append(
            {
                "weight": name,
                "n_lakes": len(lakes),
                "n_directed_edges": int(len(nz)),
                "median_nearest_distance_km": float(np.median(dist)),
                "max_nearest_distance_km": float(np.max(dist)),
                "cross_basin_edges": int(cross.sum()),
                "cross_basin_share": float(cross.mean()) if len(cross) else np.nan,
            }
        )
    weight_summary = pd.DataFrame(weight_rows)
    weight_summary.to_csv(OUT / "spatial_weight_summary.csv", index=False, encoding="utf-8-sig")

    global_rows = []
    lisa_rows = []
    lisa_summary = []
    for ind in INDS:
        ztab = trend[trend["indicator"] == ind].set_index("waterbody_id").loc[lakes]
        slope = ztab["seasonal_sen_year"].to_numpy(dtype=float)
        for name, W in weights.items():
            I, p = moran_global(slope, W, permutations=GLOBAL_PERM)
            global_rows.append(
                {"indicator": ind, "weight": name, "moran_I": I, "permutation_p": p,
                 "permutations": GLOBAL_PERM}
            )
        v, lag, local_i, pvals, qvals, quad = lisa(
            slope, weights["K5"], permutations=LISA_PERM
        )
        for j, lake in enumerate(lakes):
            lisa_rows.append(
                {
                    "waterbody_id": lake,
                    "waterbody_name": meta.loc[j, "waterbody_name"],
                    "indicator": ind,
                    "z_slope": v[j],
                    "spatial_lag": lag[j],
                    "local_moran": local_i[j],
                    "p_conditional": pvals[j],
                    "q_BH75": qvals[j],
                    "quadrant": quad[j],
                }
            )
        for threshold, label in [("p_conditional", "raw_p<0.05"), ("q_BH75", "q<0.05")]:
            sig = pvals < 0.05 if threshold == "p_conditional" else qvals < 0.05
            for qd in ["HH", "LL", "HL", "LH"]:
                lisa_summary.append(
                    {
                        "indicator": ind,
                        "threshold": label,
                        "quadrant": qd,
                        "n_lakes": int((sig & (quad == qd)).sum()),
                    }
                )
    pd.DataFrame(global_rows).to_csv(OUT / "spatial_moran_global.csv", index=False, encoding="utf-8-sig")
    lisa_df = pd.DataFrame(lisa_rows).merge(
        meta[["waterbody_id", "n_sites", "Longitude", "Latitude", "Province", "Basin"]],
        on="waterbody_id",
        how="left",
    )
    lisa_df.to_csv(OUT / "spatial_lisa_K5.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(lisa_summary).to_csv(OUT / "spatial_lisa_summary.csv", index=False, encoding="utf-8-sig")

    # Basin summaries: Yangtze vs other (the mentor-approved main contrast)
    # plus all nine basin codes as descriptive detail.
    trend_meta = trend.copy()
    region_rows = []
    for ind in INDS:
        zind = trend_meta[trend_meta["indicator"] == ind]
        for label, cond in [
            ("长江", zind["Basin"] == "YTB"),
            ("其他", zind["Basin"] != "YTB"),
        ]:
            zz = zind[cond]
            region_rows.append(
                {
                    "indicator": ind,
                    "region": label,
                    "n_lakes": len(zz),
                    "n_positive": int((zz["seasonal_sen_year"] > 0).sum()),
                    "n_zero": int((zz["seasonal_sen_year"] == 0).sum()),
                    "n_negative": int((zz["seasonal_sen_year"] < 0).sum()),
                    "median_slope": float(zz["seasonal_sen_year"].median()),
                    "iqr_low": float(zz["seasonal_sen_year"].quantile(0.25)),
                    "iqr_high": float(zz["seasonal_sen_year"].quantile(0.75)),
                    "n_sig_q75": int((zz["q75"] < 0.05).sum()),
                }
            )
    region_df = pd.DataFrame(region_rows)
    region_df.to_csv(OUT / "spatial_basin_contrast.csv", index=False, encoding="utf-8-sig")

    test_rows = []
    for ind in INDS:
        z = region_df[region_df["indicator"] == ind].set_index("region")
        a = z.loc["长江"]
        b = z.loc["其他"]
        tab = [[a["n_negative"], a["n_positive"] + a["n_zero"]],
               [b["n_negative"], b["n_positive"] + b["n_zero"]]]
        odds, p = fisher_exact(tab)
        test_rows.append(
            {
                "indicator": ind,
                "yangtze_negative_prop": a["n_negative"] / a["n_lakes"],
                "other_negative_prop": b["n_negative"] / b["n_lakes"],
                "yangtze_minus_other": a["n_negative"] / a["n_lakes"] - b["n_negative"] / b["n_lakes"],
                "fisher_odds_ratio": float(odds) if np.isfinite(odds) else np.nan,
                "fisher_p": float(p),
            }
        )
    pd.DataFrame(test_rows).to_csv(OUT / "spatial_basin_tests.csv", index=False, encoding="utf-8-sig")

    detail = []
    for ind in INDS:
        for basin, zz in trend_meta[trend_meta["indicator"] == ind].groupby("Basin", sort=True):
            detail.append(
                {
                    "indicator": ind,
                    "basin_code": basin,
                    "n_lakes": len(zz),
                    "n_positive": int((zz["seasonal_sen_year"] > 0).sum()),
                    "n_zero": int((zz["seasonal_sen_year"] == 0).sum()),
                    "n_negative": int((zz["seasonal_sen_year"] < 0).sum()),
                    "median_slope": float(zz["seasonal_sen_year"].median()),
                }
            )
    pd.DataFrame(detail).to_csv(OUT / "spatial_basin_detail.csv", index=False, encoding="utf-8-sig")

    print("weight summary")
    print(weight_summary.to_string(index=False))
    print("\nGlobal Moran")
    gm = pd.DataFrame(global_rows)
    print(gm.pivot(index="weight", columns="indicator", values="moran_I").round(3).to_string())
    print(gm.pivot(index="weight", columns="indicator", values="permutation_p").round(3).to_string())
    print("\nLISA summary")
    print(pd.DataFrame(lisa_summary).to_string(index=False))
    print("\nBasin contrast")
    print(region_df.to_string(index=False))
    print(pd.DataFrame(test_rows).to_string(index=False))


if __name__ == "__main__":
    main()
