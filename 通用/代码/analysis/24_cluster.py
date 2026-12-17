# -*- coding: utf-8 -*-
"""K-Means evolution-pattern clustering on the revised 155-lake panel."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from importlib import util
spec = util.spec_from_file_location("tl", os.path.join(os.path.dirname(__file__), "21_trend_lib.py"))
tl = util.module_from_spec(spec); spec.loader.exec_module(tl)

OUT = "通用/数据/data_revised"
INDS = ["WT", "DO", "TN", "TP"]
panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
sites = sorted(panel.Site.unique())
fft = pd.read_csv(os.path.join(OUT, "fft_features.csv"))
ann = fft.pivot(index="Site", columns="indicator", values="annual_amplitude")

feat_rows = []
for site, q in panel.groupby("Site", sort=False):
    q = q.sort_values("date")
    d = {"Site": site}
    for ind in INDS:
        x = q[ind + "_norm"].to_numpy(float)
        d[ind + "_diff_mean"] = float(np.diff(x).mean())
        d[ind + "_diff_std"] = float(np.diff(x).std(ddof=1))
        t = np.arange(len(x), dtype=float)
        b, a = np.polyfit(t, x, 1)
        resid = x - (a + b * t)
        d[ind + "_resid_std"] = float(resid.std(ddof=1))
        d[ind + "_sen_norm"] = tl.sen_slope(x)
        d[ind + "_annual_amp"] = float(ann.loc[site, ind])
    feat_rows.append(d)
feat = pd.DataFrame(feat_rows).sort_values("Site").reset_index(drop=True)
feature_cols = [c for c in feat.columns if c != "Site"]
# z-score
Z = (feat[feature_cols] - feat[feature_cols].mean()) / feat[feature_cols].std(ddof=1)
Z = Z.to_numpy(float)
feat.to_csv(os.path.join(OUT, "cluster_features.csv"), index=False, encoding="utf-8-sig")
np.save(os.path.join(OUT, "_cluster_Z.npy"), Z)


def kmeanspp(X, k, rng):
    n = len(X)
    centers = [X[rng.integers(n)]]
    d2 = np.sum((X - centers[0]) ** 2, axis=1)
    for _ in range(1, k):
        probs = d2 / d2.sum()
        c = X[rng.choice(n, p=probs)]
        centers.append(c)
        d2 = np.minimum(d2, np.sum((X - c) ** 2, axis=1))
    return np.array(centers)


def kmeans(X, k, n_init=100, max_iter=300, seed=42):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(n_init):
        C = kmeanspp(X, k, rng)
        for it in range(max_iter):
            dist = ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2)
            lab = dist.argmin(axis=1)
            newC = np.array([X[lab == j].mean(axis=0) if (lab == j).any() else C[j] for j in range(k)])
            if np.allclose(newC, C, atol=1e-10):
                break
            C = newC
        dist = ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2)
        lab = dist.argmin(axis=1)
        inertia = float(dist.min(axis=1).sum())
        if best is None or inertia < best[0]:
            best = (inertia, lab.copy(), C.copy())
    return best


def silhouette(X, lab):
    D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(axis=2))
    n = len(X)
    s = np.zeros(n)
    for i in range(n):
        a = D[i, lab == lab[i]].sum() / max((lab == lab[i]).sum() - 1, 1)
        b = min(D[i, lab == j].mean() for j in set(lab) if j != lab[i])
        s[i] = (b - a) / max(a, b) if max(a, b) > 0 else 0
    return s


results = []
for k in range(2, 9):
    inertia, lab, C = kmeans(Z, k, n_init=80, seed=42)
    sil = silhouette(Z, lab).mean()
    results.append((k, float(sil), inertia))
    print("k", k, "silhouette", round(float(sil), 4), "inertia", round(inertia, 1))
ks = pd.DataFrame(results, columns=["k", "silhouette_score", "inertia"])
ks.to_csv(os.path.join(OUT, "cluster_k_selection.csv"), index=False, encoding="utf-8-sig")
best_k = int(ks.loc[ks.silhouette_score.idxmax(), "k"])
print("best k", best_k)
inertia, lab, C = kmeans(Z, best_k, n_init=200, seed=42)
# order clusters by size descending? keep kmeans labels but remap by size so 0 = largest
sizes = pd.Series(lab).value_counts().sort_values(ascending=False)
remap = {old: new for new, old in enumerate(sizes.index)}
lab = np.array([remap[v] for v in lab])
sil = silhouette(Z, lab)
print("cluster sizes", pd.Series(lab).value_counts().sort_index().to_dict(), "overall silhouette", round(float(sil.mean()), 4))
meta = panel.groupby("Site")[["Longitude", "Latitude", "Province", "Basin", "Type"]].first().reset_index()
cr = meta.copy(); cr["cluster"] = lab
# distance to own center using the remapped center order
inv = {new: old for old, new in remap.items()}
dist = np.sqrt(((Z - C[[inv[c] for c in lab]]) ** 2).sum(axis=1))
cr["dist_to_center"] = dist
cr = cr.sort_values("Site").reset_index(drop=True)
cr.to_csv(os.path.join(OUT, "cluster_results.csv"), index=False, encoding="utf-8-sig")
# cluster feature means on original scale
m = feat.merge(cr[["Site", "cluster"]], on="Site")
means = m.groupby("cluster")[feature_cols].mean()
means.to_csv(os.path.join(OUT, "cluster_feature_means.csv"), encoding="utf-8-sig")
print("\ncluster feature means (selected):")
sel = ["WT_annual_amp", "DO_diff_std", "TN_diff_std", "TP_resid_std", "WT_resid_std", "DO_annual_amp", "TN_annual_amp", "TP_annual_amp"]
print(means[sel].round(4).to_string())
for c in means.index:
    print("cluster", c, "n", int((lab == c).sum()))
# ratio high/low if k=2
if best_k == 2:
    print("ratios c1/c0", (means.iloc[1] / means.iloc[0])[sel].round(2).to_dict())
# save labels for plotting
print("\nSaved cluster outputs for k=", best_k)
