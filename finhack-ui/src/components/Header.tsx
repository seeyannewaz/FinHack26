"use client";
import { useState, useEffect } from "react";
import { TICKER_DATA } from "@/lib/mockData";

export default function Header() {
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  const doubled = [...TICKER_DATA, ...TICKER_DATA];

  return (
    <header className="relative z-10">
      {/* Ticker tape */}
      <div className="overflow-hidden border-b" style={{ borderColor: "var(--border)", background: "var(--teal-soft)" }}>
        <div className="ticker-inner flex items-center gap-8 py-1.5 whitespace-nowrap" style={{ width: "max-content" }}>
          {doubled.map((item, i) => (
            <span key={i} className="flex items-center gap-2 text-xs font-mono">
              <span style={{ color: "var(--text-secondary)" }}>{item.ticker}</span>
              <span style={{ color: item.change.startsWith("+") ? "var(--emerald)" : item.change.startsWith("-") ? "var(--rose)" : "var(--teal)" }} className="font-semibold">
                {item.change}
              </span>
              <span style={{ color: "var(--border-mid)" }}>|</span>
            </span>
          ))}
        </div>
      </div>

      {/* Main nav */}
      <div className="flex items-center justify-between px-6 py-4 border-b"
        style={{ borderColor: "var(--border)", background: "var(--bg-surface)" }}>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2">
            <div className="relative w-8 h-8">
              <div className="absolute inset-0 rounded-lg" style={{ background: "linear-gradient(135deg,#2DD4BF,#60A5FA)", opacity: 0.18 }} />
              <div className="absolute inset-0 flex items-center justify-center">
                <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                  <path d="M3 14l4-4 3 3 4-5 3 2" stroke="#2DD4BF" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
                  <circle cx="16" cy="4" r="2" fill="#34D399"/>
                  <circle cx="3" cy="15" r="1.5" fill="#60A5FA" opacity="0.7"/>
                </svg>
              </div>
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight gradient-text" style={{ fontFamily: "Space Grotesk, sans-serif" }}>
                SentimentEdge
              </div>
              <div style={{ color: "var(--text-muted)", fontSize: "9px", letterSpacing: "0.1em" }}>
                AI HYPE DECODER v2.1
              </div>
            </div>
          </div>

          <div className="w-px h-8 mx-2" style={{ background: "var(--border)" }} />
          <div className="badge badge-teal">CASE 4</div>
          <div className="badge badge-violet ml-1" style={{ fontSize: "10px" }}>LIVE DEMO</div>
        </div>

        <nav className="hidden md:flex items-center gap-1">
          {["Overview", "Sentiment", "Spillover", "Predictions", "Model"].map((item, i) => (
            <button key={item} className="tab-btn text-xs"
              style={i === 0 ? { color: "var(--teal)", background: "var(--teal-soft)", borderColor: "rgba(45,212,191,.2)" } : {}}>
              {item}
            </button>
          ))}
        </nav>

        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full pulse-glow" style={{ background: "var(--emerald)" }} />
            <span className="text-xs font-mono" style={{ color: "var(--text-secondary)" }}>LIVE</span>
          </div>
          <div className="font-mono text-xs" style={{ color: "var(--text-muted)" }}>
            {time.toLocaleTimeString("en-US", { hour12: false })} EST
          </div>
          <div className="font-mono text-xs" style={{ color: "var(--text-muted)" }}>Apr 3, 2026</div>
        </div>
      </div>
    </header>
  );
}
