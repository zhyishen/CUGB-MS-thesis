# -*- coding: utf-8 -*-
"""Exploratory low/high-fluctuation clustering after removing redundant features.

Revision (2026-12-20): the former 20-feature set put three near-duplicate
volatility measures per indicator into the same Euclidean distance.  The
reduced set keeps two interpretable features per indicator (8 total):
  * original AR(1)-MK + Sen trend slope (raw units/month rescaled to /year);
  * standard deviation of first differences of the normalized monthly series.
All features are z-scored.  K-means is run for k=2..8; the best silhouette is
reported, but is weak.  For continuity the two-group solution is retained only
as an exploratory low/high-fluctuation split; it is not used as an official
lake typology or as a downstream modelling input.  Seed and bootstrap
stability are saved alongside the results.
"""
import json
import os
import sys
import warnings
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score

warnings.filterwarnings("ignore")
OUT = "通用/数据/data_revised"
INDS = ["WT", "DO", "TN", "TP"]
RANDOM_STATE = 42
N_BOOT = 100
panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
trend = pd.read_csv(os.path.join(OUT, "trend_matrix.csv"))
sites = sorted(panel.Site.unique())

feat_rows = []
for site in sites:
    q = panel[panel.Site == site].sort_values("date")
    d = {"Site": site}
    for ind in INDS:
        x = q[ind + "_norm"].to_numpy(float)
        # Original AR(1)-MK + Sen trend matrix: sen_slope is raw units/month.
        # Convert to raw units/year for the feature table (z-scoring removes units).
        slope = trend[(trend.Site == site) & (trend.indicator == ind)].sen_slope.iloc[0] * 12.0
        d[ind + "_sen_year"] = float(slope)
        d[ind + "_diff_std"] = float(np.diff(x).std(ddof=1))
    feat_rows.append(d)
feat = pd.DataFrame(feat_rows).sort_values("Site").reset_index(drop=True)
feature_cols = [i + "_sen_year" for i in INDS] + [i + "_diff_std" for i in INDS]
Z = ((feat[feature_cols] - feat[feature_cols].mean()) / feat[feature_cols].std(ddof=1)).to_numpy(float)
feat.to_csv(os.path.join(OUT, "cluster_features.csv"), index=False, encoding="utf-8-sig")

ks = []
for k in range(2, 9):
    km = KMeans(n_clusters=k, n_init=80, random_state=RANDOM_STATE).fit(Z)
    ks.append(dict(k=k, silhouette_score=float(silhouette_score(Z, km.labels_)),
                   inertia=float(km.inertia_)))
kdf = pd.DataFrame(ks)
kdf.to_csv(os.path.join(OUT, "cluster_k_selection.csv"), index=False, encoding="utf-8-sig")
best_k = int(kdf.loc[kdf.silhouette_score.idxmax(), "k"])
print("k selection:\n", kdf.round(3).to_string(index=False), "\nbest by silhouette:", best_k)

# Two-group solution is exploratory only and ordered by overall fluctuation.
km2 = KMeans(n_clusters=2, n_init=200, random_state=RANDOM_STATE).fit(Z)
raw_lab = km2.labels_
vol = feat[[i + "_diff_std" for i in INDS]].mean(axis=1).to_numpy()
means_vol = {c: vol[raw_lab == c].mean() for c in (0, 1)}
low_raw = min(means_vol, key=means_vol.get)
lab = np.where(raw_lab == low_raw, 0, 1)  # 0 = lower fluctuation group, 1 = higher
labels_text = np.array(["低波动组", "高波动组"])[lab]
sil2 = float(silhouette_score(Z, lab))

meta = panel.groupby("Site")[["Longitude", "Latitude", "Province", "Basin", "Type"]].first().reset_index()
cr = meta.copy()
cr["cluster"] = lab
cr["cluster_label"] = labels_text
centers = np.vstack([Z[lab == c].mean(axis=0) for c in (0, 1)])
cr["dist_to_center"] = np.sqrt(((Z - centers[lab]) ** 2).sum(axis=1))
cr = cr.sort_values("Site").reset_index(drop=True)
cr.to_csv(os.path.join(OUT, "cluster_results.csv"), index=False, encoding="utf-8-sig")

