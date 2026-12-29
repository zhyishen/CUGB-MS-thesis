# -*- coding: utf-8 -*-
"""Lake-level OLS / GWR / MGWR audit and spatial-block validation.

Response: A-scheme seasonal Sen slope (units/year) for each of 75 candidate
waterbodies. Covariate: that lake's long-term mean of the same indicator,
standardized within indicator. This is a same-period descriptive audit, not an
external-driver model.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy import stats
from sklearn.cluster import KMeans
from mgwr.gwr import GWR, MGWR
from mgwr.sel_bw import Sel_BW

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]
N_BLOCKS = 8
REPEAT_SEEDS = [42, 43, 44]

PROJ = Transformer.from_crs(
    "EPSG:4326",
    "+proj=aea +lat_1=25 +lat_2=47 +lat_0=0 +lon_0=105 +datum=WGS84 +units=m +no_defs",
    always_xy=True,
)


def build_model_data():
    meta = pd.read_csv(OUT / "sample_lakes_A.csv", encoding="utf-8-sig")
    lake = pd.read_csv(OUT / "quality_flags_lake_A_B_C.csv", encoding="utf-8-sig")
    trend = pd.read_csv(OUT / "trend_seasonal_sen_A.csv", encoding="utf-8-sig")
    means = (
        lake.groupby(["waterbody_id", "indicator"])["A"].mean().rename("mean_A").reset_index()
    )
    out = trend.merge(means, on=["waterbody_id", "indicator"], how="left")
    out = out.merge(
        meta[["waterbody_id", "Longitude", "Latitude"]],
        on="waterbody_id",
        how="left",
        suffixes=("_drop", ""),
    )
    # trend already contains Longitude/Latitude; coalesce for safety.
    if "Longitude_drop" in out:
        out["Longitude"] = out["Longitude"].fillna(out["Longitude_drop"])
        out["Latitude"] = out["Latitude"].fillna(out["Latitude_drop"])
        out = out.drop(columns=["Longitude_drop", "Latitude_drop"])
    if len(out) != 300 or out[["seasonal_sen_year", "mean_A"]].isna().any().any():
        raise RuntimeError("lake-level MGWR input is incomplete")
    return out


def bh(p):
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p)
    q = np.empty(m, dtype=float)
    q[order] = np.minimum.accumulate((p[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    return np.minimum(q, 1.0)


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
    D = pairwise(coords_te, coords_tr)
    W0 = bw_weights(D, b0)
    W1 = bw_weights(D, b1)
    l0 = params[:, 0]
    l1 = params[:, 1]
    r0 = y_tr - l1 * z_tr
    r1 = y_tr - l0
    f0 = (W0 @ r0) / np.maximum(W0.sum(axis=1), 1e-12)
    f1 = (W1 @ (z_tr * r1)) / np.maximum(W1 @ (z_tr ** 2), 1e-12)
    return f0 + f1 * z_te


def all_metrics(y, pred):
    res = y - pred
    return {
        "R2": float(1 - np.sum(res ** 2) / np.sum((y - y.mean()) ** 2)),
        "RMSE": float(np.sqrt(np.mean(res ** 2))),
        "MAE": float(np.mean(np.abs(res))),
    }


def main():
    data = build_model_data()
    local_rows = []
    gwr_rows = []
    mgwr_rows = []
    cv_rows = []
    for ind in INDS:
        sub = data[data["indicator"] == ind].sort_values("waterbody_id").reset_index(drop=True)
        ids = sub["waterbody_id"].to_numpy()
        y = sub["seasonal_sen_year"].to_numpy(float).reshape(-1, 1)
        xkm, ykm = PROJ.transform(sub["Longitude"].to_numpy(float), sub["Latitude"].to_numpy(float))
        coords = np.column_stack([xkm, ykm]) / 1000.0
        mean_raw = sub["mean_A"].to_numpy(float)
        z = (mean_raw - mean_raw.mean()) / mean_raw.std(ddof=1)
        X = z.reshape(-1, 1)
        n = len(sub)
        tcrit = stats.t.ppf(0.975, df=n - 1)

        # OLS full-sample metrics.
        Xo = np.column_stack([np.ones(n), z])
        bo = np.linalg.lstsq(Xo, y[:, 0], rcond=None)[0]
        yh = Xo @ bo
        rss = float(np.sum((y[:, 0] - yh) ** 2))
        sst = float(np.sum((y[:, 0] - y[:, 0].mean()) ** 2))
        ols_r2 = 1 - rss / sst
        ols_adj = 1 - (1 - ols_r2) * (n - 1) / (n - 3)
        ols_aicc = n * np.log(2 * np.pi) + n * np.log(rss / n) + n + 2 * n * 3 / (n - 4)
        ols = {
            "indicator": ind,
            "model": "OLS",
            "R2": float(ols_r2),
            "adj_R2": float(ols_adj),
            "AICc": float(ols_aicc),
            "ENP": 2.0,
            "RMSE": float(np.sqrt(rss / n)),
        }

        gsel = Sel_BW(coords, y, X, multi=False, kernel="bisquare", fixed=False, n_jobs=1)
        gbw = float(gsel.search(criterion="AICc"))
        gr = GWR(coords, y, X, gbw, kernel="bisquare", fixed=False).fit()
        gwr = {
            "indicator": ind,
            "model": "GWR",
            "bw": gbw,
            "R2": float(gr.R2),
            "adj_R2": float(gr.adj_R2),
            "AICc": float(gr.aicc),
            "ENP": float(np.asarray(gr.tr_S).ravel()[0]),
            "RMSE": float(
                np.sqrt(np.mean((y[:, 0] - (np.asarray(gr.params)[:, 0] + np.asarray(gr.params)[:, 1] * z)) ** 2))
            ),
        }

        msel = Sel_BW(coords, y, X, multi=True, kernel="bisquare", fixed=False, n_jobs=1)
        mbw = msel.search(
            search_method="golden_section",
            criterion="AICc",
            max_iter_multi=200,
            tol_multi=1e-5,
            multi_bw_min=[8, 8],
            multi_bw_max=[n, n],
        )
        mr = MGWR(coords, y, X, msel, kernel="bisquare", fixed=False, n_jobs=1).fit()
        tv = np.asarray(mr.tvalues)[:, 1]
        pv = 2 * stats.t.sf(np.abs(tv), df=n - 1)
        qv = bh(pv)
        coef = np.asarray(mr.params)[:, 1]
        mgwr = {
            "indicator": ind,
            "model": "MGWR",
            "bw_intercept": float(mbw[0]),
            "bw_mean": float(mbw[1]),
            "R2": float(mr.R2),
            "adj_R2": float(mr.adj_R2),
            "AICc": float(mr.aicc),
            "ENP": float(mr.ENP),
            "RMSE": float(
                np.sqrt(np.mean((y[:, 0] - (np.asarray(mr.params)[:, 0] + coef * z)) ** 2))
            ),
            "n_fdr": int(np.sum(qv < 0.05)),
            "n_fdr_negative": int(np.sum((qv < 0.05) & (coef < 0))),
            "n_fdr_positive": int(np.sum((qv < 0.05) & (coef > 0))),
            "coef_min": float(coef.min()),
            "coef_max": float(coef.max()),
        }
        for i in range(n):
            local_rows.append(
                {
                    "waterbody_id": ids[i],
                    "waterbody_name": sub.loc[i, "waterbody_name"],
                    "indicator": ind,
                    "Longitude": float(sub.loc[i, "Longitude"]),
                    "Latitude": float(sub.loc[i, "Latitude"]),
                    "seasonal_sen_year": float(sub.loc[i, "seasonal_sen_year"]),
                    "mean_A": float(mean_raw[i]),
                    "local_intercept_mgwr": float(np.asarray(mr.params)[i, 0]),
                    "local_mean_coef_mgwr": float(coef[i]),
                    "t_mean_mgwr": float(tv[i]),
                    "p_mean_mgwr": float(pv[i]),
                    "q_mean_mgwr": float(qv[i]),
                    "sig_mean_mgwr": bool(qv[i] < 0.05),
                    "se_mean_mgwr": float(np.asarray(mr.bse)[i, 1]),
                    "local_mean_gwr": float(np.asarray(gr.params)[i, 1]),
                }
            )
        gwr_rows.append(gwr)
        mgwr_rows.append(mgwr)
        print(ind, "GWR", round(gwr["R2"], 3), "MGWR", round(mgwr["R2"], 3),
              "FDR", mgwr["n_fdr"], flush=True)

        # Spatial-block CV. Keep the same partition seeds as the prior audit.
        pred_by_rep = {m: np.empty((len(REPEAT_SEEDS), n)) for m in ("OLS", "GWR", "MGWR")}
        for ri, seed in enumerate(REPEAT_SEEDS):
            blocks = KMeans(n_clusters=N_BLOCKS, n_init=20, random_state=seed).fit_predict(coords)
            for fold in range(N_BLOCKS):
                te = np.where(blocks == fold)[0]
                ti = np.where(blocks != fold)[0]
                ctr, cte = coords[ti], coords[te]
                ytr, yte = y[ti, 0], y[te, 0]
                ztr, zte = z[ti], z[te]
                b = np.linalg.lstsq(np.column_stack([np.ones(len(ytr)), ztr]), ytr, rcond=None)[0]
                pred_by_rep["OLS"][ri, te] = b[0] + b[1] * zte
                gbw_t = float(
                    Sel_BW(
                        ctr, ytr.reshape(-1, 1), ztr.reshape(-1, 1),
                        multi=False, kernel="bisquare", fixed=False, n_jobs=1
                    ).search(criterion="AICc")
                )
                pred_by_rep["GWR"][ri, te] = predict_gwr(ctr, ytr, ztr, cte, zte, gbw_t)
                msel_t = Sel_BW(
                    ctr, ytr.reshape(-1, 1), ztr.reshape(-1, 1),
                    multi=True, kernel="bisquare", fixed=False, n_jobs=1
                )
                mbw_t = msel_t.search(
                    search_method="golden_section",
                    criterion="AICc",
                    max_iter_multi=120,
                    tol_multi=1e-4,
                    multi_bw_min=[8, 8],
                    multi_bw_max=[len(ti), len(ti)],
                )
                mfit_t = MGWR(
                    ctr, ytr.reshape(-1, 1), ztr.reshape(-1, 1), msel_t,
                    kernel="bisquare", fixed=False, n_jobs=1
                ).fit()
                pred_by_rep["MGWR"][ri, te] = predict_mgwr_surface(
                    ctr, ytr, ztr, cte, zte,
                    float(mbw_t[0]), float(mbw_t[1]), np.asarray(mfit_t.params)
                )
            print(ind, "CV repeat", ri + 1, "done", flush=True)
        for m in ("OLS", "GWR", "MGWR"):
            mets = [all_metrics(y[:, 0], pred_by_rep[m][ri]) for ri in range(len(REPEAT_SEEDS))]
            cv_rows.append(
                {
                    "indicator": ind,
                    "model": m,
                    "cv_R2_mean": float(np.mean([x["R2"] for x in mets])),
                    "cv_R2_sd": float(np.std([x["R2"] for x in mets], ddof=1)),
                    "cv_RMSE_mean": float(np.mean([x["RMSE"] for x in mets])),
                    "cv_RMSE_sd": float(np.std([x["RMSE"] for x in mets], ddof=1)),
                    "cv_MAE_mean": float(np.mean([x["MAE"] for x in mets])),
                }
            )
        cv_full = pd.DataFrame(cv_rows)

    pd.DataFrame(local_rows).to_csv(OUT / "mgwr_lake_tvalues.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(gwr_rows).to_csv(OUT / "gwr_lake_summary.csv", index=False, encoding="utf-8-sig")
    mgwr_df = pd.DataFrame(mgwr_rows)
    mgwr_df.to_csv(OUT / "mgwr_lake_summary.csv", index=False, encoding="utf-8-sig")
    gwr_df = pd.DataFrame(gwr_rows)
    ols_df = pd.DataFrame([
        {
            "indicator": ind, "model": "OLS", **{k: v for k, v in ols.items() if k not in ("indicator", "model")}
        }
        for ind, ols in []
    ])
    # Recompute OLS rows and assemble the comparison table from the saved metrics.
    cmp_rows = []
    for ind in INDS:
        sub = data[data["indicator"] == ind]
        n = len(sub)
        y = sub["seasonal_sen_year"].to_numpy(float)
        z = sub["mean_A"].to_numpy(float)
        z = (z - z.mean()) / z.std(ddof=1)
        Xo = np.column_stack([np.ones(n), z])
        bo = np.linalg.lstsq(Xo, y, rcond=None)[0]
        res = y - Xo @ bo
        rss = float(np.sum(res ** 2))
        sst = float(np.sum((y - y.mean()) ** 2))
        r2 = 1 - rss / sst
        cmp_rows.append(
            {
                "indicator": ind, "model": "OLS", "R2": float(r2),
                "adj_R2": float(1 - (1 - r2) * (n - 1) / (n - 3)),
                "AICc": float(n * np.log(2 * np.pi) + n * np.log(rss / n) + n + 2 * n * 3 / (n - 4)),
                "ENP": 2.0, "RMSE": float(np.sqrt(rss / n)),
            }
        )
    cmp = pd.concat(
        [pd.DataFrame(cmp_rows), gwr_df, mgwr_df[["indicator", "model", "R2", "adj_R2", "AICc", "ENP", "RMSE"]]],
        ignore_index=True,
    )
    cmp = cmp.merge(cv_full, on=["indicator", "model"], how="left")
    cmp.to_csv(OUT / "model_compare_lake_spatial.csv", index=False, encoding="utf-8-sig")
    print(cmp.round(4).to_string(index=False))
    print(mgwr_df.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
