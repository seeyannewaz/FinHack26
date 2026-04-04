"use client";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, Radar, Legend
} from "recharts";
import { MODEL_COMPARISON } from "@/lib/mockData";

const CustomBar = (props: any) => {
  const { x, y, width, height, fill } = props;
  return <g><rect x={x} y={y} width={width} height={height} fill={fill} rx={4} opacity={0.85} /></g>;
};

const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="card p-3" style={{ border: "1px solid var(--border-mid)" }}>
      <div className="text-xs font-semibold mb-2" style={{ color: "var(--text-primary)" }}>{label}</div>
      {payload.map((p: any) => (
        <div key={p.dataKey} className="flex items-center justify-between gap-4 text-xs">
          <div className="flex items-center gap-1.5">
            <div className="w-2 h-2 rounded-full" style={{ background: p.fill }} />
            <span style={{ color: "var(--text-secondary)" }}>{p.name}</span>
          </div>
          <span className="font-mono font-bold" style={{ color: p.fill }}>
            {p.value > 1 ? `${p.value}%` : p.value.toFixed(3)}
          </span>
        </div>
      ))}
    </div>
  );
};

const radarData = [
  { metric: "Accuracy",  baseline: 54, enhanced: 72 },
  { metric: "Precision", baseline: 52, enhanced: 73 },
  { metric: "Recall",    baseline: 57, enhanced: 69 },
  { metric: "F1",        baseline: 54, enhanced: 71 },
  { metric: "AUC",       baseline: 57, enhanced: 76 },
];

export default function ModelComparison() {
  const uplift = ((71.8 - 54.2) / 54.2 * 100).toFixed(1);
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            Model Performance Comparison
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            Baseline (market-only) vs. Sentiment-Enhanced model
          </p>
        </div>
        <div className="badge badge-emerald">+{uplift}% Uplift</div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div style={{ height: 200 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={MODEL_COMPARISON.filter(d => d.metric !== "AUC-ROC")}
              margin={{ top: 5, right: 10, left: -20, bottom: 5 }} barCategoryGap="20%" barGap={4}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
              <XAxis dataKey="metric"
                tick={{ fill: "var(--text-muted)", fontSize: 9, fontFamily: "monospace" }}
                axisLine={{ stroke: "rgba(255,255,255,0.08)" }} tickLine={false} />
              <YAxis tick={{ fill: "var(--text-muted)", fontSize: 9, fontFamily: "monospace" }}
                axisLine={false} tickLine={false} domain={[40, 80]} tickFormatter={v => `${v}%`} />
              <Tooltip content={<CustomTooltip />} />
              {/* Baseline — muted blue-grey */}
              <Bar dataKey="baseline" name="Baseline" shape={<CustomBar />} fill="#334E6E" />
              {/* Enhanced — teal */}
              <Bar dataKey="enhanced" name="Sentiment-Enhanced" shape={<CustomBar />} fill="#2DD4BF" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div style={{ height: 200 }}>
          <ResponsiveContainer width="100%" height="100%">
            <RadarChart data={radarData}>
              <PolarGrid stroke="rgba(255,255,255,0.06)" />
              <PolarAngleAxis dataKey="metric"
                tick={{ fill: "var(--text-muted)", fontSize: 9, fontFamily: "monospace" }} />
              <Radar name="Baseline" dataKey="baseline" stroke="#334E6E" fill="#334E6E" fillOpacity={0.25} strokeWidth={1.5} />
              <Radar name="Enhanced" dataKey="enhanced" stroke="#2DD4BF" fill="#2DD4BF" fillOpacity={0.18} strokeWidth={2} />
              <Legend wrapperStyle={{ fontSize: 10, color: "var(--text-secondary)" }} />
            </RadarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-5 gap-2 mt-3">
        {MODEL_COMPARISON.map(m => {
          const isPercent = m.baseline > 1;
          const delta = m.enhanced - m.baseline;
          return (
            <div key={m.metric} className="card p-2.5 text-center">
              <div className="text-xs mb-1.5" style={{ color: "var(--text-muted)", fontSize: "10px" }}>{m.metric}</div>
              <div className="flex items-center justify-center gap-2">
                <span className="text-xs font-mono" style={{ color: "var(--text-muted)", textDecoration: "line-through" }}>
                  {isPercent ? `${m.baseline}%` : m.baseline.toFixed(2)}
                </span>
                <svg width="12" height="8" viewBox="0 0 12 8" fill="none">
                  <path d="M0 4h10M7 1l3 3-3 3" stroke="#34D399" strokeWidth="1.5" strokeLinecap="round"/>
                </svg>
                <span className="text-sm font-mono font-bold gradient-text">
                  {isPercent ? `${m.enhanced}%` : m.enhanced.toFixed(2)}
                </span>
              </div>
              <div className="text-xs mt-1 font-mono" style={{ color: "var(--emerald)" }}>
                +{isPercent ? delta.toFixed(1) : delta.toFixed(3)}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
