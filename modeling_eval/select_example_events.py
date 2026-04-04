import pandas as pd
from modeling_common import MODEL_DIR

INPUT_FILE = MODEL_DIR / 'event_predictions.csv'
OUTPUT_FILE = MODEL_DIR / 'example_events.csv'

def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    if 'earnings_date' in df.columns:
        df['earnings_date'] = pd.to_datetime(df['earnings_date'], errors='coerce')
    lifted = df[(df['enhanced_correct'] == 1) & (df['baseline_correct'] == 0)].copy()
    lifted['prob_gap'] = (lifted['enhanced_pred_prob'] - lifted['baseline_pred_prob']).abs()
    if len(lifted) >= 2:
        out = lifted.sort_values(['prob_gap','earnings_date'], ascending=[False, False]).head(2)
    else:
        df['prob_gap'] = (df['enhanced_pred_prob'] - df['baseline_pred_prob']).abs()
        out = df.sort_values(['enhanced_correct','prob_gap','earnings_date'], ascending=[False, False, False]).head(2)
    out['example_reason'] = 'Enhanced model outperformed or meaningfully differed from baseline'
    out.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved -> {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
