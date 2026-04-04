# generate_target_variable.py

"""
Case 4: Generate Target Variable
----------------------------------
Inputs :
    - event_table.csv
    - prices_daily.csv

Output :
    - model_ready_events.csv

This script computes the forward 5-trading-day return correctly as:

    forward_return_5d = (AdjClose[t+5] / AdjClose[t+1]) - 1

Where:
    t   = earnings_date
    t+1 = first actual trading day AFTER earnings_date
    t+5 = fifth actual trading day AFTER earnings_date

Important:
- Uses prices from your cleaned local prices_daily.csv
- Uses adj_close
- Avoids earnings-date timing ambiguity by starting at t+1
"""

import os
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

EVENT_TABLE_FILE = os.path.join(BASE_DIR, "event_table.csv")
PRICES_FILE = os.path.join(BASE_DIR, "prices_daily.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "model_ready_events.csv")


def load_inputs():
    event_table = pd.read_csv(EVENT_TABLE_FILE)
    prices = pd.read_csv(PRICES_FILE)

    event_table["earnings_date"] = pd.to_datetime(event_table["earnings_date"])
    event_table["sentiment_window_start"] = pd.to_datetime(event_table["sentiment_window_start"])
    event_table["sentiment_window_end"] = pd.to_datetime(event_table["sentiment_window_end"])
    event_table["return_window_start"] = pd.to_datetime(event_table["return_window_start"])
    event_table["return_window_end"] = pd.to_datetime(event_table["return_window_end"])

    prices["date"] = pd.to_datetime(prices["date"])
    prices = prices.sort_values(["ticker", "date"]).reset_index(drop=True)

    return event_table, prices


def compute_event_target(prices_ticker: pd.DataFrame, earnings_date: pd.Timestamp) -> dict:
    """
    Compute target from t+1 to t+5 actual trading days.
    """
    future_prices = prices_ticker.loc[prices_ticker["date"] > earnings_date].copy()
    future_prices = future_prices.sort_values("date").reset_index(drop=True)

    if len(future_prices) < 5:
        return {
            "actual_return_start_date": pd.NaT,
            "actual_return_end_date": pd.NaT,
            "price_t_plus_1": np.nan,
            "price_t_plus_5": np.nan,
            "forward_return_5d": np.nan,
            "target": np.nan,
            "data_status": "insufficient_future_trading_days",
        }

    row_t1 = future_prices.iloc[0]
    row_t5 = future_prices.iloc[4]

    price_t_plus_1 = row_t1["adj_close"]
    price_t_plus_5 = row_t5["adj_close"]

    if pd.isna(price_t_plus_1) or pd.isna(price_t_plus_5):
        return {
            "actual_return_start_date": pd.NaT,
            "actual_return_end_date": pd.NaT,
            "price_t_plus_1": np.nan,
            "price_t_plus_5": np.nan,
            "forward_return_5d": np.nan,
            "target": np.nan,
            "data_status": "missing_adj_close",
        }

    if price_t_plus_1 == 0:
        return {
            "actual_return_start_date": row_t1["date"],
            "actual_return_end_date": row_t5["date"],
            "price_t_plus_1": np.nan,
            "price_t_plus_5": np.nan,
            "forward_return_5d": np.nan,
            "target": np.nan,
            "data_status": "zero_base_price",
        }

    forward_return_5d = (price_t_plus_5 / price_t_plus_1) - 1
    target = int(forward_return_5d > 0)

    return {
        "actual_return_start_date": row_t1["date"],
        "actual_return_end_date": row_t5["date"],
        "price_t_plus_1": round(float(price_t_plus_1), 6),
        "price_t_plus_5": round(float(price_t_plus_5), 6),
        "forward_return_5d": round(float(forward_return_5d), 6),
        "target": target,
        "data_status": "ok",
    }


def compute_targets(event_table: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    records = []

    tickers_in_events = set(event_table["ticker"].unique())
    prices = prices[prices["ticker"].isin(tickers_in_events)].copy()

    for _, row in event_table.iterrows():
        ticker = row["ticker"]
        earnings_date = row["earnings_date"]

        prices_ticker = prices[prices["ticker"] == ticker].copy()

        if prices_ticker.empty:
            rec = row.to_dict()
            rec.update({
                "actual_return_start_date": pd.NaT,
                "actual_return_end_date": pd.NaT,
                "price_t_plus_1": np.nan,
                "price_t_plus_5": np.nan,
                "forward_return_5d": np.nan,
                "target": np.nan,
                "data_status": "no_price_data_for_ticker",
            })
            records.append(rec)
            continue

        result = compute_event_target(prices_ticker, earnings_date)

        rec = row.to_dict()
        rec.update(result)
        records.append(rec)

    df = pd.DataFrame(records)

    # Format date columns nicely
    for col in [
        "earnings_date",
        "sentiment_window_start",
        "sentiment_window_end",
        "return_window_start",
        "return_window_end",
        "actual_return_start_date",
        "actual_return_end_date",
    ]:
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")

    return df


def main():
    print("=" * 60)
    print("  Case 4 — Generate Target Variable")
    print("=" * 60)

    print(f"\n[Step 1] Reading {EVENT_TABLE_FILE} and {PRICES_FILE}...")
    event_table, prices = load_inputs()
    print(f"  Loaded {len(event_table)} events across {event_table['ticker'].nunique()} tickers.")
    print(f"  Loaded {len(prices)} daily price rows across {prices['ticker'].nunique()} tickers.")

    print("\n[Step 2] Computing forward 5-trading-day returns from t+1 to t+5...")
    result = compute_targets(event_table, prices)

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
        "actual_return_start_date",
        "actual_return_end_date",
        "price_t_plus_1",
        "price_t_plus_5",
        "forward_return_5d",
        "target",
        "data_status",
    ]
    result = result[ordered_cols]

    result.to_csv(OUTPUT_FILE, index=False)
    print(f"\n  Saved → {OUTPUT_FILE}")

    ok = result[result["data_status"] == "ok"].copy()

    print("\n── Summary ───────────────────────────────────────────────")
    print(f"  Total events      : {len(result)}")
    print(f"  Usable events     : {len(ok)}")
    print(f"  Missing / errors  : {len(result) - len(ok)}")

    if len(ok) > 0:
        pos = int((ok["target"] == 1).sum())
        neg = int((ok["target"] == 0).sum())
        print(f"  Target=1 (up)     : {pos}  ({pos / len(ok):.1%})")
        print(f"  Target=0 (down)   : {neg}  ({neg / len(ok):.1%})")
        print(f"  Mean fwd return   : {ok['forward_return_5d'].mean():+.2%}")
        print(f"  Median fwd return : {ok['forward_return_5d'].median():+.2%}")

        print("\n── Per-ticker breakdown ──────────────────────────────────")
        breakdown = (
            ok.groupby("ticker")
            .agg(
                events=("target", "count"),
                pct_positive=("target", "mean"),
                mean_return=("forward_return_5d", "mean"),
            )
        )
        breakdown["pct_positive"] = breakdown["pct_positive"].map("{:.1%}".format)
        breakdown["mean_return"] = breakdown["mean_return"].map("{:+.2%}".format)
        print(breakdown.to_string())

    print("\nDone.\n")


if __name__ == "__main__":
    main()