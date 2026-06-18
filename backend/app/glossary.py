from app.models import TermExplained

GLOSSARY: dict[str, str] = {
    "EBITDA": (
        "Earnings before interest, taxes, depreciation, and amortization. "
        "Measures operating cash generation before non-cash charges; used in EV/EBITDA."
    ),
    "EBIT": "Earnings before interest and taxes; core operating profit.",
    "EPS": "Earnings per share; net income divided by shares outstanding.",
    "P/E": "Price-to-earnings ratio; price divided by EPS. Lower can mean cheaper vs earnings.",
    "EV/EBITDA": "Enterprise value divided by EBITDA; common valuation multiple.",
    "FCF": "Free cash flow; operating cash flow minus capital expenditures.",
    "ROE": "Return on equity; net income divided by shareholders' equity.",
    "ROIC": "Return on invested capital; measures efficiency of capital deployment.",
    "Beta": "Sensitivity to market moves; above 1 means more volatile than the index.",
}


def terms_for_keys(keys: list[str]) -> list[TermExplained]:
    seen: set[str] = set()
    result: list[TermExplained] = []
    for key in keys:
        term = key.upper() if key in ("eps", "fcf", "roe", "roic") else key
        if term in GLOSSARY and term not in seen:
            seen.add(term)
            result.append(TermExplained(term=term, definition=GLOSSARY[term]))
        elif key in GLOSSARY and key not in seen:
            seen.add(key)
            result.append(TermExplained(term=key, definition=GLOSSARY[key]))
    return result
