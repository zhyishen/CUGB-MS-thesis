# -*- coding: utf-8 -*-
"""Module 2 pre-study: ETS, Kalman, TCN and PatchTST rate models.

Evaluation protocol (chronological, 155 monitoring sites across 75 lakes x 4 indicators):
  fit/early-stop: monthly d1 (2016-02..2021-12), annual d12 (2017-01..2021-12)
  inner validation for deep models: 2021
  test: 2022-01..2023-12 (24 months)
Task A: one-step-ahead forecast of the monthly rate on the test period.
Task B: multi-step forecast of the year-over-year rate for the same 24 test months.
Persistence is included as a reference baseline.
"""
import argparse
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import roc_auc_score, roc_curve

from common import (OUT_DIR, INDS, TRAIN_END, TEST_START, MODEL_ORDER,
                    load_panel, load_rates)
from deep_models import TCN, PatchTST, train_one, refit_epochs

torch.set_num_threads(8)
W = 12
TEST_N = 24


def build_arrays():
    panel = load_panel()
    sites = panel["Site"].drop_duplicates().tolist()
    rm = load_rates("monthly")
    ra = load_rates("annual")
    mats, dates = {}, {}
    for rt, df in [("monthly", rm), ("annual", ra)]:
        ds = np.array(sorted(df["date"].unique()))
        dates[rt] = ds
        mats[rt] = {}
        for ind in INDS:
            w = df[df.indicator == ind].pivot(index="date", columns="Site",
                                               values="rate").reindex(index=ds, columns=sites)
            mats[rt][ind] = w.to_numpy(float).T
    return sites, mats, dates


def pred_table(sites, dates, obs, pred, indicator, rate_type, model):
    n, k = pred.shape
    out = pd.DataFrame({
        "Site": np.repeat(sites, k),
        "indicator": indicator,
        "date": np.tile(dates, n),
        "observed": obs.reshape(-1),
        "predicted": pred.reshape(-1),
    })
    out["rate_type"] = rate_type
    out["model"] = model
    return out


def test_dates(dates, rate_type):
    return dates[dates >= TEST_START]


def obs_matrix(a, dates, rate_type):
    m = dates >= TEST_START
    return a[:, m], test_dates(dates, rate_type)


def predict_persistence(mats, dates, sites):
    res = {}
    for ind in INDS:
        a = mats["monthly"][ind]
        m = dates["monthly"] >= TEST_START
        idx = np.where(m)[0]
        res.setdefault("monthly", {})[ind] = a[:, idx - 1]
        a = mats["annual"][ind]
        last = np.where(dates["annual"] <= TRAIN_END)[0][-1]
        res.setdefault("annual", {})[ind] = np.repeat(a[:, [last]], TEST_N, axis=1)
    return res


def run_ets(mats, dates, sites, force=False):
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    preds = {}
    for rt in ["monthly", "annual"]:
        ds = dates[rt]
        for ind in INDS:
            a = mats[rt][ind]
            outfile = OUT_DIR / f"pred_{rt}_ETS_{ind}.csv"
            cache = OUT_DIR / f"cache_{rt}_ETS_{ind}.npy"
            if cache.exists() and not force:
                preds.setdefault(rt, {})[ind] = np.load(cache)
                continue
            n = a.shape[0]
            pred = np.full((n, TEST_N), np.nan)
            t0 = time.time()
            for i in range(n):
                y = pd.Series(a[i], index=pd.DatetimeIndex(ds))
                train = y.loc[:TRAIN_END]
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        if rt == "monthly":
                            fit = ExponentialSmoothing(
                                train, trend="add", damped_trend=True,
                                seasonal="add", seasonal_periods=12,
                                initialization_method="estimated"
                            ).fit(optimized=True)
                            par = fit.params
                            mod = ExponentialSmoothing(
                                y, trend="add", damped_trend=True,
                                seasonal="add", seasonal_periods=12,
                                initialization_method="known",
                                initial_level=par["initial_level"],
                                initial_trend=par["initial_trend"],
                                initial_seasonal=par["initial_seasons"]
                            )
                            rf = mod.fit(
                                smoothing_level=par["smoothing_level"],
                                smoothing_trend=par["smoothing_trend"],
                                smoothing_seasonal=par["smoothing_seasonal"],
                                damping_trend=par["damping_trend"], optimized=False
                            )
                            p = rf.fittedvalues.reindex(test_dates(ds, rt)).to_numpy(float)
                        else:
                            fit = ExponentialSmoothing(
                                train, trend="add", damped_trend=True, seasonal=None,
                                initialization_method="estimated"
                            ).fit(optimized=True)
                            p = fit.forecast(TEST_N).to_numpy(float)
                    if len(p) == TEST_N and np.isfinite(p).all():
                        pred[i] = p
                except Exception:
                    # leave NaN; handled with a fallback below
                    pass
            # Fallback for any series that failed: carry last observed value/seasonal-like persistence
            miss = ~np.isfinite(pred).all(axis=1)
            if miss.any():
                if rt == "monthly":
                    idx = np.where(ds >= TEST_START)[0]
                    pred[miss] = a[miss][:, idx - 1]
                else:
                    last = np.where(ds <= TRAIN_END)[0][-1]
                    pred[miss] = np.repeat(a[miss][:, [last]], TEST_N, axis=1)
                print(f"  [{rt}/{ind}] ETS fallback for {miss.sum()} series")
            np.save(cache, pred)
            preds.setdefault(rt, {})[ind] = pred
            print(f"  ETS {rt}/{ind}: {time.time()-t0:.1f}s, fallback={int(miss.sum())}")
            obs, td = obs_matrix(a, ds, rt)
            pred_table(sites, td, obs, pred, ind, rt, "ETS").to_csv(outfile, index=False,
                                                                   encoding="utf-8-sig")
    return preds


