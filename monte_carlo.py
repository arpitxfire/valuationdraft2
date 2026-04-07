"""monte_carlo.py - GBM Monte Carlo simulation."""
import numpy as np
import plotly.graph_objects as go


def run_monte_carlo(s0, mu, sigma, n_paths=5000, n_days=252):
    dt = 1 / 252
    Z = np.random.standard_normal((n_days, n_paths))
    increments = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * Z
    paths = s0 * np.exp(np.cumsum(increments, axis=0))
    paths = np.vstack([np.full(n_paths, s0), paths])
    return {"paths": paths, "s0": s0, "n_days": n_days, "n_paths": n_paths}


def build_fan_chart(mc, ticker=""):
    paths = mc["paths"]
    pcts = [5, 25, 50, 75, 95]
    x = list(range(paths.shape[0]))
    fig = go.Figure()
    colors = ["rgba(0,100,255,0.08)", "rgba(0,150,255,0.15)", "rgba(0,200,255,0.25)",
              "rgba(0,150,255,0.15)", "rgba(0,100,255,0.08)"]
    labels = ["5th", "25th", "50th", "75th", "95th"]
    data = [np.percentile(paths, p, axis=1) for p in pcts]
    for i, (d, lbl, col) in enumerate(zip(data, labels, colors)):
        fig.add_trace(go.Scatter(x=x, y=d, name=lbl + " pct",
                                 line=dict(width=1 if i != 2 else 2,
                                           color="cyan" if i == 2 else "rgba(100,180,255,0.6)"),
                                 fill="tonexty" if i > 0 else None,
                                 fillcolor=col))
    fig.update_layout(title=f"{ticker} Price Fan Chart", template="plotly_dark",
                      xaxis_title="Days", yaxis_title="Price",
                      height=400, showlegend=True)
    return fig


def build_histogram(mc, ticker=""):
    final_prices = mc["paths"][-1]
    fig = go.Figure(go.Histogram(x=final_prices, nbinsx=60,
                                 marker_color="rgba(0,150,255,0.7)",
                                 marker_line_color="white", marker_line_width=0.5))
    fig.add_vline(x=mc["s0"], line_dash="dash", line_color="yellow",
                  annotation_text="Current")
    fig.add_vline(x=np.median(final_prices), line_dash="dot", line_color="cyan",
                  annotation_text="Median")
    fig.update_layout(title=f"{ticker} Final Price Distribution", template="plotly_dark",
                      xaxis_title="Final Price", yaxis_title="Frequency",
                      height=400)
    return fig
