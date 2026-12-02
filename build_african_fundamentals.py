import os
import re
import time
from io import StringIO
import yfinance as yf
import logging
logging.getLogger("yfinance").setLevel(logging.CRITICAL)


import pandas as pd
from curl_cffi import requests
from bs4 import BeautifulSoup
from bs4 import BeautifulSoup

EXCHANGES = [
    {"code": "NGX", "af_prefix": "ng", "af_url": "https://africanfinancials.com/nigerian-stock-exchange-share-prices/", "afx_slug": "ngx", "sa_quote": "ngx"},
    {"code": "GSE", "af_prefix": "gh", "af_url": "https://africanfinancials.com/ghana-stock-exchange-share-prices/", "afx_slug": "gse", "sa_quote": "ghse"},
    {"code": "DSE", "af_prefix": "tz", "af_url": "https://africanfinancials.com/dar-es-salaam-stock-exchange-share-prices/", "afx_slug": None, "sa_quote": "dar"},
    {"code": "USE", "af_prefix": "ug", "af_url": "https://africanfinancials.com/uganda-securities-exchange-share-prices/", "afx_slug": "use", "sa_quote": "ugse"},
    {"code": "LUSE", "af_prefix": "zm", "af_url": "https://africanfinancials.com/lusaka-securities-exchange-share-prices/", "afx_slug": "luse", "sa_quote": "luse"},
    {"code": "BSE", "af_prefix": "bw", "af_url": "https://africanfinancials.com/botswana-stock-exchange-share-prices/", "afx_slug": "bse", "sa_quote": "bsm"},
    {"code": "SEM", "af_prefix": "mu", "af_url": "https://africanfinancials.com/stock-exchange-of-mauritius-sem-share-prices/", "afx_slug": None, "sa_quote": "muse"},
    {"code": "MSE", "af_prefix": "mw", "af_url": "https://africanfinancials.com/malawi-stock-exchange-share-prices/", "afx_slug": "mse", "sa_quote": "mal"},
    {"code": "ZSE", "af_prefix": "zw", "af_url": "https://africanfinancials.com/zimbabwe-stock-exchange-share-prices/", "afx_slug": "zse", "sa_quote": "zmse"},
    {"code": "VFEX", "af_prefix": "vf", "af_url": "https://africanfinancials.com/victoria-falls-stock-exchange-share-prices/", "afx_slug": None, "sa_quote": None},
    {"code": "JSE", "af_prefix": "za", "af_url": "https://africanfinancials.com/johannesburg-stock-exchange-share-prices/", "afx_slug": "jse", "sa_quote": "jse", "yf_suffix": ".JO"},
    {"code": "EGX", "af_prefix": "eg", "af_url": None, "afx_slug": None, "sa_quote": "egx", "yf_suffix": ".CA"},
    {"code": "CSE", "af_prefix": "ma", "af_url": None, "afx_slug": None, "sa_quote": "cbse"},
]


SESSION = requests.Session(impersonate="chrome")

def parse_num(text):
    if text is None or (isinstance(text, float) and pd.isna(text)):
        return None
    s = str(text).replace(",", "").strip()
    if s.lower() in {"", "n/a", "-", "—", "none", "nan"}:
        return None
    m = re.search(r"[-+]?\d*\.?\d+", s)
    return float(m.group()) if m else None


