"""data_sources.py - Multi-Source Fundamental Data Engine."""


def _is_indian(ticker):
    return ticker.endswith(".NS") or ticker.endswith(".BO")


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _indian_macro():
    return {"risk_free_rate": 0.072, "erp": 0.065, "inflation_rate": 0.05, "real_growth_rate": 0.06}


def _us_macro():
    return {"risk_free_rate": 0.043, "erp": 0.05, "inflation_rate": 0.024, "real_growth_rate": 0.02}


def _fetch_yfinance(ticker, is_indian):
    import yfinance as yf
    result = {}
    audit = []
    populated = 0
    try:
        t = yf.Ticker(ticker)
        info = t.info or {}
        fin = t.financials
        cf = t.cashflow
        bs = t.balance_sheet
        div = 1e7 if is_indian else 1e6

        for key, row_candidates, use_fin in [
            ("revenue", ["Total Revenue"], True),
            ("ebit", ["EBIT", "Operating Income"], True),
            ("net_income", ["Net Income"], True),
            ("depreciation", ["Reconciled Depreciation", "Depreciation And Amortization"], True),
        ]:
            for row in row_candidates:
                try:
                    src = fin if use_fin else cf
                    if row in src.index:
                        result[key] = float(src.loc[row].iloc[0]) / div
                        populated += 1
                        break
                except Exception:
                    pass

        # depreciation fallback to cashflow
        if "depreciation" not in result:
            try:
                result["depreciation"] = float(cf.loc["Depreciation And Amortization"].iloc[0]) / div
            except Exception:
                pass

        try:
            result["capex"] = abs(float(cf.loc["Capital Expenditure"].iloc[0])) / div
            populated += 1
        except Exception:
            result["capex"] = 0

        try:
            result["delta_wc"] = abs(float(cf.loc["Change In Working Capital"].iloc[0])) / div
        except Exception:
            result["delta_wc"] = 0

        try:
            result["total_debt"] = float(bs.loc["Total Debt"].iloc[0]) / div
            populated += 1
        except Exception:
            try:
                result["total_debt"] = float(bs.loc["Long Term Debt"].iloc[0]) / div
            except Exception:
                result["total_debt"] = 0

        try:
            result["cash"] = float(bs.loc["Cash And Cash Equivalents"].iloc[0]) / div
            populated += 1
        except Exception:
            result["cash"] = 0

        try:
            result["shares_outstanding"] = float(info.get("sharesOutstanding", 0)) / div
        except Exception:
            result["shares_outstanding"] = 0

        result["beta"] = float(info.get("beta", 1.0) or 1.0)

        try:
            result["dividends_total"] = abs(float(cf.loc["Common Stock Dividend Paid"].iloc[0])) / div
        except Exception:
            try:
                result["dividends_total"] = abs(float(cf.loc["Cash Dividends Paid"].iloc[0])) / div
            except Exception:
                result["dividends_total"] = 0

        macro = _indian_macro() if is_indian else _us_macro()
        result.update(macro)
        rf = macro["risk_free_rate"]
        erp = macro["erp"]
        infl = macro["inflation_rate"]
        real_g = macro["real_growth_rate"]
        beta = result["beta"]
        ebit = result.get("ebit", 0)
        ni = result.get("net_income", 0)
        tax = _clamp((ebit - ni) / ebit, 0.05, 0.40) if ebit else (0.25 if is_indian else 0.20)
        result["tax_rate"] = round(tax, 4)
        ke = rf + beta * erp
        result["cost_of_equity"] = round(ke, 4)
        mc = float(info.get("marketCap", 0) or 0) / div
        td = result.get("total_debt", 0)
        dr = _clamp(td / (td + mc) if (td + mc) > 0 else 0.30, 0.0, 0.95)
        result["debt_ratio"] = round(dr, 4)
        kd = rf + 0.02
        result["wacc"] = round(ke * (1 - dr) + kd * (1 - tax) * dr, 4)
        result["stable_growth"] = round(infl + real_g * 0.5, 4)

        try:
            rev_s = fin.loc["Total Revenue"]
            if len(rev_s) >= 2:
                g = (float(rev_s.iloc[0]) - float(rev_s.iloc[1])) / abs(float(rev_s.iloc[1]))
                result["firm_growth_rate"] = round(_clamp(g, -0.20, 0.50), 4)
            else:
                result["firm_growth_rate"] = round(result["stable_growth"] * 2, 4)
        except Exception:
            result["firm_growth_rate"] = round(result["stable_growth"] * 2, 4)

        rev = result.get("revenue", 1) or 1
        gross_margin = (rev - result.get("capex", 0)) / rev
        result["has_competitive_adv"] = gross_margin > (0.25 if is_indian else 0.35)

        try:
            debt_s = bs.loc["Total Debt"]
            if len(debt_s) >= 2:
                chg = abs((float(debt_s.iloc[0]) - float(debt_s.iloc[1])) / abs(float(debt_s.iloc[1])))
                result["debt_ratio_changing"] = chg > 0.10
            else:
                result["debt_ratio_changing"] = False
        except Exception:
            result["debt_ratio_changing"] = False

        result["company"] = info.get("longName") or info.get("shortName") or ticker
        result["currency"] = "\u20b9" if is_indian else "$"
        result["unit"] = "Cr" if is_indian else "M"
        audit.append(f"yfinance: fetched {populated} fields OK")
        result["_yf_populated"] = populated
    except Exception as e:
        audit.append(f"yfinance failed: {e}")
        result["_yf_populated"] = 0
    result["_audit_log"] = audit
    return result


