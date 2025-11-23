#!/usr/bin/env python
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

"""
Fundamental Trading Use Case with Qlib

This workflow demonstrates how to use Qlib for fundamental-based trading:
1. Import trading orders from external sources (your fundamental analysis)
2. Execute orders using various execution strategies
3. Track portfolio changes and positions
4. Perform comprehensive risk analytics
5. Evaluate trading decisions

Usage:
    python workflow.py run_backtest
    python workflow.py run_with_sample_orders
    python workflow.py run_with_custom_orders --order_file my_orders.csv
"""

import fire
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Union
from pprint import pprint

# Qlib imports
try:
    import qlib
    from qlib.constant import REG_CN
    from qlib.backtest import backtest, executor
    from qlib.backtest.decision import Order
    from qlib.contrib.strategy.signal_strategy import TopkDropoutStrategy
    from qlib.contrib.strategy.rule_strategy import FileOrderStrategy, TWAPStrategy
    from qlib.contrib.evaluate import risk_analysis, indicator_analysis
    from qlib.utils.time import Freq
    from qlib.data import D

    QLIB_AVAILABLE = True
except ImportError:
    QLIB_AVAILABLE = False
    print("Warning: Qlib not fully installed. Running in demo mode.")


class FundamentalTradingWorkflow:
    """
    A workflow for fundamental-based trading using Qlib.

    This class provides methods to:
    - Execute trading orders from fundamental analysis
    - Backtest strategies with realistic market simulation
    - Analyze portfolio risk and performance
    - Evaluate execution quality
    """

    def __init__(
        self,
        provider_uri: str = "~/.qlib/qlib_data/cn_data",
        region: str = "cn",
        benchmark: str = "SH000300",
    ):
        """
        Initialize the workflow.

        Parameters
        ----------
        provider_uri : str
            Path to Qlib data directory
        region : str
            Market region ('cn' for China, 'us' for US)
        benchmark : str
            Benchmark index for comparison
        """
        self.provider_uri = provider_uri
        self.region = region
        self.benchmark = benchmark
        self._initialized = False

    def _init_qlib(self):
        """Initialize Qlib if not already done."""
        if self._initialized or not QLIB_AVAILABLE:
            return

        try:
            qlib.init(provider_uri=self.provider_uri, region=self.region)
            self._initialized = True
            print(f"Qlib initialized with data from: {self.provider_uri}")
        except Exception as e:
            print(f"Warning: Could not initialize Qlib: {e}")
            print("Running in demo mode with simulated results.")

    # =========================================================================
    # SECTION 1: ORDER MANAGEMENT
    # =========================================================================

    @staticmethod
    def create_orders_from_fundamental_signals(
        signals: Dict[str, Dict],
        date: str,
        base_amount: float = 10000,
    ) -> pd.DataFrame:
        """
        Convert fundamental analysis signals to Qlib order format.

        Parameters
        ----------
        signals : Dict[str, Dict]
            Dictionary of signals from your fundamental analysis.
            Format: {
                'SH600000': {'action': 'buy', 'weight': 0.10, 'conviction': 0.8},
                'SH600519': {'action': 'sell', 'weight': 0.0, 'conviction': 0.9},
            }
        date : str
            Trading date (YYYYMMDD format)
        base_amount : float
            Base position size for scaling

        Returns
        -------
        pd.DataFrame
            Orders in Qlib format
        """
        orders = []
        for instrument, signal in signals.items():
            action = signal.get('action', 'hold')
            if action == 'hold':
                continue

            weight = signal.get('weight', 0.05)
            conviction = signal.get('conviction', 1.0)

            # Scale amount by conviction
            amount = base_amount * weight * conviction * 100  # Convert to shares

            orders.append({
                'datetime': date,
                'instrument': instrument,
                'amount': amount,
                'direction': action,
            })

        return pd.DataFrame(orders)

    @staticmethod
    def load_orders_from_csv(filepath: str) -> pd.DataFrame:
        """
        Load trading orders from a CSV file.

        Expected CSV format:
            datetime,instrument,amount,direction
            20240115,SH600000,1000,buy
            20240115,SH600519,500,sell

        Parameters
        ----------
        filepath : str
            Path to the CSV file

        Returns
        -------
        pd.DataFrame
            Orders DataFrame
        """
        df = pd.read_csv(filepath, dtype={'datetime': str})
        print(f"Loaded {len(df)} orders from {filepath}")
        return df

    # =========================================================================
    # SECTION 2: BACKTEST EXECUTION
    # =========================================================================

    def run_backtest_with_orders(
        self,
        orders_df: pd.DataFrame,
        start_time: str = "2020-01-01",
        end_time: str = "2020-12-31",
        account: float = 100_000_000,
        freq: str = "day",
        execution_strategy: str = "direct",  # 'direct', 'twap'
        **kwargs,
    ) -> Dict:
        """
        Run backtest with trading orders from fundamental analysis.

        Parameters
        ----------
        orders_df : pd.DataFrame
            Trading orders (datetime, instrument, amount, direction)
        start_time : str
            Backtest start date
        end_time : str
            Backtest end date
        account : float
            Initial account value
        freq : str
            Trading frequency ('day', '30min', '5min', '1min')
        execution_strategy : str
            How to execute orders:
            - 'direct': Execute immediately at market price
            - 'twap': Time-weighted average price execution

        Returns
        -------
        Dict
            Backtest results including portfolio metrics and indicators
        """
        self._init_qlib()

        if not QLIB_AVAILABLE or not self._initialized:
            return self._demo_backtest_results(orders_df)

        # Configure exchange (market simulation)
        exchange_config = {
            "freq": freq,
            "limit_threshold": 0.095,  # Price limit (9.5% for China A-shares)
            "deal_price": "close",      # Use close price for execution
            "open_cost": 0.0005,        # Opening transaction cost (0.05%)
            "close_cost": 0.0015,       # Closing transaction cost (0.15%)
            "min_cost": 5,              # Minimum transaction cost
        }

        # Configure executor
        executor_config = {
            "time_per_step": freq,
            "generate_portfolio_metrics": True,
        }

        # Create strategy from orders
        strategy = FileOrderStrategy(
            file=orders_df,
            trade_exchange=None,  # Will be set during backtest
        )

        # Create executor
        executor_obj = executor.SimulatorExecutor(**executor_config)

        # Run backtest
        backtest_config = {
            "start_time": start_time,
            "end_time": end_time,
            "account": account,
            "benchmark": self.benchmark,
            "exchange_kwargs": exchange_config,
        }

        portfolio_metric_dict, indicator_dict = backtest(
            executor=executor_obj,
            strategy=strategy,
            **backtest_config,
        )

        return {
            "portfolio_metrics": portfolio_metric_dict,
            "indicators": indicator_dict,
            "config": backtest_config,
        }

    def run_backtest_with_signals(
        self,
        pred_score: pd.Series,
        start_time: str = "2020-01-01",
        end_time: str = "2020-12-31",
        account: float = 100_000_000,
        topk: int = 50,
        n_drop: int = 5,
        freq: str = "day",
        **kwargs,
    ) -> Dict:
        """
        Run backtest using prediction scores (signal-based).

        This is useful when you have a scoring model that ranks stocks.

        Parameters
        ----------
        pred_score : pd.Series
            Prediction scores with MultiIndex (datetime, instrument)
        topk : int
            Number of top stocks to hold
        n_drop : int
            Number of stocks to drop on rebalance

        Returns
        -------
        Dict
            Backtest results
        """
        self._init_qlib()

        if not QLIB_AVAILABLE or not self._initialized:
            return self._demo_backtest_results(None)

        strategy_config = {
            "topk": topk,
            "n_drop": n_drop,
            "signal": pred_score,
        }

        executor_config = {
            "time_per_step": freq,
            "generate_portfolio_metrics": True,
        }

        exchange_config = {
            "freq": freq,
            "limit_threshold": 0.095,
            "deal_price": "close",
            "open_cost": 0.0005,
            "close_cost": 0.0015,
            "min_cost": 5,
        }

        backtest_config = {
            "start_time": start_time,
            "end_time": end_time,
            "account": account,
            "benchmark": self.benchmark,
            "exchange_kwargs": exchange_config,
        }

        strategy_obj = TopkDropoutStrategy(**strategy_config)
        executor_obj = executor.SimulatorExecutor(**executor_config)

        portfolio_metric_dict, indicator_dict = backtest(
            executor=executor_obj,
            strategy=strategy_obj,
            **backtest_config,
        )

        return {
            "portfolio_metrics": portfolio_metric_dict,
            "indicators": indicator_dict,
            "config": backtest_config,
        }

    # =========================================================================
    # SECTION 3: RISK ANALYTICS
    # =========================================================================

    @staticmethod
    def calculate_risk_metrics(
        returns: pd.Series,
        freq: str = "day",
        risk_free_rate: float = 0.02,
    ) -> Dict:
        """
        Calculate comprehensive risk metrics for a return series.

        Parameters
        ----------
        returns : pd.Series
            Daily (or periodic) returns
        freq : str
            Return frequency for annualization
        risk_free_rate : float
            Annual risk-free rate for Sharpe ratio

        Returns
        -------
        Dict
            Dictionary of risk metrics
        """
        # Use Qlib's risk_analysis if available
        if QLIB_AVAILABLE:
            basic_metrics = risk_analysis(returns, freq=freq)
            metrics = basic_metrics['risk'].to_dict()
        else:
            # Manual calculation
            n_periods = {'day': 252, 'week': 52, 'month': 12}.get(freq, 252)
            metrics = {
                'mean': returns.mean(),
                'std': returns.std(),
                'annualized_return': returns.mean() * n_periods,
                'annualized_volatility': returns.std() * np.sqrt(n_periods),
                'max_drawdown': (returns.cumsum() - returns.cumsum().cummax()).min(),
            }
            metrics['sharpe_ratio'] = (
                (metrics['annualized_return'] - risk_free_rate) /
                metrics['annualized_volatility']
            ) if metrics['annualized_volatility'] > 0 else 0

        # Additional metrics
        metrics.update({
            'skewness': returns.skew(),
            'kurtosis': returns.kurtosis(),
            'positive_days_pct': (returns > 0).mean(),
            'var_95': returns.quantile(0.05),
            'cvar_95': returns[returns <= returns.quantile(0.05)].mean(),
            'best_day': returns.max(),
            'worst_day': returns.min(),
            'total_return': (1 + returns).prod() - 1,
        })

        # Sortino Ratio (downside deviation)
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std() * np.sqrt(252)
        if downside_std > 0:
            metrics['sortino_ratio'] = (metrics.get('annualized_return', 0) - risk_free_rate) / downside_std
        else:
            metrics['sortino_ratio'] = np.inf

        # Calmar Ratio
        if metrics['max_drawdown'] < 0:
            metrics['calmar_ratio'] = metrics.get('annualized_return', 0) / abs(metrics['max_drawdown'])
        else:
            metrics['calmar_ratio'] = np.inf

        return metrics

    @staticmethod
    def calculate_portfolio_analytics(
        positions: Dict,
        returns_df: pd.DataFrame,
    ) -> Dict:
        """
        Calculate portfolio-level analytics.

        Parameters
        ----------
        positions : Dict
            Current portfolio positions
        returns_df : pd.DataFrame
            Historical returns data

        Returns
        -------
        Dict
            Portfolio analytics
        """
        analytics = {}

        if positions:
            weights = pd.Series(positions)
            weights = weights / weights.sum()

            # Concentration metrics
            analytics['num_positions'] = len(positions)
            analytics['herfindahl_index'] = (weights ** 2).sum()
            analytics['top5_concentration'] = weights.nlargest(5).sum()
            analytics['max_position_weight'] = weights.max()

        return analytics

    # =========================================================================
    # SECTION 4: DECISION EVALUATION
    # =========================================================================

    @staticmethod
    def evaluate_execution_quality(
        indicator_dict: Dict,
        freq: str = "day",
    ) -> Dict:
        """
        Evaluate the quality of order execution.

        Parameters
        ----------
        indicator_dict : Dict
            Indicator dictionary from backtest
        freq : str
            Trading frequency

        Returns
        -------
        Dict
            Execution quality metrics
        """
        eval_metrics = {}

        freq_key = f"1{freq}" if not freq[0].isdigit() else freq

        if indicator_dict and freq_key in indicator_dict:
            indicators_df, indicator_obj = indicator_dict[freq_key]

            if QLIB_AVAILABLE and not indicators_df.empty:
                indicator_stats = indicator_analysis(indicators_df)
                eval_metrics = indicator_stats['value'].to_dict()

        # Add interpretation
        if 'ffr' in eval_metrics:
            eval_metrics['fill_rate_interpretation'] = (
                "Excellent" if eval_metrics['ffr'] > 0.95 else
                "Good" if eval_metrics['ffr'] > 0.85 else
                "Fair" if eval_metrics['ffr'] > 0.70 else
                "Poor"
            )

        if 'pa' in eval_metrics:
            eval_metrics['price_advantage_interpretation'] = (
                "Favorable" if eval_metrics['pa'] > 0 else
                "Unfavorable (slippage)"
            )

        return eval_metrics

    @staticmethod
    def generate_performance_report(
        backtest_results: Dict,
        freq: str = "day",
    ) -> str:
        """
        Generate a comprehensive performance report.

        Parameters
        ----------
        backtest_results : Dict
            Results from run_backtest_with_orders or run_backtest_with_signals
        freq : str
            Trading frequency

        Returns
        -------
        str
            Formatted performance report
        """
        report_lines = [
            "=" * 70,
            "PORTFOLIO PERFORMANCE REPORT",
            "=" * 70,
            "",
        ]

        # Extract metrics
        portfolio_metrics = backtest_results.get('portfolio_metrics', {})
        indicators = backtest_results.get('indicators', {})
        config = backtest_results.get('config', {})

        # Config section
        report_lines.extend([
            "BACKTEST CONFIGURATION",
            "-" * 40,
            f"  Period: {config.get('start_time', 'N/A')} to {config.get('end_time', 'N/A')}",
            f"  Initial Capital: ${config.get('account', 0):,.0f}",
            f"  Benchmark: {config.get('benchmark', 'N/A')}",
            "",
        ])

        # Find the correct frequency key
        freq_key = f"1{freq}" if not freq[0].isdigit() else freq

        if portfolio_metrics and freq_key in portfolio_metrics:
            report_df, positions = portfolio_metrics[freq_key]

            if not report_df.empty:
                # Calculate returns
                total_return = report_df['return'].sum()
                bench_return = report_df['bench'].sum()
                excess_return = total_return - bench_return
                total_cost = report_df['cost'].sum()

                report_lines.extend([
                    "RETURN SUMMARY",
                    "-" * 40,
                    f"  Total Return: {total_return*100:.2f}%",
                    f"  Benchmark Return: {bench_return*100:.2f}%",
                    f"  Excess Return (gross): {excess_return*100:.2f}%",
                    f"  Excess Return (net): {(excess_return - total_cost)*100:.2f}%",
                    f"  Total Transaction Cost: {total_cost*100:.2f}%",
                    "",
                ])

                # Risk metrics
                returns = report_df['return'] - report_df['bench']
                risk_metrics = FundamentalTradingWorkflow.calculate_risk_metrics(returns, freq)

                report_lines.extend([
                    "RISK METRICS",
                    "-" * 40,
                    f"  Annualized Return: {risk_metrics.get('annualized_return', 0)*100:.2f}%",
                    f"  Annualized Volatility: {risk_metrics.get('annualized_volatility', risk_metrics.get('std', 0)*np.sqrt(252))*100:.2f}%",
                    f"  Sharpe Ratio: {risk_metrics.get('information_ratio', risk_metrics.get('sharpe_ratio', 0)):.3f}",
                    f"  Sortino Ratio: {risk_metrics.get('sortino_ratio', 0):.3f}",
                    f"  Max Drawdown: {risk_metrics.get('max_drawdown', 0)*100:.2f}%",
                    f"  Calmar Ratio: {risk_metrics.get('calmar_ratio', 0):.3f}",
                    f"  VaR (95%): {risk_metrics.get('var_95', 0)*100:.2f}%",
                    "",
                ])

                # Execution quality
                exec_quality = FundamentalTradingWorkflow.evaluate_execution_quality(indicators, freq)
                if exec_quality:
                    report_lines.extend([
                        "EXECUTION QUALITY",
                        "-" * 40,
                        f"  Fill Rate: {exec_quality.get('ffr', 0)*100:.2f}% ({exec_quality.get('fill_rate_interpretation', 'N/A')})",
                        f"  Price Advantage: {exec_quality.get('pa', 0)*10000:.2f} bps ({exec_quality.get('price_advantage_interpretation', 'N/A')})",
                        f"  Positive Trade Rate: {exec_quality.get('pos', 0)*100:.2f}%",
                        "",
                    ])

        report_lines.extend([
            "=" * 70,
        ])

        return "\n".join(report_lines)

    # =========================================================================
    # SECTION 5: DEMO MODE (when Qlib data not available)
    # =========================================================================

    def _demo_backtest_results(self, orders_df: Optional[pd.DataFrame]) -> Dict:
        """Generate demo results when Qlib is not fully initialized."""
        print("\n[DEMO MODE] Generating simulated backtest results...")

        # Generate synthetic data
        dates = pd.date_range('2020-01-01', '2020-12-31', freq='B')

        # Simulate returns
        np.random.seed(42)
        returns = np.random.normal(0.0005, 0.015, len(dates))
        bench = np.random.normal(0.0003, 0.012, len(dates))

        report_df = pd.DataFrame({
            'return': returns,
            'bench': bench,
            'cost': np.abs(returns) * 0.001,
            'turnover': np.random.uniform(0.01, 0.1, len(dates)),
        }, index=dates)
        report_df.index.name = 'date'

        # Simulate indicators
        indicators_df = pd.DataFrame({
            'ffr': np.random.uniform(0.9, 1.0, len(dates)),
            'pa': np.random.normal(0.0001, 0.0005, len(dates)),
            'pos': np.random.uniform(0.45, 0.55, len(dates)),
            'count': np.random.randint(10, 50, len(dates)),
            'deal_amount': np.random.uniform(1e6, 1e7, len(dates)),
            'value': np.random.uniform(1e8, 1e9, len(dates)),
        }, index=dates)

        return {
            "portfolio_metrics": {"1day": (report_df, {})},
            "indicators": {"1day": (indicators_df, None)},
            "config": {
                "start_time": "2020-01-01",
                "end_time": "2020-12-31",
                "account": 100_000_000,
                "benchmark": self.benchmark,
            },
        }

    # =========================================================================
    # CLI COMMANDS
    # =========================================================================

    def run_backtest(self):
        """Run a demo backtest with sample data."""
        print("Running fundamental trading workflow demo...")

        # Create sample fundamental signals
        signals = {
            'SH600000': {'action': 'buy', 'weight': 0.08, 'conviction': 0.9},
            'SH600519': {'action': 'buy', 'weight': 0.10, 'conviction': 0.85},
            'SH601318': {'action': 'buy', 'weight': 0.06, 'conviction': 0.7},
            'SH600036': {'action': 'sell', 'weight': 0.0, 'conviction': 0.8},
        }

        # Convert to orders
        orders_df = self.create_orders_from_fundamental_signals(
            signals,
            date='20200115',
            base_amount=10000,
        )

        print("\n[1] Generated Orders from Fundamental Signals:")
        print(orders_df.to_string(index=False))

        # Run backtest
        results = self.run_backtest_with_orders(
            orders_df,
            start_time="2020-01-01",
            end_time="2020-12-31",
        )

        # Generate report
        report = self.generate_performance_report(results, freq="day")
        print(f"\n{report}")

        return results

    def run_with_sample_orders(self):
        """Run backtest using sample orders CSV file."""
        sample_file = Path(__file__).parent / "sample_orders.csv"

        if not sample_file.exists():
            print(f"Sample file not found. Creating {sample_file}...")
            self._create_sample_orders_file(sample_file)

        orders_df = self.load_orders_from_csv(str(sample_file))

        results = self.run_backtest_with_orders(
            orders_df,
            start_time="2020-01-01",
            end_time="2020-12-31",
        )

        report = self.generate_performance_report(results, freq="day")
        print(f"\n{report}")

        return results

    def run_with_custom_orders(self, order_file: str):
        """
        Run backtest with custom orders from a CSV file.

        Parameters
        ----------
        order_file : str
            Path to CSV file with orders
        """
        orders_df = self.load_orders_from_csv(order_file)

        results = self.run_backtest_with_orders(
            orders_df,
            start_time="2020-01-01",
            end_time="2020-12-31",
        )

        report = self.generate_performance_report(results, freq="day")
        print(f"\n{report}")

        return results

    @staticmethod
    def _create_sample_orders_file(filepath: Path):
        """Create a sample orders CSV file."""
        orders = [
            {'datetime': '20200102', 'instrument': 'SH600000', 'amount': 10000, 'direction': 'buy'},
            {'datetime': '20200102', 'instrument': 'SH600519', 'amount': 5000, 'direction': 'buy'},
            {'datetime': '20200106', 'instrument': 'SH601318', 'amount': 8000, 'direction': 'buy'},
            {'datetime': '20200115', 'instrument': 'SH600000', 'amount': 5000, 'direction': 'sell'},
            {'datetime': '20200203', 'instrument': 'SH600036', 'amount': 10000, 'direction': 'buy'},
            {'datetime': '20200303', 'instrument': 'SH600519', 'amount': 2500, 'direction': 'sell'},
            {'datetime': '20200401', 'instrument': 'SH600036', 'amount': 5000, 'direction': 'sell'},
        ]
        pd.DataFrame(orders).to_csv(filepath, index=False)
        print(f"Created sample orders file: {filepath}")


def main():
    """Entry point for CLI."""
    workflow = FundamentalTradingWorkflow()
    fire.Fire(workflow)


if __name__ == "__main__":
    main()
