from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(slots=True)
class Settings:
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    openrouter_model: str = os.getenv(
        "OPENROUTER_MODEL", "meta-llama/llama-3.3-8b-instruct:free"
    )
    apify_token: str = os.getenv("APIFY_TOKEN", "")
    polymarket_api_base: str = os.getenv("POLYMARKET_API_BASE", "https://gamma-api.polymarket.com")
    kalshi_api_base: str = os.getenv("KALSHI_API_BASE", "https://trading-api.kalshi.com/trade-api/v2")
    kline_source: str = os.getenv("KLINE_SOURCE", "binance")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
