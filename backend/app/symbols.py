import csv
import io
import re
from dataclasses import dataclass

import httpx
from rapidfuzz import fuzz, process

from app.config import settings

# US tickers (1–5 letters) or Yahoo symbols incl. Indian .NS / .BO
YFINANCE_TICKER_RE = re.compile(r"^[A-Za-z0-9&.-]{1,20}(\.(NS|BO))?$", re.IGNORECASE)

SEC_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
NSE_EQUITY_URLS = (
    "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv",
    "https://archives.nseindia.com/content/equities/EQUITY_L.csv",
)

# Used if NSE download fails (offline / blocked)
NSE_FALLBACK: list[tuple[str, str]] = [
    ("TATAMOTORS", "Tata Motors Ltd."),
    ("RELIANCE", "Reliance Industries Ltd."),
    ("TCS", "Tata Consultancy Services Ltd."),
    ("INFY", "Infosys Ltd."),
    ("HDFCBANK", "HDFC Bank Ltd."),
    ("ICICIBANK", "ICICI Bank Ltd."),
    ("SBIN", "State Bank of India"),
    ("BHARTIARTL", "Bharti Airtel Ltd."),
    ("ITC", "ITC Ltd."),
    ("WIPRO", "Wipro Ltd."),
    ("MARUTI", "Maruti Suzuki India Ltd."),
    ("HINDUNILVR", "Hindustan Unilever Ltd."),
    ("AXISBANK", "Axis Bank Ltd."),
    ("KOTAKBANK", "Kotak Mahindra Bank Ltd."),
    ("LT", "Larsen & Toubro Ltd."),
]


def _normalize_name(name: str) -> str:
    s = name.lower().strip()
    for suffix in (
        " limited",
        " ltd.",
        " ltd",
        " inc.",
        " inc",
        " corporation",
        " corp.",
        " corp",
        " plc",
        " co.",
    ):
        if s.endswith(suffix):
            s = s[: -len(suffix)]
    return " ".join(s.split())


@dataclass
class SymbolEntry:
    ticker: str  # Yahoo symbol: AAPL or TATAMOTORS.NS
    name: str
    market: str  # US | IN
    exchange: str | None = None
    cik: str = ""


