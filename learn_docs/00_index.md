# Qlib Learning Documentation

A comprehensive guide to understanding and using Microsoft's Qlib - an AI-oriented quantitative investment platform.

## Learning Modules

| Module | Topic | Description |
|--------|-------|-------------|
| [01](01_project_overview.md) | **Project Overview** | What is Qlib, its goals, and key features |
| [02](02_architecture_components.md) | **Architecture & Components** | Detailed architecture, layers, and modules |
| [03](03_builtin_features_indicators.md) | **Built-in Features & Indicators** | Technical indicators, models, and strategies |
| [04](04_highfreq_trading_support.md) | **High-Frequency Trading** | HFT and medium-frequency trading support |
| [05](05_fundamental_trading_usecase.md) | **Fundamental Trading Use Case** | Practical guide for fundamental-based trading |

## Quick Start

```bash
# Install Qlib
pip install pyqlib

# Download data (China market)
wget https://github.com/chenditc/investment_data/releases/latest/download/qlib_bin.tar.gz
mkdir -p ~/.qlib/qlib_data/cn_data
tar -zxvf qlib_bin.tar.gz -C ~/.qlib/qlib_data/cn_data --strip-components=1

# Run a benchmark model
cd examples
qrun benchmarks/LightGBM/workflow_config_lightgbm_Alpha158.yaml
```

## Target Audience

- Quantitative researchers exploring AI-driven investment strategies
- Developers building automated trading systems
- Fundamental analysts seeking quant tools for automation
- Finance professionals interested in ML for trading

## Prerequisites

- Python 3.8+
- Basic understanding of machine learning concepts
- Familiarity with financial markets and trading concepts

## Resources

- [Official Documentation](https://qlib.readthedocs.io/)
- [GitHub Repository](https://github.com/microsoft/qlib)
- [Research Paper](https://arxiv.org/abs/2009.11189)
