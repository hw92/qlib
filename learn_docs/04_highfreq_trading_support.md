# Module 04: High-Frequency Trading Support

## Overview

Qlib provides comprehensive support for high-frequency (HFT) and medium-frequency trading through its **Nested Decision Execution Framework**. This unique architecture allows combining strategies at different time frequencies.

## Supported Frequencies

| Frequency | Data Support | Strategy Support | Use Case |
|-----------|--------------|------------------|----------|
| **Weekly** | Full | Full | Portfolio rebalancing |
| **Daily** | Full | Full | Standard trading |
| **30-minute** | Full | Full | Intraday positions |
| **5-minute** | Full | Full | RL order execution |
| **1-minute** | Full | Full | High-frequency trading |
| **Tick/Orderbook** | Supported | Supported | Ultra-HFT research |

## Nested Decision Execution Framework

### Concept

The key innovation is **multi-level nested strategies** - combining decisions at different frequencies:

```
┌─────────────────────────────────────────────────────────────────┐
│  Level 1: OUTER STRATEGY (Lower Frequency)                      │
│  Weekly/Daily portfolio decisions                               │
│  "WHAT to trade" - Stock selection, weights                     │
│                           │                                     │
│                           ▼                                     │
│  Level 2: INNER STRATEGY (Higher Frequency)                     │
│  Daily/Intraday execution decisions                             │
│  "HOW to trade" - Order timing, sizing                          │
│                           │                                     │
│                           ▼                                     │
│  Level 3: EXECUTION (Highest Frequency)                         │
│  Minute-level order execution                                   │
│  "WHEN to trade" - Optimal execution                            │
└─────────────────────────────────────────────────────────────────┘
```

### Example: Weekly Portfolio + Daily Execution

```python
from qlib.backtest import backtest, executor
from qlib.contrib.strategy import TopkDropoutStrategy
from qlib.contrib.strategy.rule_strategy import SBBStrategyEMA

# Level 1: Weekly portfolio strategy
outer_strategy = TopkDropoutStrategy(
    topk=50,
    n_drop=5,
    signal=weekly_predictions,
)

# Level 2: Daily execution strategy
inner_strategy_config = {
    "class": "SBBStrategyEMA",
    "kwargs": {"instruments": "csi300", "freq": "day"}
}

# Nested executor configuration
outer_executor = executor.SimulatorExecutor(
    time_per_step="week",
    inner_executor=executor.SimulatorExecutor(
        time_per_step="day",
        inner_strategy=inner_strategy_config,
    )
)
```

### Example: Daily Portfolio + Minute Execution

```python
# Daily portfolio decisions executed at minute level
outer_executor = executor.SimulatorExecutor(
    time_per_step="day",
    generate_portfolio_metrics=True,
)

inner_executor = executor.SimulatorExecutor(
    time_per_step="1min",
    inner_strategy={"class": "TWAPStrategy"},
)
```

## High-Frequency Data

### Getting HF Data

```bash
# 1-minute data for China market
python -m qlib.cli.data qlib_data \
    --target_dir ~/.qlib/qlib_data/cn_data_1min \
    --region cn \
    --interval 1min

# 5-minute data for RL examples
python -m qlib.cli.data qlib_data \
    --target_dir ./data/bin \
    --region hs300 \
    --interval 5min
```

### HF Data Components

**Location:** `qlib/contrib/data/`

| Component | File | Purpose |
|-----------|------|---------|
| HF Handler | `highfreq_handler.py` | Process minute-level data |
| HF Processor | `highfreq_processor.py` | Feature engineering for HF |
| HF Provider | `highfreq_provider.py` | Data access layer |
| HF Ops | `../ops/high_freq.py` | Custom HF operators |

### HF Configuration

```python
from qlib.config import HIGH_FREQ_CONFIG

# Initialize Qlib for high-frequency
qlib.init(
    provider_uri="~/.qlib/qlib_data/cn_data_1min",
    region=REG_CN,
    **HIGH_FREQ_CONFIG,  # Special HF settings
)
```

## Order Execution Strategies

### TWAP (Time-Weighted Average Price)
**Location:** `qlib/contrib/strategy/rule_strategy.py`

Splits orders evenly across time periods:

```python
from qlib.contrib.strategy.rule_strategy import TWAPStrategy

strategy = TWAPStrategy()
# Automatically divides order amount by number of time steps
```

### SBBStrategyEMA (EMA-Based Timing)
**Location:** `qlib/contrib/strategy/rule_strategy.py`

Uses EMA crossover to time order execution:

```python
from qlib.contrib.strategy.rule_strategy import SBBStrategyEMA

strategy = SBBStrategyEMA(
    instruments="csi300",
    freq="day",
)
# Uses EMA(10) - EMA(20) for trend detection
# TREND_LONG: Execute buy orders in first bar
# TREND_SHORT: Execute sell orders in first bar
```

### ACStrategy (Adaptive Cost)
**Location:** `qlib/contrib/strategy/rule_strategy.py`

Volatility-aware execution:

```python
from qlib.contrib.strategy.rule_strategy import ACStrategy

strategy = ACStrategy(
    lamb=1e-6,      # Risk aversion
    eta=2.5e-6,     # Market impact
    window_size=20,  # Volatility window
)
```

## Reinforcement Learning for Order Execution

**Location:** `qlib/rl/order_execution/`

### Available RL Methods

