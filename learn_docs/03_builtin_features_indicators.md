# Module 03: Built-in Features & Indicators

## Overview

Qlib provides a rich set of built-in technical indicators, pre-configured feature sets, and ML models. This module covers what's available out of the box.

## Feature Sets (Alpha Datasets)

### Alpha158 - 158 Technical Features

**Location:** `qlib/contrib/data/handler.py`, `qlib/contrib/data/loader.py`

A comprehensive feature set designed for daily trading with 158 features organized into categories:

#### K-Bar Features (9 features)
```python
# Price bar patterns
"KMID"   = ($close - $open) / $open           # Mid-body ratio
"KLEN"   = ($high - $low) / $open             # Bar length ratio
"KMID2"  = ($close - $open) / ($high - $low)  # Body to range ratio
"KUP"    = ($high - max($open, $close)) / $open     # Upper shadow
"KUP2"   = ($high - max($open, $close)) / ($high - $low)
"KLOW"   = (min($open, $close) - $low) / $open      # Lower shadow
"KLOW2"  = (min($open, $close) - $low) / ($high - $low)
"KSFT"   = (2*$close - $high - $low) / $open  # Price shift
"KSFT2"  = (2*$close - $high - $low) / ($high - $low)
```

#### Rolling Window Features (windows: 5, 10, 20, 30, 60 days)

| Feature | Formula | Type | Description |
|---------|---------|------|-------------|
| **ROC** | `Ref($close, d)/$close` | Momentum | Rate of Change |
| **MA** | `Mean($close, d)/$close` | Trend | Simple Moving Average |
| **STD** | `Std($close, d)/$close` | Volatility | Standard Deviation |
| **BETA** | `Slope($close, d)/$close` | Trend | Linear Regression Slope |
| **RSQR** | `Rsquare($close, d)` | Trend | R-squared of Trend |
| **RESI** | `Resi($close, d)/$close` | Mean-Reversion | Regression Residual |
| **MAX** | `Max($high, d)/$close` | Range | Rolling Maximum |
| **MIN** | `Min($low, d)/$close` | Range | Rolling Minimum |
| **QTLU** | `Quantile($close, d, 0.8)/$close` | Range | 80th Percentile |
| **QTLD** | `Quantile($close, d, 0.2)/$close` | Range | 20th Percentile |
| **RANK** | `Rank($close, d)` | Mean-Reversion | Price Percentile Rank |
| **RSV** | `($close-Min)/(Max-Min)` | Mean-Reversion | Stochastic-like |
| **IMAX** | `IdxMax($high, d)/d` | Trend (Aroon) | Days Since High |
| **IMIN** | `IdxMin($low, d)/d` | Trend (Aroon) | Days Since Low |
| **IMXD** | `(IdxMax-IdxMin)/d` | Trend | High-Low Time Diff |
| **CORR** | `Corr($close, Log($volume), d)` | Volume | Price-Volume Correlation |
| **CORD** | `Corr(returns, vol_change, d)` | Volume | Return-Volume Correlation |
| **CNTP** | `Mean($close > Ref($close,1), d)` | Momentum | % Up Days |
| **CNTN** | `Mean($close < Ref($close,1), d)` | Momentum | % Down Days |
| **CNTD** | `CNTP - CNTN` | Momentum | Up-Down Day Difference |
| **SUMP** | `Sum(gains)/Sum(abs_changes)` | Momentum (RSI-like) | Positive Sum Ratio |
| **SUMN** | `Sum(losses)/Sum(abs_changes)` | Momentum (RSI-like) | Negative Sum Ratio |
| **SUMD** | `(Sum(gains)-Sum(losses))/Sum(abs)` | Momentum (RSI-like) | Gain-Loss Difference |
| **VMA** | `Mean($volume, d)/$volume` | Volume | Volume Moving Average |
| **VSTD** | `Std($volume, d)/$volume` | Volume | Volume Std Dev |
| **WVMA** | Weighted volume volatility | Volume | Vol-Weighted Volatility |
| **VSUMP** | Volume gain ratio | Volume | Volume RSI-like (up) |
| **VSUMN** | Volume loss ratio | Volume | Volume RSI-like (down) |
| **VSUMD** | Volume gain-loss diff | Volume | Volume RSI-like (diff) |

### Alpha360 - 360 Raw Price Features

**Location:** `qlib/contrib/data/loader.py`

Raw OHLCV data for the last 60 days, normalized by latest close/volume:

