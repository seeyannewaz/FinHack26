# FinHack 2026 — Case 4: AI Hype Decoded

**Multi-Source Sentiment Spillover and Stock Price Prediction**

> Predict whether a stock's 5-trading-day return after earnings is positive or negative using AI-related sentiment signals and spillover effects.

---

## Team Structure

| Person | Role | Key Tasks |
|--------|------|-----------|
| **Person 1** | Data + Event Pipeline | Earnings dates, price data, event table, target variable, time-safe windows |
| **Person 2** | NLP / Sentiment / Spillovers | Sentiment extraction, keyword counts, transcript/news cleaning, spillover features |
| **Person 3** | Modeling + Evaluation | Baseline model, enhanced model, time-aware train/test split, performance charts, ablation |
| **Person 4** | Dashboard + Presentation | Visualizations, slides, demo |

---

## Project Structure

```
FinHack26/
├── data/
│   ├── earnings_pipeline.py   # Person 1 — fetch & clean earnings dates
│   └── earnings_dates.csv     # Generated output (git-ignored if large)
├── requirements.txt
└── README.md
```

---

## Setup

```bash
# Clone the repo
git clone https://github.com/seeyannewaz/FinHack26.git
cd FinHack26

# Install dependencies
pip install -r requirements.txt
```

---

## Person 1 — Running the Earnings Pipeline

```bash
cd data
python earnings_pipeline.py
```

**Output:** `data/earnings_dates.csv` with columns:

| Column | Description |
|--------|-------------|
| `ticker` | Stock ticker symbol |
| `earnings_date` | Announcement date (YYYY-MM-DD, no timezone) |
| `sentiment_window_start` | `earnings_date - 7 days` (start of NLP window) |
| `return_window_end` | `earnings_date + 7 days` (approx end of return window) |
| `year` | Year of earnings event |
| `quarter` | Q1 / Q2 / Q3 / Q4 |

---

## Data Leakage Controls (Per Case Requirements)

- Sentiment features use **only** data from the **7-day window ending on** the earnings date
- Price return is computed **after** the earnings date (5 trading days forward)
- Train/test split is **time-aware** — no future data leaks into training

---

## Tickers Covered

NVDA, MSFT, GOOGL, META, AMZN, AMD, INTC, ORCL, CRM, TSLA, PLTR, SNOW, AI, PATH, BBAI
