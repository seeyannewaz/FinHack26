import numpy as np
import pandas as pd
from modeling_common import MODEL_DIR, load_model, load_feature_list

MODEL_FILE = MODEL_DIR / 'enhanced_model.joblib'
FEATURE_FILE = MODEL_DIR / 'enhanced_feature_columns.csv'
OUTPUT_FILE = MODEL_DIR / 'feature_importance.csv'

def main() -> None:
    model = load_model(MODEL_FILE)
    feature_cols = load_feature_list(FEATURE_FILE)
    clf = model.named_steps['clf']
    if hasattr(clf, 'coef_'):
        vals = np.ravel(clf.coef_)
    elif hasattr(clf, 'feature_importances_'):
        vals = np.ravel(clf.feature_importances_)
    else:
        vals = np.zeros(len(feature_cols))
    # Safety guard in case upstream feature list and trained vector drift.
    if len(vals) != len(feature_cols):
        n = min(len(vals), len(feature_cols))
        feature_cols = feature_cols[:n]
        vals = vals[:n]
    out = pd.DataFrame({'feature_name': feature_cols, 'coefficient': vals, 'abs_coefficient': np.abs(vals)})
    out['importance_rank'] = out['abs_coefficient'].rank(ascending=False, method='dense').astype(int)
    out = out.sort_values(['abs_coefficient','feature_name'], ascending=[False, True]).reset_index(drop=True)
    out.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved -> {OUTPUT_FILE}")

if __name__ == '__main__':
    main()
