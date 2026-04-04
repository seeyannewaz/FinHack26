"""
FinHack 2026 — Case 4: AI Hype Decoded
Dashboard: Apple-design inspired UI
"""

import os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st

ROOT     = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA     = os.path.join(ROOT, "data")
NLP      = os.path.join(ROOT, "nlp_features")
MODELING = os.path.join(ROOT, "modeling_eval")

st.set_page_config(
    page_title="AI Hype Decoded",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Apple design tokens ────────────────────────────────────────────────────────
APPLE_BLUE   = "#0A84FF"
APPLE_GREEN  = "#30D158"
APPLE_RED    = "#FF453A"
APPLE_YELLOW = "#FFD60A"
APPLE_PURPLE = "#BF5AF2"
APPLE_TEAL   = "#40CBE0"
APPLE_ORANGE = "#FF9F0A"

BG_PRIMARY   = "#000000"
BG_SECONDARY = "#1C1C1E"
BG_TERTIARY  = "#2C2C2E"
BG_ELEVATED  = "#3A3A3C"

TEXT_PRIMARY   = "#FFFFFF"
TEXT_SECONDARY = "#EBEBF5"
TEXT_TERTIARY  = "#8E8E93"
TEXT_QUATERNARY= "#48484A"

SEPARATOR = "#38383A"

PLOT_BG  = "rgba(0,0,0,0)"
PAPER_BG = "rgba(0,0,0,0)"

_FONT_FAMILY = "system-ui, -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', sans-serif"

def S(fig, height=340, **kw):
    """Apply base Apple-dark theme. Pass any extra layout keys via **kw."""
    fig.update_layout(
        height=height,
        paper_bgcolor=PAPER_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(family=_FONT_FAMILY, color=TEXT_TERTIARY, size=12),
        margin=dict(l=0, r=0, t=24, b=0),
        hoverlabel=dict(bgcolor=BG_TERTIARY, bordercolor=SEPARATOR,
                        font=dict(family=_FONT_FAMILY, color=TEXT_PRIMARY, size=13)),
        **kw,
    )
    fig.update_xaxes(gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)",
                     tickfont=dict(color=TEXT_TERTIARY))
    fig.update_yaxes(gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)",
                     tickfont=dict(color=TEXT_TERTIARY))
    return fig

def style_chart(fig, height=340, **kw):
    return S(fig, height, **kw)

# ── Global CSS ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

*, *::before, *::after {{ box-sizing: border-box; }}

html, body, [data-testid="stAppViewContainer"] {{
    background: {BG_PRIMARY} !important;
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "Inter", "Segoe UI", sans-serif !important;
}}

[data-testid="stSidebar"] {{
    background: rgba(28,28,30,0.92) !important;
    backdrop-filter: blur(40px);
    -webkit-backdrop-filter: blur(40px);
    border-right: 1px solid {SEPARATOR} !important;
}}

/* Remove default streamlit padding */
.block-container {{ padding: 2rem 2.5rem 4rem 2.5rem !important; max-width: 1400px; }}
[data-testid="stSidebar"] > div {{ padding: 1.5rem 1rem; }}

/* Typography */
h1,h2,h3,h4 {{
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Inter", sans-serif !important;
    color: {TEXT_PRIMARY} !important;
    letter-spacing: -0.03em;
}}

/* Radio nav in sidebar */
[data-testid="stRadio"] label {{
    font-size: 0.88rem !important;
    color: {TEXT_TERTIARY} !important;
    padding: 0.45rem 0.75rem;
    border-radius: 8px;
    transition: all 0.15s ease;
}}
[data-testid="stRadio"] label:hover {{ color: {TEXT_PRIMARY} !important; background: {BG_TERTIARY}; }}
[data-testid="stRadio"] [data-checked="true"] label {{
    color: {TEXT_PRIMARY} !important;
    background: {BG_ELEVATED};
    font-weight: 600;
}}
[data-testid="stRadio"] > div {{ gap: 2px !important; }}

/* Selectbox */
[data-testid="stSelectbox"] > div > div {{
    background: {BG_SECONDARY} !important;
    border: 1px solid {SEPARATOR} !important;
    border-radius: 10px !important;
    color: {TEXT_PRIMARY} !important;
}}

/* ── Cards ── */
.apple-card {{
    background: {BG_SECONDARY};
    border: 1px solid {SEPARATOR};
    border-radius: 16px;
    padding: 24px;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}}
.apple-card:hover {{
    transform: translateY(-1px);
    box-shadow: 0 8px 32px rgba(0,0,0,0.5);
}}

.kpi-card {{
    background: {BG_SECONDARY};
    border: 1px solid {SEPARATOR};
    border-radius: 20px;
    padding: 24px 20px;
    text-align: left;
    position: relative;
    overflow: hidden;
}}
.kpi-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent);
}}
.kpi-icon {{
    font-size: 1.4rem;
    margin-bottom: 12px;
    display: block;
}}
.kpi-value {{
    font-size: 2.1rem;
    font-weight: 700;
    letter-spacing: -0.04em;
    line-height: 1;
    margin-bottom: 4px;
}}
.kpi-label {{
    font-size: 0.75rem;
    font-weight: 500;
    color: {TEXT_TERTIARY};
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 6px;
}}
.kpi-sub {{
    font-size: 0.78rem;
    color: {TEXT_QUATERNARY};
    margin-top: 6px;
}}

/* ── Section headers ── */
.section-eyebrow {{
    font-size: 0.72rem;
    font-weight: 600;
    color: {TEXT_TERTIARY};
    text-transform: uppercase;
    letter-spacing: 0.10em;
    margin-bottom: 6px;
}}
.section-heading {{
    font-size: 1.35rem;
    font-weight: 700;
    color: {TEXT_PRIMARY};
    letter-spacing: -0.025em;
    margin-bottom: 4px;
    line-height: 1.2;
}}
.section-sub {{
    font-size: 0.85rem;
    color: {TEXT_TERTIARY};
    margin-bottom: 20px;
    line-height: 1.5;
}}