def run_kalman(mats, dates, sites, force=False):
    from statsmodels.tsa.statespace.structural import UnobservedComponents
    preds = {}
    for rt in ["monthly", "annual"]:
        ds = dates[rt]
        for ind in INDS:
            a = mats[rt][ind]
            cache = OUT_DIR / f"cache_{rt}_Kalman_{ind}.npy"
            if cache.exists() and not force:
                preds.setdefault(rt, {})[ind] = np.load(cache)
                continue
            n = a.shape[0]
            pred = np.full((n, TEST_N), np.nan)
            t0 = time.time()
            for i in range(n):
                y = pd.Series(a[i], index=pd.DatetimeIndex(ds))
                train = y.loc[:TRAIN_END]
                try:
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore")
                        res = UnobservedComponents(train, level="local linear trend").fit(
                            disp=False, maxiter=200)
                        if rt == "monthly":
                            ap = res.apply(y)
                            p = ap.fittedvalues.reindex(test_dates(ds, rt)).to_numpy(float)
                        else:
                            p = np.asarray(res.forecast(TEST_N), float)
                    if len(p) == TEST_N and np.isfinite(p).all():
                        pred[i] = p
                except Exception:
                    pass
            miss = ~np.isfinite(pred).all(axis=1)
            if miss.any():
                if rt == "monthly":
                    idx = np.where(ds >= TEST_START)[0]
                    pred[miss] = a[miss][:, idx - 1]
                else:
                    last = np.where(ds <= TRAIN_END)[0][-1]
                    pred[miss] = np.repeat(a[miss][:, [last]], TEST_N, axis=1)
                print(f"  [{rt}/{ind}] Kalman fallback for {miss.sum()} series")
            np.save(cache, pred)
            preds.setdefault(rt, {})[ind] = pred
            print(f"  Kalman {rt}/{ind}: {time.time()-t0:.1f}s, fallback={int(miss.sum())}")
            obs, td = obs_matrix(a, ds, rt)
            pred_table(sites, td, obs, pred, ind, rt, "Kalman").to_csv(
                OUT_DIR / f"pred_{rt}_Kalman_{ind}.csv", index=False, encoding="utf-8-sig")
    return preds


def make_windows(a, idx, W):
    idx = np.asarray(idx)
    idx = idx[idx >= W]
    X = np.stack([a[:, t - W:t] for t in idx], axis=1)  # N x K x W
    y = a[:, idx]                                       # N x K
    return X.reshape(-1, W), y.reshape(-1), idx


def scale_fit(a, mask):
    v = a[:, mask]
    mu, sd = float(v.mean()), float(v.std())
    if not np.isfinite(sd) or sd < 1e-8:
        sd = 1.0
    return mu, sd


