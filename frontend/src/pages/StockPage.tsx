import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { analyzeTicker } from "../api";
import type { AnalysisResponse } from "../types";
import AnalysisTabs from "../components/AnalysisTabs";
import FactorChart from "../components/FactorChart";
import RatingBadge from "../components/RatingBadge";

export default function StockPage() {
  const { ticker: tickerParam } = useParams<{ ticker: string }>();
  const ticker = tickerParam ? decodeURIComponent(tickerParam) : undefined;
  const [data, setData] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!ticker) return;
    setLoading(true);
    setError(null);
    analyzeTicker(ticker)
      .then(setData)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [ticker]);

  if (loading) {
    return (
      <div style={{ textAlign: "center", padding: "4rem", color: "var(--muted)" }}>
        <div style={{ marginBottom: "1rem" }}>Loading analysis for {ticker}…</div>
        <div style={{ height: 4, width: 200, margin: "0 auto", background: "var(--surface2)", borderRadius: 2, overflow: "hidden" }}>
          <div style={{ height: "100%", width: "40%", background: "var(--accent)", animation: "pulse 1s infinite" }} />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div>
        <p style={{ color: "var(--strong-sell)" }}>{error || "Failed to load"}</p>
        <Link to="/">← Back to search</Link>
      </div>
    );
  }

  return (
    <div>
      <Link to="/" className="no-print" style={{ fontSize: "0.9rem", color: "var(--muted)" }}>
        ← Search
      </Link>
      <div style={{ marginTop: "1rem", marginBottom: "1.5rem" }}>
        <h1 style={{ margin: "0 0 0.25rem", fontSize: "1.75rem" }}>{data.companyName}</h1>
        <div style={{ color: "var(--muted)", fontFamily: "JetBrains Mono, monospace" }}>
          {data.ticker}
          {data.exchange && ` · ${data.exchange}`}
          {data.price != null && ` · ${data.currency ?? "USD"} ${data.price.toFixed(2)}`}
        </div>
      </div>

      <div
        style={{
          display: "grid",
          gap: "1.5rem",
          gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
          marginBottom: "2rem",
        }}
      >
        <div style={{ background: "var(--surface)", border: "1px solid var(--border)", borderRadius: "var(--radius)", padding: "1.25rem" }}>
          <RatingBadge rating={data.rating} score={data.score} />
        </div>
        <div style={{ background: "var(--surface)", border: "1px solid var(--border)", borderRadius: "var(--radius)", padding: "1.25rem" }}>
          <h2 style={{ margin: "0 0 1rem", fontSize: "1rem" }}>Score breakdown</h2>
          <FactorChart factors={data.factors} />
        </div>
      </div>

      {data.dataGaps.length > 0 && (
        <p style={{ fontSize: "0.85rem", color: "var(--muted)", marginBottom: "1rem" }}>
          Missing data: {data.dataGaps.join(", ")}
        </p>
      )}

      <AnalysisTabs data={data} />

      <button
        type="button"
        className="no-print"
        onClick={() => window.print()}
        style={{
          marginTop: "1.5rem",
          padding: "0.5rem 1rem",
          borderRadius: 8,
          border: "1px solid var(--border)",
          background: "var(--surface2)",
          color: "var(--text)",
        }}
      >
        Print / Save PDF
      </button>
    </div>
  );
}
