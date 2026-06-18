from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

import httpx
import yfinance as yf

from app.config import settings
from app.scoring import StockMetrics


def _safe_float(val) -> float | None:
    if val is None:
        return None
    try:
        f = float(val)
        if f != f:  # NaN
            return None
        return f
    except (TypeError, ValueError):
        return None


def _fmt_large(n: float | None) -> str | None:
    if n is None:
        return None
    abs_n = abs(n)
    if abs_n >= 1e12:
        return f"{n / 1e12:.2f}T"
    if abs_n >= 1e9:
        return f"{n / 1e9:.2f}B"
    if abs_n >= 1e6:
        return f"{n / 1e6:.2f}M"
    if abs_n >= 1e3:
        return f"{n / 1e3:.2f}K"
    return f"{n:.2f}"


def _pct_str(val: float | None) -> str | None:
    if val is None:
        return None
    pct = val * 100 if abs(val) <= 1.5 else val
    sign = "+" if pct > 0 else ""
    return f"{sign}{pct:.1f}%"


@dataclass
class RawStockData:
    ticker: str
    company_name: str
    exchange: str | None
    price: float | None
    currency: str | None
    metrics: StockMetrics
    fundamentals_metrics: list[dict] = field(default_factory=list)
    valuation_metrics: list[dict] = field(default_factory=list)
    data_gaps: list[str] = field(default_factory=list)
    target_mean: float | None = None
    target_high: float | None = None
    target_low: float | None = None
    news: list[dict] = field(default_factory=list)
    sector: str | None = None
    industry: str | None = None
    ebitda: float | None = None
    revenue: float | None = None
    beta: float | None = None
    fifty_two_week_high: float | None = None
    fifty_two_week_low: float | None = None


def _period_return(hist, months: int) -> float | None:
    if hist is None or hist.empty:
        return None
    days = months * 21
    if len(hist) < 2:
        return None
    end = hist["Close"].iloc[-1]
    start_idx = max(0, len(hist) - days - 1)
    start = hist["Close"].iloc[start_idx]
    if start and start != 0:
        return (end - start) / start
    return None


