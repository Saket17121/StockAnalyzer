import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.analyzer import analyze_ticker
from app.cache import TTLCache
from app.config import settings
from app.models import AnalysisResponse, SymbolMatch
from app.symbols import resolver

analysis_cache: TTLCache[AnalysisResponse] = TTLCache(settings.cache_ttl_seconds)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await resolver.load()
    yield


app = FastAPI(title="Stock Analysis API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok", "symbolsLoaded": len(resolver._entries), **resolver.counts}


@app.get("/api/search", response_model=list[SymbolMatch])
def search(q: str = Query(..., min_length=1)):
    matches = resolver.search(q, limit=10)
    return [
        SymbolMatch(
            ticker=e.ticker,
            name=e.name,
            exchange=e.exchange,
            score=score,
        )
        for e, score in matches
    ]


@app.get("/api/resolve/{query:path}", response_model=SymbolMatch)
def resolve(query: str):
    matches = resolver.search(query, limit=1)
    if not matches:
        raise HTTPException(status_code=404, detail="Company not found")
    entry, score = matches[0]
    return SymbolMatch(ticker=entry.ticker, name=entry.name, score=score)


@app.get("/api/analyze/{ticker:path}", response_model=AnalysisResponse)
async def analyze(ticker: str):
    entry = resolver.resolve_query(ticker)
    if not entry:
        raise HTTPException(status_code=404, detail="Company not found")

    yf_symbol = entry.ticker.upper()
    cached = analysis_cache.get(yf_symbol)
    if cached:
        return cached

    try:
        result = await asyncio.to_thread(analyze_ticker, yf_symbol)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to fetch stock data: {exc}") from exc

    analysis_cache.set(yf_symbol, result)
    return result
