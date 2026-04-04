"""
Case 4: Earnings Date Pipeline
-------------------------------
Step 1 — Lock the stock universe  →  stock_universe.csv
Step 2 — Get earnings dates       →  earnings_events.csv

Run:
    python earnings_pipeline.py
"""

import os
import yfinance as yf
import pandas as pd

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Step 1: Lock the Stock Universe ───────────────────────────────────────────

UNIVERSE = [
    {"ticker": "NVDA",  "company_name": "NVIDIA Corporation",      "group_tag": "chipmaker"},
    {"ticker": "AMD",   "company_name": "Advanced Micro Devices",   "group_tag": "chipmaker"},
    {"ticker": "MSFT",  "company_name": "Microsoft Corporation",    "group_tag": "cloud"},
    {"ticker": "AMZN",  "company_name": "Amazon.com Inc",           "group_tag": "cloud"},
    {"ticker": "GOOGL", "company_name": "Alphabet Inc",             "group_tag": "platform"},
    {"ticker": "META",  "company_name": "Meta Platforms Inc",       "group_tag": "platform"},
    {"ticker": "CRM",   "company_name": "Salesforce Inc",           "group_tag": "enterprise_ai"},
    {"ticker": "PLTR",  "company_name": "Palantir Technologies",    "group_tag": "enterprise_ai"},
]

# How many past quarters to target per company
TARGET_QUARTERS = 8


def build_stock_universe() -> pd.DataFrame:
    """Save and return the locked stock universe."""
    df = pd.DataFrame(UNIVERSE)
    path = os.path.join(OUTPUT_DIR, "stock_universe.csv")
    df.to_csv(path, index=False)
    print(f"  Saved → {path}")
    print(df.to_string(index=False))
    return df


# ── Step 2: Get Earnings Announcement Dates ───────────────────────────────────

def fetch_earnings_for_ticker(ticker: str, company_name: str) -> list[dict]:
    """
    Pull earnings dates from yfinance for one ticker.
    Returns a list of dicts (one per earnings event).
    Targets the last TARGET_QUARTERS quarters.
    """
    stock = yf.Ticker(ticker)
    raw = stock.earnings_dates  # MultiIndex DataFrame from yfinance

    if raw is None or raw.empty:
        print(f"    [WARN] No data returned for {ticker}")
        return []

    df = raw.reset_index().copy()
    df.rename(columns={"Earnings Date": "earnings_date"}, inplace=True)

    # Strip timezone, normalize to date only
    df["earnings_date"] = (
        pd.to_datetime(df["earnings_date"])
        .dt.tz_localize(None)
        .dt.normalize()
    )

    # Drop future estimated dates (yfinance includes forward estimates)
    today = pd.Timestamp.today().normalize()
    df = df[df["earnings_date"] <= today].copy()

    # Sort descending and take the last N quarters
    df.sort_values("earnings_date", ascending=False, inplace=True)
    df = df.head(TARGET_QUARTERS).copy()

    records = []
    for _, row in df.iterrows():
        date = row["earnings_date"]
        date_str = date.strftime("%Y%m%d")

        # yfinance sometimes exposes an "EPS Estimate" col but not time-of-day.
        # We store it as None if unavailable — do not fabricate.
        earnings_time = None

        records.append({
            "event_id":      f"{ticker}_{date_str}",
            "ticker":        ticker,
            "company_name":  company_name,
            "earnings_date": date.strftime("%Y-%m-%d"),
            "earnings_time": earnings_time,   # BMO / AMC / None
        })

    return records


def build_earnings_events(universe: pd.DataFrame) -> pd.DataFrame:
    """Fetch earnings for every ticker in the universe and save to CSV."""
    all_records = []

    for _, row in universe.iterrows():
        ticker       = row["ticker"]
        company_name = row["company_name"]
        print(f"  Fetching {ticker} ({company_name})...")

        try:
            records = fetch_earnings_for_ticker(ticker, company_name)
            print(f"    → {len(records)} events found")
            all_records.extend(records)
        except Exception as e:
            print(f"    [ERROR] {ticker}: {e}")

    df = pd.DataFrame(all_records, columns=[
        "event_id", "ticker", "company_name", "earnings_date", "earnings_time"
    ])

    df.sort_values(["ticker", "earnings_date"], ascending=[True, False], inplace=True)
    df.reset_index(drop=True, inplace=True)

    path = os.path.join(OUTPUT_DIR, "earnings_events.csv")
    df.to_csv(path, index=False)
    print(f"\n  Saved → {path}")
    return df


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  Case 4 — Earnings Pipeline")
    print("=" * 55)

    print("\n[Step 1] Locking stock universe...")
    universe = build_stock_universe()

    print(f"\n[Step 2] Fetching last {TARGET_QUARTERS} quarters of earnings dates...")
    events = build_earnings_events(universe)

    print("\n── Preview: earnings_events.csv ─────────────────────")
    print(events.to_string(index=False))
    print(f"\nTotal events : {len(events)}")
    print(f"Tickers      : {events['ticker'].nunique()}")
    print("Done.\n")


if __name__ == "__main__":
    main()
