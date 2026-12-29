# -*- coding: utf-8 -*-
"""Export compact per-lake trend/sensitivity tables for appendix B."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]


def main():
    methods = pd.read_csv(OUT / "trend_all_methods.csv", encoding="utf-8-sig")
    methods = methods.loc[methods["scheme"] == "A"].copy()
    cols = [
        "waterbody_id", "waterbody_name", "n_sites", "indicator", "Province", "Basin",
        "method", "n", "S", "variance", "Z", "P", "q75", "q300", "BY75", "slope_year",
        "direction_conflict",
    ]
    methods = methods[cols].sort_values(["indicator", "waterbody_id", "method"])
    methods.to_csv(
        OUT / "电子附表B_逐湖五法结果.csv", index=False, encoding="utf-8-sig"
    )

    main = pd.read_csv(OUT / "trend_seasonal_sen_A.csv", encoding="utf-8-sig")
    keep = [
        "waterbody_id", "waterbody_name", "n_sites", "indicator", "Province", "Basin",
        "seasonal_sen_year", "exact_p", "q75", "q300", "BY75", "n_valid_observations",
        "n_year_pairs", "omit_min", "omit_max",
        "all_positive_after_omitting_any_year",
        "all_negative_after_omitting_any_year",
        "crosses_zero_after_omitting_year",
    ]
    main[keep].sort_values(["indicator", "waterbody_id"]).to_csv(
        OUT / "电子附表B_湖泊季节Sen与稳定性.csv", index=False, encoding="utf-8-sig"
    )
    print("methods", len(methods), "main", len(main))


if __name__ == "__main__":
    main()
