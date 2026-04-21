from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


@dataclass(slots=True)
class MarketSignal:
    platform: Literal["polymarket", "kalshi"]
    asset: str
    market_ticker: str
    time_horizon_min: int = 5
    yes_price: float | None = None
    no_price: float | None = None
    volume: float | None = None
    raw_payload: dict = field(default_factory=dict)


@dataclass(slots=True)
class OHLCVBar:
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(slots=True)
class Prediction:
    asset: str
    direction: Literal["up", "down"]
    confidence: float
    expected_edge: float
    model_name: str
    meta: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.confidence = min(max(self.confidence, 0.0), 1.0)


@dataclass(slots=True)
class PositionPlan:
    asset: str
    bankroll: float
    win_probability: float
    market_odds: float
    kelly_fraction: float
    allocated_notional: float
    side: Literal["yes", "no"]


@dataclass(slots=True)
class FeedbackRecord:
    asset: str
    prediction_direction: str
    actual_direction: str
    confidence: float
    pnl: float
    timestamp: datetime = field(default_factory=datetime.utcnow)
