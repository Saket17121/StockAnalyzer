import type { FactorScore } from "../types";

const LABELS: Record<string, string> = {
  valuation: "Valuation",
  profitability: "Profitability",
  growth: "Growth",
  financialHealth: "Financial health",
  momentum: "Momentum",
};

export default function FactorChart({ factors }: { factors: Record<string, FactorScore> }) {
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
      {Object.entries(factors).map(([key, f]) => (
        <div key={key}>
          <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4, fontSize: "0.9rem" }}>
            <span>{LABELS[key] || key}</span>
            <span style={{ fontFamily: "JetBrains Mono, monospace" }}>{f.score.toFixed(0)}</span>
          </div>
          <div style={{ height: 8, background: "var(--surface2)", borderRadius: 4, overflow: "hidden" }}>
            <div
              style={{
                height: "100%",
                width: `${f.score}%`,
                background: "var(--accent)",
                borderRadius: 4,
              }}
            />
          </div>
          <div style={{ color: "var(--muted)", fontSize: "0.8rem", marginTop: 2 }}>{f.notes}</div>
        </div>
      ))}
    </div>
  );
}