def run_deep(mats, dates, sites, model_name, force=False):
    preds = {}
    val_rows = []
    for rt in ["monthly", "annual"]:
        ds = dates[rt]
        for ind in INDS:
            a = mats[rt][ind]
            cache = OUT_DIR / f"cache_{rt}_{model_name}_{ind}.npy"
            valfile = OUT_DIR / "deep_validation.csv"
            if cache.exists() and not force:
                preds.setdefault(rt, {})[ind] = np.load(cache)
                continue
            t0 = time.time()
            # inner split: <=2020-12 train, 2021 validation
            m_inner = ds <= pd.Timestamp("2020-12-01")
            m_val = (ds >= pd.Timestamp("2021-01-01")) & (ds <= TRAIN_END)
            m_outer = ds <= TRAIN_END
            mu_i, sd_i = scale_fit(a, m_inner)
            Xtr, ytr, _ = make_windows((a - mu_i) / sd_i, np.where(m_inner)[0], W)
            Xva, yva, _ = make_windows((a - mu_i) / sd_i, np.where(m_val)[0], W)
            torch.manual_seed(100 + INDS.index(ind) + (0 if rt == "monthly" else 10) +
                              (0 if model_name == "TCN" else 20))

            def factory():
                if model_name == "TCN":
                    return TCN(seq_len=W, channels=24, dilations=(1, 2, 4))
                return PatchTST(seq_len=W, patch_len=4, stride=2, d_model=24,
                                n_heads=4, n_layers=1)

            early, best_epoch, best_val = train_one(
                factory(), Xtr, ytr, Xva, yva, max_epochs=30, batch_size=256,
                lr=1e-3, patience=7, seed=101, verbose=True
            )
            # outer fit: through 2021-12, same number of epochs selected by 2021 validation
            mu_o, sd_o = scale_fit(a, m_outer)
            Xo, yo, _ = make_windows((a - mu_o) / sd_o, np.where(m_outer)[0], W)
            final = refit_epochs(Xo, yo, factory, best_epoch, batch_size=256,
                                 lr=1e-3, seed=202)
            with torch.no_grad():
                if rt == "monthly":
                    idx = np.where(ds >= TEST_START)[0]
                    Xte = np.stack([(a[:, t - W:t] - mu_o) / sd_o for t in idx], axis=1)
                    flat = Xte.reshape(-1, W)
                    pred_scaled = final(torch.tensor(flat, dtype=torch.float32)).numpy()
                    pred = pred_scaled.reshape(a.shape[0], len(idx)) * sd_o + mu_o
                else:
                    last_idx = np.where(m_outer)[0][-1]
                    win = (a[:, last_idx - W + 1:last_idx + 1] - mu_o) / sd_o
                    pp = np.empty((a.shape[0], TEST_N), float)
                    for h in range(TEST_N):
                        with torch.no_grad():
                            ps = final(torch.tensor(win, dtype=torch.float32)).numpy()
                        pp[:, h] = ps * sd_o + mu_o
                        win = np.concatenate([win[:, 1:], ps[:, None]], axis=1)
                    pred = pp
            if not np.isfinite(pred).all():
                raise RuntimeError(f"non-finite prediction for {rt}/{model_name}/{ind}")
            np.save(cache, pred)
            preds.setdefault(rt, {})[ind] = pred
            val_rows.append({"rate_type": rt, "indicator": ind, "model": model_name,
                             "best_epoch": int(best_epoch), "val_mse_scaled": float(best_val)})
            pd.DataFrame(val_rows).to_csv(valfile, index=False, encoding="utf-8-sig")
            print(f"  {model_name} {rt}/{ind}: best_epoch={best_epoch}, "
                  f"val_mse={best_val:.5f}, {time.time()-t0:.1f}s")
            obs, td = obs_matrix(a, ds, rt)
            pred_table(sites, td, obs, pred, ind, rt, model_name).to_csv(
                OUT_DIR / f"pred_{rt}_{model_name}_{ind}.csv", index=False,
                encoding="utf-8-sig")
    return preds


