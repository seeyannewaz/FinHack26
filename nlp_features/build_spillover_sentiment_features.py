from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
EVENTS_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"
INPUT_FILE = NLP_FEATURES_DIR / "scored_text_events.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "spillover_sentiment_features.csv"


def weighted_mean(values: pd.Series, weights: pd.Series) -> float:
    values = pd.to_numeric(values, errors="coerce")
    weights = pd.to_numeric(weights, errors="coerce").fillna(1.0)
    mask = values.notna() & weights.notna()
    if mask.sum() == 0:
        return 0.0
    values = values[mask]
    weights = weights[mask]
    weight_sum = weights.sum()
    if weight_sum == 0:
        return float(values.mean())
    return float(np.average(values, weights=weights))


def safe_mean(series: pd.Series) -> float:
    if len(series) == 0:
        return 0.0
    return float(pd.to_numeric(series, errors="coerce").fillna(0.0).mean())


def safe_sum(series: pd.Series) -> int:
    return int(pd.to_numeric(series, errors="coerce").fillna(0).sum())


def aggregate_subset(subset: pd.DataFrame) -> dict:
    return {
        "doc_count": int(len(subset)),
        "sent_mean": round(safe_mean(subset["sentiment_score"]), 6),
        "sent_weighted": round(weighted_mean(subset["sentiment_score"], subset["weight"]), 6),
        "ai_keyword_count": safe_sum(subset["ai_keyword_count"]),
        "uncertainty_count": safe_sum(subset["uncertainty_word_count"]),
        "avg_confidence": round(safe_mean(subset["sentiment_confidence"]), 6),
    }


def build_features(df: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    spill = df[df["category_group"].isin(["peer_spillover", "regulation_spillover", "event_spillover", "spillover_other"])].copy()

    rows = []
    for event_id in events["event_id"]:
        subset = spill[spill["event_id"] == event_id].copy()
        peer = subset[subset["category_group"] == "peer_spillover"]
        regulation = subset[subset["category_group"] == "regulation_spillover"]
        event = subset[subset["category_group"] == "event_spillover"]

        peer_stats = aggregate_subset(peer)
        reg_stats = aggregate_subset(regulation)
        event_stats = aggregate_subset(event)
        overall_stats = aggregate_subset(subset)

        rows.append({
            "event_id": event_id,
            "peer_sent_doc_count": peer_stats["doc_count"],
            "peer_sent_mean": peer_stats["sent_mean"],
            "peer_sent_weighted": peer_stats["sent_weighted"],
            "reg_sent_doc_count": reg_stats["doc_count"],
            "reg_sent_mean": reg_stats["sent_mean"],
            "reg_sent_weighted": reg_stats["sent_weighted"],
            "event_sent_doc_count": event_stats["doc_count"],
            "event_sent_mean": event_stats["sent_mean"],
            "event_sent_weighted": event_stats["sent_weighted"],
            "spillover_sent_doc_count": overall_stats["doc_count"],
            "spillover_sent_mean_overall": overall_stats["sent_mean"],
            "spillover_sent_weighted": overall_stats["sent_weighted"],
            "spillover_ai_keyword_count": overall_stats["ai_keyword_count"],
            "spillover_uncertainty_count": overall_stats["uncertainty_count"],
            "spillover_avg_confidence": overall_stats["avg_confidence"],
        })

    return pd.DataFrame(rows).sort_values("event_id").reset_index(drop=True)


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing {INPUT_FILE}. Run score_text_sentiment.py first.")
    if not EVENTS_FILE.exists():
        raise FileNotFoundError(f"Missing {EVENTS_FILE}. Run freeze_event_requests.py first.")

    df = pd.read_csv(INPUT_FILE)
    events = pd.read_csv(EVENTS_FILE)
    out = build_features(df, events)
    out.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE} ({len(out)} rows)")


if __name__ == "__main__":
    main()
