"use client";
import { EARNINGS_CALENDAR } from "@/lib/mockData";

const predColor = (p: string) => p === "BULLISH" ? "#34D399" : p === "NEUTRAL" ? "#FBBF24" : "#F87171";
const predIcon  = (p: string) => p === "BULLISH" ? "▲" : p === "BEARISH" ? "▼" : "◆";

export default function EarningsCalendar() {
  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            Earnings Event Tracker
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            Model predictions vs. actual outcomes
          </p>
        </div>
        <div className="badge badge-emerald text-xs">Accuracy: 7/8</div>
      </div>

      <div className="overflow-hidden rounded-xl" style={{ border: "1px solid var(--border)" }}>
        <table className="w-full">
          <thead>
            <tr style={{ background: "var(--teal-soft)", borderBottom: "1px solid rgba(255,255,255,0.05)" }}>
              {["Ticker","Date","Prediction","Confidence","Actual","Correct","Status"].map(h=>(
                <th key={h} className="text-left px-4 py-3 text-xs font-semibold"
                  style={{ color: "var(--text-muted)", letterSpacing: "0.06em" }}>
                  {h.toUpperCase()}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {EARNINGS_CALENDAR.map((row, i) => {
              const done = row.status === "completed";
              const actualNum = done ? parseFloat(row.actual.replace("%", "")) : null;
              const isCorrect = done
                ? (row.prediction === "BULLISH" && actualNum! > 0)
                  || (row.prediction === "BEARISH" && actualNum! < 0)
                  || (row.prediction === "NEUTRAL" && Math.abs(actualNum!) < 3)
                : null;
              const pc = predColor(row.prediction);
              const ac = actualNum !== null ? (actualNum > 0 ? "#34D399" : "#F87171") : "var(--text-muted)";

              return (
                <tr key={row.ticker}
                  style={{ borderBottom: i < EARNINGS_CALENDAR.length - 1 ? "1px solid rgba(255,255,255,0.03)" : "none",
                    background: i % 2 === 0 ? "transparent" : "rgba(255,255,255,0.01)" }}>
                  <td className="px-4 py-3">
                    <span className="font-mono font-bold text-sm" style={{ color: "var(--teal)" }}>{row.ticker}</span>
                  </td>
                  <td className="px-4 py-3">
                    <span className="text-xs font-mono" style={{ color: "var(--text-secondary)" }}>{row.date}</span>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-1.5">
                      <span style={{ color: pc }}>{predIcon(row.prediction)}</span>
                      <span className="text-xs font-semibold" style={{ color: pc }}>{row.prediction}</span>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div className="w-16 h-1.5 rounded-full" style={{ background: "rgba(255,255,255,0.06)" }}>
                        <div className="h-full rounded-full"
                          style={{ width: `${row.confidence}%`, background: pc, opacity: 0.7 }} />
                      </div>
                      <span className="text-xs font-mono" style={{ color: "var(--text-secondary)" }}>{row.confidence}%</span>
                    </div>
                  </td>
                  <td className="px-4 py-3">
                    <span className="text-xs font-mono font-bold" style={{ color: ac }}>{row.actual}</span>
                  </td>
                  <td className="px-4 py-3">
                    {done ? (
                      <div className="w-6 h-6 rounded-full flex items-center justify-center"
                        style={{ background: isCorrect ? "rgba(52,211,153,0.1)" : "rgba(248,113,113,0.1)",
                          border: `1px solid ${isCorrect ? "rgba(52,211,153,0.3)" : "rgba(248,113,113,0.3)"}` }}>
                        <span style={{ color: isCorrect ? "#34D399" : "#F87171", fontSize: 12 }}>
                          {isCorrect ? "✓" : "✗"}
                        </span>
                      </div>
                    ) : <span style={{ color: "var(--text-muted)" }}>—</span>}
                  </td>
                  <td className="px-4 py-3">
                    <div className="badge"
                      style={done
                        ? { background: "rgba(52,211,153,0.08)", color: "#34D399", border: "1px solid rgba(52,211,153,0.2)", fontSize: "10px" }
                        : { background: "var(--teal-soft)", color: "var(--teal)", border: "1px solid var(--border-mid)", fontSize: "10px" }}>
                      {done ? "COMPLETED" : "UPCOMING"}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