def metrics_from_predictions(models, rates_mats, dates):
    """Long metrics table + horizon table; writes to 第三章前期预研/02_数据/."""
    rows = []
    for rt in ["monthly", "annual"]:
        for model in models:
            df = pd.concat([pd.read_csv(OUT_DIR / f"pred_{rt}_{model}_{ind}.csv",
                                        parse_dates=["date"])
                            for ind in INDS], ignore_index=True)
            for ind in INDS:
                g = df[df.indicator == ind]
                e = g.observed - g.predicted
                rmse = np.sqrt(np.mean(e ** 2))
                mae = np.mean(np.abs(e))
                r2 = 1 - np.sum(e ** 2) / np.sum((g.observed - g.observed.mean()) ** 2)
                rows.append({"rate_type": rt, "indicator": ind, "model": model,
                             "n": len(g), "RMSE": rmse, "MAE": mae, "R2": r2,
                             "bias": np.mean(g.predicted - g.observed)})
    met = pd.DataFrame(rows)
    # skill relative to persistence
    base = met[met.model == "Persistence"].set_index(["rate_type", "indicator"])["RMSE"]
    met["skill_vs_persistence"] = [1 - r.RMSE / base.loc[(r.rate_type, r.indicator)]
                                   for r in met.itertuples()]
    met.to_csv(OUT_DIR / "model_metrics.csv", index=False, encoding="utf-8-sig")

    hrows = []
    for rt in ["annual"]:
        for model in models:
            df = pd.concat([pd.read_csv(OUT_DIR / f"pred_{rt}_{model}_{ind}.csv",
                                        parse_dates=["date"])
                            for ind in INDS], ignore_index=True)
            for (ind,), g in df.groupby(["indicator"]):
                g = g.sort_values(["Site", "date"])
                g["horizon"] = g.groupby("Site").cumcount() + 1
                for h, gh in g.groupby("horizon"):
                    e = gh.observed - gh.predicted
                    hrows.append({"rate_type": rt, "indicator": ind, "model": model,
                                  "horizon": h, "RMSE": np.sqrt(np.mean(e ** 2)),
                                  "MAE": np.mean(np.abs(e))})
    hdf = pd.DataFrame(hrows)
    hdf.to_csv(OUT_DIR / "model_rmse_by_horizon.csv", index=False, encoding="utf-8-sig")
    return met, hdf


def abrupt_response(models):
    """Proxy evaluation: do monthly one-step residuals flag extreme rate months?"""
    rm = load_rates("monthly")
    rows, thresholds = [], []
    for ind in INDS:
        train_vals = rm[(rm.indicator == ind) & (rm.date <= TRAIN_END)]["rate"].to_numpy()
        thr = np.quantile(np.abs(train_vals), 0.95)
        thresholds.append({"indicator": ind, "threshold_abs_rate_p95_train": thr})
        for model in models:
            df = pd.read_csv(OUT_DIR / f"pred_monthly_{model}_{ind}.csv", parse_dates=["date"])
            event = (np.abs(df.observed.to_numpy()) > thr).astype(int)
            score = np.abs(df.observed.to_numpy() - df.predicted.to_numpy())
            if event.sum() == 0 or event.sum() == len(event):
                auc = np.nan
                rec = np.nan
            else:
                auc = roc_auc_score(event, score)
                fpr, tpr, _ = roc_curve(event, score)
                rec = float(np.interp(0.10, fpr, tpr))
            rows.append({"indicator": ind, "model": model, "event_share": event.mean(),
                         "auroc": auc, "recall_at_fpr10": rec})
    pd.DataFrame(rows).to_csv(OUT_DIR / "abrupt_event_metrics.csv", index=False,
                              encoding="utf-8-sig")
    pd.DataFrame(thresholds).to_csv(OUT_DIR / "abrupt_event_thresholds.csv", index=False,
                                    encoding="utf-8-sig")
    print(pd.DataFrame(rows).round(3).to_string(index=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    sites, mats, dates = build_arrays()
    print("sites", len(sites), "monthly", mats["monthly"]["WT"].shape,
          "annual", mats["annual"]["WT"].shape)
    # Persistence
    pp = predict_persistence(mats, dates, sites)
    for rt in ["monthly", "annual"]:
        for ind in INDS:
            a = mats[rt][ind]
            obs, td = obs_matrix(a, dates[rt], rt)
            pred_table(sites, td, obs, pp[rt][ind], ind, rt, "Persistence").to_csv(
                OUT_DIR / f"pred_{rt}_Persistence_{ind}.csv", index=False, encoding="utf-8-sig")
    print("running ETS ...")
    run_ets(mats, dates, sites, force=args.force)
    print("running Kalman ...")
    run_kalman(mats, dates, sites, force=args.force)
    for name in ["TCN", "PatchTST"]:
        print("running", name, "...")
        run_deep(mats, dates, sites, name, force=args.force)
    models = MODEL_ORDER
    met, hdf = metrics_from_predictions(models, mats, dates)
    print(met.round(3).to_string(index=False))
    print("\nAggregate mean rank (RMSE):")
    print(met.groupby(["rate_type", "model"])["RMSE"].mean().unstack(0).round(4).to_string())
    abrupt_response(models)
    print("done")


if __name__ == "__main__":
    main()
