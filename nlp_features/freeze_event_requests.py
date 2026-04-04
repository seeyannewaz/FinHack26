"""
Person 2 — Step 1
Freeze the event request file into a clean working copy.

Project layout expected:
  FinHack26/
    data/
      event_text_requests.csv
      event_model_table.csv
    nlp_features/
      freeze_event_requests.py

Input preference (from ../data):
  1) event_text_requests.csv
  2) event_model_table.csv   (fallback)

Output (to current nlp_features folder):
  - person2_event_requests_frozen.csv
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = NLP_FEATURES_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"

EVENT_REQUESTS_FILE = DATA_DIR / "event_text_requests.csv"
EVENT_MODEL_TABLE_FILE = DATA_DIR / "event_model_table.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"

REQUIRED_COLUMNS = [
    "event_id",
    "ticker",
    "company_name",
    "earnings_date",
    "sentiment_window_start",
    "sentiment_window_end",
]


def load_source() -> pd.DataFrame:
    if EVENT_REQUESTS_FILE.exists():
        return pd.read_csv(EVENT_REQUESTS_FILE)
    if EVENT_MODEL_TABLE_FILE.exists():
        return pd.read_csv(EVENT_MODEL_TABLE_FILE)
    raise FileNotFoundError(
        "Missing both ../data/event_text_requests.csv and ../data/event_model_table.csv."
    )


def build_frozen_requests(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Input is missing required columns: {missing}")

    frozen = df[REQUIRED_COLUMNS].copy()
    for col in ["earnings_date", "sentiment_window_start", "sentiment_window_end"]:
        frozen[col] = pd.to_datetime(frozen[col]).dt.strftime("%Y-%m-%d")

    frozen = frozen.drop_duplicates(subset=["event_id"]).copy()
    frozen = frozen.sort_values(["ticker", "earnings_date"], ascending=[True, False]).reset_index(drop=True)
    return frozen


def main() -> None:
    print("=" * 60)
    print(" Person 2 — Step 1: Freeze Event Requests")
    print("=" * 60)
    print(f"Reading from data dir: {DATA_DIR}")

    frozen = build_frozen_requests(load_source())
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    frozen.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE}")
    print(f"Rows   : {len(frozen)}")
    print(f"Tickers: {frozen['ticker'].nunique()}")
    print(f"Cols   : {list(frozen.columns)}")
    print("\nPreview:")
    print(frozen.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
