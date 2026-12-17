# -*- coding: utf-8 -*-
"""GWR / two-term MGWR on the revised trend slopes + same-scale comparison.

GWR follows Fotheringham et al. (2002) adaptive bisquare; the AICc formula is
AICc = n ln(2*pi) + n ln(RSS/n) + n + 2n(trS+1)/(n-trS-2).
MGWR uses back-fitting with bandwidths for the intercept and the (single)
slope covariate, selected on a grid by the same AICc (hat-trace approximation).
"""
import os, sys, math, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from importlib import util
spec = util.spec_from_file_location("g", os.path.join(os.path.dirname(__file__), "11_gwr_test.py"))
g = util.module_from_spec(spec); spec.loader.exec_module(g)

OUT = "通用/数据/data_revised"
INDS = ["WT", "DO", "TN", "TP"]
tr = pd.read_csv(os.path.join(OUT, "trend_matrix.csv"))
panel = pd.read_csv(os.path.join(OUT, "standardized_long_dataset.csv"), parse_dates=["date"])
base = panel.groupby("Site")[INDS].mean()
n_sites = panel.Site.nunique()


def gwr_aicc_scan(D, y, X, bs):
    recs = []
    for b in bs:
        r = g.gwr_fit(D, y, X, b)
        recs.append((b, r["r2"], r["adj"], r["aicc"], math.sqrt(r["rss"] / len(y)), r["trS"]))
    return pd.DataFrame(recs, columns=["b", "r2", "adj", "aicc", "rmse", "trS"])


def mgwr_fit_fast(z, y, W0, W1, max_iter=300, tol=1e-9):
    n = len(y)
    b1 = np.zeros(n)
    b0 = g.wmean(W0, y) if hasattr(g, "wmean") else (W0 @ y) / W0.sum(axis=1)
    for it in range(max_iter):
        r0 = y - b1 * z
        b0n = (W0 @ r0) / W0.sum(axis=1)
        r1 = y - b0n
        # Each covariate is smoothed by a univariate local regression without
        # an extra local intercept (the intercept is its own MGWR component);
        # this reproduces the archived mgwr R2 and coefficient ranges.
        den = (W1 @ (z * z))
        b1n = (W1 @ (z * r1)) / np.maximum(den, 1e-15)
        delta = max(np.max(np.abs(b0n - b0)), np.max(np.abs(b1n - b1)))
        b0, b1 = b0n, b1n
        if delta < tol:
            break
    yhat = b0 + b1 * z
    resid = y - yhat
    rss = float(resid @ resid)
    sst = float(((y - y.mean()) ** 2).sum())
    r2 = 1 - rss / sst
    tr0 = float(np.sum(np.diag(W0) / W0.sum(axis=1)))
    tr1 = float(np.sum(z * z * np.diag(W1) / np.maximum(den, 1e-15)))
    trS = tr0 + tr1
    aicc = np.inf if n - trS - 2 <= 0 else n * np.log(2 * np.pi) + n * np.log(rss / n) + n + 2 * n * (trS + 1) / (n - trS - 2)
    adj = 1 - (1 - r2) * (n - 1) / (n - trS - 1)
    # local standard errors
    sigma2 = rss / (n - trS)
    se0 = np.sqrt(sigma2 * np.sum(W0 ** 2, axis=1)) / W0.sum(axis=1)
    se1 = np.sqrt(sigma2 * ((W1 ** 2) @ (z * z))) / np.maximum(den, 1e-15)
    return dict(b0=b0, b1=b1, yhat=yhat, resid=resid, rss=rss, r2=r2, adj=adj, aicc=aicc,
                trS=trS, t0=b0 / se0, t1=b1 / se1, se0=se0, se1=se1, it=it, den=den)


def mgwr_grid(z, y, D, bs, Ws=None):
    if Ws is None:
        Ws = {b: g.adaptive_weights(D, b) for b in bs}
    recs = []
    for b0 in bs:
        for b1 in bs:
            r = mgwr_fit_fast(z, y, Ws[b0], Ws[b1])
            if np.isfinite(r["aicc"]):
                recs.append((b0, b1, r["r2"], r["adj"], r["aicc"], r["trS"], r["it"]))
    return pd.DataFrame(recs, columns=["b0", "b1", "r2", "adj", "aicc", "trS", "it"])


