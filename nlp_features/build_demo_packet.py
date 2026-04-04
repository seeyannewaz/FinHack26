from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = NLP_FEATURES_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"

EVENTS_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"
SCORED_FILE = NLP_FEATURES_DIR / "scored_text_events.csv"
COMPANY_FILE = NLP_FEATURES_DIR / "company_sentiment_features.csv"
SPILLOVER_FILE = NLP_FEATURES_DIR / "spillover_sentiment_features.csv"
CONFLICT_FILE = NLP_FEATURES_DIR / "conflict_features.csv"
BASE_EVENT_FILE = DATA_DIR / "event_model_table.csv"

PACKET_CSV = NLP_FEATURES_DIR / "demo_packet.csv"
HEADLINES_CSV = NLP_FEATURES_DIR / "demo_headlines.csv"
PACKET_MD = NLP_FEATURES_DIR / "demo_packet.md"


def first_existing_column(df: pd.DataFrame, candidates: list[str], required: bool = True):
    for col in candidates:
        if col in df.columns:
            return col
    if required:
        raise KeyError(f"None of these columns were found: {candidates}")
    return None


def pick_demo_event(summary: pd.DataFrame) -> str:
    ranked = summary.copy()

    if "company_sent_doc_count" not in ranked.columns:
        ranked["company_sent_doc_count"] = 0
    if "spillover_sent_doc_count" not in ranked.columns:
        ranked["spillover_sent_doc_count"] = 0
    if "abs_sentiment_gap" not in ranked.columns:
        if "sentiment_gap" in ranked.columns:
            ranked["abs_sentiment_gap"] = ranked["sentiment_gap"].abs()
        else:
            ranked["abs_sentiment_gap"] = 0
    if "signal_conflict_flag" not in ranked.columns:
        ranked["signal_conflict_flag"] = 0

    ranked["coverage_score"] = ranked["company_sent_doc_count"].fillna(0) + ranked["spillover_sent_doc_count"].fillna(0)
    ranked["demo_score"] = (
        ranked["abs_sentiment_gap"].fillna(0)
        + 0.25 * ranked["signal_conflict_flag"].fillna(0)
        + 0.03 * ranked["coverage_score"].clip(upper=20)
    )
    ranked = ranked.sort_values(["coverage_score", "demo_score"], ascending=[False, False])
    return ranked.iloc[0]["event_id"]


