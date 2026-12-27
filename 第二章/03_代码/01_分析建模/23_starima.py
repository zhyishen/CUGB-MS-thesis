# -*- coding: utf-8 -*-
"""Revised STAR(1) / AR(1) models for Chapter 2 (season and lake fixed effects).

Specification (per indicator, normalized panel, T=96 months, N=155 monitoring sites belonging to 75 lakes):
    y_it = alpha_i + delta_month(t) + Phi1*y_i,t-1
           + Theta1*(W y_{.,t-1})_i + eps_it
where alpha_i are lake fixed effects, delta_month are calendar-month fixed
effects, W is the row-normalized K=5 inverse-distance weight matrix.  AR(1)
is the nested model without Theta1.  Standard errors are clustered by lake.
The 2023 holdout re-estimates all coefficients (including fixed effects) on
2016-2022 and evaluates one-step-ahead predictions using observed lags.
"""
import os, math
import numpy as np, pandas as pd
import statsmodels.api as sm

INDS = ["WT", "DO", "TN", "TP"]
OUT = "第二章/02_数据/分析结果"
DATES = pd.date_range("2016-01-01", "2023-12-01", freq="MS")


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


def design(m, first_outcome, last_outcome, W, spatial):
    """Rows for outcome months first_outcome..last_outcome (inclusive).

    Each outcome row uses the immediately preceding month's own and spatial
    lags.  Fixed-effect dummies are expressed relative to Jan / lake 0.
    """
    N = m.shape[1]
    lags = m[first_outcome - 1:last_outcome]
    y = m[first_outcome:last_outcome + 1].reshape(-1)
    months = np.repeat(DATES[first_outcome:last_outcome + 1].month.values, N)
    lakes = np.tile(np.arange(N), last_outcome - first_outcome + 1)
    own = lags.reshape(-1)
    spatial_lag = (lags @ W.T).reshape(-1)
    cols = [np.ones(len(y)), own]
    if spatial:
        cols.append(spatial_lag)
    cols += [(months == k).astype(float) for k in range(2, 13)]
    cols += [(lakes == j).astype(float) for j in range(1, N)]
    return np.column_stack(cols), y, lakes


def fit_model(m, W, spatial, first_outcome=1, last_outcome=95, cluster=True):
    X, y, lakes = design(m, first_outcome, last_outcome, W, spatial)
    model = sm.OLS(y, X)
    if cluster:
        fit = model.fit(cov_type="cluster", cov_kwds={"groups": lakes})
    else:
        fit = model.fit()
    return fit, X, y, lakes


def metrics(fit, X, y, lakes, m, first_outcome, last_outcome):
    pred = fit.predict(X)
    resid = y - pred
    N = m.shape[1]
    # Within-lake R2 relative to each lake's own mean over the same outcome months.
    outcome = m[first_outcome:last_outcome + 1]
    r2lake = np.full(N, np.nan)
    for j in range(N):
        sse = float((resid[lakes == j] ** 2).sum())
        tot = float(((outcome[:, j] - outcome[:, j].mean()) ** 2).sum())
        if tot > 0:
            r2lake[j] = 1 - sse / tot
    sst_within = float(np.nansum([((outcome[:, j] - outcome[:, j].mean()) ** 2).sum() for j in range(N)]))
    return dict(pred=pred, resid=resid, r2lake=r2lake,
                R2=1 - float(resid @ resid) / sst_within,
                RMSE=float(np.sqrt(np.mean(resid ** 2))),
                MAE=float(np.mean(np.abs(resid))))


