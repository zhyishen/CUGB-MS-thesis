# -*- coding: utf-8 -*-
"""Implement GWR (adaptive bisquare) and validate against the archived model_compare_spatial GWR."""
import numpy as np, pandas as pd, math, sys, time

INDS = ["WT", "DO", "TN", "TP"]
tm = pd.read_csv("data/trend_matrix.csv")
long = pd.read_csv("data/standardized_long_dataset.csv", parse_dates=["date"])
base = long.groupby("Site")[INDS].mean()


def haversine(lon, lat):
    R = 6371.0
    lon = np.radians(lon); lat = np.radians(lat)
    dlon = lon[:, None] - lon[None, :]
    dlat = lat[:, None] - lat[None, :]
    a = np.sin(dlat / 2) ** 2 + np.cos(lat)[:, None] * np.cos(lat)[None, :] * np.sin(dlon / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def adaptive_weights(D, b):
    """bisquare adaptive weights; b nearest neighbours including self."""
    n = D.shape[0]
    # distance to the b-th nearest neighbour (including self)
    dsort = np.partition(D, b - 1, axis=1)[:, b - 1]
    dmax = dsort[:, None]
    u = D / np.maximum(dmax, 1e-9)
    W = np.where(u < 1, (1 - u ** 2) ** 2, 0.0)
    return W


def gwr_fit(D, y, X, b, W=None):
    n, p = X.shape
    if W is None:
        W = adaptive_weights(D, b)
    # XtWX: n x p x p
    XtWX = np.einsum("ij,jk,jl->ikl", W, X, X)
    XtWy = np.einsum("ij,jk,j->ik", W, X, y)
    beta = np.linalg.solve(XtWX, XtWy[..., None])[..., 0]  # n x p
    yhat = np.einsum("ik,ik->i", X, beta)
    resid = y - yhat
    rss = float(np.sum(resid ** 2))
    # trace(S): sum_i w_ii * x_i^T (X^T W_i X)^-1 x_i
    invA_x = np.linalg.solve(XtWX, X[..., None])[..., 0]  # n x p
    hdiag = np.einsum("ik,ik->i", X, invA_x) * np.diag(W)
    trS = float(hdiag.sum())
    r2 = 1 - rss / float(np.sum((y - y.mean()) ** 2))
    adj = 1 - (1 - r2) * (n - 1) / (n - trS - 1)
    # Gaussian AICc (same formula for OLS/GWR/MGWR)
    if n - trS - 2 > 0:
        aicc = n * np.log(2 * np.pi) + n * np.log(rss / n) + n + 2 * n * (trS + 1) / (n - trS - 2)
    else:
        aicc = np.inf
    # local standard errors
    B = np.einsum("ij,jk,jl->ikl", W ** 2, X, X)
    invA = np.linalg.inv(XtWX)
    C = invA @ B @ invA
    sigma2 = rss / (n - trS)
    se = np.sqrt(np.maximum(np.diagonal(C, axis1=1, axis2=2), 0) * sigma2)
    tval = beta / np.maximum(se, 1e-15)
    return {"beta": beta, "yhat": yhat, "resid": resid, "rss": rss, "r2": r2,
            "adj": adj, "aicc": aicc, "trS": trS, "se": se, "t": tval,
            "sigma2": sigma2, "W": W}


if __name__ == "__main__":
    ind = "WT"
    sub = tm[tm.indicator == ind].reset_index(drop=True)
    coords = sub[["Longitude", "Latitude"]].values
    D = haversine(coords[:, 0], coords[:, 1])
    y = sub["sen_slope"].values
    v = sub["Site"].map(base[ind]).values.astype(float)
    vz = (v - v.mean()) / v.std(ddof=1)
    X = np.column_stack([vz, np.ones(len(y))])
    print("target GWR R2 0.375727, adj 0.337636, AICc -1384.565, RMSE 0.035296")
    best = None
    recs = []
    for b in range(8, len(y) + 1):
        r = gwr_fit(D, y, X, b)
        rmse = math.sqrt(r["rss"] / len(y))
        recs.append((b, r["r2"], r["adj"], r["aicc"], rmse, r["trS"]))
        if abs(r["r2"] - 0.375727) < (1e-6 if best is None else best[0]):
            best = (abs(r["r2"] - 0.375727), b, r)
    recs = pd.DataFrame(recs, columns=["b", "r2", "adj", "aicc", "rmse", "trS"])
    print(recs.sort_values("r2", key=lambda s: (s - 0.375727).abs()).head(8).to_string(index=False))
    print("min AICc b:", recs.loc[recs.aicc.idxmin()].to_dict())
    print("closest R2 b:", best[1], "r2", best[2]["r2"], "adj", best[2]["adj"], "aicc", best[2]["aicc"], "rmse", math.sqrt(best[2]["rss"] / len(y)))
