"""
Person 2 — Collect raw text events
----------------------------------
Inputs (expected in FinHack26/nlp_features):
  - direct_query_manifest.csv
  - spillover_query_manifest.csv

Outputs (written to FinHack26/nlp_features):
  - raw_text_events.csv
  - text_collection_log.csv

This script uses Google News RSS search to collect dated headline-level text for each
manifest row. It is designed for a hackathon MVP where headlines/snippets are enough
for downstream sentiment aggregation.

Important notes:
- It only keeps items whose publish_date falls inside the allowed window.
- It writes one row per collected text item in the schema expected by Person 2.
- It prefers reliability and speed over deep scraping.
"""

from __future__ import annotations

import html
import re
import time
from pathlib import Path
from typing import Iterable, Optional
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import pandas as pd
import requests

NLP_FEATURES_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = NLP_FEATURES_DIR.parent

DIRECT_MANIFEST = NLP_FEATURES_DIR / "direct_query_manifest.csv"
SPILLOVER_MANIFEST = NLP_FEATURES_DIR / "spillover_query_manifest.csv"
RAW_TEXT_OUTPUT = NLP_FEATURES_DIR / "raw_text_events.csv"
COLLECTION_LOG_OUTPUT = NLP_FEATURES_DIR / "text_collection_log.csv"

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"
REQUEST_TIMEOUT = 20
REQUEST_SLEEP_SECONDS = 0.6
MAX_RESULTS_PER_QUERY = 10
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
)


def infer_source_type(
    title: str,
    description: str,
    source_name: str,
    url: str,
    is_direct_company: bool,
) -> str:
    text = f"{title} {description} {source_name} {url}".lower()

    if any(token in text for token in ["youtube", "youtu.be", "podcast", "interview video", "webcast"]):
        return "video_transcript"
    if any(token in text for token in ["transcript", "earnings call", "conference call"]):
        return "earnings_transcript"
    if is_direct_company and any(
        token in text
        for token in [
            "press release",
            "news release",
            "investor relations",
            "globenewswire",
            "business wire",
            "prnewswire",
            "sec filing",
            "8-k",
        ]
    ):
        return "press_release"
    if any(token in text for token in ["/article/", "reuters.com", "wsj.com", "ft.com", "bloomberg.com"]):
        return "article_text"
    return "news_headline"


def strip_html(raw: str) -> str:
    if raw is None:
        return ""
    raw = html.unescape(str(raw))
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = re.sub(r"\s+", " ", raw).strip()
    return raw


def parse_pubdate(value: Optional[str]) -> Optional[pd.Timestamp]:
    if not value:
        return None
    ts = pd.to_datetime(value, errors="coerce", utc=True)
    if pd.isna(ts):
        return None
    return ts.tz_convert(None).normalize()


def build_google_news_url(query: str, date_start: str, date_end: str) -> str:
    """
    Google News RSS accepts search operators like after:YYYY-MM-DD before:YYYY-MM-DD.
    We use before as the day AFTER date_end so the end date remains inclusive.
    """
    start = pd.Timestamp(date_start).strftime("%Y-%m-%d")
    end_plus_one = (pd.Timestamp(date_end) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    full_query = f"{query} after:{start} before:{end_plus_one}"
    encoded = quote_plus(full_query)
    return f"{GOOGLE_NEWS_RSS}?q={encoded}&hl=en-US&gl=US&ceid=US:en"


def fetch_rss_items(url: str) -> list[dict]:
    headers = {"User-Agent": USER_AGENT}
    resp = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT)
    resp.raise_for_status()

    root = ET.fromstring(resp.content)
    items = []
    for item in root.findall(".//item"):
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        pub_date = item.findtext("pubDate") or ""
        description = item.findtext("description") or ""
        source_elem = item.find("source")
        source_name = source_elem.text.strip() if source_elem is not None and source_elem.text else ""

        items.append(
            {
                "title": strip_html(title),
                "link": link.strip(),
                "pub_date": pub_date.strip(),
                "description": strip_html(description),
                "source_name": source_name,
            }
        )
    return items


