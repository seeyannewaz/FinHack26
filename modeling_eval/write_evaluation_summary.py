import pandas as pd
from modeling_common import MODEL_DIR, SPLIT_SUMMARY_FILE

COMPARISON_FILE = MODEL_DIR / 'model_comparison.csv'
EXAMPLES_FILE = MODEL_DIR / 'example_events.csv'
FEATURE_FILE = MODEL_DIR / 'feature_importance.csv'
OUTPUT_FILE = MODEL_DIR / 'evaluation_summary.md'

def main() -> None:
    comp = pd.read_csv(COMPARISON_FILE)
    split = pd.read_csv(SPLIT_SUMMARY_FILE) if SPLIT_SUMMARY_FILE.exists() else pd.DataFrame()
    examples = pd.read_csv(EXAMPLES_FILE) if EXAMPLES_FILE.exists() else pd.DataFrame()
    feat = pd.read_csv(FEATURE_FILE) if FEATURE_FILE.exists() else pd.DataFrame()
    best = comp.sort_values(['f1','accuracy'], ascending=[False, False]).iloc[0]
    baseline = comp[comp['model_name'] == 'baseline']
    enhanced = comp[comp['model_name'] == 'enhanced']
    lines = ['# Evaluation Summary', '', '## Data and split']
    if not split.empty:
        row = split.iloc[0]
        lines += [f"- Total events: {int(row['n_total'])}", f"- Train events: {int(row['n_train'])} ({row['train_start']} to {row['train_end']})", f"- Test events: {int(row['n_test'])} ({row['test_start']} to {row['test_end']})"]
    else:
        lines.append('- Split summary file was not found.')
    lines += ['', '## Models evaluated']
    for _, row in comp.iterrows():
        lines.append(f"- **{row['model_name']}**: accuracy={row.get('accuracy', float('nan')):.3f}, precision={row.get('precision', float('nan')):.3f}, recall={row.get('recall', float('nan')):.3f}, f1={row.get('f1', float('nan')):.3f}, roc_auc={row.get('roc_auc', float('nan')):.3f}")
    lines += ['', '## Main finding', f"- Best test-set model by F1/accuracy was **{best['model_name']}** with accuracy={best.get('accuracy', float('nan')):.3f} and F1={best.get('f1', float('nan')):.3f}."]
    if not baseline.empty and not enhanced.empty:
        b, e = baseline.iloc[0], enhanced.iloc[0]
        lines.append(f"- Enhanced vs baseline delta: accuracy={e.get('accuracy',0)-b.get('accuracy',0):+.3f}, F1={e.get('f1',0)-b.get('f1',0):+.3f}, roc_auc={e.get('roc_auc',0)-b.get('roc_auc',0):+.3f}.")
    lines += ['', '## Top features']
    if not feat.empty:
        for _, row in feat.head(8).iterrows():
            lines.append(f"- {row['feature_name']}: {row['coefficient']:+.4f}")
    else:
        lines.append('- Feature importance file was not found.')
    lines += ['', '## Example events']
    if not examples.empty:
        for _, row in examples.iterrows():
            lines.append(f"- {row.get('ticker','?')} on {row.get('earnings_date','?')}: actual={int(row.get('target',0))}, baseline_prob={row.get('baseline_pred_prob', float('nan')):.3f}, enhanced_prob={row.get('enhanced_pred_prob', float('nan')):.3f}.")
    else:
        lines.append('- Example events file was not found.')
    lines += ['', '## Caveats', '- This is a small hackathon dataset, so metrics can move with small sample changes.', '- Chronological validation was used to reduce leakage from future periods.', '- Sentiment features depend on the quality and coverage of collected text.']
    OUTPUT_FILE.write_text('\n'.join(lines), encoding='utf-8')

if __name__ == '__main__':
    main()
