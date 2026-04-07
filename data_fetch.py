"""data_fetch.py - yfinance price data fetcher."""


def get_stock_data(ticker: str):
    import yfinance as yf
    import numpy as np
    t = yf.Ticker(ticker)
    hist = t.history(period="1y")
    if hist.empty:
        raise ValueError(f"No price history for {ticker}")
    prices = hist["Close"]
    s0 = float(prices.iloc[-1])
    log_returns = np.log(prices / prices.shift(1)).dropna()
    mu = float(log_returns.mean() * 252)
    sigma = float(log_returns.std() * np.sqrt(252))
    return s0, mu, sigma, f"Yahoo Finance (1Y history, {len(prices)} days)"
