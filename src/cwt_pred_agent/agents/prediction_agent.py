from __future__ import annotations

from cwt_pred_agent.models.schemas import OHLCVBar, Prediction
from cwt_pred_agent.predictors.kronos_predictor import KronosPredictor


class PredictionAgent:
    def __init__(self, predictor: KronosPredictor) -> None:
        self.predictor = predictor

    def run(self, asset: str, bars: list[OHLCVBar]) -> Prediction:
        return self.predictor.predict_next_move(asset=asset, bars=bars)