def get_exchange_tickers(ex):
    tickers = {}
    if ex.get("af_url"):
        try:
            resp = SESSION.get(ex["af_url"], headers={"Referer": "https://africanfinancials.com"}, timeout=15)
            resp.raise_for_status()
            tables = pd.read_html(StringIO(resp.text), flavor="bs4")
            df = max(tables, key=len).copy()
            comp_col = next((c for c in df.columns if "company" in str(c).lower()), df.columns)
            price_col = next((c for c in df.columns if "price" in str(c).lower()), "Price")

            soup = BeautifulSoup(resp.text, "lxml")
            name_to_t = {}
            prefix = ex["af_prefix"]
            for a in soup.select("table a[href]"):
                label = a.get_text(strip=True)
                href = a.get("href", "").strip("/").lower()
                seg = href.split("/")[-1] if href else ""
                if label and seg:
                    if seg.startswith(f"{prefix}-"):
                        name_to_t[label] = seg[len(prefix) + 1:].upper()
                    elif seg.endswith(f"-{prefix}"):
                        name_to_t[label] = seg[: -(len(prefix) + 1)].upper()
            for _, row in df.iterrows():
                name = str(row[comp_col]).strip()
                first_word = name.split()[0].upper() if name.split() else ""
                t = name_to_t.get(name) or first_word
                p = parse_num(row.get(price_col))
                if t and p and p > 0:
                    tickers[t] = p
        except Exception as e:
            print(f"  [!] Could not fetch AF ticker list for {ex['code']}: {e}")

    if ex["code"] in SA_LIST_SLUGS:
        try:
            sa_url = f"https://stockanalysis.com/list/{SA_LIST_SLUGS[ex['code']]}/"
            resp = SESSION.get(sa_url, headers={"Referer": "https://stockanalysis.com"}, timeout=15)
            resp.raise_for_status()
            tables = pd.read_html(StringIO(resp.text), flavor="bs4")
            sa_df = max(tables, key=len).copy()
            sym_col = next((c for c in sa_df.columns if "symbol" in str(c).lower() or "ticker" in str(c).lower()), None)
            p_col = next((c for c in sa_df.columns if "price" in str(c).lower()), None)
            if sym_col and p_col:
                for _, row in sa_df.iterrows():
                    t = str(row[sym_col]).strip().upper()
                    p = parse_num(row.get(p_col))
                    if t and p and p > 0 and t not in tickers:
                        tickers[t] = p
            print(f"Total {len(tickers)} active tickers on {ex['code']} (AF + StockAnalysis)")
        except Exception as e:
            print(f"  [!] Could not fetch SA ticker list for {ex['code']}: {e}")
    return tickers

