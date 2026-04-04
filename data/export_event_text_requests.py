"""
Case 4: Export Event Text Requests
----------------------------------
Input:
    - event_model_table.csv
Output:
    - event_text_requests.csv

Creates the clean handoff file for Person 2 so text collection stays within the
allowed sentiment window for each earnings event.
"""

import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.join(BASE_DIR, "event_model_table.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "event_text_requests.csv")


def main():
    df = pd.read_csv(INPUT_FILE)
    out = df[[
        "event_id",
        "ticker",
        "company_name",
        "earnings_date",
        "sentiment_window_start",
        "sentiment_window_end",
    ]].copy()
    out = out.sort_values(["ticker", "earnings_date"], ascending=[True, False]).reset_index(drop=True)
    out.to_csv(OUTPUT_FILE, index=False)

    print("=" * 60)
    print("  Case 4 — Export Event Text Requests")
    print("=" * 60)
    print(f"\nSaved → {OUTPUT_FILE}")
    print(f"Rows: {len(out)}")
    print("\nPreview:")
    print(out.head().to_string(index=False))
    print("\nDone.\n")


if __name__ == "__main__":
    main()
