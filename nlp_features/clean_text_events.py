from __future__ import annotations

from pathlib import Path
import html
import re
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
INPUT_FILE = NLP_FEATURES_DIR / "raw_text_events.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "clean_text_events.csv"
DROP_LOG_FILE = NLP_FEATURES_DIR / "clean_text_drop_log.csv"

REQUIRED_COLUMNS = [
    "event_id", "ticker", "entity_name", "entity_type", "relation_type", "weight",
    "source_type", "publish_date", "title", "text", "url",
    "is_direct_company", "is_spillover", "window_ok", "notes",
]


def normalize_text(value: object) -> str:
    if pd.isna(value):
        return ""
    text = html.unescape(str(value))
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Missing {INPUT_FILE}. Run collect_raw_text_events.py first."
        )

    df = pd.read_csv(INPUT_FILE)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"raw_text_events.csv is missing required columns: {missing}")

    original = df.copy()
    df = df[REQUIRED_COLUMNS].copy()
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    df["title"] = df["title"].map(normalize_text)
    df["text"] = df["text"].map(normalize_text)
    df["url"] = df["url"].map(lambda x: "" if pd.isna(x) else str(x).strip())
    df["entity_name"] = df["entity_name"].astype(str).str.strip()
    df["entity_type"] = df["entity_type"].astype(str).str.strip().str.lower()
    df["relation_type"] = df["relation_type"].astype(str).str.strip().str.lower()
    df["source_type"] = df["source_type"].astype(str).str.strip().str.lower()
    df["notes"] = df["notes"].fillna("").astype(str).str.strip()
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce").fillna(1.0)
    df["is_direct_company"] = pd.to_numeric(df["is_direct_company"], errors="coerce").fillna(0).astype(int)
    df["is_spillover"] = pd.to_numeric(df["is_spillover"], errors="coerce").fillna(0).astype(int)
    df["window_ok"] = df["window_ok"].fillna(True).astype(bool)

    df["title_clean"] = df["title"].str.lower().str.strip()
    df["text_clean"] = df["text"].str.lower().str.strip()
    df["text_clean"] = df.apply(
        lambda r: r["title_clean"] if not r["text_clean"] else r["text_clean"], axis=1
    )
    df["token_count"] = df["text_clean"].str.findall(r"[A-Za-z][A-Za-z\-']+").str.len().fillna(0).astype(int)
    df["char_count"] = df["text_clean"].str.len().fillna(0).astype(int)

    before = len(df)
    df = df[df["publish_date"].notna()].copy()
    df = df[df["text_clean"].str.len() > 0].copy()
    df = df[df["title_clean"].str.len() > 0].copy()

    df["_title_norm"] = df["title_clean"]
    df["_url_norm"] = df["url"].str.lower().str.strip()
    df = df.drop_duplicates(subset=["event_id", "entity_name", "publish_date", "_title_norm"])
    df = df.drop_duplicates(subset=["event_id", "_url_norm"])
    df = df.drop(columns=["_title_norm", "_url_norm"])
    df = df.sort_values(["event_id", "entity_type", "publish_date", "entity_name", "title_clean"]).reset_index(drop=True)

    kept_keys = set(
        zip(df["event_id"], df["entity_name"], df["publish_date"].astype(str), df["title_clean"])
    )
    original["publish_date"] = pd.to_datetime(original["publish_date"], errors="coerce")
    original["title_clean"] = original["title"].map(normalize_text).str.lower().str.strip()
    original["_key"] = list(zip(original["event_id"], original["entity_name"], original["publish_date"].astype(str), original["title_clean"]))
    drop_log = original[~original["_key"].isin(kept_keys)].copy()
    drop_log = drop_log.drop(columns=["_key", "title_clean"], errors="ignore")

    ordered_cols = REQUIRED_COLUMNS + ["title_clean", "text_clean", "token_count", "char_count"]
    df = df[ordered_cols]

    df["publish_date"] = df["publish_date"].dt.strftime("%Y-%m-%d")
    drop_log.to_csv(DROP_LOG_FILE, index=False)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE} ({len(df)} rows kept from {before})")
    print(f"Saved -> {DROP_LOG_FILE} ({len(drop_log)} rows dropped)")


if __name__ == "__main__":
    main()
