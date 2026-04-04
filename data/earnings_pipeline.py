"""
Case 4: Earnings Date Pipeline
-------------------------------
Fetches earnings dates for AI-related tickers using yfinance,
cleans and normalizes the data, and exports a CSV ready for
use by the modeling and NLP pipeline teammates.

Output: data/earnings_dates.csv
"""

import yfinance as yf
import pandas as pd
import requests
import os
from datetime import datetime, timedelta

# ── Configuration ─────────────────────────────────────────────────────────────

# Core AI-related tickers for Case 4
TICKERS = [
    "NVDA",  # NVIDIA
    "MSFT",  # Microsoft
    "GOOGL", # Alphabet
    "META",  # Meta
    "AMZN",  # Amazon
    "AMD",   # AMD
    "INTC",  # Intel
    "ORCL",  # Oracle
    "CRM",   # Salesforce
    "TSLA",  # Tesla
    "PLTR",  # Palantir
    "SNOW",  # Snowflake
    "AI",    # C3.ai
    "PATH",  # UiPath
    "BBAI",  # BigBear.ai
]

# Only keep earnings within this date range (avoids sparse data)
START_DATE = "2021-01-01"
END_DATE   = "2025-01-01"

OUTPUT_DIR  = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "earnings_dates.csv")


# ── Step 1: Fetch earnings dates via yfinance ──────────────────────────────────

def fetch_earnings_yfinance(tickers: list[str]) -> pd.DataFrame:
    """Pull earnings dates from Yahoo Finance for all tickers."""
    records = []

    for ticker in tickers:
        print(f"  Fetching {ticker}...")
        try:
            stock = yf.Ticker(ticker)
            df = stock.earnings_dates

            if df is None or df.empty:
                print(f"    [WARN] No earnings data for {ticker}")
                continue

            df = df.reset_index()
            df["ticker"] = ticker

            # Rename to a consistent column name
            df.rename(columns={"Earnings Date": "earnings_date"}, inplace=True)

            records.append(df[["ticker", "earnings_date"]])

        except Exception as e:
            print(f"    [ERROR] {ticker}: {e}")

    if not records:
        raise RuntimeError("No earnings data fetched. Check your internet connection.")

    return pd.concat(records, ignore_index=True)


# ── Step 2: Clean and normalize ────────────────────────────────────────────────

def clean_earnings(df: pd.DataFrame) -> pd.DataFrame:
    """
    - Strip timezone info so dates join cleanly with price data
    - Normalize to midnight (date only)
    - Filter to the configured date window
    - Drop duplicates (yfinance sometimes returns future estimated dates)
    - Sort by ticker + date
    """
    df["earnings_date"] = (
        pd.to_datetime(df["earnings_date"])
        .dt.tz_localize(None)   # remove timezone
        .dt.normalize()          # strip time component → midnight
    )

    start = pd.Timestamp(START_DATE)
    end   = pd.Timestamp(END_DATE)
    df = df[(df["earnings_date"] >= start) & (df["earnings_date"] <= end)].copy()

    # Drop rows with null dates
    df.dropna(subset=["earnings_date"], inplace=True)

    # Remove duplicates (same ticker + same date)
    df.drop_duplicates(subset=["ticker", "earnings_date"], inplace=True)

    df.sort_values(["ticker", "earnings_date"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# ── Step 3: Add derived columns useful for the team ───────────────────────────

def add_event_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds columns the modeling and NLP teammates will need:
      - sentiment_window_start : earnings_date - 7 calendar days
      - return_window_end      : earnings_date + 7 calendar days (approx 5 trading days)
      - year / quarter         : for time-aware train/test splitting
    """
    df["sentiment_window_start"] = df["earnings_date"] - pd.Timedelta(days=7)
    df["return_window_end"]      = df["earnings_date"] + pd.Timedelta(days=7)

    df["year"]    = df["earnings_date"].dt.year
    df["quarter"] = df["earnings_date"].dt.quarter.map(
        {1: "Q1", 2: "Q2", 3: "Q3", 4: "Q4"}
    )

    return df


# ── Step 4: SEC EDGAR fallback (optional, more accurate) ──────────────────────

# Map ticker → SEC CIK number for key companies.
# Find more at: https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany
SEC_CIK_MAP = {
    "NVDA":  "0001045810",
    "MSFT":  "0000789019",
    "GOOGL": "0001652044",
    "META":  "0001326801",
    "AMZN":  "0001018724",
}

def fetch_earnings_sec(cik: str, ticker: str) -> pd.DataFrame:
    """
    Fetch 8-K filing dates from SEC EDGAR as a fallback/cross-check.
    Returns a DataFrame with earnings_date and ticker columns.
    NOTE: Requires a valid User-Agent email per SEC policy.
    """
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    headers = {"User-Agent": "hackathon-team@utdallas.edu"}

    try:
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()

        filings = pd.DataFrame(data["filings"]["recent"])
        earnings = filings[filings["form"] == "8-K"][["filingDate"]].copy()
        earnings.rename(columns={"filingDate": "earnings_date"}, inplace=True)
        earnings["ticker"] = ticker
        earnings["earnings_date"] = pd.to_datetime(earnings["earnings_date"])

        return earnings

    except Exception as e:
        print(f"    [SEC WARN] {ticker} ({cik}): {e}")
        return pd.DataFrame()


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("=" * 55)
    print("  Case 4 — Earnings Date Pipeline")
    print("=" * 55)

    # Step 1: Fetch
    print("\n[1/4] Fetching earnings dates from Yahoo Finance...")
    raw_df = fetch_earnings_yfinance(TICKERS)
    print(f"      Raw rows fetched: {len(raw_df)}")

    # Step 2: Clean
    print(f"\n[2/4] Cleaning and filtering ({START_DATE} → {END_DATE})...")
    clean_df = clean_earnings(raw_df)
    print(f"      Rows after cleaning: {len(clean_df)}")

    # Step 3: Add event columns
    print("\n[3/4] Adding derived event columns...")
    final_df = add_event_columns(clean_df)

    # Step 4: Save
    print(f"\n[4/4] Saving to {OUTPUT_FILE}...")
    final_df.to_csv(OUTPUT_FILE, index=False)

    # Summary
    print("\n── Summary ──────────────────────────────────────────")
    print(final_df.groupby("ticker").size().rename("earnings_events").to_string())
    print(f"\nTotal events : {len(final_df)}")
    print(f"Date range   : {final_df['earnings_date'].min().date()} → {final_df['earnings_date'].max().date()}")
    print(f"Output file  : {OUTPUT_FILE}")
    print("─────────────────────────────────────────────────────\n")

    print(final_df.head(10).to_string(index=False))
    print("\nDone.")


if __name__ == "__main__":
    main()
