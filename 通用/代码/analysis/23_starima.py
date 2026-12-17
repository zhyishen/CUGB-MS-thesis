# -*- coding: utf-8 -*-
"""STAR(1) / AR(1) models on the revised panel: coefficients, per-lake R2 and 2023 holdout."""
import os, math
import numpy as np, pandas as pd

INDS = ["WT", "DO", "TN", "TP"]


def haversine_km(lon, lat):
    R = 6371.0
    lon = np.radians(np.asarray(lon)); lat = np.radians(np.asarray(lat))
    dlon = lon[:, None] - lon[None, :]
    dlat = lat[:, None] - lat[None, :]
    a = np.sin(dlat / 2) ** 2 + np.cos(lat)[:, None] * np.cos(lat)[None, :] * np.sin(dlon / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(np.clip(a, 0, 1)))


def build_W(coords, k=5):
    D = haversine_km(coords[:, 0], coords[:, 1])
    n = len(coords)
    W = np.zeros((n, n))
    for i in range(n):
        idx = np.argsort(D[i])[1:k + 1]
        inv = 1.0 / np.maximum(D[i, idx], 1e-6)
        W[i, idx] = inv / inv.sum()
    return W, D


def design(y_lag, W=None):
    cols = [np.ones(y_lag.size), y_lag.ravel()]
    if W is not None:
        cols.append((y_lag @ W.T).ravel())
    return np.column_stack(cols)


def fit_ols(X, y):
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(y) - X.shape[1]
    s2 = float(resid @ resid) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    p = 2 * (1 - 0.5 * (1 + np.array([math.erf(abs(v) / math.sqrt(2)) for v in t])))
    return beta, se, t, p, resid, s2


def summarize(mat, W, use_w):
    T, N = mat.shape
    X = design(mat[:-1], W if use_w else None)
    y = mat[1:].ravel()
    beta, se, t, p, resid, s2 = fit_ols(X, y)
    yhat = (X @ beta).reshape(T - 1, N)
    res = mat[1:] - yhat
    rss = float((res ** 2).sum())
    sst = float(((mat[1:] - mat[1:].mean()) ** 2).sum())
    r2 = 1 - rss / sst
    rmse = float(np.sqrt((res ** 2).mean()))
    mae = float(np.abs(res).mean())
    r2lake = np.full(N, np.nan)
    for j in range(N):
        sse = (res[:, j] ** 2).sum()
        tot = ((mat[1:, j] - mat[1:, j].mean()) ** 2).sum()
        if tot > 0:
            r2lake[j] = 1 - sse / tot
    return dict(beta=beta, se=se, t=t, p=p, r2=r2, rmse=rmse, mae=mae, resid=res,
                yhat=yhat, r2lake=r2lake, s2=s2)


def holdout(mat, W, n_train=84):
    out = {}
    for name, use_w in (("AR(1)", False), ("STARIMA", True)):
        Wx = W if use_w else None
        Xtr = design(mat[:n_train - 1], Wx)
        btr, *_ = np.linalg.lstsq(Xtr, mat[1:n_train].ravel(), rcond=None)
        Xte = design(mat[n_train - 1:-1], Wx)
        yte = mat[n_train:]
        pred = (Xte @ btr).reshape(yte.shape)
        res = yte - pred
        rmse = float(np.sqrt((res ** 2).mean())); mae = float(np.abs(res).mean())
        sst = float(((yte - yte.mean()) ** 2).sum())
        r2 = 1 - float((res ** 2).sum()) / sst if sst > 0 else np.nan
        # per-lake test R2, only lakes with non-zero 2023 variance
        r2l = []
        for j in range(yte.shape[1]):
            tot = ((yte[:, j] - yte[:, j].mean()) ** 2).sum()
            if tot > 0:
                r2l.append(1 - ((res[:, j] ** 2).sum()) / tot)
        out[name] = dict(test_R2=r2, test_RMSE=rmse, test_MAE=mae,
                         test_median_lake_R2=float(np.nanmedian(r2l)),
                         n_test_lakes_nonzero=len(r2l))
    return out


