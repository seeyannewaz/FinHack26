import pandas as pd
from modeling_common import MODEL_DIR, detect_feature_groups, load_or_create_split, train_model

RESULT_FILE = MODEL_DIR / 'ablation_results.csv'
PRED_FILE = MODEL_DIR / 'ablation_predictions.csv'

def main() -> None:
    train_df, test_df, _ = load_or_create_split()
    groups = detect_feature_groups(pd.concat([train_df, test_df], ignore_index=True))
    feature_sets = {'baseline': groups['baseline'], 'baseline_plus_company': groups['company_plus'], 'enhanced': groups['enhanced']}
    metrics_rows, pred_frames = [], []
    for name, cols in feature_sets.items():
        _, metrics, preds = train_model(train_df, test_df, cols, name)
        metrics_rows.append(metrics)
        pred_frames.append(preds)
    pd.DataFrame(metrics_rows).to_csv(RESULT_FILE, index=False)
    pd.concat(pred_frames, ignore_index=True).to_csv(PRED_FILE, index=False)
    print(pd.DataFrame(metrics_rows).to_string(index=False))

if __name__ == '__main__':
    main()
