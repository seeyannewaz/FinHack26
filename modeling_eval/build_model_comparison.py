import pandas as pd
from modeling_common import MODEL_DIR

files = [MODEL_DIR / 'ablation_results.csv', MODEL_DIR / 'model_baseline_results.csv', MODEL_DIR / 'model_enhanced_results.csv']
OUTPUT_FILE = MODEL_DIR / 'model_comparison.csv'

def main() -> None:
    frames = [pd.read_csv(fp) for fp in files if fp.exists()]
    if not frames:
        raise FileNotFoundError('No model result files found.')
    df = pd.concat(frames, ignore_index=True)
    cols = ['model_name'] + [c for c in ['accuracy','precision','recall','f1','roc_auc','feature_count','n_train','n_test'] if c in df.columns]
    df = df[cols].drop_duplicates(subset=['model_name'], keep='last').sort_values('model_name').reset_index(drop=True)
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved -> {OUTPUT_FILE}")
    print(df.to_string(index=False))

if __name__ == '__main__':
    main()