def main() -> None:
    needed = [EVENTS_FILE, SCORED_FILE, COMPANY_FILE, SPILLOVER_FILE, CONFLICT_FILE, BASE_EVENT_FILE]
    missing = [str(p) for p in needed if not p.exists()]
    if missing:
        raise FileNotFoundError("Missing required input file(s): " + ", ".join(missing))

    events = pd.read_csv(EVENTS_FILE)
    scored = pd.read_csv(SCORED_FILE)
    company = pd.read_csv(COMPANY_FILE)
    spill = pd.read_csv(SPILLOVER_FILE)
    conflict = pd.read_csv(CONFLICT_FILE)
    base = pd.read_csv(BASE_EVENT_FILE)

    # Keep earnings_date from the frozen event file to avoid duplicate-column suffixes.
    base_candidates = ["event_id"]

    label_col = first_existing_column(base, ["label_5d_up", "target"], required=False)
    ret_col = first_existing_column(base, ["post_ret_5d", "forward_return_5d"], required=False)

    if label_col:
        base_candidates.append(label_col)
    if ret_col:
        base_candidates.append(ret_col)

    summary = events.copy()
    summary = summary.merge(base[base_candidates], on="event_id", how="left")
    summary = summary.merge(company, on="event_id", how="left")
    summary = summary.merge(spill, on="event_id", how="left")
    summary = summary.merge(conflict, on="event_id", how="left")

    # Standardize column names for downstream display.
    if label_col and label_col != "label_5d_up":
        summary = summary.rename(columns={label_col: "label_5d_up"})
    if ret_col and ret_col != "post_ret_5d":
        summary = summary.rename(columns={ret_col: "post_ret_5d"})

    summary = summary.fillna(0)

    demo_event_id = pick_demo_event(summary)
    demo_row = summary[summary["event_id"] == demo_event_id].copy()
    demo_row.to_csv(PACKET_CSV, index=False)

    demo_text = scored[scored["event_id"] == demo_event_id].copy()

    category_col = first_existing_column(demo_text, ["category_group", "entity_type"], required=False)
    if category_col is None:
        demo_text["category_group"] = "unknown"
        category_col = "category_group"
    elif category_col != "category_group":
        demo_text = demo_text.rename(columns={category_col: "category_group"})
        category_col = "category_group"

    confidence_col = first_existing_column(demo_text, ["sentiment_confidence", "confidence"], required=False)
    if confidence_col is None:
        demo_text["sentiment_confidence"] = 0.0
    elif confidence_col != "sentiment_confidence":
        demo_text = demo_text.rename(columns={confidence_col: "sentiment_confidence"})

    direct = demo_text[demo_text["category_group"] == "company_direct"].sort_values(
        ["sentiment_confidence", "publish_date"], ascending=[False, False]
    ).head(3)
    spillover = demo_text[
        demo_text["category_group"].isin(["peer_spillover", "regulation_spillover", "event_spillover", "spillover_other"])
    ].sort_values(["sentiment_confidence", "publish_date"], ascending=[False, False]).head(3)

    headlines = pd.concat([direct, spillover], ignore_index=True)
    headline_cols = [
        "event_id", "ticker", "entity_name", "category_group", "publish_date",
        "title", "sentiment_label", "sentiment_score", "sentiment_confidence", "url"
    ]
    available_headline_cols = [c for c in headline_cols if c in headlines.columns]
    headlines[available_headline_cols].to_csv(HEADLINES_CSV, index=False)

    row = demo_row.iloc[0]
    md = []
    md.append(f"# Demo packet: {row['event_id']}")
    md.append("")
    md.append(f"- Ticker: {row.get('ticker', 'N/A')}")
    md.append(f"- Earnings date: {row.get('earnings_date', 'N/A')}")
    md.append(f"- 5-day label: {int(row['label_5d_up']) if 'label_5d_up' in demo_row.columns and pd.notna(row['label_5d_up']) else 'N/A'}")
    md.append(f"- 5-day return: {row.get('post_ret_5d', 'N/A')}")
    md.append(f"- Company sentiment mean: {row.get('company_sent_mean', 'N/A')}")
    md.append(f"- Spillover sentiment mean: {row.get('spillover_sent_mean_overall', 'N/A')}")
    md.append(f"- Sentiment gap: {row.get('sentiment_gap', 'N/A')}")
    md.append(f"- Conflict flag: {int(row['signal_conflict_flag']) if 'signal_conflict_flag' in demo_row.columns and pd.notna(row['signal_conflict_flag']) else 0}")
    md.append("")
    md.append("## Direct headlines")
    md.append("")
    for _, r in direct.iterrows():
        md.append(f"- [{r.get('publish_date', 'N/A')}] {r.get('title', '')} ({r.get('sentiment_label', 'N/A')}, score={r.get('sentiment_score', 'N/A')})")
    md.append("")
    md.append("## Spillover headlines")
    md.append("")
    for _, r in spillover.iterrows():
        md.append(
            f"- [{r.get('publish_date', 'N/A')}] {r.get('title', '')} "
            f"({r.get('category_group', 'N/A')}, {r.get('sentiment_label', 'N/A')}, score={r.get('sentiment_score', 'N/A')})"
        )

    PACKET_MD.write_text("\n".join(md), encoding="utf-8")

    print(f"Saved -> {PACKET_CSV}")
    print(f"Saved -> {HEADLINES_CSV}")
    print(f"Saved -> {PACKET_MD}")


if __name__ == "__main__":
    main()
