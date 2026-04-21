# CrowdWisdomTrading Predictions Agent

Backend Python project that implements a **multi-agent prediction flow** for short-horizon crypto event markets (Polymarket + Kalshi), with data fetching via Apify, prediction via Kronos adapter, Kelly-based risk sizing, and loop feedback.

## What is implemented

- **Market discovery agent**
  - Searches for BTC / ETH 5-minute horizon markets on:
    - Polymarket
    - Kalshi
- **Data fetch agent**
  - Pulls the last `N` bars (`1000` default) through an Apify integration point.
  - Includes a synthetic fallback for local/offline development.
- **Prediction agent**
  - Uses a `KronosPredictor` adapter class.
  - Current implementation is a momentum-based placeholder with stable interface for Kronos model wiring.
- **Risk management agent**
  - Uses Kelly criterion sizing with hard max cap (25% of bankroll/trade).
- **Feedback loop agent**
  - Stores trade outcomes and exposes rolling hit-rate / pnl summary.
- **Hermes-style orchestrator**
  - Runs discovery -> fetch -> predict -> risk -> feedback in one loop.

## Architecture

```text
HermesPredictionLoop
  ├── MarketDiscoveryAgent
  │     ├── PolymarketClient
  │     └── KalshiClient
  ├── DataFetchAgent
  │     └── ApifyMarketDataClient
  ├── PredictionAgent
  │     └── KronosPredictor (adapter)
  ├── RiskManagementAgent (Kelly)
  └── FeedbackLoopAgent
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

Set your keys in `.env`:
- `OPENROUTER_API_KEY`
- `APIFY_TOKEN`

## Run

```bash
python -m cwt_pred_agent.main
```

## Hermes Agent integration notes

This project keeps the orchestration in `HermesPredictionLoop` so you can attach it to a Hermes Agent runtime/tool router:

- Wrap `run_cycle` as a Hermes tool call.
- Route user prompts (e.g. “Find best BTC 5m trade”) to tool execution.
- Use OpenRouter model provider (`OPENROUTER_MODEL`) for reasoning/planning messages.

## Scale ideas implemented/ready

1. **More assets**
   - Add symbols to `assets` list in runtime call.
2. **Cross-horizon arbitrage signal**
   - Extend market discovery to join:
     - 15m directional markets
     - 3x successive 5m directional markets
   - Compare implied probabilities and expected edge.
3. **Visibility layer**
   - Add FastAPI endpoint returning:
     - latest predictions
     - Kelly allocations
     - feedback hit rate
4. **Model upgrade**
   - Replace current predictor body with direct Kronos inference API/model call.

## Reliability

- Retries with exponential backoff for HTTP calls (`tenacity`).
- Structured logging.
- Defensive parsing + synthetic fallback for missing market data.

## Next steps (recommended)

- Add live order execution adapters (Polymarket/Kalshi authenticated clients).
- Persist feedback history to Postgres.
- Add nightly backtest job + calibration for confidence-to-probability mapping.
- Add guardrails (max daily drawdown, per-asset limits, cooldowns).
