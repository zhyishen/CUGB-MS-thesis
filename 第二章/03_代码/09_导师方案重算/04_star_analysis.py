# -*- coding: utf-8 -*-
"""Lake-level STAR/AR/FE nested association models and 2023 time validation.

All analyses use the chapter's single observed-data scheme.  For the
in-sample association models, rows are restricted to observed lake months:
the current value, one-month own lag, and all non-zero neighbours' one-month
lags must be observed.  No value is imputed for this association analysis.
The time validation uses observed 2023 targets and only visible history;
prediction inputs are causally forward-filled solely to construct the
recursive state, while training targets are restricted to observed values.
Because the 75-lake panel itself was chosen using the full 2016--2023 record,
validation is reported conditional on that pre-specified sample and is not a
prospective independent test.
"""
from pathlib import Path
import math

import numpy as np
import pandas as pd
from scipy.special import erfc

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]


def haversine(coords):
    lon, lat = np.radians(coords.T)
    dlon = lon[:, None] - lon
    dlat = lat[:, None] - lat
    v = np.sin(dlat / 2) ** 2 + np.cos(lat[:, None]) * np.cos(lat) * np.sin(dlon / 2) ** 2
    return 2 * 6371.0088 * np.arcsin(np.sqrt(np.clip(v, 0, 1)))


def make_weights(D, k=5, basin=None):
    dd = D.copy()
    np.fill_diagonal(dd, np.inf)
    if basin is not None:
        basin = np.asarray(basin)
        dd[basin[:, None] != basin] = np.inf
    W = np.zeros_like(dd)
    for i in range(len(dd)):
        ids = np.argsort(dd[i])[:k]
        ids = ids[np.isfinite(dd[i, ids])]
        if len(ids):
            vals = 1.0 / np.maximum(dd[i, ids], 1e-9)
            W[i, ids] = vals / vals.sum()
    return W


def observed_transition_mask(m, W):
    """Rows where current, own lag and all non-zero neighbour lags are observed."""
    n = m.shape[1]
    closed = (W > 0) | np.eye(n, dtype=bool)
    prev_obs = np.isfinite(m[:-1])
    req = np.ones((m.shape[0] - 1, n), dtype=bool)
    for j in range(n):
        req[:, j] = prev_obs[:, closed[j]].all(axis=1)
    return np.isfinite(m[1:]) & req


def design_matrix(m, W, start, end, model="STAR", month=True):
    """Stack site-time transitions; m is time x site."""
    n = m.shape[1]
    times = np.arange(start, end + 1)
    ids = np.tile(np.arange(n), len(times))
    tt = np.repeat(times, n)
    cols = [np.ones(len(tt))]
    if model != "FE":
        cols.append(m[start - 1:end].ravel())
    if model == "STAR":
        cols.append((m[start - 1:end] @ W.T).ravel())
    if month:
        cols.extend([(tt % 12 == j).astype(float) for j in range(1, 12)])
    cols.extend([(ids == j).astype(float) for j in range(1, n)])
    return np.column_stack(cols), m[start:end + 1].ravel(), ids, tt


def ols(X, y):
    inv = np.linalg.pinv(X.T @ X, rcond=1e-12)
    beta = inv @ (X.T @ y)
    resid = y - X @ beta
    return beta, resid, inv


