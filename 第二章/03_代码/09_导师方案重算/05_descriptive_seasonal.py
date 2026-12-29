# -*- coding: utf-8 -*-
"""Descriptive seasonal and interannual features under the A scheme."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]


def main():
    q = pd.read_csv(OUT / "quality_flags_lake_A_B_C.csv", encoding="utf-8-sig")
    q["Year"] = pd.to_datetime(q["date"]).dt.year
    q["Month"] = pd.to_datetime(q["date"]).dt.month
    series_rows = []
    climate_rows = []
    annual_rows = []
    summary = []
    for ind in INDS:
        z = q[q["indicator"] == ind]
        wide = z.pivot(index="date", columns="waterbody_id", values="A")
        dates = pd.to_datetime(wide.index)
        monthly_mean = wide.mean(axis=1)
        q10 = wide.quantile(0.1, axis=1)
        q90 = wide.quantile(0.9, axis=1)
        for date in wide.index:
            series_rows.append(
                {
                    "indicator": ind,
                    "date": date,
                    "mean_A": monthly_mean.loc[date],
                    "p10_A": q10.loc[date],
                    "p90_A": q90.loc[date],
                }
            )
        clim = monthly_mean.groupby(dates.month).mean()
        for m in range(1, 13):
            climate_rows.append({"indicator": ind, "month": m, "climatology_A": clim.loc[m]})
        ann = monthly_mean.groupby(dates.year).mean()
        for year, val in ann.items():
            annual_rows.append({"indicator": ind, "year": int(year), "mean_A": float(val)})
        lake_clim = z.pivot_table(
            index=["waterbody_id", "Month"], values="A", aggfunc="mean"
        ).reset_index()
        lake_amp = lake_clim.groupby("waterbody_id")["A"].agg(lambda x: x.max() - x.min())
        summary.append(
            {
                "indicator": ind,
                "overall_mean_A": float(wide.stack().mean()),
                "linear_slope_per_year_descriptive": float(np.polyfit(np.arange(96) / 12, monthly_mean.to_numpy(), 1)[0]),
                "annual_min": float(ann.min()),
                "annual_max": float(ann.max()),
                "peak_month": int(clim.idxmax()),
                "peak_value": float(clim.max()),
                "trough_month": int(clim.idxmin()),
                "trough_value": float(clim.min()),
                "seasonal_amplitude": float(clim.max() - clim.min()),
                "mean_10_90_band_width": float((q90 - q10).mean()),
                "median_lake_seasonal_amplitude": float(lake_amp.median()),
            }
        )
    pd.DataFrame(series_rows).to_csv(OUT / "monthly_series_A.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(climate_rows).to_csv(OUT / "monthly_climatology_A.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(annual_rows).to_csv(OUT / "annual_mean_A.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(summary).to_csv(OUT / "descriptive_seasonal_A.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
