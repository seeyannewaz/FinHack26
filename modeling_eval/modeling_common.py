from __future__ import annotations
from pathlib import Path
from math import ceil
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MODEL_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = MODEL_DIR.parent
DATA_DIR = PROJECT_ROOT / 'data' if (PROJECT_ROOT / 'data').exists() else PROJECT_ROOT
NLP_DIR = PROJECT_ROOT / 'nlp_features'

BASE_EVENT_FILE = DATA_DIR / 'event_model_table.csv'
ENHANCED_EVENT_FILE = NLP_DIR / 'event_model_table_enhanced.csv'
SENTIMENT_FEATURE_FILE = NLP_DIR / 'sentiment_features_final.csv'

PREPARED_DATASET_FILE = MODEL_DIR / 'model_dataset.csv'
FEATURE_REGISTRY_FILE = MODEL_DIR / 'feature_registry.csv'
TRAIN_EVENTS_FILE = MODEL_DIR / 'train_events.csv'
TEST_EVENTS_FILE = MODEL_DIR / 'test_events.csv'
SPLIT_SUMMARY_FILE = MODEL_DIR / 'split_summary.csv'

TARGET_CANDIDATES = ['label_5d_up', 'target']
RETURN_CANDIDATES = ['post_ret_5d', 'forward_return_5d']
BASELINE_FEATURES = ['ret_pre_5d','ret_pre_20d','vol_pre_20d','volume_ratio_pre_5d','market_ret_pre_5d','sector_ret_pre_5d']
CONFLICT_HINTS = {'sentiment_gap','abs_sentiment_gap','signal_conflict_flag','source_disagreement_score','hype_vs_reality_flag','low_coverage_flag'}
EXCLUDE_FEATURE_COLS = {
    'event_id',
    'ticker',
    'company_name',
    'group_tag',
    'earnings_date',
    'earnings_time',
    'sentiment_window_start',
    'sentiment_window_end',
    'return_window_start',
    'return_window_end',
    'pre_feature_anchor_date',
    'actual_return_start_date',
    'actual_return_end_date',
    'price_t_plus_1',
    'price_t_plus_5',
    'post_ret_5d',
    'forward_return_5d',
    'post_return',
    'label_5d_up',
    'target',
    'data_status',
    'baseline_status',
}