if __name__ == "__main__":
    OUT = "通用/数据/data_revised"
    panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
    sites = sorted(panel.Site.unique())
    coords = panel.groupby("Site")[["Longitude", "Latitude"]].first().loc[sites].to_numpy()
    W, D = build_W(coords, k=5)
    print("W", W.shape, "row sums min/max", W.sum(1).min(), W.sum(1).max(), "diag max", np.diag(W).max())
    # save W
    pd.DataFrame(W).to_csv(os.path.join(OUT, "spatial_W_knn5.csv"), index=False)
    dates = pd.date_range("2016-01-01", "2023-12-01", freq="MS")
    mats = {}
    for ind in INDS:
        m = (panel.pivot_table(index="date", columns="Site", values=ind + "_norm")
             .reindex(dates)[sites].to_numpy())
        mats[ind] = m
        assert not np.isnan(m).any()
    coef_rows, lake_rows, cmp_rows, fitted_rows = [], [], [], []
    for ind in INDS:
        m = mats[ind]
        for name, use_w in (("AR(1)", False), ("STARIMA", True)):
            s = summarize(m, W, use_w)
            for k, term in enumerate(["const", "Phi1_temporal_lag", "Theta1_spatial_lag"][:len(s["beta"])]):
                coef_rows.append(dict(indicator=ind, model=name, term=term, coef=s["beta"][k], std_err=s["se"][k],
                                      t_value=s["t"][k], p_value=s["p"][k], model_R2=s["r2"]))
            cm = dict(indicator=ind, model=name, R2=s["r2"], RMSE=s["rmse"], MAE=s["mae"],
                      median_lake_R2=float(np.nanmedian(s["r2lake"])),
                      neg_lake_R2=int((s["r2lake"] < 0).sum()))
            cm.update(holdout(m, W)[name])
            cmp_rows.append(cm)
            if use_w:
                for j, site in enumerate(sites):
                    lake_rows.append(dict(indicator=ind, Site=site, R2_one_step=float(s["r2lake"][j])))
                # save the one-step fitted series (t = 2..96) for the example figure
                for ti in range(1, m.shape[0]):
                    for j, site in enumerate(sites):
                        fitted_rows.append(dict(indicator=ind, Site=site, date=dates[ti],
                                                observed=float(m[ti, j]), fitted=float(s["yhat"][ti - 1, j]),
                                                residual=float(s["resid"][ti - 1, j])))
                print("\n", ind, "STAR(1):", dict(zip(["const", "Phi1", "Theta1"], np.round(s["beta"], 4))),
                      "se", np.round(s["se"], 4), "t", np.round(s["t"], 2), "p", s["p"],
                      "R2", round(s["r2"], 4), "median lake R2", round(float(np.nanmedian(s["r2lake"])), 3),
                      "neg", int((s["r2lake"] < 0).sum()))
            else:
                print(ind, "AR(1):", np.round(s["beta"], 4), "R2", round(s["r2"], 4),
                      "median lake R2", round(float(np.nanmedian(s["r2lake"])), 3))
    coef = pd.DataFrame(coef_rows)
    coef.to_csv(os.path.join(OUT, "starima_coefficients.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(lake_rows).to_csv(os.path.join(OUT, "starima_r2_by_lake.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(fitted_rows).to_csv(os.path.join(OUT, "starima_fitted.csv"), index=False, encoding="utf-8-sig")
    cmp = pd.DataFrame(cmp_rows)
    cmp.to_csv(os.path.join(OUT, "model_compare_temporal.csv"), index=False, encoding="utf-8-sig")
    print("\n", cmp.round(4).to_string(index=False))
    # per-lake distribution for WT etc.
    l = pd.DataFrame(lake_rows)
    for ind in INDS:
        v = l[l.indicator == ind].R2_one_step
        print(ind, "lake R2 q05/q50/q95", np.round(v.quantile([.05, .5, .95]).values, 3),
              "neg", int((v < 0).sum()), "0.6-0.8", int(((v >= .6) & (v < .8)).sum()))
