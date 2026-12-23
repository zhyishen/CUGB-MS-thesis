# -*- coding: utf-8 -*-
"""Module 2 pre-study: rate statistics, FFT bands, lake clustering and anomaly screening."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
from scipy.stats import skew, kurtosis

from common import OUT_DIR, INDS, load_rates, load_panel

# Feature set used for lake-level dynamic clustering (z-scored within indicator,
# then averaged over WT/DO/TN/TP so that lake patterns are not dominated by one indicator).
CLUSTER_FEATURES = [
    "monthly_std", "monthly_kurtosis", "monthly_p95_abs",
    "annual_std", "annual_mean_abs", "hf_share", "spectral_entropy",
]


def fft_features(v):
    v = np.asarray(v, float)
    n = len(v)
    vc = v - v.mean()
    win = np.hanning(n)
    spec = np.abs(np.fft.rfft(vc * win)) ** 2
    freq = np.fft.rfftfreq(n, d=1.0)  # cycles per month
    f = freq[1:]
    p = spec[1:]
    periods = 1.0 / f
    total = p.sum()
    if total <= 0:
        return dict(hf_share=np.nan, mid_share=np.nan, lf_share=np.nan,
                    spectral_entropy=np.nan, dom_period=np.nan)
    high = p[(periods >= 2) & (periods <= 6)].sum() / total
    mid = p[(periods > 6) & (periods <= 18)].sum() / total
    low = p[periods > 18].sum() / total
    pn = p / total
    entropy = 0.0
    nz = pn > 0
    entropy = -(pn[nz] * np.log(pn[nz])).sum() / np.log(len(pn))
    return dict(hf_share=high, mid_share=mid, lf_share=low,
                spectral_entropy=entropy, dom_period=periods[np.argmax(p)])


def series_features(rm, ra):
    rows = []
    for ind in INDS:
        r1 = {s: g.sort_values("date")["rate"].to_numpy(float)
              for s, g in rm[rm.indicator == ind].groupby("Site")}
        r12 = {s: g.sort_values("date")["rate"].to_numpy(float)
               for s, g in ra[ra.indicator == ind].groupby("Site")}
        for site in sorted(r1):
            a = r1[site]
            b = r12[site]
            fft = fft_features(a)
            rows.append({
                "Site": site, "indicator": ind,
                "monthly_mean": a.mean(), "monthly_std": a.std(ddof=1),
                "monthly_abs_mean": np.abs(a).mean(),
                "monthly_skew": float(skew(a)),
                "monthly_kurtosis": float(kurtosis(a, fisher=True)),
                "monthly_p95_abs": float(np.quantile(np.abs(a), 0.95)),
                "annual_mean": b.mean(), "annual_mean_abs": abs(b.mean()),
                "annual_std": b.std(ddof=1),
                "annual_kurtosis": float(kurtosis(b, fisher=True)),
                "annual_p95_abs": float(np.quantile(np.abs(b), 0.95)),
                **fft,
            })
    return pd.DataFrame(rows)


def lake_feature_matrix(series_feat):
    """z-score each base feature within each indicator, then average across indicators."""
    sf = series_feat.copy()
    zcols = ["z_" + c for c in CLUSTER_FEATURES]
    for ind in INDS:
        m = sf["indicator"] == ind
        for col in CLUSTER_FEATURES:
            z = (sf.loc[m, col] - sf.loc[m, col].mean()) / sf.loc[m, col].std(ddof=1)
            sf.loc[m, "z_" + col] = z
    lake = sf.groupby("Site")[zcols].mean().reset_index()
    lake.columns = ["Site"] + CLUSTER_FEATURES
    return sf, lake


def choose_k(lake):
    X = lake[CLUSTER_FEATURES].to_numpy(float)
    res = []
    for k in range(2, 7):
        km = KMeans(n_clusters=k, n_init=100, random_state=42).fit(X)
        sil = silhouette_score(X, km.labels_)
        res.append({"k": k, "silhouette": sil,
                    "sizes": ",".join(str(x) for x in np.bincount(km.labels_))})
    return pd.DataFrame(res)


def main():
    rm = load_rates("monthly")
    ra = load_rates("annual")
    sf = series_features(rm, ra)
    sf.to_csv(OUT_DIR / "rate_features_by_series.csv", index=False, encoding="utf-8-sig")

    sfz, lake = lake_feature_matrix(sf)
    ks = choose_k(lake)
    ks.to_csv(OUT_DIR / "cluster_k_selection.csv", index=False, encoding="utf-8-sig")
    print("\nK selection:\n", ks.round(3).to_string(index=False))

    # k=3 is the interpretable three-type scheme motivated by the proposal;
    # store silhouette for all k so the choice can be audited.
    k = 3
    X = lake[CLUSTER_FEATURES].to_numpy(float)
    km = KMeans(n_clusters=k, n_init=100, random_state=42).fit(X)
    lake["cluster_raw"] = km.labels_

    prof = lake.groupby("cluster_raw")[CLUSTER_FEATURES].mean()
    prof["n"] = lake.groupby("cluster_raw").size()
    print("\nCluster profile (standardized-averaged features):\n", prof.round(2).to_string())

    # Interpretation of the three clusters from their observed profile:
    # assign names after inspecting the centroids (fallback names stay numeric).
    prof2 = prof.copy()
    prof2["activity"] = prof2[["monthly_std", "hf_share", "annual_std", "annual_mean_abs"]].mean(axis=1)
    prof2["jump_score"] = prof2[["monthly_kurtosis", "monthly_p95_abs"]].mean(axis=1)
    print("\nScores:\n", prof2[["n", "activity", "jump_score"]].round(2).to_string())

    # The three-cluster exploratory split has one low-activity cluster (gradual
    # stable), one high-activity, high-frequency cluster, and one intermediate
    # cluster whose power is more concentrated at low frequency.  The third
    # cluster is therefore not forced to be a "jump-risk" class; extreme
    # behaviour is screened separately with IsolationForest.
    c_high = prof2["activity"].idxmax()
    c_stable = prof2["activity"].idxmin()
    c_low = [c for c in prof2.index if c not in (c_high, c_stable)][0]
    names = {int(c_high): "高频强波动型", int(c_stable): "渐变稳定型",
             int(c_low): "低频缓变型"}
    lake["cluster_name"] = lake["cluster_raw"].map(names)

    # IsolationForest on the same standardized lake-level dynamic features.
    iso = IsolationForest(n_estimators=500, contamination=0.06, random_state=42,
                          n_jobs=-1)
    iso.fit(X)
    lake["iso_score"] = -iso.decision_function(X)   # larger = more anomalous
    lake["iso_flag"] = iso.predict(X) == -1
    print("\nanomalies:", int(lake.iso_flag.sum()), "/", len(lake))
    print(lake.loc[lake.iso_flag, ["Site", "cluster_name", "iso_score"]].sort_values("iso_score", ascending=False).to_string(index=False))

    pca = PCA(n_components=2).fit(X)
    coords = pca.transform(X)
    lake["PC1"] = coords[:, 0]
    lake["PC2"] = coords[:, 1]
    meta = pd.read_csv(OUT_DIR / "rate_meta.csv", encoding="utf-8-sig")
    lake = lake.merge(meta, on="Site", how="left")
    lake.to_csv(OUT_DIR / "lake_dynamic_clusters.csv", index=False, encoding="utf-8-sig")

    prof_out = prof.copy()
    prof_out["cluster_name"] = [names.get(int(i), "?") for i in prof.index]
    prof_out.to_csv(OUT_DIR / "cluster_profiles.csv", encoding="utf-8-sig")
    print("\nPCA explained:", np.round(pca.explained_variance_ratio_, 3))
    print("cluster counts:\n", lake.cluster_name.value_counts().to_string())

    # FFT band summaries
    bandlong = sf.melt(id_vars=["Site", "indicator"],
                       value_vars=["hf_share", "mid_share", "lf_share"],
                       var_name="band", value_name="share")
    band_sum = bandlong.groupby(["indicator", "band"])["share"].agg(["mean", "std"]).reset_index()
    band_sum.to_csv(OUT_DIR / "fft_band_summary.csv", index=False, encoding="utf-8-sig")
    return lake, sf, band_sum


if __name__ == "__main__":
    main()
