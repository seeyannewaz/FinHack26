import pandas as pd
from modeling_common import MODEL_DIR

BASELINE_PRED = MODEL_DIR / 'baseline_predictions.csv'
ENHANCED_PRED = MODEL_DIR / 'enhanced_predictions.csv'
OUTPUT_FILE = MODEL_DIR / 'event_predictions.csv'

def main() -> None:
    base = pd.read_csv(BASELINE_PRED)
    enh = pd.read_csv(ENHANCED_PRED)
    keep = [c for c in ['event_id','ticker','company_name','group_tag','earnings_date','post_return','target'] if c in base.columns]
    out = base[keep + ['pred_prob','pred_label']].rename(columns={'pred_prob':'baseline_pred_prob','pred_label':'baseline_pred_label'})
    out = out.merge(enh[['event_id','pred_prob','pred_label']].rename(columns={'pred_prob':'enhanced_pred_prob','pred_label':'enhanced_pred_label'}), on='event_id', how='left')
    out['baseline_correct'] = (out['baseline_pred_label'] == out['target']).astype(int)
    out['enhanced_correct'] = (out['enhanced_pred_label'] == out['target']).astype(int)
    out['lift_flag'] = ((out['enhanced_correct'] == 1) & (out['baseline_correct'] == 0)).astype(int)
    out.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved -> {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
