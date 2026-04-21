from __future__ import annotations

from collections import deque

from cwt_pred_agent.models.schemas import FeedbackRecord


class FeedbackLoopAgent:
    def __init__(self, max_records: int = 5000) -> None:
        self.history: deque[FeedbackRecord] = deque(maxlen=max_records)

    def record(self, row: FeedbackRecord) -> None:
        self.history.append(row)

    def summary(self) -> dict:
        if not self.history:
            return {"trades": 0, "hit_rate": 0.0, "avg_pnl": 0.0}

        wins = sum(1 for r in self.history if r.prediction_direction == r.actual_direction)
        hit_rate = wins / len(self.history)
        avg_pnl = sum(r.pnl for r in self.history) / len(self.history)
        return {"trades": len(self.history), "hit_rate": round(hit_rate, 4), "avg_pnl": round(avg_pnl, 4)}