```python
# 60 days of normalized prices (360 features total)
CLOSE0..CLOSE59  # Ref($close, i) / $close
OPEN0..OPEN59    # Ref($open, i) / $close
HIGH0..HIGH59    # Ref($high, i) / $close
LOW0..LOW59      # Ref($low, i) / $close
VWAP0..VWAP59    # Ref($vwap, i) / $close
VOLUME0..VOLUME59 # Ref($volume, i) / $volume
```

## Trend vs Mean-Reversion Features

### Trend-Following Indicators

| Feature | Description | Use Case |
|---------|-------------|----------|
| `ROC` | Price momentum over d days | Trend strength |
| `MA` | Moving average ratio | Trend direction |
| `BETA/Slope` | Linear regression slope | Trend velocity |
| `RSQR` | R-squared of trend | Trend linearity |
| `IMAX/IMIN` | Aroon-like indicators | New highs/lows timing |
| `CNTP/CNTN` | Up/down day percentage | Trend persistence |

### Mean-Reversion Indicators

| Feature | Description | Use Case |
|---------|-------------|----------|
| `RESI` | Regression residual | Deviation from trend |
| `RSV` | Stochastic-like position | Overbought/oversold |
| `RANK` | Price percentile | Historical comparison |
| `QTLU/QTLD` | Quantile positions | Range boundaries |
| `SUMD` | RSI-like indicator | Momentum reversal |

## Available Expression Operators

**Location:** `qlib/data/ops.py`

### Element-wise Operators
```python
Abs(x)           # Absolute value
Sign(x)          # Sign function
Log(x)           # Natural logarithm
Power(x, n)      # x^n
```

### Rolling Operators
```python
Ref(x, n)        # Value n periods ago
Mean(x, n)       # n-period mean
Sum(x, n)        # n-period sum
Std(x, n)        # n-period std dev
Var(x, n)        # n-period variance
Max(x, n)        # n-period max
Min(x, n)        # n-period min
Med(x, n)        # n-period median
Quantile(x,n,q)  # n-period quantile
Rank(x, n)       # Percentile rank
Count(x, n)      # Count non-null
Skew(x, n)       # n-period skewness
Kurt(x, n)       # n-period kurtosis
```

### Regression Operators
```python
Slope(x, n)      # Linear regression slope
Rsquare(x, n)    # R-squared
Resi(x, n)       # Residual from regression
```

### Pair Rolling Operators
```python
Corr(x, y, n)    # Correlation
Cov(x, y, n)     # Covariance
```

### Moving Averages
```python
EMA(x, n)        # Exponential MA
WMA(x, n)        # Weighted MA
Mean(x, n)       # Simple MA (SMA)
```

### Conditional Operators
```python
If(cond, x, y)   # If-then-else
Greater(x, y)    # max(x, y)
Less(x, y)       # min(x, y)
```

## Pre-Built ML Models (35+)

**Location:** `qlib/contrib/model/`

### Tree-Based Models
| Model | File | Reference |
|-------|------|-----------|
| LightGBM | `gbdt.py` | Ke et al., NIPS 2017 |
| XGBoost | `xgboost.py` | Chen et al., KDD 2016 |
| CatBoost | `catboost_model.py` | Prokhorenkova et al., NIPS 2018 |
| DoubleEnsemble | `double_ensemble.py` | Zhang et al., ICDM 2020 |

### Deep Learning Models
| Model | File | Reference |
|-------|------|-----------|
| MLP | `pytorch_nn.py` | Basic neural network |
| LSTM | `pytorch_lstm.py` | Hochreiter et al., 1997 |
| GRU | `pytorch_gru.py` | Cho et al., 2014 |
| ALSTM | `pytorch_alstm.py` | Qin et al., IJCAI 2017 |
| Transformer | `pytorch_transformer.py` | Vaswani et al., NeurIPS 2017 |
| Localformer | `pytorch_localformer.py` | Jiang et al. |
| TCN | `pytorch_tcn.py` | Bai et al., 2018 |
| TabNet | `pytorch_tabnet.py` | Arik et al., AAAI 2019 |
| TFT | `linear.py` (TF) | Lim et al., 2019 |

### Advanced Models
| Model | File | Reference |
|-------|------|-----------|
| GATs | `pytorch_gats.py` | Velickovic et al., 2017 |
| SFM | `pytorch_sfm.py` | Zhang et al., KDD 2017 |
| TRA | `pytorch_tra.py` | Dong et al., KDD 2021 |
| HIST | `pytorch_hist.py` | Xu et al., 2021 |
| IGMTF | `pytorch_igmtf.py` | Xu et al., 2021 |
| ADARNN | `pytorch_adarnn.py` | Du et al., 2021 |
| ADD | `pytorch_add.py` | Tang et al., 2020 |
| TCTS | `linear.py` | Wu et al., ICML 2021 |
| KRNN | `pytorch_krnn.py` | - |
| Sandwich | `pytorch_sandwich.py` | - |

