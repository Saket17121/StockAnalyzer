from dataclasses import dataclass, field

from app.models import FactorScore, Rating


def rating_from_score(score: float) -> Rating:
    if score >= 75:
        return "Strong Buy"
    if score >= 60:
        return "Buy"
    if score >= 25:
        return "Sell"
    return "Strong Sell"


def clamp_score(value: float) -> float:
    return max(0.0, min(100.0, value))


def score_higher_better(value: float | None, good: float, ok: float, bad: float) -> float | None:
    if value is None:
        return None
    if value >= good:
        return 85.0
    if value >= ok:
        return 65.0
    if value >= bad:
        return 45.0
    return 25.0


def score_lower_better(value: float | None, good: float, ok: float, bad: float) -> float | None:
    if value is None:
        return None
    if value <= good:
        return 85.0
    if value <= ok:
        return 65.0
    if value <= bad:
        return 45.0
    return 25.0


def weighted_average(scores: list[tuple[float, float]]) -> float:
    """scores: list of (score, weight)"""
    valid = [(s, w) for s, w in scores if s is not None]
    if not valid:
        return 50.0
    total_w = sum(w for _, w in valid)
    if total_w == 0:
        return 50.0
    return sum(s * w for s, w in valid) / total_w


@dataclass
class StockMetrics:
    pe: float | None = None
    peg: float | None = None
    ps: float | None = None
    pb: float | None = None
    ev_ebitda: float | None = None
    ebitda_margin: float | None = None
    operating_margin: float | None = None
    profit_margin: float | None = None
    roe: float | None = None
    revenue_growth: float | None = None
    earnings_growth: float | None = None
    debt_to_equity: float | None = None
    current_ratio: float | None = None
    free_cashflow: float | None = None
    return_6m: float | None = None
    return_12m: float | None = None
    vs_200ma_pct: float | None = None


@dataclass
class ScoringResult:
    overall: float
    rating: Rating
    factors: dict[str, FactorScore] = field(default_factory=dict)


WEIGHTS = {
    "valuation": 0.25,
    "profitability": 0.25,
    "growth": 0.20,
    "financialHealth": 0.15,
    "momentum": 0.15,
}


def score_valuation(m: StockMetrics) -> tuple[float, str]:
    parts: list[tuple[float | None, float]] = []
    notes: list[str] = []

    pe_s = score_lower_better(m.pe, 15, 25, 40) if m.pe and m.pe > 0 else None
    if pe_s is not None:
        parts.append((pe_s, 0.35))
        notes.append(f"P/E {m.pe:.1f}")

    peg_s = score_lower_better(m.peg, 1.0, 1.5, 2.5) if m.peg and m.peg > 0 else None
    if peg_s is not None:
        parts.append((peg_s, 0.25))
        notes.append(f"PEG {m.peg:.2f}")

    ps_s = score_lower_better(m.ps, 2, 5, 10) if m.ps and m.ps > 0 else None
    if ps_s is not None:
        parts.append((ps_s, 0.2))

    ev_s = score_lower_better(m.ev_ebitda, 10, 18, 30) if m.ev_ebitda and m.ev_ebitda > 0 else None
    if ev_s is not None:
        parts.append((ev_s, 0.2))
        notes.append(f"EV/EBITDA {m.ev_ebitda:.1f}")

    score = weighted_average([(s, w) for s, w in parts if s is not None])
    note = "; ".join(notes) if notes else "Limited valuation data"
    return clamp_score(score), note


def score_profitability(m: StockMetrics) -> tuple[float, str]:
    parts: list[tuple[float | None, float]] = []
    if m.ebitda_margin is not None:
        parts.append((score_higher_better(m.ebitda_margin * 100, 25, 15, 5), 0.3))
    if m.operating_margin is not None:
        parts.append((score_higher_better(m.operating_margin * 100, 20, 12, 5), 0.25))
    if m.profit_margin is not None:
        parts.append((score_higher_better(m.profit_margin * 100, 15, 8, 2), 0.25))
    if m.roe is not None:
        parts.append((score_higher_better(m.roe * 100, 20, 12, 5), 0.2))
    score = weighted_average([(s, w) for s, w in parts if s is not None])
    return clamp_score(score), "Margins and ROE assessed"


