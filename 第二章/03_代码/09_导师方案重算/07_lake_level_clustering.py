# -*- coding: utf-8 -*-
"""Lake-level exploratory clustering on the A-scheme observations.

The clustering unit is the candidate waterbody (75 units), not the monitoring
site.  For each waterbody x indicator x month, a lake-month value is the median
of the A-scheme observed values at that lake's stations, and is defined only
when at least half of those stations have a valid value.  The lake features are
the four seasonal Sen slopes (A scheme, raw units/year) and the standard
deviations of first differences of the four globally Min-Max normalized
lake-month series.

The alternative definition (median of station-level features) is saved as a
sensitivity analysis.  The analysis remains exploratory and is not a formal
lake typology.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
MAPPING = ROOT / "第二章" / "02_数据" / "站点水体口径"
INDS = ["WT", "DO", "TN", "TP"]
RANDOM_STATE = 42
N_BOOT = 100


def seasonal_sen(mat):
    i, j = np.triu_indices(mat.shape[0], 1)
    slopes = (mat[j] - mat[i]) / (j - i)[:, None]
    return float(np.nanmedian(slopes))


def diff_std(x):
    x = np.asarray(x, dtype=float)
    ok = np.isfinite(x[:-1]) & np.isfinite(x[1:])
    if ok.sum() < 2:
        return np.nan
    return float(np.std(x[1:][ok] - x[:-1][ok], ddof=1))


def read_inputs():
    q = pd.read_csv(OUT / "quality_flags_A_B_C.csv", encoding="utf-8-sig")
    q = q.sort_values(["Site", "indicator", "t"]).reset_index(drop=True)
    site_xy = pd.read_csv(OUT / "sample_sites_A.csv", encoding="utf-8-sig")[
        ["Site", "Longitude", "Latitude"]
    ]
    q = q.merge(site_xy, on="Site", how="left", validate="many_to_one")
    mp = pd.read_csv(MAPPING / "155站_候选水体归属.csv", encoding="utf-8-sig")
    wb = pd.read_csv(MAPPING / "候选水体汇总.csv", encoding="utf-8-sig")
    s2w = mp.set_index("监测站点原名")["候选水体ID"]
    if q["Site"].nunique() != 155 or len(s2w) != 155:
        raise RuntimeError("expected 155 sites in the A panel and mapping")
    q["waterbody_id"] = q["Site"].map(s2w)
    if q["waterbody_id"].isna().any():
        raise RuntimeError("unmapped A-scheme sites")
    if wb["候选水体ID"].nunique() != 75:
        raise RuntimeError("expected 75 candidate waterbodies")
    meta = wb.rename(
        columns={
            "候选水体ID": "waterbody_id",
            "候选水体名称": "waterbody_name",
            "入选站数": "n_sites",
            "省": "Province",
            "流域": "Basin",
            "是否多站": "multi_site",
            "置信度": "confidence",
            "依据类型": "basis",
        }
    )[
        [
            "waterbody_id",
            "waterbody_name",
            "n_sites",
            "Province",
            "Basin",
            "multi_site",
            "confidence",
            "basis",
        ]
    ].copy()
    return q, meta


def build_lake_monthly(q):
    """Return a 75 x 4 x 96 lake-month panel under the >=50% coverage rule."""
    n_sites = q.groupby("waterbody_id")["Site"].nunique().to_dict()
    rows = []
    for (wid, ind, t), g in q.groupby(["waterbody_id", "indicator", "t"], sort=False):
        n = n_sites[wid]
        vals = g["A"].dropna().to_numpy(dtype=float)
        med = float(np.median(vals)) if vals.size >= int(np.ceil(n / 2)) else np.nan
        rows.append(
            {
                "waterbody_id": wid,
                "indicator": ind,
                "t": int(t),
                "value_raw": med,
                "n_observed_sites": int(vals.size),
                "n_sites": int(n),
            }
        )
    lake = pd.DataFrame(rows)
    dates = pd.date_range("2016-01-01", periods=96, freq="MS")
    date_map = {i: d for i, d in enumerate(dates)}
    lake["date"] = lake["t"].map(date_map)
    lake["Year"] = lake["date"].dt.year
    lake["Month"] = lake["date"].dt.month
    lake["value_norm"] = np.nan
    for ind in INDS:
        m = lake["indicator"] == ind
        lo = lake.loc[m, "value_raw"].min()
        hi = lake.loc[m, "value_raw"].max()
        lake.loc[m, "value_norm"] = (lake.loc[m, "value_raw"] - lo) / (hi - lo)
    return lake


def lake_features(lake):
    rows = []
    for (wid, ind), g in lake.groupby(["waterbody_id", "indicator"], sort=False):
        g = g.sort_values("t")
        mat = g["value_raw"].to_numpy(dtype=float).reshape(8, 12)
        rows.append(
            {
                "waterbody_id": wid,
                "indicator": ind,
                "slope": seasonal_sen(mat),
                "diff_std": diff_std(g["value_norm"].to_numpy(dtype=float)),
            }
        )
    long = pd.DataFrame(rows)
    wide = long.pivot(index="waterbody_id", columns="indicator", values=["slope", "diff_std"])
    wide.columns = [f"{ind}_{metric}" for metric, ind in wide.columns]
    return wide.reset_index()


def station_feature_sensitivity(q, s2w):
    """Alternative: station features first, then median within each waterbody."""
    trend = pd.read_csv(OUT / "trend_seasonal_sen_A.csv", encoding="utf-8-sig")
    rows = []
    for ind in INDS:
        z = q[q["indicator"] == ind].copy()
        lo, hi = z["A"].min(), z["A"].max()
        z["norm"] = (z["A"] - lo) / (hi - lo)
        for site, g in z.groupby("Site"):
            g = g.sort_values("t")
            slope = trend[(trend["Site"] == site) & (trend["indicator"] == ind)][
                "seasonal_sen_year"
            ].iloc[0]
            rows.append(
                {
                    "waterbody_id": s2w[site],
                    "indicator": ind,
                    "slope": float(slope),
                    "diff_std": diff_std(g["norm"].to_numpy(dtype=float)),
                }
            )
    station = pd.DataFrame(rows)
    lake_alt = (
        station.groupby(["waterbody_id", "indicator"])[["slope", "diff_std"]]
        .median()
        .reset_index()
    )
    wide = lake_alt.pivot(index="waterbody_id", columns="indicator", values=["slope", "diff_std"])
    wide.columns = [f"{ind}_{metric}" for metric, ind in wide.columns]
    return wide.reset_index()


def orient_low_high(Z, feature_cols, labels, n_init=200):
    km = KMeans(n_clusters=2, n_init=n_init, random_state=RANDOM_STATE).fit(Z)
    raw = km.labels_
    vol = (
        pd.DataFrame(Z, columns=feature_cols)[[f"{i}_diff_std" for i in INDS]]
        .mean(axis=1)
        .to_numpy()
    )
    means = {c: float(vol[raw == c].mean()) for c in (0, 1)}
    low_raw = min(means, key=means.get)
    lab = np.where(raw == low_raw, 0, 1)
    return km, raw, lab


def main():
    q, meta = read_inputs()
    mp = pd.read_csv(MAPPING / "155站_候选水体归属.csv", encoding="utf-8-sig")
    s2w = mp.set_index("监测站点原名")["候选水体ID"].to_dict()
    lake = build_lake_monthly(q)
    feat = lake_features(lake)
    feat = meta[["waterbody_id", "waterbody_name", "n_sites", "Province", "Basin"]].merge(
        feat, on="waterbody_id", how="left"
    )
    # Lake centroids are the median coordinates of their member sites.
    coords = (
        q[["waterbody_id", "Longitude", "Latitude"]]
        .groupby("waterbody_id")
        .median()
        .reset_index()
    )
    feat = feat.merge(coords, on="waterbody_id", how="left")
    feature_cols = [f"{ind}_slope" for ind in INDS] + [
        f"{ind}_diff_std" for ind in INDS
    ]
    if len(feat) != 75 or feat[feature_cols].isna().any().any():
        raise RuntimeError("lake feature table is incomplete")
    Z = (
        (feat[feature_cols] - feat[feature_cols].mean())
        / feat[feature_cols].std(ddof=1)
    ).to_numpy(dtype=float)

    k_rows = []
    for k in range(2, 9):
        km = KMeans(n_clusters=k, n_init=80, random_state=RANDOM_STATE).fit(Z)
        k_rows.append(
            {
                "k": k,
                "silhouette_score": float(silhouette_score(Z, km.labels_)),
                "inertia": float(km.inertia_),
            }
        )
    kdf = pd.DataFrame(k_rows)
    kdf.to_csv(OUT / "cluster_lake_k_selection.csv", index=False, encoding="utf-8-sig")
    best_k = int(kdf.loc[kdf["silhouette_score"].idxmax(), "k"])
    best_sil = float(kdf["silhouette_score"].max())

    km_lab, raw_lab, lab = orient_low_high(Z, feature_cols, labels=None, n_init=200)
    labels = np.array(["低波动组", "高波动组"])[lab]
    sil2 = float(silhouette_score(Z, lab))
    centers = np.vstack([Z[lab == c].mean(axis=0) for c in (0, 1)])
    dist = np.sqrt(((Z - centers[lab]) ** 2).sum(axis=1))

    res = feat[
        ["waterbody_id", "waterbody_name", "n_sites", "Longitude", "Latitude", "Province", "Basin"]
    ].copy()
    res["cluster"] = lab
    res["cluster_label"] = labels
    res["dist_to_center"] = dist
    res.to_csv(OUT / "cluster_lake_results.csv", index=False, encoding="utf-8-sig")

    # Long monthly series joined to the final lake labels, for the R figures.
    monthly = lake.merge(
        res[["waterbody_id", "waterbody_name", "cluster", "cluster_label"]],
        on="waterbody_id",
        how="left",
    )
    monthly.to_csv(OUT / "cluster_lake_monthly.csv", index=False, encoding="utf-8-sig")

    feat_out = feat.copy()
    feat_out["cluster"] = lab
    feat_out["cluster_label"] = labels
    feat_out.to_csv(OUT / "cluster_lake_features.csv", index=False, encoding="utf-8-sig")

    means = (
        feat.assign(cluster=lab, cluster_label=labels)
        .groupby(["cluster", "cluster_label"], sort=True)[feature_cols]
        .mean()
        .reset_index()
    )
    means["n_lakes"] = pd.Series(lab).value_counts().sort_index().to_numpy()
    means["n_sites"] = (
        pd.DataFrame({"cluster": lab, "n_sites": feat["n_sites"].to_numpy()})
        .groupby("cluster")["n_sites"]
        .sum()
        .to_numpy()
    )
    means.to_csv(OUT / "cluster_lake_feature_means.csv", index=False, encoding="utf-8-sig")

    sds = feat[feature_cols].std(ddof=1)
    cohen = pd.DataFrame(
        {
            "feature": feature_cols,
            "cohen_d_high_minus_low": (
                means.loc[means["cluster"] == 1, feature_cols].iloc[0]
                - means.loc[means["cluster"] == 0, feature_cols].iloc[0]
            )
            / sds,
        }
    )
    cohen.to_csv(OUT / "cluster_lake_cohen_d.csv", index=False, encoding="utf-8-sig")

    # Stability: random seeds and lake-unit bootstrap.
    seed_rows = []
    for seed in (1, 7, 10, 42, 123, 2026):
        l = KMeans(n_clusters=2, n_init=100, random_state=seed).fit_predict(Z)
        seed_rows.append(
            {"seed": seed, "ARI_vs_main": float(adjusted_rand_score(lab, l))}
        )
    seed_df = pd.DataFrame(seed_rows)
    seed_df.to_csv(OUT / "cluster_lake_seed_stability.csv", index=False, encoding="utf-8-sig")

    rng = np.random.default_rng(20261220)
    boot_rows = []
    for b in range(N_BOOT):
        idx = rng.integers(0, len(Z), len(Z))
        l = KMeans(n_clusters=2, n_init=20, random_state=RANDOM_STATE).fit_predict(Z[idx])
        boot_rows.append(
            {
                "bootstrap": b,
                "ARI_vs_main": float(adjusted_rand_score(lab[idx], l)),
                "silhouette": float(silhouette_score(Z[idx], l)),
            }
        )
    boot_df = pd.DataFrame(boot_rows)
    boot_df.to_csv(OUT / "cluster_lake_bootstrap.csv", index=False, encoding="utf-8-sig")
    boot_ari = boot_df["ARI_vs_main"].to_numpy()

    # Sensitivity: median of station-level features instead of lake-month series.
    alt = station_feature_sensitivity(q, s2w)
    alt = alt.rename(
        columns={
            **{f"{i}_slope": f"{i}_slope_site" for i in INDS},
            **{f"{i}_diff_std": f"{i}_diff_std_site" for i in INDS},
        }
    )
    alt_cols = [f"{i}_slope_site" for i in INDS] + [
        f"{i}_diff_std_site" for i in INDS
    ]
    alt = meta[["waterbody_id", "waterbody_name"]].merge(alt, on="waterbody_id", how="left")
    Zalt = (
        (alt[alt_cols] - alt[alt_cols].mean()) / alt[alt_cols].std(ddof=1)
    ).to_numpy(dtype=float)
    # Rename columns in a copy so orient_low_high can use the standard suffix.
    Zalt_df = pd.DataFrame(Zalt, columns=[c.replace("_site", "") for c in alt_cols])
    Zalt_std = Zalt_df.to_numpy(dtype=float)
    _, _, lab_alt = orient_low_high(
        Zalt_std,
        [f"{i}_slope" for i in INDS] + [f"{i}_diff_std" for i in INDS],
        labels=None,
        n_init=200,
    )
    alt["cluster"] = lab_alt
    alt["cluster_label"] = np.array(["低波动组", "高波动组"])[lab_alt]
    alt.to_csv(
        OUT / "cluster_lake_feature_sensitivity_site_median.csv",
        index=False,
        encoding="utf-8-sig",
    )
    ari_alt = float(adjusted_rand_score(lab, lab_alt))
    alt_sil = float(silhouette_score(Zalt_std, lab_alt))
    pd.DataFrame(
        [
            {
                "definition": "lake_month_median_series",
                "n_units": 75,
                "k2_silhouette": sil2,
                "low_group_n": int((lab == 0).sum()),
                "high_group_n": int((lab == 1).sum()),
                "ARI_vs_primary": 1.0,
            },
            {
                "definition": "median_of_station_level_features",
                "n_units": 75,
                "k2_silhouette": alt_sil,
                "low_group_n": int((lab_alt == 0).sum()),
                "high_group_n": int((lab_alt == 1).sum()),
                "ARI_vs_primary": ari_alt,
            },
        ]
    ).to_csv(OUT / "cluster_lake_sensitivity.csv", index=False, encoding="utf-8-sig")

    # Diagnostics table.
    diag = {
        "lake_units": 75,
        "monitoring_sites": 155,
        "feature_count": 8,
        "lake_indicator_month_cells": int(len(lake)),
        "valid_lake_months": int(lake["value_raw"].notna().sum()),
        "missing_no_observation": int(
            ((lake["value_raw"].isna()) & (lake["n_observed_sites"] == 0)).sum()
        ),
        "dropped_below_half_coverage": int(
            ((lake["value_raw"].isna()) & (lake["n_observed_sites"] > 0)).sum()
        ),
        "best_k_by_silhouette": best_k,
        "best_silhouette": best_sil,
        "k2_silhouette": sil2,
        "low_group_lakes": int((lab == 0).sum()),
        "high_group_lakes": int((lab == 1).sum()),
        "low_group_sites": int(feat.loc[lab == 0, "n_sites"].sum()),
        "high_group_sites": int(feat.loc[lab == 1, "n_sites"].sum()),
        "seed_ari_min": float(seed_df["ARI_vs_main"].min()),
        "bootstrap_n": N_BOOT,
        "bootstrap_ari_median": float(np.median(boot_ari)),
        "bootstrap_ari_p05": float(np.quantile(boot_ari, 0.05)),
        "bootstrap_ari_p95": float(np.quantile(boot_ari, 0.95)),
        "bootstrap_ari_share_ge_0.75": float(np.mean(boot_ari >= 0.75)),
        "station_feature_median_ari": ari_alt,
        "station_feature_median_silhouette": alt_sil,
        "max_abs_feature_correlation": float(
            feat[feature_cols]
            .corr()
            .abs()
            .where(~np.eye(len(feature_cols), dtype=bool))
            .stack()
            .max()
        ),
    }
    pd.DataFrame([{"diagnostic": k, "value": v} for k, v in diag.items()]).to_csv(
        OUT / "cluster_lake_stability.csv", index=False, encoding="utf-8-sig"
    )
    with open(OUT / "cluster_lake_summary.json", "w", encoding="utf-8") as f:
        json.dump(diag, f, ensure_ascii=False, indent=2)

    print("lake-level k selection:\n", kdf.round(3).to_string(index=False))
    print("best k", best_k, "k2 silhouette", round(sil2, 4))
    print("k2 groups (lakes/sites):", diag["low_group_lakes"], diag["low_group_sites"],
          "/", diag["high_group_lakes"], diag["high_group_sites"])
    print("seed ARI min", round(diag["seed_ari_min"], 3))
    print("bootstrap ARI median/p05/share>=.75", round(diag["bootstrap_ari_median"], 3),
          round(diag["bootstrap_ari_p05"], 3),
          round(diag["bootstrap_ari_share_ge_0.75"], 3))
    print("station-feature sensitivity ARI/sil", round(ari_alt, 3), round(alt_sil, 3))
    print("feature means:\n", means.round(3).to_string(index=False))
    print("cohen d:\n", cohen.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
