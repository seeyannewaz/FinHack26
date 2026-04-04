"""
Person 2 — Step 3
Build the ticker relationship map and the global spillover entity list.

Project layout expected:
  FinHack26/
    nlp_features/
      build_relationships.py

Outputs (to current nlp_features folder):
  - relationship_map.csv
  - global_spillover_entities.csv
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
REL_OUTPUT = NLP_FEATURES_DIR / "relationship_map.csv"
GLOBAL_OUTPUT = NLP_FEATURES_DIR / "global_spillover_entities.csv"

RELATIONSHIPS = {
    "NVDA": [
        ("AMD", "competitor", 1.0),
        ("MSFT", "platform_partner", 0.8),
        ("AMZN", "cloud_peer", 0.7),
        ("GOOGL", "cloud_peer", 0.7),
    ],
    "AMD": [
        ("NVDA", "competitor", 1.0),
        ("MSFT", "platform_partner", 0.7),
        ("AMZN", "cloud_peer", 0.6),
        ("GOOGL", "cloud_peer", 0.6),
    ],
    "MSFT": [
        ("GOOGL", "competitor", 1.0),
        ("AMZN", "cloud_competitor", 0.9),
        ("NVDA", "supplier_partner", 0.8),
        ("CRM", "enterprise_ai_peer", 0.7),
        ("PLTR", "enterprise_ai_peer", 0.6),
    ],
    "GOOGL": [
        ("MSFT", "competitor", 1.0),
        ("AMZN", "cloud_competitor", 0.8),
        ("META", "ad_ai_peer", 0.8),
        ("NVDA", "supplier_partner", 0.7),
        ("CRM", "enterprise_ai_peer", 0.6),
    ],
    "AMZN": [
        ("MSFT", "cloud_competitor", 0.9),
        ("GOOGL", "cloud_competitor", 0.8),
        ("NVDA", "supplier_partner", 0.8),
        ("CRM", "enterprise_ai_peer", 0.6),
        ("PLTR", "enterprise_ai_peer", 0.5),
    ],
    "META": [
        ("GOOGL", "competitor", 1.0),
        ("MSFT", "platform_peer", 0.8),
        ("NVDA", "compute_supplier", 0.7),
        ("AMZN", "cloud_peer", 0.6),
    ],
    "CRM": [
        ("MSFT", "competitor", 1.0),
        ("AMZN", "platform_partner", 0.7),
        ("GOOGL", "enterprise_ai_peer", 0.6),
        ("NVDA", "compute_supplier", 0.6),
        ("PLTR", "data_ai_peer", 0.6),
    ],
    "PLTR": [
        ("MSFT", "government_enterprise_ai_peer", 0.8),
        ("AMZN", "cloud_peer", 0.7),
        ("NVDA", "compute_supplier", 0.7),
        ("CRM", "enterprise_ai_peer", 0.6),
    ],
}

GLOBAL_SPILLOVERS = [
    {
        "entity_name": "AI regulation",
        "entity_type": "regulation",
        "query_hint": "AI regulation OR antitrust OR AI safety OR AI law OR export controls",
        "weight": 0.8,
    },
    {
        "entity_name": "AI export controls",
        "entity_type": "regulation",
        "query_hint": "AI export controls OR chip restrictions OR semiconductor restrictions",
        "weight": 0.9,
    },
    {
        "entity_name": "Generative AI product launches",
        "entity_type": "event",
        "query_hint": "generative AI launch OR model release OR AI partnership OR data center capex",
        "weight": 0.7,
    },
    {
        "entity_name": "AI infrastructure demand",
        "entity_type": "event",
        "query_hint": "AI infrastructure demand OR GPU demand OR data center spending",
        "weight": 0.7,
    },
]


def build_relationship_df() -> pd.DataFrame:
    rows = []
    for ticker, relations in RELATIONSHIPS.items():
        for related_entity, relation_type, weight in relations:
            rows.append(
                {
                    "ticker": ticker,
                    "related_entity": related_entity,
                    "relation_type": relation_type,
                    "weight": weight,
                }
            )
    return pd.DataFrame(rows).sort_values(
        ["ticker", "weight", "related_entity"],
        ascending=[True, False, True],
    ).reset_index(drop=True)


def build_global_df() -> pd.DataFrame:
    return pd.DataFrame(GLOBAL_SPILLOVERS)


def main() -> None:
    print("=" * 60)
    print(" Person 2 — Step 3: Build Relationships")
    print("=" * 60)

    rel_df = build_relationship_df()
    global_df = build_global_df()

    REL_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    rel_df.to_csv(REL_OUTPUT, index=False)
    global_df.to_csv(GLOBAL_OUTPUT, index=False)

    print(f"Saved -> {REL_OUTPUT} ({len(rel_df)} rows)")
    print(f"Saved -> {GLOBAL_OUTPUT} ({len(global_df)} rows)")
    print("\nRelationship preview:")
    print(rel_df.head(12).to_string(index=False))
    print("\nGlobal spillover preview:")
    print(global_df.to_string(index=False))


if __name__ == "__main__":
    main()
