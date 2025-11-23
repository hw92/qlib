#!/usr/bin/env python
# Copyright (c) Microsoft Corporation.
# Licensed under the MIT License.

"""
Portfolio Analytics Module for Fundamental Trading

This module provides comprehensive portfolio risk and performance analytics,
designed to work with Qlib backtest outputs or standalone return series.

Key Features:
- Risk metrics (VaR, CVaR, Sharpe, Sortino, Calmar)
- Drawdown analysis
- Portfolio attribution
- Benchmark comparison
- Rolling analytics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
from dataclasses import dataclass


@dataclass
class RiskMetrics:
    """Container for risk metrics."""
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    max_drawdown_duration: int
    var_95: float
    cvar_95: float
    skewness: float
    kurtosis: float


class PortfolioAnalytics:
    """
    Comprehensive portfolio analytics for fundamental trading strategies.

    Example Usage:
        >>> analytics = PortfolioAnalytics(returns_series, benchmark_series)
        >>> risk = analytics.calculate_risk_metrics()
        >>> print(f"Sharpe Ratio: {risk.sharpe_ratio:.2f}")
    """

    def __init__(
        self,
        returns: pd.Series,
        benchmark: Optional[pd.Series] = None,
        risk_free_rate: float = 0.02,
        periods_per_year: int = 252,
    ):
        """
        Initialize portfolio analytics.

        Parameters
        ----------
        returns : pd.Series
            Portfolio returns (daily or periodic)
        benchmark : pd.Series, optional
            Benchmark returns for comparison
        risk_free_rate : float
            Annual risk-free rate (default 2%)
        periods_per_year : int
            Number of periods per year for annualization (252 for daily)
        """
        self.returns = returns.dropna()
        self.benchmark = benchmark.dropna() if benchmark is not None else None
        self.risk_free_rate = risk_free_rate
        self.periods_per_year = periods_per_year
        self._daily_rf = risk_free_rate / periods_per_year

    # =========================================================================
    # CORE RISK METRICS
    # =========================================================================

    def calculate_risk_metrics(self) -> RiskMetrics:
        """Calculate comprehensive risk metrics."""
        r = self.returns
        n = self.periods_per_year

        # Basic statistics
        mean_return = r.mean()
        volatility = r.std()

        # Annualized metrics
        ann_return = mean_return * n
        ann_volatility = volatility * np.sqrt(n)

        # Sharpe Ratio
        excess_return = mean_return - self._daily_rf
        sharpe = (excess_return * n) / ann_volatility if ann_volatility > 0 else 0

        # Sortino Ratio (downside deviation)
        downside_returns = r[r < 0]
        downside_std = downside_returns.std() * np.sqrt(n) if len(downside_returns) > 0 else 0
        sortino = (ann_return - self.risk_free_rate) / downside_std if downside_std > 0 else np.inf

        # Drawdown analysis
        dd_info = self.calculate_drawdowns()
        max_dd = dd_info['max_drawdown']
        max_dd_duration = dd_info['max_duration']

        # Calmar Ratio
        calmar = ann_return / abs(max_dd) if max_dd < 0 else np.inf

        # VaR and CVaR
        var_95 = r.quantile(0.05)
        cvar_95 = r[r <= var_95].mean() if len(r[r <= var_95]) > 0 else var_95

        return RiskMetrics(
            annualized_return=ann_return,
            annualized_volatility=ann_volatility,
            sharpe_ratio=sharpe,
            sortino_ratio=sortino,
            calmar_ratio=calmar,
            max_drawdown=max_dd,
            max_drawdown_duration=max_dd_duration,
            var_95=var_95,
            cvar_95=cvar_95,
            skewness=r.skew(),
            kurtosis=r.kurtosis(),
        )

    def calculate_drawdowns(self) -> Dict:
        """
        Calculate drawdown statistics.

        Returns
        -------
        Dict
            Drawdown metrics including max drawdown, duration, and recovery
        """
        cumulative = (1 + self.returns).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max

        # Max drawdown
        max_dd = drawdown.min()
        max_dd_end = drawdown.idxmin()

        # Find drawdown start (peak before max drawdown)
        cumulative_to_trough = cumulative[:max_dd_end]
        max_dd_start = cumulative_to_trough.idxmax()

        # Find recovery (when cumulative exceeds previous peak)
        if max_dd_end < cumulative.index[-1]:
            post_trough = cumulative[max_dd_end:]
            recovery_mask = post_trough >= running_max[max_dd_start]
            if recovery_mask.any():
                recovery_date = post_trough[recovery_mask].index[0]
                recovery_days = (recovery_date - max_dd_end).days
            else:
                recovery_date = None
                recovery_days = (cumulative.index[-1] - max_dd_end).days
        else:
            recovery_date = None
            recovery_days = 0

        # Duration
        dd_duration = (max_dd_end - max_dd_start).days if hasattr(max_dd_end - max_dd_start, 'days') else 0

        return {
            'max_drawdown': max_dd,
            'max_drawdown_start': max_dd_start,
            'max_drawdown_end': max_dd_end,
            'max_duration': dd_duration,
            'recovery_days': recovery_days,
            'recovery_date': recovery_date,
            'drawdown_series': drawdown,
        }

    # =========================================================================
    # BENCHMARK COMPARISON
    # =========================================================================

    def calculate_benchmark_metrics(self) -> Dict:
        """
        Calculate metrics relative to benchmark.

        Returns
        -------
        Dict
            Benchmark-relative metrics
        """
        if self.benchmark is None:
            return {}

        # Align returns
        aligned = pd.concat([self.returns, self.benchmark], axis=1, join='inner')
        aligned.columns = ['portfolio', 'benchmark']

        excess_returns = aligned['portfolio'] - aligned['benchmark']
        tracking_error = excess_returns.std() * np.sqrt(self.periods_per_year)

        # Information Ratio
        ann_excess = excess_returns.mean() * self.periods_per_year
        info_ratio = ann_excess / tracking_error if tracking_error > 0 else 0

        # Beta and Alpha (CAPM)
        cov = aligned.cov()
        beta = cov.loc['portfolio', 'benchmark'] / aligned['benchmark'].var()

        ann_portfolio = aligned['portfolio'].mean() * self.periods_per_year
        ann_benchmark = aligned['benchmark'].mean() * self.periods_per_year
        alpha = ann_portfolio - (self.risk_free_rate + beta * (ann_benchmark - self.risk_free_rate))

        # R-squared
        correlation = aligned.corr().loc['portfolio', 'benchmark']
        r_squared = correlation ** 2

        # Up/Down capture
        up_market = aligned['benchmark'] > 0
        down_market = aligned['benchmark'] < 0

        up_capture = (
            aligned.loc[up_market, 'portfolio'].mean() /
            aligned.loc[up_market, 'benchmark'].mean()
        ) if up_market.any() and aligned.loc[up_market, 'benchmark'].mean() != 0 else 0

        down_capture = (
            aligned.loc[down_market, 'portfolio'].mean() /
            aligned.loc[down_market, 'benchmark'].mean()
        ) if down_market.any() and aligned.loc[down_market, 'benchmark'].mean() != 0 else 0

        return {
            'alpha': alpha,
            'beta': beta,
            'r_squared': r_squared,
            'tracking_error': tracking_error,
            'information_ratio': info_ratio,
            'up_capture': up_capture,
            'down_capture': down_capture,
            'correlation': correlation,
        }

    # =========================================================================
    # ROLLING ANALYTICS
    # =========================================================================

    def calculate_rolling_metrics(
        self,
        window: int = 60,
    ) -> pd.DataFrame:
        """
        Calculate rolling risk metrics.

        Parameters
        ----------
        window : int
            Rolling window size (default 60 days)

        Returns
        -------
        pd.DataFrame
            Rolling metrics over time
        """
        r = self.returns
        n = self.periods_per_year

        # Rolling calculations
        rolling_mean = r.rolling(window).mean() * n
        rolling_vol = r.rolling(window).std() * np.sqrt(n)
        rolling_sharpe = rolling_mean / rolling_vol

        # Rolling drawdown
        cumulative = (1 + r).cumprod()
        rolling_max = cumulative.rolling(window, min_periods=1).max()
        rolling_dd = (cumulative - rolling_max) / rolling_max

        return pd.DataFrame({
            'rolling_return': rolling_mean,
            'rolling_volatility': rolling_vol,
            'rolling_sharpe': rolling_sharpe,
            'rolling_drawdown': rolling_dd,
        })

    # =========================================================================
    # RETURN DECOMPOSITION
    # =========================================================================

    def decompose_returns(
        self,
        factor_returns: Optional[pd.DataFrame] = None,
    ) -> Dict:
        """
        Decompose returns into systematic and idiosyncratic components.

        Parameters
        ----------
        factor_returns : pd.DataFrame, optional
            Factor return series (columns are factors)

        Returns
        -------
        Dict
            Return decomposition results
        """
        result = {
            'total_return': (1 + self.returns).prod() - 1,
            'annualized_return': self.returns.mean() * self.periods_per_year,
            'num_periods': len(self.returns),
        }

        if self.benchmark is not None:
            aligned = pd.concat([self.returns, self.benchmark], axis=1, join='inner')
            aligned.columns = ['portfolio', 'benchmark']

            result['benchmark_return'] = (1 + aligned['benchmark']).prod() - 1
            result['excess_return'] = result['total_return'] - result['benchmark_return']

            # Attribution
            cov = aligned.cov()
            beta = cov.loc['portfolio', 'benchmark'] / aligned['benchmark'].var()
            result['systematic_return'] = beta * result['benchmark_return']
            result['idiosyncratic_return'] = result['total_return'] - result['systematic_return']

        return result

    # =========================================================================
    # PERIOD ANALYSIS
    # =========================================================================

    def calculate_period_returns(self) -> Dict[str, pd.Series]:
        """
        Calculate returns by different time periods.

        Returns
        -------
        Dict[str, pd.Series]
            Returns aggregated by month, quarter, and year
        """
        r = self.returns

        return {
            'monthly': r.resample('M').apply(lambda x: (1 + x).prod() - 1),
            'quarterly': r.resample('Q').apply(lambda x: (1 + x).prod() - 1),
            'yearly': r.resample('Y').apply(lambda x: (1 + x).prod() - 1),
        }

    def calculate_win_loss_stats(self) -> Dict:
        """
        Calculate win/loss statistics.

        Returns
        -------
        Dict
            Win/loss metrics
        """
        r = self.returns

        winning_days = r[r > 0]
        losing_days = r[r < 0]

        avg_win = winning_days.mean() if len(winning_days) > 0 else 0
        avg_loss = losing_days.mean() if len(losing_days) > 0 else 0

        return {
            'win_rate': len(winning_days) / len(r) if len(r) > 0 else 0,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'win_loss_ratio': abs(avg_win / avg_loss) if avg_loss != 0 else np.inf,
            'profit_factor': (
                winning_days.sum() / abs(losing_days.sum())
                if losing_days.sum() != 0 else np.inf
            ),
            'largest_win': r.max(),
            'largest_loss': r.min(),
            'consecutive_wins': self._max_consecutive(r > 0),
            'consecutive_losses': self._max_consecutive(r < 0),
        }

    @staticmethod
    def _max_consecutive(condition: pd.Series) -> int:
        """Calculate maximum consecutive True values."""
        groups = (condition != condition.shift()).cumsum()
        return condition.groupby(groups).sum().max()


# =========================================================================
# UTILITY FUNCTIONS
# =========================================================================

def generate_risk_report(
    returns: pd.Series,
    benchmark: Optional[pd.Series] = None,
    name: str = "Portfolio",
) -> str:
    """
    Generate a formatted risk report.

    Parameters
    ----------
    returns : pd.Series
        Portfolio returns
    benchmark : pd.Series, optional
        Benchmark returns
    name : str
        Portfolio name for report

    Returns
    -------
    str
        Formatted risk report
    """
    analytics = PortfolioAnalytics(returns, benchmark)
    risk = analytics.calculate_risk_metrics()
    dd_info = analytics.calculate_drawdowns()
    win_loss = analytics.calculate_win_loss_stats()

    lines = [
        f"\n{'='*60}",
        f"RISK REPORT: {name}",
        f"{'='*60}",
        f"\nPERFORMANCE METRICS",
        f"{'-'*40}",
        f"  Annualized Return:     {risk.annualized_return*100:>8.2f}%",
        f"  Annualized Volatility: {risk.annualized_volatility*100:>8.2f}%",
        f"  Sharpe Ratio:          {risk.sharpe_ratio:>8.2f}",
        f"  Sortino Ratio:         {risk.sortino_ratio:>8.2f}",
        f"  Calmar Ratio:          {risk.calmar_ratio:>8.2f}",
        f"\nRISK METRICS",
        f"{'-'*40}",
        f"  Max Drawdown:          {risk.max_drawdown*100:>8.2f}%",
        f"  Drawdown Duration:     {risk.max_drawdown_duration:>8d} days",
        f"  VaR (95%):             {risk.var_95*100:>8.2f}%",
        f"  CVaR (95%):            {risk.cvar_95*100:>8.2f}%",
        f"  Skewness:              {risk.skewness:>8.2f}",
        f"  Kurtosis:              {risk.kurtosis:>8.2f}",
        f"\nWIN/LOSS ANALYSIS",
        f"{'-'*40}",
        f"  Win Rate:              {win_loss['win_rate']*100:>8.2f}%",
        f"  Avg Win:               {win_loss['avg_win']*100:>8.2f}%",
        f"  Avg Loss:              {win_loss['avg_loss']*100:>8.2f}%",
        f"  Win/Loss Ratio:        {win_loss['win_loss_ratio']:>8.2f}",
        f"  Profit Factor:         {win_loss['profit_factor']:>8.2f}",
    ]

    if benchmark is not None:
        bench_metrics = analytics.calculate_benchmark_metrics()
        lines.extend([
            f"\nBENCHMARK COMPARISON",
            f"{'-'*40}",
            f"  Alpha:                 {bench_metrics['alpha']*100:>8.2f}%",
            f"  Beta:                  {bench_metrics['beta']:>8.2f}",
            f"  R-Squared:             {bench_metrics['r_squared']:>8.2f}",
            f"  Tracking Error:        {bench_metrics['tracking_error']*100:>8.2f}%",
            f"  Information Ratio:     {bench_metrics['information_ratio']:>8.2f}",
            f"  Up Capture:            {bench_metrics['up_capture']*100:>8.2f}%",
            f"  Down Capture:          {bench_metrics['down_capture']*100:>8.2f}%",
        ])

    lines.append(f"{'='*60}\n")

    return "\n".join(lines)


if __name__ == "__main__":
    # Demo usage
    np.random.seed(42)
    dates = pd.date_range('2020-01-01', '2023-12-31', freq='B')

    # Simulate portfolio returns
    portfolio_returns = pd.Series(
        np.random.normal(0.0005, 0.015, len(dates)),
        index=dates,
        name='portfolio'
    )

    # Simulate benchmark returns
    benchmark_returns = pd.Series(
        np.random.normal(0.0003, 0.012, len(dates)),
        index=dates,
        name='benchmark'
    )

    # Generate report
    report = generate_risk_report(portfolio_returns, benchmark_returns, "Demo Portfolio")
    print(report)
