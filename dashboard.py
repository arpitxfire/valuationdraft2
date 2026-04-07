"""dashboard.py - Institutional Equity Lab Streamlit Dashboard."""
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Institutional Equity Lab", page_icon="\U0001f4c8", layout="wide")

st.markdown("""
<style>
[data-testid="stAppViewContainer"]{background:linear-gradient(135deg,#0d1117 0%,#161b22 100%);}
[data-testid="stSidebar"]{background:rgba(22,27,34,0.95);border-right:1px solid #30363d;}
h1,h2,h3{color:#e6edf3;}
div[data-testid="metric-container"]{background:rgba(255,255,255,0.05);border:1px solid rgba(255,255,255,0.1);border-radius:8px;padding:8px;}
</style>""", unsafe_allow_html=True)

GLOBAL_STOCKS = {
    "\U0001f1ee\U0001f1f3 Indian Auto":       ["TATAMOTORS.NS","M&M.NS","OLECTRA.NS","ATHERENERG.NS"],
    "\U0001f1ee\U0001f1f3 Indian Tyres":       ["APOLLOTYRE.NS","MRF.NS","JKTYRE.NS","CEATLTD.NS"],
    "\U0001f1ee\U0001f1f3 Indian Banking":     ["SBIN.NS","HDFCBANK.NS","ICICIBANK.NS","AXISBANK.NS"],
    "\U0001f1ee\U0001f1f3 Indian Pharma":      ["LAURUSLABS.NS","AUROPHARMA.NS","SUNPHARMA.NS","DIVISLAB.NS"],
    "\U0001f1ee\U0001f1f3 Indian Consumer":    ["ITC.NS","HUL.NS","NESTLEIND.NS"],
    "\U0001f1ee\U0001f1f3 Indian Hotels":      ["CHALET.NS","MHRIL.NS","INDHOTEL.NS"],
    "\U0001f1ee\U0001f1f3 Indian Cement":      ["SHREECEM.NS","ULTRACEMCO.NS","DALBHARAT.NS","RAMCOCEM.NS"],
    "\U0001f1ee\U0001f1f3 Indian AMC":         ["ABSLAMC.NS","HDFCAMC.NS","NAM-INDIA.NS","UTIAMC.NS"],
    "\U0001f1fa\U0001f1f8 US Tech":            ["NVDA","MSFT","GOOGL","META","IBM","ASML","INTC","QCOM","CRM","PLTR","CRWD"],
    "\U0001f1fa\U0001f1f8 US Media/Consumer":  ["WBD","NFLX","DIS","PARA","PG","WMT"],
    "\U0001f1fa\U0001f1f8 US Defense":         ["LMT","GD","NOC","RTX"],
    "\U0001f30d Global Auto":                   ["TSLA","P911.DE","F","VOW3.DE","HYMTF"],
}

STOCK_INFO = {
    "TATAMOTORS.NS":"Tata Motors","M&M.NS":"Mahindra","OLECTRA.NS":"Olectra","ATHERENERG.NS":"Ather Energy",
    "APOLLOTYRE.NS":"Apollo Tyres","MRF.NS":"MRF","JKTYRE.NS":"JK Tyre","CEATLTD.NS":"CEAT",
    "SBIN.NS":"SBI","HDFCBANK.NS":"HDFC Bank","ICICIBANK.NS":"ICICI Bank","AXISBANK.NS":"Axis Bank",
    "LAURUSLABS.NS":"Laurus Labs","AUROPHARMA.NS":"Aurobindo","SUNPHARMA.NS":"Sun Pharma","DIVISLAB.NS":"Divi's",
    "ITC.NS":"ITC","HUL.NS":"HUL","NESTLEIND.NS":"Nestle India","CHALET.NS":"Chalet Hotels",
    "MHRIL.NS":"Mahindra Holidays","INDHOTEL.NS":"Indian Hotels",
    "SHREECEM.NS":"Shree Cement","ULTRACEMCO.NS":"UltraTech","DALBHARAT.NS":"Dalmia Bharat","RAMCOCEM.NS":"Ramco Cements",
    "ABSLAMC.NS":"ABSL AMC","HDFCAMC.NS":"HDFC AMC","NAM-INDIA.NS":"NAM India","UTIAMC.NS":"UTI AMC",
    "NVDA":"NVIDIA","MSFT":"Microsoft","GOOGL":"Alphabet","META":"Meta","IBM":"IBM","ASML":"ASML",
    "INTC":"Intel","QCOM":"Qualcomm","CRM":"Salesforce","PLTR":"Palantir","CRWD":"CrowdStrike",
    "WBD":"Warner Bros","NFLX":"Netflix","DIS":"Disney","PARA":"Paramount","PG":"P&G","WMT":"Walmart",
    "LMT":"Lockheed Martin","GD":"General Dynamics","NOC":"Northrop","RTX":"RTX",
    "TSLA":"Tesla","P911.DE":"Porsche","F":"Ford","VOW3.DE":"Volkswagen","HYMTF":"Hyundai",
}

with st.sidebar:
    st.title("\U0001f4c8 Equity Lab")
    st.markdown("**Damodaran DCF Framework**")
    st.divider()
    sector = st.selectbox("Sector", list(GLOBAL_STOCKS.keys()))
    ticker_list = GLOBAL_STOCKS[sector]
    ticker = st.selectbox("Company", ticker_list, format_func=lambda t: f"{STOCK_INFO.get(t,t)} ({t})")
    st.divider()
    custom = st.text_input("Or custom ticker:", placeholder="e.g. AAPL")
    if custom:
        ticker = custom.strip().upper()
    st.divider()
    n_paths = st.slider("MC paths", 500, 50000, 5000, 500)
    n_days = st.slider("Forecast days", 63, 504, 252, 63)
    st.divider()
    st.caption("\u00a9 2025 Arpit Sharma — IPM 2")