/* ── Ticker row ── */
.ticker-row {{
    background: {BG_SECONDARY};
    border: 1px solid {SEPARATOR};
    border-radius: 12px;
    padding: 12px 16px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    transition: background 0.15s ease;
}}
.ticker-row:hover {{ background: {BG_TERTIARY}; }}
.ticker-symbol {{ font-size: 0.95rem; font-weight: 700; color: {TEXT_PRIMARY}; }}
.ticker-name {{ font-size: 0.8rem; color: {TEXT_TERTIARY}; margin-top: 1px; }}
.group-pill {{
    font-size: 0.7rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 20px;
    letter-spacing: 0.03em;
}}

/* ── Objective item ── */
.obj-row {{
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 14px 0;
    border-bottom: 1px solid {SEPARATOR};
}}
.obj-row:last-child {{ border-bottom: none; }}
.obj-icon {{ font-size: 1.3rem; flex-shrink: 0; margin-top: 1px; }}
.obj-title {{ font-size: 0.9rem; font-weight: 600; color: {TEXT_PRIMARY}; }}
.obj-desc {{ font-size: 0.8rem; color: {TEXT_TERTIARY}; margin-top: 2px; line-height: 1.4; }}

/* ── Delta badge ── */
.delta-up   {{ color: {APPLE_GREEN}; font-size: 0.82rem; font-weight: 600; }}
.delta-down {{ color: {APPLE_RED};   font-size: 0.82rem; font-weight: 600; }}

/* ── Headline card ── */
.headline-card {{
    background: {BG_TERTIARY};
    border: 1px solid {SEPARATOR};
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}}
.headline-title {{ font-size: 0.85rem; color: {TEXT_SECONDARY}; line-height: 1.4; margin-top: 6px; }}
.headline-meta  {{ font-size: 0.75rem; color: {TEXT_TERTIARY}; margin-top: 4px; }}

/* ── Sentiment pill ── */
.s-pos {{ background: rgba(48,209,88,0.15);  color: {APPLE_GREEN};  padding: 2px 10px; border-radius: 20px; font-size: 0.73rem; font-weight: 600; }}
.s-neg {{ background: rgba(255,69,58,0.15);  color: {APPLE_RED};   padding: 2px 10px; border-radius: 20px; font-size: 0.73rem; font-weight: 600; }}
.s-neu {{ background: rgba(142,142,147,0.15); color: {TEXT_TERTIARY}; padding: 2px 10px; border-radius: 20px; font-size: 0.73rem; font-weight: 600; }}

/* ── Pipeline step ── */
.pipe-step {{
    display: flex;
    align-items: flex-start;
    gap: 16px;
    padding: 16px 0;
    border-bottom: 1px solid {SEPARATOR};
}}
.pipe-step:last-child {{ border-bottom: none; }}
.pipe-num {{
    width: 32px; height: 32px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.8rem; font-weight: 700;
    flex-shrink: 0;
}}
.pipe-title {{ font-size: 0.9rem; font-weight: 600; color: {TEXT_PRIMARY}; }}
.pipe-file  {{ font-size: 0.75rem; font-family: "SF Mono", "Fira Code", monospace; margin: 3px 0 4px 0; }}
.pipe-desc  {{ font-size: 0.8rem; color: {TEXT_TERTIARY}; line-height: 1.45; }}

/* ── Event header card ── */
.event-card {{
    background: linear-gradient(135deg, {BG_SECONDARY} 0%, {BG_TERTIARY} 100%);
    border: 1px solid {SEPARATOR};
    border-radius: 20px;
    padding: 24px 28px;
    margin: 16px 0 24px 0;
}}

/* Hide streamlit branding */
#MainMenu, footer, header {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)


# ── Data loaders ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    universe  = pd.read_csv(os.path.join(DATA, "stock_universe.csv"))
    events    = pd.read_csv(os.path.join(DATA, "earnings_events.csv"))
    model_ds  = pd.read_csv(os.path.join(MODELING, "model_dataset.csv"))
    model_cmp = pd.read_csv(os.path.join(MODELING, "model_comparison.csv"))
    feat_imp  = pd.read_csv(os.path.join(MODELING, "feature_importance.csv"))
    sent_feat = pd.read_csv(os.path.join(NLP, "sentiment_features_final.csv"))
    headlines = pd.read_csv(os.path.join(NLP, "demo_headlines.csv"))
    ablation  = pd.read_csv(os.path.join(MODELING, "ablation_results.csv"))
    return universe, events, model_ds, model_cmp, feat_imp, sent_feat, headlines, ablation

universe, events, model_ds, model_cmp, feat_imp, sent_feat, headlines, ablation = load_data()