def _fetch_screener(ticker):
    try:
        import requests
        from bs4 import BeautifulSoup
        sym = ticker.replace(".NS", "").replace(".BO", "")
        url = f"https://www.screener.in/company/{sym}/consolidated/"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
        r = requests.get(url, headers=headers, timeout=10)
        if r.status_code != 200:
            return {}
        soup = BeautifulSoup(r.text, "lxml")
        result = {}
        for li in soup.select("li.flex"):
            name_el = li.find("span", class_="name")
            val_el = li.find("span", class_="value") or li.find("span", class_="number")
            if not name_el or not val_el:
                continue
            name = name_el.get_text(strip=True).lower()
            try:
                val = float(val_el.get_text(strip=True).replace(",", "").replace("\u20b9", ""))
            except ValueError:
                continue
            if "revenue" in name or "sales" in name:
                result["revenue"] = val
            elif "net profit" in name or "pat" in name:
                result["net_income"] = val
            elif "ebitda" in name:
                result["ebit"] = val
        return result
    except Exception:
        return {}


def _fetch_alpha_vantage(ticker):
    try:
        import requests
        r = requests.get(
            f"https://www.alphavantage.co/query?function=OVERVIEW&symbol={ticker}&apikey=demo",
            timeout=10
        )
        data = r.json()
        if "Symbol" not in data:
            return {}
        result = {}
        try:
            result["revenue"] = float(data.get("RevenueTTM", 0)) / 1e6
        except Exception:
            pass
        try:
            result["beta"] = float(data.get("Beta", 1.0))
        except Exception:
            pass
        return result
    except Exception:
        return {}


def _detect_conflicts(base, other, src_a, src_b):
    out = []
    for k in base:
        if k.startswith("_") or k not in other:
            continue
        a, b = base[k], other[k]
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
            continue
        if a == 0:
            continue
        diff = abs(a - b) / abs(a)
        if diff > 0.15:
            out.append({
                "field": k, "source_a": src_a, "val_a": float(a),
                "source_b": src_b, "val_b": float(b), "pct_diff": round(diff * 100, 1),
            })
    return out


def fetch_live_fundamentals(ticker: str) -> dict:
    """Tries multiple sources in order and returns a merged, audited dict."""
    is_indian = _is_indian(ticker)
    audit = []
    conflicts = []
    src_map = {}

    yf_data = _fetch_yfinance(ticker, is_indian)
    audit.extend(yf_data.pop("_audit_log", []))
    yf_pop = yf_data.pop("_yf_populated", 0)

    merged = {k: v for k, v in yf_data.items() if not k.startswith("_")}
    for k in merged:
        src_map[k] = "yfinance"

    second_data = _fetch_screener(ticker) if is_indian else _fetch_alpha_vantage(ticker)
    src2_name = "Screener.in" if is_indian else "Alpha Vantage"
    if second_data:
        audit.append(f"{src2_name}: fetched {len(second_data)} fields")
        new_conflicts = _detect_conflicts(merged, second_data, "yfinance", src2_name)
        conflicts.extend(new_conflicts)
        for k, v in second_data.items():
            if k not in merged or merged.get(k) == 0:
                merged[k] = v
                src_map[k] = src2_name
    else:
        audit.append(f"{src2_name}: no data available")

    conf = 0.5
    if yf_pop > 3:
        conf += 0.3
    if second_data:
        conf += 0.1 if len(conflicts) == 0 else 0.05
    if len(conflicts) > 2:
        conf -= 0.2
    conf = round(max(0.0, min(1.0, conf)), 2)
    audit.append(f"Final confidence score: {conf:.0%}")

    macro = _indian_macro() if is_indian else _us_macro()
    for k, v in macro.items():
        if k not in merged:
            merged[k] = v
            src_map[k] = "derived"

    merged.setdefault("company", ticker)
    merged.setdefault("currency", "\u20b9" if is_indian else "$")
    merged.setdefault("unit", "Cr" if is_indian else "M")
    merged.setdefault("debt_ratio_changing", False)
    merged.setdefault("has_competitive_adv", False)

    merged["_source_map"] = src_map
    merged["_conflicts"] = conflicts
    merged["_confidence"] = conf
    merged["_audit_log"] = audit
    return merged