st.title("\U0001f3db Institutional Equity Lab")
st.caption("Damodaran DCF | Monte Carlo | Multi-Source Verification")

from financial_data import get_fundamental_data
import data_sources

live_mode = False
fd = None
try:
    fd = get_fundamental_data(ticker)
    if fd.get("_confidence",0.6) >= 0.7 and fd.get("_source_map",{}).get("revenue") != "hardcoded":
        live_mode = True
except ValueError:
    try:
        fd = data_sources.fetch_live_fundamentals(ticker)
        if fd.get("_confidence",0) >= 0.5:
            live_mode = True
            st.info(f"\u26a1 Live Data Mode — confidence: {fd['_confidence']:.0%}")
        else:
            st.error(f"Insufficient data for '{ticker}'. Confidence: {fd.get('_confidence',0):.0%}")
            st.stop()
    except Exception as e:
        st.error(f"Ticker '{ticker}' not found: {e}")
        st.stop()

if fd is None:
    st.stop()

cur = fd.get("currency","$")
unit = fd.get("unit","M")
company = fd.get("company", ticker)

st.header(f"\U0001f4cb {company} ({ticker})")

from valuation_engine import run_dcf
dcf_result = run_dcf(fd)
mc_sel = dcf_result["model_choice"]

st.subheader("\U0001f52c Step 1 — Model Selection")
c1,c2,c3 = st.columns(3)
c1.metric("Model", mc_sel["model_name"])
c2.metric("Cash Flow", mc_sel["cashflow_type"])
c3.metric("Discount Rate", f"{mc_sel['discount_rate']:.2%}")

with st.expander("\U0001f4d6 Why This Model? — Full Rationale"):
    for i,para in enumerate(mc_sel.get("model_rationale_paragraphs",[])):
        st.markdown(para)
        if i < len(mc_sel.get("model_rationale_paragraphs",[]))-1:
            st.markdown("---")
    for step in mc_sel.get("decision_trail",[]):
        st.markdown(f"- {step}")

st.subheader("\U0001f4e5 Step 2 — DCF Inputs")
inputs = {"Parameter":["Revenue","EBIT","Net Income","D&A","CapEx","\u0394WCE","Total Debt","Cash","Shares","Tax Rate","Debt Ratio","Ke","WACC","Firm Growth","Stable Growth","Beta"],
          "Value":[f"{cur}{fd.get(k,0):,.0f} {unit}" if k in ("revenue","ebit","net_income","depreciation","capex","delta_wc","total_debt","cash") else
                   f"{fd.get(k,0):,.0f} {unit}" if k=="shares_outstanding" else f"{fd.get(k,0):.2%}" if k in ("tax_rate","debt_ratio","cost_of_equity","wacc","firm_growth_rate","stable_growth") else f"{fd.get(k,1):.2f}"
                   for k in ("revenue","ebit","net_income","depreciation","capex","delta_wc","total_debt","cash","shares_outstanding","tax_rate","debt_ratio","cost_of_equity","wacc","firm_growth_rate","stable_growth","beta")]}
st.dataframe(pd.DataFrame(inputs), use_container_width=True, hide_index=True)

st.subheader("\U0001f4ca Step 3 — DCF Table & Intrinsic Value")
st.dataframe(dcf_result["dcf_table"], use_container_width=True, hide_index=True)
c1,c2,c3,c4 = st.columns(4)
c1.metric("Enterprise Value", f"{cur}{dcf_result['enterprise_value']:,.1f} {unit}")
c2.metric("Net Debt", f"{cur}{dcf_result['net_debt']:,.1f} {unit}")
c3.metric("Equity Value", f"{cur}{dcf_result['equity_value']:,.1f} {unit}")
c4.metric("Intrinsic Value/Share", f"{cur}{dcf_result['intrinsic_value_per_share']:,.2f}")

st.subheader("\U0001f3b2 Step 4 — Monte Carlo Simulation")
from data_fetch import get_stock_data
from monte_carlo import run_monte_carlo, build_fan_chart, build_histogram
from risk_metrics import compute_risk_metrics, format_risk_table
try:
    s0,mu,sigma,psrc = get_stock_data(ticker)
    st.caption(f"Price data: {psrc}")
    with st.spinner(f"Running {n_paths:,} paths..."):
        mc = run_monte_carlo(s0, mu, sigma, n_paths=n_paths, n_days=n_days)
    ca,cb = st.columns(2)
    with ca: st.plotly_chart(build_fan_chart(mc,ticker), use_container_width=True)
    with cb: st.plotly_chart(build_histogram(mc,ticker), use_container_width=True)
    metrics = compute_risk_metrics(mc)
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Current Price", f"{cur}{s0:.2f}")
    m2.metric("Mean Simulated", f"{cur}{metrics['mean_price']:.2f}")
    m3.metric("P(Profit)", f"{metrics['prob_profit']:.1%}")
    m4.metric("VaR 95%", f"{metrics['var_95']:.1%}")
    with st.expander("\U0001f4cb Full Risk Metrics"):
        st.dataframe(format_risk_table(metrics,cur), use_container_width=True, hide_index=True)
except Exception as e:
    st.warning(f"Monte Carlo skipped: {e}")

from cross_verify import render_cross_verify
render_cross_verify(ticker, dcf_result["intrinsic_value_per_share"], cur)

import audit_panel
audit_panel.render_audit_panel(ticker, fd, mc_sel, cur)
