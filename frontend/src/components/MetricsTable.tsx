import type { MetricItem } from "../types";

export default function MetricsTable({ metrics }: { metrics: MetricItem[] }) {
  if (!metrics.length) return <p style={{ color: "var(--muted)" }}>Data temporarily unavailable.</p>;
  return (
    <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.95rem" }}>
      <thead>
        <tr style={{ borderBottom: "1px solid var(--border)", textAlign: "left" }}>
          <th style={{ padding: "0.5rem 0" }}>Metric</th>
          <th>Value</th>
          <th>Extra</th>
        </tr>
      </thead>
      <tbody>
        {metrics.map((m) => (
          <tr key={m.key} style={{ borderBottom: "1px solid var(--border)" }}>
            <td style={{ padding: "0.6rem 0", color: "var(--muted)" }}>{m.label}</td>
            <td style={{ fontFamily: "JetBrains Mono, monospace" }}>{m.value ?? "—"}</td>
            <td style={{ color: "var(--muted)", fontSize: "0.85rem" }}>{m.yoy || m.margin || "—"}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
