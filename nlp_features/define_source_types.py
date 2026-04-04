"""
Person 2 — Step 2
Define the source-type priority plan for text collection.

Project layout expected:
  FinHack26/
    nlp_features/
      define_source_types.py

Output (to current nlp_features folder):
  - source_types.csv
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = NLP_FEATURES_DIR / "source_types.csv"

SOURCE_TYPES = [
    {
        "source_type": "news_headline",
        "priority": 1,
        "use_for_direct": 1,
        "use_for_spillover": 1,
        "required_fields": "publish_date,title,text,url,entity_name,entity_type",
        "notes": "Fastest scalable source for all events. Use title + snippet as text when full article not available.",
    },
    {
        "source_type": "article_text",
        "priority": 2,
        "use_for_direct": 1,
        "use_for_spillover": 1,
        "required_fields": "publish_date,title,text,url,entity_name,entity_type",
        "notes": "Use when full text is easily accessible; otherwise keep headline/snippet.",
    },
    {
        "source_type": "earnings_transcript",
        "priority": 3,
        "use_for_direct": 1,
        "use_for_spillover": 0,
        "required_fields": "publish_date,title,text,url,entity_name,entity_type",
        "notes": "Use for selected anchor events if available within allowed window.",
    },
    {
        "source_type": "press_release",
        "priority": 4,
        "use_for_direct": 1,
        "use_for_spillover": 0,
        "required_fields": "publish_date,title,text,url,entity_name,entity_type",
        "notes": "Good fallback when transcript is unavailable.",
    },
    {
        "source_type": "video_transcript",
        "priority": 5,
        "use_for_direct": 1,
        "use_for_spillover": 1,
        "required_fields": "publish_date,title,text,url,entity_name,entity_type",
        "notes": "Optional only if easy to obtain; not required for MVP.",
    },
]


def main() -> None:
    print("=" * 60)
    print(" Person 2 — Step 2: Define Source Types")
    print("=" * 60)

    df = pd.DataFrame(SOURCE_TYPES).sort_values("priority").reset_index(drop=True)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE}")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
