"""risk_metrics.py - Risk metrics calculator."""
import numpy as np
import pandas as pd


def compute_risk_metrics(mc: dict) -> dict:
    paths = mc["paths"]
    s0 = mc["s0"]
    final = paths[-1]
    returns = (final - s0) / s0

    mean_price = float(np.mean(final))
    median_price = float(np.median(final))
    prob_profit = float(np.mean(final > s0))
    var_95 = float(np.percentile(returns, 5))
    var_99 = float(np.percentile(returns, 1))
    cvar_95 = float(returns[returns <= var_95].mean()) if (returns <= var_95).any() else var_95
    max_loss = float(returns.min())
    max_gain = float(returns.max())
    p10 = float(np.percentile(final, 10))
    p90 = float(np.percentile(final, 90))

    # Annualised Sharpe approximation
    log_ret = np.log(paths[1:] / paths[:-1])
    ann_ret = float(log_ret.mean() * 252)
    ann_vol = float(log_ret.std() * np.sqrt(252))
    sharpe = (ann_ret - 0.043) / ann_vol if ann_vol > 0 else 0

    return {
        "mean_price": mean_price, "median_price": median_price,
        "prob_profit": prob_profit,
        "var_95": var_95, "var_99": var_99, "cvar_95": cvar_95,
        "max_loss": max_loss, "max_gain": max_gain,
        "p10_price": p10, "p90_price": p90,
        "ann_return": ann_ret, "ann_vol": ann_vol, "sharpe": sharpe,
    }


def format_risk_table(m: dict, cur: str = "$") -> pd.DataFrame:
    rows = [
        ("Mean Final Price", f"{cur}{m['mean_price']:.2f}"),
        ("Median Final Price", f"{cur}{m['median_price']:.2f}"),
        ("P(Profit)", f"{m['prob_profit']:.1%}"),
        ("10th Pct Price", f"{cur}{m['p10_price']:.2f}"),
        ("90th Pct Price", f"{cur}{m['p90_price']:.2f}"),
        ("VaR 95%", f"{m['var_95']:.2%}"),
        ("VaR 99%", f"{m['var_99']:.2%}"),
        ("CVaR 95%", f"{m['cvar_95']:.2%}"),
        ("Max Loss", f"{m['max_loss']:.2%}"),
        ("Max Gain", f"{m['max_gain']:.2%}"),
        ("Ann. Return", f"{m['ann_return']:.2%}"),
        ("Ann. Volatility", f"{m['ann_vol']:.2%}"),
        ("Sharpe Ratio", f"{m['sharpe']:.2f}"),
    ]
    return pd.DataFrame(rows, columns=["Metric", "Value"])
