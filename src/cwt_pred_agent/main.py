from __future__ import annotations

import json

from cwt_pred_agent.agents.data_fetch_agent import DataFetchAgent
from cwt_pred_agent.agents.feedback_agent import FeedbackLoopAgent
from cwt_pred_agent.agents.market_discovery_agent import MarketDiscoveryAgent
from cwt_pred_agent.agents.prediction_agent import PredictionAgent
from cwt_pred_agent.agents.risk_agent import RiskManagementAgent
from cwt_pred_agent.clients.apify_client import ApifyMarketDataClient
from cwt_pred_agent.clients.markets import KalshiClient, PolymarketClient
from cwt_pred_agent.core.config import settings
from cwt_pred_agent.core.hermes_orchestrator import HermesPredictionLoop
from cwt_pred_agent.predictors.kronos_predictor import KronosPredictor
from cwt_pred_agent.utils.logging import setup_logging


def build_app() -> HermesPredictionLoop:
    setup_logging(settings.log_level)
    polymarket = PolymarketClient(base_url=settings.polymarket_api_base)
    kalshi = KalshiClient(base_url=settings.kalshi_api_base)
    apify = ApifyMarketDataClient(token=settings.apify_token)

    return HermesPredictionLoop(
        market_discovery_agent=MarketDiscoveryAgent(polymarket=polymarket, kalshi=kalshi),
        data_fetch_agent=DataFetchAgent(apify=apify),
        prediction_agent=PredictionAgent(predictor=KronosPredictor()),
        risk_agent=RiskManagementAgent(),
        feedback_agent=FeedbackLoopAgent(),
    )


def main() -> None:
    app = build_app()
    assets = ["BTC", "ETH"]
    result = app.run_cycle(assets=assets, bankroll=10_000)
    print(json.dumps([r.__dict__ for r in result], indent=2))


if __name__ == "__main__":
    main()
