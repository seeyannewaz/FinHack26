"""
Case 4: Validate Event Rows
---------------------------
Inputs:
    - model_ready_events.csv
    - baseline_features.csv
Output:
    - dropped_events.csv
    - validation_summary.csv

Validates that each event has:
    - target data_status == ok
    - baseline_status == ok
    - no missing values in required numeric columns
"""

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TARGETS_FILE = os.path.join(BASE_DIR, "model_ready_events.csv")
BASELINE_FILE = os.path.join(BASE_DIR, "baseline_features.csv")
DROPPED_FILE = os.path.join(BASE_DIR, "dropped_events.csv")
SUMMARY_FILE = os.path.join(BASE_DIR, "validation_summary.csv")

REQUIRED_TARGET_COLS = ["forward_return_5d", "target"]
REQUIRED_BASELINE_COLS = [
    "ret_pre_5d",
    "ret_pre_20d",
    "vol_pre_20d",
    "volume_ratio_pre_5d",
    "market_ret_pre_5d",
    "sector_ret_pre_5d",
]


def main():
    targets = pd.read_csv(TARGETS_FILE)
    baseline = pd.read_csv(BASELINE_FILE)
    df = targets.merge(baseline, on=["event_id", "ticker", "earnings_date"], how="left", validate="one_to_one")

    dropped_rows = []
    kept = 0

    for _, row in df.iterrows():
        reasons = []

        if row.get("data_status") != "ok":
            reasons.append(f"target_status:{row.get('data_status')}")
        if row.get("baseline_status") != "ok":
            reasons.append(f"baseline_status:{row.get('baseline_status')}")

        for col in REQUIRED_TARGET_COLS + REQUIRED_BASELINE_COLS:
            if pd.isna(row.get(col)):
                reasons.append(f"missing:{col}")

        if reasons:
            dropped_rows.append({
                "event_id": row["event_id"],
                "ticker": row["ticker"],
                "earnings_date": row["earnings_date"],
                "reason_dropped": " | ".join(sorted(set(reasons))),
            })
        else:
            kept += 1

    dropped = pd.DataFrame(dropped_rows)
    if dropped.empty:
        dropped = pd.DataFrame(columns=["event_id", "ticker", "earnings_date", "reason_dropped"])
    dropped.to_csv(DROPPED_FILE, index=False)

    summary = pd.DataFrame([
        {"metric": "total_events", "value": len(df)},
        {"metric": "kept_events", "value": kept},
        {"metric": "dropped_events", "value": len(dropped)},
    ])
    summary.to_csv(SUMMARY_FILE, index=False)

    print("=" * 60)
    print("  Case 4 — Validate Event Rows")
    print("=" * 60)
    print(f"\nSaved → {DROPPED_FILE}")
    print(f"Saved → {SUMMARY_FILE}")
    print("\nValidation summary:")
    print(summary.to_string(index=False))
    if len(dropped) > 0:
        print("\nDropped preview:")
        print(dropped.head().to_string(index=False))
    else:
        print("\nNo events were dropped.")
    print("\nDone.\n")


if __name__ == "__main__":
    main()
