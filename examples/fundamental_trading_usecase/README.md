# Fundamental Trading Use Case with Qlib

This example demonstrates how to use Qlib for **fundamental-based trading** workflows, including:

1. **Importing Trading Orders** - From your fundamental analysis (CSV/DataFrame)
2. **Order Execution** - Using TWAP, VWAP, or custom execution strategies
3. **Portfolio Management** - Track positions, P&L, and portfolio changes
4. **Risk Analytics** - Sharpe ratio, max drawdown, volatility, etc.
5. **Decision Evaluation** - Analyze trading performance and execution quality

## Quick Start

```bash
# 1. Make sure you have Qlib data (or use mock data for testing)
# python -m qlib.cli.data qlib_data --target_dir ~/.qlib/qlib_data/cn_data --region cn

# 2. Run the example
python workflow.py run_backtest

# 3. Run with sample orders
python workflow.py run_with_sample_orders
```

## Use Case Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                    YOUR FUNDAMENTAL ANALYSIS                     │
│         (Stock picks, target weights, buy/sell signals)         │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                      TRADING ORDERS (CSV)                        │
│   datetime, instrument, amount, direction, [target_weight]       │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    QLIB ORDER EXECUTION                          │
│   - FileOrderStrategy (from CSV)                                 │
│   - TopkDropoutStrategy (signal-based)                           │
│   - WeightStrategy (target weights)                              │
│                          │                                       │
│                          ▼                                       │
│   EXECUTION STRATEGIES: TWAP, VWAP, SBBStrategyEMA               │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BACKTEST & SIMULATION                         │
│   - SimulatorExecutor (market simulation)                        │
│   - Transaction costs, slippage, limit prices                    │
│   - Position tracking                                            │
└─────────────────────────────────┬───────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    RISK ANALYTICS & EVALUATION                   │
│   - Returns analysis (daily, cumulative)                         │
│   - Risk metrics (Sharpe, Sortino, Max Drawdown)                 │
│   - Execution quality (Fill rate, Price advantage)               │
│   - Portfolio analytics (Turnover, Concentration)                │
└─────────────────────────────────────────────────────────────────┘
```

## Files

- `workflow.py` - Main workflow orchestration
- `portfolio_analytics.py` - Risk and portfolio analytics utilities
- `sample_orders.csv` - Example trading orders file

## Integration with Your Fundamental Analysis

```python
# Example: Convert your fundamental signals to Qlib orders
import pandas as pd

# Your fundamental analysis output
my_picks = {
    'AAPL': {'action': 'buy', 'weight': 0.10},
    'GOOGL': {'action': 'buy', 'weight': 0.08},
    'MSFT': {'action': 'sell', 'weight': 0.0},
}

# Convert to Qlib order format
orders = []
for symbol, signal in my_picks.items():
    orders.append({
        'datetime': '2024-01-15',
        'instrument': symbol,
        'amount': 1000,  # or calculate from weight
        'direction': signal['action']
    })

order_df = pd.DataFrame(orders)
order_df.to_csv('my_orders.csv', index=False)
```

## Key APIs Used

- `qlib.backtest.backtest()` - Main backtest function
- `qlib.contrib.strategy.FileOrderStrategy` - Execute orders from file
- `qlib.contrib.strategy.TopkDropoutStrategy` - Signal-based strategy
- `qlib.contrib.evaluate.risk_analysis()` - Risk metrics calculation
- `qlib.backtest.executor.SimulatorExecutor` - Order execution simulation