## Trading Strategies

### Signal-Based Strategies
**Location:** `qlib/contrib/strategy/signal_strategy.py`

```python
from qlib.contrib.strategy import TopkDropoutStrategy

# Top-K portfolio with dropout
strategy = TopkDropoutStrategy(
    topk=50,       # Hold top 50 stocks
    n_drop=5,      # Drop 5 worst each rebalance
    signal=pred_score,  # Model predictions
)
```

### Rule-Based Execution Strategies
**Location:** `qlib/contrib/strategy/rule_strategy.py`

| Strategy | Description |
|----------|-------------|
| `TWAPStrategy` | Time-Weighted Average Price execution |
| `SBBStrategyEMA` | EMA-based trend timing (EMA10-EMA20) |
| `ACStrategy` | Adaptive Cost strategy (volatility-based) |
| `FileOrderStrategy` | Execute orders from CSV file |

### EMA Trend Detection (SBBStrategyEMA)

```python
# Built-in trend detection using EMA crossover
fields = ["EMA($close, 10) - EMA($close, 20)"]

# Signal interpretation:
# > 0: TREND_LONG (bullish)
# < 0: TREND_SHORT (bearish)
# = 0: TREND_MID (neutral)
```

## Creating Custom Features

### Method 1: Expression Strings
```python
# In your data handler config
custom_features = [
    # Trend indicators
    "EMA($close, 10) - EMA($close, 20)",      # EMA crossover
    "Mean($close, 5) / Mean($close, 20) - 1", # MA ratio

    # Mean-reversion
    "($close - Mean($close, 20)) / Std($close, 20)",  # Z-score
    "Resi($close, 20) / $close",              # Regression residual

    # Volume
    "$volume / Mean($volume, 20)",             # Relative volume
    "Corr($close, $volume, 20)",              # Price-volume corr
]
```

### Method 2: Custom Data Handler
```python
from qlib.contrib.data.handler import Alpha158

class MyHandler(Alpha158):
    def get_feature_config(self):
        # Get base features
        fields, names = super().get_feature_config()

        # Add custom features
        fields.append("EMA($close, 12) - EMA($close, 26)")
        names.append("MACD_LINE")

        return fields, names
```

## Running Benchmark Models

### Via qrun (YAML config)
```bash
cd examples
qrun benchmarks/LightGBM/workflow_config_lightgbm_Alpha158.yaml
```

### Via Python
```python
from qlib.utils import init_instance_by_config
from qlib.workflow import R

config = {
    "model": {
        "class": "LGBModel",
        "module_path": "qlib.contrib.model.gbdt",
        "kwargs": {"loss": "mse", "learning_rate": 0.05}
    },
    "dataset": {
        "class": "DatasetH",
        "kwargs": {
            "handler": {"class": "Alpha158", "module_path": "qlib.contrib.data.handler"}
        }
    }
}

model = init_instance_by_config(config["model"])
dataset = init_instance_by_config(config["dataset"])
model.fit(dataset)
```

## Model Performance Benchmarks

### Alpha158 Dataset (CSI300)
| Model | IC | ICIR | Rank IC | Annual Return |
|-------|-----|------|---------|---------------|
| LightGBM | 0.042 | 0.35 | 0.053 | 17.8% |
| XGBoost | 0.039 | 0.32 | 0.048 | 15.2% |
| LSTM | 0.038 | 0.31 | 0.046 | 14.5% |
| Transformer | 0.040 | 0.33 | 0.050 | 16.1% |
| DoubleEnsemble | 0.043 | 0.36 | 0.054 | 18.2% |

*Note: Results may vary based on data period and parameters*

## Summary: What's NOT Built-in

While Qlib has extensive features, it does **NOT** have dedicated:

- Named "Trend Following Strategy" class
- Named "Mean Reversion Strategy" class
- Classic TA indicators by name (RSI, MACD, Bollinger)

**However**, you can easily build these using:
1. The expression operators (SUMD ≈ RSI, etc.)
2. Custom strategies extending `BaseStrategy`
3. The EMA-based trend detection in `SBBStrategyEMA`

## Next Module

Continue to [Module 04: High-Frequency Trading Support](04_highfreq_trading_support.md) to learn about HFT and multi-frequency trading.
