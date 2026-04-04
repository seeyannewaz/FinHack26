# FinHack26 - AI Sentiment Spillover Stock Predictor

FinHack26 predicts whether a company's stock will move **up or down over the 5 trading days after earnings**.  
The app combines:
- baseline market/price features,
- direct company sentiment,
- cross-company and regulation/event spillover sentiment,
- and a dashboard to explore model outputs and case studies.

## Clone the repository

```bash
git clone https://github.com/seeyannewaz/FinHack26.git
cd FinHack26
```

## Install dependencies

```bash
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```

## Run the app (dashboard)

The repository already includes generated CSV outputs, so you can run the dashboard immediately.

```bash
py -m http.server 8000
```

Then open:

- `http://localhost:8000/dashboard/index.html`

## Rebuild pipeline outputs (optional, from raw scripts)

Run these from the repository root in order.

### 1) Build base event + market data tables

```bash
py data/earnings_pipeline.py
py data/build_event_table.py
py data/prices_daily.py
py data/generate_target_variable.py
py data/build_baseline_features.py
py data/validate_events.py
py data/finalize_event_model_table.py
py data/export_event_text_requests.py
```

### 2) Build NLP/sentiment features

```bash
py nlp_features/run_nlp_feature_pipeline.py
```

### 3) Train/evaluate models + generate dashboard artifacts

```bash
py modeling_eval/run_modeling_pipeline.py
```

### 4) Serve dashboard

```bash
py -m http.server 8000
```

Open `http://localhost:8000/dashboard/index.html`.

## Notes

- The pipeline uses **time-safe windows** to reduce leakage risk.
- If you re-run scripts, generated CSVs in `data/`, `nlp_features/`, and `modeling_eval/` will be refreshed.
