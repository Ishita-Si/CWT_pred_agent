from __future__ import annotations

from cwt_pred_agent.models.schemas import PositionPlan, Prediction


class RiskManagementAgent:
    def run(self, prediction: Prediction, market_probability: float, bankroll: float) -> PositionPlan:
        p = min(max(prediction.confidence, 0.01), 0.99)
        b = (1 / max(market_probability, 1e-6)) - 1
        q = 1 - p
        kelly = (b * p - q) / max(b, 1e-8)
        kelly = max(0.0, min(kelly, 0.25))  # cap to 25% per trade

        side = "yes" if prediction.direction == "up" else "no"
        alloc = bankroll * kelly
        return PositionPlan(
            asset=prediction.asset,
            bankroll=bankroll,
            win_probability=p,
            market_odds=market_probability,
            kelly_fraction=round(kelly, 4),
            allocated_notional=round(alloc, 2),
            side=side,
        )