def _standardize(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    tcol = next((c for c in TARGET_CANDIDATES if c in df.columns), None)
    if not tcol:
        raise ValueError(f'Missing target column. Expected one of {TARGET_CANDIDATES}')
    df['target'] = pd.to_numeric(df[tcol], errors='coerce')
    rcol = next((c for c in RETURN_CANDIDATES if c in df.columns), None)
    df['post_return'] = pd.to_numeric(df[rcol], errors='coerce') if rcol else np.nan
    if 'earnings_date' not in df.columns:
        raise ValueError('Missing earnings_date column.')
    df['earnings_date'] = pd.to_datetime(df['earnings_date'], errors='coerce')
    return df


def load_modeling_data() -> pd.DataFrame:
    if ENHANCED_EVENT_FILE.exists():
        df = pd.read_csv(ENHANCED_EVENT_FILE)
    else:
        if not BASE_EVENT_FILE.exists():
            raise FileNotFoundError(f'Missing base event table: {BASE_EVENT_FILE}')
        base = pd.read_csv(BASE_EVENT_FILE)
        if SENTIMENT_FEATURE_FILE.exists():
            feats = pd.read_csv(SENTIMENT_FEATURE_FILE)
            df = base.merge(feats, on='event_id', how='left')
        else:
            df = base.copy()
    df = _standardize(df)
    return df.drop_duplicates(subset=['event_id']).sort_values(['earnings_date','event_id']).reset_index(drop=True)


def detect_feature_groups(df: pd.DataFrame) -> dict[str, list[str]]:
    candidate_cols = [
        c
        for c in df.columns
        if c not in EXCLUDE_FEATURE_COLS and pd.api.types.is_numeric_dtype(df[c])
    ]
    cols = set(candidate_cols)
    baseline = [c for c in BASELINE_FEATURES if c in cols]
    company = sorted([c for c in cols if c.startswith('company_')])
    spill = sorted([c for c in cols if c.startswith(('peer_','reg_','event_','spillover_')) and c != 'event_id'])
    conflict = sorted([c for c in cols if c in CONFLICT_HINTS or c.endswith('_gap') or c.endswith('_flag')])
    company_plus = list(dict.fromkeys(baseline + company))
    enhanced = list(dict.fromkeys(baseline + company + spill + conflict))
    return {'baseline': baseline, 'company': company, 'spillover': spill, 'conflict': conflict, 'company_plus': company_plus, 'enhanced': enhanced}


def save_prepared_dataset(df: pd.DataFrame) -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(PREPARED_DATASET_FILE, index=False)
    groups = detect_feature_groups(df)
    all_features = sorted(set(sum(groups.values(), [])))
    rows = []
    for f in all_features:
        rows.append({
            'feature_name': f,
            'feature_group': 'baseline' if f in groups['baseline'] else 'company' if f in groups['company'] else 'spillover' if f in groups['spillover'] else 'conflict' if f in groups['conflict'] else 'other',
            'use_in_baseline': int(f in groups['baseline']),
            'use_in_company_plus': int(f in groups['company_plus']),
            'use_in_enhanced': int(f in groups['enhanced']),
        })
    pd.DataFrame(rows).sort_values(['feature_group','feature_name']).to_csv(FEATURE_REGISTRY_FILE, index=False)


def load_prepared_dataset() -> pd.DataFrame:
    if PREPARED_DATASET_FILE.exists():
        return _standardize(pd.read_csv(PREPARED_DATASET_FILE))
    df = load_modeling_data()
    save_prepared_dataset(df)
    return df


def chronological_split(df: pd.DataFrame, test_frac: float = 0.25, min_test_rows: int = 12):
    df = df.dropna(subset=['earnings_date','target']).sort_values(['earnings_date','event_id']).reset_index(drop=True)
    n = len(df)
    if n < 8:
        raise ValueError(f'Not enough events to split: {n}')
    n_test = max(min_test_rows, ceil(n * test_frac))
    n_test = min(max(1, n_test), n - 1)
    split_idx = n - n_test
    train_df = df.iloc[:split_idx].copy().reset_index(drop=True)
    test_df = df.iloc[split_idx:].copy().reset_index(drop=True)
    summary = pd.DataFrame([{
        'n_total': n,
        'n_train': len(train_df),
        'n_test': len(test_df),
        'train_start': train_df['earnings_date'].min().strftime('%Y-%m-%d'),
        'train_end': train_df['earnings_date'].max().strftime('%Y-%m-%d'),
        'test_start': test_df['earnings_date'].min().strftime('%Y-%m-%d'),
        'test_end': test_df['earnings_date'].max().strftime('%Y-%m-%d'),
    }])
    return train_df, test_df, summary


def save_split(train_df, test_df, summary):
    train_df.to_csv(TRAIN_EVENTS_FILE, index=False)
    test_df.to_csv(TEST_EVENTS_FILE, index=False)
    summary.to_csv(SPLIT_SUMMARY_FILE, index=False)


def load_or_create_split():
    if TRAIN_EVENTS_FILE.exists() and TEST_EVENTS_FILE.exists() and SPLIT_SUMMARY_FILE.exists():
        return _standardize(pd.read_csv(TRAIN_EVENTS_FILE)), _standardize(pd.read_csv(TEST_EVENTS_FILE)), pd.read_csv(SPLIT_SUMMARY_FILE)
    df = load_prepared_dataset()
    train_df, test_df, summary = chronological_split(df)
    save_split(train_df, test_df, summary)
    return train_df, test_df, summary


def _make_pipeline(y_train: pd.Series) -> Pipeline:
    clf = DummyClassifier(strategy='most_frequent') if pd.Series(y_train).dropna().nunique() < 2 else LogisticRegression(max_iter=2000, class_weight='balanced', solver='liblinear')
    return Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler()), ('clf', clf)])


