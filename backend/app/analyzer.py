from datetime import datetime, timezone

from app.data.fetcher import RawStockData, fetch_stock
from app.glossary import terms_for_keys
from app.models import (
    AnalysisResponse,
    AnalysisSections,
    DealItem,
    FactorScore,
    FundamentalsSection,
    FutureOutlookSection,
    MetricItem,
    ScenarioItem,
    ValuationSection,
)
from app.scoring import ScoringResult, compute_score


def _build_scenarios(price: float | None, growth: float | None, pe: float | None) -> list[ScenarioItem]:
    g = (growth or 0.08) * 100 if growth and abs(growth) < 2 else (growth or 8)
    base_pe = pe if pe and pe > 0 else 20
    return [
        ScenarioItem(
            name="Bull",
            assumption=f"EPS/revenue growth ~{g * 1.5:.0f}%, modest multiple expansion",
            impliedReturnPct=round(min(40, g * 1.2 + 8), 1),
        ),
        ScenarioItem(
            name="Base",
            assumption=f"Growth ~{g:.0f}%, valuation multiples stable",
            impliedReturnPct=round(g * 0.6, 1),
        ),
        ScenarioItem(
            name="Bear",
            assumption="Slower growth and multiple compression",
            impliedReturnPct=round(-min(30, abs(g * 0.8) + 5), 1),
        ),
    ]


def _build_summary(ticker: str, name: str, result: ScoringResult) -> str:
    top = max(result.factors.items(), key=lambda x: x[1].score)
    weak = min(result.factors.items(), key=lambda x: x[1].score)
    return (
        f"{name} ({ticker}) receives a **{result.rating}** rating with an overall score of "
        f"{result.overall:.0f}/100. Strongest factor: {top[0]} ({top[1].score:.0f}). "
        f"Weakest factor: {weak[0]} ({weak[1].score:.0f}). "
        "This is automated research output, not investment advice."
    )


def _deals_from_news(raw: RawStockData) -> list[DealItem]:
    keywords = ("acqui", "merger", "deal", "partnership", "divest", "buyout", "takeover")
    deals: list[DealItem] = []
    for item in raw.news:
        title = item.get("title", "")
        lower = title.lower()
        if any(k in lower for k in keywords):
            deals.append(
                DealItem(
                    date=item.get("date"),
                    type="Corporate action",
                    headline=title,
                    source=item.get("publisher") or "News",
                )
            )
    if not deals and raw.news:
        deals.append(
            DealItem(
                date=raw.news[0].get("date"),
                type="News",
                headline=raw.news[0].get("title", "Recent company news"),
                source=raw.news[0].get("publisher") or "Yahoo Finance",
            )
        )
    return deals[:5]


def _risks(raw: RawStockData, result: ScoringResult) -> list[str]:
    risks: list[str] = []
    if raw.metrics.pe and raw.metrics.pe > 35:
        risks.append(f"Elevated P/E ({raw.metrics.pe:.1f}) vs typical market levels")
    if raw.metrics.debt_to_equity and raw.metrics.debt_to_equity > 150:
        risks.append(f"High debt-to-equity ({raw.metrics.debt_to_equity:.0f}%)")
    if raw.metrics.return_12m is not None and raw.metrics.return_12m < -0.15:
        risks.append("Weak 12-month price momentum")
    if result.factors.get("growth") and result.factors["growth"].score < 45:
        risks.append("Subdued revenue or earnings growth")
    if raw.sector:
        risks.append(f"Sector exposure: {raw.sector}")
    if not risks:
        risks.append("General market and company-specific risks apply")
    return risks


def build_analysis(raw: RawStockData) -> AnalysisResponse:
    result = compute_score(raw.metrics)
    now = datetime.now(timezone.utc).isoformat()

    consensus = None
    if raw.target_mean and raw.price:
        upside = ((raw.target_mean - raw.price) / raw.price) * 100
        consensus = {
            "mean": raw.target_mean,
            "high": raw.target_high,
            "low": raw.target_low,
            "currency": raw.currency,
            "impliedUpsidePct": round(upside, 1),
        }

    fund_metrics = [MetricItem(**m) for m in raw.fundamentals_metrics]
    val_metrics = [MetricItem(**m) for m in raw.valuation_metrics]

    return AnalysisResponse(
        ticker=raw.ticker,
        companyName=raw.company_name,
        exchange=raw.exchange,
        asOf=now,
        rating=result.rating,
        score=result.overall,
        summary=_build_summary(raw.ticker, raw.company_name, result),
        factors={k: FactorScore(score=v.score, weight=v.weight, notes=v.notes) for k, v in result.factors.items()},
        sections=AnalysisSections(
            fundamentals=FundamentalsSection(
                metrics=fund_metrics,
                narrative=(
                    f"{raw.company_name} operates in {raw.sector or 'N/A'} ({raw.industry or 'N/A'}). "
                    f"Key profitability and cash metrics are summarized above."
                ),
            ),
            valuation=ValuationSection(
                metrics=val_metrics,
                narrative=(
                    f"Trading at P/E {raw.metrics.pe:.1f}." if raw.metrics.pe else "Valuation multiples vary; see metrics."
                ),
            ),
            futureOutlook=FutureOutlookSection(
                consensusTarget=consensus,
                scenarios=_build_scenarios(raw.price, raw.metrics.revenue_growth, raw.metrics.pe),
                narrative=(
                    f"Analyst mean target: {raw.currency or 'USD'} {raw.target_mean:.2f}."
                    if raw.target_mean
                    else "Forward scenarios use growth and multiple assumptions from public data."
                ),
            ),
            dealsAndActions=_deals_from_news(raw),
            risks=_risks(raw, result),
        ),
        termsExplained=terms_for_keys(["EBITDA", "EPS", "P/E", "EV/EBITDA", "FCF", "ROE", "Beta"]),
        dataGaps=raw.data_gaps,
        price=raw.price,
        currency=raw.currency,
    )


def analyze_ticker(ticker: str) -> AnalysisResponse:
    raw = fetch_stock(ticker)
    return build_analysis(raw)