m = feat.merge(cr[["Site", "cluster", "cluster_label"]], on="Site")
means = m.groupby(["cluster", "cluster_label"], sort=True)[feature_cols].mean()
means.to_csv(os.path.join(OUT, "cluster_feature_means.csv"), encoding="utf-8-sig")
sds = feat[feature_cols].std(ddof=1)
cohend = (feat.assign(cluster=lab).groupby("cluster")[feature_cols].mean().iloc[1]
          - feat.assign(cluster=lab).groupby("cluster")[feature_cols].mean().iloc[0]) / sds

# Stability diagnostics: random seeds and nonparametric bootstrap.
seed_rows = []
for seed in (1, 7, 10, 42, 123, 2026):
    l = KMeans(n_clusters=2, n_init=100, random_state=seed).fit_predict(Z)
    seed_rows.append(dict(seed=seed, ARI_vs_main=float(adjusted_rand_score(lab, l))))
rng = np.random.default_rng(20261220)
boot_ari, boot_sil = [], []
for b in range(N_BOOT):
    idx = rng.integers(0, len(Z), len(Z))
    l = KMeans(n_clusters=2, n_init=20, random_state=RANDOM_STATE).fit_predict(Z[idx])
    boot_ari.append(float(adjusted_rand_score(lab[idx], l)))
    boot_sil.append(float(silhouette_score(Z[idx], l)))
summary = {
    "n_lakes": int(len(feat)), "feature_count": len(feature_cols),
    "feature_names": feature_cols, "best_k_by_silhouette": best_k,
    "best_silhouette": float(kdf.silhouette_score.max()),
    "exploratory_k": 2, "silhouette_k2": sil2,
    "cluster_counts": {"低波动组": int((lab == 0).sum()), "高波动组": int((lab == 1).sum())},
    "mean_abs_cohen_d_slope": float(cohend[[i + "_sen_year" for i in INDS]].abs().mean()),
    "mean_abs_cohen_d_diff_std": float(cohend[[i + "_diff_std" for i in INDS]].abs().mean()),
    "seed_ari_min": float(min(r["ARI_vs_main"] for r in seed_rows)),
    "bootstrap_n": N_BOOT,
    "bootstrap_ari_p05": float(np.quantile(boot_ari, .05)),
    "bootstrap_ari_median": float(np.median(boot_ari)),
    "bootstrap_ari_p95": float(np.quantile(boot_ari, .95)),
    "bootstrap_ari_share_ge_0.75": float(np.mean(np.array(boot_ari) >= .75)),
    "note": "exploratory only; weak and unstable cluster structure; not a formal lake typology",
}
with open(os.path.join(OUT, "cluster_summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
with open(os.path.join(OUT, "cluster_stability.csv"), "w", encoding="utf-8-sig") as f:
    f.write("diagnostic,value\n")
    for key in ("best_k_by_silhouette", "best_silhouette", "silhouette_k2",
                "mean_abs_cohen_d_slope", "mean_abs_cohen_d_diff_std", "seed_ari_min",
                "bootstrap_ari_p05", "bootstrap_ari_median", "bootstrap_ari_p95",
                "bootstrap_ari_share_ge_0.75"):
        f.write(f"{key},{summary[key]}\n")
pdx = pd.DataFrame(seed_rows); pdx.to_csv(os.path.join(OUT, "cluster_seed_stability.csv"), index=False, encoding="utf-8-sig")
print("exploratory k=2 sizes", summary["cluster_counts"], "silhouette", round(sil2, 4))
print("mean |Cohen d|: slopes", round(summary["mean_abs_cohen_d_slope"], 3),
      "diff_sd", round(summary["mean_abs_cohen_d_diff_std"], 3))
print("all feature |Cohen d|:\n", cohend.abs().round(2).to_string())
print("stability:", json.dumps({k: summary[k] for k in ("seed_ari_min", "bootstrap_ari_p05", "bootstrap_ari_median", "bootstrap_ari_p95", "bootstrap_ari_share_ge_0.75")}, ensure_ascii=False))