def fetch_stock(ticker: str) -> RawStockData:
    sym = ticker.upper().strip()
    # yfinance uses TATAMOTORS.NS for NSE; only US class shares use BRK-B style
    if sym.endswith((".NS", ".BO")) or "." not in sym:
        yf_sym = sym
    else:
        yf_sym = sym.replace(".", "-")
    stock = yf.Ticker(yf_sym)
    info = stock.info or {}
    gaps: list[str] = []

    company_name = info.get("longName") or info.get("shortName") or sym
    exchange = info.get("exchange")
    price = _safe_float(info.get("currentPrice") or info.get("regularMarketPrice"))
    currency = info.get("currency", "USD")

    hist = stock.history(period="2y")
    return_6m = _period_return(hist, 6)
    return_12m = _period_return(hist, 12)

    ma200 = _safe_float(info.get("twoHundredDayAverage"))
    vs_200ma = None
    if price and ma200 and ma200 != 0:
        vs_200ma = (price - ma200) / ma200

    ebitda = _safe_float(info.get("ebitda"))
    revenue = _safe_float(info.get("totalRevenue"))

    metrics = StockMetrics(
        pe=_safe_float(info.get("trailingPE") or info.get("forwardPE")),
        peg=_safe_float(info.get("pegRatio")),
        ps=_safe_float(info.get("priceToSalesTrailing12Months")),
        pb=_safe_float(info.get("priceToBook")),
        ev_ebitda=_safe_float(info.get("enterpriseToEbitda")),
        ebitda_margin=_safe_float(info.get("ebitdaMargins")),
        operating_margin=_safe_float(info.get("operatingMargins")),
        profit_margin=_safe_float(info.get("profitMargins")),
        roe=_safe_float(info.get("returnOnEquity")),
        revenue_growth=_safe_float(info.get("revenueGrowth")),
        earnings_growth=_safe_float(info.get("earningsGrowth")),
        debt_to_equity=_safe_float(info.get("debtToEquity")),
        current_ratio=_safe_float(info.get("currentRatio")),
        free_cashflow=_safe_float(info.get("freeCashflow")),
        return_6m=return_6m,
        return_12m=return_12m,
        vs_200ma_pct=vs_200ma,
    )

    if ebitda is None:
        gaps.append("ebitda")

    fund: list[dict] = []
    if revenue is not None:
        fund.append({"key": "revenue", "label": "Revenue (TTM)", "value": _fmt_large(revenue), "yoy": _pct_str(metrics.revenue_growth)})
    if ebitda is not None:
        margin = (ebitda / revenue * 100) if revenue else None
        fund.append(
            {
                "key": "ebitda",
                "label": "EBITDA (TTM)",
                "value": _fmt_large(ebitda),
                "margin": f"{margin:.1f}%" if margin is not None else None,
            }
        )
    eps = _safe_float(info.get("trailingEps"))
    if eps is not None:
        fund.append({"key": "eps", "label": "EPS (TTM)", "value": f"{eps:.2f}"})
    if metrics.profit_margin is not None:
        fund.append({"key": "netMargin", "label": "Net margin", "value": f"{metrics.profit_margin * 100:.1f}%"})
    if metrics.roe is not None:
        fund.append({"key": "roe", "label": "ROE", "value": f"{metrics.roe * 100:.1f}%"})
    fcf = metrics.free_cashflow
    if fcf is not None:
        fund.append({"key": "fcf", "label": "Free cash flow", "value": _fmt_large(fcf)})
    beta = _safe_float(info.get("beta"))
    if beta is not None:
        fund.append({"key": "beta", "label": "Beta", "value": f"{beta:.2f}"})

    val: list[dict] = []
    if metrics.pe is not None and metrics.pe > 0:
        val.append({"key": "pe", "label": "P/E (TTM)", "value": f"{metrics.pe:.2f}"})
    if metrics.peg is not None and metrics.peg > 0:
        val.append({"key": "peg", "label": "PEG", "value": f"{metrics.peg:.2f}"})
    if metrics.ev_ebitda is not None:
        val.append({"key": "evEbitda", "label": "EV/EBITDA", "value": f"{metrics.ev_ebitda:.2f}"})
    if metrics.ps is not None:
        val.append({"key": "ps", "label": "P/S", "value": f"{metrics.ps:.2f}"})
    if metrics.pb is not None:
        val.append({"key": "pb", "label": "P/B", "value": f"{metrics.pb:.2f}"})

    news_items: list[dict] = []
    try:
        for item in (stock.news or [])[:8]:
            title = item.get("title", "")
            if not title:
                continue
            content = item.get("content", {}) or {}
            pub = content.get("pubDate") or item.get("providerPublishTime")
            date_str = None
            if pub:
                try:
                    if isinstance(pub, (int, float)):
                        date_str = datetime.fromtimestamp(pub, tz=timezone.utc).strftime("%Y-%m-%d")
                    else:
                        date_str = str(pub)[:10]
                except Exception:
                    pass
            news_items.append({"title": title, "date": date_str, "publisher": content.get("provider", {}).get("displayName")})
    except Exception:
        pass

    return RawStockData(
        ticker=yf_sym,
        company_name=company_name,
        exchange=exchange,
        price=price,
        currency=currency,
        metrics=metrics,
        fundamentals_metrics=fund,
        valuation_metrics=val,
        data_gaps=gaps,
        target_mean=_safe_float(info.get("targetMeanPrice")),
        target_high=_safe_float(info.get("targetHighPrice")),
        target_low=_safe_float(info.get("targetLowPrice")),
        news=news_items,
        sector=info.get("sector"),
        industry=info.get("industry"),
        ebitda=ebitda,
        revenue=revenue,
        beta=beta,
        fifty_two_week_high=_safe_float(info.get("fiftyTwoWeekHigh")),
        fifty_two_week_low=_safe_float(info.get("fiftyTwoWeekLow")),
    )


async def fetch_finnhub_news(ticker: str) -> list[dict]:
    if not settings.finnhub_api_key:
        return []
    url = "https://finnhub.io/api/v1/company-news"
    params = {
        "symbol": ticker,
        "from": (datetime.now(timezone.utc)).strftime("%Y-%m-%d"),
        "to": (datetime.now(timezone.utc)).strftime("%Y-%m-%d"),
        "token": settings.finnhub_api_key,
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            if resp.status_code != 200:
                return []
            items = resp.json()[:5]
            return [{"title": i.get("headline", ""), "date": datetime.fromtimestamp(i["datetime"], tz=timezone.utc).strftime("%Y-%m-%d") if i.get("datetime") else None, "source": "Finnhub"} for i in items if i.get("headline")]
    except Exception:
        return []
