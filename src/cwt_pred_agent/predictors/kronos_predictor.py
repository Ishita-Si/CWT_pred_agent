from __future__ import annotations

import logging
from statistics import mean

from cwt_pred_agent.models.schemas import OHLCVBar, Prediction

logger = logging.getLogger(__name__)


class KronosPredictor:
    """
    Adapter for Kronos.

    If Kronos is installed, replace the heuristic in `predict_next_move` with
    actual Kronos inference calls. This class keeps a stable interface for agent flow.
    """

    model_name = "kronos-adapter-v0"

    def predict_next_move(self, asset: str, bars: list[OHLCVBar]) -> Prediction:
        if len(bars) < 20:
            logger.warning("Insufficient bars for %s. Falling back to neutral confidence.", asset)
            return Prediction(
                asset=asset,
                direction="up",
                confidence=0.5,
                expected_edge=0.0,
                model_name=self.model_name,
                meta={"reason": "insufficient_data"},
            )

        closes = [b.close for b in bars[-100:]]
        fast = mean(closes[-10:])
        slow = mean(closes[-40:])
        momentum = (fast - slow) / max(slow, 1e-8)

        direction = "up" if momentum >= 0 else "down"
        confidence = min(0.5 + abs(momentum) * 20, 0.95)
        edge = (confidence - 0.5) * 2

        return Prediction(
            asset=asset,
            direction=direction,
            confidence=round(confidence, 4),
            expected_edge=round(edge, 4),
            model_name=self.model_name,
            meta={"momentum": round(momentum, 6), "bars_used": len(closes)},
        )
