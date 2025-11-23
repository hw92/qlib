# Module 01: Qlib Project Overview

## What is Qlib?

**Qlib** is an **open-source, AI-oriented quantitative investment platform** developed by **Microsoft Research**. It aims to realize the potential of AI technologies in quantitative investment, from exploring ideas to implementing productions.

## Key Goals

1. **Empower Research** - Provide researchers with AI-driven tools for quantitative investment
2. **End-to-End Pipeline** - Complete ML pipeline from data processing to backtesting
3. **Multiple Paradigms** - Support supervised learning, reinforcement learning, and market dynamics modeling
4. **Full Investment Chain** - Cover alpha seeking, risk modeling, portfolio optimization, and order execution

## Core Features

### 1. State-of-the-Art Models
- 35+ pre-built ML models (LightGBM, XGBoost, LSTM, Transformer, etc.)
- Easy to add custom models
- Benchmark comparisons included

### 2. High-Performance Data Infrastructure
- Efficient binary data format (.bin files)
- Expression-based feature engineering
- Multi-level caching system
- Support for daily and minute-level data

### 3. Complete Workflow
```
Raw Data → Feature Engineering → Model Training → Backtesting → Analysis → Online Serving
```

### 4. Flexible Strategies
- Signal-based portfolio strategies
- Rule-based execution strategies
- Reinforcement learning for order execution
- Nested multi-level decision framework

## Project Structure Overview

```
qlib/
├── qlib/                    # Core library
│   ├── data/               # Data infrastructure
│   ├── model/              # ML model base classes
│   ├── contrib/            # Contributed models, strategies, handlers
│   ├── strategy/           # Trading strategy implementations
│   ├── backtest/           # Backtesting framework
│   ├── workflow/           # Experiment tracking (MLflow)
│   └── rl/                 # Reinforcement learning
├── examples/               # 60+ workflow examples
├── scripts/                # Data collection utilities
└── docs/                   # Documentation
```

## Supported Markets

| Market | Data Available | Index Examples |
|--------|----------------|----------------|
| China A-shares | Daily, 1-min | CSI300, CSI500 |
| US Stocks | Daily | S&P500 |
| Brazil | Daily | Ibovespa |
| Custom | User-provided | Any |

## Installation

### Via pip (Recommended)
```bash
pip install pyqlib
```

### From Source
```bash
git clone https://github.com/microsoft/qlib.git && cd qlib
pip install .
```

### Via Docker
```bash
docker pull pyqlib/qlib_image_stable:stable
docker run -it --name qlib_container pyqlib/qlib_image_stable:stable
```

## Data Preparation

```bash
# Download China market data (community source)
wget https://github.com/chenditc/investment_data/releases/latest/download/qlib_bin.tar.gz
mkdir -p ~/.qlib/qlib_data/cn_data
tar -zxvf qlib_bin.tar.gz -C ~/.qlib/qlib_data/cn_data --strip-components=1

# Or use official Qlib data downloader
python -m qlib.cli.data qlib_data --target_dir ~/.qlib/qlib_data/cn_data --region cn
```

## Quick Example

```python
import qlib
from qlib.constant import REG_CN

# Initialize Qlib
qlib.init(provider_uri="~/.qlib/qlib_data/cn_data", region=REG_CN)

# Load data
from qlib.data import D
instruments = D.instruments("csi300")
fields = ["$close", "$volume", "Ref($close, 1)", "Mean($close, 5)"]
data = D.features(instruments, fields, start_time="2020-01-01", end_time="2020-12-31")
print(data.head())
```

## Auto Workflow with qrun

```bash
# Run complete workflow from YAML config
cd examples
qrun benchmarks/LightGBM/workflow_config_lightgbm_Alpha158.yaml
```

**Output:**
```
'The following are analysis results of the excess return without cost.'
                       risk
mean               0.000708
std                0.005626
annualized_return  0.178316
information_ratio  1.996555
max_drawdown      -0.081806
```

## Key Differentiators

| Feature | Qlib | Traditional Platforms |
|---------|------|----------------------|
| AI-First Design | Yes | Limited |
| Nested Execution | Yes | No |
| RL Integration | Yes | Rare |
| High-Freq Support | Yes | Limited |
| Open Source | Yes | Often proprietary |
| MLOps Integration | MLflow built-in | Varies |

## Learning Path

1. **Start Here** - Run the quick example above
2. **Explore Examples** - Try `examples/workflow_by_code.ipynb`
3. **Understand Data** - Learn the expression system in Module 02
4. **Try Models** - Run benchmark models in Module 03
5. **Build Strategies** - Create custom strategies in Module 05

## Next Module

Continue to [Module 02: Architecture & Components](02_architecture_components.md) to understand Qlib's detailed architecture.
