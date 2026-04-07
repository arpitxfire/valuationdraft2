"""valuation_models.py - Damodaran DCF model selector with rationale paragraphs."""


def choose_valuation_model(sel: dict) -> dict:
    """
    Selects the appropriate Damodaran DCF model and returns model metadata
    including rationale paragraphs.
    """
    ni = sel.get("net_income", 0)
    ebit = sel.get("ebit", 0)
    rev = sel.get("revenue", 1) or 1
    dep = sel.get("depreciation", 0)
    capex = sel.get("capex", 0)
    dwc = sel.get("delta_wc", 0)
    td = sel.get("total_debt", 0)
    divs = sel.get("dividends_total", 0)
    tax = sel.get("tax_rate", 0.25)
    dr = sel.get("debt_ratio", 0.3)
    dr_chg = sel.get("debt_ratio_changing", False)
    ke = sel.get("cost_of_equity", 0.12)
    wacc = sel.get("wacc", 0.10)
    firm_g = sel.get("firm_growth_rate", 0.10)
    stable_g = sel.get("stable_growth", 0.03)
    infl = sel.get("inflation_rate", 0.03)
    real_g = sel.get("real_growth_rate", 0.02)
    cur = sel.get("currency", "$")
    unit = sel.get("unit", "M")
    company = sel.get("company_name", "This company")

    fcff = ebit * (1 - tax) + dep - capex - dwc
    fcfe = ni + dep - capex - dwc
    economy_g = infl + real_g
    trail = []
    paras = []

    # ── Step 1: Earnings sign ─────────────────────────────────────────────────
    earnings_positive = ni > 0
    if earnings_positive:
        trail.append("Earnings: Positive")
        paras.append(
            f"**Earnings Analysis** — We begin by examining the earnings base. **{company}** "
            f"reported net income of {cur}{ni:,.0f} {unit} in the most recent fiscal year, "
            f"which is positive. EBIT stands at {cur}{ebit:,.0f} {unit} ({ebit/rev:.1%} EBIT margin "
            f"on revenue of {cur}{rev:,.0f} {unit}). "
            f"Positive earnings allow us to use current financials directly as the DCF base "
            f"without normalization adjustments."
        )
    else:
        reason = "operating losses"
        if sel.get("startup_negative"):
            reason = "early-stage investment (startup phase)"
        elif sel.get("cyclical_negative"):
            reason = "cyclical industry downturn"
        elif sel.get("temporary_negative"):
            reason = "temporary one-off charges or restructuring"
        elif sel.get("excess_debt_negative"):
            reason = "excess debt interest burden"
        trail.append(f"Earnings: Negative ({reason})")
        paras.append(
            f"**Earnings Analysis** — We begin by examining the earnings base. **{company}** "
            f"reported net income of {cur}{ni:,.0f} {unit}, which is **negative** due to {reason}. "
            f"EBIT of {cur}{ebit:,.0f} {unit} {'is also negative' if ebit < 0 else 'remains positive'}, "
            f"so we rely on FCFF = {cur}{fcff:,.0f} {unit} and project a recovery path "
            f"based on revenue trajectory and margin normalization."
        )

    # ── Step 2: Choose cash flow type ─────────────────────────────────────────
    divs_pct_of_fcfe = abs(divs / fcfe) if fcfe != 0 else 0
    use_ddm = (earnings_positive and abs(divs) > 0 and
               divs_pct_of_fcfe > 0.80 and not dr_chg and dr < 0.20)
    use_fcff = dr_chg or dr > 0.30 or not earnings_positive or fcfe < 0

    if use_ddm:
        model_type = "DDM"
        cashflow_type = "Dividends"
        discount_rate = ke
        trail.append(f"Cash flow: DDM (dividends {divs_pct_of_fcfe:.0%} of FCFE, stable low-debt firm)")
        paras.append(
            f"**Model Selection — Dividend Discount Model (DDM)** — "
            f"We computed FCFE as {cur}{fcfe:,.0f} {unit} vs dividends paid of {cur}{divs:,.0f} {unit} "
            f"— dividends represent {divs_pct_of_fcfe:.0%} of FCFE. "
            f"With debt ratio at {dr:.1%} and no significant debt structure change expected, "
            f"DDM is appropriate: we directly discount dividends using cost of equity ({ke:.2%})."
        )
    elif use_fcff:
        model_type = "FCFF"
        cashflow_type = "FCFF"
        discount_rate = wacc
        if dr_chg:
            reason2 = f"the debt ratio ({dr:.1%}) is expected to change significantly"
        elif dr > 0.30:
            reason2 = f"the firm carries substantial leverage ({dr:.1%} debt ratio)"
        else:
            reason2 = "earnings are negative, making equity-direct discounting unreliable"
        trail.append(f"Cash flow: FCFF (firm-level, {reason2})")
        paras.append(
            f"**Model Selection — FCFF (Firm Value)** — "
            f"We computed FCFE as {cur}{fcfe:,.0f} {unit} vs dividends of {cur}{divs:,.0f} {unit}. "
            f"We use FCFF ({cur}{fcff:,.0f} {unit}) discounted at WACC ({wacc:.2%}) because {reason2}. "
            f"Enterprise value is computed first, then net debt ({cur}{td:,.0f} - {cur}{sel.get('cash',0):,.0f}) "
            f"is subtracted to derive equity value."
        )
    else:
        model_type = "FCFE"
        cashflow_type = "FCFE"
        discount_rate = ke
        trail.append(f"Cash flow: FCFE (equity-direct, stable leverage)")
        paras.append(
            f"**Model Selection — FCFE (Equity Value)** — "
            f"We computed FCFE as {cur}{fcfe:,.0f} {unit} vs dividends of {cur}{divs:,.0f} {unit} "
            f"(payout ratio {divs_pct_of_fcfe:.0%}). With stable leverage ({dr:.1%} debt ratio, "
            f"no significant change expected), we discount FCFE directly at cost of equity ({ke:.2%}), "
            f"bypassing the FCFF-to-equity bridge."
        )

    # ── Step 3: Growth stages ─────────────────────────────────────────────────
    ratio = firm_g / economy_g if economy_g > 0 else 0
    if ratio <= 1.2:
        n_stages = 1
        explicit_years = 5
        growth_label = "stable"
        trail.append(f"Growth: 1-stage (firm_g {firm_g:.1%} ≈ economy {economy_g:.1%})")
    elif ratio <= 2.5:
        n_stages = 2
        explicit_years = 8
        growth_label = "moderate"
        trail.append(f"Growth: 2-stage (firm_g {firm_g:.1%} = {ratio:.1f}x economy)")
    else:
        n_stages = 3
        explicit_years = 10
        growth_label = "high"
        trail.append(f"Growth: 3-stage (firm_g {firm_g:.1%} = {ratio:.1f}x economy, transition needed)")

    paras.append(
        f"**Growth Stage Determination** — "
        f"The firm's expected growth rate of {firm_g:.1%} is compared to nominal economy growth "
        f"of {economy_g:.1%} (= {infl:.1%} inflation + {real_g:.1%} real growth). "
        f"At {ratio:.1f}x the economy rate, this qualifies as **{growth_label} growth**. "
        + (
            f"A single-stage model suffices — we discount {explicit_years} years of explicit cash flows "
            f"plus a terminal value at stable growth ({stable_g:.1%})."
            if n_stages == 1 else
            f"A {n_stages}-stage model is used: {explicit_years} years of explicit high-growth cash flows, "
            f"then {'a transition period before ' if n_stages == 3 else ''}perpetuity at stable growth ({stable_g:.1%})."
        )
    )

    # ── Step 4: Final summary ──────────────────────────────────────────────────
    model_names = {
        ("DDM", 1): "1-Stage DDM",
        ("DDM", 2): "2-Stage DDM",
        ("DDM", 3): "3-Stage DDM",
        ("FCFE", 1): "Gordon Growth FCFE",
        ("FCFE", 2): "2-Stage FCFE",
        ("FCFE", 3): "3-Stage FCFE",
        ("FCFF", 1): "1-Stage FCFF",
        ("FCFF", 2): "2-Stage FCFF",
        ("FCFF", 3): "3-Stage FCFF",
    }
    model_name = model_names.get((model_type, n_stages), f"{n_stages}-Stage {model_type}")
    rate_label = "cost of equity" if model_type in ("DDM", "FCFE") else "WACC"

    paras.append(
        f"**Summary** — For **{company}** we apply the **{model_name}**, "
        f"which discounts {cashflow_type} over a {explicit_years}-year explicit horizon "
        f"using a {rate_label} of {discount_rate:.2%}, "
        f"transitioning to a stable growth rate of {stable_g:.1%} in perpetuity. "
        f"{'The company's competitive advantage supports the premium growth assumption.' if sel.get('has_competitive_adv') else 'The absence of a durable competitive moat warrants conservative growth assumptions.'}"
    )

    return {
        "model_name": model_name,
        "model_type": model_type,
        "cashflow_type": cashflow_type,
        "discount_rate": discount_rate,
        "n_stages": n_stages,
        "explicit_years": explicit_years,
        "firm_growth_rate": firm_g,
        "stable_growth": stable_g,
        "fcff": fcff,
        "fcfe": fcfe,
        "decision_trail": trail,
        "model_rationale_paragraphs": paras,
    }
