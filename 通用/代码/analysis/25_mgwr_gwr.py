# -*- coding: utf-8 -*-
"""Official mgwr 2.2.1 GWR / MGWR fits on revised seasonal trend slopes.

Projection: Albers equal-area conic for China (kilometres), so Euclidean
distances in the package are meaningful.  Adaptive bisquare kernel; regression
is Sen slope (seasonally adjusted, monthly units) on one standardized
covariate: the lake's long-term mean of the same indicator.  AICc is used for
bandwidth selection.  Results are descriptive: the covariate is not an
external driver and the relationship is not causal.
"""
import json
import math
import os
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from pyproj import Transformer
from mgwr.gwr import GWR, MGWR
from mgwr.sel_bw import Sel_BW

warnings.filterwarnings("ignore")
OUT = "通用/数据/data_revised"
INDS = ["WT", "DO", "TN", "TP"]
N_SITES = 155
tr = pd.read_csv(os.path.join(OUT, "trend_matrix.csv"), encoding="utf-8-sig")
panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
base = panel.groupby("Site")[INDS].mean()
proj = Transformer.from_crs(
    "EPSG:4326",
    "+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +datum=WGS84 +units=m +no_defs",
    always_xy=True,
)
rows, sums, gwr_rows = [], [], []
for ind in INDS:
    sub = tr[tr.indicator == ind].sort_values("Site").reset_index(drop=True)
    sites = sub.Site.to_numpy()
    y = sub["sen_slope"].to_numpy(float).reshape(-1, 1)
    xkm, ykm = proj.transform(sub.Longitude.to_numpy(float), sub.Latitude.to_numpy(float))
    coords = np.column_stack([xkm, ykm]) / 1000.0
    mean_raw = sub.Site.map(base[ind]).to_numpy(float)
    z = (mean_raw - mean_raw.mean()) / mean_raw.std(ddof=1)
    X = z.reshape(-1, 1)
    # Official GWR: single adaptive bandwidth selected by AICc.
    gsel = Sel_BW(coords, y, X, multi=False, kernel="bisquare", fixed=False, n_jobs=1)
    gbw = float(gsel.search(criterion="AICc"))
    gr = GWR(coords, y, X, gbw, kernel="bisquare", fixed=False).fit()
    # Official MGWR: separate intercept and slope bandwidths by backfitting.
    msel = Sel_BW(coords, y, X, multi=True, kernel="bisquare", fixed=False, n_jobs=1)
    mbw = msel.search(search_method="golden_section", criterion="AICc", max_iter_multi=200,
                      tol_multi=1e-5, multi_bw_min=[8, 8], multi_bw_max=[N_SITES, N_SITES])
    mr = MGWR(coords, y, X, msel, kernel="bisquare", fixed=False, n_jobs=1).fit()
    # Parameter columns: intercept, slope on standardized baseline mean.
    tv_m = np.asarray(mr.tvalues)[:, 1]
    pv_m = 2 * stats.t.sf(np.abs(tv_m), df=N_SITES - 1)
    order = np.argsort(pv_m)
    q_m = np.empty(N_SITES, dtype=float)
    q_m[order] = pv_m[order] * N_SITES / np.arange(1, N_SITES + 1)
    q_m[order] = np.minimum.accumulate(q_m[order][::-1])[::-1]
    q_m = np.minimum(q_m, 1.0)
    ct_m = np.asarray(mr.critical_tval()).ravel()[-1]
    tv_g = np.asarray(gr.tvalues)[:, 1]
    pv_g = 2 * stats.t.sf(np.abs(tv_g), df=N_SITES - 1)
    for i, site in enumerate(sites):
        rows.append(dict(
            Site=site, indicator=ind, Longitude=float(sub.Longitude.iloc[i]), Latitude=float(sub.Latitude.iloc[i]),
            sen_slope=float(sub.sen_slope.iloc[i]),
            local_intercept=float(np.asarray(gr.params)[i, 0]), local_baseline_mean=float(np.asarray(gr.params)[i, 1]),
            t_intercept=float(np.asarray(gr.tvalues)[i, 0]), t_baseline_mean=float(tv_g[i]),
            sig_baseline=bool(abs(tv_g[i]) > stats.t.ppf(.975, df=N_SITES - 1)),
            se_baseline=float(np.asarray(gr.bse)[i, 1]), se_intercept=float(np.asarray(gr.bse)[i, 0]),
            local_intercept_mgwr=float(np.asarray(mr.params)[i, 0]),
            local_baseline_mean_mgwr=float(np.asarray(mr.params)[i, 1]),
            t_intercept_mgwr=float(np.asarray(mr.tvalues)[i, 0]), t_baseline_mean_mgwr=float(tv_m[i]),
            sig_baseline_mgwr=bool(q_m[i] < .05), q_baseline_mgwr=float(q_m[i]),
            se_baseline_mgwr=float(np.asarray(mr.bse)[i, 1]),
            se_intercept_mgwr=float(np.asarray(mr.bse)[i, 0]),
        ))
    sums.append(dict(
        indicator=ind, bw_intercept=float(mbw[0]), bw_baseline_mean=float(mbw[1]),
        R2=float(mr.R2), adj_R2=float(mr.adj_R2), AICc=float(mr.aicc), ENP=float(mr.ENP), trS=float(mr.tr_S),
        RMSE=float(np.sqrt(np.mean((y.ravel() - (np.asarray(mr.params)[:, 0] + np.asarray(mr.params)[:, 1] * z)) ** 2))),
        sig_count_naive196=int(np.sum(np.abs(tv_m) > stats.t.ppf(.975, df=N_SITES - 1))),
        sig_count_default_adj=int(np.sum(np.abs(tv_m) > ct_m)), crit_t_default_adj=float(ct_m),
        sig_count_fdr05=int(np.sum(q_m < .05)),
        coef_min=float(np.asarray(mr.params)[:, 1].min()), coef_max=float(np.asarray(mr.params)[:, 1].max()),
        t_min=float(tv_m.min()), t_max=float(tv_m.max()), neg_fdr=int(np.sum((q_m < .05) & (np.asarray(mr.params)[:, 1] < 0))),
        pos_fdr=int(np.sum((q_m < .05) & (np.asarray(mr.params)[:, 1] > 0))),
        n_fdr_negative_coef_before=int(np.sum(np.asarray(mr.params)[:, 1] < 0)),
        rho_slope_baseline=float(np.corrcoef(np.asarray(mr.params)[:, 1], z)[0, 1]),
        gwr_bw=gbw, gwr_R2=float(gr.R2), gwr_adj_R2=float(gr.adj_R2), gwr_AICc=float(gr.aicc),
        gwr_ENP=float(np.asarray(gr.tr_S).ravel()[0]),
        gwr_RMSE=float(np.sqrt(np.mean((y.ravel() - (np.asarray(gr.params)[:, 0] + np.asarray(gr.params)[:, 1] * z)) ** 2))),
        projection="Albers equal-area, China; km",
    ))
    gwr_rows.append(dict(indicator=ind, model="GWR", bw=gbw, ENP=float(np.asarray(gr.tr_S).ravel()[0]), R2=float(gr.R2),
                         adj_R2=float(gr.adj_R2), AICc=float(gr.aicc),
                         RMSE=float(np.sqrt(np.mean((y.ravel() - (np.asarray(gr.params)[:, 0] + np.asarray(gr.params)[:, 1] * z)) ** 2)))))
    print(ind, "GWR bw", gbw, "R2", round(float(gr.R2), 3), "AICc", round(float(gr.aicc), 2),
          "| MGWR bw", mbw, "R2", round(float(mr.R2), 3), "AICc", round(float(mr.aicc), 2),
          "ENP", round(float(mr.ENP), 2), "FDR sig", int(np.sum(q_m < .05)),
          "coef", round(float(np.asarray(mr.params)[:, 1].min()), 5), round(float(np.asarray(mr.params)[:, 1].max()), 5))

pd.DataFrame(rows).to_csv(os.path.join(OUT, "mgwr_tvalues.csv"), index=False, encoding="utf-8-sig")
sumdf = pd.DataFrame(sums)
sumdf.to_csv(os.path.join(OUT, "mgwr_summary.csv"), index=False, encoding="utf-8-sig")
pd.DataFrame(gwr_rows).to_csv(os.path.join(OUT, "gwr_summary.csv"), index=False, encoding="utf-8-sig")
print("\n", sumdf.round(4).to_string(index=False))
