from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    cache_ttl_seconds: int = 3600
    sec_edgar_user_agent: str = "StockAnalysisApp/1.0 (contact@example.com)"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    finnhub_api_key: str | None = None

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
