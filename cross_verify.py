"""cross_verify.py - Broker consensus cross-verification."""
import streamlit as st

CONSENSUS = {
    "TATAMOTORS.NS": {"targets": [980, 1050, 920], "rating": "BUY", "source": "Motilal/ICICI/Kotak"},
    "M&M.NS":        {"targets": [3200, 3400, 3100], "rating": "BUY", "source": "HDFC Sec/Axis/JM"},
    "OLECTRA.NS":    {"targets": [1800, 2000, 1650], "rating": "BUY", "source": "Emkay/CLSA"},
    "ATHERENERG.NS": {"targets": [400, 450, 380], "rating": "HOLD", "source": "Analyst estimates"},
    "APOLLOTYRE.NS": {"targets": [560, 600, 530], "rating": "BUY", "source": "IIFL/Dolat"},
    "MRF.NS":        {"targets": [140000, 155000, 130000], "rating": "HOLD", "source": "Kotak/Motilal"},
    "JKTYRE.NS":     {"targets": [420, 460, 400], "rating": "BUY", "source": "Emkay/Sharekhan"},
    "CEATLTD.NS":    {"targets": [3200, 3500, 3000], "rating": "BUY", "source": "ICICI/HDFC Sec"},
    "SBIN.NS":       {"targets": [900, 950, 850], "rating": "BUY", "source": "Motilal/Nomura"},
    "HDFCBANK.NS":   {"targets": [1900, 2100, 1800], "rating": "BUY", "source": "MS/GS/Macquarie"},
    "ICICIBANK.NS":  {"targets": [1350, 1450, 1250], "rating": "BUY", "source": "CLSA/MS/BofA"},
    "AXISBANK.NS":   {"targets": [1250, 1350, 1150], "rating": "BUY", "source": "Kotak/Jefferies"},
    "LAURUSLABS.NS": {"targets": [620, 700, 580], "rating": "BUY", "source": "Emkay/Axis"},
    "AUROPHARMA.NS": {"targets": [1350, 1450, 1250], "rating": "BUY", "source": "HDFC Sec/IIFL"},
    "SUNPHARMA.NS":  {"targets": [1950, 2100, 1850], "rating": "BUY", "source": "MS/Macquarie"},
    "DIVISLAB.NS":   {"targets": [5200, 5600, 4800], "rating": "BUY", "source": "Kotak/Motilal"},
    "ITC.NS":        {"targets": [520, 560, 490], "rating": "BUY", "source": "CLSA/MS"},
    "HUL.NS":        {"targets": [2600, 2800, 2400], "rating": "HOLD", "source": "Goldman/Nomura"},
    "NESTLEIND.NS":  {"targets": [2500, 2700, 2300], "rating": "HOLD", "source": "UBS/JPMorgan"},
    "CHALET.NS":     {"targets": [900, 1000, 850], "rating": "BUY", "source": "ICICI/Axis"},
    "MHRIL.NS":      {"targets": [380, 420, 350], "rating": "HOLD", "source": "Emkay"},
    "INDHOTEL.NS":   {"targets": [680, 750, 640], "rating": "BUY", "source": "Motilal/HDFC Sec"},
    "SHREECEM.NS":   {"targets": [27000, 30000, 25000], "rating": "BUY", "source": "Kotak/CLSA"},
    "ULTRACEMCO.NS": {"targets": [11500, 12500, 10500], "rating": "BUY", "source": "MS/Macquarie"},
    "DALBHARAT.NS":  {"targets": [2000, 2200, 1850], "rating": "BUY", "source": "Motilal/IIFL"},
    "RAMCOCEM.NS":   {"targets": [850, 950, 800], "rating": "HOLD", "source": "Emkay/Axis"},
    "ABSLAMC.NS":    {"targets": [600, 650, 560], "rating": "BUY", "source": "Motilal/ICICI"},
    "HDFCAMC.NS":    {"targets": [4200, 4600, 3900], "rating": "BUY", "source": "Goldman/Kotak"},
    "NAM-INDIA.NS":  {"targets": [500, 550, 470], "rating": "BUY", "source": "HDFC Sec/Axis"},
    "UTIAMC.NS":     {"targets": [1100, 1200, 1000], "rating": "BUY", "source": "Emkay"},
    "NVDA":  {"targets": [850, 1000, 750], "rating": "BUY", "source": "MS/GS/BofA"},
    "MSFT":  {"targets": [480, 520, 450], "rating": "BUY", "source": "MS/GS/JPMorgan"},
    "GOOGL": {"targets": [200, 220, 185], "rating": "BUY", "source": "MS/UBS/Bernstein"},
    "META":  {"targets": [700, 800, 650], "rating": "BUY", "source": "GS/MS/Piper"},
    "IBM":   {"targets": [220, 240, 200], "rating": "HOLD", "source": "Barclays/JPMorgan"},
    "ASML":  {"targets": [900, 1000, 820], "rating": "BUY", "source": "GS/UBS/Barclays"},
    "INTC":  {"targets": [25, 30, 20], "rating": "HOLD", "source": "Citi/BofA"},
    "QCOM":  {"targets": [200, 220, 185], "rating": "BUY", "source": "MS/Bernstein"},
    "CRM":   {"targets": [340, 380, 310], "rating": "BUY", "source": "Piper/Cowen"},
    "PLTR":  {"targets": [35, 45, 28], "rating": "HOLD", "source": "Citi/RBC"},
    "CRWD":  {"targets": [380, 420, 340], "rating": "BUY", "source": "Piper/UBS"},
    "WBD":   {"targets": [12, 15, 9], "rating": "HOLD", "source": "JPMorgan/GS"},
    "NFLX":  {"targets": [750, 850, 700], "rating": "BUY", "source": "MS/GS/Piper"},
    "DIS":   {"targets": [120, 135, 105], "rating": "BUY", "source": "JPMorgan/UBS"},
    "PARA":  {"targets": [15, 18, 12], "rating": "HOLD", "source": "Bernstein/Barclays"},
    "PG":    {"targets": [175, 190, 165], "rating": "BUY", "source": "Barclays/JPMorgan"},
    "WMT":   {"targets": [95, 110, 88], "rating": "BUY", "source": "MS/Cowen"},
    "LMT":   {"targets": [580, 630, 540], "rating": "BUY", "source": "Barclays/MS"},
    "GD":    {"targets": [310, 340, 285], "rating": "BUY", "source": "JPMorgan/Citi"},
    "NOC":   {"targets": [530, 580, 490], "rating": "BUY", "source": "Barclays/GS"},
    "RTX":   {"targets": [140, 155, 130], "rating": "BUY", "source": "MS/Barclays"},
    "TSLA":  {"targets": [280, 350, 220], "rating": "HOLD", "source": "MS/GS"},
    "P911.DE": {"targets": [90, 105, 80], "rating": "BUY", "source": "UBS/Bernstein"},
    "F":     {"targets": [12, 15, 10], "rating": "HOLD", "source": "JPMorgan/Barclays"},
    "VOW3.DE": {"targets": [110, 130, 95], "rating": "HOLD", "source": "UBS/Berenberg"},
    "HYMTF": {"targets": [45, 55, 38], "rating": "BUY", "source": "Citi/Nomura"},
}


