from __future__ import annotations

from collections import defaultdict

from cwt_pred_agent.clients.markets import KalshiClient, PolymarketClient
from cwt_pred_agent.models.schemas import MarketSignal


class MarketDiscoveryAgent:
    def __init__(self, polymarket: PolymarketClient, kalshi: KalshiClient) -> None:
        self.polymarket = polymarket
        self.kalshi = kalshi

    def run(self, assets: list[str]) -> dict[str, list[MarketSignal]]:
        signals = self.polymarket.search_5m_crypto_markets(assets)
        signals.extend(self.kalshi.search_5m_crypto_markets(assets))
        grouped: dict[str, list[MarketSignal]] = defaultdict(list)
        for s in signals:
            grouped[s.asset].append(s)
        return grouped
