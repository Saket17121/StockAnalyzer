from typing import Any, Literal

from pydantic import BaseModel, Field

Rating = Literal["Strong Buy", "Buy", "Sell", "Strong Sell"]


class SymbolMatch(BaseModel):
    ticker: str
    name: str
    exchange: str | None = None
    score: float | None = None


class FactorScore(BaseModel):
    score: float
    weight: float
    notes: str


class MetricItem(BaseModel):
    key: str
    label: str
    value: str | None = None
    yoy: str | None = None
    margin: str | None = None


class ScenarioItem(BaseModel):
    name: str
    assumption: str
    impliedReturnPct: float | None = None


class DealItem(BaseModel):
    date: str | None = None
    type: str
    headline: str
    source: str | None = None


class TermExplained(BaseModel):
    term: str
    definition: str


class FundamentalsSection(BaseModel):
    metrics: list[MetricItem] = Field(default_factory=list)
    narrative: str = ""


class ValuationSection(BaseModel):
    metrics: list[MetricItem] = Field(default_factory=list)
    narrative: str = ""


class FutureOutlookSection(BaseModel):
    disclaimer: str = "Scenarios are model-based, not guarantees."
    consensusTarget: dict[str, Any] | None = None
    scenarios: list[ScenarioItem] = Field(default_factory=list)
    narrative: str = ""


class AnalysisSections(BaseModel):
    fundamentals: FundamentalsSection
    valuation: ValuationSection
    futureOutlook: FutureOutlookSection
    dealsAndActions: list[DealItem] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)


class AnalysisResponse(BaseModel):
    ticker: str
    companyName: str
    exchange: str | None = None
    asOf: str
    rating: Rating
    score: float
    summary: str
    factors: dict[str, FactorScore]
    sections: AnalysisSections
    termsExplained: list[TermExplained] = Field(default_factory=list)
    dataGaps: list[str] = Field(default_factory=list)
    price: float | None = None
    currency: str | None = None
