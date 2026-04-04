"use client";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { FEATURE_IMPORTANCE } from "@/lib/mockData";

const TYPE_COLORS: Record<string, string> = {
  direct:    "var(--blue)",
  spillover: "var(--violet)",
  market:    "var(--amber)",
};
const TYPE_HEX: Record<string, string> = {
  direct:    "#60A5FA",
  spillover: "#A78BFA",
  market:    "#FBBF24",
};

const CustomTooltip = ({ active, payload }: any) => {
  if (!active || !payload?.length) return null;
  const d = payload[0].payload;
  return (
    <div className="card p-3" style={{ border: "1px solid var(--border-mid)", minWidth: 200 }}>
      <div className="text-xs font-semibold mb-1" style={{ color: "var(--text-primary)" }}>{d.feature}</div>
      <div className="flex items-center gap-2 text-xs">
        <div className="w-2 h-2 rounded-full" style={{ background: TYPE_HEX[d.type] }} />
        <span style={{ color: "var(--text-muted)" }}>{d.type} signal</span>
      </div>
      <div className="mt-2 font-mono font-bold text-base" style={{ color: TYPE_HEX[d.type] }}>
        {(d.importance * 100).toFixed(1)}%
      </div>
    </div>
  );
};

export default function FeatureImportance() {
  const sorted = [...FEATURE_IMPORTANCE].sort((a, b) => b.importance - a.importance);
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            Feature Importance — SHAP Analysis
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            Contribution of each feature to model output
          </p>
        </div>
        <div className="flex items-center gap-3">
          {Object.entries(TYPE_HEX).map(([t, c]) => (
            <div key={t} className="flex items-center gap-1.5">
              <div className="w-2 h-2 rounded-sm" style={{ background: c }} />
              <span style={{ color: "var(--text-muted)", fontSize: "11px" }}>{t}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-6">
        <div style={{ height: 260 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart layout="vertical" data={sorted}
              margin={{ top: 0, right: 30, left: 10, bottom: 0 }} barCategoryGap="12%">
              <XAxis type="number"
                tick={{ fill: "var(--text-muted)", fontSize: 9, fontFamily: "monospace" }}
                axisLine={false} tickLine={false}
                tickFormatter={v => `${(v * 100).toFixed(0)}%`} domain={[0, 0.22]} />
              <YAxis type="category" dataKey="feature" width={185}
                tick={{ fill: "var(--text-secondary)", fontSize: 9 }} axisLine={false} tickLine={false} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="importance" radius={[0, 4, 4, 0]}>
                {sorted.map(e => (
                  <Cell key={e.feature} fill={TYPE_HEX[e.type]} fillOpacity={0.8} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="space-y-2">
          <div className="text-xs font-semibold mb-3"
            style={{ color: "var(--text-muted)", letterSpacing: "0.08em" }}>TOP FEATURES</div>
          {sorted.slice(0, 5).map((f, i) => (
            <div key={f.feature} className="flex items-center gap-3 p-2.5 rounded-lg"
              style={{ background: "rgba(255,255,255,0.02)", border: "1px solid rgba(255,255,255,0.05)" }}>
              <div className="w-6 h-6 rounded-lg flex items-center justify-center text-xs font-bold font-mono"
                style={{ background: TYPE_HEX[f.type] + "18", color: TYPE_HEX[f.type] }}>
                {i + 1}
              </div>
              <div className="flex-1 min-w-0">
                <div className="text-xs font-medium truncate" style={{ color: "var(--text-secondary)" }}>{f.feature}</div>
                <div className="h-1.5 rounded-full mt-1.5" style={{ background: "rgba(255,255,255,0.05)" }}>
                  <div className="h-full rounded-full"
                    style={{ width: `${(f.importance / 0.187) * 100}%`, background: TYPE_HEX[f.type], opacity: 0.7 }} />
                </div>
              </div>
              <div className="text-xs font-mono font-bold" style={{ color: TYPE_HEX[f.type] }}>
                {(f.importance * 100).toFixed(1)}%
              </div>
            </div>
          ))}

          <div className="rounded-lg p-3 mt-3"
            style={{ background: "var(--violet-soft)", border: "1px solid rgba(167,139,250,.2)" }}>
            <div className="text-xs font-bold mb-1" style={{ color: "var(--violet)" }}>Spillover Insight</div>
            <div className="text-xs leading-relaxed" style={{ color: "var(--text-muted)" }}>
              NVDA spillover sentiment is the single most predictive feature, confirming that AI hype from NVIDIA measurably impacts related stocks beyond their own news cycle.
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
