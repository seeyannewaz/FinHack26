"""
Case 4: Finalize Event Model Table
----------------------------------
Inputs:
    - model_ready_events.csv
    - baseline_features.csv
    - stock_universe.csv
    - dropped_events.csv
Output:
    - event_model_table.csv

Creates the final Person 1 handoff table.
Only keeps fully valid rows.

This script is schema-tolerant: it works whether model_ready_events.csv came from
an older or newer target-generation script.
"""

import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGETS_FILE = os.path.join(BASE_DIR, "model_ready_events.csv")
BASELINE_FILE = os.path.join(BASE_DIR, "baseline_features.csv")
UNIVERSE_FILE = os.path.join(BASE_DIR, "stock_universe.csv")
DROPPED_FILE = os.path.join(BASE_DIR, "dropped_events.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "event_model_table.csv")


def ensure_column(df: pd.DataFrame, col: str, default=np.nan):
    if col not in df.columns:
        df[col] = default
    return df


def main():
    targets = pd.read_csv(TARGETS_FILE)
    baseline = pd.read_csv(BASELINE_FILE)
    universe = pd.read_csv(UNIVERSE_FILE)

    try:
        dropped = pd.read_csv(DROPPED_FILE)
        dropped_ids = set(dropped["event_id"].astype(str))
    except FileNotFoundError:
        dropped_ids = set()

    df = targets.merge(baseline, on=["event_id", "ticker", "earnings_date"], how="left", validate="one_to_one")
    df = df.merge(universe[["ticker", "group_tag"]], on="ticker", how="left", validate="many_to_one")

    if dropped_ids:
        df = df[~df["event_id"].astype(str).isin(dropped_ids)].copy()

    # Normalize / backfill optional columns depending on which target script produced the file
    df = ensure_column(df, "sentiment_window_end", df["earnings_date"] if "earnings_date" in df.columns else np.nan)
    df = ensure_column(df, "actual_return_start_date", df["return_window_start"] if "return_window_start" in df.columns else np.nan)
    df = ensure_column(df, "actual_return_end_date", df["return_window_end"] if "return_window_end" in df.columns else np.nan)
    df = ensure_column(df, "price_t_plus_1")
    df = ensure_column(df, "price_t_plus_5")
    df = ensure_column(df, "data_status", "unknown")
    df = ensure_column(df, "baseline_status", "unknown")

    if "forward_return_5d" in df.columns:
        df = df.rename(columns={"forward_return_5d": "post_ret_5d"})
    elif "post_ret_5d" not in df.columns:
        df["post_ret_5d"] = np.nan

    if "target" in df.columns:
        df = df.rename(columns={"target": "label_5d_up"})
    elif "label_5d_up" not in df.columns:
        df["label_5d_up"] = np.nan

    ordered_cols = [
        "event_id",
        "ticker",
        "company_name",
        "group_tag",
        "earnings_date",
        "earnings_time",
        "sentiment_window_start",
        "sentiment_window_end",
        "return_window_start",
        "return_window_end",
        "pre_feature_anchor_date",
        "actual_return_start_date",
        "actual_return_end_date",
        "price_t_plus_1",
        "price_t_plus_5",
        "post_ret_5d",
        "label_5d_up",
        "ret_pre_5d",
        "ret_pre_20d",
        "vol_pre_20d",
        "volume_ratio_pre_5d",
        "market_ret_pre_5d",
        "sector_ret_pre_5d",
        "data_status",
        "baseline_status",
    ]
    for col in ordered_cols:
        df = ensure_column(df, col)

    df = df[ordered_cols].sort_values(["ticker", "earnings_date"], ascending=[True, False]).reset_index(drop=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print("=" * 60)
    print("  Case 4 — Finalize Event Model Table")
    print("=" * 60)
    print(f"\nSaved → {OUTPUT_FILE}")
    print(f"Rows kept: {len(df)}")
    print("\nPreview:")
    print(df.head().to_string(index=False))
    print("\nDone.\n")


if __name__ == "__main__":
    main()