def fetch_stock_fundamentals(ex_code, ticker, price, af_prefix, sa_quote, afx_slug, yf_suffix):
    eps, bvps, div_ps = None, None, None
    pe_ratio, pb_ratio = None, None

    def _match_kv(k_raw, v_raw):
        nonlocal eps, bvps, div_ps, pe_ratio, pb_ratio
        k = re.sub(r"\s+", " ", str(k_raw)).rstrip(":").strip().lower()
        v = parse_num(v_raw)
        if v is None:
            return
        if k in {"eps (ttm)", "eps", "diluted eps", "basic eps", "earnings per share"} and eps is None:
            eps = v
        elif k in {"pe ratio", "trailing pe", "p/e ratio", "p/e"} and pe_ratio is None:
            pe_ratio = v
        elif k in {"pb ratio", "price / book", "p/b ratio", "price to book", "p/b"} and pb_ratio is None:
            pb_ratio = v
        elif k in {"book value per share", "bvps", "book value / share", "book value/share"} and bvps is None:
            bvps = v
        elif k in {"dividend", "annual dividend", "dividend per share", "dps", "dividend (ttm)"} and div_ps is None:
            div_ps = v

    # 1. StockAnalysis Overview, Statistics & Dividend Pages (parses both <table> and <div>/<dt>/<dd> cards)
    if sa_quote:
        for sub_path in ["", "statistics/", "dividend/"]:
            try:
                url = f"https://stockanalysis.com/quote/{sa_quote}/{ticker}/{sub_path}"
                resp = SESSION.get(url, headers={"Referer": "https://stockanalysis.com"}, timeout=10)
                if resp.status_code == 200:
                    soup = BeautifulSoup(resp.text, "lxml")

                    soup = BeautifulSoup(resp.text, "lxml")

                    # Parse StockAnalysis inline SvelteKit JS object keys (e.g. eps:"53.94", peRatio:"21.69", dividend:"40.00")
                    for js_key, target in [
                        (r'eps\s*:\s*["\']?([-+]?\d[\d,.]*)', "eps"),
                        (r'peRatio\s*:\s*["\']?([-+]?\d[\d,.]*)', "pe"),
                        (r'pbRatio\s*:\s*["\']?([-+]?\d[\d,.]*)', "pb"),
                        (r'bookValue(?:PerShare)?\s*:\s*["\']?([-+]?\d[\d,.]*)', "bvps"),
                        (r'dividend\s*:\s*["\']?([-+]?\d[\d,.]*)', "div"),
                        (r'(?:pbRatio|priceBook|pb)\s*:\s*["\']?([-+]?\d[\d,.]*)', "pb"),
                        (r'(?:bookValue|bookValuePerShare|bvps)\s*:\s*["\']?([-+]?\d[\d,.]*)', "bvps"),
                    ]:
                        m_js = re.search(js_key, resp.text)
                        if m_js:
                            val = parse_num(m_js.group(1))
                            if val is not None:
                                if target == "eps" and eps is None:
                                    eps = val
                                elif target == "pe" and pe_ratio is None:
                                    pe_ratio = val
                                elif target == "pb" and pb_ratio is None:
                                    pb_ratio = val
                                elif target == "bvps" and bvps is None:
                                    bvps = val
                                elif target == "div" and div_ps is None:
                                    div_ps = val

                    # A. Parse all HTML table rows (handles 2-col, 3-col, and 4-col tables)
                    for tr in soup.select("table tr"):
                        cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
                        if len(cells) >= 2:
                            k_c, v_c = cells[:2]
                            _match_kv(k_c, v_c)
                        if len(cells) >= 4:
                            k_c2, v_c2 = cells[2:4]
                            _match_kv(k_c2, v_c2)
                    # B. Parse StockAnalysis <dt>/<dd> summary cards
                    for dt in soup.select("dt"):
                        dd = dt.find_next_sibling("dd")
                        if dd:
                            _match_kv(dt.get_text(" ", strip=True), dd.get_text(" ", strip=True))
                    time.sleep(0.2)
            except Exception:
                pass

    # 2. AFX Kwayisi (for EPS, P/E, DPS)
    if afx_slug and (eps is None or pe_ratio is None or div_ps is None):
        try:
            url = f"https://afx.kwayisi.org/{afx_slug}/{ticker.lower()}.html"
            resp = SESSION.get(url, timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "lxml")
                for tr in soup.select("table tr"):
                    cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
                    if len(cells) >= 2:
                        _match_kv(cells[0], cells[1])
            time.sleep(0.2)
        except Exception:
            pass

    # 3. African Financials Company Profile
    if af_prefix and (eps is None or pe_ratio is None or pb_ratio is None or div_ps is None):
        try:
            af_c_url = f"https://africanfinancials.com/company/{af_prefix}-{ticker.lower()}/"
            resp = SESSION.get(af_c_url, headers={"Referer": "https://africanfinancials.com"}, timeout=10)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, "lxml")
                for li in soup.select("li"):
                    txt = li.get_text(" ", strip=True)
                    low = txt.lower()
                    if low.startswith("eps") and eps is None:
                        eps = parse_num(txt[3:])
                    elif low.startswith("p/e") and pe_ratio is None:
                        pe_ratio = parse_num(txt[3:])
                    elif low.startswith("p/b") and pb_ratio is None:
                        pb_ratio = parse_num(txt[3:])
                    elif (low.startswith("dividend per share") or low.startswith("dps")) and div_ps is None:
                        div_ps = parse_num(txt.split(":", 1)[-1] if ":" in txt else txt)
            time.sleep(0.2)
        except Exception:
            pass

    # 4. Yahoo Finance Fallback
    if yf_suffix and (eps is None or bvps is None or div_ps is None):
        try:
            info = yf.Ticker(f"{ticker}{yf_suffix}").info or {}
            if eps is None and info.get("trailingEps"):
                eps = float(info["trailingEps"])
            if pe_ratio is None and info.get("trailingPE"):
                pe_ratio = float(info["trailingPE"])
            if bvps is None and info.get("bookValue"):
                bvps = float(info["bookValue"])
            if pb_ratio is None and info.get("priceToBook"):
                pb_ratio = float(info["priceToBook"])
            if div_ps is None and info.get("dividendRate"):
                div_ps = float(info["dividendRate"])
        except Exception:
            pass

    if eps is None and pe_ratio and pe_ratio > 0 and price > 0:
        eps = round(price / pe_ratio, 4)
    if bvps is None and pb_ratio and pb_ratio > 0 and price > 0:
        bvps = round(price / pb_ratio, 4)

    return {
        "Exchange": ex_code,
        "Ticker": ticker,
        "EPS": round(eps, 4) if eps is not None else None,
        "BVPS": round(bvps, 4) if bvps is not None else None,
        "Dividend": round(div_ps, 4) if div_ps is not None else None,
    }

SA_LIST_SLUGS = {
    "NGX": "nigerian-stock-exchange",
    "GSE": "ghana-stock-exchange",
    "DSE": "tanzania-stock-exchange",
    "USE": "uganda-securities-exchange",
    "LUSE": "lusaka-stock-exchange",
    "BSE": "botswana-stock-exchange",
    "SEM": "mauritius-stock-exchange",
    "MSE": "malawi-stock-exchange",
    "ZSE": "zimbabwe-stock-exchange",
    "JSE": "johannesburg-stock-exchange",
    "EGX": "egyptian-stock-exchange",
    "CSE": "casablanca-stock-exchange",
}