def row_to_records(manifest_row: pd.Series, items: Iterable[dict], is_direct_company: bool) -> tuple[list[dict], dict]:
    date_start = pd.Timestamp(manifest_row["date_start"]).normalize()
    date_end = pd.Timestamp(manifest_row["date_end"]).normalize()
    min_docs_target = int(manifest_row.get("min_docs_target", 1))

    records: list[dict] = []

    for considered_count, item in enumerate(items, start=1):
        if considered_count > MAX_RESULTS_PER_QUERY:
            break

        pub_ts = parse_pubdate(item.get("pub_date"))
        window_ok = bool(pub_ts is not None and date_start <= pub_ts <= date_end)
        if not window_ok:
            continue

        text_parts = [item.get("title", ""), item.get("description", "")]
        text = " ".join([p for p in text_parts if p]).strip()
        text = re.sub(r"\s+", " ", text).strip()

        relation_type = manifest_row.get("relation_type", "direct") if not is_direct_company else "direct"
        weight = float(manifest_row.get("weight", 1.0)) if not is_direct_company else 1.0

        source_name = item.get("source_name", "")
        source_type = infer_source_type(
            title=item.get("title", ""),
            description=item.get("description", ""),
            source_name=source_name,
            url=item.get("link", ""),
            is_direct_company=is_direct_company,
        )

        records.append(
            {
                "event_id": manifest_row["event_id"],
                "ticker": manifest_row["ticker"],
                "entity_name": manifest_row["entity_name"],
                "entity_type": manifest_row["entity_type"],
                "relation_type": relation_type,
                "weight": weight,
                "source_type": source_type,
                "publish_date": pub_ts.strftime("%Y-%m-%d") if pub_ts is not None else "",
                "title": item.get("title", ""),
                "text": text,
                "url": item.get("link", ""),
                "is_direct_company": int(is_direct_company),
                "is_spillover": int(not is_direct_company),
                "window_ok": True,
                "notes": f"google_news_rss|source={source_name}|query_target={min_docs_target}",
            }
        )

        if len(records) >= min_docs_target:
            break

    log_row = {
        "event_id": manifest_row["event_id"],
        "ticker": manifest_row["ticker"],
        "entity_name": manifest_row["entity_name"],
        "entity_type": manifest_row["entity_type"],
        "date_start": manifest_row["date_start"],
        "date_end": manifest_row["date_end"],
        "query": manifest_row["search_query"],
        "min_docs_target": min_docs_target,
        "docs_collected": len(records),
        "status": "ok" if len(records) > 0 else "no_docs_collected",
    }
    return records, log_row


def collect_from_manifest(manifest: pd.DataFrame, is_direct_company: bool) -> tuple[list[dict], list[dict]]:
    all_records: list[dict] = []
    all_logs: list[dict] = []

    for idx, row in manifest.iterrows():
        url = build_google_news_url(row["search_query"], row["date_start"], row["date_end"])
        try:
            items = fetch_rss_items(url)
            records, log_row = row_to_records(row, items, is_direct_company=is_direct_company)
        except Exception as exc:
            records = []
            log_row = {
                "event_id": row["event_id"],
                "ticker": row["ticker"],
                "entity_name": row["entity_name"],
                "entity_type": row["entity_type"],
                "date_start": row["date_start"],
                "date_end": row["date_end"],
                "query": row["search_query"],
                "min_docs_target": int(row.get("min_docs_target", 1)),
                "docs_collected": 0,
                "status": f"error: {exc}",
            }

        all_records.extend(records)
        all_logs.append(log_row)
        time.sleep(REQUEST_SLEEP_SECONDS)

        if (idx + 1) % 25 == 0:
            print(f"Processed {idx + 1} / {len(manifest)} rows...")

    return all_records, all_logs


def deduplicate_raw_text(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    df["_title_norm"] = df["title"].fillna("").str.lower().str.strip()
    df["_url_norm"] = df["url"].fillna("").str.lower().str.strip()
    df = df.drop_duplicates(subset=["event_id", "entity_name", "publish_date", "_title_norm"])
    df = df.drop_duplicates(subset=["event_id", "_url_norm"])
    df = df.drop(columns=["_title_norm", "_url_norm"])
    df = df.sort_values(["event_id", "entity_type", "publish_date", "entity_name", "title"]).reset_index(drop=True)
    return df


def validate_inputs() -> None:
    missing = [str(p) for p in [DIRECT_MANIFEST, SPILLOVER_MANIFEST] if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing required manifest file(s): "
            + ", ".join(missing)
            + ". Run Steps 1-5 first inside the nlp_features folder."
        )


def main() -> None:
    NLP_FEATURES_DIR.mkdir(parents=True, exist_ok=True)
    validate_inputs()

    direct_manifest = pd.read_csv(DIRECT_MANIFEST)
    spillover_manifest = pd.read_csv(SPILLOVER_MANIFEST)

    print(f"Project root        : {PROJECT_ROOT}")
    print(f"NLP features folder : {NLP_FEATURES_DIR}")
    print(f"Loaded {len(direct_manifest)} direct rows and {len(spillover_manifest)} spillover rows.")

    direct_records, direct_logs = collect_from_manifest(direct_manifest, is_direct_company=True)
    spillover_records, spillover_logs = collect_from_manifest(spillover_manifest, is_direct_company=False)

    raw_df = pd.DataFrame(direct_records + spillover_records)
    log_df = pd.DataFrame(direct_logs + spillover_logs)

    if not raw_df.empty:
        ordered_cols = [
            "event_id", "ticker", "entity_name", "entity_type", "relation_type", "weight",
            "source_type", "publish_date", "title", "text", "url",
            "is_direct_company", "is_spillover", "window_ok", "notes",
        ]
        raw_df = raw_df[ordered_cols]
        raw_df = deduplicate_raw_text(raw_df)

    if not log_df.empty:
        log_df = log_df.sort_values(["event_id", "entity_type", "entity_name"]).reset_index(drop=True)

    raw_df.to_csv(RAW_TEXT_OUTPUT, index=False)
    log_df.to_csv(COLLECTION_LOG_OUTPUT, index=False)

    print(f"Saved {RAW_TEXT_OUTPUT}")
    print(f"Saved {COLLECTION_LOG_OUTPUT}")
    print(f"Collected rows: {len(raw_df)}")
    if len(log_df) > 0:
        print(log_df["status"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
