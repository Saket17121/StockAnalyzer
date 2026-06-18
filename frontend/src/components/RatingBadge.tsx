import type { Rating } from "../types";

const COLORS: Record<Rating, string> = {
  "Strong Buy": "var(--strong-buy)",
  Buy: "var(--buy)",
  Sell: "var(--sell)",
  "Strong Sell": "var(--strong-sell)",
};

export default function RatingBadge({ rating, score }: { rating: Rating; score: number }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: "1.25rem", flexWrap: "wrap" }}>
      <div
        style={{
          padding: "0.5rem 1.25rem",
          borderRadius: "999px",
          background: COLORS[rating],
          color: "#0c0f14",
          fontWeight: 700,
          fontSize: "1.1rem",
        }}
        aria-label={`Rating: ${rating}`}
      >
        {rating}
      </div>
      <div>
        <div style={{ fontSize: "2rem", fontWeight: 700, fontFamily: "JetBrains Mono, monospace" }}>{Math.round(score)}</div>
        <div style={{ color: "var(--muted)", fontSize: "0.85rem" }}>Overall score / 100</div>
      </div>
    </div>
  );
}
