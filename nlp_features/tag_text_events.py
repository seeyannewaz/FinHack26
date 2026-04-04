from __future__ import annotations

from pathlib import Path
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
INPUT_FILE = NLP_FEATURES_DIR / "clean_text_events.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "tagged_text_events.csv"


def infer_source_bucket(row: pd.Series) -> str:
    source_type = str(row.get("source_type", "")).lower().strip()
    if "video" in source_type:
        return "video"
    if "transcript" in source_type:
        return "transcript"
    if "press" in source_type:
        return "press_release"
    if "article" in source_type:
        return "article"

    text = " ".join(
        [
            str(row.get("title", "")),
            str(row.get("url", "")),
            str(row.get("notes", "")),
        ]
    ).lower()
    if any(token in text for token in ["youtube", "youtu.be", "podcast", "webcast"]):
        return "video"
    if any(token in text for token in ["transcript", "earnings call", "conference call"]):
        return "transcript"
    if any(token in text for token in ["press release", "news release", "investor relations", "globenewswire", "prnewswire", "business wire"]):
        return "press_release"
    if any(token in text for token in ["/article/", "reuters.com", "wsj.com", "ft.com", "bloomberg.com"]):
        return "article"
    return "headline"


def classify_row(row: pd.Series) -> tuple[str, str]:
    entity_type = str(row.get("entity_type", "")).lower().strip()
    direct = int(row.get("is_direct_company", 0)) == 1

    if direct or entity_type == "company_direct":
        category = "company_direct"
    elif "peer" in entity_type:
        category = "peer_spillover"
    elif "regulation" in entity_type:
        category = "regulation_spillover"
    elif "event" in entity_type:
        category = "event_spillover"
    else:
        category = "spillover_other"

    bucket = infer_source_bucket(row)

    return category, bucket


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing {INPUT_FILE}. Run clean_text_events.py first.")

    df = pd.read_csv(INPUT_FILE)
    categories = df.apply(classify_row, axis=1, result_type="expand")
    categories.columns = ["category_group", "source_bucket"]
    df = pd.concat([df, categories], axis=1)

    df["category_group"] = df["category_group"].astype(str)
    df["source_bucket"] = df["source_bucket"].astype(str)
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    df = df.sort_values(["event_id", "category_group", "publish_date", "entity_name", "title_clean"]).reset_index(drop=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE} ({len(df)} rows)")
    print(df["category_group"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
