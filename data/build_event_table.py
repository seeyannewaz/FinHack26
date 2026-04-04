# build_event_table.py

"""
Case 4: Build Event Table
--------------------------
Input  : earnings_events.csv
Output : event_table.csv

Adds leakage-safe time-window columns:

  sentiment_window_start  — 6 calendar days before earnings_date
  sentiment_window_end    — earnings_date
                            Together these form a TRUE 7-day inclusive window.

  return_window_start     — next business day after earnings_date (approximation)
  return_window_end       — fifth business day after earnings_date (approximation)

Note:
The final target should still be computed from ACTUAL trading days in prices_daily.csv,
not only from these business-day approximations.
"""

import os
import pandas as pd
from pandas.tseries.offsets import BDay

INPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "earnings_events.csv")
OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "event_table.csv")

SENTIMENT_LOOKBACK_DAYS = 6   # for a TRUE 7-day inclusive window ending on earnings_date
FORWARD_RETURN_DAYS = 5       # fifth business day after earnings_date


def add_time_windows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["earnings_date"] = pd.to_datetime(df["earnings_date"])

    # TRUE 7-day inclusive sentiment window:
    # earnings_date-6, ..., earnings_date
    df["sentiment_window_start"] = df["earnings_date"] - pd.Timedelta(days=SENTIMENT_LOOKBACK_DAYS)
    df["sentiment_window_end"] = df["earnings_date"]

    # Approximate business-day return window
    df["return_window_start"] = df["earnings_date"] + BDay(1)
    df["return_window_end"] = df["earnings_date"] + BDay(FORWARD_RETURN_DAYS)

    # Convert back to clean strings
    for col in [
        "earnings_date",
        "sentiment_window_start",
        "sentiment_window_end",
        "return_window_start",
        "return_window_end",
    ]:
        df[col] = df[col].dt.strftime("%Y-%m-%d")

    return df


def main():
    print("=" * 55)
    print("  Case 4 — Build Event Table")
    print("=" * 55)

    print(f"\n[Step 1] Reading {INPUT_FILE}...")
    events = pd.read_csv(INPUT_FILE)
    print(f"  Loaded {len(events)} events across {events['ticker'].nunique()} tickers.")

    print("\n[Step 2] Adding time-window columns...")
    event_table = add_time_windows(events)

    ordered_cols = [
        "event_id",
        "ticker",
        "company_name",
        "earnings_date",
        "earnings_time",
        "sentiment_window_start",
        "sentiment_window_end",
        "return_window_start",
        "return_window_end",
    ]
    event_table = event_table[ordered_cols]

    event_table.to_csv(OUTPUT_FILE, index=False)
    print(f"  Saved → {OUTPUT_FILE}")

    print("\n── Preview: event_table.csv ──────────────────────────")
    print(event_table.to_string(index=False))
    print(f"\nTotal events : {len(event_table)}")
    print("Done.\n")


if __name__ == "__main__":
    main()