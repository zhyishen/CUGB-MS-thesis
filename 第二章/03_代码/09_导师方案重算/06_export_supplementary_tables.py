# -*- coding: utf-8 -*-
"""Export the compact per-lake seasonal Sen and stability table."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "第二章" / "02_数据" / "导师方案重算"
INDS = ["WT", "DO", "TN", "TP"]


def main():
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
        OUT / "电子附表_湖泊季节Sen与稳定性.csv", index=False, encoding="utf-8-sig"
    )
    print("main", len(main))


if __name__ == "__main__":
    main()
