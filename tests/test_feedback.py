from cwt_pred_agent.agents.feedback_agent import FeedbackLoopAgent
from cwt_pred_agent.models.schemas import FeedbackRecord


def test_feedback_summary() -> None:
    agent = FeedbackLoopAgent()
    agent.record(FeedbackRecord(asset="BTC", prediction_direction="up", actual_direction="up", confidence=0.6, pnl=10))
    agent.record(FeedbackRecord(asset="ETH", prediction_direction="up", actual_direction="down", confidence=0.6, pnl=-5))
    summary = agent.summary()
    assert summary["trades"] == 2
    assert summary["hit_rate"] == 0.5