def metrics(y, pred, ids=None):
    ok = np.isfinite(y) & np.isfinite(pred)
    y = np.asarray(y)[ok]
    pred = np.asarray(pred)[ok]
    resid = y - pred
    sst = float(((y - y.mean()) ** 2).sum())
    out = {
        "n": int(len(y)),
        "R2_overall": float(1 - (resid @ resid) / sst) if sst > 0 else np.nan,
        "RMSE": float(np.sqrt(np.mean(resid**2))),
        "MAE": float(np.mean(np.abs(resid))),
    }
    if ids is not None:
        ids = np.asarray(ids)[ok]
        sst_within = 0.0
        r2_by_lake = []
        for j in np.unique(ids):
            ii = ids == j
            yy = y[ii]
            ee = resid[ii]
            if yy.size == 0:
                continue
            s = float(((yy - yy.mean()) ** 2).sum())
            sst_within += s
            r2_by_lake.append(1 - float(ee @ ee) / s if s > 0 else np.nan)
        out.update(
            {
                "R2_within": float(1 - (resid @ resid) / sst_within) if sst_within > 0 else np.nan,
                "median_lake_R2": float(np.nanmedian(r2_by_lake)),
                "negative_lakes": int(np.sum(np.asarray(r2_by_lake) < 0)),
            }
        )
    return out


def covariance_terms(X, resid, ids, tt, inv, n_lakes, n_time):
    score = X * resid[:, None]
    by_lake = np.array([score[ids == j].sum(0) for j in range(n_lakes)])
    by_time = np.array([score[tt == j].sum(0) for j in range(1, n_time + 1)])
    n, p = X.shape
    meat_lake = by_lake.T @ by_lake
    meat_time = by_time.T @ by_time
    meat_row = score.T @ score
    cov_lake = inv @ meat_lake @ inv * (n_lakes / (n_lakes - 1)) * ((n - 1) / (n - p))
    cov_two = inv @ (meat_lake + meat_time - meat_row) @ inv
    dk = meat_time.copy()
    for lag in range(1, 13):
        v = by_time[lag:].T @ by_time[:-lag]
        dk += (1 - lag / 13.0) * (v + v.T)
    cov_hac = inv @ dk @ inv
    return cov_lake, cov_two, cov_hac