def predict_gwr(D_tr, y_tr, X_tr, D_te_tr, X_te, b):
    """D_te_tr: test x train distance; returns predictions and betas at test points."""
    dmax = np.partition(D_te_tr, b - 1, axis=1)[:, b - 1][:, None]
    u = D_te_tr / np.maximum(dmax, 1e-9)
    W = np.where(u < 1, (1 - u ** 2) ** 2, 0.0)
    XtWX = np.einsum("ij,jk,jl->ikl", W, X_tr, X_tr)
    XtWy = np.einsum("ij,jk,j->ik", W, X_tr, y_tr)
    beta = np.linalg.solve(XtWX, XtWy[..., None])[..., 0]
    return np.einsum("ik,ik->i", X_te, beta), beta


def predict_mgwr(D_tr, y_tr, z_tr, coords_te, b0, b1):
    """Simple local MGWR predictor at test points using training data."""
    n = len(y_tr)
    pred = np.zeros(len(coords_te))
    b1s = np.zeros(len(coords_te))
    for i, dt in enumerate(D_tr):
        # local slope with b1 nearest training lakes
        idx = np.argsort(dt)[:b1]
        d = dt[idx]
        dmax = d[-1] if d[-1] > 0 else 1e-9
        w = np.where(d / dmax < 1, (1 - (d / max(dmax, 1e-9)) ** 2) ** 2, 0.0)
        zz = z_tr[idx]; yy = y_tr[idx]
        sl = np.sum(w * zz * yy) / max(np.sum(w * zz * zz), 1e-15)
        idx0 = np.argsort(dt)[:b0]
        d0 = dt[idx0]; dmax0 = d0[-1] if d0[-1] > 0 else 1e-9
        w0 = np.where(d0 / dmax0 < 1, (1 - (d0 / max(dmax0, 1e-9)) ** 2) ** 2, 0.0)
        b0v = np.sum(w0 * (y_tr[idx0] - sl * z_tr[idx0])) / w0.sum()
        pred[i] = b0v + sl * 0  # placeholder, z_test added below
        b1s[i] = sl
        pred[i] = b0v
    return pred, b1s