def score_growth(m: StockMetrics) -> tuple[float, str]:
    parts: list[tuple[float | None, float]] = []
    notes: list[str] = []
    if m.revenue_growth is not None:
        rg = m.revenue_growth * 100 if abs(m.revenue_growth) < 5 else m.revenue_growth
        s = score_higher_better(rg, 15, 8, 0)
        parts.append((s, 0.55))
        notes.append(f"Revenue growth {rg:.1f}%")
    if m.earnings_growth is not None:
        eg = m.earnings_growth * 100 if abs(m.earnings_growth) < 5 else m.earnings_growth
        s = score_higher_better(eg, 15, 5, -10)
        parts.append((s, 0.45))
    score = weighted_average([(s, w) for s, w in parts if s is not None])
    return clamp_score(score), "; ".join(notes) or "Growth data limited"


def score_financial_health(m: StockMetrics) -> tuple[float, str]:
    parts: list[tuple[float | None, float]] = []
    if m.debt_to_equity is not None:
        parts.append((score_lower_better(m.debt_to_equity, 50, 100, 200), 0.4))
    if m.current_ratio is not None:
        parts.append((score_higher_better(m.current_ratio, 2.0, 1.5, 1.0), 0.3))
    if m.free_cashflow is not None:
        fcf_s = 80.0 if m.free_cashflow > 0 else 35.0
        parts.append((fcf_s, 0.3))
    score = weighted_average([(s, w) for s, w in parts if s is not None])
    return clamp_score(score), "Leverage, liquidity, and FCF assessed"


def score_momentum(m: StockMetrics) -> tuple[float, str]:
    parts: list[tuple[float | None, float]] = []
    notes: list[str] = []
    if m.return_6m is not None:
        s = score_higher_better(m.return_6m * 100, 10, 0, -10)
        parts.append((s, 0.35))
        notes.append(f"6m return {m.return_6m * 100:.1f}%")
    if m.return_12m is not None:
        s = score_higher_better(m.return_12m * 100, 15, 5, -15)
        parts.append((s, 0.35))
    if m.vs_200ma_pct is not None:
        s = score_higher_better(m.vs_200ma_pct * 100, 5, 0, -10)
        parts.append((s, 0.3))
    score = weighted_average([(s, w) for s, w in parts if s is not None])
    return clamp_score(score), "; ".join(notes) or "Momentum data limited"


def compute_score(metrics: StockMetrics) -> ScoringResult:
    val_s, val_n = score_valuation(metrics)
    prof_s, prof_n = score_profitability(metrics)
    grow_s, grow_n = score_growth(metrics)
    health_s, health_n = score_financial_health(metrics)
    mom_s, mom_n = score_momentum(metrics)

    factor_scores = {
        "valuation": (val_s, WEIGHTS["valuation"], val_n),
        "profitability": (prof_s, WEIGHTS["profitability"], prof_n),
        "growth": (grow_s, WEIGHTS["growth"], grow_n),
        "financialHealth": (health_s, WEIGHTS["financialHealth"], health_n),
        "momentum": (mom_s, WEIGHTS["momentum"], mom_n),
    }

    # Re-weight if we lack data (use neutral 50 for missing pillars in composite only when all missing)
    weighted_parts: list[tuple[float, float]] = []
    factors: dict[str, FactorScore] = {}
    for name, (score, weight, notes) in factor_scores.items():
        factors[name] = FactorScore(score=round(score, 1), weight=weight, notes=notes)
        weighted_parts.append((score, weight))

    overall = clamp_score(weighted_average(weighted_parts))
    rating = rating_from_score(overall)

    return ScoringResult(overall=round(overall, 1), rating=rating, factors=factors)
