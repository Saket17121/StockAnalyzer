import pytest

from app.symbols import SymbolEntry, SymbolResolver, _normalize_name


@pytest.fixture
def resolver_with_data():
    r = SymbolResolver()
    r._entries = [
        SymbolEntry(ticker="AAPL", name="Apple Inc.", market="US", exchange="NASDAQ", cik="1"),
        SymbolEntry(ticker="MSFT", name="Microsoft Corporation", market="US", exchange="NASDAQ", cik="2"),
        SymbolEntry(
            ticker="TATAMOTORS.NS",
            name="Tata Motors Ltd.",
            market="IN",
            exchange="NSE",
        ),
    ]
    r._rebuild_indexes()
    return r


def test_ticker_resolve(resolver_with_data):
    matches = resolver_with_data.search("AAPL")
    assert len(matches) == 1
    assert matches[0][0].ticker == "AAPL"


def test_name_resolve(resolver_with_data):
    matches = resolver_with_data.search("Apple")
    assert matches
    assert matches[0][0].ticker == "AAPL"


def test_microsoft_name(resolver_with_data):
    matches = resolver_with_data.search("Microsoft Corporation")
    assert matches[0][0].ticker == "MSFT"


def test_tata_motors_india(resolver_with_data):
    matches = resolver_with_data.search("tata motors")
    assert matches
    assert matches[0][0].ticker == "TATAMOTORS.NS"
    assert matches[0][0].market == "IN"


def test_tata_motors_bare_symbol(resolver_with_data):
    entry = resolver_with_data.resolve_query("TATAMOTORS")
    assert entry is not None
    assert entry.ticker == "TATAMOTORS.NS"


def test_normalize_name():
    assert _normalize_name("Tata Motors Ltd.") == "tata motors"
