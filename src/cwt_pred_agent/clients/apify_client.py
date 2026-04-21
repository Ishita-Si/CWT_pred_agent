from __future__ import annotations

import logging
from datetime import UTC, datetime

from cwt_pred_agent.clients.http import HttpClient
from cwt_pred_agent.models.schemas import OHLCVBar

logger = logging.getLogger(__name__)


class ApifyMarketDataClient:
    """
    Lightweight Apify integration.

    In production, point this to your preferred Apify actor endpoint that returns
    OHLCV data for crypto assets.
    """

    def __init__(self, token: str, http_client: HttpClient | None = None) -> None:
        self.token = token
        self.http = http_client or HttpClient()
        self.base = "https://api.apify.com/v2"

    def fetch_last_bars(self, asset: str, limit: int = 1000) -> list[OHLCVBar]:
        # Example dataset endpoint pattern. Replace actor/task IDs with your deployment.
        # This fallback returns synthetic bars if token is absent, so local development still works.
        if not self.token:
            logger.warning("APIFY_TOKEN not configured, returning synthetic bars for %s", asset)
            return _synthetic_bars(limit=limit)

        url = f"{self.base}/datasets/crypto-bars/items"
        rows = self.http.get_json(
            url,
            params={"token": self.token, "asset": asset.upper(), "limit": limit, "clean": True},
        )
        result: list[OHLCVBar] = []
        if not isinstance(rows, list):
            logger.warning("Unexpected Apify payload shape. Returning synthetic bars")
            return _synthetic_bars(limit=limit)

        for row in rows:
            try:
                result.append(
                    OHLCVBar(
                        ts=datetime.fromisoformat(str(row["ts"]).replace("Z", "+00:00")),
                        open=float(row["open"]),
                        high=float(row["high"]),
                        low=float(row["low"]),
                        close=float(row["close"]),
                        volume=float(row.get("volume", 0.0)),
                    )
                )
            except Exception:
                continue

        return result or _synthetic_bars(limit=limit)


def _synthetic_bars(limit: int) -> list[OHLCVBar]:
    base = 50_000.0
    bars: list[OHLCVBar] = []
    now = datetime.now(UTC)
    for i in range(limit):
        drift = ((i % 7) - 3) * 3.2
        close = base + drift + i * 0.4
        open_ = close - 2.0
        bars.append(
            OHLCVBar(
                ts=now,
                open=open_,
                high=close + 3.0,
                low=open_ - 2.0,
                close=close,
                volume=100 + i,
            )
        )
    return bars