class SymbolResolver:
    def __init__(self) -> None:
        self._entries: list[SymbolEntry] = []
        self._by_ticker: dict[str, SymbolEntry] = {}
        self._by_bare_symbol: dict[str, SymbolEntry] = {}
        self._names: list[str] = []
        self._norm_index: dict[str, SymbolEntry] = {}

    async def load(self) -> None:
        entries: list[SymbolEntry] = []
        headers = {"User-Agent": settings.sec_edgar_user_agent}

        async with httpx.AsyncClient(timeout=45.0, headers=headers, follow_redirects=True) as client:
            entries.extend(await self._load_sec(client))
            entries.extend(await self._load_nse(client))

        self._entries = entries
        self._rebuild_indexes()

    def _rebuild_indexes(self) -> None:
        self._by_ticker = {}
        self._by_bare_symbol = {}
        self._names = []
        self._norm_index = {}

        for e in self._entries:
            self._by_ticker[e.ticker.upper()] = e
            self._names.append(e.name)
            norm = _normalize_name(e.name)
            if norm not in self._norm_index:
                self._norm_index[norm] = e

            if e.market == "IN" and e.ticker.upper().endswith(".NS"):
                bare = e.ticker.upper().removesuffix(".NS")
                self._by_bare_symbol[bare] = e
            elif e.market == "US":
                self._by_bare_symbol[e.ticker.upper()] = e

    async def _load_sec(self, client: httpx.AsyncClient) -> list[SymbolEntry]:
        resp = await client.get(SEC_TICKERS_URL)
        resp.raise_for_status()
        data = resp.json()
        entries: list[SymbolEntry] = []
        for item in data.values():
            ticker = str(item.get("ticker", "")).upper().strip()
            name = str(item.get("title", "")).strip()
            cik = str(item.get("cik_str", ""))
            if ticker and name:
                entries.append(
                    SymbolEntry(ticker=ticker, name=name, market="US", exchange="US", cik=cik)
                )
        return entries

    async def _load_nse(self, client: httpx.AsyncClient) -> list[SymbolEntry]:
        text: str | None = None
        for url in NSE_EQUITY_URLS:
            try:
                resp = await client.get(url)
                if resp.status_code == 200 and resp.text.strip():
                    text = resp.text
                    break
            except Exception:
                continue

        entries: list[SymbolEntry] = []
        if text:
            reader = csv.DictReader(io.StringIO(text))
            for row in reader:
                symbol = (row.get("SYMBOL") or row.get("Symbol") or "").strip().upper()
                name = (row.get("NAME OF COMPANY") or row.get("NAME") or "").strip()
                if symbol and name:
                    entries.append(
                        SymbolEntry(
                            ticker=f"{symbol}.NS",
                            name=name,
                            market="IN",
                            exchange="NSE",
                        )
                    )
        else:
            for symbol, name in NSE_FALLBACK:
                entries.append(
                    SymbolEntry(
                        ticker=f"{symbol}.NS",
                        name=name,
                        market="IN",
                        exchange="NSE",
                    )
                )
        return entries

    def is_ticker_format(self, query: str) -> bool:
        return bool(YFINANCE_TICKER_RE.match(query.strip()))

    def resolve_ticker(self, ticker: str) -> SymbolEntry | None:
        key = ticker.upper().strip()
        if key in self._by_ticker:
            return self._by_ticker[key]
        if key in self._by_bare_symbol:
            return self._by_bare_symbol[key]
        alt = key.replace("-", ".")
        if alt in self._by_ticker:
            return self._by_ticker[alt]
        if not key.endswith((".NS", ".BO")) and self.is_ticker_format(key):
            ns = f"{key}.NS"
            if ns in self._by_ticker:
                return self._by_ticker[ns]
        return None

    def resolve_query(self, query: str) -> SymbolEntry | None:
        """Resolve user input to a Yahoo Finance symbol."""
        q = query.strip()
        if not q:
            return None

        direct = self.resolve_ticker(q)
        if direct:
            return direct

        matches = self.search(q, limit=1)
        if matches:
            return matches[0][0]

        upper = q.upper()
        if upper.endswith((".NS", ".BO")):
            ex = "NSE" if upper.endswith(".NS") else "BSE"
            return SymbolEntry(ticker=upper, name=upper, market="IN", exchange=ex)
        return None

    def search(self, query: str, limit: int = 10) -> list[tuple[SymbolEntry, float]]:
        q = " ".join(query.strip().split())
        if not q:
            return []

        if self.is_ticker_format(q):
            entry = self.resolve_ticker(q)
            if entry:
                return [(entry, 100.0)]
            if q.isupper() and (q.endswith((".NS", ".BO")) or len(q) <= 5):
                return []

        out: list[tuple[SymbolEntry, float]] = []
        seen: set[str] = set()
        q_lower = q.lower()
        q_norm = _normalize_name(q)

        if q_norm in self._norm_index:
            e = self._norm_index[q_norm]
            out.append((e, 98.0))
            seen.add(e.ticker)

        for entry in self._entries:
            if entry.ticker in seen:
                continue
            name_lower = entry.name.lower()
            bare = entry.ticker.upper().removesuffix(".NS").removesuffix(".BO").lower()
            if (
                q_lower in name_lower
                or q_norm in _normalize_name(entry.name)
                or q_lower.replace(" ", "") in bare
                or all(part in name_lower for part in q_lower.split() if len(part) > 2)
            ):
                out.append((entry, 92.0))
                seen.add(entry.ticker)
                if len(out) >= limit:
                    return out

        results = process.extract(q, self._names, scorer=fuzz.WRatio, limit=limit * 2)
        name_to_entry = {e.name: e for e in self._entries}
        for name, score, _ in results:
            if score >= 50 and name in name_to_entry:
                entry = name_to_entry[name]
                if entry.ticker not in seen:
                    out.append((entry, float(score)))
                    seen.add(entry.ticker)

        out.sort(key=lambda x: x[1], reverse=True)
        return out[:limit]

    @property
    def counts(self) -> dict[str, int]:
        us = sum(1 for e in self._entries if e.market == "US")
        ind = sum(1 for e in self._entries if e.market == "IN")
        return {"us": us, "india": ind, "total": len(self._entries)}


resolver = SymbolResolver()
