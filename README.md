# Institutional Equity Lab
**by Arpit Sharma — IPM 2**

A professional-grade equity valuation dashboard built on Damodaran's DCF framework.

## Features
- Damodaran DCF model selector (DDM / FCFE / FCFF, 1/2/3-stage)
- Monte Carlo GBM simulation (up to 50,000 paths)
- Multi-source data verification (yfinance + Screener.in/Alpha Vantage)
- Cross-verification against Indian brokerage / Wall Street consensus
- Auto-correction when DCF deviates >30% from consensus
- Works for any NSE/BSE/NYSE/NASDAQ ticker dynamically
- Detailed model rationale explaining every Damodaran decision
- Full data audit panel per company

## Run
```bash
pip install -r requirements.txt
streamlit run dashboard.py
```
