import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { searchSymbols } from "../api";
import type { SymbolMatch } from "../types";

export default function SearchBar({ autoFocus }: { autoFocus?: boolean }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SymbolMatch[]>([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const wrapRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (query.trim().length < 1) {
      setResults([]);
      return;
    }
    const t = setTimeout(async () => {
      setLoading(true);
      try {
        const data = await searchSymbols(query.trim());
        setResults(data);
        setOpen(true);
      } catch {
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 300);
    return () => clearTimeout(t);
  }, [query]);

  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onClick);
    return () => document.removeEventListener("mousedown", onClick);
  }, []);

  const go = (ticker: string) => {
    setOpen(false);
    setQuery("");
    navigate(`/stock/${encodeURIComponent(ticker)}`);
  };

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (results[0]) go(results[0].ticker);
  };

  return (
    <div ref={wrapRef} style={{ position: "relative", width: "100%" }}>
      <form onSubmit={onSubmit}>
        <input
          autoFocus={autoFocus}
          type="text"
          placeholder="Symbol or name (e.g. AAPL, Tata Motors, TATAMOTORS.NS)"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onFocus={() => results.length && setOpen(true)}
          style={{
            width: "100%",
            padding: "0.9rem 1rem",
            fontSize: "1rem",
            borderRadius: "var(--radius)",
            border: "1px solid var(--border)",
            background: "var(--surface)",
            color: "var(--text)",
          }}
        />
      </form>
      {open && (results.length > 0 || loading) && (
        <ul
          style={{
            position: "absolute",
            top: "100%",
            left: 0,
            right: 0,
            margin: "4px 0 0",
            padding: 0,
            listStyle: "none",
            background: "var(--surface2)",
            border: "1px solid var(--border)",
            borderRadius: "var(--radius)",
            zIndex: 50,
            maxHeight: 280,
            overflow: "auto",
          }}
        >
          {loading && <li style={{ padding: "0.75rem 1rem", color: "var(--muted)" }}>Searching…</li>}
          {results.map((r) => (
            <li key={r.ticker}>
              <button
                type="button"
                onClick={() => go(r.ticker)}
                style={{
                  width: "100%",
                  textAlign: "left",
                  padding: "0.75rem 1rem",
                  border: "none",
                  background: "transparent",
                  color: "var(--text)",
                  display: "flex",
                  justifyContent: "space-between",
                  gap: "1rem",
                }}
              >
                <span>
                  <strong>{r.ticker}</strong> — {r.name}
                  {r.exchange && (
                    <span style={{ color: "var(--muted)", fontSize: "0.8rem", marginLeft: 6 }}>{r.exchange}</span>
                  )}
                </span>
                {r.score != null && <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>{Math.round(r.score)}%</span>}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
