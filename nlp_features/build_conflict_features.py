from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
COMPANY_FILE = NLP_FEATURES_DIR / "company_sentiment_features.csv"
SPILLOVER_FILE = NLP_FEATURES_DIR / "spillover_sentiment_features.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "conflict_features.csv"


def main() -> None:
    if not COMPANY_FILE.exists() or not SPILLOVER_FILE.exists():
        raise FileNotFoundError(
            f"Missing required inputs: {COMPANY_FILE} and/or {SPILLOVER_FILE}."
        )

    company = pd.read_csv(COMPANY_FILE)
    spill = pd.read_csv(SPILLOVER_FILE)
    df = company.merge(spill, on="event_id", how="outer").fillna(0)

    df["sentiment_gap"] = (df["spillover_sent_mean_overall"] - df["company_sent_mean"]).round(6)
    df["abs_sentiment_gap"] = df["sentiment_gap"].abs().round(6)
    df["signal_conflict_flag"] = (
        ((df["company_sent_mean"] >= 0.08) & (df["spillover_sent_mean_overall"] <= -0.08))
        | ((df["company_sent_mean"] <= -0.08) & (df["spillover_sent_mean_overall"] >= 0.08))
    ).astype(int)
    df["source_disagreement_score"] = (
        df["abs_sentiment_gap"] * (1 + 0.10 * (df["company_sent_doc_count"] + df["spillover_sent_doc_count"]).clip(upper=10))
    ).round(6)
    df["hype_vs_reality_flag"] = (
        (df["company_hype_keyword_count"] >= 1) & (df["spillover_sent_mean_overall"] < 0)
    ).astype(int)
    df["low_coverage_flag"] = (
        (df["company_sent_doc_count"] < 1) | (df["spillover_sent_doc_count"] < 1)
    ).astype(int)

    ordered_cols = [
        "event_id",
        "sentiment_gap",
        "abs_sentiment_gap",
        "signal_conflict_flag",
        "source_disagreement_score",
        "hype_vs_reality_flag",
        "low_coverage_flag",
    ]
    out = df[ordered_cols].sort_values("event_id").reset_index(drop=True)
    out.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE} ({len(out)} rows)")


if __name__ == "__main__":
    main()
