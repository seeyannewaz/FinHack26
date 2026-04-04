import pandas as pd
from modeling_common import MODEL_DIR, detect_feature_groups, load_or_create_split, train_model, save_feature_list, save_model

RESULT_FILE = MODEL_DIR / 'model_enhanced_results.csv'
PRED_FILE = MODEL_DIR / 'enhanced_predictions.csv'
FEATURE_FILE = MODEL_DIR / 'enhanced_feature_columns.csv'
MODEL_FILE = MODEL_DIR / 'enhanced_model.joblib'

def main() -> None:
    train_df, test_df, _ = load_or_create_split()
    groups = detect_feature_groups(pd.concat([train_df, test_df], ignore_index=True))
    model, metrics, preds = train_model(train_df, test_df, groups['enhanced'], 'enhanced')
    pd.DataFrame([metrics]).to_csv(RESULT_FILE, index=False)
    preds.to_csv(PRED_FILE, index=False)
    save_feature_list(getattr(model, 'feature_columns_', groups['enhanced']), FEATURE_FILE)
    save_model(model, MODEL_FILE)
    print(pd.DataFrame([metrics]).to_string(index=False))

if __name__ == '__main__':
    main()
