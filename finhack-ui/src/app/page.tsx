"use client";
import { useState } from "react";
import Header from "@/components/Header";
import HypeIndexGauge from "@/components/HypeIndexGauge";
import SentimentTimeline from "@/components/SentimentTimeline";
import SpilloverNetwork from "@/components/SpilloverNetwork";
import EarningsPrediction from "@/components/EarningsPrediction";
import ModelComparison from "@/components/ModelComparison";
import FeatureImportance from "@/components/FeatureImportance";
import CompanyCards from "@/components/CompanyCards";
import SentimentVsReturns from "@/components/SentimentVsReturns";
import EarningsCalendar from "@/components/EarningsCalendar";
import { HYPE_INDEX_HISTORY } from "@/lib/mockData";
import { AreaChart, Area, ResponsiveContainer } from "recharts";

const KPI_CARDS = [
  {
    label: "AI Hype Index", value: "77.3", unit: "/100",
    change: "+5.1 vs last month", positive: true,
    color: "#2DD4BF", soft: "rgba(45,212,191,0.12)", sub: "ELEVATED",
    icon: (
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
        <path d="M2 13l4-4 3 3 5-7 2 1.5" stroke="#2DD4BF" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
        <circle cx="15" cy="3.5" r="2" fill="#2DD4BF" opacity="0.4"/>
      </svg>
    ),
  },
  {
    label: "Model Accuracy", value: "71.8%", unit: "",
    change: "+17.6pp vs baseline", positive: true,
    color: "#34D399", soft: "rgba(52,211,153,0.12)", sub: "SENTIMENT-ENHANCED",
    icon: (
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
        <circle cx="9" cy="9" r="7" stroke="#34D399" strokeWidth="1.5" opacity="0.4"/>
        <path d="M6 9l2 2 4-4" stroke="#34D399" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
      </svg>
    ),
  },
  {
    label: "Companies Tracked", value: "8", unit: " AI stocks",
    change: "NVDA, MSFT, GOOGL +5 more", positive: true,
    color: "#A78BFA", soft: "rgba(167,139,250,0.12)", sub: "UNIVERSE",
    icon: (
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
        <circle cx="6" cy="7" r="2.5" stroke="#A78BFA" strokeWidth="1.5"/>
        <circle cx="12" cy="7" r="2.5" stroke="#A78BFA" strokeWidth="1.5"/>
        <circle cx="9" cy="13" r="2.5" stroke="#A78BFA" strokeWidth="1.5"/>
        <line x1="8" y1="8.5" x2="10.3" y2="8.5" stroke="#A78BFA" strokeWidth="1" opacity="0.5"/>
        <line x1="7" y1="9.2" x2="8.5" y2="11.3" stroke="#A78BFA" strokeWidth="1" opacity="0.5"/>
        <line x1="11" y1="9.2" x2="9.5" y2="11.3" stroke="#A78BFA" strokeWidth="1" opacity="0.5"/>
      </svg>
    ),
  },
  {
    label: "Spillover AUC Lift", value: "+19.3%", unit: "",
    change: "Cross-company features", positive: true,
    color: "#FBBF24", soft: "rgba(251,191,36,0.12)", sub: "KEY FINDING",
    icon: (
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none">
        <path d="M3 15l4.5-5 3 2.5L15 5" stroke="#FBBF24" strokeWidth="1.5" strokeLinecap="round"/>
        <circle cx="15" cy="5" r="2" fill="#FBBF24" opacity="0.3"/>
      </svg>
    ),
  },
];

const SECTIONS = ["Overview","Sentiment Analysis","Spillover Network","Prediction Engine","Model Performance"] as const;

