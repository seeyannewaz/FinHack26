import matplotlib.pyplot as plt
import pandas as pd
from modeling_common import MODEL_DIR

COMPARISON_FILE = MODEL_DIR / 'model_comparison.csv'
FEATURE_FILE = MODEL_DIR / 'feature_importance.csv'
PRED_FILE = MODEL_DIR / 'event_predictions.csv'
DATA_FILE = MODEL_DIR / 'model_dataset.csv'


def main() -> None:
    if COMPARISON_FILE.exists():
        comp = pd.read_csv(COMPARISON_FILE)
        mcols = [c for c in ['accuracy','f1','precision','recall','roc_auc'] if c in comp.columns]
        if mcols:
            ax = comp.set_index('model_name')[mcols].plot(kind='bar', figsize=(10,6), rot=20)
            ax.set_title('Model performance comparison')
            ax.set_ylabel('Score')
            ax.set_ylim(0,1)
            plt.tight_layout(); plt.savefig(MODEL_DIR / 'chart_model_comparison.png', dpi=160); plt.close()
    if FEATURE_FILE.exists():
        feat = pd.read_csv(FEATURE_FILE).head(10).iloc[::-1]
        if not feat.empty:
            ax = feat.plot(kind='barh', x='feature_name', y='abs_coefficient', figsize=(10,6), legend=False)
            ax.set_title('Top enhanced-model features')
            ax.set_xlabel('Absolute coefficient / importance')
            plt.tight_layout(); plt.savefig(MODEL_DIR / 'chart_feature_importance.png', dpi=160); plt.close()
    if PRED_FILE.exists():
        pred = pd.read_csv(PRED_FILE)
        if 'earnings_date' in pred.columns:
            pred['earnings_date'] = pd.to_datetime(pred['earnings_date'], errors='coerce')
            pred = pred.sort_values('earnings_date')
        if {'baseline_pred_prob','enhanced_pred_prob'}.issubset(pred.columns):
            fig, ax = plt.subplots(figsize=(10,6))
            ax.plot(range(len(pred)), pred['baseline_pred_prob'], marker='o', linestyle='-', label='Baseline')
            ax.plot(range(len(pred)), pred['enhanced_pred_prob'], marker='o', linestyle='-', label='Enhanced')
            ax.set_title('Predicted probability on test events')
            ax.set_ylabel('Probability of positive 5-day return')
            ax.set_xlabel('Test event order')
            ax.legend(); plt.tight_layout(); plt.savefig(MODEL_DIR / 'chart_prediction_probabilities.png', dpi=160); plt.close()
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE)
        xcol = next((c for c in ['spillover_sent_weighted','spillover_sent_mean_overall','company_sent_mean'] if c in df.columns), None)
        ycol = next((c for c in ['post_return','post_ret_5d','forward_return_5d'] if c in df.columns), None)
        if xcol and ycol:
            fig, ax = plt.subplots(figsize=(8,6))
            ax.scatter(pd.to_numeric(df[xcol], errors='coerce'), pd.to_numeric(df[ycol], errors='coerce'))
            ax.set_title(f'{xcol} vs post-earnings return')
            ax.set_xlabel(xcol); ax.set_ylabel(ycol)
            plt.tight_layout(); plt.savefig(MODEL_DIR / 'chart_sentiment_vs_return.png', dpi=160); plt.close()
    print('Saved chart files to modeling_eval/ where data was available.')

if __name__ == '__main__':
    main()
