from app.scoring import StockMetrics, compute_score, rating_from_score


def test_rating_from_score():
    assert rating_from_score(80) == "Strong Buy"
    assert rating_from_score(75) == "Strong Buy"
    assert rating_from_score(74) == "Buy"
    assert rating_from_score(60) == "Buy"
    assert rating_from_score(59) == "Sell"
    assert rating_from_score(25) == "Sell"
    assert rating_from_score(24) == "Strong Sell"


def test_compute_score_strong_company():
    metrics = StockMetrics(
        pe=18,
        peg=1.1,
        ps=4,
        ev_ebitda=12,
        ebitda_margin=0.28,
        operating_margin=0.22,
        profit_margin=0.18,
        roe=0.25,
        revenue_growth=0.12,
        earnings_growth=0.15,
        debt_to_equity=40,
        current_ratio=2.0,
        free_cashflow=1e9,
        return_6m=0.08,
        return_12m=0.18,
        vs_200ma_pct=0.05,
    )
    result = compute_score(metrics)
    assert result.overall >= 60
    assert result.rating in ("Strong Buy", "Buy")


def test_compute_score_weak_company():
    metrics = StockMetrics(
        pe=55,
        peg=3.0,
        debt_to_equity=250,
        current_ratio=0.8,
        free_cashflow=-1e8,
        return_12m=-0.25,
        revenue_growth=-0.05,
    )
    result = compute_score(metrics)
    assert result.overall < 60
