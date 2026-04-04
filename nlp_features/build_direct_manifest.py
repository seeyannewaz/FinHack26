"""
Person 2 — Step 4
Build the direct-company text collection manifest.

Project layout expected:
  FinHack26/
    nlp_features/
      build_direct_manifest.py
      person2_event_requests_frozen.csv

Output (to current nlp_features folder):
  - direct_query_manifest.csv
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
EVENTS_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "direct_query_manifest.csv"

TICKER_QUERY_ALIASES = {
    "NVDA": '"NVDA" OR "NVIDIA" OR "NVIDIA Corporation"',
    "AMD": '"AMD" OR "Advanced Micro Devices"',
    "MSFT": '"MSFT" OR "Microsoft" OR "Microsoft Corporation"',
    "AMZN": '"AMZN" OR "Amazon" OR "Amazon.com"',
    "GOOGL": '"GOOGL" OR "Alphabet" OR "Google"',
    "META": '"META" OR "Meta" OR "Meta Platforms"',
    "CRM": '"CRM" OR "Salesforce" OR "Salesforce Inc"',
    "PLTR": '"PLTR" OR "Palantir" OR "Palantir Technologies"',
}


def build_search_query(ticker: str, company_name: str) -> str:
    alias = TICKER_QUERY_ALIASES.get(ticker, f'"{ticker}" OR "{company_name}"')
    return f"({alias}) earnings AI"


def main() -> None:
    print("=" * 60)
    print(" Person 2 — Step 4: Build Direct Query Manifest")
    print("=" * 60)

    if not EVENTS_FILE.exists():
        raise FileNotFoundError(
            f"Missing {EVENTS_FILE}. Run freeze_event_requests.py first from nlp_features/."
        )

    events = pd.read_csv(EVENTS_FILE)
    rows = []
    for _, row in events.iterrows():
        rows.append(
            {
                "event_id": row["event_id"],
                "ticker": row["ticker"],
                "entity_name": row["company_name"],
                "entity_type": "company_direct",
                "date_start": row["sentiment_window_start"],
                "date_end": row["sentiment_window_end"],
                "search_query": build_search_query(row["ticker"], row["company_name"]),
                "preferred_source_types": "news_headline,article_text,earnings_transcript,press_release",
                "min_docs_target": 3,
            }
        )

    manifest = pd.DataFrame(rows).sort_values(["ticker", "date_end"], ascending=[True, False]).reset_index(drop=True)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE}")
    print(f"Rows   : {len(manifest)}")
    print("\nPreview:")
    print(manifest.head(12).to_string(index=False))


if __name__ == "__main__":
    main()
