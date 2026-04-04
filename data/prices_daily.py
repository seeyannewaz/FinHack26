import pandas as pd
import yfinance as yf

tickers = ["NVDA", "MSFT", "GOOGL", "AMZN", "META", "AMD", "PLTR", "CRM", "SPY", "QQQ"]
start_date = "2023-01-01"
end_date = "2026-04-03"

all_data = []

for ticker in tickers:
    df = yf.download(ticker, start=start_date, end=end_date, interval="1d", auto_adjust=False, progress=False)

    if df.empty:
        print(f"No data found for {ticker}")
        continue

    df = df.reset_index()

    # Handle possible multi-index columns
    df.columns = [col[0] if isinstance(col, tuple) else col for col in df.columns]

    # Standardize column names
    rename_map = {
        "Date": "date",
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Adj Close": "adj_close",
        "Volume": "volume"
    }
    df = df.rename(columns=rename_map)

    # Add ticker column
    df["ticker"] = ticker

    # Keep only required columns
    keep_cols = ["date", "ticker", "open", "high", "low", "close", "adj_close", "volume"]
    df = df[keep_cols]

    all_data.append(df)

prices_daily = pd.concat(all_data, ignore_index=True)

# Sort neatly
prices_daily = prices_daily.sort_values(["ticker", "date"]).reset_index(drop=True)

# Save to CSV
prices_daily.to_csv("prices_daily.csv", index=False)

print("Saved prices_daily.csv")
print(prices_daily.head())