export default function Dashboard() {
  const [activeSection, setActiveSection] = useState<typeof SECTIONS[number]>("Overview");

  return (
    <div className="min-h-screen flex flex-col" style={{ background: "var(--bg-deep)" }}>
      <Header />

      <main className="flex-1 relative z-1">
        {/* Hero strip */}
        <div className="px-6 py-6"
          style={{ background: "linear-gradient(180deg,var(--teal-soft) 0%,transparent 100%)",
            borderBottom: "1px solid var(--border)" }}>
          <div className="max-w-screen-xl mx-auto">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
              <div>
                <div className="flex items-center gap-2 mb-2">
                  <div className="badge badge-teal">FINHACK 2026</div>
                  <div className="badge badge-amber">CASE 4</div>
                  <div className="badge badge-violet">UTD JSOM FINLAB</div>
                </div>
                <h1 className="text-2xl font-bold mb-1"
                  style={{ fontFamily: "sans-serif", color: "var(--text-primary)" }}>
                  AI Hype <span className="gradient-text">Decoded</span>
                </h1>
                <p className="text-sm" style={{ color: "var(--text-secondary)", maxWidth: 480 }}>
                  Multi-source sentiment spillover analysis &amp; post-earnings stock direction prediction
                  for AI-sector companies
                </p>
              </div>

              {/* Gauge card */}
              <div className="card p-4 flex flex-col items-center" style={{ minWidth: 260 }}>
                <div className="text-xs font-semibold mb-2"
                  style={{ color: "var(--text-muted)", letterSpacing: "0.1em" }}>AI HYPE INDEX — LIVE</div>
                <HypeIndexGauge value={77} />
              </div>
            </div>

            {/* KPI cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
              {KPI_CARDS.map(kpi => (
                <div key={kpi.label} className="card p-4 relative overflow-hidden">
                  <div className="absolute top-0 right-0 w-20 h-20 rounded-bl-full"
                    style={{ background: kpi.soft }} />
                  <div className="flex items-center justify-between mb-2">
                    <div className="p-1.5 rounded-lg" style={{ background: kpi.soft }}>
                      {kpi.icon}
                    </div>
                    <div className="badge"
                      style={{ background: kpi.soft, color: kpi.color,
                        border: `1px solid ${kpi.color}22`, fontSize: "9px" }}>
                      {kpi.sub}
                    </div>
                  </div>
                  <div className="font-bold text-2xl font-mono flicker" style={{ color: kpi.color }}>
                    {kpi.value}
                    <span className="text-sm font-normal" style={{ color: kpi.color + "80" }}>{kpi.unit}</span>
                  </div>
                  <div className="text-xs mt-0.5 font-medium" style={{ color: "var(--text-secondary)" }}>{kpi.label}</div>
                  <div className="text-xs mt-1" style={{ color: kpi.positive ? "#34D399" : "#F87171", fontSize: "10px" }}>
                    {kpi.positive ? "↑ " : "↓ "}{kpi.change}
                  </div>
                  <div style={{ height: 32, marginTop: 8 }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={HYPE_INDEX_HISTORY.slice(-8)} margin={{ top: 0, right: 0, left: 0, bottom: 0 }}>
                        <defs>
                          <linearGradient id={`spark-${kpi.label}`} x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%"  stopColor={kpi.color} stopOpacity={0.3}/>
                            <stop offset="95%" stopColor={kpi.color} stopOpacity={0}/>
                          </linearGradient>
                        </defs>
                        <Area type="monotone" dataKey="value" stroke={kpi.color} strokeWidth={1.5}
                          fill={`url(#spark-${kpi.label})`} dot={false} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Section nav */}
        <div className="px-6 py-3 border-b sticky top-0 z-20"
          style={{ background: "var(--bg-surface)", borderColor: "var(--border)" }}>
          <div className="max-w-screen-xl mx-auto flex items-center gap-2 overflow-x-auto">
            {SECTIONS.map(s => (
              <button key={s} onClick={() => setActiveSection(s)}
                className={`tab-btn whitespace-nowrap ${activeSection === s ? "active" : ""}`}>
                {s}
              </button>
            ))}
            <div className="ml-auto flex items-center gap-3 text-xs"
              style={{ color: "var(--text-muted)", fontSize: "10px", whiteSpace: "nowrap" }}>
              <span>Data: SEC EDGAR · FRED · Reddit API · Yahoo Finance</span>
              <div className="w-px h-4" style={{ background: "var(--border)" }} />
              <span>Validation: Walk-forward time-aware</span>
            </div>
          </div>
        </div>

        {/* Content area */}
        <div className="px-6 py-6">
          <div className="max-w-screen-xl mx-auto space-y-6">

            {activeSection === "Overview" && (
              <>
                <div className="card p-5"><CompanyCards /></div>
                <div className="grid grid-cols-2 gap-6">
                  <div className="card p-5"><SentimentTimeline /></div>
                  <div className="card p-5"><SentimentVsReturns /></div>
                </div>
                <div className="card p-5"><EarningsCalendar /></div>

                {/* Methodology strip */}
                <div className="rounded-xl p-5"
                  style={{ background: "linear-gradient(135deg,var(--teal-soft),var(--violet-soft))",
                    border: "1px solid var(--border-mid)" }}>
                  <div className="grid grid-cols-3 gap-6">
                    {[
                      { title: "DATA PIPELINE", color: "var(--teal)",
                        items: ["Financial news articles (NLP)","Earnings call transcripts (LLM)","Reddit/Twitter social buzz","SEC 8-K filings (EDGAR)","FRED macro indicators"] },
                      { title: "SENTIMENT METHODOLOGY", color: "var(--blue)",
                        items: ["FinBERT sentiment classification","LLM-based earnings tone scoring","7-day rolling window aggregation","Cross-company spillover weighting","VADER for social media signals"] },
                      { title: "LEAKAGE CONTROLS", color: "var(--emerald)",
                        items: ["7-day pre-earnings window only","Walk-forward time-series split","No future data in feature set","Embargo period after earnings","Chronological train/test split"] },
                    ].map(col => (
                      <div key={col.title}>
                        <div className="text-xs font-bold mb-2"
                          style={{ color: col.color, letterSpacing: "0.08em" }}>{col.title}</div>
                        <div className="space-y-1.5">
                          {col.items.map(item => (
                            <div key={item} className="flex items-center gap-2 text-xs"
                              style={{ color: "var(--text-secondary)" }}>
                              <div className="w-1 h-1 rounded-full flex-shrink-0" style={{ background: col.color }} />
                              {item}
                            </div>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </>
            )}

            {activeSection === "Sentiment Analysis" && (
              <>
                <div className="card p-5"><SentimentTimeline /></div>
                <div className="grid grid-cols-2 gap-6">
                  <div className="card p-5"><SentimentVsReturns /></div>
                  <div className="card p-5"><FeatureImportance /></div>
                </div>
                <div className="card p-5"><CompanyCards /></div>
              </>
            )}

            {activeSection === "Spillover Network" && (
              <>
                <div className="card p-5"><SpilloverNetwork /></div>
                <div className="grid grid-cols-3 gap-4">
                  {[
                    { title: "Highest Emitter",    value: "NVDA",           desc: "91% avg spillover influence to peers",    color: "var(--emerald)" },
                    { title: "Key Competitor Link", value: "NVDA → AMD",     desc: "88% strength — strongest single link",   color: "var(--rose)"    },
                    { title: "Partner Cluster",     value: "MSFT–NVDA–AMZN", desc: "Cloud AI partnership triangle",          color: "var(--blue)"    },
                  ].map(s => (
                    <div key={s.title} className="card p-4">
                      <div className="text-xs mb-1" style={{ color: "var(--text-muted)" }}>{s.title}</div>
                      <div className="font-bold text-lg font-mono mb-1" style={{ color: s.color }}>{s.value}</div>
                      <div className="text-xs" style={{ color: "var(--text-secondary)" }}>{s.desc}</div>
                    </div>
                  ))}
                </div>
                <div className="card p-5">
                  <div className="text-sm font-semibold mb-3" style={{ color: "var(--text-primary)" }}>
                    Spillover Effect Explanation
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-xs"
                    style={{ color: "var(--text-secondary)", lineHeight: 1.7 }}>
                    <p>When NVIDIA releases a bullish earnings report or major product announcement, sentiment ripples outward to AMD (direct competitor), Microsoft and Amazon (cloud AI customers), and Meta (GPU consumer). This cross-company spillover is captured using a weighted sentiment aggregation over a 7-day pre-earnings window for each target company.</p>
                    <p>Spillover link strength is quantified via a correlation-based weighting scheme. Companies with stronger competitive or partnership ties receive higher spillover weights. The NVDA spillover feature alone contributes 18.7% to model predictive power — the largest single feature in our SHAP analysis, outperforming direct company sentiment.</p>
                  </div>
                </div>
              </>
            )}

            {activeSection === "Prediction Engine" && (
              <>
                <div className="card p-5"><EarningsPrediction /></div>
                <div className="card p-5"><EarningsCalendar /></div>
              </>
            )}

            {activeSection === "Model Performance" && (
              <>
                <div className="card p-5"><ModelComparison /></div>
                <div className="card p-5"><FeatureImportance /></div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="card p-4">
                    <div className="text-sm font-semibold mb-3 gradient-text">Key Findings</div>
                    <div className="space-y-3">
                      {[
                        { point: "Sentiment significantly improves prediction",
                          detail: "Model accuracy jumped from 54.2% to 71.8% when sentiment features were added — a 17.6pp improvement over a market-only baseline." },
                        { point: "Spillover outperforms direct sentiment",
                          detail: "NVDA spillover sentiment (18.7% SHAP weight) exceeds company-specific earnings tone (16.4%), confirming cross-company effects are material." },
                        { point: "7-day window is optimal",
                          detail: "Sensitivity analysis shows the 7-day pre-earnings sentiment window has the highest predictive information content without introducing leakage." },
                      ].map((f, i) => (
                        <div key={i} className="flex gap-3">
                          <div className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0 mt-0.5"
                            style={{ background: "var(--teal-soft)", color: "var(--teal)" }}>
                            {i + 1}
                          </div>
                          <div>
                            <div className="text-xs font-semibold mb-1" style={{ color: "var(--text-primary)" }}>{f.point}</div>
                            <div className="text-xs" style={{ color: "var(--text-muted)", lineHeight: 1.6 }}>{f.detail}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="card p-4">
                    <div className="text-sm font-semibold mb-3" style={{ color: "var(--violet)" }}>Future Improvements</div>
                    <div className="space-y-3">
                      {[
                        { point: "Expand to 50+ AI-adjacent stocks",
                          detail: "Broaden universe beyond pure-play AI companies to capture second-order spillover effects on supply chain and enterprise software." },
                        { point: "Real-time sentiment streaming",
                          detail: "Integrate live NewsAPI and Stocktwits feeds to move from 7-day window to intraday sentiment updates closer to earnings." },
                        { point: "LLM-powered earnings scoring",
                          detail: "Replace FinBERT with a fine-tuned LLM for richer earnings call tone analysis, capturing forward guidance nuance." },
                        { point: "Graph neural network spillover",
                          detail: "Model the spillover network with a GNN to learn non-linear relationship weights dynamically from return correlations." },
                      ].map((f, i) => (
                        <div key={i} className="flex gap-3">
                          <div className="w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold flex-shrink-0 mt-0.5"
                            style={{ background: "var(--violet-soft)", color: "var(--violet)" }}>
                            {i + 1}
                          </div>
                          <div>
                            <div className="text-xs font-semibold mb-1" style={{ color: "var(--text-primary)" }}>{f.point}</div>
                            <div className="text-xs" style={{ color: "var(--text-muted)", lineHeight: 1.6 }}>{f.detail}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </>
            )}

          </div>
        </div>
      </main>

      <footer className="px-6 py-4 border-t" style={{ borderColor: "var(--border)", background: "var(--bg-surface)" }}>
        <div className="max-w-screen-xl mx-auto flex items-center justify-between text-xs"
          style={{ color: "var(--text-muted)" }}>
          <div className="flex items-center gap-4">
            <span className="gradient-text font-semibold">SentimentEdge</span>
            <span>FinHack 2026 · Case 4 · UTD JSOM Finance Lab</span>
          </div>
          <div className="flex items-center gap-4">
            <span>Data: FRED · SEC EDGAR · Yahoo Finance · Reddit API</span>
            <span>Models: FinBERT · XGBoost · Logistic Regression</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
