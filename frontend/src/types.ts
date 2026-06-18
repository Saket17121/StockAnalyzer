export type Rating = "Strong Buy" | "Buy" | "Sell" | "Strong Sell";

export interface SymbolMatch {
  ticker: string;
  name: string;
  exchange?: string | null;
  score?: number | null;
}

export interface FactorScore {
  score: number;
  weight: number;
  notes: string;
}

export interface MetricItem {
  key: string;
  label: string;
  value?: string | null;
  yoy?: string | null;
  margin?: string | null;
}

export interface ScenarioItem {
  name: string;
  assumption: string;
  impliedReturnPct?: number | null;
}

export interface DealItem {
  date?: string | null;
  type: string;
  headline: string;
  source?: string | null;
}

export interface TermExplained {
  term: string;
  definition: string;
}

export interface AnalysisResponse {
  ticker: string;
  companyName: string;
  exchange?: string | null;
  asOf: string;
  rating: Rating;
  score: number;
  summary: string;
  factors: Record<string, FactorScore>;
  sections: {
    fundamentals: { metrics: MetricItem[]; narrative: string };
    valuation: { metrics: MetricItem[]; narrative: string };
    futureOutlook: {
      disclaimer: string;
      consensusTarget?: Record<string, unknown> | null;
      scenarios: ScenarioItem[];
      narrative: string;
    };
    dealsAndActions: DealItem[];
    risks: string[];
  };
  termsExplained: TermExplained[];
  dataGaps: string[];
  price?: number | null;
  currency?: string | null;
}
