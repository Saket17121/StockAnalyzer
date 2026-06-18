import { useState } from "react";
import type { AnalysisResponse } from "../types";
import MetricsTable from "./MetricsTable";

const TABS = ["Summary", "Fundamentals", "Valuation", "Future", "Deals", "Risks", "Glossary"] as const;

export default function AnalysisTabs({ data }: { data: AnalysisResponse }) {
  const [tab, setTab] = useState<(typeof TABS)[number]>("Summary");

  return (
    <div>
      <div
        className="no-print"
        style={{ display: "flex", gap: "0.35rem", flexWrap: "wrap", marginBottom: "1.25rem" }}
        role="tablist"
      >
        {TABS.map((t) => (
          <button
            key={t}
            type="button"
            role="tab"
            aria-selected={tab === t}
            onClick={() => setTab(t)}
            style={{
              padding: "0.45rem 0.85rem",
              borderRadius: 8,
              border: tab === t ? "1px solid var(--accent)" : "1px solid var(--border)",
              background: tab === t ? "var(--surface2)" : "transparent",
              color: tab === t ? "var(--text)" : "var(--muted)",
              fontSize: "0.9rem",
            }}
          >
            {t}
          </button>
        ))}
      </div>

      <div style={{ background: "var(--surface)", border: "1px solid var(--border)", borderRadius: "var(--radius)", padding: "1.25rem" }}>
        {tab === "Summary" && <p style={{ margin: 0, lineHeight: 1.7 }}>{data.summary}</p>}

        {tab === "Fundamentals" && (
          <>
            <p style={{ color: "var(--muted)", marginTop: 0 }}>{data.sections.fundamentals.narrative}</p>
            <MetricsTable metrics={data.sections.fundamentals.metrics} />
          </>
        )}

        {tab === "Valuation" && (
          <>
            <p style={{ color: "var(--muted)", marginTop: 0 }}>{data.sections.valuation.narrative}</p>
            <MetricsTable metrics={data.sections.valuation.metrics} />
          </>
        )}

        {tab === "Future" && (
          <>
            <p style={{ fontSize: "0.85rem", color: "var(--sell)", marginTop: 0 }}>{data.sections.futureOutlook.disclaimer}</p>
            <p>{data.sections.futureOutlook.narrative}</p>
            {data.sections.futureOutlook.consensusTarget && (
              <div style={{ marginBottom: "1rem", padding: "0.75rem", background: "var(--surface2)", borderRadius: 8 }}>
                <strong>Analyst consensus</strong>
                <pre style={{ margin: "0.5rem 0 0", fontFamily: "JetBrains Mono, monospace", fontSize: "0.85rem", whiteSpace: "pre-wrap" }}>
                  {JSON.stringify(data.sections.futureOutlook.consensusTarget, null, 2)}
                </pre>
              </div>
            )}
            <div style={{ display: "grid", gap: "0.75rem", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))" }}>
              {data.sections.futureOutlook.scenarios.map((s) => (
                <div key={s.name} style={{ padding: "1rem", background: "var(--surface2)", borderRadius: 8 }}>
                  <strong>{s.name}</strong>
                  <p style={{ margin: "0.5rem 0", fontSize: "0.9rem", color: "var(--muted)" }}>{s.assumption}</p>
                  {s.impliedReturnPct != null && (
                    <span style={{ fontFamily: "JetBrains Mono, monospace" }}>~{s.impliedReturnPct}% illustrative</span>
                  )}
                </div>
              ))}
            </div>
          </>
        )}

        {tab === "Deals" && (
          <ul style={{ margin: 0, paddingLeft: "1.25rem" }}>
            {data.sections.dealsAndActions.length === 0 && <li style={{ color: "var(--muted)" }}>No recent deals or news found.</li>}
            {data.sections.dealsAndActions.map((d, i) => (
              <li key={i} style={{ marginBottom: "0.75rem" }}>
                {d.date && <span style={{ color: "var(--muted)", marginRight: 8 }}>{d.date}</span>}
                <span style={{ fontSize: "0.8rem", color: "var(--accent)", marginRight: 8 }}>{d.type}</span>
                {d.headline}
                {d.source && <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}> — {d.source}</span>}
              </li>
            ))}
          </ul>
        )}

        {tab === "Risks" && (
          <ul style={{ margin: 0, paddingLeft: "1.25rem" }}>
            {data.sections.risks.map((r, i) => (
              <li key={i} style={{ marginBottom: "0.5rem" }}>
                {r}
              </li>
            ))}
          </ul>
        )}

        {tab === "Glossary" && (
          <dl style={{ margin: 0 }}>
            {data.termsExplained.map((t) => (
              <div key={t.term} style={{ marginBottom: "1rem" }}>
                <dt style={{ fontWeight: 600 }}>{t.term}</dt>
                <dd style={{ margin: "0.25rem 0 0", color: "var(--muted)" }}>{t.definition}</dd>
              </div>
            ))}
          </dl>
        )}
      </div>
    </div>
  );
}
