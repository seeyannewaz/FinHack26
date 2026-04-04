from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
RAW_FILE = NLP_FEATURES_DIR / "raw_text_events.csv"
EVENTS_FILE = NLP_FEATURES_DIR / "event_requests_frozen.csv"
SCORED_FILE = NLP_FEATURES_DIR / "scored_text_events.csv"

ROW_QA_OUTPUT = NLP_FEATURES_DIR / "text_window_qa.csv"
SUMMARY_OUTPUT = NLP_FEATURES_DIR / "text_qa_summary.csv"
AUDIT_OUTPUT = NLP_FEATURES_DIR / "collection_audit.csv"


def main() -> None:
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Missing {RAW_FILE}. Run collect_raw_text_events.py first.")
    if not EVENTS_FILE.exists():
        raise FileNotFoundError(f"Missing {EVENTS_FILE}. Run freeze_event_requests.py first.")

    raw = pd.read_csv(SCORED_FILE if SCORED_FILE.exists() else RAW_FILE)
    events = pd.read_csv(EVENTS_FILE)

    raw["publish_date"] = pd.to_datetime(raw["publish_date"], errors="coerce")
    events["sentiment_window_start"] = pd.to_datetime(events["sentiment_window_start"], errors="coerce")
    events["sentiment_window_end"] = pd.to_datetime(events["sentiment_window_end"], errors="coerce")

    qa = raw.merge(
        events[["event_id", "sentiment_window_start", "sentiment_window_end"]],
        on="event_id", how="left"
    )

    qa["missing_event"] = qa["sentiment_window_start"].isna().astype(int)
    qa["publish_date_missing"] = qa["publish_date"].isna().astype(int)
    qa["before_window"] = ((qa["publish_date"] < qa["sentiment_window_start"]) & qa["publish_date"].notna() & qa["sentiment_window_start"].notna()).astype(int)
    qa["after_window"] = ((qa["publish_date"] > qa["sentiment_window_end"]) & qa["publish_date"].notna() & qa["sentiment_window_end"].notna()).astype(int)
    qa["window_ok_recomputed"] = ((qa[["missing_event", "publish_date_missing", "before_window", "after_window"]].sum(axis=1) == 0)).astype(int)

    qa_out = qa.copy()
    for col in ["publish_date", "sentiment_window_start", "sentiment_window_end"]:
        qa_out[col] = pd.to_datetime(qa_out[col], errors="coerce").dt.strftime("%Y-%m-%d")
    qa_out.to_csv(ROW_QA_OUTPUT, index=False)

    summary = pd.DataFrame([
        {"metric": "total_rows", "value": len(qa)},
        {"metric": "window_ok_rows", "value": int(qa["window_ok_recomputed"].sum())},
        {"metric": "window_violation_rows", "value": int((qa["window_ok_recomputed"] == 0).sum())},
        {"metric": "missing_event_rows", "value": int(qa["missing_event"].sum())},
        {"metric": "publish_date_missing_rows", "value": int(qa["publish_date_missing"].sum())},
        {"metric": "before_window_rows", "value": int(qa["before_window"].sum())},
        {"metric": "after_window_rows", "value": int(qa["after_window"].sum())},
    ])
    summary.to_csv(SUMMARY_OUTPUT, index=False)

    def count_category(frame: pd.DataFrame, category: str) -> int:
        return int((frame["category_group"] == category).sum()) if "category_group" in frame.columns else 0

    audit_rows = []
    for event_id, subset in qa.groupby("event_id", dropna=False):
        notes = []
        direct_docs = int((subset.get("is_direct_company", 0) == 1).sum()) if "is_direct_company" in subset.columns else 0
        spill_docs = int((subset.get("is_spillover", 0) == 1).sum()) if "is_spillover" in subset.columns else 0
        violations = int((subset["window_ok_recomputed"] == 0).sum())
        if direct_docs == 0:
            notes.append("no_direct_docs")
        if spill_docs == 0:
            notes.append("no_spillover_docs")
        if violations > 0:
            notes.append("window_violations_present")

        audit_rows.append({
            "event_id": event_id,
            "direct_docs_found": direct_docs,
            "spillover_docs_found": spill_docs,
            "company_direct_docs": count_category(subset, "company_direct"),
            "peer_spillover_docs": count_category(subset, "peer_spillover"),
            "regulation_docs": count_category(subset, "regulation_spillover"),
            "event_docs": count_category(subset, "event_spillover"),
            "window_violations": violations,
            "notes": ";".join(notes),
        })

    audit = pd.DataFrame(audit_rows).sort_values("event_id").reset_index(drop=True)
    audit.to_csv(AUDIT_OUTPUT, index=False)

    print(f"Saved -> {ROW_QA_OUTPUT}")
    print(f"Saved -> {SUMMARY_OUTPUT}")
    print(f"Saved -> {AUDIT_OUTPUT}")


if __name__ == "__main__":
    main()
