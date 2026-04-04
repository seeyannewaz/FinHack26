"""
Case 4: Generate Target Variable
----------------------------------
Input  : event_table.csv
Output : model_ready_events.csv

For each earnings event this script:
  1. Fetches historical daily prices for the ticker (via yfinance)
  2. Finds the closing price on the earnings date (price_at_earnings)
  3. Finds the closing price on return_window_end (price_5d_after)
  4. Computes the 5-trading-day forward return:
         forward_return_5d = (price_5d_after / price_at_earnings) - 1
  5. Creates a binary classification target:
         target = 1  if forward_return_5d > 0  (price went up)
                  0  if forward_return_5d <= 0 (price flat or down)

Data-leakage safeguard
  The target is computed using prices AFTER earnings_date only.
  Sentiment features (built by Person 2) must use only data
  up to and including earnings_date (the 7-day look-back window
  defined in event_table.csv).

Run:
    python generate_target_variable.py
"""

import os
import time
import yfinance as yf
import pandas as pd
import numpy as np

INPUT_FILE  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "event_table.csv")
OUTPUT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_ready_events.csv")

# Fetch a bit of extra buffer around each date to handle weekends / holidays
PRICE_FETCH_BUFFER_DAYS = 20   # calendar days of extra buffer each side
RATE_LIMIT_SLEEP        = 0.3  # seconds between yfinance API calls


# ── Price Fetching ─────────────────────────────────────────────────────────────

