"use client";
import {
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  ReferenceLine, Legend, Area, ComposedChart, Line
} from "recharts";
import { SENTIMENT_TIMELINE } from "@/lib/mockData";

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="card p-3" style={{ minWidth: 180, border: "1px solid var(--border-mid)" }}>
      <div className="text-xs font-mono mb-2" style={{ color: "var(--text-muted)" }}>{label}</div>
      {payload.map((p: any) => (
        <div key={p.dataKey} className="flex items-center justify-between gap-4 text-xs mb-1">
          <span style={{ color: p.color }}>{p.name}</span>
          <span className="font-mono font-semibold" style={{ color: p.color }}>
            {(p.value * 100).toFixed(1)}%
          </span>
        </div>
      ))}
    </div>
  );
};

export default function SentimentTimeline() {
  const earningsEvents = SENTIMENT_TIMELINE.filter(d => d.earningsEvent);
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            Sentiment Trends — Pre-Earnings Window
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            7-day rolling sentiment scores, earnings events marked
          </p>
        </div>
        <div className="badge badge-teal text-xs">Oct '25 – Dec '25</div>
      </div>

      <div style={{ height: 260 }}>
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={SENTIMENT_TIMELINE} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="hypeGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%"  stopColor="#2DD4BF" stopOpacity={0.18}/>
                <stop offset="95%" stopColor="#2DD4BF" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis dataKey="date"
              tick={{ fill: "var(--text-muted)", fontSize: 10, fontFamily: "monospace" }}
              axisLine={{ stroke: "rgba(255,255,255,0.08)" }} tickLine={false}
              tickFormatter={v => v.slice(5)} />
            <YAxis
              tick={{ fill: "var(--text-muted)", fontSize: 10, fontFamily: "monospace" }}
              axisLine={false} tickLine={false}
              tickFormatter={v => `${(v * 100).toFixed(0)}%`} domain={[0.3, 1]} />
            <Tooltip content={<CustomTooltip />} />
            <Legend wrapperStyle={{ fontSize: 11, color: "var(--text-secondary)", paddingTop: 8 }} />

            {earningsEvents.map(e => (
              <ReferenceLine key={e.date} x={e.date}
                stroke="rgba(251,191,36,0.45)" strokeDasharray="4 2"
                label={{ value: `${e.earningsEvent} ER`, fill: "#FBBF24", fontSize: 9, fontFamily: "monospace", position: "insideTopLeft" }} />
            ))}

            <Area type="monotone" dataKey="hypeIndex" name="AI Hype Index"
              stroke="#2DD4BF" strokeWidth={2} fill="url(#hypeGrad)" dot={false} />
            <Line type="monotone" dataKey="nvda"  name="NVDA"  stroke="#34D399" strokeWidth={1.5} dot={false} />
            <Line type="monotone" dataKey="msft"  name="MSFT"  stroke="#A78BFA" strokeWidth={1.5} dot={false} />
            <Line type="monotone" dataKey="googl" name="GOOGL" stroke="#FBBF24" strokeWidth={1.5} dot={false} />
            <Line type="monotone" dataKey="meta"  name="META"  stroke="#F87171" strokeWidth={1.5} dot={false} strokeDasharray="4 2" />
          </ComposedChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-3 flex items-center gap-2 p-2 rounded-lg"
        style={{ background: "var(--amber-soft)", border: "1px solid rgba(251,191,36,.18)" }}>
        <svg width="12" height="12" viewBox="0 0 12 12" fill="none">
          <circle cx="6" cy="6" r="5" stroke="#FBBF24" strokeWidth="1.2"/>
          <path d="M6 4v3M6 8.5v.5" stroke="#FBBF24" strokeWidth="1.2" strokeLinecap="round"/>
        </svg>
        <span className="text-xs" style={{ color: "var(--amber)" }}>
          Vertical dashed lines mark earnings announcement dates — data is restricted to the 7-day pre-earnings window to prevent leakage
        </span>
      </div>
    </div>
  );
}