if __name__ == "__main__":
    panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
    sites = sorted(panel.Site.unique())
    N = len(sites)
    coords = panel.groupby("Site")[["Longitude", "Latitude"]].first().loc[sites].to_numpy()
    W, D = build_W(coords, k=5)
    print("W", W.shape, "row sums min/max", W.sum(1).min(), W.sum(1).max(), "diag max", np.diag(W).max())
    pd.DataFrame(W).to_csv(os.path.join(OUT, "spatial_W_knn5.csv"), index=False)

    coef_rows, lake_rows, cmp_rows, fitted_rows = [], [], [], []
    for ind in INDS:
        m = (panel.pivot_table(index="date", columns="Site", values=ind + "_norm")
             .reindex(DATES)[sites].to_numpy(float))
        assert not np.isnan(m).any()
        for name, spatial in (("AR(1)", False), ("STARIMA", True)):
            fit, X, y, lakes = fit_model(m, W, spatial)
            met = metrics(fit, X, y, lakes, m, 1, 95)
            b, se, tv, pv = fit.params, fit.bse, fit.tvalues, fit.pvalues
            n_terms = 3 if spatial else 2
            for k, term in enumerate(["const", "Phi1_temporal_lag", "Theta1_spatial_lag"][:n_terms]):
                coef_rows.append(dict(indicator=ind, model=name, term=term, coef=float(b[k]),
                                      std_err=float(se[k]), t_value=float(tv[k]),
                                      p_value=float(pv[k]), model_R2=float(met["R2"]),
                                      se_type="cluster_by_lake", month_fe=True, lake_fe=True))
            # 2023 holdout: outcomes months 84..95 = 2023-01..2023-12.
            ftr, *_ = fit_model(m, W, spatial, 1, 83, cluster=False)
            Xte, yte, lte = design(m, 84, 95, W, spatial)
            pte = ftr.predict(Xte)
            rte = yte - pte
            r2l = []
            for j in range(N):
                tot = float(((yte[lte == j] - yte[lte == j].mean()) ** 2).sum())
                if tot > 0:
                    r2l.append(1 - float((rte[lte == j] ** 2).sum()) / tot)
            cm = dict(indicator=ind, model=name, R2=float(met["R2"]), RMSE=met["RMSE"], MAE=met["MAE"],
                      median_lake_R2=float(np.nanmedian(met["r2lake"])),
                      neg_lake_R2=int(np.sum(met["r2lake"] < 0)),
                      test_R2=1 - float(rte @ rte) / float(((yte - yte.mean()) ** 2).sum()),
                      test_RMSE=float(np.sqrt(np.mean(rte ** 2))), test_MAE=float(np.mean(np.abs(rte))),
                      test_median_lake_R2=float(np.nanmedian(r2l)), n_test_lakes_nonzero=len(r2l),
                      n_params=int(X.shape[1] - 1), se_type="cluster_by_lake" if spatial else "",
                      month_fe=True, lake_fe=True)
            cmp_rows.append(cm)
            if spatial:
                for j, site in enumerate(sites):
                    lake_rows.append(dict(indicator=ind, Site=site, R2_one_step=float(met["r2lake"][j])))
                for ti in range(1, m.shape[0]):
                    for j, site in enumerate(sites):
                        fitted_rows.append(dict(indicator=ind, Site=site, date=DATES[ti],
                                                observed=float(m[ti, j]), fitted=float(met["pred"][(ti - 1) * N + j]),
                                                residual=float(met["resid"][(ti - 1) * N + j])))
                print("STAR(1)+FE", ind, "Phi", round(float(b[1]), 4), "SE", round(float(se[1]), 4),
                      "Theta", round(float(b[2]), 4), "SE", round(float(se[2]), 4),
                      "pTheta", float(pv[2]), "withinR2", round(met["R2"], 4),
                      "medianLakeR2", round(float(np.nanmedian(met["r2lake"])), 3),
                      "neg", int(np.sum(met["r2lake"] < 0)))
            else:
                print("AR(1)+FE ", ind, "Phi", round(float(b[1]), 4), "SE", round(float(se[1]), 4),
                      "withinR2", round(met["R2"], 4),
                      "medianLakeR2", round(float(np.nanmedian(met["r2lake"])), 3),
                      "neg", int(np.sum(met["r2lake"] < 0)))
    coef = pd.DataFrame(coef_rows)
    coef.to_csv(os.path.join(OUT, "starima_coefficients.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(lake_rows).to_csv(os.path.join(OUT, "starima_r2_by_lake.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(fitted_rows).to_csv(os.path.join(OUT, "starima_fitted.csv"), index=False, encoding="utf-8-sig")
    cmp = pd.DataFrame(cmp_rows)
    cmp.to_csv(os.path.join(OUT, "model_compare_temporal.csv"), index=False, encoding="utf-8-sig")
    print("\n", cmp.round(4).to_string(index=False))
    l = pd.DataFrame(lake_rows)
    for ind in INDS:
        v = l[l.indicator == ind].R2_one_step
        print(ind, "lake R2 q05/q50/q95", np.round(v.quantile([.05, .5, .95]).values, 3),
              "neg", int((v < 0).sum()))
