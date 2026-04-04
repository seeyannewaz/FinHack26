from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = NLP_FEATURES_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"

BASE_EVENT_FILE = DATA_DIR / "event_model_table.csv"
COMPANY_FILE = NLP_FEATURES_DIR / "company_sentiment_features.csv"
SPILLOVER_FILE = NLP_FEATURES_DIR / "spillover_sentiment_features.csv"
CONFLICT_FILE = NLP_FEATURES_DIR / "conflict_features.csv"

FEATURE_OUTPUT = NLP_FEATURES_DIR / "sentiment_features_final.csv"
MODEL_OUTPUT = NLP_FEATURES_DIR / "event_model_table_enhanced.csv"


def main() -> None:
    needed = [BASE_EVENT_FILE, COMPANY_FILE, SPILLOVER_FILE, CONFLICT_FILE]
    missing = [str(p) for p in needed if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing required input file(s): " + ", ".join(missing))

    base = pd.read_csv(BASE_EVENT_FILE)
    company = pd.read_csv(COMPANY_FILE)
    spill = pd.read_csv(SPILLOVER_FILE)
    conflict = pd.read_csv(CONFLICT_FILE)

    features = base[["event_id"]].drop_duplicates().copy()
    features = features.merge(company, on="event_id", how="left")
    features = features.merge(spill, on="event_id", how="left")
    features = features.merge(conflict, on="event_id", how="left")

    numeric_cols = [c for c in features.columns if c != "event_id"]
    features[numeric_cols] = features[numeric_cols].apply(pd.to_numeric, errors="coerce").fillna(0)
    features.to_csv(FEATURE_OUTPUT, index=False)

    enhanced = base.merge(features, on="event_id", how="left")
    new_numeric_cols = [c for c in enhanced.columns if c not in base.columns and c != "event_id"]
    enhanced[new_numeric_cols] = enhanced[new_numeric_cols].apply(pd.to_numeric, errors="coerce").fillna(0)
    enhanced.to_csv(MODEL_OUTPUT, index=False)

    print(f"Saved -> {FEATURE_OUTPUT} ({len(features)} rows)")
    print(f"Saved -> {MODEL_OUTPUT} ({len(enhanced)} rows)")


if __name__ == "__main__":
    main()
