import { Link } from "react-router-dom";
import type { ReactNode } from "react";

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
      <header
        className="no-print"
        style={{
          borderBottom: "1px solid var(--border)",
          padding: "1rem 1.5rem",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
        }}
      >
        <Link to="/" style={{ color: "var(--text)", textDecoration: "none", fontWeight: 700, fontSize: "1.15rem" }}>
          Stock Analysis
        </Link>
        <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>Research tool — not investment advice</span>
      </header>
      <main style={{ flex: 1, padding: "1.5rem", maxWidth: 960, margin: "0 auto", width: "100%" }}>{children}</main>
      <footer
        className="no-print"
        style={{
          borderTop: "1px solid var(--border)",
          padding: "1rem 1.5rem",
          color: "var(--muted)",
          fontSize: "0.8rem",
          textAlign: "center",
        }}
      >
        Data from public sources (Yahoo Finance, SEC). Projections are model-based, not guarantees. Not investment advice.
      </footer>
    </div>
  );
}
