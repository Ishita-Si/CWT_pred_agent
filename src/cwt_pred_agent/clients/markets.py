from __future__ import annotations

import logging
from collections.abc import Iterable

from cwt_pred_agent.clients.http import HttpClient
from cwt_pred_agent.models.schemas import MarketSignal

logger = logging.getLogger(__name__)


class PolymarketClient:
    def __init__(self, base_url: str, http_client: HttpClient | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.http = http_client or HttpClient()

    def search_5m_crypto_markets(self, assets: Iterable[str]) -> list[MarketSignal]:
        payload = self.http.get_json(f"{self.base_url}/markets")
        rows = payload if isinstance(payload, list) else payload.get("markets", [])
        asset_set = {a.upper() for a in assets}
        results: list[MarketSignal] = []

        for row in rows:
            title = str(row.get("question", "")).upper()
            if "5 MIN" not in title and "NEXT 5" not in title:
                continue
            for asset in asset_set:
                if asset in title:
                    results.append(
                        MarketSignal(
                            platform="polymarket",
                            asset=asset,
                            market_ticker=str(row.get("ticker") or row.get("id", "unknown")),
                            yes_price=_to_float(row.get("lastTradePrice")),
                            no_price=None,
                            volume=_to_float(row.get("volume")),
                            raw_payload=row,
                        )
                    )
                    break

        logger.info("Polymarket 5m signals found: %d", len(results))
        return results


class KalshiClient:
    def __init__(self, base_url: str, http_client: HttpClient | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.http = http_client or HttpClient()

    def search_5m_crypto_markets(self, assets: Iterable[str]) -> list[MarketSignal]:
        payload = self.http.get_json(f"{self.base_url}/markets", params={"limit": 1000})
        rows = payload.get("markets", []) if isinstance(payload, dict) else []
        asset_set = {a.upper() for a in assets}
        results: list[MarketSignal] = []

        for row in rows:
            title = str(row.get("title", "")).upper()
            if "5 MIN" not in title and "NEXT 5" not in title:
                continue
            for asset in asset_set:
                if asset in title:
                    yes_bid = _to_float(row.get("yes_bid"))
                    no_bid = _to_float(row.get("no_bid"))
                    results.append(
                        MarketSignal(
                            platform="kalshi",
                            asset=asset,
                            market_ticker=str(row.get("ticker", "unknown")),
                            yes_price=yes_bid,
                            no_price=no_bid,
                            volume=_to_float(row.get("volume")),
                            raw_payload=row,
                        )
                    )
                    break

        logger.info("Kalshi 5m signals found: %d", len(results))
        return results


def _to_float(value: object) -> float | None:
    try:
        if value is None:
            return None
        return float(value)
    except (TypeError, ValueError):
        return None
