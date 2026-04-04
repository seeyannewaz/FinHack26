"""
Case 4: Build Baseline Numeric Features
---------------------------------------
Inputs:
    - model_ready_events.csv
    - prices_daily.csv
Output:
    - baseline_features.csv

Builds leakage-safe numeric baseline features for each earnings event.

Important leakage safeguard:
Because earnings_time is unavailable, all baseline features are anchored on the
LAST trading day STRICTLY BEFORE earnings_date. This conservative choice avoids
accidentally using post-announcement market data for before-market-open reports.
"""

import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EVENTS_FILE = os.path.join(BASE_DIR, "model_ready_events.csv")
PRICES_FILE = os.path.join(BASE_DIR, "prices_daily.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "baseline_features.csv")

MARKET_TICKER = "SPY"
SECTOR_TICKER = "QQQ"   # reasonable tech/AI proxy for this stock universe


def load_inputs():
    events = pd.read_csv(EVENTS_FILE)
    prices = pd.read_csv(PRICES_FILE)

    events["earnings_date"] = pd.to_datetime(events["earnings_date"])
    prices["date"] = pd.to_datetime(prices["date"])
    prices = prices.sort_values(["ticker", "date"]).reset_index(drop=True)
    return events, prices


def last_trading_row_before(prices_ticker: pd.DataFrame, anchor_date: pd.Timestamp):
    hist = prices_ticker.loc[prices_ticker["date"] < anchor_date].sort_values("date")
    if hist.empty:
        return None, hist
    return hist.iloc[-1], hist


def compute_returns_window(hist: pd.DataFrame, lookback_days: int):
    """Return percentage from last row vs N trading days before."""
    if len(hist) < lookback_days + 1:
        return np.nan
    end_price = hist.iloc[-1]["adj_close"]
    start_price = hist.iloc[-(lookback_days + 1)]["adj_close"]
    if pd.isna(end_price) or pd.isna(start_price) or start_price == 0:
        return np.nan
    return (end_price / start_price) - 1


def compute_vol_pre_20d(hist: pd.DataFrame):
    if len(hist) < 21:
        return np.nan
    window = hist.iloc[-21:].copy()  # 21 prices -> 20 daily returns
    rets = window["adj_close"].pct_change().dropna()
    if len(rets) < 20:
        return np.nan
    return rets.std(ddof=1)


def compute_volume_ratio_pre_5d(hist: pd.DataFrame):
    if len(hist) < 20:
        return np.nan
    vol_5 = hist.iloc[-5:]["volume"].mean()
    vol_20 = hist.iloc[-20:]["volume"].mean()
    if pd.isna(vol_5) or pd.isna(vol_20) or vol_20 == 0:
        return np.nan
    return vol_5 / vol_20


def compute_benchmark_ret(prices_bmk: pd.DataFrame, anchor_date: pd.Timestamp, lookback_days: int = 5):
    hist = prices_bmk.loc[prices_bmk["date"] <= anchor_date].sort_values("date")
    if len(hist) < lookback_days + 1:
        return np.nan
    end_price = hist.iloc[-1]["adj_close"]
    start_price = hist.iloc[-(lookback_days + 1)]["adj_close"]
    if pd.isna(end_price) or pd.isna(start_price) or start_price == 0:
        return np.nan
    return (end_price / start_price) - 1


def build_features(events: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    stock_prices = prices[~prices["ticker"].isin([MARKET_TICKER, SECTOR_TICKER])].copy()
    market_prices = prices[prices["ticker"] == MARKET_TICKER].copy()
    sector_prices = prices[prices["ticker"] == SECTOR_TICKER].copy()

    records = []
    for _, row in events.iterrows():
        ticker = row["ticker"]
        earnings_date = row["earnings_date"]
        ticker_prices = stock_prices[stock_prices["ticker"] == ticker].copy()

        rec = {
            "event_id": row["event_id"],
            "ticker": ticker,
            "earnings_date": earnings_date,
        }

        if ticker_prices.empty:
            rec.update({
                "pre_feature_anchor_date": pd.NaT,
                "ret_pre_5d": np.nan,
                "ret_pre_20d": np.nan,
                "vol_pre_20d": np.nan,
                "volume_ratio_pre_5d": np.nan,
                "market_ret_pre_5d": np.nan,
                "sector_ret_pre_5d": np.nan,
                "baseline_status": "no_stock_price_data",
            })
            records.append(rec)
            continue

        anchor_row, hist = last_trading_row_before(ticker_prices, earnings_date)
        if anchor_row is None:
            rec.update({
                "pre_feature_anchor_date": pd.NaT,
                "ret_pre_5d": np.nan,
                "ret_pre_20d": np.nan,
                "vol_pre_20d": np.nan,
                "volume_ratio_pre_5d": np.nan,
                "market_ret_pre_5d": np.nan,
                "sector_ret_pre_5d": np.nan,
                "baseline_status": "no_prior_trading_day",
            })
            records.append(rec)
            continue

        anchor_date = anchor_row["date"]
        ret_pre_5d = compute_returns_window(hist, 5)
        ret_pre_20d = compute_returns_window(hist, 20)
        vol_pre_20d = compute_vol_pre_20d(hist)
        volume_ratio_pre_5d = compute_volume_ratio_pre_5d(hist)
        market_ret_pre_5d = compute_benchmark_ret(market_prices, anchor_date, 5)
        sector_ret_pre_5d = compute_benchmark_ret(sector_prices, anchor_date, 5)

        core = [ret_pre_5d, ret_pre_20d, vol_pre_20d, volume_ratio_pre_5d, market_ret_pre_5d, sector_ret_pre_5d]
        status = "ok" if all(pd.notna(x) for x in core) else "insufficient_history_or_benchmark_data"

        rec.update({
            "pre_feature_anchor_date": anchor_date,
            "ret_pre_5d": round(float(ret_pre_5d), 6) if pd.notna(ret_pre_5d) else np.nan,
            "ret_pre_20d": round(float(ret_pre_20d), 6) if pd.notna(ret_pre_20d) else np.nan,
            "vol_pre_20d": round(float(vol_pre_20d), 6) if pd.notna(vol_pre_20d) else np.nan,
            "volume_ratio_pre_5d": round(float(volume_ratio_pre_5d), 6) if pd.notna(volume_ratio_pre_5d) else np.nan,
            "market_ret_pre_5d": round(float(market_ret_pre_5d), 6) if pd.notna(market_ret_pre_5d) else np.nan,
            "sector_ret_pre_5d": round(float(sector_ret_pre_5d), 6) if pd.notna(sector_ret_pre_5d) else np.nan,
            "baseline_status": status,
        })
        records.append(rec)

    df = pd.DataFrame(records)
    for col in ["earnings_date", "pre_feature_anchor_date"]:
        df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")
    return df


def main():
    print("=" * 60)
    print("  Case 4 — Build Baseline Numeric Features")
    print("=" * 60)

    events, prices = load_inputs()
    features = build_features(events, prices)
    features.to_csv(OUTPUT_FILE, index=False)

    print(f"\nSaved → {OUTPUT_FILE}")
    print("\n── Summary ───────────────────────────────────────────────")
    print(f"  Total events          : {len(features)}")
    print(f"  Baseline status ok    : {(features['baseline_status'] == 'ok').sum()}")
    print(f"  Other statuses        : {(features['baseline_status'] != 'ok').sum()}")
    print(features["baseline_status"].value_counts(dropna=False).to_string())
    print("\nPreview:")
    print(features.head().to_string(index=False))
    print("\nDone.\n")


if __name__ == "__main__":
    main()