def fetch_prices_for_ticker(ticker: str, start: str, end: str) -> pd.Series:
    """
    Returns a Series of daily closing prices indexed by date (YYYY-MM-DD strings)
    for the given ticker between start and end dates (inclusive).
    """
    # yfinance end date is exclusive, so add one extra day
    end_exclusive = (pd.Timestamp(end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    raw = yf.download(ticker, start=start, end=end_exclusive, progress=False, auto_adjust=True)

    if raw.empty:
        return pd.Series(dtype=float)

    # Handle MultiIndex columns that yfinance sometimes returns
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)

    closes = raw["Close"].copy()
    closes.index = pd.to_datetime(closes.index).strftime("%Y-%m-%d")
    return closes


def get_nearest_price(prices: pd.Series, target_date: str) -> float:
    """
    Return the closing price on target_date.
    If that exact date has no price (weekend / holiday), look forward
    up to 5 trading days to find the next available price.
    """
    if target_date in prices.index:
        return float(prices[target_date])

    # Try up to 5 calendar days forward
    dt = pd.Timestamp(target_date)
    for i in range(1, 6):
        candidate = (dt + pd.Timedelta(days=i)).strftime("%Y-%m-%d")
        if candidate in prices.index:
            return float(prices[candidate])

    return np.nan


# ── Per-Event Target Computation ───────────────────────────────────────────────

def compute_targets(event_table: pd.DataFrame) -> pd.DataFrame:
    """
    For each ticker in the event table, download one block of prices,
    then compute forward returns and the binary target for every event.
    """
    records = []

    for ticker, group in event_table.groupby("ticker"):
        print(f"\n  Processing {ticker} ({len(group)} events)...")

        # Determine the full date range needed for this ticker
        min_date = group["earnings_date"].min()
        max_date = group["return_window_end"].max()

        fetch_start = (
            pd.Timestamp(min_date) - pd.Timedelta(days=PRICE_FETCH_BUFFER_DAYS)
        ).strftime("%Y-%m-%d")
        fetch_end = (
            pd.Timestamp(max_date) + pd.Timedelta(days=PRICE_FETCH_BUFFER_DAYS)
        ).strftime("%Y-%m-%d")

        prices = fetch_prices_for_ticker(ticker, fetch_start, fetch_end)
        time.sleep(RATE_LIMIT_SLEEP)

        if prices.empty:
            print(f"    [WARN] No price data returned for {ticker} — skipping events.")
            for _, row in group.iterrows():
                rec = row.to_dict()
                rec.update({
                    "price_at_earnings": np.nan,
                    "price_5d_after":    np.nan,
                    "forward_return_5d": np.nan,
                    "target":            np.nan,
                    "data_status":       "no_price_data",
                })
                records.append(rec)
            continue

        for _, row in group.iterrows():
            earnings_date    = row["earnings_date"]
            return_window_end = row["return_window_end"]

            price_at_earnings = get_nearest_price(prices, earnings_date)
            price_5d_after    = get_nearest_price(prices, return_window_end)

            if np.isnan(price_at_earnings) or np.isnan(price_5d_after):
                # Missing price — flag but still include row
                fwd_return = np.nan
                target     = np.nan
                status     = "missing_price"
            elif price_at_earnings == 0:
                fwd_return = np.nan
                target     = np.nan
                status     = "zero_base_price"
            else:
                fwd_return = (price_5d_after / price_at_earnings) - 1
                target     = int(fwd_return > 0)
                status     = "ok"

            rec = row.to_dict()
            rec.update({
                "price_at_earnings": round(price_at_earnings, 4) if not np.isnan(price_at_earnings) else np.nan,
                "price_5d_after":    round(price_5d_after,    4) if not np.isnan(price_5d_after)    else np.nan,
                "forward_return_5d": round(fwd_return,        6) if not np.isnan(fwd_return)        else np.nan,
                "target":            target,
                "data_status":       status,
            })
            records.append(rec)

            arrow = "▲" if target == 1 else ("▼" if target == 0 else "?")
            print(f"    {row['event_id']:25s}  "
                  f"earn={price_at_earnings:>8.2f}  "
                  f"5d={price_5d_after:>8.2f}  "
                  f"ret={fwd_return:>+.2%}  {arrow}")

    return pd.DataFrame(records)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  Case 4 — Generate Target Variable")
    print("=" * 60)

    print(f"\n[Step 1] Reading {INPUT_FILE}...")
    event_table = pd.read_csv(INPUT_FILE)
    print(f"  Loaded {len(event_table)} events across {event_table['ticker'].nunique()} tickers.")

    print("\n[Step 2] Fetching prices and computing 5-day forward returns...")
    result = compute_targets(event_table)

    # Final column order
    ordered_cols = [
        "event_id", "ticker", "company_name",
        "earnings_date", "earnings_time",
        "sentiment_window_start",
        "return_window_start", "return_window_end",
        "price_at_earnings", "price_5d_after",
        "forward_return_5d", "target", "data_status",
    ]
    result = result[ordered_cols]

    result.to_csv(OUTPUT_FILE, index=False)
    print(f"\n  Saved → {OUTPUT_FILE}")

    # ── Summary Stats ───────────────────────────────────────────────────────────
    ok = result[result["data_status"] == "ok"]
    print("\n── Summary ───────────────────────────────────────────────")
    print(f"  Total events      : {len(result)}")
    print(f"  Usable events     : {len(ok)}")
    print(f"  Missing / errors  : {len(result) - len(ok)}")

    if len(ok) > 0:
        pos = (ok["target"] == 1).sum()
        neg = (ok["target"] == 0).sum()
        print(f"  Target=1 (up)     : {pos}  ({pos/len(ok):.1%})")
        print(f"  Target=0 (down)   : {neg}  ({neg/len(ok):.1%})")
        print(f"  Mean fwd return   : {ok['forward_return_5d'].mean():+.2%}")
        print(f"  Median fwd return : {ok['forward_return_5d'].median():+.2%}")

        print("\n── Per-ticker breakdown ──────────────────────────────────")
        breakdown = (
            ok.groupby("ticker")
            .agg(
                events      = ("target", "count"),
                pct_up      = ("target", "mean"),
                mean_return = ("forward_return_5d", "mean"),
            )
            .rename(columns={"pct_up": "pct_positive"})
        )
        breakdown["mean_return"]    = breakdown["mean_return"].map("{:+.2%}".format)
        breakdown["pct_positive"]   = breakdown["pct_positive"].map("{:.1%}".format)
        print(breakdown.to_string())

    print("\nDone.\n")


if __name__ == "__main__":
    main()
