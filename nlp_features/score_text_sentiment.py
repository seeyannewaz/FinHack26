from __future__ import annotations

from pathlib import Path
import math
import re
import pandas as pd

NLP_FEATURES_DIR = Path(__file__).resolve().parent
INPUT_FILE = NLP_FEATURES_DIR / "tagged_text_events.csv"
OUTPUT_FILE = NLP_FEATURES_DIR / "scored_text_events.csv"

POSITIVE_WORDS = {
    "beat", "beats", "outperform", "strong", "growth", "surge", "gains", "bullish", "positive",
    "upside", "improve", "improves", "improved", "improving", "expansion", "record", "momentum",
    "optimistic", "resilient", "efficient", "profit", "profits", "profitable", "demand", "leadership",
    "partnership", "win", "wins", "innovation", "accelerate", "accelerates", "accelerated", "robust",
    "solid", "rebound", "upgrade", "benefit", "benefits", "tailwind", "opportunity", "opportunities"
}
NEGATIVE_WORDS = {
    "miss", "misses", "weak", "decline", "declines", "declined", "drop", "drops", "dropped",
    "downside", "negative", "lawsuit", "probe", "investigation", "risk", "risks", "loss", "losses",
    "pressure", "pressured", "slowdown", "cuts", "cut", "caution", "bearish", "volatile", "volatility",
    "downgrade", "delay", "delays", "delayed", "shortage", "constraint", "constraints", "uncertain",
    "uncertainty", "soft", "slump", "fall", "falls", "fell", "underperform", "concern", "concerns",
    "antitrust", "ban", "banned", "restriction", "restrictions", "headwind"
}
UNCERTAINTY_WORDS = {
    "may", "might", "could", "uncertain", "uncertainty", "cautious", "caution", "guidance", "estimate",
    "estimates", "forecast", "forecasts", "if", "possibly", "potential", "pending", "watch", "monitor",
    "monitoring", "expected", "expects", "expectation"
}
AI_KEYWORDS = {
    "ai", "artificial", "intelligence", "generative", "genai", "llm", "model", "models", "gpu",
    "inference", "training", "copilot", "datacenter", "data", "center", "compute", "chip", "chips",
    "semiconductor", "automation", "agent", "agents"
}
HYPE_KEYWORDS = {
    "hype", "buzz", "frenzy", "mania", "boom", "soar", "soars", "explosive", "massive",
    "breakthrough", "revolutionary"
}
REGULATION_KEYWORDS = {
    "regulation", "regulatory", "law", "laws", "policy", "antitrust", "export", "controls",
    "restriction", "restrictions", "compliance", "probe"
}
NEGATIONS = {"not", "no", "never", "without", "less", "neither"}
INTENSIFIERS = {"very", "highly", "significantly", "sharp", "sharply", "strongly", "materially"}
TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z\-']+")


def score_text(text: str) -> dict:
    tokens = TOKEN_RE.findall(str(text).lower())
    token_count = len(tokens)
    pos_count = neg_count = uncertainty_count = 0
    ai_count = hype_count = regulation_count = 0
    raw_score = 0.0

    for i, tok in enumerate(tokens):
        prev_tokens = tokens[max(0, i - 2):i]
        negated = any(p in NEGATIONS for p in prev_tokens)
        intensified = any(p in INTENSIFIERS for p in prev_tokens)
        multiplier = 1.25 if intensified else 1.0

        if tok in POSITIVE_WORDS:
            pos_count += 1
            raw_score += (-1 if negated else 1) * multiplier
        elif tok in NEGATIVE_WORDS:
            neg_count += 1
            raw_score += (1 if negated else -1) * multiplier

        if tok in UNCERTAINTY_WORDS:
            uncertainty_count += 1
        if tok in AI_KEYWORDS:
            ai_count += 1
        if tok in HYPE_KEYWORDS:
            hype_count += 1
        if tok in REGULATION_KEYWORDS:
            regulation_count += 1

    denom = max(3.0, math.sqrt(max(token_count, 1)))
    sentiment_score = math.tanh((raw_score - 0.30 * uncertainty_count) / denom)
    if sentiment_score > 0.08:
        label = "positive"
    elif sentiment_score < -0.08:
        label = "negative"
    else:
        label = "neutral"

    confidence = min(
        1.0,
        abs(sentiment_score) + (pos_count + neg_count + 0.5 * uncertainty_count) / max(10.0, token_count),
    )

    return {
        "sentiment_score": round(float(sentiment_score), 6),
        "sentiment_label": label,
        "sentiment_confidence": round(float(confidence), 6),
        "positive_word_count": pos_count,
        "negative_word_count": neg_count,
        "uncertainty_word_count": uncertainty_count,
        "ai_keyword_count": ai_count,
        "hype_keyword_count": hype_count,
        "regulation_keyword_count": regulation_count,
        "token_count_recomputed": token_count,
    }


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing {INPUT_FILE}. Run tag_text_events.py first.")

    df = pd.read_csv(INPUT_FILE)
    scored = df["text_clean"].fillna("").map(score_text).apply(pd.Series)
    out = pd.concat([df, scored], axis=1)
    out.to_csv(OUTPUT_FILE, index=False)

    print(f"Saved -> {OUTPUT_FILE} ({len(out)} rows)")
    print(out["sentiment_label"].value_counts(dropna=False).to_string())


if __name__ == "__main__":
    main()
