from cwt_pred_agent.agents.risk_agent import RiskManagementAgent
from cwt_pred_agent.models.schemas import Prediction


def test_kelly_fraction_bounds() -> None:
    agent = RiskManagementAgent()
    pred = Prediction(
        asset="BTC",
        direction="up",
        confidence=0.7,
        expected_edge=0.1,
        model_name="t",
    )
    plan = agent.run(prediction=pred, market_probability=0.55, bankroll=10_000)
    assert 0 <= plan.kelly_fraction <= 0.25
    assert plan.allocated_notional >= 0
