from __future__ import annotations

from pathlib import Path
import subprocess
import sys

NLP_FEATURES_DIR = Path(__file__).resolve().parent

SCRIPTS = [
    "clean_text_events.py",
    "tag_text_events.py",
    "score_text_sentiment.py",
    "build_company_sentiment_features.py",
    "build_spillover_sentiment_features.py",
    "build_conflict_features.py",
    "merge_sentiment_features.py",
    "qa_text_windows.py",
    "build_demo_packet.py",
]


def main() -> None:
    for script_name in SCRIPTS:
        script = NLP_FEATURES_DIR / script_name
        if not script.exists():
            raise FileNotFoundError(f"Missing required script: {script}")
        print(f"\n>>> Running {script_name}\n")
        result = subprocess.run([sys.executable, str(script)], cwd=str(NLP_FEATURES_DIR))
        if result.returncode != 0:
            raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
