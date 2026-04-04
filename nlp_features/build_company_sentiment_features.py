from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
EVENTS_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"
INPUT_FILE = NLP_FEATURES_DIR / "scored_text_events.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "company_sentiment_features.csv"


def build_features(df: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    direct = df[df["category_group"] == "company_direct"].copy()
    direct["publish_date"] = pd.to_datetime(direct["publish_date"], errors="coerce")
    events["sentiment_window_end"] = pd.to_datetime(events["sentiment_window_end"], errors="coerce")

    rows = []
    for _, ev in events.iterrows():
        event_id = ev["event_id"]
        end_date = ev["sentiment_window_end"]
        subset = direct[direct["event_id"] == event_id].copy()

        if subset.empty:
            rows.append({
                "event_id": event_id,
                "company_sent_doc_count": 0,
                "company_sent_mean": 0.0,
                "company_sent_std": 0.0,
                "company_sent_pos_count": 0,
                "company_sent_neg_count": 0,
                "company_sent_neutral_count": 0,
                "company_sent_last3d_mean": 0.0,
                "company_ai_keyword_count": 0,
                "company_hype_keyword_count": 0,
                "company_uncertainty_count": 0,
                "company_source_count": 0,
                "company_avg_confidence": 0.0,
                "transcript_sent_mean": 0.0,
                "transcript_ai_keyword_count": 0,
                "press_release_sent_mean": 0.0,
                "video_transcript_sent_mean": 0.0,
            })
            continue

        last3 = subset[subset["publish_date"] >= (end_date - pd.Timedelta(days=2))]
        if last3.empty:
            last3 = subset
        transcript_subset = subset[subset["source_bucket"] == "transcript"]
        press_subset = subset[subset["source_bucket"] == "press_release"]
        video_subset = subset[subset["source_bucket"] == "video"]

        rows.append({
            "event_id": event_id,
            "company_sent_doc_count": int(len(subset)),
            "company_sent_mean": round(float(subset["sentiment_score"].mean()), 6),
            "company_sent_std": round(float(subset["sentiment_score"].std(ddof=0) if len(subset) > 1 else 0.0), 6),
            "company_sent_pos_count": int((subset["sentiment_label"] == "positive").sum()),
            "company_sent_neg_count": int((subset["sentiment_label"] == "negative").sum()),
            "company_sent_neutral_count": int((subset["sentiment_label"] == "neutral").sum()),
            "company_sent_last3d_mean": round(float(last3["sentiment_score"].mean()), 6),
            "company_ai_keyword_count": int(subset["ai_keyword_count"].sum()),
            "company_hype_keyword_count": int(subset["hype_keyword_count"].sum()),
            "company_uncertainty_count": int(subset["uncertainty_word_count"].sum()),
            "company_source_count": int(subset["source_type"].nunique()),
            "company_avg_confidence": round(float(subset["sentiment_confidence"].mean()), 6),
            "transcript_sent_mean": round(float(transcript_subset["sentiment_score"].mean() if len(transcript_subset) else 0.0), 6),
            "transcript_ai_keyword_count": int(transcript_subset["ai_keyword_count"].sum()) if len(transcript_subset) else 0,
            "press_release_sent_mean": round(float(press_subset["sentiment_score"].mean() if len(press_subset) else 0.0), 6),
            "video_transcript_sent_mean": round(float(video_subset["sentiment_score"].mean() if len(video_subset) else 0.0), 6),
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
