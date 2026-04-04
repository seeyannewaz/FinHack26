"use client";
import { useEffect, useRef, useState } from "react";
import { SPILLOVER_NODES, SPILLOVER_LINKS } from "@/lib/mockData";

interface Node { id: string; name: string; sentiment: number; size: number; x: number; y: number; vx?: number; vy?: number; }
interface Link { source: string; target: string; strength: number; type: string; }

// Aurora palette link colors
const LINK_COLORS: Record<string, string> = {
  competitor: "#F87171",   // rose
  partner:    "#34D399",   // emerald
  customer:   "#60A5FA",   // sky blue
};

// Node color by sentiment score
const nodeColor = (s: number) =>
  s >= 0.75 ? "#34D399" : s >= 0.60 ? "#2DD4BF" : s >= 0.45 ? "#FBBF24" : "#F87171";

export default function SpilloverNetwork() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [hoveredNode, setHoveredNode] = useState<Node | null>(null);
  const [selectedType, setSelectedType] = useState("all");
  const animRef = useRef<number>(0);
  const nodesRef = useRef<Node[]>(JSON.parse(JSON.stringify(SPILLOVER_NODES)));

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const W = canvas.width, H = canvas.height;
    const nodes = nodesRef.current;

    const simulate = () => {
      for (let i = 0; i < nodes.length; i++) {
        nodes[i].vx = (nodes[i].vx || 0) * 0.9;
        nodes[i].vy = (nodes[i].vy || 0) * 0.9;
        for (let j = i + 1; j < nodes.length; j++) {
          const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy) || 1;
          const force = 1800 / (dist * dist);
          nodes[i].vx! += (dx / dist) * force; nodes[i].vy! += (dy / dist) * force;
          nodes[j].vx! -= (dx / dist) * force; nodes[j].vy! -= (dy / dist) * force;
        }
      }
      for (const link of SPILLOVER_LINKS) {
        const s = nodes.find(n => n.id === link.source)!, t = nodes.find(n => n.id === link.target)!;
        if (!s || !t) continue;
        const dx = t.x - s.x, dy = t.y - s.y;
        const dist = Math.sqrt(dx * dx + dy * dy) || 1;
        const target = 150 + (1 - link.strength) * 80;
        const force = (dist - target) * 0.02 * link.strength;
        s.vx! += (dx / dist) * force; s.vy! += (dy / dist) * force;
        t.vx! -= (dx / dist) * force; t.vy! -= (dy / dist) * force;
      }
      const cx = W / 2, cy = H / 2;
      for (const n of nodes) {
        n.vx! += (cx - n.x) * 0.003; n.vy! += (cy - n.y) * 0.003;
        n.x += n.vx!; n.y += n.vy!;
        n.x = Math.max(40, Math.min(W - 40, n.x));
        n.y = Math.max(40, Math.min(H - 40, n.y));
      }
    };

    const draw = () => {
      ctx.clearRect(0, 0, W, H);
      for (const link of SPILLOVER_LINKS) {
        if (selectedType !== "all" && link.type !== selectedType) continue;
        const s = nodes.find(n => n.id === link.source)!, t = nodes.find(n => n.id === link.target)!;
        if (!s || !t) continue;
        const c = LINK_COLORS[link.type] || "#ffffff";
        const alpha = 0.15 + link.strength * 0.4;
        ctx.beginPath(); ctx.moveTo(s.x, s.y); ctx.lineTo(t.x, t.y);
        ctx.strokeStyle = c + Math.round(alpha * 255).toString(16).padStart(2, "0");
        ctx.lineWidth = 1 + link.strength * 2.5;
        ctx.stroke();
        const mx = (s.x + t.x) / 2, my = (s.y + t.y) / 2;
        ctx.font = "9px monospace"; ctx.fillStyle = c + "aa"; ctx.textAlign = "center";
        ctx.fillText((link.strength * 100).toFixed(0) + "%", mx, my - 4);
      }
      for (const node of nodes) {
        const c = nodeColor(node.sentiment);
        const r = node.size / 2;
        const grad = ctx.createRadialGradient(node.x, node.y, 0, node.x, node.y, r * 2);
        grad.addColorStop(0, c + "2a"); grad.addColorStop(1, c + "00");
        ctx.beginPath(); ctx.arc(node.x, node.y, r * 2, 0, Math.PI * 2);
        ctx.fillStyle = grad; ctx.fill();
        ctx.beginPath(); ctx.arc(node.x, node.y, r, 0, Math.PI * 2);
        ctx.fillStyle = node.id === hoveredNode?.id ? c + "44" : c + "18";
        ctx.fill();
        ctx.strokeStyle = node.id === hoveredNode?.id ? c : c + "bb";
        ctx.lineWidth = node.id === hoveredNode?.id ? 2.5 : 1.5;
        ctx.stroke();
        ctx.font = `bold ${r > 14 ? 11 : 9}px sans-serif`;
        ctx.fillStyle = c; ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillText(node.id, node.x, node.y - 2);
        ctx.font = "8px monospace"; ctx.fillStyle = c + "99";
        ctx.fillText((node.sentiment * 100).toFixed(0) + "%", node.x, node.y + r + 10);
      }
    };

    let frame = 0;
    const loop = () => { if (frame < 200) simulate(); draw(); frame++; animRef.current = requestAnimationFrame(loop); };
    animRef.current = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(animRef.current);
  }, [selectedType, hoveredNode]);

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = canvasRef.current!.getBoundingClientRect();
    const mx = (e.clientX - rect.left) * (canvasRef.current!.width / rect.width);
    const my = (e.clientY - rect.top) * (canvasRef.current!.height / rect.height);
    const found = nodesRef.current.find(n => {
      const dx = n.x - mx, dy = n.y - my;
      return Math.sqrt(dx * dx + dy * dy) < n.size;
    });
    setHoveredNode(found || null);
  };

  return (
    <div className="w-full">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-sm font-semibold" style={{ color: "var(--text-primary)" }}>
            AI Sentiment Spillover Network
          </h3>
          <p className="text-xs mt-0.5" style={{ color: "var(--text-muted)" }}>
            Cross-company sentiment influence graph — node color = sentiment score
          </p>
        </div>
        <div className="flex items-center gap-2">
          {["all", "partner", "competitor", "customer"].map(t => (
            <button key={t} onClick={() => setSelectedType(t)} className="tab-btn"
              style={{ fontSize: "10px", padding: "4px 10px",
                ...(selectedType === t ? {
                  background: `${LINK_COLORS[t] || "var(--teal)"}18`,
                  color: LINK_COLORS[t] || "var(--teal)",
                  borderColor: `${LINK_COLORS[t] || "var(--teal)"}30`,
                } : {}) }}>
              {t.charAt(0).toUpperCase() + t.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="relative rounded-xl overflow-hidden" style={{ border: "1px solid var(--border)" }}>
        <canvas ref={canvasRef} width={700} height={340} onMouseMove={handleMouseMove}
          className="w-full" style={{ background: "rgba(0,0,0,0.25)", cursor: "crosshair" }} />

        <div className="absolute bottom-3 left-3 flex gap-3">
          {Object.entries(LINK_COLORS).map(([t, c]) => (
            <div key={t} className="flex items-center gap-1.5">
              <div className="w-6 h-0.5 rounded" style={{ background: c }} />
              <span style={{ color: "var(--text-muted)", fontSize: "10px" }}>{t}</span>
            </div>
          ))}
        </div>

        {hoveredNode && (
          <div className="absolute top-3 right-3 card p-3" style={{ minWidth: 160 }}>
            <div className="font-mono font-bold mb-1" style={{ color: nodeColor(hoveredNode.sentiment) }}>
              {hoveredNode.id}
            </div>
            <div className="text-xs mb-2" style={{ color: "var(--text-secondary)" }}>{hoveredNode.name}</div>
            <div className="flex justify-between text-xs">
              <span style={{ color: "var(--text-muted)" }}>Sentiment</span>
              <span className="font-mono" style={{ color: nodeColor(hoveredNode.sentiment) }}>
                {(hoveredNode.sentiment * 100).toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between text-xs mt-1">
              <span style={{ color: "var(--text-muted)" }}>Links</span>
              <span className="font-mono" style={{ color: "var(--text-secondary)" }}>
                {SPILLOVER_LINKS.filter(l => l.source === hoveredNode.id || l.target === hoveredNode.id).length}
              </span>
            </div>
          </div>
        )}
      </div>

      <div className="flex items-center justify-end gap-4 mt-2">
        {[["<45%","#F87171"],["45–60%","#FBBF24"],["60–75%","#2DD4BF"],[">75%","#34D399"]].map(([l,c])=>(
          <div key={l} className="flex items-center gap-1">
            <div className="w-2 h-2 rounded-full" style={{ background: c }} />
            <span style={{ color: "var(--text-muted)", fontSize: "10px" }}>{l}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
