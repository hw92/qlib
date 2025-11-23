# Module 05: Fundamental Trading Use Case

## Overview

This module provides a practical guide for using Qlib as a **quant automation tool** for fundamental-based trading strategies. Even if your investment decisions are based on fundamental analysis (DCF, earnings, sector views), Qlib provides essential tools for:

- **Order Execution** - Automate trade execution
- **Portfolio Management** - Track positions and changes
- **Risk Analytics** - Measure and monitor risk
- **Decision Evaluation** - Analyze trading performance

## Use Case Workflow

```
┌─────────────────────────────────────────────────────────────────────┐
│                    YOUR FUNDAMENTAL ANALYSIS                         │
│   (DCF models, earnings analysis, sector views, ESG scores, etc.)   │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      TRADING ORDERS                                  │
│   - Stock picks with conviction scores                              │
│   - Target weights or position sizes                                │
│   - Buy/sell signals                                                │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    QLIB EXECUTION & BACKTEST                         │
│   - FileOrderStrategy (execute your orders)                         │
│   - SimulatorExecutor (market simulation)                           │
│   - Transaction costs, slippage, price limits                       │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    RISK ANALYTICS & EVALUATION                       │
│   - Returns (total, excess, risk-adjusted)                          │
│   - Risk metrics (Sharpe, Sortino, VaR, drawdown)                   │
│   - Execution quality (fill rate, slippage)                         │
│   - Benchmark comparison (alpha, beta, IR)                          │
└─────────────────────────────────────────────────────────────────────┘
```

## Step 1: Convert Fundamental Signals to Orders

### From Dictionary Signals

```python
from examples.fundamental_trading_usecase.workflow import FundamentalTradingWorkflow

workflow = FundamentalTradingWorkflow()

# Your fundamental analysis output
signals = {
    'SH600519': {'action': 'buy', 'weight': 0.10, 'conviction': 0.90},  # Kweichow Moutai
    'SH601318': {'action': 'buy', 'weight': 0.08, 'conviction': 0.85},  # Ping An Insurance
    'SH600036': {'action': 'buy', 'weight': 0.06, 'conviction': 0.75},  # China Merchants Bank
    'SH600000': {'action': 'sell', 'weight': 0.00, 'conviction': 0.80}, # Exit position
}

# Convert to Qlib order format
orders_df = workflow.create_orders_from_fundamental_signals(
    signals,
    date='20240115',
    base_amount=10000,  # Base position size
)

print(orders_df)
#     datetime instrument   amount direction
# 0   20240115   SH600519   9000.0       buy
# 1   20240115   SH601318   6800.0       buy
# 2   20240115   SH600036   4500.0       buy
# 3   20240115   SH600000   8000.0      sell
```

### From CSV File

Create a CSV file with your orders:

```csv
datetime,instrument,amount,direction
20240102,SH600519,10000,buy
20240102,SH601318,8000,buy
20240115,SH600519,5000,sell
20240201,SH600036,6000,buy
```

Load and execute:

```python
orders_df = workflow.load_orders_from_csv("my_orders.csv")
```

### Order Format

| Column | Type | Description |
|--------|------|-------------|
| `datetime` | str | Trade date (YYYYMMDD format) |
| `instrument` | str | Stock code (e.g., SH600519) |
| `amount` | float | Number of shares |
| `direction` | str | 'buy' or 'sell' |

## Step 2: Execute Orders with Backtest

### Basic Backtest

```python
results = workflow.run_backtest_with_orders(
    orders_df,
    start_time="2024-01-01",
    end_time="2024-12-31",
    account=100_000_000,        # Initial capital
    freq="day",                  # Trading frequency
)
```

### With Custom Exchange Settings

```python
# Realistic market simulation
exchange_config = {
    "freq": "day",
    "limit_threshold": 0.095,   # 9.5% price limit (China A-shares)
    "deal_price": "close",      # Execute at close price
    "open_cost": 0.0005,        # 0.05% commission for opening
    "close_cost": 0.0015,       # 0.15% commission + stamp duty for closing
    "min_cost": 5,              # Minimum ¥5 per trade
    "trade_unit": 100,          # Lot size (100 shares)
}
```

### Using Different Execution Strategies

```python
# TWAP execution (split orders over time)
from qlib.contrib.strategy.rule_strategy import TWAPStrategy

# Direct from file
from qlib.contrib.strategy.rule_strategy import FileOrderStrategy
strategy = FileOrderStrategy(file=orders_df)
```

## Step 3: Risk Analytics

### Generate Performance Report

```python
report = workflow.generate_performance_report(results, freq="day")
print(report)
```

**Output:**
```
======================================================================
PORTFOLIO PERFORMANCE REPORT
======================================================================

BACKTEST CONFIGURATION
----------------------------------------
  Period: 2024-01-01 to 2024-12-31
  Initial Capital: $100,000,000
  Benchmark: SH000300

RETURN SUMMARY
----------------------------------------
  Total Return: 18.42%
  Benchmark Return: 10.21%
  Excess Return (gross): 8.21%
  Excess Return (net): 7.89%
  Total Transaction Cost: 0.32%

RISK METRICS
----------------------------------------
  Annualized Return: 18.42%
  Annualized Volatility: 14.35%
  Sharpe Ratio: 1.284
  Sortino Ratio: 1.923
  Max Drawdown: -9.12%
  Calmar Ratio: 2.019
  VaR (95%): -1.92%

EXECUTION QUALITY
----------------------------------------
  Fill Rate: 98.50% (Excellent)
  Price Advantage: 1.85 bps (Favorable)
  Positive Trade Rate: 53.20%
======================================================================
```

