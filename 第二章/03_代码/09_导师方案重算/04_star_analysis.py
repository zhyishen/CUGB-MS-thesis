# -*- coding: utf-8 -*-
"""STAR/AR/FE nested association models and strict 2023 time validation.

The association panel is the complete B-scheme normalized panel, because the
STAR design requires a complete time-transition set and is an in-sample
conditional-association analysis.  The time validation uses only visible
history: physical-range violations are set to missing, missing inputs are
causally forward-filled, training targets are restricted to observed values,
and the 155-site panel is fixed.  Because the 155-site panel itself was chosen
using the full 2016--2023 record, validation is reported conditional on that
pre-specified sample and is not a prospective independent test.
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
        r2_by_site = []
        for j in np.unique(ids):
            ii = ids == j
            yy = y[ii]
            ee = resid[ii]
            if yy.size == 0:
                continue
            s = float(((yy - yy.mean()) ** 2).sum())
            sst_within += s
            r2_by_site.append(1 - float(ee @ ee) / s if s > 0 else np.nan)
        out.update(
            {
                "R2_within": float(1 - (resid @ resid) / sst_within) if sst_within > 0 else np.nan,
                "median_site_R2": float(np.nanmedian(r2_by_site)),
                "negative_sites": int(np.sum(np.asarray(r2_by_site) < 0)),
            }
        )
    return out


def covariance_terms(X, resid, ids, tt, inv, n_sites, n_time):
    score = X * resid[:, None]
    by_lake = np.array([score[ids == j].sum(0) for j in range(n_sites)])
    by_time = np.array([score[tt == j].sum(0) for j in range(1, n_time + 1)])
    n, p = X.shape
    meat_lake = by_lake.T @ by_lake
    meat_time = by_time.T @ by_time
    meat_row = score.T @ score
    cov_lake = inv @ meat_lake @ inv * (n_sites / (n_sites - 1)) * ((n - 1) / (n - p))
    cov_two = inv @ (meat_lake + meat_time - meat_row) @ inv
    dk = meat_time.copy()
    for lag in range(1, 13):
        v = by_time[lag:].T @ by_time[:-lag]
        dk += (1 - lag / 13.0) * (v + v.T)
    cov_hac = inv @ dk @ inv
    return cov_lake, cov_two, cov_hac


def main():
    q = pd.read_csv(OUT / "quality_flags_A_B_C.csv", encoding="utf-8-sig")
    meta = pd.read_csv(OUT / "sample_sites_A.csv", encoding="utf-8-sig").sort_values("Site").reset_index(drop=True)
    sites = meta["Site"].tolist()
    D = haversine(meta[["Longitude", "Latitude"]].to_numpy())
    W5 = make_weights(D, 5)
    weights = {
        "K3": make_weights(D, 3),
        "K5": W5,
        "K8": make_weights(D, 8),
        "K10": make_weights(D, 10),
        "K5_same_basin": make_weights(D, 5, meta["Basin"].to_numpy()),
    }

    # Verify the existing normalized B panel is numerically consistent with
    # the newly rebuilt B scheme.
    existing = pd.read_csv(
        ROOT / "第二章" / "02_数据" / "分析结果" / "standardized_long_dataset.csv",
        encoding="utf-8-sig",
    )
    existing["t"] = (existing["Year"] - 2016) * 12 + (existing["Month"] - 1)
    max_diff = 0.0
    for ind in INDS:
        old = existing.pivot(index="t", columns="Site", values=ind + "_norm").loc[:, sites]
        new_b = q[q["indicator"] == ind].pivot(index="t", columns="Site", values="B").loc[:, sites]
        new_norm = (new_b - new_b.min().min()) / (new_b.max().max() - new_b.min().min())
        max_diff = max(max_diff, float(np.nanmax(np.abs(old.to_numpy() - new_norm.to_numpy()))))

    fits = []
    coefs = []
    residual_diag = []
    for ind in INDS:
        b = q[q["indicator"] == ind].pivot(index="t", columns="Site", values="B").loc[:, sites]
        m = ((b - b.min().min()) / (b.max().max() - b.min().min())).to_numpy(dtype=float)
        for wname, W in weights.items():
            models = ["FE_lake", "FE", "AR", "STAR"] if wname == "K5" else ["STAR"]
            for model in models:
                design_model = "FE" if model == "FE_lake" else model
                X, y, ids, tt = design_matrix(
                    m, W, 1, 95, model=design_model, month=(model != "FE_lake")
                )
                beta, resid, inv = ols(X, y)
                cov_lake, cov_two, cov_hac = covariance_terms(
                    X, resid, ids, tt, inv, len(sites), 95
                )
                terms = ["const"]
                if model != "FE_lake" and model != "FE":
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
                    er = resid.reshape(95, len(sites))
                    l1 = [np.corrcoef(er[:-1, j], er[1:, j])[0, 1] for j in range(len(sites))]
                    l12 = [np.corrcoef(er[:-12, j], er[12:, j])[0, 1] for j in range(len(sites))]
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
            {"check": "max_abs_difference_B_normalized_vs_existing", "value": max_diff},
            {"check": "W5_rowsum_max_deviation", "value": float(np.max(np.abs(W5.sum(1) - 1)))},
            {"check": "W5_diag_max", "value": float(np.max(np.abs(np.diag(W5))))},
        ]
    )
    check.to_csv(OUT / "star_build_checks.csv", index=False, encoding="utf-8-sig")

    # Strict time validation on the fixed 155-site panel.  All preprocessing
    # uses visible history only; targets are evaluated on actual observations.
    strict_rows = []
    pred_rows = []
    for ind in INDS:
        z = q[q["indicator"] == ind].sort_values(["Site", "t"])
        raw_wide = z.pivot(index="t", columns="Site", values="raw").loc[:, sites].copy()
        phys_wide = z.pivot(index="t", columns="Site", values="physical_anomaly").loc[:, sites].astype(bool)
        raw_wide = raw_wide.mask(phys_wide)
        causal = raw_wide.ffill().to_numpy(dtype=float)
        true_test = raw_wide.to_numpy(dtype=float)[84:96]
        target_ok = np.isfinite(true_test)
        ids_test = np.tile(np.arange(len(sites)), 12)

        preds = {}
        preds["last_month"] = causal[83:95]
        preds["same_month_last_year"] = causal[72:84]
        for model in ["FE", "AR", "STAR"]:
            X, y, ids_tr, tt_tr = design_matrix(causal, W5, 1, 83, model=model, month=True)
            mask = np.isfinite(raw_wide.to_numpy()[1:84]).ravel()
            beta = ols(X[mask], y[mask])[0]
            one = []
            state = causal.copy()
            recursive = []
            for t in range(84, 96):
                xx, _, _, _ = design_matrix(causal, W5, t, t, model=model, month=True)
                one.append(xx @ beta)
                xr, _, _, _ = design_matrix(state, W5, t, t, model=model, month=True)
                state[t] = (xr @ beta).ravel()[0]
                recursive.append(state[t].copy())
            preds[model] = np.asarray(one).reshape(12, len(sites))
            rec = np.asarray(recursive).reshape(12, len(sites))
            for path, pp in [("one_step", preds[model]), ("recursive_12", rec)]:
                met = metrics(true_test.ravel(), pp.ravel(), ids_test)
                strict_rows.append({"indicator": ind, "model": model, "path": path, **met})
                for i in range(12):
                    for j in range(len(sites)):
                        if target_ok[i, j] and np.isfinite(pp[i, j]):
                            pred_rows.append(
                                {
                                    "indicator": ind,
                                    "model": model,
                                    "path": path,
                                    "Site": sites[j],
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
                for j in range(len(sites)):
                    if target_ok[i, j]:
                        pred_rows.append(
                            {
                                "indicator": ind,
                                "model": base_name,
                                "path": "one_step",
                                "Site": sites[j],
                                "month": i + 1,
                                "observed": true_test[i, j],
                                "predicted": float(pp[i, j]),
                            }
                        )
    pd.DataFrame(strict_rows).to_csv(
        OUT / "star_strict_validation_155.csv", index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(pred_rows).to_csv(
        OUT / "star_strict_predictions_155.csv", index=False, encoding="utf-8-sig"
    )
    print("B normalized max diff vs existing", max_diff)
    print("\nNested K5 fits:")
    print(
        fit_df.query("weight=='K5'")
        [["indicator", "model", "n", "R2_overall", "R2_within", "median_site_R2", "negative_sites"]]
        .to_string(index=False)
    )
    print("\nSTAR Theta by weight / robust SE:")
    print(
        coef_df.query("weight=='K5' and model=='STAR' and term=='Theta'")
        [["indicator", "coef", "se_lake", "p_lake", "se_two_way", "p_two_way", "se_hac12", "p_hac12"]]
        .round(4)
        .to_string(index=False)
    )
    print("\nStrict 155 validation (one-step):")
    print(
        pd.DataFrame(strict_rows).query("path=='one_step'")
        [["indicator", "model", "n", "R2_overall", "R2_within", "RMSE", "MAE"]]
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
