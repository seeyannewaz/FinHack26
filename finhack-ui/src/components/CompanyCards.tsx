"use client";
import { AI_COMPANIES } from "@/lib/mockData";

const sentColor = (s: number) =>
  s >= 0.75 ? "#34D399" : s >= 0.65 ? "#2DD4BF" : s >= 0.5 ? "#FBBF24" : "#F87171";
const predColor = (p: string) =>
  p === "BULLISH" ? "#34D399" : p === "NEUTRAL" ? "#FBBF24" : "#F87171";
const predIcon  = (p: string) =>
  p === "BULLISH" ? "▲" : p === "NEUTRAL" ? "◆" : "▼";

export default function CompanyCards() {
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            AI Company Sentiment Heatmap
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            Direct + spillover scores per company — pre-earnings window
          </p>
        </div>
        <div className="text-xs font-mono" style={{ color: "var(--text-muted)" }}>Updated: Apr 3, 2026</div>
      </div>

      <div className="grid grid-cols-4 gap-3">
        {AI_COMPANIES.map(company => {
          const sc = sentColor(company.sentimentScore);
          const pc = predColor(company.prediction);
          return (
            <div key={company.ticker} className="card p-3 cursor-pointer transition-all">
              <div className="flex items-center justify-between mb-2">
                <div>
                  <div className="font-bold font-mono text-sm" style={{ color: sc }}>{company.ticker}</div>
                  <div className="text-xs" style={{ color: "var(--text-muted)", fontSize: "10px" }}>{company.sector}</div>
                </div>
                <div className="text-lg" style={{ color: pc }}>{predIcon(company.prediction)}</div>
              </div>

              {/* Direct sentiment bar */}
              <div className="mb-2.5">
                <div className="flex items-center justify-between text-xs mb-1">
                  <span style={{ color: "var(--text-muted)", fontSize: "10px" }}>Direct Sentiment</span>
                  <span className="font-mono font-bold" style={{ color: sc, fontSize: "11px" }}>
                    {(company.sentimentScore * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="h-1.5 rounded-full" style={{ background: "rgba(255,255,255,0.05)" }}>
                  <div className="h-full rounded-full"
                    style={{ width: `${company.sentimentScore * 100}%`, background: sc, opacity: 0.75 }} />
                </div>
              </div>

              {/* Spillover bar */}
              <div className="mb-2.5">
                <div className="flex items-center justify-between text-xs mb-1">
                  <span style={{ color: "var(--text-muted)", fontSize: "10px" }}>Spillover Score</span>
                  <span className="font-mono font-bold" style={{ color: "var(--violet)", fontSize: "11px" }}>
                    {(company.spilloverStrength * 100).toFixed(0)}%
                  </span>
                </div>
                <div className="h-1.5 rounded-full" style={{ background: "rgba(255,255,255,0.05)" }}>
                  <div className="h-full rounded-full"
                    style={{ width: `${company.spilloverStrength * 100}%`, background: "var(--violet)", opacity: 0.7 }} />
                </div>
              </div>

              <div className="flex items-center justify-between pt-2"
                style={{ borderTop: "1px solid rgba(255,255,255,0.04)" }}>
                <div className="text-center">
                  <div className="text-xs font-mono font-bold" style={{ color: pc }}>
                    {company.postEarningsReturn > 0 ? "+" : ""}{company.postEarningsReturn}%
                  </div>
                  <div style={{ color: "var(--text-muted)", fontSize: "9px" }}>5d return</div>
                </div>
                <div className="text-center">
                  <div className="text-xs font-mono font-bold" style={{ color: sc }}>
                    {company.confidence}%
                  </div>
                  <div style={{ color: "var(--text-muted)", fontSize: "9px" }}>confidence</div>
                </div>
                <div className="badge"
                  style={{ background: pc + "12", color: pc, border: `1px solid ${pc}25`, fontSize: "9px", padding: "2px 6px" }}>
                  {company.prediction}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