### Detailed Risk Metrics

```python
from examples.fundamental_trading_usecase.portfolio_analytics import (
    PortfolioAnalytics,
    generate_risk_report,
)

# Get returns from backtest
portfolio_metrics = results['portfolio_metrics']
report_df, positions = portfolio_metrics['1day']
returns = report_df['return'] - report_df['bench']

# Create analytics object
analytics = PortfolioAnalytics(
    returns=returns,
    benchmark=report_df['bench'],
    risk_free_rate=0.02,
)

# Calculate all metrics
risk_metrics = analytics.calculate_risk_metrics()
print(f"Sharpe Ratio: {risk_metrics.sharpe_ratio:.2f}")
print(f"Sortino Ratio: {risk_metrics.sortino_ratio:.2f}")
print(f"Max Drawdown: {risk_metrics.max_drawdown*100:.2f}%")
print(f"VaR (95%): {risk_metrics.var_95*100:.2f}%")
print(f"CVaR (95%): {risk_metrics.cvar_95*100:.2f}%")
```

### Benchmark Comparison

```python
bench_metrics = analytics.calculate_benchmark_metrics()
print(f"Alpha: {bench_metrics['alpha']*100:.2f}%")
print(f"Beta: {bench_metrics['beta']:.2f}")
print(f"Information Ratio: {bench_metrics['information_ratio']:.2f}")
print(f"Tracking Error: {bench_metrics['tracking_error']*100:.2f}%")
print(f"Up Capture: {bench_metrics['up_capture']*100:.0f}%")
print(f"Down Capture: {bench_metrics['down_capture']*100:.0f}%")
```

### Rolling Analysis

```python
rolling_metrics = analytics.calculate_rolling_metrics(window=60)
# Returns DataFrame with:
# - rolling_return
# - rolling_volatility
# - rolling_sharpe
# - rolling_drawdown
```

### Drawdown Analysis

```python
dd_info = analytics.calculate_drawdowns()
print(f"Max Drawdown: {dd_info['max_drawdown']*100:.2f}%")
print(f"Drawdown Start: {dd_info['max_drawdown_start']}")
print(f"Drawdown End: {dd_info['max_drawdown_end']}")
print(f"Duration: {dd_info['max_duration']} days")
print(f"Recovery: {dd_info['recovery_days']} days")
```

## Step 4: Execution Quality Evaluation

```python
eval_metrics = workflow.evaluate_execution_quality(
    results['indicators'],
    freq="day"
)

print(f"Fill Rate: {eval_metrics['ffr']*100:.2f}%")
print(f"Price Advantage: {eval_metrics['pa']*10000:.2f} bps")
print(f"Positive Trade Rate: {eval_metrics['pos']*100:.2f}%")
```

### Understanding Execution Metrics

| Metric | Description | Good Value |
|--------|-------------|------------|
| **Fill Rate (FFR)** | % of orders successfully executed | > 95% |
| **Price Advantage (PA)** | Execution price vs. benchmark | > 0 (favorable) |
| **Positive Rate (POS)** | % of profitable trades | > 50% |

## Complete Example

```python
#!/usr/bin/env python
"""Complete fundamental trading workflow example."""

import pandas as pd
from examples.fundamental_trading_usecase.workflow import FundamentalTradingWorkflow
from examples.fundamental_trading_usecase.portfolio_analytics import (
    PortfolioAnalytics,
    generate_risk_report,
)

# Initialize workflow
workflow = FundamentalTradingWorkflow(
    provider_uri="~/.qlib/qlib_data/cn_data",
    benchmark="SH000300",
)

# Step 1: Your fundamental signals
my_signals = {
    'SH600519': {'action': 'buy', 'weight': 0.10, 'conviction': 0.9},
    'SH601318': {'action': 'buy', 'weight': 0.08, 'conviction': 0.85},
    'SH600036': {'action': 'buy', 'weight': 0.06, 'conviction': 0.8},
    'SH600887': {'action': 'buy', 'weight': 0.05, 'conviction': 0.75},
    'SH600000': {'action': 'sell', 'weight': 0.0, 'conviction': 0.85},
}

# Step 2: Convert to orders
orders = workflow.create_orders_from_fundamental_signals(
    my_signals,
    date='20240115',
    base_amount=10000,
)
print("Generated Orders:")
print(orders)

# Step 3: Run backtest
results = workflow.run_backtest_with_orders(
    orders,
    start_time="2024-01-01",
    end_time="2024-12-31",
    account=100_000_000,
)

# Step 4: Generate report
report = workflow.generate_performance_report(results)
print(report)

# Step 5: Detailed analytics (if data available)
if results['portfolio_metrics']:
    report_df, _ = results['portfolio_metrics']['1day']
    returns = report_df['return'] - report_df['bench']

    analytics = PortfolioAnalytics(returns, report_df['bench'])

    # Risk metrics
    risk = analytics.calculate_risk_metrics()
    print(f"\nDetailed Risk Metrics:")
    print(f"  Sharpe: {risk.sharpe_ratio:.2f}")
    print(f"  Sortino: {risk.sortino_ratio:.2f}")
    print(f"  Max DD: {risk.max_drawdown*100:.2f}%")

    # Benchmark comparison
    bench = analytics.calculate_benchmark_metrics()
    print(f"\nBenchmark Comparison:")
    print(f"  Alpha: {bench['alpha']*100:.2f}%")
    print(f"  Beta: {bench['beta']:.2f}")
    print(f"  IR: {bench['information_ratio']:.2f}")
```

