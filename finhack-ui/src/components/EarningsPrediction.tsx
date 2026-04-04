"use client";
import { useState } from "react";
import { AI_COMPANIES } from "@/lib/mockData";

const predColor = (p: string) => p === "BULLISH" ? "#34D399" : p === "NEUTRAL" ? "#FBBF24" : "#F87171";
const predIcon  = (p: string) => p === "BULLISH" ? "▲" : p === "BEARISH" ? "▼" : "◆";

export default function EarningsPrediction() {
  const [selected, setSelected] = useState(AI_COMPANIES[0]);
  const [animating, setAnimating] = useState(false);

  const handleSelect = (c: typeof AI_COMPANIES[0]) => {
    setAnimating(true);
    setTimeout(() => { setSelected(c); setAnimating(false); }, 180);
  };

  const pc = predColor(selected.prediction);

  const signals = [
    { label: "Direct Sentiment Score",  value: selected.sentimentScore,           weight: 0.164, type: "direct" },
    { label: "Spillover Influence",      value: selected.spilloverStrength,         weight: 0.187, type: "spillover" },
    { label: "7-Day Sentiment Δ",        value: selected.sentimentScore * 0.9 + 0.05, weight: 0.143, type: "direct" },
    { label: "Reddit / Twitter Buzz",    value: selected.sentimentScore * 1.05,    weight: 0.118, type: "spillover" },
    { label: "Sector Hype Index",        value: 0.77,                               weight: 0.097, type: "spillover" },
  ];

  const combined = signals.reduce((a, s) => a + s.value * s.weight, 0) /
    signals.reduce((a, s) => a + s.weight, 0);

  const signalColor = (type: string) => type === "direct" ? "var(--blue)" : "var(--violet)";

  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            Post-Earnings Prediction Engine
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            5-day post-earnings return direction forecast
          </p>
        </div>
        <div className="badge badge-amber text-xs">Time-Aware Validation</div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {/* Company selector */}
        <div>
          <div className="text-xs font-semibold mb-2" style={{ color: "var(--text-muted)", letterSpacing: "0.08em" }}>
            SELECT COMPANY
          </div>
          <div className="space-y-1.5">
            {AI_COMPANIES.map(c => (
              <button key={c.ticker} onClick={() => handleSelect(c)}
                className="w-full flex items-center justify-between p-2.5 rounded-lg transition-all text-left"
                style={{
                  background: selected.ticker === c.ticker ? "var(--teal-soft)" : "rgba(255,255,255,0.02)",
                  border: `1px solid ${selected.ticker === c.ticker ? "var(--border-mid)" : "rgba(255,255,255,0.06)"}`,
                }}>
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs"
                    style={{ color: selected.ticker === c.ticker ? "var(--teal)" : "var(--text-secondary)" }}>
                    {c.ticker}
                  </span>
                  <span style={{ color: "var(--text-muted)", fontSize: "10px" }}>{c.sector}</span>
                </div>
                <span className="text-xs font-mono font-bold" style={{ color: predColor(c.prediction) }}>
                  {predIcon(c.prediction)}
                </span>
              </button>
            ))}
          </div>
        </div>

        {/* Prediction detail */}
        <div className="col-span-2 space-y-3">
          <div className="rounded-xl p-4 relative overflow-hidden"
            style={{ background: `linear-gradient(135deg,${pc}08,${pc}03)`,
              border: `1px solid ${pc}30`, opacity: animating ? 0 : 1, transition: "opacity 0.18s" }}>
            <div className="absolute top-0 right-0 w-32 h-32 rounded-bl-full" style={{ background: `${pc}05` }} />

            <div className="flex items-center justify-between mb-4">
              <div>
                <div className="text-2xl font-bold font-mono" style={{ color: pc }}>{selected.ticker}</div>
                <div className="text-xs" style={{ color: "var(--text-muted)" }}>{selected.name} · {selected.sector}</div>
              </div>
              <div className="text-right">
                <div className="text-3xl font-bold" style={{ color: pc }}>{predIcon(selected.prediction)}</div>
                <div className="text-sm font-bold" style={{ color: pc }}>{selected.prediction}</div>
              </div>
            </div>

            {/* Confidence bar */}
            <div className="mb-4">
              <div className="flex items-center justify-between text-xs mb-1.5">
                <span style={{ color: "var(--text-muted)" }}>Model Confidence</span>
                <span className="font-mono font-bold" style={{ color: pc }}>{selected.confidence}%</span>
              </div>
              <div className="h-2 rounded-full" style={{ background: "rgba(255,255,255,0.06)" }}>
                <div className="h-full rounded-full transition-all duration-700"
                  style={{ width: `${selected.confidence}%`,
                    background: `linear-gradient(90deg,${pc}80,${pc})`,
                    boxShadow: `0 0 8px ${pc}40` }} />
              </div>
              <div className="flex justify-between text-xs mt-1"
                style={{ color: "var(--text-muted)", fontSize: "9px" }}>
                <span>0%</span>
                <span style={{ color: "var(--amber)" }}>50% (random)</span>
                <span>100%</span>
              </div>
            </div>

            <div className="grid grid-cols-3 gap-3">
              {[
                { label: "Actual Return", val: `${selected.postEarningsReturn > 0 ? "+" : ""}${selected.postEarningsReturn}%`, sub: "5-day post-ER", c: pc },
                { label: "Sentiment",    val: `${(selected.sentimentScore * 100).toFixed(0)}%`,   sub: "7-day window", c: "var(--teal)" },
                { label: "Spillover",    val: `${(selected.spilloverStrength * 100).toFixed(0)}%`, sub: "influence score", c: "var(--violet)" },
              ].map(s => (
                <div key={s.label} className="rounded-lg p-2.5" style={{ background: "rgba(0,0,0,0.2)" }}>
                  <div className="text-xs mb-1" style={{ color: "var(--text-muted)", fontSize: "10px" }}>{s.label}</div>
                  <div className="font-mono font-bold text-sm" style={{ color: s.c }}>{s.val}</div>
                  <div className="text-xs" style={{ color: "var(--text-muted)", fontSize: "9px" }}>{s.sub}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Signal decomposition */}
          <div className="card p-3">
            <div className="text-xs font-semibold mb-3"
              style={{ color: "var(--text-muted)", letterSpacing: "0.08em" }}>SIGNAL DECOMPOSITION</div>
            <div className="space-y-2">
              {signals.map(s => (
                <div key={s.label} className="flex items-center gap-3">
                  <div className="flex-1">
                    <div className="flex items-center justify-between mb-1">
                      <div className="flex items-center gap-1.5">
                        <div className="w-1.5 h-1.5 rounded-full" style={{ background: signalColor(s.type) }} />
                        <span className="text-xs" style={{ color: "var(--text-secondary)", fontSize: "11px" }}>{s.label}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-mono" style={{ color: "var(--text-muted)", fontSize: "10px" }}>
                          w={s.weight.toFixed(3)}
                        </span>
                        <span className="text-xs font-mono font-bold"
                          style={{ color: s.value >= 0.65 ? "var(--emerald)" : s.value >= 0.5 ? "var(--teal)" : "var(--rose)" }}>
                          {(s.value * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                    <div className="h-1.5 rounded-full" style={{ background: "rgba(255,255,255,0.05)" }}>
                      <div className="h-full rounded-full"
                        style={{ width: `${s.value * 100}%`, background: signalColor(s.type), opacity: 0.7,
                          transition: "width 0.5s ease" }} />
                    </div>
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-3 pt-3 flex items-center justify-between"
              style={{ borderTop: "1px solid rgba(255,255,255,0.05)" }}>
              <span className="text-xs" style={{ color: "var(--text-muted)" }}>Combined Score</span>
              <span className="font-mono font-bold text-sm" style={{ color: "var(--teal)" }}>
                {(combined * 100).toFixed(1)}%
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
