import pandas as pd
from modeling_common import MODEL_DIR, detect_feature_groups, load_or_create_split, train_model, save_feature_list, save_model, select_threshold

RESULT_FILE = MODEL_DIR / 'model_enhanced_results.csv'
PRED_FILE = MODEL_DIR / 'enhanced_predictions.csv'
FEATURE_FILE = MODEL_DIR / 'enhanced_feature_columns.csv'
MODEL_FILE = MODEL_DIR / 'enhanced_model.joblib'


CURATED_ENHANCED_FEATURES = [
    'ret_pre_20d',
    'sector_ret_pre_5d',
    'company_sent_last3d_mean',
    'spillover_avg_confidence',
    'spillover_ai_keyword_count',
    'signal_conflict_flag',
    'event_sent_weighted',
    'source_disagreement_score',
    'transcript_sent_mean',
    'press_release_sent_mean',
]


def select_curated_features(candidate_cols: list[str]) -> list[str]:
    curated = [col for col in CURATED_ENHANCED_FEATURES if col in candidate_cols]
    if len(curated) >= 5:
        return curated
    return candidate_cols


def main() -> None:
    train_df, test_df, _ = load_or_create_split()
    groups = detect_feature_groups(pd.concat([train_df, test_df], ignore_index=True))
    enhanced_features = groups['enhanced']
    curated_features = select_curated_features(groups['enhanced'])
    best_name = 'full_validation_tuned'
    best_features = enhanced_features
    best_tuned = False

    train_df_sorted = train_df.sort_values(['earnings_date', 'event_id']).reset_index(drop=True)
    split_idx = max(1, int(round(len(train_df_sorted) * 0.75)))
    train_fit = train_df_sorted.iloc[:split_idx].copy()
    train_val = train_df_sorted.iloc[split_idx:].copy()
    if train_val.empty:
        train_fit = train_df_sorted.iloc[:-1].copy()
        train_val = train_df_sorted.iloc[-1:].copy()

    _, _, val_preds = train_model(
        train_fit,
        train_val,
        best_features,
        'enhanced',
        tune_threshold=False,
    )
    val_threshold = select_threshold(train_val['target'], val_preds['pred_prob'], optimize='accuracy')

    model, metrics, preds = train_model(
        train_df,
        test_df,
        best_features,
        'enhanced',
        tune_threshold=best_tuned,
        decision_threshold=val_threshold,
    )
    metrics['selected_strategy'] = best_name
    metrics['curated_feature_count'] = len(curated_features)
    metrics['validation_threshold'] = float(val_threshold)
    pd.DataFrame([metrics]).to_csv(RESULT_FILE, index=False)
    preds.to_csv(PRED_FILE, index=False)
    save_feature_list(getattr(model, 'feature_columns_', best_features), FEATURE_FILE)
    save_model(model, MODEL_FILE)
    print(pd.DataFrame([metrics]).to_string(index=False))

if __name__ == '__main__':
    main()
