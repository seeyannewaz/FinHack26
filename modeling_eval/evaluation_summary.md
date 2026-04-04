# Evaluation Summary

## Data and split
- Total events: 64
- Train events: 48 (2024-04-24 to 2025-09-03)
- Test events: 16 (2025-10-29 to 2026-02-25)

## Models evaluated
- **baseline**: accuracy=0.500, precision=0.300, recall=0.750, f1=0.429, roc_auc=0.667
- **baseline_plus_company**: accuracy=0.438, precision=0.222, recall=0.500, f1=0.308, roc_auc=0.688
- **enhanced**: accuracy=0.625, precision=0.375, recall=0.750, f1=0.500, roc_auc=0.792

## Main finding
- Best test-set model by F1/accuracy was **enhanced** with accuracy=0.625 and F1=0.500.
- Enhanced vs baseline delta: accuracy=+0.125, F1=+0.071, roc_auc=+0.125.

## Top features
- sector_ret_pre_5d: +1.1962
- spillover_ai_keyword_count: -1.1838
- ret_pre_20d: +0.9384
- company_ai_keyword_count: -0.6662
- company_sent_last3d_mean: +0.6512
- spillover_avg_confidence: +0.6156
- company_sent_neg_count: +0.5648
- company_hype_keyword_count: +0.5501

## Example events
- MSFT on 2025-10-29: actual=0, baseline_prob=0.694, enhanced_prob=0.244.
- META on 2025-10-29: actual=0, baseline_prob=0.724, enhanced_prob=0.526.

## Caveats
- This is a small hackathon dataset, so metrics can move with small sample changes.
- Chronological validation was used to reduce leakage from future periods.
- Sentiment features depend on the quality and coverage of collected text.