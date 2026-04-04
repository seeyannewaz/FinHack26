import pandas as pd
from modeling_common import (
    MODEL_DIR,
    PREPARED_DATASET_FILE,
    load_model,
    load_feature_list,
)

DATA_FILE = PREPARED_DATASET_FILE
BASELINE_MODEL_FILE = MODEL_DIR / 'baseline_model.joblib'
ENHANCED_MODEL_FILE = MODEL_DIR / 'enhanced_model.joblib'
BASELINE_FEATURE_FILE = MODEL_DIR / 'baseline_feature_columns.csv'
ENHANCED_FEATURE_FILE = MODEL_DIR / 'enhanced_feature_columns.csv'
OUTPUT_FILE = MODEL_DIR / 'event_predictions_all.csv'


def pred_prob(model, X: pd.DataFrame) -> pd.Series:
    if hasattr(model, 'predict_proba'):
        return pd.Series(model.predict_proba(X)[:, 1], index=X.index)
    return pd.Series(model.predict(X).astype(float), index=X.index)


def main() -> None:
    df = pd.read_csv(DATA_FILE)
    baseline_model = load_model(BASELINE_MODEL_FILE)
    enhanced_model = load_model(ENHANCED_MODEL_FILE)
    baseline_cols = load_feature_list(BASELINE_FEATURE_FILE)
    enhanced_cols = load_feature_list(ENHANCED_FEATURE_FILE)

    for col in set(baseline_cols + enhanced_cols):
        if col not in df.columns:
            df[col] = 0.0

    X_base = df[baseline_cols].apply(pd.to_numeric, errors='coerce')
    X_enh = df[enhanced_cols].apply(pd.to_numeric, errors='coerce')

    base_prob = pred_prob(baseline_model, X_base)
    enh_prob = pred_prob(enhanced_model, X_enh)
    base_label = (base_prob >= 0.5).astype(int)
    enh_threshold = 0.5
    enh_label = (enh_prob >= enh_threshold).astype(int)

    out = df[['event_id', 'ticker', 'company_name', 'group_tag', 'earnings_date', 'post_return', 'target']].copy()
    out['baseline_pred_prob'] = base_prob.round(12)
    out['baseline_pred_label'] = base_label
    out['enhanced_pred_prob'] = enh_prob.round(12)
    out['enhanced_pred_label'] = enh_label
    out['baseline_correct'] = (out['baseline_pred_label'] == out['target']).astype(int)
    out['enhanced_correct'] = (out['enhanced_pred_label'] == out['target']).astype(int)
    out['lift_flag'] = ((out['enhanced_correct'] == 1) & (out['baseline_correct'] == 0)).astype(int)
    out.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved -> {OUTPUT_FILE}")


if __name__ == '__main__':
    main()
