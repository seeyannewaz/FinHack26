"use client";
import {
  ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine, Cell,
} from "recharts";
import { RETURNS_SCATTER } from "@/lib/mockData";

const CustomTooltip = ({ active, payload }: any) => {
  if (!active || !payload?.length) return null;
  const d = payload[0].payload;
  const isPos = d.returnPct > 0;
  return (
    <div className="card p-3" style={{ border: "1px solid var(--border-mid)", minWidth: 160 }}>
      <div className="font-mono font-bold mb-1" style={{ color: "var(--teal)" }}>{d.ticker}</div>
      <div className="space-y-1 text-xs">
        <div className="flex justify-between gap-4">
          <span style={{ color: "var(--text-muted)" }}>Sentiment</span>
          <span className="font-mono" style={{ color: "var(--teal)" }}>{(d.sentiment * 100).toFixed(1)}%</span>
        </div>
        <div className="flex justify-between gap-4">
          <span style={{ color: "var(--text-muted)" }}>5-day Return</span>
          <span className="font-mono font-bold" style={{ color: isPos ? "var(--emerald)" : "var(--rose)" }}>
            {isPos ? "+" : ""}{d.returnPct}%
          </span>
        </div>
        <div className="flex justify-between gap-4">
          <span style={{ color: "var(--text-muted)" }}>Spillover</span>
          <span className="font-mono" style={{ color: "var(--violet)" }}>{(d.spillover * 100).toFixed(0)}%</span>
        </div>
      </div>
    </div>
  );
};

export default function SentimentVsReturns() {
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            Sentiment vs. Post-Earnings Returns
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            Each bubble = company. Size = spillover influence. Positive correlation visible.
          </p>
        </div>
        <div className="text-xs font-mono" style={{ color: "var(--text-muted)" }}>r² = 0.71</div>
      </div>

      <div style={{ height: 280 }}>
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart margin={{ top: 10, right: 20, left: -20, bottom: 10 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
            <XAxis type="number" dataKey="sentiment" name="Sentiment"
              domain={[0.3, 0.95]} tickFormatter={v => `${(v * 100).toFixed(0)}%`}
              tick={{ fill: "var(--text-muted)", fontSize: 10, fontFamily: "monospace" }}
              axisLine={{ stroke: "rgba(255,255,255,0.08)" }} tickLine={false}
              label={{ value: "Sentiment Score", fill: "var(--text-muted)", fontSize: 10, position: "insideBottom", offset: -5 }} />
            <YAxis type="number" dataKey="returnPct" name="5-day Return"
              tickFormatter={v => `${v}%`}
              tick={{ fill: "var(--text-muted)", fontSize: 10, fontFamily: "monospace" }}
              axisLine={false} tickLine={false}
              label={{ value: "5-Day Return", fill: "var(--text-muted)", fontSize: 10, angle: -90, position: "insideLeft", offset: 10 }} />
            <Tooltip content={<CustomTooltip />} />

            {/* Zero return line */}
            <ReferenceLine y={0} stroke="rgba(255,255,255,0.12)" strokeDasharray="4 2" />
            {/* 50% sentiment threshold */}
            <ReferenceLine x={0.5} stroke="rgba(251,191,36,0.18)" strokeDasharray="4 2" />
            {/* Trend line */}
            <ReferenceLine
              segment={[{ x: 0.35, y: -9 }, { x: 0.9, y: 9 }]}
              stroke="rgba(45,212,191,0.22)" strokeWidth={1.5} strokeDasharray="6 3" />

            <Scatter data={RETURNS_SCATTER}
              shape={(props: any) => {
                const { cx, cy, payload } = props;
                const r = 6 + payload.spillover * 14;
                const isPos = payload.returnPct > 0;
                const c = payload.sentiment >= 0.65
                  ? (isPos ? "#34D399" : "#2DD4BF")
                  : (isPos ? "#FBBF24" : "#F87171");
                return (
                  <g>
                    <circle cx={cx} cy={cy} r={r} fill={c} fillOpacity={0.14}
                      stroke={c} strokeWidth={1.5} />
                    <text x={cx} y={cy + 1} textAnchor="middle" dominantBaseline="middle"
                      fontSize={8} fill={c} fontFamily="monospace" fontWeight="bold">
                      {payload.ticker}
                    </text>
                  </g>
                );
              }}>
              {RETURNS_SCATTER.map(d => <Cell key={d.ticker} />)}
            </Scatter>
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      <div className="flex items-center justify-between mt-2">
        <div className="flex items-center gap-4 text-xs">
          {[["High sentiment, positive","#34D399"],["Low sentiment, negative","#F87171"]].map(([l,c])=>(
            <div key={l} className="flex items-center gap-1.5">
              <div className="w-3 h-3 rounded-full" style={{ border: `1.5px solid ${c}`, background: c + "18" }} />
              <span style={{ color: "var(--text-muted)" }}>{l}</span>
            </div>
          ))}
        </div>
        <div className="text-xs" style={{ color: "var(--text-muted)" }}>Bubble size = spillover strength</div>
      </div>
    </div>
  );
}
