# -*- coding: utf-8 -*-
"""Spatial-block cross-validation for OLS / GWR / MGWR (revised Chapter 2).

Validation is performed only on the revised seasonal Sen slopes.  For each of
three spatial partitions (K-means on projected lake coordinates, K=8 blocks),
every block is held out once; models are re-estimated and bandwidths re-chosen
on the remaining lakes only.  Reported test R2 is pooled over all out-of-fold
predictions; repeats provide an empirical spread.

OLS and GWR predictions use local weighted least squares.  mgwr 2.2.1 does not
implement MGWR prediction; we use its fitted calibration coefficients and
evaluate the additive coefficient surfaces at test locations with the same
adaptive bisquare kernels (W0 on partial-residual intercepts, W1 on partial
residuals against z).  This is an explicitly labelled approximation for
out-of-sample assessment, not a new estimator for the manuscript's main fit.
"""
import os
import time
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from pyproj import Transformer
from mgwr.gwr import GWR, MGWR
from mgwr.sel_bw import Sel_BW

warnings.filterwarnings("ignore")
OUT = "通用/数据/data_revised"
INDS = ["WT", "DO", "TN", "TP"]
N_BLOCKS = 8
REPEAT_SEEDS = [42, 43, 44]
tr = pd.read_csv(os.path.join(OUT, "trend_matrix.csv"), encoding="utf-8-sig")
panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
base = panel.groupby("Site")[INDS].mean()
proj = Transformer.from_crs(
    "EPSG:4326",
    "+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +datum=WGS84 +units=m +no_defs",
    always_xy=True,
)


def pairwise(a, b):
    return np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(axis=2))


def bw_weights(D, bw):
    k = max(2, min(int(round(float(bw))), D.shape[1]))
    dmax = np.partition(D, k - 1, axis=1)[:, k - 1][:, None]
    u = D / np.maximum(dmax, 1e-12)
    return np.where(u < 1, (1 - u ** 2) ** 2, 0.0)


def predict_gwr(coords_tr, y_tr, z_tr, coords_te, z_te, bw):
    D = pairwise(coords_te, coords_tr)
    W = bw_weights(D, bw)
    X = np.column_stack([np.ones(len(y_tr)), z_tr])
    XtWX = np.einsum("ij,jk,jl->ikl", W, X, X)
    XtWy = np.einsum("ij,jk,j->ik", W, X, y_tr)
    beta = np.linalg.solve(XtWX, XtWy[..., None])[..., 0]
    return beta[:, 0] + beta[:, 1] * z_te


def predict_mgwr_surface(coords_tr, y_tr, z_tr, coords_te, z_te, b0, b1, params):
    """Evaluate fitted additive MGWR surfaces at new coordinates (approximation)."""
    D = pairwise(coords_te, coords_tr)
    W0 = bw_weights(D, b0); W1 = bw_weights(D, b1)
    l0 = params[:, 0]; l1 = params[:, 1]
    r0 = y_tr - l1 * z_tr
    r1 = y_tr - l0
    f0 = (W0 @ r0) / np.maximum(W0.sum(axis=1), 1e-12)
    f1 = (W1 @ (z_tr * r1)) / np.maximum((W1 @ (z_tr ** 2)), 1e-12)
    return f0 + f1 * z_te


def all_metrics(y, pred):
    res = y - pred
    return dict(RMSE=float(np.sqrt(np.mean(res ** 2))), MAE=float(np.mean(np.abs(res))),
                R2=float(1 - np.sum(res ** 2) / np.sum((y - y.mean()) ** 2)))