## Risk Metrics Reference

### Return Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Total Return** | `(1+r).prod() - 1` | Overall performance |
| **Annualized Return** | `mean * 252` | Yearly equivalent |
| **Excess Return** | `portfolio - benchmark` | Value added |

### Risk-Adjusted Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Sharpe Ratio** | `(r - rf) / std` | Return per unit of total risk |
| **Sortino Ratio** | `(r - rf) / downside_std` | Return per unit of downside risk |
| **Calmar Ratio** | `annual_return / max_dd` | Return per unit of drawdown risk |
| **Information Ratio** | `excess / tracking_error` | Active return per unit of active risk |

### Tail Risk Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **VaR (95%)** | `quantile(0.05)` | Worst 5% daily loss |
| **CVaR (95%)** | `mean(r < VaR)` | Average of worst 5% days |
| **Max Drawdown** | `max(peak - trough)` | Largest peak-to-trough decline |

### Benchmark Metrics

| Metric | Formula | Interpretation |
|--------|---------|----------------|
| **Alpha** | `r - (rf + beta*(rm-rf))` | Excess return over CAPM |
| **Beta** | `cov(r, rm) / var(rm)` | Market sensitivity |
| **R-Squared** | `corr(r, rm)^2` | % variance explained by market |
| **Tracking Error** | `std(r - rm)` | Deviation from benchmark |

## Running the Example

```bash
cd examples/fundamental_trading_usecase

# Run demo (works without Qlib data - uses simulation)
python workflow.py run_backtest

# Run with sample orders file
python workflow.py run_with_sample_orders

# Run with your own orders
python workflow.py run_with_custom_orders --order_file my_orders.csv
```

## Integration Tips

### 1. Scheduling Regular Rebalancing

```python
import schedule

def weekly_rebalance():
    signals = get_fundamental_signals()  # Your analysis
    orders = workflow.create_orders_from_fundamental_signals(signals, date=today)
    orders.to_csv(f"orders_{today}.csv", index=False)

schedule.every().monday.at("09:00").do(weekly_rebalance)
```

### 2. Connecting to Your Analysis System

```python
def get_signals_from_database():
    """Pull signals from your analysis database."""
    import sqlalchemy
    engine = sqlalchemy.create_engine("postgresql://...")
    query = "SELECT symbol, action, weight, conviction FROM signals WHERE date = %s"
    df = pd.read_sql(query, engine, params=[today])
    return df.set_index('symbol').to_dict('index')
```

### 3. Risk Monitoring Alerts

```python
def check_risk_limits(analytics):
    risk = analytics.calculate_risk_metrics()

    if risk.max_drawdown < -0.15:
        send_alert("Max drawdown exceeded 15%!")

    if risk.var_95 < -0.03:
        send_alert("Daily VaR exceeded 3%!")

    if risk.sharpe_ratio < 0.5:
        send_alert("Sharpe ratio below 0.5!")
```

## Summary

Qlib provides fundamental investors with:

| Need | Qlib Solution |
|------|---------------|
| Execute trades | `FileOrderStrategy`, `TWAPStrategy` |
| Backtest orders | `SimulatorExecutor` with realistic costs |
| Track portfolio | Position tracking, P&L calculation |
| Measure risk | Sharpe, Sortino, VaR, drawdowns |
| Compare to benchmark | Alpha, beta, information ratio |
| Evaluate execution | Fill rate, price advantage |

## Files Reference

| File | Purpose |
|------|---------|
| `examples/fundamental_trading_usecase/workflow.py` | Main workflow |
| `examples/fundamental_trading_usecase/portfolio_analytics.py` | Risk analytics |
| `examples/fundamental_trading_usecase/README.md` | Documentation |

## Conclusion

This completes the Qlib learning documentation series. You now have:

1. **Project Overview** - Understanding what Qlib is and does
2. **Architecture Knowledge** - How components work together
3. **Feature Library** - Available indicators and models
4. **HFT Capabilities** - Multi-frequency trading support
5. **Practical Use Case** - Integration with fundamental analysis

For more information:
- [Official Qlib Documentation](https://qlib.readthedocs.io/)
- [GitHub Repository](https://github.com/microsoft/qlib)
- [Research Paper](https://arxiv.org/abs/2009.11189)
