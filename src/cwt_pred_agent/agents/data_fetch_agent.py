from __future__ import annotations

from cwt_pred_agent.clients.apify_client import ApifyMarketDataClient
from cwt_pred_agent.models.schemas import OHLCVBar


class DataFetchAgent:
    def __init__(self, apify: ApifyMarketDataClient) -> None:
        self.apify = apify

    def run(self, asset: str, bars: int = 1000) -> list[OHLCVBar]:
        return self.apify.fetch_last_bars(asset=asset, limit=bars)