def _pred_prob(pipe: Pipeline, X: pd.DataFrame) -> np.ndarray:
    if hasattr(pipe, 'predict_proba'):
        return pipe.predict_proba(X)[:,1]
    return pipe.predict(X).astype(float)


def compute_metrics(y_true, pred_label, pred_prob):
    y_true = pd.Series(y_true).astype(int)
    out = {
        'accuracy': float(accuracy_score(y_true, pred_label)),
        'precision': float(precision_score(y_true, pred_label, zero_division=0)),
        'recall': float(recall_score(y_true, pred_label, zero_division=0)),
        'f1': float(f1_score(y_true, pred_label, zero_division=0)),
    }
    out['roc_auc'] = float(roc_auc_score(y_true, pred_prob)) if y_true.nunique() == 2 else np.nan
    return out


def select_threshold(y_true: pd.Series, pred_prob: np.ndarray, optimize: str = 'accuracy_f1') -> float:
    y_true = pd.Series(y_true).astype(int)
    best_threshold = 0.5
    best_tuple = (-1.0, -1.0, 1.0)
    for threshold in np.arange(0.30, 0.71, 0.01):
        labels = (pred_prob >= threshold).astype(int)
        acc = float(accuracy_score(y_true, labels))
        f1 = float(f1_score(y_true, labels, zero_division=0))
        if optimize == 'accuracy':
            score_tuple = (acc, f1, -abs(threshold - 0.5))
        else:
            score_tuple = (acc, f1, -abs(threshold - 0.5))
        if score_tuple > best_tuple:
            best_tuple = score_tuple
            best_threshold = float(round(threshold, 2))
    return best_threshold


def train_model(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    feature_cols: list[str],
    model_name: str,
    tune_threshold: bool = False,
    decision_threshold: float | None = None,
):
    feature_cols = [c for c in feature_cols if c in train_df.columns and c in test_df.columns]
    if not feature_cols:
        raise ValueError(f'No usable feature columns for {model_name}')
    X_train_all = train_df[feature_cols].apply(pd.to_numeric, errors='coerce')
    X_test_all = test_df[feature_cols].apply(pd.to_numeric, errors='coerce')
    usable_feature_cols = [c for c in feature_cols if X_train_all[c].notna().any()]
    if not usable_feature_cols:
        raise ValueError(f'No non-empty numeric feature columns for {model_name}')
    X_train = X_train_all[usable_feature_cols]
    X_test = X_test_all[usable_feature_cols]
    y_train = train_df['target'].astype(int)
    y_test = test_df['target'].astype(int)
    pipe = _make_pipeline(y_train)
    pipe.fit(X_train, y_train)
    pipe.feature_columns_ = usable_feature_cols
    train_pred_prob = _pred_prob(pipe, X_train)
    if decision_threshold is None:
        decision_threshold = select_threshold(y_train, train_pred_prob) if tune_threshold else 0.5
    pred_prob = _pred_prob(pipe, X_test)
    pred_label = (pred_prob >= decision_threshold).astype(int)
    metrics = compute_metrics(y_test, pred_label, pred_prob)
    metrics.update({
        'model_name': model_name,
        'feature_count': len(usable_feature_cols),
        'n_train': int(len(train_df)),
        'n_test': int(len(test_df)),
        'decision_threshold': float(decision_threshold),
    })
    keep = [c for c in ['event_id','ticker','company_name','group_tag','earnings_date','post_return','target'] if c in test_df.columns]
    preds = test_df[keep].copy()
    preds['pred_prob'] = pred_prob
    preds['pred_label'] = pred_label
    preds['model_name'] = model_name
    preds['decision_threshold'] = float(decision_threshold)
    return pipe, metrics, preds


def save_feature_list(feature_cols, path: Path):
    pd.DataFrame({'feature_name': feature_cols}).to_csv(path, index=False)


def load_feature_list(path: Path):
    return pd.read_csv(path)['feature_name'].tolist()


def save_model(model, path: Path):
    import joblib
    joblib.dump(model, path)


def load_model(path: Path):
    import joblib
    return joblib.load(path)
