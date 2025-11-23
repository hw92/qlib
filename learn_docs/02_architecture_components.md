# Module 02: Architecture & Components

## High-Level Architecture

Qlib is designed with a **4-layer architecture** where each layer is loosely coupled and can be used independently.

```
┌─────────────────────────────────────────────────────────────────────┐
│                     LAYER 4: WORKFLOW                                │
│   Experiment Management, MLflow Integration, Online Serving         │
├─────────────────────────────────────────────────────────────────────┤
│                     LAYER 3: LEARNING FRAMEWORK                      │
│   Supervised Learning, Reinforcement Learning, Meta-Learning        │
├─────────────────────────────────────────────────────────────────────┤
│                     LAYER 2: DATA INFRASTRUCTURE                     │
│   Data Handler, Feature Engineering, Dataset, Cache                 │
├─────────────────────────────────────────────────────────────────────┤
│                     LAYER 1: INFRASTRUCTURE                          │
│   Data Server, Configuration, Logging, Utilities                    │
└─────────────────────────────────────────────────────────────────────┘
```

## Layer 1: Infrastructure

### Data Server
- High-performance data storage and retrieval
- Binary format (.bin) for efficient I/O
- Support for local and remote (NFS) data

### Configuration System
**Location:** `qlib/config.py`

```python
import qlib
from qlib.constant import REG_CN

# Initialize with configuration
qlib.init(
    provider_uri="~/.qlib/qlib_data/cn_data",
    region=REG_CN,
    exp_manager={
        "class": "MLflowExpManager",
        "kwargs": {"uri": "./mlruns", "default_exp_name": "Experiment"}
    }
)
```

### Logging
**Location:** `qlib/log.py`
- Built on `loguru` for flexible logging
- Configurable log levels and formats

## Layer 2: Data Infrastructure

### Data Flow Pipeline

```
Raw Data (CSV/API)
       ↓
Data Collection Scripts (scripts/data_collector/)
       ↓
Qlib Binary Format (.bin files)
       ↓
Data Loader (qlib/data/dataset/loader.py)
  - Expression-based feature computation
       ↓
Data Handler (qlib/data/dataset/handler.py)
  - Data processing and normalization
       ↓
Dataset (qlib/data/dataset/)
  - Train/Valid/Test splitting
       ↓
Model Training
```

### Expression System
**Location:** `qlib/data/ops.py`

Qlib uses an expression-based system for feature engineering:

```python
# Basic price fields
"$close"              # Close price
"$open"               # Open price
"$high"               # High price
"$low"                # Low price
"$volume"             # Volume

# Time-series operations
"Ref($close, 5)"      # Close price 5 days ago
"Mean($close, 10)"    # 10-day moving average
"Std($close, 20)"     # 20-day standard deviation
"Sum($volume, 5)"     # 5-day volume sum

# Mathematical operations
"$close / $open"      # Daily return ratio
"Log($volume)"        # Log of volume
"Power($close, 2)"    # Close squared

# Rolling operations
"Max($high, 20)"      # 20-day highest high
"Min($low, 20)"       # 20-day lowest low
"Slope($close, 10)"   # Linear regression slope
"Rsquare($close, 20)" # R-squared of trend

# Conditional operations
"If($close > $open, 1, 0)"  # Up day indicator
"Greater($close, Ref($close, 1))"  # Price increased
```

### Key Data Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `QlibDataLoader` | `data/dataset/loader.py` | Load raw data with expressions |
| `DataHandlerLP` | `data/dataset/handler.py` | Process and prepare data |
| `DatasetH` | `data/dataset/__init__.py` | Create train/valid/test splits |
| `ExpressionOps` | `data/ops.py` | Expression operators |

### Cache System
**Location:** `qlib/data/cache.py`

- **ExpressionCache**: Cache computed expressions
- **DatasetCache**: Cache prepared datasets
- Memory and file-based caching options

## Layer 3: Learning Framework

### Supervised Learning

**Model Base Classes:**
```
qlib/model/
├── base.py          # BaseModel, Model, ModelFT
└── trainer.py       # Training utilities
```

**Contributed Models (35+):**
```
qlib/contrib/model/
├── gbdt.py                 # LightGBM
├── xgboost.py              # XGBoost
├── catboost_model.py       # CatBoost
├── pytorch_lstm.py         # LSTM
├── pytorch_gru.py          # GRU
├── pytorch_transformer.py  # Transformer
├── pytorch_alstm.py        # Attention LSTM
├── pytorch_tabnet.py       # TabNet
├── double_ensemble.py      # DoubleEnsemble
└── ... (20+ more)
```

### Reinforcement Learning
**Location:** `qlib/rl/`

```
qlib/rl/
├── trainer/           # Policy training
├── strategy/          # RL-based strategies
├── order_execution/   # Order execution via RL
│   ├── policy.py      # PPO, DQN policies
│   ├── strategy.py    # SAOEStrategy
│   └── simulator_qlib.py  # Market simulator
├── interpreter.py     # State/action translation
└── data/             # RL data handling
```

