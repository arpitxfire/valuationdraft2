"""valuation_engine.py - DCF calculation engine."""

import pandas as pd
from valuation_models import choose_valuation_model


def run_dcf(fd: dict) -> dict:
    """Run the full DCF and return results dict."""
    sel = dict(fd)
    sel["company_name"] = fd.get("company", "Company")
    mc = choose_valuation_model(sel)

    model_type = mc["model_type"]
    n_stages = mc["n_stages"]
    explicit_years = mc["explicit_years"]
    firm_g = mc["firm_growth_rate"]
    stable_g = mc["stable_growth"]
    rate = mc["discount_rate"]
    fcff0 = mc["fcff"]
    fcfe0 = mc["fcfe"]
    divs0 = fd.get("dividends_total", 0)

    if model_type == "DDM":
        base_cf = divs0
    elif model_type == "FCFE":
        base_cf = max(fcfe0, fd.get("net_income", 0) * 0.05)
    else:  # FCFF
        base_cf = fcff0 if fcff0 > 0 else (fd.get("ebit", 0) * (1 - fd.get("tax_rate", 0.25)) * 0.5)
        base_cf = max(base_cf, 1)

    rows = []
    pv_sum = 0.0

    if n_stages == 1:
        growth_schedule = [firm_g] * 5 + [stable_g] * (explicit_years - 5)
        if len(growth_schedule) < explicit_years:
            growth_schedule = [firm_g] * explicit_years
    elif n_stages == 2:
        growth_schedule = [firm_g] * explicit_years
    else:
        # 3-stage: high growth -> linear decline -> stable
        half = explicit_years // 2
        trans = explicit_years - half
        transition = [firm_g + (stable_g - firm_g) * i / trans for i in range(1, trans + 1)]
        growth_schedule = [firm_g] * half + transition

    cf = base_cf
    cumulative_pv = 0
    for yr in range(1, explicit_years + 1):
        g = growth_schedule[yr - 1] if yr - 1 < len(growth_schedule) else stable_g
        cf = cf * (1 + g)
        pv = cf / ((1 + rate) ** yr)
        cumulative_pv += pv
        rows.append({
            "Year": yr,
            "Growth Rate": f"{g:.1%}",
            "Cash Flow": round(cf, 1),
            "Discount Factor": round(1 / (1 + rate) ** yr, 4),
            "Present Value": round(pv, 1),
            "Cumulative PV": round(cumulative_pv, 1),
        })

    # Terminal value
    terminal_cf = cf * (1 + stable_g)
    tv = terminal_cf / (rate - stable_g) if rate > stable_g else terminal_cf * 15
    pv_tv = tv / ((1 + rate) ** explicit_years)
    pv_explicit = cumulative_pv

    enterprise_value = pv_explicit + pv_tv

    td = fd.get("total_debt", 0)
    cash = fd.get("cash", 0)
    net_debt = td - cash
    shares = fd.get("shares_outstanding", 1) or 1

    if model_type == "FCFF":
        equity_value = enterprise_value - net_debt
    else:
        equity_value = enterprise_value

    equity_value = max(equity_value, 0)
    iv_per_share = equity_value / shares if shares > 0 else 0

    df = pd.DataFrame(rows)
    tv_row = pd.DataFrame([{
        "Year": "Terminal",
        "Growth Rate": f"{stable_g:.1%}",
        "Cash Flow": round(terminal_cf, 1),
        "Discount Factor": round(1 / (1 + rate) ** explicit_years, 4),
        "Present Value": round(pv_tv, 1),
        "Cumulative PV": round(enterprise_value, 1),
    }])
    full_df = pd.concat([df, tv_row], ignore_index=True)

    return {
        "model_choice": mc,
        "dcf_table": full_df,
        "pv_explicit": pv_explicit,
        "pv_terminal": pv_tv,
        "enterprise_value": enterprise_value,
        "net_debt": net_debt,
        "equity_value": equity_value,
        "intrinsic_value_per_share": iv_per_share,
    }
