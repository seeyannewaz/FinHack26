"use client";
import { useEffect, useState } from "react";

interface Props { value: number; }

export default function HypeIndexGauge({ value }: Props) {
  const [animatedValue, setAnimatedValue] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => {
      let current = 0;
      const step = value / 60;
      const interval = setInterval(() => {
        current += step;
        if (current >= value) { current = value; clearInterval(interval); }
        setAnimatedValue(current);
      }, 16);
      return () => clearInterval(interval);
    }, 300);
    return () => clearTimeout(timer);
  }, [value]);

  const radius = 85, cx = 110, cy = 110;
  const startAngle = -210, endAngle = 30, totalAngle = endAngle - startAngle;

  const polarToCartesian = (angle: number, r: number) => ({
    x: cx + r * Math.cos((angle * Math.PI) / 180),
    y: cy + r * Math.sin((angle * Math.PI) / 180),
  });

  const describeArc = (sA: number, eA: number, r: number) => {
    const s = polarToCartesian(sA, r), e = polarToCartesian(eA, r);
    return `M ${s.x} ${s.y} A ${r} ${r} 0 ${eA - sA > 180 ? 1 : 0} 1 ${e.x} ${e.y}`;
  };

  const filledAngle = startAngle + (animatedValue / 100) * totalAngle;
  const needleEnd = polarToCartesian(filledAngle, 72);
  const needleBase1 = polarToCartesian(filledAngle + 90, 8);
  const needleBase2 = polarToCartesian(filledAngle - 90, 8);

  // Palette: rose → amber → blue → teal/emerald
  const getColor = (v: number) => v < 30 ? "#F87171" : v < 50 ? "#FBBF24" : v < 70 ? "#60A5FA" : "#34D399";
  const getLabel = (v: number) => v < 30 ? "LOW" : v < 50 ? "MODERATE" : v < 70 ? "ELEVATED" : v < 85 ? "HIGH" : "EXTREME";
  const color = getColor(animatedValue);

  const ticks = Array.from({ length: 11 }, (_, i) => i * 10);

  return (
    <div className="flex flex-col items-center">
      <svg width="220" height="160" viewBox="0 0 220 160">
        <defs>
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
            <feMerge><feMergeNode in="coloredBlur"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
          <filter id="glow-strong">
            <feGaussianBlur stdDeviation="5" result="coloredBlur"/>
            <feMerge><feMergeNode in="coloredBlur"/><feMergeNode in="SourceGraphic"/></feMerge>
          </filter>
          <linearGradient id="arcGrad" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="220" y2="0">
            <stop offset="0%"   stopColor="#F87171"/>
            <stop offset="28%"  stopColor="#FBBF24"/>
            <stop offset="58%"  stopColor="#60A5FA"/>
            <stop offset="100%" stopColor="#34D399"/>
          </linearGradient>
        </defs>

        {/* Track */}
        <path d={describeArc(startAngle, endAngle, radius)} fill="none"
          stroke="rgba(255,255,255,0.06)" strokeWidth="12" strokeLinecap="round" />

        {/* Filled arc */}
        <path d={describeArc(startAngle, filledAngle, radius)} fill="none"
          stroke="url(#arcGrad)" strokeWidth="12" strokeLinecap="round" filter="url(#glow)" />

        {/* Ticks */}
        {ticks.map((tick) => {
          const angle = startAngle + (tick / 100) * totalAngle;
          const inner = polarToCartesian(angle, radius - 18);
          const outer = polarToCartesian(angle, radius - 10);
          const label = polarToCartesian(angle, radius - 28);
          return (
            <g key={tick}>
              <line x1={inner.x} y1={inner.y} x2={outer.x} y2={outer.y}
                stroke="rgba(255,255,255,0.18)" strokeWidth={tick % 50 === 0 ? 2 : 1} />
              {tick % 50 === 0 && (
                <text x={label.x} y={label.y} fill="rgba(255,255,255,0.28)" fontSize="8"
                  textAnchor="middle" dominantBaseline="middle" fontFamily="monospace">{tick}</text>
              )}
            </g>
          );
        })}

        {/* Needle */}
        <polygon points={`${needleEnd.x},${needleEnd.y} ${needleBase1.x},${needleBase1.y} ${needleBase2.x},${needleBase2.y}`}
          fill={color} filter="url(#glow)" opacity={0.92} />
        <circle cx={cx} cy={cy} r="6" fill={color} filter="url(#glow-strong)" />
        <circle cx={cx} cy={cy} r="3" fill="white" opacity="0.9" />

        {/* Value */}
        <text x={cx} y={cy + 30} textAnchor="middle" fontFamily="monospace" fontSize="28"
          fontWeight="700" fill={color} filter="url(#glow)">
          {Math.round(animatedValue)}
        </text>
        <text x={cx} y={cy + 44} textAnchor="middle" fontFamily="sans-serif" fontSize="10"
          fill={color} opacity="0.7" letterSpacing="3">
          {getLabel(animatedValue)}
        </text>
      </svg>

      <div className="flex gap-4 text-xs mt-1">
        {[["Low","#F87171"],["Moderate","#FBBF24"],["Elevated","#60A5FA"],["High","#34D399"]].map(([l,c])=>(
          <div key={l} className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full" style={{ background: c }} />
            <span style={{ color: "var(--text-muted)", fontSize: "10px" }}>{l}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