### Meta-Learning
**Location:** `qlib/contrib/meta/`

- Adaptive models for market regime changes
- DDG-DA (Dynamic Data-driven Gradient Descent for Data Augmentation)

## Layer 4: Workflow & Execution

### Experiment Management
**Location:** `qlib/workflow/`

Built on MLflow for tracking experiments:

```python
from qlib.workflow import R

with R.start(experiment_name="my_experiment"):
    R.log_params(model_params)
    R.log_metrics({"IC": 0.05, "ICIR": 0.5})
    R.save_objects(model=trained_model)
```

### Strategy System
**Location:** `qlib/strategy/`, `qlib/contrib/strategy/`

| Strategy | Location | Description |
|----------|----------|-------------|
| `BaseStrategy` | `strategy/base.py` | Base class for all strategies |
| `TopkDropoutStrategy` | `contrib/strategy/signal_strategy.py` | Top-K stock selection |
| `WeightStrategyBase` | `contrib/strategy/signal_strategy.py` | Weight-based allocation |
| `TWAPStrategy` | `contrib/strategy/rule_strategy.py` | Time-weighted execution |
| `SBBStrategyEMA` | `contrib/strategy/rule_strategy.py` | EMA-based execution |
| `FileOrderStrategy` | `contrib/strategy/rule_strategy.py` | Execute from file |

### Backtesting System
**Location:** `qlib/backtest/`

```
qlib/backtest/
├── backtest.py       # Main backtest loop
├── executor.py       # SimulatorExecutor
├── exchange.py       # Market simulation
├── position.py       # Position tracking
├── account.py        # Cash and P&L management
├── decision.py       # Order and trade decisions
└── report.py         # Performance metrics
```

**Example Backtest:**
```python
from qlib.backtest import backtest, executor
from qlib.contrib.strategy import TopkDropoutStrategy

strategy = TopkDropoutStrategy(topk=50, n_drop=5, signal=pred_score)
executor_obj = executor.SimulatorExecutor(time_per_step="day")

portfolio_metrics, indicators = backtest(
    executor=executor_obj,
    strategy=strategy,
    start_time="2020-01-01",
    end_time="2020-12-31",
    account=100_000_000,
    benchmark="SH000300",
    exchange_kwargs={
        "freq": "day",
        "open_cost": 0.0005,
        "close_cost": 0.0015,
    }
)
```

### Analysis & Reporting
**Location:** `qlib/contrib/report/`

```python
from qlib.contrib.evaluate import risk_analysis
from qlib.contrib.report.analysis_position import risk_analysis_graph

# Calculate risk metrics
risk_df = risk_analysis(returns, freq="day")

# Generate visual reports
risk_analysis_graph(analysis_df, report_df)
```

## Directory Structure Summary

```
qlib/
├── qlib/
│   ├── __init__.py          # Main initialization
│   ├── config.py            # Configuration management
│   ├── constant.py          # Constants (REG_CN, REG_US)
│   ├── log.py               # Logging utilities
│   │
│   ├── data/                # Data layer
│   │   ├── data.py          # Core data interface
│   │   ├── ops.py           # Expression operators
│   │   ├── cache.py         # Caching system
│   │   └── dataset/         # Dataset classes
│   │
│   ├── model/               # Model base classes
│   │   ├── base.py
│   │   └── trainer.py
│   │
│   ├── strategy/            # Strategy base classes
│   │   └── base.py
│   │
│   ├── backtest/            # Backtesting engine
│   │   ├── backtest.py
│   │   ├── executor.py
│   │   └── exchange.py
│   │
│   ├── workflow/            # Experiment management
│   │   ├── record_temp.py
│   │   └── online/
│   │
│   ├── rl/                  # Reinforcement learning
│   │   ├── order_execution/
│   │   └── strategy/
│   │
│   ├── contrib/             # Contributed components
│   │   ├── model/           # 35+ models
│   │   ├── strategy/        # Strategies
│   │   ├── data/            # Data handlers
│   │   └── report/          # Analysis tools
│   │
│   └── utils/               # Utilities
│
├── examples/                # Example workflows
│   ├── benchmarks/          # Model benchmarks
│   ├── highfreq/            # High-frequency examples
│   └── rl_order_execution/  # RL examples
│
└── scripts/                 # Data collection
    └── data_collector/
```

## Key Design Principles

1. **Loose Coupling** - Each component can be used independently
2. **Configuration-Driven** - YAML configs for reproducible experiments
3. **Extensibility** - Easy to add custom models, strategies, handlers
4. **Performance** - Cython optimizations, efficient caching
5. **MLOps Ready** - MLflow integration for experiment tracking

## Next Module

Continue to [Module 03: Built-in Features & Indicators](03_builtin_features_indicators.md) to learn about available technical indicators and models.
