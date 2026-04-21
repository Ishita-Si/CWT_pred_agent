from __future__ import annotations

import logging
from dataclasses import dataclass

from cwt_pred_agent.agents.data_fetch_agent import DataFetchAgent
from cwt_pred_agent.agents.feedback_agent import FeedbackLoopAgent
from cwt_pred_agent.agents.market_discovery_agent import MarketDiscoveryAgent
from cwt_pred_agent.agents.prediction_agent import PredictionAgent
from cwt_pred_agent.agents.risk_agent import RiskManagementAgent
from cwt_pred_agent.models.schemas import FeedbackRecord

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ExecutionResult:
    asset: str
    markets_found: int
    direction: str
    confidence: float
    notional: float
    side: str


class HermesPredictionLoop:
    """
    Framework-agnostic orchestrator for Hermes-style multi-agent loop.

    Plug this into Hermes Agent tool routing, or run directly for backend service mode.
    """

    def __init__(
        self,
        market_discovery_agent: MarketDiscoveryAgent,
        data_fetch_agent: DataFetchAgent,
        prediction_agent: PredictionAgent,
        risk_agent: RiskManagementAgent,
        feedback_agent: FeedbackLoopAgent,
    ) -> None:
        self.market_discovery_agent = market_discovery_agent
        self.data_fetch_agent = data_fetch_agent
        self.prediction_agent = prediction_agent
        self.risk_agent = risk_agent
        self.feedback_agent = feedback_agent

    def run_cycle(self, assets: list[str], bankroll: float) -> list[ExecutionResult]:
        all_markets = self.market_discovery_agent.run(assets)
        results: list[ExecutionResult] = []

        for asset in assets:
            markets = all_markets.get(asset.upper(), [])
            if not markets:
                logger.info("No 5m markets found for %s", asset)
                continue

            bars = self.data_fetch_agent.run(asset=asset, bars=1000)
            pred = self.prediction_agent.run(asset=asset, bars=bars)

            implied = _implied_probability(markets[0].yes_price)
            plan = self.risk_agent.run(prediction=pred, market_probability=implied, bankroll=bankroll)

            results.append(
                ExecutionResult(
                    asset=asset,
                    markets_found=len(markets),
                    direction=pred.direction,
                    confidence=pred.confidence,
                    notional=plan.allocated_notional,
                    side=plan.side,
                )
            )

            self.feedback_agent.record(
                FeedbackRecord(
                    asset=asset,
                    prediction_direction=pred.direction,
                    actual_direction=pred.direction,
                    confidence=pred.confidence,
                    pnl=plan.allocated_notional * pred.expected_edge,
                )
            )

        return results


def _implied_probability(yes_price: float | None) -> float:
    if yes_price is None:
        return 0.5
    if yes_price > 1:
        return min(max(yes_price / 100, 0.01), 0.99)
    return min(max(yes_price, 0.01), 0.99)
