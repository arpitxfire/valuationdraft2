"""audit_panel.py - Multi-Source Data Audit Panel renderer."""
import streamlit as st
import pandas as pd


def render_audit_panel(ticker: str, fd: dict, model_choice: dict, cur: str):
    """Renders Step 6 — Data Audit & Model Rationale."""
    with st.expander("\U0001f50d Step 6 — Data Audit & Model Rationale", expanded=False):
        source_map = fd.get("_source_map", {})
        conflicts_list = fd.get("_conflicts", [])
        conflict_fields = {c["field"] for c in conflicts_list}

        st.markdown("### A) Data Sources")
        display_fields = [
            ("company","Company"),("revenue","Revenue"),("ebit","EBIT"),
            ("net_income","Net Income"),("depreciation","D&A"),("capex","CapEx"),
            ("delta_wc","\u0394 Working Capital"),("total_debt","Total Debt"),
            ("cash","Cash"),("shares_outstanding","Shares"),("dividends_total","Dividends"),
            ("beta","Beta"),("tax_rate","Tax Rate"),("debt_ratio","Debt Ratio"),
            ("cost_of_equity","Ke"),("wacc","WACC"),
            ("firm_growth_rate","Firm Growth"),("stable_growth","Stable Growth"),
        ]
        rows = []
        for key, label in display_fields:
            if key not in fd:
                continue
            val = fd[key]
            if isinstance(val, float) and key in ("tax_rate","debt_ratio","cost_of_equity",
                                                    "wacc","firm_growth_rate","stable_growth"):
                val_str = f"{val:.2%}"
            elif isinstance(val, (int, float)):
                val_str = f"{val:,.2f}"
            else:
                val_str = str(val)
            source = source_map.get(key, "hardcoded annual report data")
            status = "\u26a0\ufe0f Conflict" if key in conflict_fields else "\u2705"
            rows.append({"Field": label, "Value": val_str, "Source": source, "Status": status})
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        st.markdown("### B) Conflict Warnings")
        if not conflicts_list:
            st.success("No conflicts detected.")
        else:
            for c in conflicts_list:
                st.warning(
                    f"**{c['field'].replace('_',' ').title()}**: "
                    f"{c['source_a']} = {c['val_a']:,.2f} vs "
                    f"{c['source_b']} = {c['val_b']:,.2f} "
                    f"({c['pct_diff']:.1f}% diff). Primary source used."
                )

        st.markdown("### C) WACC Derivation")
        rf = fd.get("risk_free_rate", 0.043)
        beta = fd.get("beta", 1.0)
        erp = fd.get("erp", 0.05)
        ke = fd.get("cost_of_equity", rf + beta * erp)
        kd = rf + 0.02
        dr = fd.get("debt_ratio", 0.30)
        t = fd.get("tax_rate", 0.25)
        wacc = fd.get("wacc", ke * (1-dr) + kd * (1-t) * dr)
        st.code(
            f"Ke  = {rf:.2%} + {beta:.2f} x {erp:.2%} = {ke:.2%}\n"
            f"Kd  = {rf:.2%} + 2.00% = {kd:.2%}\n"
            f"WACC = {ke:.2%}x{1-dr:.2f} + {kd:.2%}x{1-t:.2f}x{dr:.2f} = {wacc:.2%}",
            language=None
        )

        st.markdown("### D) Model Rationale")
        for i, para in enumerate(model_choice.get("model_rationale_paragraphs", [])):
            st.markdown(para)
            if i < len(model_choice.get("model_rationale_paragraphs", [])) - 1:
                st.markdown("---")
        for step in model_choice.get("decision_trail", []):
            st.markdown(f"- {step}")

        st.markdown("### E) Data Confidence")
        confidence = fd.get("_confidence", 0.6)
        if confidence >= 0.8:
            st.markdown(
                f"<div style='background:#1a4a1a;border-left:4px solid #00cc44;padding:10px;border-radius:4px;'>"
                f"\u2705 <b>HIGH CONFIDENCE</b> — Verified by 2+ sources ({confidence:.0%})</div>",
                unsafe_allow_html=True)
        elif confidence >= 0.5:
            st.markdown(
                f"<div style='background:#4a4a1a;border-left:4px solid #ffcc00;padding:10px;border-radius:4px;'>"
                f"\u26a0\ufe0f <b>MEDIUM CONFIDENCE</b> — Primary source only ({confidence:.0%})</div>",
                unsafe_allow_html=True)
        else:
            st.markdown(
                f"<div style='background:#4a1a1a;border-left:4px solid #cc4400;padding:10px;border-radius:4px;'>"
                f"\u274c <b>LOW CONFIDENCE</b> — Fallback data, treat with caution ({confidence:.0%})</div>",
                unsafe_allow_html=True)

        audit_log = fd.get("_audit_log", [])
        if audit_log:
            with st.expander("\U0001f4cb Audit Log"):
                for entry in audit_log:
                    st.text(entry)