def fetch_sa_bulk_list(ex_code, ticker_prices):
    sa_slug = SA_LIST_SLUGS.get(ex_code)
    bulk = {}
    if not sa_slug:
        return bulk
    for suffix in ["", "valuation/", "dividends/"]:
        try:
            url = f"https://stockanalysis.com/list/{sa_slug}/{suffix}"
            resp = SESSION.get(url, timeout=10)
            if resp.status_code != 200:
                continue
            tables = pd.read_html(StringIO(resp.text), flavor="bs4")
            if not tables:
                continue
            sa_df = max(tables, key=len).copy()
            sym_col = next((c for c in sa_df.columns if "symbol" in str(c).lower() or "ticker" in str(c).lower()), None)
            if not sym_col:
                continue
            eps_col = next((c for c in sa_df.columns if "eps" in str(c).lower()), None)
            pe_col = next((c for c in sa_df.columns if "pe" in str(c).lower() or "p/e" in str(c).lower()), None)
            pb_col = next((c for c in sa_df.columns if "pb" in str(c).lower() or "p/b" in str(c).lower()), None)
            div_col = next((c for c in sa_df.columns if "annual dividend" in str(c).lower() or "dividend" in str(c).lower()), None)

            for _, r in sa_df.iterrows():
                t = str(r[sym_col]).strip().upper()
                if t not in ticker_prices:
                    continue
                price = ticker_prices[t]
                rec = bulk.setdefault(t, {"EPS": None, "BVPS": None, "Dividend": None})
                if eps_col and rec["EPS"] is None:
                    ev = parse_num(r.get(eps_col))
                    if ev is not None:
                        rec["EPS"] = round(ev, 4)
                if pe_col and rec["EPS"] is None:
                    pe = parse_num(r.get(pe_col))
                    if pe and pe > 0 and price > 0:
                        rec["EPS"] = round(price / pe, 4)
                if pb_col and rec["BVPS"] is None:
                    pb = parse_num(r.get(pb_col))
                    if pb and pb > 0 and price > 0:
                        rec["BVPS"] = round(price / pb, 4)
                if div_col and rec["Dividend"] is None:
                    dv = parse_num(r.get(div_col))
                    if dv and dv > 0:
                        rec["Dividend"] = round(dv, 4)
        except Exception:
            continue
    return bulk

def main():
    all_rows = []
    for ex in EXCHANGES:
        print(f"\n=== Fetching {ex['code']} tickers ===")
        ticker_prices = get_exchange_tickers(ex)
        print(f"Found {len(ticker_prices)} active tickers on {ex['code']}")
        bulk_map = fetch_sa_bulk_list(ex["code"], ticker_prices)

        for idx, (ticker, price) in enumerate(ticker_prices.items(), start=1):
            base = bulk_map.get(ticker, {"EPS": None, "BVPS": None, "Dividend": None})
            if any(base[k] is None for k in ["EPS", "BVPS", "Dividend"]):
                detail = fetch_stock_fundamentals(
                    ex["code"], ticker, price, ex["af_prefix"], ex["sa_quote"], ex["afx_slug"], ex.get("yf_suffix")
                )
                for k in ["EPS", "BVPS", "Dividend"]:
                    if base[k] is None and detail[k] is not None:
                        base[k] = detail[k]

            if any(base[k] is not None for k in ["EPS", "BVPS", "Dividend"]):
                all_rows.append({"Exchange": ex["code"], "Ticker": ticker, **base})
                print(f"  [{idx}/{len(ticker_prices)}] {ticker}: EPS={base['EPS']}, BVPS={base['BVPS']}, Div={base['Dividend']}")
            elif idx % 15 == 0:
                print(f"  ... scanned {idx}/{len(ticker_prices)} on {ex['code']}")

    new_df = pd.DataFrame(all_rows, columns=["Exchange", "Ticker", "EPS", "BVPS", "Dividend"])
    new_df.to_csv("african_fundamentals.csv", index=False)
    print(f"\nSaved {len(new_df)} total fundamental records to african_fundamentals.csv!")

if __name__ == "__main__":
    main()