| Method | Paper | Description |
|--------|-------|-------------|
| **PPO** | IJCAI 2020 | Proximal Policy Optimization |
| **OPDS** | AAAI 2021 | Oracle Policy Distillation |
| **DQN** | - | Deep Q-Network |
| **TWAP** | Baseline | Time-weighted baseline |

### RL Architecture

```
qlib/rl/order_execution/
├── strategy.py      # SAOEStrategy (Single Asset Order Execution)
├── policy.py        # PPO, DQN policy implementations
├── simulator_qlib.py # Realistic market simulator
├── simulator_simple.py # Fast training simulator
├── interpreter.py   # State/action encoding
├── state.py         # State representation
└── network.py       # Neural network architectures
```

### Training RL Agent

```bash
cd examples/rl_order_execution

# Generate training data
python scripts/gen_pickle_data.py -c scripts/pickle_data_config.yml
python scripts/gen_training_orders.py
python scripts/merge_orders.py

# Train OPDS model
python -m qlib.rl.contrib.train_onpolicy \
    --config_path exp_configs/train_opds.yml \
    --run_backtest
```

### RL Config Example

```yaml
# exp_configs/train_opds.yml
env:
  class: SingleAssetOrderExecutionSimple
  kwargs:
    data_dir: data/pickle/feature
    order_dir: data/orders

policy:
  class: PPO
  kwargs:
    lr: 0.0001

network:
  class: Recurrent
  kwargs:
    hidden_size: 64
    num_layers: 2
```

### Backtesting RL Model

```bash
python -m qlib.rl.contrib.backtest \
    --config_path exp_configs/backtest_opds.yml
```

## Performance Benchmarks

### HF Prediction (1-min data)
| Model | IC | ICIR | Long Precision | Short Precision |
|-------|-----|------|----------------|-----------------|
| LightGBM | 0.0349 | 0.3805 | 51.11% | 54.28% |

### RL Order Execution
| Method | Price Advantage (PA) |
|--------|---------------------|
| OPDS (PPO) | 0.4785 ± 0.7815 |
| OPDS (DQN) | -0.0114 ± 0.5780 |
| PPO | -1.0935 ± 0.0922 |
| TWAP | ≈ 0.0 (baseline) |

## Example Workflows

### 1. High-Frequency Prediction
**Location:** `examples/highfreq/`

```bash
cd examples/highfreq

# Get HF data
python workflow.py get_data

# Run prediction workflow
qrun workflow_config_High_Freq_Tree_Alpha158.yaml
```

### 2. Nested Decision Execution
**Location:** `examples/nested_decision_execution/`

```bash
cd examples/nested_decision_execution

# Weekly portfolio + Daily execution
python workflow.py backtest

# Daily portfolio + Minute execution
python workflow.py backtest_highfreq
```

### 3. RL Order Execution
**Location:** `examples/rl_order_execution/`

```bash
cd examples/rl_order_execution

# Prepare data
python scripts/gen_pickle_data.py -c scripts/pickle_data_config.yml

# Train and backtest
python -m qlib.rl.contrib.train_onpolicy \
    --config_path exp_configs/train_opds.yml \
    --run_backtest
```

### 4. Orderbook Data
**Location:** `examples/orderbook_data/`

```python
# Process orderbook/tick data
from examples.orderbook_data.create_dataset import create_dataset
dataset = create_dataset(orderbook_path="./data/orderbook/")
```

## Multi-Frequency Analysis Results

From nested execution backtest (`examples/nested_decision_execution/`):

```
Daily Level Analysis:
  Annualized Return: 29.93%
  Information Ratio: 2.56
  Max Drawdown: -6.84%

30-Minute Level Analysis:
  Annualized Return: 33.19%
  Information Ratio: 2.28
  Max Drawdown: -7.48%

5-Minute Level Analysis:
  Annualized Return: 31.98%
  Information Ratio: 2.12
  Max Drawdown: -7.74%

Execution Quality:
  Fill Rate: 98.29% (1day), 99.10% (30min)
  Price Advantage: 0.32 bps (1day), 0.04 bps (30min)
```

## Key Advantages of Qlib HFT

1. **Joint Optimization** - Optimize portfolio and execution together
2. **Nested Strategies** - Combine multiple frequency levels
3. **Realistic Simulation** - Transaction costs, slippage, limits
4. **RL Integration** - State-of-the-art execution algorithms
5. **Flexible Frequencies** - From weekly to tick-level

## Considerations for Production

### Latency
- Qlib is designed for **research**, not ultra-low-latency production
- For live HFT, consider C++/Rust implementations

### Data Quality
- Minute data requires careful handling of gaps
- Consider market hours, holidays, suspensions

### Backtesting Realism
```python
exchange_config = {
    "limit_threshold": 0.095,  # Price limits
    "deal_price": "close",      # Execution price
    "open_cost": 0.0005,        # Transaction costs
    "close_cost": 0.0015,
    "min_cost": 5,
    "trade_unit": 100,          # Lot size
}
```

## Summary

| Use Case | Recommended Approach |
|----------|---------------------|
| Daily trading | Standard workflow with Alpha158 |
| Weekly rebalancing | Nested execution (week → day) |
| Intraday positions | Nested execution (day → 30min) |
| Order execution | TWAP, SBBStrategyEMA, or RL |
| HFT research | Minute data + custom strategies |
| Tick analysis | Orderbook examples |

## Next Module

Continue to [Module 05: Fundamental Trading Use Case](05_fundamental_trading_usecase.md) for a practical guide to using Qlib with fundamental analysis.
