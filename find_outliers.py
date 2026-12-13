"""Detect global and contextual energy usage outliers in the smart-meter CSV using pandas."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

DEFAULT_INPUT = Path(__file__).with_name("synthetic_smart_energy_dataset.csv")


def iqr_bounds(series: pd.Series, factor: float = 1.5) -> tuple[float, float]:
    """Return (lower, upper) Tukey IQR fences for a numeric series."""
    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    return q1 - factor * iqr, q3 + factor * iqr


def flag_outliers(df: pd.DataFrame, z_threshold: float = 3.0) -> pd.DataFrame:
    """Return a copy of df annotated with global IQR, Z-score, and contextual outlier flags."""
    out = df.copy()
    kwh = out["Energy_kWh"]

    global_lo, global_hi = iqr_bounds(kwh)
    out["is_global_iqr_outlier"] = (kwh < global_lo) | (kwh > global_hi)

    std = float(kwh.std(ddof=1))
    out["z_score"] = (kwh - float(kwh.mean())) / std if std > 0 else 0.0
    out["is_zscore_outlier"] = out["z_score"].abs() > z_threshold

    grp = out.groupby(["Household_ID", "Hour"])["Energy_kWh"]
    q1 = grp.transform(lambda s: s.quantile(0.25))
    q3 = grp.transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    out["is_contextual_outlier"] = (kwh < (q1 - 1.5 * iqr)) | (kwh > (q3 + 1.5 * iqr))

    return out


def summarize_outliers(df: pd.DataFrame, flag_col: str, label: str, top_n: int = 10) -> None:
    """Print count and categorical breakdowns for rows where flag_col is True."""
    subset = df[df[flag_col]]
    pct = (len(subset) / len(df) * 100.0) if len(df) else 0.0
    print(f"\n=== {label}: {len(subset)} rows ({pct:.2f}%) ===")
    if subset.empty:
        return

    for col in ("Household_ID", "Tariff_Type", "Is_Weekend", "Month", "Hour"):
        counts = subset[col].value_counts().sort_index().to_dict()
        print(f"  By {col}: {counts}")

    cols = ["Timestamp", "Household_ID", "Energy_kWh", "Temperature_C", "Hour", "Is_Weekend", "Tariff_Type"]
    print(f"  Top {min(top_n, len(subset))} spikes:")
    print(subset.sort_values("Energy_kWh", ascending=False)[cols].head(top_n).to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Find energy consumption outliers with pandas.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to smart-meter CSV.")
    parser.add_argument("--output", type=Path, default=None, help="Optional CSV path to export all flagged rows.")
    args = parser.parse_args()

    df = pd.read_csv(args.input, parse_dates=["Timestamp"])
    flagged = flag_outliers(df)

    global_lo, global_hi = iqr_bounds(flagged["Energy_kWh"])
    print(f"Loaded {len(flagged)} rows from {args.input}")
    print(f"Global IQR thresholds: < {global_lo:.4f} kWh or > {global_hi:.4f} kWh")

    summarize_outliers(flagged, "is_global_iqr_outlier", "Global IQR Outliers (1.5x IQR)")
    summarize_outliers(flagged, "is_zscore_outlier", "Extreme Z-Score Outliers (|Z| > 3)")
    summarize_outliers(flagged, "is_contextual_outlier", "Contextual Outliers (within Household_ID + Hour IQR)")

    if args.output is not None:
        any_outlier = flagged[
            flagged["is_global_iqr_outlier"] | flagged["is_zscore_outlier"] | flagged["is_contextual_outlier"]
        ]
        any_outlier.to_csv(args.output, index=False)
        print(f"\nExported {len(any_outlier)} unique outlier rows to {args.output}")


if __name__ == "__main__":
    main()
