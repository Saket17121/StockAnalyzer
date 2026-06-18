# Stock Analysis App

Web app to analyze **US and Indian (NSE)** stocks by **symbol**, **company name**, or **partial name**. Returns **Strong Buy**, **Buy**, **Sell**, or **Strong Sell** with fundamentals (including **EBITDA**), valuation, future scenarios, deals/news, and risks.

> **Not investment advice.** For research and education only.

See [ROADMAP.md](ROADMAP.md) for the full product plan.

## Stack

- **Backend:** Python, FastAPI, yfinance, SEC company tickers (symbol search)
- **Frontend:** React, Vite, TypeScript

## Prerequisites

- Python 3.11+
- Node.js 18+

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

Copy environment template from project root:

```bash
copy ..\.env.example .env       # Windows
```

Run API (loads SEC symbol list on startup):

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173). The dev server proxies `/api` to the backend.

## API

| Endpoint | Description |
|----------|-------------|
| `GET /api/health` | Health check |
| `GET /api/search?q=` | Symbol/name autocomplete |
| `GET /api/analyze/{ticker}` | Full analysis JSON |

## Tests

```bash
cd backend
.venv\Scripts\activate
pytest
```

## Example usage

1. Search `Apple`, `AAPL`, `Tata Motors`, or `TATAMOTORS.NS`
2. Open analysis page with rating, score, factor breakdown, and tabs
3. Review fundamentals (EBITDA, revenue, margins), valuation, future scenarios, deals, risks

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `CACHE_TTL_SECONDS` | 3600 | Analysis cache TTL |
| `SEC_EDGAR_USER_AGENT` | StockAnalysisApp/1.0 | Required by SEC for ticker download |
| `CORS_ORIGINS` | localhost:5173 | Allowed frontend origins |
| `FINNHUB_API_KEY` | (empty) | Optional extra news |

## License

Use at your own risk. Data from third-party sources may be delayed or incomplete.
