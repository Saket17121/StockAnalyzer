import SearchBar from "../components/SearchBar";

export default function HomePage() {
  return (
    <div style={{ textAlign: "center", paddingTop: "3rem" }}>
      <h1 style={{ fontSize: "2rem", marginBottom: "0.5rem", fontWeight: 700 }}>Analyze US &amp; Indian stocks</h1>
      <p style={{ color: "var(--muted)", marginBottom: "2rem", maxWidth: 520, margin: "0 auto 2rem" }}>
        Enter a ticker or company name (e.g. AAPL, Tata Motors, RELIANCE.NS). NSE symbols use a <code>.NS</code> suffix on Yahoo Finance.
      </p>
      <div style={{ maxWidth: 560, margin: "0 auto" }}>
        <SearchBar autoFocus />
      </div>
    </div>
  );
}
