"""
Person 2 — Step 5
Build the spillover text collection manifest and the raw text template.

Project layout expected:
  FinHack26/
    nlp_features/
      build_spillover_manifest.py
      person2_event_requests_frozen.csv
      relationship_map.csv
      global_spillover_entities.csv

Outputs (to current nlp_features folder):
  - spillover_query_manifest.csv
  - raw_text_events_template.csv
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
EVENTS_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"
REL_FILE = NLP_FEATURES_DIR / "relationship_map.csv"
GLOBAL_FILE = NLP_FEATURES_DIR / "global_spillover_entities.csv"

SPILLOVER_OUTPUT = NLP_FEATURES_DIR / "spillover_query_manifest.csv"
RAW_TEMPLATE_OUTPUT = NLP_FEATURES_DIR / "raw_text_events_template.csv"

TICKER_QUERY_ALIASES = {
    "NVDA": '"NVDA" AI',
    "AMD": '"AMD" AI',
    "MSFT": '"MSFT" AI',
    "AMZN": '"AMZN" AI',
    "GOOGL": '"GOOGL" AI',
    "META": '"META" AI',
    "CRM": '"CRM" AI',
    "PLTR": '"PLTR" AI',
}

RAW_TEMPLATE_COLUMNS = [
    "event_id",
    "ticker",
    "entity_name",
    "entity_type",
    "relation_type",
    "weight",
    "source_type",
    "publish_date",
    "title",
    "text",
    "url",
    "is_direct_company",
    "is_spillover",
    "window_ok",
    "notes",
]


def peer_query(entity_name: str) -> str:
    return TICKER_QUERY_ALIASES.get(entity_name, f'"{entity_name}" AI')


def build_spillover_manifest(
    events: pd.DataFrame,
    rel_map: pd.DataFrame,
    global_entities: pd.DataFrame,
) -> pd.DataFrame:
    rows = []

    for _, event in events.iterrows():
        ticker = event["ticker"]
        date_start = event["sentiment_window_start"]
        date_end = event["sentiment_window_end"]

        peer_rows = rel_map[rel_map["ticker"] == ticker]
        for _, rel in peer_rows.iterrows():
            rows.append(
                {
                    "event_id": event["event_id"],
                    "ticker": ticker,
                    "entity_name": rel["related_entity"],
                    "entity_type": "peer_spillover",
                    "relation_type": rel["relation_type"],
                    "weight": rel["weight"],
                    "date_start": date_start,
                    "date_end": date_end,
                    "search_query": peer_query(rel["related_entity"]),
                    "preferred_source_types": "news_headline,article_text",
                    "min_docs_target": 2,
                }
            )

        for _, ge in global_entities.iterrows():
            rows.append(
                {
                    "event_id": event["event_id"],
                    "ticker": ticker,
                    "entity_name": ge["entity_name"],
                    "entity_type": f'{ge["entity_type"]}_spillover',
                    "relation_type": ge["entity_type"],
                    "weight": ge["weight"],
                    "date_start": date_start,
                    "date_end": date_end,
                    "search_query": ge["query_hint"],
                    "preferred_source_types": "news_headline,article_text",
                    "min_docs_target": 2,
                }
            )

    return pd.DataFrame(rows).sort_values(
        ["ticker", "date_end", "entity_type", "weight", "entity_name"],
        ascending=[True, False, True, False, True],
    ).reset_index(drop=True)


def build_raw_template() -> pd.DataFrame:
    return pd.DataFrame(columns=RAW_TEMPLATE_COLUMNS)


def main() -> None:
    print("=" * 60)
    print(" Person 2 — Step 5: Build Spillover Manifest")
    print("=" * 60)

    for fp in [EVENTS_FILE, REL_FILE, GLOBAL_FILE]:
        if not fp.exists():
            raise FileNotFoundError(
                f"Missing {fp}. Run Steps 1 and 3 first from nlp_features/."
            )

    events = pd.read_csv(EVENTS_FILE)
    rel_map = pd.read_csv(REL_FILE)
    global_entities = pd.read_csv(GLOBAL_FILE)

    spillover_manifest = build_spillover_manifest(events, rel_map, global_entities)
    raw_template = build_raw_template()

    SPILLOVER_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    spillover_manifest.to_csv(SPILLOVER_OUTPUT, index=False)
    raw_template.to_csv(RAW_TEMPLATE_OUTPUT, index=False)

    print(f"Saved -> {SPILLOVER_OUTPUT} ({len(spillover_manifest)} rows)")
    print(f"Saved -> {RAW_TEMPLATE_OUTPUT} ({len(raw_template)} rows)")
    print("\nPreview:")
    print(spillover_manifest.head(15).to_string(index=False))


if __name__ == "__main__":
    main()