if __name__ == "__main__":
    res_rows, sum_rows, tv_rows = [], [], []
    dense_bs = list(range(8, n_sites + 1))
    mg_bs = sorted(set([8, 10, 12, 14, 16, 18, 20, 24, 28, 32, 40, 48, 56, 64, 80, 96, 112, 128, n_sites]))
    comp_rows = []
    for ind in INDS:
        sub = tr[tr.indicator == ind].reset_index(drop=True)
        coords = sub[["Longitude", "Latitude"]].to_numpy()
        D = g.haversine(coords[:, 0], coords[:, 1])
        y = sub["sen_slope"].to_numpy(float)
        v = sub["Site"].map(base[ind]).to_numpy(float)
        vz = (v - v.mean()) / v.std(ddof=1)
        X = np.column_stack([vz, np.ones(len(y))])
        t0 = time.time()
        scan = gwr_aicc_scan(D, y, X, dense_bs)
        best = scan.loc[scan.aicc.idxmin()]
        bw = int(best.b)
        rg = g.gwr_fit(D, y, X, bw)
        print(f"\n=== {ind} GWR best b={bw} R2={rg['r2']:.4f} adj={rg['adj']:.4f} AICc={rg['aicc']:.2f} trS={rg['trS']:.1f} scan {time.time()-t0:.1f}s")
        print("  top AICc rows:\n", scan.nsmallest(5, "aicc").round(3).to_string(index=False))
        for i, (site, row) in enumerate(sub.iterrows()):
            res_rows.append(dict(Site=row.Site, indicator=ind, Longitude=row.Longitude, Latitude=row.Latitude,
                                 sen_slope=row.sen_slope, local_intercept=rg["beta"][i, 1],
                                 local_baseline_mean=rg["beta"][i, 0], t_intercept=rg["t"][i, 1],
                                 t_baseline_mean=rg["t"][i, 0], sig_baseline=abs(rg["t"][i, 0]) > 1.96,
                                 se_baseline=rg["se"][i, 0], se_intercept=rg["se"][i, 1]))
        tv_rows.append(dict(indicator=ind, model="GWR", bw_intercept=bw, bw_baseline_mean=bw, R2=rg["r2"], adj_R2=rg["adj"],
                            AICc=rg["aicc"], trS=rg["trS"]))
        # MGWR grid
        t0 = time.time()
        Ws = {b: g.adaptive_weights(D, b) for b in mg_bs}
        grid = mgwr_grid(vz, y, D, mg_bs, Ws)
        bmg = grid.loc[grid.aicc.idxmin()]
        b0, b1 = int(bmg.b0), int(bmg.b1)
        rm = mgwr_fit_fast(vz, y, Ws[b0], Ws[b1])
        print(f"=== {ind} MGWR best b0={b0} b1={b1} R2={rm['r2']:.4f} adj={rm['adj']:.4f} AICc={rm['aicc']:.2f} trS={rm['trS']:.1f} grid {time.time()-t0:.1f}s")
        print("  top MGWR:\n", grid.nsmallest(5, "aicc").round(3).to_string(index=False))
        for i, (site, row) in enumerate(sub.iterrows()):
            tv = [r for r in res_rows if r["Site"] == row.Site and r["indicator"] == ind][0]
            tv.update(local_intercept_mgwr=rm["b0"][i], local_baseline_mean_mgwr=rm["b1"][i],
                      t_intercept_mgwr=float(rm["t0"][i]), t_baseline_mean_mgwr=float(rm["t1"][i]),
                      sig_baseline_mgwr=abs(rm["t1"][i]) > 1.96,
                      se_baseline_mgwr=float(rm["se1"][i]), se_intercept_mgwr=float(rm["se0"][i]))
        sum_rows.append(dict(indicator=ind, bw_intercept=b0, bw_baseline_mean=b1, R2=rm["r2"], adj_R2=rm["adj"],
                             AICc=rm["aicc"], trS=rm["trS"], sig_count_196=int((abs(rm["t1"]) > 1.96).sum()),
                             sig_count_2576=int((abs(rm["t1"]) > 2.576).sum()),
                             coef_min=float(rm["b1"].min()), coef_max=float(rm["b1"].max())))
        print("  MGWR sig |t|>1.96", int((abs(rm["t1"]) > 1.96).sum()), ">2.576", int((abs(rm["t1"]) > 2.576).sum()),
              "coef range", round(float(rm["b1"].min()), 6), round(float(rm["b1"].max()), 6))

        # ---- same-scale comparison: OLS / GWR / MGWR with 80/20 lake holdout ----
        rng = np.random.RandomState(42)
        perm = rng.permutation(len(y)); n_tr = int(len(y) * 0.8)
        tr_idx, te_idx = perm[:n_tr], perm[n_tr:]
        # OLS
        Xo = np.column_stack([np.ones(len(y)), vz])
        bo, *_ = np.linalg.lstsq(Xo, y, rcond=None)
        yh = Xo @ bo; ro = y - yh; rss = float(ro @ ro); tss = float(((y - y.mean()) ** 2).sum())
        r2o = 1 - rss / tss; n = len(y); k = 2
        aicco = n * np.log(2 * np.pi) + n * np.log(rss / n) + n + 2 * n * (k + 1) / (n - k - 2)
        adj_o = 1 - (1 - r2o) * (n - 1) / (n - k)
        botr, *_ = np.linalg.lstsq(Xo[tr_idx], y[tr_idx], rcond=None)
        pte = Xo[te_idx] @ botr
        rt = y[te_idx] - pte; r2te = 1 - float(rt @ rt) / float(((y[te_idx] - y[te_idx].mean()) ** 2).sum())
        rmste = float(np.sqrt(np.mean(rt ** 2)))
        comp_rows.append(dict(indicator=ind, model="OLS", R2=r2o, adj_R2=adj_o, AICc=aicco, RMSE=float(np.sqrt(rss / n)),
                              test_R2=r2te, test_RMSE=rmste))
        # GWR in-sample (already) and test
        rssg = rg["rss"]
        bw_tr = int(scan.loc[scan.aicc.idxmin(), "b"])  # placeholder full; training selection below
        scan_tr = gwr_aicc_scan(D[np.ix_(tr_idx, tr_idx)], y[tr_idx], X[tr_idx], range(8, n_tr + 1))
        bw_tr = int(scan_tr.loc[scan_tr.aicc.idxmin(), "b"])
        D_te_tr = D[np.ix_(te_idx, tr_idx)]
        pte_g, _ = predict_gwr(D_te_tr, y[tr_idx], X[tr_idx], D_te_tr, X[te_idx], bw_tr)
        rt = y[te_idx] - pte_g
        r2te_g = 1 - float(rt @ rt) / float(((y[te_idx] - y[te_idx].mean()) ** 2).sum())
        comp_rows.append(dict(indicator=ind, model="GWR", R2=rg["r2"], adj_R2=rg["adj"], AICc=rg["aicc"],
                              RMSE=float(np.sqrt(rg["rss"] / n)), test_R2=r2te_g, test_RMSE=float(np.sqrt(np.mean(rt ** 2)))))
        # MGWR test: bandwidths selected on training data
        t0 = time.time()
        Dtr = D[np.ix_(tr_idx, tr_idx)]
        bs_tr = [b for b in mg_bs if b <= n_tr] + [n_tr]
        bs_tr = sorted(set(bs_tr))
        Wstr = {b: g.adaptive_weights(Dtr, b) for b in bs_tr}
        grid_tr = mgwr_grid(vz[tr_idx], y[tr_idx], Dtr, bs_tr, Wstr)
        bm_tr = grid_tr.loc[grid_tr.aicc.idxmin()]
        # local predictor for MGWR at test points
        ztr = vz[tr_idx]; ytr = y[tr_idx]
        b0t, b1t = int(bm_tr.b0), int(bm_tr.b1)
        pred_test = np.zeros(len(te_idx))
        for i, ti in enumerate(te_idx):
            dt = D[ti, tr_idx]
            idx1 = np.argsort(dt)[:b1t]
            d1 = dt[idx1]; dmax1 = d1[-1] if d1[-1] > 0 else 1e-9
            w1 = np.where(d1 / dmax1 < 1, (1 - (d1 / max(dmax1, 1e-9)) ** 2) ** 2, 0.0)
            zz = ztr[idx1]; yy = ytr[idx1]
            sl = np.sum(w1 * zz * yy) / max(np.sum(w1 * zz * zz), 1e-15)
            idx0 = np.argsort(dt)[:b0t]
            d0 = dt[idx0]; dmax0 = d0[-1] if d0[-1] > 0 else 1e-9
            w0 = np.where(d0 / dmax0 < 1, (1 - (d0 / max(dmax0, 1e-9)) ** 2) ** 2, 0.0)
            b0v = np.sum(w0 * (ytr[idx0] - sl * ztr[idx0])) / w0.sum()
            pred_test[i] = b0v + sl * vz[ti]
        rt = y[te_idx] - pred_test
        r2te_m = 1 - float(rt @ rt) / float(((y[te_idx] - y[te_idx].mean()) ** 2).sum())
        comp_rows.append(dict(indicator=ind, model="MGWR", R2=rm["r2"], adj_R2=rm["adj"], AICc=rm["aicc"],
                              RMSE=float(np.sqrt(rm["rss"] / n)), test_R2=r2te_m, test_RMSE=float(np.sqrt(np.mean(rt ** 2)))))
        print(f"  comparison: OLS R2={r2o:.4f} test={r2te:.4f}; GWR bw_tr={bw_tr} test={r2te_g:.4f}; MGWR bw_tr=({b0t},{b1t}) test={r2te_m:.4f} ({time.time()-t0:.1f}s)")

    res = pd.DataFrame(res_rows)
    res.to_csv(os.path.join(OUT, "mgwr_tvalues.csv"), index=False, encoding="utf-8-sig")
    pd.DataFrame(sum_rows).to_csv(os.path.join(OUT, "mgwr_summary.csv"), index=False, encoding="utf-8-sig")
    comp = pd.DataFrame(comp_rows)
    comp.to_csv(os.path.join(OUT, "model_compare_spatial.csv"), index=False, encoding="utf-8-sig")
    print("\nMGWR summary:\n", pd.DataFrame(sum_rows).round(4).to_string(index=False))
    print("\nSpatial comparison:\n", comp.round(4).to_string(index=False))