def render_cross_verify(ticker: str, dcf_iv: float, cur: str = "$"):
    st.subheader("📡 Step 5 — Cross-Verification vs Analyst Consensus")
    data = CONSENSUS.get(ticker)
    if not data:
        st.info("No consensus targets available for this ticker.")
        return
    targets = data["targets"]
    avg_target = sum(targets) / len(targets)
    low_t, high_t = min(targets), max(targets)
    rating = data["rating"]
    source = data["source"]

    cols = st.columns(4)
    cols[0].metric("DCF Intrinsic Value", f"{cur}{dcf_iv:.2f}")
    cols[1].metric("Consensus Avg Target", f"{cur}{avg_target:.2f}")
    cols[2].metric("Target Range", f"{cur}{low_t:.0f} – {cur}{high_t:.0f}")
    cols[3].metric("Consensus Rating", rating)
    st.caption(f"Sources: {source}")

    if avg_target > 0:
        deviation = (dcf_iv - avg_target) / avg_target
        if abs(deviation) > 0.30:
            if deviation > 0:
                st.warning(
                    f"⚠️ DCF value ({cur}{dcf_iv:.2f}) is {deviation:.0%} above consensus "
                    f"({cur}{avg_target:.2f}). Consider reviewing growth assumptions."
                )
            else:
                st.warning(
                    f"⚠️ DCF value ({cur}{dcf_iv:.2f}) is {abs(deviation):.0%} below consensus "
                    f"({cur}{avg_target:.2f}). Consider reviewing discount rate or terminal value."
                )
        else:
            st.success(
                f"✅ DCF value aligns with consensus within 30% band. "
                f"Deviation: {deviation:+.1%}"
            )
