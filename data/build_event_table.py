"""
Case 4: Build Event Table
--------------------------
Input  : earnings_events.csv
Output : event_table.csv

Adds three time-window columns needed for leakage-safe feature engineering:

  sentiment_window_start  — 7 calendar days before earnings date
                            (the look-back window for news/sentiment)
  return_window_start     — first trading day AFTER earnings date
                            (where the 5-day return begins)
  return_window_end       — 5 trading days after earnings date
                            (where the 5-day return ends)

Run:
    python build_event_table.py
"""

import os
import pandas as pd
from pandas.tseries.offsets import BDay   # business-day offset

INPUT_FILE  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "earnings_events.csv")
OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "event_table.csv")

# ── Constants ──────────────────────────────────────────────────────────────────

SENTIMENT_LOOKBACK_DAYS = 7   # calendar days before earnings
FORWARD_RETURN_DAYS     = 5   # trading days after earnings


# ── Helpers ────────────────────────────────────────────────────────────────────

def add_time_windows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Given a DataFrame with an 'earnings_date' column (YYYY-MM-DD strings),
    compute and append the three time-window columns.
    """
    df = df.copy()
    df["earnings_date"] = pd.to_datetime(df["earnings_date"])

    # 7-calendar-day look-back window for sentiment features
    df["sentiment_window_start"] = df["earnings_date"] - pd.Timedelta(days=SENTIMENT_LOOKBACK_DAYS)

    # Return window: day AFTER earnings → 5 trading days out
    # BDay(1) steps to the next business day.
    df["return_window_start"] = df["earnings_date"] + BDay(1)
    df["return_window_end"]   = df["earnings_date"] + BDay(FORWARD_RETURN_DAYS)

    # Convert back to clean date strings (no time component)
    for col in ["sentiment_window_start", "return_window_start",
                "return_window_end", "earnings_date"]:
        df[col] = df[col].dt.strftime("%Y-%m-%d")

    return df


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  Case 4 — Build Event Table")
    print("=" * 55)

    print(f"\n[Step 1] Reading {INPUT_FILE}...")
    events = pd.read_csv(INPUT_FILE)
    print(f"  Loaded {len(events)} events across {events['ticker'].nunique()} tickers.")

    print("\n[Step 2] Adding time-window columns...")
    event_table = add_time_windows(events)

    # Re-order columns for readability
    ordered_cols = [
        "event_id", "ticker", "company_name",
        "earnings_date", "earnings_time",
        "sentiment_window_start",
        "return_window_start", "return_window_end",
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
