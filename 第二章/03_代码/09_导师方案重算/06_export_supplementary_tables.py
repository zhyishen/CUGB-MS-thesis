# -*- coding: utf-8 -*-
"""Export compact per-station trend/sensitivity tables for appendix B."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]


def main():
    methods = pd.read_csv(OUT / "trend_all_methods.csv", encoding="utf-8-sig")
    methods = methods.loc[methods["scheme"] == "A"].copy()
    cols = [
        "Site", "indicator", "Province", "Basin", "method", "n", "S",
        "variance", "Z", "P", "q155", "q620", "slope_year",
        "direction_conflict",
    ]
    methods = methods[cols].sort_values(["indicator", "Site", "method"])
    methods.to_csv(
        OUT / "电子附表B_逐站五法结果.csv", index=False, encoding="utf-8-sig"
    )

    main = pd.read_csv(OUT / "trend_seasonal_sen_A.csv", encoding="utf-8-sig").merge(
        methods[["Site", "indicator", "Province", "Basin"]].drop_duplicates(),
        on=["Site", "indicator"],
        how="left",
    )
    keep = [
        "Site", "indicator", "Province", "Basin", "seasonal_sen_year",
        "exact_p", "q155", "q620", "BY155", "n_valid_observations",
        "n_year_pairs", "omit_min", "omit_max",
        "all_positive_after_omitting_any_year",
        "all_negative_after_omitting_any_year",
        "crosses_zero_after_omitting_year",
    ]
    main[keep].sort_values(["indicator", "Site"]).to_csv(
        OUT / "电子附表B_季节Sen与稳定性.csv", index=False, encoding="utf-8-sig"
    )
    print("methods", len(methods), "main", len(main))


if __name__ == "__main__":
    main()