def apply_chart_defaults(fig, height=340):
    S(fig, height=height)
    return fig


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style='padding: 8px 4px 28px 4px;'>
        <div style='font-size: 1.5rem; margin-bottom: 10px;'>📈</div>
        <div style='font-size: 1rem; font-weight: 700; color: {TEXT_PRIMARY}; letter-spacing: -0.02em;'>AI Hype Decoded</div>
        <div style='font-size: 0.75rem; color: {TEXT_TERTIARY}; margin-top: 3px;'>FinHack 2026 · Case 4</div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio("Navigation", [
        "Overview",
        "Model Performance",
        "Sentiment Explorer",
        "Spillover Analysis",
        "Live Demo",
        "Data Pipeline",
    ], label_visibility="collapsed")

    st.markdown(f"""
    <div style='margin-top: 32px; padding-top: 20px; border-top: 1px solid {SEPARATOR};'>
        <div style='font-size: 0.72rem; color: {TEXT_QUATERNARY}; line-height: 1.6;'>
            UTD JSOM FinHack 2026<br>
            8 tickers · 64 events · 39 features<br>
            Logistic Regression · VADER NLP
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Helper: page header ────────────────────────────────────────────────────────
def page_header(eyebrow, title, subtitle=""):
    st.markdown(f"""
    <div style='margin-bottom: 36px;'>
        <div class='section-eyebrow'>{eyebrow}</div>
        <h1 style='font-size: 2rem; font-weight: 800; color: {TEXT_PRIMARY};
                   letter-spacing: -0.04em; margin: 0 0 6px 0; line-height: 1.1;'>{title}</h1>
        {"<p style='font-size: 0.95rem; color: " + TEXT_TERTIARY + "; margin: 0; line-height: 1.5;'>" + subtitle + "</p>" if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)

def section(eyebrow, title, subtitle=""):
    st.markdown(f"""
    <div style='margin: 36px 0 16px 0;'>
        <div class='section-eyebrow'>{eyebrow}</div>
        <div class='section-heading'>{title}</div>
        {"<div class='section-sub'>" + subtitle + "</div>" if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "Overview":
    page_header(
        "FINHACK 2026 · CASE 4",
        "AI Hype Decoded",
        "Predicting post-earnings stock direction using multi-source AI sentiment and cross-company spillover signals."
    )

    # ── KPIs ──────────────────────────────────────────────────────────────────
    kpis = [
        ("📅", "64", "Earnings Events",    "8 companies × 8 quarters",          APPLE_BLUE),
        ("🧠", "39", "Features Built",     "Price · Sentiment · Spillover",      APPLE_PURPLE),
        ("🎯", "56.2%", "Best Accuracy",   "Enhanced model on test set",         APPLE_GREEN),
        ("📊", "0.792", "ROC-AUC",         "Enhanced vs 0.667 baseline",         APPLE_YELLOW),
        ("📰", "1,229","News Articles",     "Collected across all 64 events",     APPLE_TEAL),
    ]
    cols = st.columns(5)
    for col, (icon, val, label, sub, color) in zip(cols, kpis):
        col.markdown(f"""
        <div class='kpi-card'>
            <span class='kpi-icon'>{icon}</span>
            <div class='kpi-label'>{label}</div>
            <div class='kpi-value' style='color:{color};'>{val}</div>
            <div class='kpi-sub'>{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)

    # ── Two-column layout ──────────────────────────────────────────────────────
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        section("CASE OBJECTIVE", "What We Built", "")
        objs = [
            ("🎯", "Post-Earnings Direction Prediction",
             "Binary classification — predict if 5-day return is positive or negative"),
            ("💬", "Multi-Source Sentiment Engineering",
             "Company-level VADER scores from news, earnings transcripts, and peer coverage"),
            ("🔗", "Cross-Company Spillover Features",
             "Tier-1 AI sentiment (NVDA, MSFT, GOOGL) used to predict Tier-2 stock moves"),
            ("🧪", "Ablation Study",
             "Baseline (price only) vs Enhanced (+ sentiment + spillover) comparison"),
            ("🛡️", "Leakage-Safe Validation",
             "Chronological train/test split — no future information leaks into training"),
        ]
        st.markdown(f"<div class='apple-card' style='padding: 8px 24px;'>", unsafe_allow_html=True)
        for icon, title, desc in objs:
            st.markdown(f"""
            <div class='obj-row'>
                <div class='obj-icon'>{icon}</div>
                <div>
                    <div class='obj-title'>{title}</div>
                    <div class='obj-desc'>{desc}</div>
                </div>
            </div>""", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        section("STOCK UNIVERSE", "8 AI Companies", "")
        tag_style = {
            "chipmaker":     (f"background:rgba(10,132,255,0.15); color:{APPLE_BLUE};"),
            "cloud":         (f"background:rgba(48,209,88,0.15);  color:{APPLE_GREEN};"),
            "platform":      (f"background:rgba(191,90,242,0.15); color:{APPLE_PURPLE};"),
            "enterprise_ai": (f"background:rgba(255,159,10,0.15); color:{APPLE_ORANGE};"),
        }
        for _, row in universe.iterrows():
            style = tag_style.get(row["group_tag"], "")
            st.markdown(f"""
            <div class='ticker-row'>
                <div>
                    <div class='ticker-symbol'>{row['ticker']}</div>
                    <div class='ticker-name'>{row['company_name']}</div>
                </div>
                <span class='group-pill' style='{style}'>{row['group_tag']}</span>
            </div>""", unsafe_allow_html=True)

    # ── Return distribution ────────────────────────────────────────────────────
    section("DISTRIBUTION", "Post-Earnings Return", "5-trading-day return after each earnings announcement")

    ok = model_ds[model_ds["data_status"] == "ok"].copy()
    ok["direction"] = ok["label_5d_up"].map({1: "Positive ▲", 0: "Negative ▼"})

    fig = go.Figure()
    for direction, color, opacity in [("Positive ▲", APPLE_GREEN, 0.9), ("Negative ▼", APPLE_RED, 0.9)]:
        sub = ok[ok["direction"] == direction]
        fig.add_trace(go.Histogram(
            x=sub["post_return"], name=direction,
            nbinsx=18, marker_color=color, opacity=opacity,
            hovertemplate="%{x:.1%}<extra>" + direction + "</extra>",
        ))
    S(fig, height=260, barmode="overlay", bargap=0.04)
    fig.add_vline(x=0, line_color=TEXT_QUATERNARY, line_dash="dot", line_width=1)
    st.markdown("<div class='apple-card' style='padding:20px 20px 8px 20px;'>", unsafe_allow_html=True)
    st.plotly_chart(fig, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODEL PERFORMANCE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Model Performance":
    page_header(
        "EVALUATION",
        "Model Performance",
        "Comparing baseline price-only model against sentiment-enhanced model using time-aware validation."
    )

    name_map = {
        "baseline":               "Baseline",
        "baseline_plus_company":  "Baseline + Sentiment",
        "enhanced":               "Enhanced + Spillover",
    }
    model_cmp["label"] = model_cmp["model_name"].map(name_map)
    base = model_cmp[model_cmp["model_name"] == "baseline"].iloc[0]
    enh  = model_cmp[model_cmp["model_name"] == "enhanced"].iloc[0]

    # ── Delta KPIs ────────────────────────────────────────────────────────────
    metrics = [
        ("accuracy",  "Accuracy",   "Test-set prediction rate"),
        ("f1",        "F1 Score",   "Harmonic mean of precision/recall"),
        ("roc_auc",   "ROC-AUC",    "Area under the ROC curve"),
        ("precision", "Precision",  "Correct positive predictions"),
        ("recall",    "Recall",     "Coverage of true positives"),
    ]
    cols = st.columns(5)
    for col, (m, label, desc) in zip(cols, metrics):
        delta = enh[m] - base[m]
        color = APPLE_GREEN if delta >= 0 else APPLE_RED
        arrow = "▲" if delta >= 0 else "▼"
        col.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-label'>{label}</div>
            <div class='kpi-value' style='color:{color};'>{enh[m]:.3f}</div>
            <div class='kpi-sub'>{desc}</div>
            <div style='margin-top:8px;' class='{"delta-up" if delta >= 0 else "delta-down"}'>{arrow} {abs(delta):.3f} vs baseline</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    # ── Bar comparison chart ───────────────────────────────────────────────────
    section("COMPARISON", "All Models vs All Metrics", "")
    metric_labels = ["Accuracy", "F1", "ROC-AUC", "Precision", "Recall"]
    metric_keys   = ["accuracy", "f1", "roc_auc", "precision", "recall"]
    palette = [APPLE_BLUE, APPLE_PURPLE, APPLE_GREEN]

    fig2 = go.Figure()
    for i, row in model_cmp.iterrows():
        fig2.add_trace(go.Bar(
            name=row["label"],
            x=metric_labels,
            y=[row[k] for k in metric_keys],
            marker=dict(color=palette[i % 3], opacity=0.9,
                        line=dict(width=0)),
            text=[f"{row[k]:.3f}" for k in metric_keys],
            textposition="outside",
            textfont=dict(size=11, color=TEXT_SECONDARY),
        ))
    S(fig2, height=360, barmode="group", bargap=0.18, bargroupgap=0.06,
      legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center", bgcolor="rgba(0,0,0,0)"))
    fig2.update_xaxes(gridcolor="rgba(0,0,0,0)")
    fig2.update_yaxes(range=[0, 1.12], tickformat=".0%")
    st.markdown("<div class='apple-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig2, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Feature importance ────────────────────────────────────────────────────
    section("ENHANCED MODEL", "Feature Importance", "Logistic regression coefficient magnitudes — top 15 features")

    cat_map = {
        "sector_ret": ("Price & Market", APPLE_BLUE),
        "ret_pre":    ("Price & Market", APPLE_BLUE),
        "market_ret": ("Price & Market", APPLE_BLUE),
        "vol_pre":    ("Price & Market", APPLE_BLUE),
        "volume":     ("Price & Market", APPLE_BLUE),
        "spillover":  ("Spillover Sentiment", APPLE_PURPLE),
        "company":    ("Company Sentiment", APPLE_GREEN),
        "peer":       ("Peer Sentiment", APPLE_YELLOW),
        "reg":        ("Regulatory", APPLE_ORANGE),
        "event":      ("Event Sentiment", APPLE_TEAL),
        "signal":     ("Conflict / Hype", APPLE_RED),
        "hype":       ("Conflict / Hype", APPLE_RED),
        "sentiment":  ("Conflict / Hype", APPLE_RED),
    }

    def categorize(name):
        for k, v in cat_map.items():
            if k in name:
                return v
        return ("Other", TEXT_TERTIARY)

    fi = feat_imp.head(15).copy()
    fi["cat"], fi["color"] = zip(*fi["feature_name"].apply(categorize))
    fi_sorted = fi.sort_values("abs_coefficient")

    fig3 = go.Figure()
    for cat in fi_sorted["cat"].unique():
        sub = fi_sorted[fi_sorted["cat"] == cat]
        color = sub["color"].iloc[0]
        fig3.add_trace(go.Bar(
            x=sub["abs_coefficient"],
            y=sub["feature_name"],
            orientation="h",
            name=cat,
            marker=dict(color=color, opacity=0.9, line=dict(width=0)),
            text=sub["abs_coefficient"].map("{:.3f}".format),
            textposition="outside",
            textfont=dict(size=10, color=TEXT_TERTIARY),
        ))
    S(fig3, height=480)
    fig3.update_layout(
        barmode="stack", height=480,
        xaxis=dict(gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)",
                   title=dict(text="Coefficient Magnitude", font=dict(color=TEXT_TERTIARY, size=11))),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=11, color=TEXT_SECONDARY)),
        legend=dict(orientation="h", y=-0.12, x=0, bgcolor="rgba(0,0,0,0)",
                    font=dict(size=11)),
        margin=dict(l=0, r=60, t=16, b=0),
    )
    st.markdown("<div class='apple-card'>", unsafe_allow_html=True)
    st.plotly_chart(fig3, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SENTIMENT EXPLORER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Sentiment Explorer":
    page_header(
        "NLP ANALYSIS",
        "Sentiment Explorer",
        "Browse VADER sentiment scores across all events, tickers, and time periods."
    )

    merged = model_ds[[
        "event_id","ticker","earnings_date","label_5d_up","post_return",
        "company_sent_mean","spillover_sent_mean_overall",
        "company_ai_keyword_count","spillover_ai_keyword_count",
        "company_sent_last3d_mean","company_sent_std"
    ]].copy()
    merged["earnings_date"] = pd.to_datetime(merged["earnings_date"])
    merged["direction"] = merged["label_5d_up"].map({1:"Up ▲", 0:"Down ▼"})

    col_f, _ = st.columns([1, 3])
    with col_f:
        ticker_sel = st.selectbox("Filter by ticker", ["All"] + sorted(merged["ticker"].unique().tolist()))
    if ticker_sel != "All":
        merged = merged[merged["ticker"] == ticker_sel]

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── Scatter: sentiment vs return ──────────────────────────────────────────
    col_a, col_b = st.columns(2, gap="medium")

    with col_a:
        section("COMPANY SIGNAL", "Sentiment vs Return", "")
        fig_s = go.Figure()
        for direction, color, symbol in [("Up ▲", APPLE_GREEN, "circle"), ("Down ▼", APPLE_RED, "circle")]:
            sub = merged[merged["direction"] == direction]
            fig_s.add_trace(go.Scatter(
                x=sub["company_sent_mean"], y=sub["post_return"],
                mode="markers",
                name=direction,
                marker=dict(color=color, size=9, opacity=0.8,
                            line=dict(width=0.5, color="rgba(255,255,255,0.2)")),
                text=sub["event_id"],
                hovertemplate="<b>%{text}</b><br>Sentiment: %{x:.3f}<br>Return: %{y:.2%}<extra></extra>",
            ))
        fig_s.add_hline(y=0, line_dash="dot", line_color=TEXT_QUATERNARY, line_width=1)
        fig_s.add_vline(x=0, line_dash="dot", line_color=TEXT_QUATERNARY, line_width=1)
        S(fig_s, height=300)
        fig_s.update_layout(
            xaxis=dict(title=dict(text="VADER Compound", font=dict(size=11, color=TEXT_TERTIARY)),
                       gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
            yaxis=dict(title=dict(text="5-Day Return", font=dict(size=11, color=TEXT_TERTIARY)),
                       tickformat=".0%", gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
            legend=dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)"),
        )
        st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
        st.plotly_chart(fig_s, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_b:
        section("AI KEYWORDS", "Keyword Count vs Return", "")
        fig_k = go.Figure()
        for direction, color in [("Up ▲", APPLE_GREEN), ("Down ▼", APPLE_RED)]:
            sub = merged[merged["direction"] == direction]
            fig_k.add_trace(go.Scatter(
                x=sub["company_ai_keyword_count"], y=sub["post_return"],
                mode="markers",
                name=direction,
                marker=dict(color=color, size=9, opacity=0.8,
                            line=dict(width=0.5, color="rgba(255,255,255,0.2)")),
                text=sub["event_id"],
                hovertemplate="<b>%{text}</b><br>AI Keywords: %{x}<br>Return: %{y:.2%}<extra></extra>",
            ))
        fig_k.add_hline(y=0, line_dash="dot", line_color=TEXT_QUATERNARY, line_width=1)
        S(fig_k, height=300)
        fig_k.update_layout(
            xaxis=dict(title=dict(text="AI Keyword Count", font=dict(size=11, color=TEXT_TERTIARY)),
                       gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
            yaxis=dict(title=dict(text="5-Day Return", font=dict(size=11, color=TEXT_TERTIARY)),
                       tickformat=".0%", gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
            legend=dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)"),
        )
        st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
        st.plotly_chart(fig_k, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Line chart: sentiment over time ───────────────────────────────────────
    section("TIME SERIES", "Sentiment Over Time", "Company-level VADER score across all earnings windows")

    all_s = model_ds[["ticker","earnings_date","company_sent_mean","label_5d_up"]].copy()
    all_s["earnings_date"] = pd.to_datetime(all_s["earnings_date"])
    all_s = all_s.sort_values("earnings_date")

    ticker_colors = {
        "NVDA": APPLE_GREEN, "MSFT": APPLE_BLUE, "GOOGL": APPLE_YELLOW,
        "AMZN": APPLE_ORANGE, "META": APPLE_PURPLE, "AMD": APPLE_RED,
        "CRM": APPLE_TEAL, "PLTR": "#FF6B6B",
    }
    fig_t = go.Figure()
    for ticker in all_s["ticker"].unique():
        sub = all_s[all_s["ticker"] == ticker]
        color = ticker_colors.get(ticker, TEXT_TERTIARY)
        fig_t.add_trace(go.Scatter(
            x=sub["earnings_date"], y=sub["company_sent_mean"],
            mode="lines+markers",
            name=ticker,
            line=dict(color=color, width=2),
            marker=dict(size=7, color=color,
                        line=dict(width=1.5, color=BG_PRIMARY)),
            hovertemplate=f"<b>{ticker}</b><br>%{{x|%b %Y}}<br>Sentiment: %{{y:.3f}}<extra></extra>",
        ))
    fig_t.add_hline(y=0, line_dash="dot", line_color=TEXT_QUATERNARY, line_width=1)
    S(fig_t, height=300)
    fig_t.update_layout(
        xaxis=dict(gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
        yaxis=dict(gridcolor=SEPARATOR, title=dict(text="VADER Compound", font=dict(size=11, color=TEXT_TERTIARY)),
                   zerolinecolor="rgba(0,0,0,0)"),
        legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center", bgcolor="rgba(0,0,0,0)"),
    )
    st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
    st.plotly_chart(fig_t, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Heatmap ───────────────────────────────────────────────────────────────
    section("HEATMAP", "Sentiment by Ticker & Quarter", "Average VADER compound score per period")

    all_s["quarter"] = all_s["earnings_date"].dt.to_period("Q").astype(str)
    pivot = all_s.pivot_table(values="company_sent_mean", index="ticker", columns="quarter", aggfunc="mean")

    fig_h = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0, APPLE_RED], [0.5, BG_ELEVATED], [1, APPLE_GREEN]],
        zmid=0,
        zmin=-0.4, zmax=0.4,
        text=[[f"{v:.2f}" if pd.notna(v) else "" for v in row] for row in pivot.values],
        texttemplate="%{text}",
        textfont=dict(size=11, color=TEXT_PRIMARY),
        hovertemplate="<b>%{y}</b><br>%{x}<br>Sentiment: %{z:.3f}<extra></extra>",
        colorbar=dict(tickfont=dict(color=TEXT_TERTIARY), outlinewidth=0, thickness=12),
    ))
    S(fig_h, height=300)
    fig_h.update_layout(
        xaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=11, color=TEXT_SECONDARY)),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=11, color=TEXT_SECONDARY)),
    )
    st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
    st.plotly_chart(fig_h, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SPILLOVER ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Spillover Analysis":
    page_header(
        "CROSS-COMPANY SIGNAL",
        "Spillover Analysis",
        "Testing whether Tier-1 AI company sentiment predicts Tier-2 stock movements."
    )

    merged = model_ds[[
        "event_id","ticker","earnings_date","label_5d_up","post_return",
        "company_sent_mean","spillover_sent_mean_overall",
        "spillover_ai_keyword_count","sentiment_gap","signal_conflict_flag",
        "hype_vs_reality_flag"
    ]].copy()
    merged["direction"] = merged["label_5d_up"].map({1:"Up ▲", 0:"Down ▼"})

    # ── Quadrant scatter ──────────────────────────────────────────────────────
    section("SPILLOVER VS DIRECT", "Sentiment Quadrant", "Each point = one earnings event. Size = AI keyword volume in spillover news.")

    fig_q = go.Figure()
    for direction, color in [("Up ▲", APPLE_GREEN), ("Down ▼", APPLE_RED)]:
        sub = merged[merged["direction"] == direction]
        fig_q.add_trace(go.Scatter(
            x=sub["company_sent_mean"],
            y=sub["spillover_sent_mean_overall"],
            mode="markers",
            name=direction,
            marker=dict(
                color=color, opacity=0.85,
                size=8 + sub["spillover_ai_keyword_count"] / 6,
                line=dict(width=0.5, color="rgba(255,255,255,0.15)"),
                sizemode="diameter",
            ),
            text=sub["event_id"],
            hovertemplate="<b>%{text}</b><br>Company: %{x:.3f}<br>Spillover: %{y:.3f}<extra></extra>",
        ))

    for txt, ax, ay in [
        ("Positive Spillover\nNegative Company", 0.28, -0.28),
        ("Both Positive", 0.28, 0.28),
        ("Both Negative", -0.28, -0.28),
        ("Negative Spillover\nPositive Company", -0.28, 0.28),
    ]:
        fig_q.add_annotation(
            x=ax, y=ay, text=txt, showarrow=False,
            font=dict(color=TEXT_QUATERNARY, size=9, family="system-ui"),
            align="center"
        )

    fig_q.add_hline(y=0, line_dash="dot", line_color=SEPARATOR, line_width=1)
    fig_q.add_vline(x=0, line_dash="dot", line_color=SEPARATOR, line_width=1)
    S(fig_q, height=380)
    fig_q.update_layout(
        xaxis=dict(title=dict(text="Company Sentiment (VADER)", font=dict(size=11, color=TEXT_TERTIARY)),
                   gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
        yaxis=dict(title=dict(text="Spillover Sentiment (Tier-1 AI)", font=dict(size=11, color=TEXT_TERTIARY)),
                   gridcolor=SEPARATOR, zerolinecolor="rgba(0,0,0,0)"),
        legend=dict(orientation="h", y=1.06, bgcolor="rgba(0,0,0,0)"),
    )
    st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
    st.plotly_chart(fig_q, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2, gap="medium")

    with col_a:
        section("SIGNAL GAP", "Sentiment Gap Distribution", "")
        fig_g = go.Figure()
        for direction, color in [("Up ▲", APPLE_GREEN), ("Down ▼", APPLE_RED)]:
            sub = merged[merged["direction"] == direction]
            fig_g.add_trace(go.Histogram(
                x=sub["sentiment_gap"], name=direction,
                marker_color=color, opacity=0.75, nbinsx=16,
                hovertemplate="Gap: %{x:.2f}<br>Count: %{y}<extra>" + direction + "</extra>",
            ))
        fig_g.add_vline(x=0, line_dash="dot", line_color=TEXT_QUATERNARY, line_width=1)
        S(fig_g, height=280)
        fig_g.update_layout(
            xaxis=dict(title=dict(text="Spillover − Company Sentiment", font=dict(size=11, color=TEXT_TERTIARY)),
                       gridcolor=SEPARATOR),
            yaxis=dict(gridcolor=SEPARATOR),
            legend=dict(orientation="h", y=1.1, bgcolor="rgba(0,0,0,0)"),
        )
        st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
        st.plotly_chart(fig_g, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_b:
        section("CONFLICT SIGNAL", "Conflict Flag vs Outcome", "")
        cf = merged.groupby(["signal_conflict_flag", "label_5d_up"]).size().reset_index(name="n")
        cf["conflict"] = cf["signal_conflict_flag"].map({0: "No Conflict", 1: "Conflict Detected"})
        cf["direction"] = cf["label_5d_up"].map({1: "Up ▲", 0: "Down ▼"})

        fig_c = go.Figure()
        for direction, color in [("Up ▲", APPLE_GREEN), ("Down ▼", APPLE_RED)]:
            sub = cf[cf["direction"] == direction]
            fig_c.add_trace(go.Bar(
                x=sub["conflict"], y=sub["n"],
                name=direction, marker_color=color, opacity=0.9,
                hovertemplate="%{x}<br>Count: %{y}<extra>" + direction + "</extra>",
            ))
        S(fig_c, height=280)
        fig_c.update_layout(
            xaxis=dict(gridcolor="rgba(0,0,0,0)"),
            yaxis=dict(gridcolor=SEPARATOR, title=dict(text="Events", font=dict(size=11, color=TEXT_TERTIARY))),
            legend=dict(orientation="h", y=1.1, bgcolor="rgba(0,0,0,0)"),
            bargap=0.2, bargroupgap=0.05,
        )
        st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
        st.plotly_chart(fig_c, width="stretch")
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Ablation ──────────────────────────────────────────────────────────────
    section("ABLATION", "Does Spillover Help?", "Model performance as sentiment features are progressively added")

    abl = ablation.copy()
    abl["label"] = abl["model_name"].map({
        "baseline":              "Baseline\n(Price Only)",
        "baseline_plus_company": "Baseline +\nCompany Sentiment",
        "enhanced":              "Enhanced\n(+ Spillover)",
    })

    fig_ab = make_subplots(
        rows=1, cols=3,
        subplot_titles=["Accuracy", "F1 Score", "ROC-AUC"],
        shared_yaxes=False,
    )
    for i, metric in enumerate(["accuracy","f1","roc_auc"], 1):
        colors = [APPLE_BLUE, APPLE_PURPLE, APPLE_GREEN]
        fig_ab.add_trace(go.Bar(
            x=abl["label"], y=abl[metric],
            marker=dict(color=colors, opacity=0.9, line=dict(width=0)),
            text=abl[metric].map("{:.3f}".format),
            textposition="outside",
            textfont=dict(size=11, color=TEXT_SECONDARY),
            showlegend=False,
        ), row=1, col=i)
    fig_ab.update_layout(
        height=320,
        paper_bgcolor=PAPER_BG, plot_bgcolor=PLOT_BG,
        font=dict(family="system-ui, -apple-system", color=TEXT_TERTIARY, size=11),
        margin=dict(l=0, r=0, t=40, b=0),
        hoverlabel=dict(bgcolor=BG_TERTIARY, bordercolor=SEPARATOR,
                        font=dict(color=TEXT_PRIMARY, size=12)),
    )
    for i in range(1, 4):
        ax = f"yaxis{'' if i == 1 else i}"
        fig_ab.update_layout(**{ax: dict(range=[0, 1.1], gridcolor=SEPARATOR,
                                          tickformat=".0%", zerolinecolor="rgba(0,0,0,0)")})
        bx = f"xaxis{'' if i == 1 else i}"
        fig_ab.update_layout(**{bx: dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10))})
    for ann in fig_ab.layout.annotations:
        ann.font.color = TEXT_SECONDARY
        ann.font.size = 12

    st.markdown("<div class='apple-card' style='padding:16px'>", unsafe_allow_html=True)
    st.plotly_chart(fig_ab, width="stretch")
    st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# LIVE DEMO
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Live Demo":
    page_header(
        "CASE STUDY",
        "Live Demo",
        "Select any earnings event to inspect its sentiment window, headlines, and model signals."
    )

    event_ids = sorted(model_ds["event_id"].unique().tolist())
    default_idx = event_ids.index("AMZN_20260205") if "AMZN_20260205" in event_ids else 0

    col_sel, _ = st.columns([1.2, 2])
    with col_sel:
        selected = st.selectbox("Select earnings event", event_ids, index=default_idx)

    row = model_ds[model_ds["event_id"] == selected].iloc[0]
    is_up = row["label_5d_up"] == 1
    direction_color = APPLE_GREEN if is_up else APPLE_RED
    direction_text  = "▲ Positive" if is_up else "▼ Negative"

    # ── Event header ──────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class='event-card'>
        <div style='display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;'>
            <div>
                <div style='font-size:0.72rem; font-weight:600; color:{TEXT_TERTIARY};
                            text-transform:uppercase; letter-spacing:0.1em; margin-bottom:8px;'>
                    Earnings Event
                </div>
                <div style='font-size:1.7rem; font-weight:800; color:{TEXT_PRIMARY};
                            letter-spacing:-0.04em; line-height:1.1;'>
                    {row['ticker']} — {row['company_name']}
                </div>
                <div style='color:{TEXT_TERTIARY}; font-size:0.85rem; margin-top:8px;'>
                    Earnings date: <b style='color:{TEXT_SECONDARY};'>{row['earnings_date']}</b>
                    &nbsp;·&nbsp;
                    Sentiment window: <b style='color:{TEXT_SECONDARY};'>{row['sentiment_window_start']}</b> → <b style='color:{TEXT_SECONDARY};'>{row['earnings_date']}</b>
                </div>
            </div>
            <div style='text-align:right;'>
                <div style='font-size:2rem; font-weight:800; color:{direction_color};
                            letter-spacing:-0.04em;'>{direction_text}</div>
                <div style='color:{TEXT_TERTIARY}; font-size:0.88rem; margin-top:4px;'>
                    5-day return: <b style='color:{direction_color};'>{row['post_return']:+.2%}</b>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Gauge row ─────────────────────────────────────────────────────────────
    gauges = [
        ("Company Sentiment",   row["company_sent_mean"],             -0.5, 0.5, APPLE_BLUE),
        ("Spillover Sentiment", row["spillover_sent_mean_overall"],   -0.5, 0.5, APPLE_PURPLE),
        ("Sentiment Gap",       row["sentiment_gap"],                 -0.6, 0.6, APPLE_YELLOW),
        ("AI Keywords (Spill)", row["spillover_ai_keyword_count"],       0, 80,  APPLE_GREEN),
    ]
    g_cols = st.columns(4, gap="small")
    for col, (label, val, lo, hi, color) in zip(g_cols, gauges):
        gauge_fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=val,
            gauge=dict(
                axis=dict(range=[lo, hi], tickcolor=TEXT_QUATERNARY,
                          tickfont=dict(color=TEXT_QUATERNARY, size=9)),
                bar=dict(color=color, thickness=0.6),
                bgcolor="rgba(0,0,0,0)",
                borderwidth=0,
                steps=[
                    dict(range=[lo, 0], color=BG_TERTIARY),
                    dict(range=[0, hi], color=BG_TERTIARY),
                ],
                threshold=dict(line=dict(color=color, width=2), thickness=0.8, value=val),
            ),
            number=dict(font=dict(color=color, size=20, family="system-ui")),
        ))
        gauge_fig.update_layout(
            paper_bgcolor=BG_SECONDARY, height=180,
            margin=dict(l=20, r=20, t=36, b=0),
            font=dict(family="system-ui"),
            title=dict(
                text=f"<span style='font-size:11px; color:{TEXT_TERTIARY}; font-weight:500'>{label}</span>",
                font=dict(size=11, color=TEXT_TERTIARY),
                x=0.5,
            ),
        )
        col.markdown(f"<div class='apple-card' style='padding:0; overflow:hidden;'>", unsafe_allow_html=True)
        col.plotly_chart(gauge_fig, width="stretch")
        col.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Headlines ─────────────────────────────────────────────────────────────
    event_hl = headlines[headlines["event_id"] == selected] if selected in headlines["event_id"].values else pd.DataFrame()

    if not event_hl.empty:
        section("SENTIMENT EVIDENCE", "Headlines in Sentiment Window", "")
        col_d, col_s = st.columns(2, gap="medium")

        direct_hl   = event_hl[event_hl["category_group"] == "company_direct"]
        spill_hl    = event_hl[event_hl["category_group"] != "company_direct"]

        with col_d:
            st.markdown(f"<div style='font-size:0.73rem; font-weight:600; color:{TEXT_TERTIARY}; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:10px;'>Direct Headlines</div>", unsafe_allow_html=True)
            for _, h in direct_hl.iterrows():
                pill = ("s-pos" if h["sentiment_label"] == "positive"
                        else "s-neg" if h["sentiment_label"] == "negative" else "s-neu")
                st.markdown(f"""
                <div class='headline-card'>
                    <span class='{pill}'>{h['sentiment_label']}</span>
                    <span style='color:{TEXT_QUATERNARY}; font-size:0.73rem; margin-left:8px;'>{h['publish_date']}</span>
                    <div class='headline-title'>{h['title']}</div>
                    <div class='headline-meta'>Score: {h['sentiment_score']:.3f} · Confidence: {h['sentiment_confidence']:.2f}</div>
                </div>""", unsafe_allow_html=True)

        with col_s:
            st.markdown(f"<div style='font-size:0.73rem; font-weight:600; color:{TEXT_TERTIARY}; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:10px;'>Spillover Headlines</div>", unsafe_allow_html=True)
            for _, h in spill_hl.iterrows():
                pill = ("s-pos" if h["sentiment_label"] == "positive"
                        else "s-neg" if h["sentiment_label"] == "negative" else "s-neu")
                entity = h.get("entity_name", "")
                st.markdown(f"""
                <div class='headline-card'>
                    <span class='{pill}'>{h['sentiment_label']}</span>
                    <span style='color:{APPLE_PURPLE}; font-size:0.73rem; font-weight:600; margin-left:6px;'>{entity}</span>
                    <span style='color:{TEXT_QUATERNARY}; font-size:0.73rem; margin-left:6px;'>{h['publish_date']}</span>
                    <div class='headline-title'>{h['title']}</div>
                    <div class='headline-meta'>Score: {h['sentiment_score']:.3f} · Confidence: {h['sentiment_confidence']:.2f}</div>
                </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style='background:{BG_SECONDARY}; border:1px solid {SEPARATOR}; border-radius:16px;
                    padding:32px; text-align:center; color:{TEXT_TERTIARY}; font-size:0.9rem;'>
            No demo headlines stored for this event.<br>
            <span style='color:{TEXT_QUATERNARY}; font-size:0.8rem;'>Select AMZN_20260205 for a full example.</span>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# DATA PIPELINE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Data Pipeline":
    page_header(
        "ARCHITECTURE",
        "Data Pipeline",
        "16-step end-to-end pipeline from raw earnings data to model-ready features."
    )

    # ── Stats row ─────────────────────────────────────────────────────────────
    stats = [
        ("📅", "64",         "Total Events",    APPLE_BLUE),
        ("🔀", "48 / 16",    "Train / Test",    APPLE_GREEN),
        ("⚙️", "39",         "Model Features",  APPLE_PURPLE),
        ("📰", "1,229",      "News Articles",   APPLE_YELLOW),
    ]
    cols = st.columns(4)
    for col, (icon, val, label, color) in zip(cols, stats):
        col.markdown(f"""
        <div class='kpi-card'>
            <span class='kpi-icon'>{icon}</span>
            <div class='kpi-label'>{label}</div>
            <div class='kpi-value' style='color:{color};'>{val}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)

    # ── Pipeline steps ────────────────────────────────────────────────────────
    steps = [
        (APPLE_BLUE,   "1",  "Stock Universe",         "data/stock_universe.csv",
         "8 AI-relevant tickers locked across 4 group tags: chipmaker, cloud, platform, enterprise_ai"),
        (APPLE_PURPLE, "2",  "Earnings Pipeline",      "data/earnings_pipeline.py",
         "yfinance API · last 8 quarters per ticker · outputs earnings_events.csv (64 events)"),
        (APPLE_GREEN,  "3",  "Event Table",            "data/build_event_table.py",
         "Adds sentiment_window_start (−7 cal days), return_window_start/end using BDay offsets"),
        (APPLE_YELLOW, "4",  "Price Data",             "data/prices_daily.py",
         "Daily OHLCV for all tickers + SPY/QQQ from 2023–2026 · auto_adjust=False"),
        (APPLE_GREEN,  "5",  "Target Variable",        "data/generate_target_variable.py",
         "5-day forward return computed post-earnings · binary label (1=up, 0=down) · leakage-safe"),
        (APPLE_BLUE,   "6",  "Raw Text Collection",    "nlp_features/collect_raw_text_events.py",
         "Google News RSS + yfinance news · 1,229 articles across 64 events · direct + spillover sources"),
        (APPLE_PURPLE, "7",  "Text Cleaning",          "nlp_features/clean_text_events.py",
         "Deduplication · length filtering · source tagging (direct / peer / regulatory / event)"),
        (APPLE_RED,    "8",  "Sentiment Scoring",      "nlp_features/score_text_sentiment.py",
         "VADER compound scores per article · AI keyword counting · hype keyword counting"),
        (APPLE_GREEN,  "9",  "Company Features",       "nlp_features/build_company_sentiment_features.py",
         "Per event: mean, std, pos/neg counts, last-3d mean, source count, avg confidence"),
        (APPLE_PURPLE, "10", "Spillover Features",     "nlp_features/build_spillover_sentiment_features.py",
         "Tier-1 AI company sentiment aggregated as spillover signal for target company events"),
        (APPLE_YELLOW, "11", "Conflict Features",      "nlp_features/build_conflict_features.py",
         "sentiment_gap · abs_sentiment_gap · signal_conflict_flag · hype_vs_reality_flag"),
        (APPLE_BLUE,   "12", "Baseline Features",      "data/build_baseline_features.py",
         "Price momentum · volatility · volume ratio · market/sector returns (pre-event windows)"),
        (APPLE_GREEN,  "13", "Model Dataset",          "modeling_eval/prepare_model_dataset.py",
         "Merges all feature groups + target into model_dataset.csv · 64 rows × 57 columns"),
        (APPLE_YELLOW, "14", "Train / Test Split",     "modeling_eval/split_time_series.py",
         "Chronological split · train=48 events (Apr 2024–Sep 2025) · test=16 events (Oct 2025–Feb 2026)"),
        (APPLE_RED,    "15", "Train Models",           "modeling_eval/train_baseline_model.py + train_enhanced_model.py",
         "Logistic Regression with L2 · Baseline (6 features) vs Enhanced (39 features) · joblib serialised"),
        (APPLE_TEAL,   "16", "Evaluation & Charts",    "modeling_eval/make_evaluation_charts.py",
         "4 charts: feature importance · model comparison · prediction probabilities · sentiment vs return"),
    ]

    st.markdown(f"<div class='apple-card' style='padding: 8px 24px 16px 24px;'>", unsafe_allow_html=True)
    for color, num, title, file, desc in steps:
        st.markdown(f"""
        <div class='pipe-step'>
            <div class='pipe-num' style='background:rgba(0,0,0,0.3);
                        border: 1px solid {color}44; color:{color};'>{num}</div>
            <div>
                <div class='pipe-title'>{title}</div>
                <div class='pipe-file' style='color:{color};'>{file}</div>
                <div class='pipe-desc'>{desc}</div>
            </div>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
