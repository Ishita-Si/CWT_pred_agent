#!/usr/bin/env bash
set -euo pipefail
export PYTHONPATH=src
python -m cwt_pred_agent.main