def main():
    q = pd.read_csv(OUT / "quality_flags_lake_A_B_C.csv", encoding="utf-8-sig")
    meta = pd.read_csv(OUT / "sample_lakes_A.csv", encoding="utf-8-sig").sort_values(
        "waterbody_id"
    ).reset_index(drop=True)
    lakes = meta["waterbody_id"].tolist()
    lake_names = meta.set_index("waterbody_id")["waterbody_name"].to_dict()
    D = haversine(meta[["Longitude", "Latitude"]].to_numpy())
    W5 = make_weights(D, 5)
    weights = {
        "K3": make_weights(D, 3),
        "K5": W5,
        "K8": make_weights(D, 8),
        "K10": make_weights(D, 10),
        "K5_same_basin": make_weights(D, 5, meta["Basin"].to_numpy()),
    }

    fits = []
    coefs = []
    residual_diag = []
    for ind in INDS:
        a = q[q["indicator"] == ind].pivot(
            index="t", columns="waterbody_id", values="A"
        ).loc[:, lakes]
        arr = a.to_numpy(dtype=float)
        m = (arr - np.nanmin(arr)) / (np.nanmax(arr) - np.nanmin(arr))
        m_safe = np.nan_to_num(m, nan=0.0)
        for wname, W in weights.items():
            models = ["FE1", "FE2", "AR", "STAR"] if wname == "K5" else ["STAR"]
            mask = observed_transition_mask(m, W).ravel()
            for model in models:
                design_model = "FE" if model in ("FE1", "FE2") else model
                use_month = model != "FE1"
                X, y, ids, tt = design_matrix(
                    m_safe, W, 1, 95, model=design_model, month=use_month
                )
                X, y, ids, tt = X[mask], y[mask], ids[mask], tt[mask]
                beta, resid, inv = ols(X, y)
                cov_lake, cov_two, cov_hac = covariance_terms(
                    X, resid, ids, tt, inv, len(lakes), 95
                )
                terms = ["const"]
                if model in ("AR", "STAR"):
                    terms.append("Phi")
                if model == "STAR":
                    terms.append("Theta")
                for j, term in enumerate(terms):
                    se_lake = np.sqrt(max(cov_lake[j, j], 0.0))
                    se_two = np.sqrt(max(cov_two[j, j], 0.0))
                    se_hac = np.sqrt(max(cov_hac[j, j], 0.0))
                    coefs.append(
                        {
                            "indicator": ind,
                            "weight": wname,
                            "model": model,
                            "term": term,
                            "coef": float(beta[j]),
                            "se_lake": float(se_lake),
                            "p_lake": float(erfc(abs(beta[j]) / se_lake / np.sqrt(2))) if se_lake > 0 else np.nan,
                            "se_two_way": float(se_two),
                            "p_two_way": float(erfc(abs(beta[j]) / se_two / np.sqrt(2))) if se_two > 0 else np.nan,
                            "se_hac12": float(se_hac),
                            "p_hac12": float(erfc(abs(beta[j]) / se_hac / np.sqrt(2))) if se_hac > 0 else np.nan,
                        }
                    )
                met = metrics(y, y - resid, ids)
                fits.append(
                    {
                        "indicator": ind,
                        "weight": wname,
                        "model": model,
                        **met,
                    }
                )
                if wname == "K5" and model == "STAR":
                    full_resid = np.full(95 * len(lakes), np.nan)
                    full_resid[mask] = resid
                    er = full_resid.reshape(95, len(lakes))
                    l1, l12 = [], []
                    for j in range(len(lakes)):
                        ok1 = np.isfinite(er[:-1, j]) & np.isfinite(er[1:, j])
                        ok12 = np.isfinite(er[:-12, j]) & np.isfinite(er[12:, j])
                        l1.append(np.corrcoef(er[:-1, j][ok1], er[1:, j][ok1])[0, 1])
                        l12.append(np.corrcoef(er[:-12, j][ok12], er[12:, j][ok12])[0, 1])
                    residual_diag.append(
                        {
                            "indicator": ind,
                            "mean_resid_lag1": float(np.mean(l1)),
                            "mean_resid_lag12": float(np.mean(l12)),
                            "nickell_approx": float(-(1 + beta[1]) / 95),
                        }
                    )

    fit_df = pd.DataFrame(fits)
    fit_df.to_csv(OUT / "star_nested_fit.csv", index=False, encoding="utf-8-sig")
    coef_df = pd.DataFrame(coefs)
    coef_df.to_csv(OUT / "star_coefficients.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(residual_diag).to_csv(OUT / "star_residual_diagnostics.csv", index=False, encoding="utf-8-sig")
    check = pd.DataFrame(
        [
            {"check": "n_lakes", "value": len(lakes)},
            {"check": "n_sites_aggregated", "value": int(meta["n_sites"].sum())},
            {"check": "A_missing_lake_months", "value": int(q["A"].isna().sum())},
            {"check": "W5_rowsum_max_deviation", "value": float(np.max(np.abs(W5.sum(1) - 1)))},
            {"check": "W5_diag_max", "value": float(np.max(np.abs(np.diag(W5))))},
            {
                "check": "same_basin_K5_isolated_lakes",
                "value": int((weights["K5_same_basin"].sum(axis=1) == 0).sum()),
            },
        ]
    )
    check.to_csv(OUT / "star_build_checks.csv", index=False, encoding="utf-8-sig")

    # 2023 time validation on the fixed 75-lake panel. Inputs are causally
    # forward-filled; targets are only lake A-scheme observed medians.
    strict_rows = []
    pred_rows = []
    for ind in INDS:
        z = q[q["indicator"] == ind].sort_values(["waterbody_id", "t"])
        obs_wide = z.pivot(index="t", columns="waterbody_id", values="A").loc[:, lakes]
        causal_df = obs_wide.ffill()
        if causal_df.iloc[0].isna().any():
            raise RuntimeError("missing lake input at the start of the validation series")
        causal = causal_df.to_numpy(dtype=float)
        true_test = obs_wide.to_numpy(dtype=float)[84:96]
        target_ok = np.isfinite(true_test)
        ids_test = np.tile(np.arange(len(lakes)), 12)

        preds = {}
        preds["last_month"] = causal[83:95]
        preds["same_month_last_year"] = causal[72:84]
        for model in ["FE2", "AR", "STAR"]:
            design_model = "FE" if model == "FE2" else model
            X, y, ids_tr, tt_tr = design_matrix(
                causal, W5, 1, 83, model=design_model, month=True
            )
            mask = np.isfinite(obs_wide.to_numpy()[1:84]).ravel()
            beta = ols(X[mask], y[mask])[0]
            one = []
            state = causal.copy()
            recursive = []
            for t in range(84, 96):
                xx, _, _, _ = design_matrix(
                    causal, W5, t, t, model=design_model, month=True
                )
                one.append(xx @ beta)
                xr, _, _, _ = design_matrix(
                    state, W5, t, t, model=design_model, month=True
                )
                state[t] = (xr @ beta).ravel()[0]
                recursive.append(state[t].copy())
            preds[model] = np.asarray(one).reshape(12, len(lakes))
            rec = np.asarray(recursive).reshape(12, len(lakes))
            for path, pp in [("one_step", preds[model]), ("recursive_12", rec)]:
                met = metrics(true_test.ravel(), pp.ravel(), ids_test)
                strict_rows.append({"indicator": ind, "model": model, "path": path, **met})
                for i in range(12):
                    for j, lake in enumerate(lakes):
                        if target_ok[i, j] and np.isfinite(pp[i, j]):
                            pred_rows.append(
                                {
                                    "indicator": ind,
                                    "model": model,
                                    "path": path,
                                    "waterbody_id": lake,
                                    "waterbody_name": lake_names[lake],
                                    "n_sites": int(meta.loc[j, "n_sites"]),
                                    "month": i + 1,
                                    "observed": true_test[i, j],
                                    "predicted": pp[i, j],
                                }
                            )
        for base_name, pp in [
            ("last_month", preds["last_month"]),
            ("same_month_last_year", preds["same_month_last_year"]),
        ]:
            met = metrics(true_test.ravel(), pp.ravel(), ids_test)
            strict_rows.append({"indicator": ind, "model": base_name, "path": "one_step", **met})
            for i in range(12):
                for j, lake in enumerate(lakes):
                    if target_ok[i, j]:
                        pred_rows.append(
                            {
                                "indicator": ind,
                                "model": base_name,
                                "path": "one_step",
                                "waterbody_id": lake,
                                "waterbody_name": lake_names[lake],
                                "n_sites": int(meta.loc[j, "n_sites"]),
                                "month": i + 1,
                                "observed": true_test[i, j],
                                "predicted": float(pp[i, j]),
                            }
                        )
    pd.DataFrame(strict_rows).to_csv(
        OUT / "star_strict_validation_75.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(pred_rows).to_csv(
        OUT / "star_strict_predictions_75.csv", index=False, encoding="utf-8-sig"
    )
    print("association models use observed lake transitions only; no association imputation")
    print("\nNested K5 fits:")
    print(
        fit_df.query("weight=='K5'")
        [["indicator", "model", "n", "R2_overall", "R2_within", "median_lake_R2", "negative_lakes"]]
        .to_string(index=False)
    )
    print("\nSTAR Theta by weight / robust SE:")
    print(
        coef_df.query("weight=='K5' and model=='STAR' and term=='Theta'")
        [["indicator", "coef", "se_lake", "p_lake", "se_two_way", "p_two_way", "se_hac12", "p_hac12"]]
        .round(4)
        .to_string(index=False)
    )
    print("\nStrict fixed-75-lake validation (one-step):")
    print(
        pd.DataFrame(strict_rows).query("path=='one_step'")
        [["indicator", "model", "n", "R2_overall", "R2_within", "RMSE", "MAE"]]
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