all_rows = []
for ind in INDS:
    sub = tr[tr.indicator == ind].sort_values("Site").reset_index(drop=True)
    y = sub.sen_slope.to_numpy(float)
    xkm, ykm = proj.transform(sub.Longitude.to_numpy(float), sub.Latitude.to_numpy(float))
    coords = np.column_stack([xkm, ykm]) / 1000.0
    mean_raw = sub.Site.map(base[ind]).to_numpy(float)
    z = (mean_raw - mean_raw.mean()) / mean_raw.std(ddof=1)
    X = z.reshape(-1, 1)
    full_ref = {}
    # Full-sample OLS metrics (not used for test predictions).
    Xo = np.column_stack([np.ones(len(y)), z]); bo = np.linalg.lstsq(Xo, y, rcond=None)[0]
    yh = Xo @ bo; n = len(y); kpar = 2; rss = float(np.sum((y - yh) ** 2))
    full_ref["OLS"] = dict(R2=float(1 - rss / np.sum((y - y.mean()) ** 2)),
                           adj_R2=float(1 - (1 - (1 - rss / np.sum((y - y.mean()) ** 2))) * (n - 1) / (n - kpar)),
                           AICc=float(n * np.log(2 * np.pi) + n * np.log(rss / n) + n + 2 * n * (kpar + 1) / (n - kpar - 2)),
                           RMSE=float(np.sqrt(rss / n)), ENP=2.0)
    # Read the official full-sample fits already written by 25_mgwr_gwr.py.
    gfull = pd.read_csv(os.path.join(OUT, "gwr_summary.csv")).set_index("indicator").loc[ind]
    mfull = pd.read_csv(os.path.join(OUT, "mgwr_summary.csv")).set_index("indicator").loc[ind]
    full_ref["GWR"] = dict(R2=float(gfull.R2), adj_R2=float(gfull.adj_R2), AICc=float(gfull.AICc),
                           RMSE=float(gfull.RMSE), ENP=float(gfull.ENP))
    full_ref["MGWR"] = dict(R2=float(mfull.R2), adj_R2=float(mfull.adj_R2), AICc=float(mfull.AICc),
                            RMSE=float(mfull.RMSE), ENP=float(mfull.ENP))

    pred_by_rep = {m: {} for m in ("OLS", "GWR", "MGWR")}
    for rep, seed in enumerate(REPEAT_SEEDS, 1):
        blocks = KMeans(n_clusters=N_BLOCKS, n_init=20, random_state=seed).fit_predict(coords)
        pred_rep = {m: np.full(len(y), np.nan) for m in ("OLS", "GWR", "MGWR")}
        t0 = time.time()
        for fold in range(N_BLOCKS):
            te = np.where(blocks == fold)[0]; ti = np.where(blocks != fold)[0]
            ctr, cte = coords[ti], coords[te]; ytr, yte = y[ti], y[te]; ztr, zte = z[ti], z[te]
            Xtr = ztr.reshape(-1, 1); Xte = zte.reshape(-1, 1)
            # OLS trained on the fold's training lakes only.
            b = np.linalg.lstsq(np.column_stack([np.ones(len(ytr)), ztr]), ytr, rcond=None)[0]
            pred_rep["OLS"][te] = b[0] + b[1] * zte
            # GWR with training-only AICc bandwidth.
            gbw = float(Sel_BW(ctr, ytr.reshape(-1, 1), Xtr, multi=False, kernel="bisquare",
                               fixed=False, n_jobs=1).search(criterion="AICc"))
            pred_rep["GWR"][te] = predict_gwr(ctr, ytr, ztr, cte, zte, gbw)
            # MGWR with training-only AICc bandwidths and backfitting.
            msel = Sel_BW(ctr, ytr.reshape(-1, 1), Xtr, multi=True, kernel="bisquare", fixed=False, n_jobs=1)
            mbw = msel.search(search_method="golden_section", criterion="AICc", max_iter_multi=120,
                              tol_multi=1e-4, multi_bw_min=[8, 8], multi_bw_max=[len(ti), len(ti)])
            mfit = MGWR(ctr, ytr.reshape(-1, 1), Xtr, msel, kernel="bisquare", fixed=False, n_jobs=1).fit()
            pred_rep["MGWR"][te] = predict_mgwr_surface(ctr, ytr, ztr, cte, zte,
                                                       float(mbw[0]), float(mbw[1]), np.asarray(mfit.params))
        for m in pred_rep:
            assert np.isfinite(pred_rep[m]).all()
            met = all_metrics(y, pred_rep[m])
            pred_by_rep[m][rep] = (met, pred_rep[m])
        print(ind, "repeat", rep, "done in %.1fs" % (time.time() - t0),
              {m: round(pred_by_rep[m][rep][0]["R2"], 3) for m in pred_rep}, flush=True)

    for m in ("OLS", "GWR", "MGWR"):
        r2s = [pred_by_rep[m][rep][0]["R2"] for rep in pred_by_rep[m]]
        rmses = [pred_by_rep[m][rep][0]["RMSE"] for rep in pred_by_rep[m]]
        maes = [pred_by_rep[m][rep][0]["MAE"] for rep in pred_by_rep[m]]
        all_rows.append(dict(indicator=ind, model=m, **full_ref[m],
                             test_R2=float(np.mean(r2s)), test_R2_sd=float(np.std(r2s, ddof=1)),
                             test_RMSE=float(np.mean(rmses)), test_RMSE_sd=float(np.std(rmses, ddof=1)),
                             test_MAE=float(np.mean(maes)), n_folds=N_BLOCKS, n_repeats=len(REPEAT_SEEDS),
                             cv_scheme="spatial block KMeans K=8", cv_note="MGWR test prediction approximated from fitted additive coefficient surfaces"))
        print("RESULT", ind, m, "inR2 %.3f"%full_ref[m]["R2"], "CV_R2 %.3f±%.3f"%(np.mean(r2s),np.std(r2s,ddof=1)), "CV_RMSE %.4f±%.4f"%(np.mean(rmses),np.std(rmses,ddof=1)), flush=True)

out = pd.DataFrame(all_rows)
out.to_csv(os.path.join(OUT, "model_compare_spatial.csv"), index=False, encoding="utf-8-sig")
print("\n", out.round(4).to_string(index=False))
