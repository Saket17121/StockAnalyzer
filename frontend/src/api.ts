import type { AnalysisResponse, SymbolMatch } from "./types";

const BASE = "/api";

export async function searchSymbols(q: string): Promise<SymbolMatch[]> {
  const res = await fetch(`${BASE}/search?q=${encodeURIComponent(q)}`);
  if (!res.ok) throw new Error("Search failed");
  return res.json();
}

export async function analyzeTicker(ticker: string): Promise<AnalysisResponse> {
  const res = await fetch(`${BASE}/analyze/${encodeURIComponent(ticker.trim())}`);
  if (res.status === 404) throw new Error("Company not found");
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || "Analysis failed");
  }
  return res.json();
}
