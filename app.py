import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from io import StringIO
import pandas as pd
import plotly.express as px
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import streamlit as st
import streamlit.components.v1 as components
from bs4 import BeautifulSoup
from difflib import get_close_matches
import json
import yfinance as yf
import logging
logging.getLogger("yfinance").setLevel(logging.CRITICAL)


st.set_page_config(page_title="Stock Market Tracker", page_icon="📈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Slightly dark blue main background */
[data-testid="stAppViewContainer"] {
    background-color: #1B3B6F;
}

/* Make the top header toolbar (>> sidebar toggle, Deploy button, and ⋮ menu) crisp white */
[data-testid="stHeader"] {
    background-color: #1B3B6F !important;
}

[data-testid="stHeader"] button,
[data-testid="stHeader"] svg,
[data-testid="stHeader"] span,
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] svg,
[data-testid="stToolbar"] span,
[data-testid="stExpandSidebarButton"] svg {
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}

/* Crisp white headings, captions, and widget labels sitting directly on the blue background */
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stCaptionContainer"] p,
[data-testid="stSelectbox"] label p,
[data-testid="stMultiSelect"] label p,
[data-testid="stNumberInput"] label p,
[data-testid="stNumberInput"] label,
[data-testid="stWidgetLabel"] p,
[data-testid="stCheckbox"] label p,
[data-testid="stCheckbox"] span,
[data-testid="stSpinner"] p {
    color: #FFFFFF !important;
}

[data-testid="stAlert"] p {
    color: #0F172A !important;
}

[data-testid="stRadio"] label p,
[data-testid="stRadio"] div[role="radiogroup"] p {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* Darker navy sidebar with white text */
[data-testid="stSidebar"] {
    background-color: #102547;
}

[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}

[data-testid="stTextInput"] label p {
    color: #FFFFFF !important;
}

/* Equal height across all 5 KPI cards + full unclipped metric values */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-top: 4px solid #059669;
    padding: 14px 14px;
    border-radius: 10px;
    min-height: 128px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
}

div[data-testid="stMetricValue"] {
    font-size: clamp(1.1rem, 1.55vw, 1.55rem) !important;
    line-height: 1.25 !important;
    overflow: visible !important;
    text-overflow: unset !important;
    white-space: nowrap !important;
}

div[data-testid="stMetricValue"] > div {
    overflow: visible !important;
    text-overflow: unset !important;
}

/* Zero outer padding so Plotly's exact container width never overflows or triggers a scrollbar */
[data-testid="stPlotlyChart"] {
    background-color: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 0 !important;
    overflow: hidden !important;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
}

/* Style Streamlit's native hover toolbar so its Fullscreen (⛶) icon is dark & visible on white */
[data-testid="stElementToolbar"] {
    right: 12px !important;
    top: 8px !important;
    background-color: rgba(255, 255, 255, 0.92) !important;
    border-radius: 6px !important;
    z-index: 20 !important;
}

[data-testid="stElementToolbar"] button,
[data-testid="stElementToolbar"] svg {
    color: #0F172A !important;
    fill: #0F172A !important;
}

/* Clean visible Upload JSON bar matching Clear Portfolio & Export Portfolio JSON */
[data-testid="stFileUploader"] section {
    background-color: #FFFFFF !important;
    border: 1px dashed #94A3B8 !important;
    border-radius: 8px !important;
    padding: 6px 12px !important;
    min-height: 40px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
}

[data-testid="stFileUploader"] section span,
[data-testid="stFileUploader"] section small,
[data-testid="stFileUploader"] section div {
    color: #0F172A !important;
    font-size: 0.82rem !important;
}

[data-testid="stFileUploader"] section button {
    background-color: #ECFDF5 !important;
    color: #065F46 !important;
    border: 1px solid #059669 !important;
    border-radius: 6px !important;
    padding: 3px 10px !important;
    font-weight: 600 !important;
}

[data-testid="stExpander"],
[data-testid="stDataFrame"] {
    background-color: #FFFFFF !important;
    border-radius: 10px !important;
    overflow: hidden !important;
    padding: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
}

[data-testid="stExpander"] summary p {
    color: #0F172A !important;
    font-weight: 600 !important;
}

[data-testid="stButton"] button,
[data-testid="stDownloadButton"] button,
button[kind="secondary"] {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border: 1px solid #CBD5E1 !important;
    font-weight: 600 !important;
    transition: all 0.15s ease;
}

[data-testid="stButton"] button:hover,
[data-testid="stDownloadButton"] button:hover,
button[kind="secondary"]:hover,
[data-testid="stButton"] button:focus,
[data-testid="stDownloadButton"] button:focus {
    background-color: #ECFDF5 !important;
    color: #0F172A !important;
    border-color: #059669 !important;
}

/* Remove the inner box around the Upload button inside the file uploader card */
[data-testid="stFileUploader"] section button,
[data-testid="stFileUploader"] section button:hover,
[data-testid="stFileUploader"] section button:focus {
    border: none !important;
    outline: none !important;
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
    padding: 0 !important;
    min-height: unset !important;
    height: auto !important;
    color: #0F172A !important;
    font-weight: 600 !important;
}

/* Hide zero-height streamlit_js_eval localStorage bridge iframes */
iframe[title*="streamlit_js_eval"] {
    display: none !important;
    height: 0 !important;
    width: 0 !important;
}

/* Hide internal (index) toggle from st.dataframe column visibility popover */
[data-testid="stPopoverBody"] label:nth-of-type(2),
[data-testid="stPopoverBody"] > div > div:nth-child(2) {
display: none !important;
}

/* Mobile responsiveness */
@media (max-width: 640px) {
    [data-testid="stAppViewContainer"] h1 {
        font-size: 1.65rem !important;
    }
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3 {
        font-size: 1.2rem !important;
    }
    div[data-testid="stMetric"] {
        min-height: 92px !important;
        padding: 10px 12px !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.25rem !important;
    }
}
</style>

""", unsafe_allow_html=True)
st.markdown("<h1 style='text-align: center; color: #FFFFFF; margin-bottom: 0;'>Stock Market Dashboard</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #E2E8F0; font-size: 1.05rem; margin-top: 4px; margin-bottom: 24px;'>Live Stock Market Feed, YTD % Returns & Valuation Multiples</p>", unsafe_allow_html=True)

EXCHANGES = {
    "🇰🇪 Nairobi Securities Exchange (NSE — Kenya)": {
        "code": "NSE", "currency": "KES", "af_prefix": "ke",
        "af_url": "https://africanfinancials.com/nairobi-securities-exchange-kenya-share-prices/",
        "sa_list": "nairobi-stock-exchange",
        "sa_quote": "nase",
    },
    "🇳🇬 Nigerian Exchange (NGX — Nigeria)": {
        "code": "NGX", "currency": "NGN", "af_prefix": "ng",
        "af_url": "https://africanfinancials.com/nigerian-stock-exchange-share-prices/",
        "sa_list": "nigerian-stock-exchange",
        "sa_quote": "ngx",
    },
    "🇬🇭 Ghana Stock Exchange (GSE — Ghana)": {
        "code": "GSE", "currency": "GHS", "af_prefix": "gh",
        "af_url": "https://africanfinancials.com/ghana-stock-exchange-share-prices/",
        "sa_list": "ghana-stock-exchange",
        "sa_quote": "ghse",
    },
    "🇹🇿 Dar es Salaam Stock Exchange (DSE — Tanzania)": {
        "code": "DSE", "currency": "TZS", "af_prefix": "tz",
        "af_url": "https://africanfinancials.com/dar-es-salaam-stock-exchange-share-prices/",
        "sa_list": "tanzania-stock-exchange",
        "sa_quote": "dar",
    },
    "🇺🇬 Uganda Securities Exchange (USE — Uganda)": {
        "code": "USE", "currency": "UGX", "af_prefix": "ug",
        "af_url": "https://africanfinancials.com/uganda-securities-exchange-share-prices/",
        "sa_list": "uganda-securities-exchange",
        "sa_quote": "ugse",
    },
    "🇿🇲 Lusaka Securities Exchange (LuSE — Zambia)": {
        "code": "LUSE", "currency": "ZMW", "af_prefix": "zm",
        "af_url": "https://africanfinancials.com/lusaka-securities-exchange-share-prices/",
        "sa_list": "lusaka-stock-exchange",
        "sa_quote": "luse",
    },
    "🇧🇼 Botswana Stock Exchange (BSE — Botswana)": {
        "code": "BSE", "currency": "BWP", "af_prefix": "bw",
        "af_url": "https://africanfinancials.com/botswana-stock-exchange-share-prices/",
        "sa_list": "botswana-stock-exchange",
        "sa_quote": "bsm",
    },
    "🇲🇺 Stock Exchange of Mauritius (SEM — Mauritius)": {
        "code": "SEM", "currency": "MUR", "af_prefix": "mu",
        "af_url": "https://africanfinancials.com/stock-exchange-of-mauritius-sem-share-prices/",
        "sa_list": "mauritius-stock-exchange",
        "sa_quote": "muse",
    },
    "🇲🇼 Malawi Stock Exchange (MSE — Malawi)": {
        "code": "MSE", "currency": "MWK", "af_prefix": "mw",
        "af_url": "https://africanfinancials.com/malawi-stock-exchange-share-prices/",
        "sa_list": "malawi-stock-exchange",
        "sa_quote": "mal",
    },
    "🇿🇼 Zimbabwe Stock Exchange (ZSE — Zimbabwe)": {
        "code": "ZSE", "currency": "ZWG", "af_prefix": "zw",
        "af_url": "https://africanfinancials.com/zimbabwe-stock-exchange-share-prices/",
        "sa_list": "zimbabwe-stock-exchange",
        "sa_quote": "zmse",
    },
    "🇿🇼 Victoria Falls Stock Exchange (VFEX — USD)": {
        "code": "VFEX", "currency": "USD", "af_prefix": "vx",
        "af_url": "https://africanfinancials.com/victoria-falls-stock-exchange-share-prices/",
        "sa_list": None,
        "sa_quote": None,
    },
    "🇿🇦 Johannesburg Stock Exchange (JSE — South Africa)": {
        "code": "JSE", "currency": "ZAR", "af_prefix": "za",
        "af_url": None,
        "sa_list": "johannesburg-stock-exchange",
        "sa_quote": "jse",
    },
    "🇪🇬 Egyptian Exchange (EGX — Egypt)": {
        "code": "EGX", "currency": "EGP", "af_prefix": "eg",
        "af_url": None,
        "sa_list": "egyptian-stock-exchange",
        "sa_quote": "egx",
    },
    "🇲🇦 Casablanca Stock Exchange (CSE — Morocco)": {
        "code": "CSE", "currency": "MAD", "af_prefix": "ma",
        "af_url": None,
        "sa_list": "casablanca-stock-exchange",
        "sa_quote": "cbse",
    },
    "🌍 Global Markets (US, UK, JSE, Europe, Asia)": {
        "code": "GLOBAL", "currency": "USD", "af_prefix": None,
        "af_url": None,
        "sa_list": None,
    },
}

try:
    from curl_cffi import requests as cf_requests
except ImportError:
    cf_requests = None

@st.cache_resource
def get_http_session():
    if cf_requests is not None:
        return cf_requests.Session(impersonate="chrome")
    session = requests.Session()
    retries = Retry(total=2, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    })
    return session


@st.cache_data(ttl=3600, show_spinner=False)
def load_global_universe() -> pd.DataFrame:
    session = get_http_session()
    base_api = "/".join(["https:/", "stockanalysis.com", "_api", "endpoints", "screener", "table"])
    markets = [
        ("NASDAQ", "Nasdaq", "United States", "USD", 150),
        ("NYSE", "NYSE", "United States", "USD", 150),
        ("LON", "LSE", "United Kingdom", "GBP", 60),
        ("JSE", "JSE", "South Africa", "ZAR", 50),
        ("EGX", "EGX", "Egypt", "EGP", 40),
        ("ETR", "XETRA", "Germany", "EUR", 40),
        ("EPA", "Euronext Paris", "France", "EUR", 35),
        ("TYO", "TSE", "Japan", "JPY", 40),
        ("TSX", "TSX", "Canada", "CAD", 35),
    ]
    rows = []
    for ex_id, ex_lbl, country_lbl, curr_code, limit_n in markets:
        try:
            url = (
                f"{base_api}?type=a&m=marketCap&s=desc"
                f"&c=s,n,sector,marketCap,price,change,trYTD,volume,peRatio,pbRatio,dps,dividendYield"
                f"&sc=marketCap&f=exchangeCode-is-{ex_id},subtype-is-stock&i=symbols"
            )
            resp = session.get(url, headers={"Referer": "https://stockanalysis.com"}, timeout=12)
            if resp.status_code != 200:
                continue
            items = resp.json().get("data", {}).get("data", [])[:limit_n]
            for it in items:
                raw_s = str(it.get("s", "")).strip()
                sym = raw_s.split("/")[-1].upper() if "/" in raw_s else raw_s.upper()
                if not sym:
                    continue
                p_v = pd.to_numeric(it.get("price"), errors="coerce")
                if ex_id == "JSE" and pd.notnull(p_v):
                    p_v = float(p_v) / 100.0
                row_curr = "USD" if (ex_id == "EGX" and sym in {"FAITA", "EGBE", "SAUD"}) else curr_code
                c_v = pd.to_numeric(it.get("change"), errors="coerce")
                mc_v = pd.to_numeric(it.get("marketCap"), errors="coerce")
                full_g_name = str(it.get("n") or sym).strip()
                raw_g_sec = str(it.get("sector") or "").strip()
                rows.append({
                    "Ticker": sym,
                    "Full Name": full_g_name,
                    "Exchange": ex_lbl,
                    "Country": country_lbl,
                    "Sector": raw_g_sec if raw_g_sec and raw_g_sec != "None" else _infer_sector(full_g_name),
                    "Currency": row_curr,
                    "Market_Cap_num": float(mc_v) if pd.notnull(mc_v) and float(mc_v) > 0 else None,
                    "Price_num": round(float(p_v), 2) if pd.notnull(p_v) else None,
                    "Change": f"{float(c_v):+.2f}%" if pd.notnull(c_v) else "0.00%",
                    "YTD (%)": pd.to_numeric(it.get("trYTD"), errors="coerce"),
                    "Volume_num": pd.to_numeric(it.get("volume"), errors="coerce"),
                    "P/E": pd.to_numeric(it.get("peRatio"), errors="coerce"),
                    "P/B": pd.to_numeric(it.get("pbRatio"), errors="coerce"),
                    "Dividend": pd.to_numeric(it.get("dps"), errors="coerce"),
                    "Div Yield (%)": pd.to_numeric(it.get("dividendYield"), errors="coerce"),
                })
        except Exception:
            continue
    out = pd.DataFrame(rows)
    return out.drop_duplicates(subset=["Ticker", "Exchange"]) if not out.empty else out


ex_row_col, _ = st.columns([1.8, 2.2])
with ex_row_col:
    if "_pending_exchange" in st.session_state: st.session_state["exchange_switcher"] = st.session_state.pop("_pending_exchange")
    selected_ex_label = st.selectbox(
        "Select Stock Exchange:",
        options=list(EXCHANGES.keys()),
        key="exchange_switcher"
    )
active_ex = EXCHANGES[selected_ex_label]
ex_code = active_ex["code"]
curr = active_ex["currency"]

global_selected_labels = []
if ex_code == "GLOBAL":
    g_uni = load_global_universe()
    g_countries = sorted(g_uni["Country"].dropna().unique().tolist()) if not g_uni.empty else []

    g_col_c, g_col_w, g_col_all = st.columns([1.3, 2.2, 0.7])
    with g_col_c:
        picked_g_countries = st.multiselect(
            "Filter by Country:",
            options=g_countries,
            default=[],
            key="global_top_country_filter",
            placeholder="All Countries..."
        )

    g_uni_filtered = g_uni[g_uni["Country"].isin(picked_g_countries)] if picked_g_countries else g_uni
    all_g_labels = (
        [f"{r['Ticker']} — {r['Full Name']} ({r['Exchange']} | {r['Country']})" for _, r in g_uni_filtered.iterrows()]
        if not g_uni_filtered.empty else ["AAPL — Apple Inc. (Nasdaq | United States)"]
    )

    with g_col_all:
        st.markdown("<div style='height: 29px;'></div>", unsafe_allow_html=True)
        select_all_global = st.checkbox(f"Select All ({len(all_g_labels)})", value=True, key="global_select_all")

    filter_sig = (tuple(picked_g_countries), bool(select_all_global))
    if st.session_state.get("_last_g_filter_sig") != filter_sig:
        st.session_state["_last_g_filter_sig"] = filter_sig
        if select_all_global:
            st.session_state["global_multi_sel"] = all_g_labels
        else:
            prev_s = st.session_state.get("global_multi_sel", [])
            st.session_state["global_multi_sel"] = [x for x in prev_s if x in all_g_labels]

    with g_col_w:
        global_selected_labels = st.multiselect(
            f"Global Watchlist ({len(all_g_labels)} stocks):",
            options=all_g_labels,
            key="global_multi_sel",
            placeholder="Click to pick or search global stocks..."
        )

@st.cache_data(ttl=3600, show_spinner=False)
def load_stock_details(ticker: str, afx_slug: str = "nse"):
    if not afx_slug:
        return {}, pd.DataFrame(columns=["Date", "Price"])
    url = f"https://afx.kwayisi.org/{afx_slug}/{ticker.lower()}.html"
    try:
        session = get_http_session()
        resp = session.get(url, timeout=12)
        resp.raise_for_status()
    except Exception:
        return {}, pd.DataFrame(columns=["Date", "Price"])

    soup = BeautifulSoup(resp.text, "lxml")
    metrics = {}
    timelines = {}

    for table in soup.select("table"):
        # Skip the sidebar/footer table that links to other NSE stocks
        if table.select("a[href*='/nse/']"):
            continue

        rows = table.select("tr")
        if not rows:
            continue

        # Case 1: Horizontal timeline table (Header row: 1W | 1M | 3M | 6M | YTD | 1Y)
        VALID_TIMEFRAMES = {"1W", "1M", "3M", "6M", "6MO", "YTD", "1Y", "1YR", "2Y", "3Y", "5Y"}

        # Case 1: Horizontal timeline table (Header row: 1W | 1M | 3M | 6M | YTD | 1Y)
        headers = [c.get_text(" ", strip=True) for c in rows[0].find_all(["th", "td"])]
        if any(h.upper() in VALID_TIMEFRAMES for h in headers) and len(rows) >= 2:
            vals = [c.get_text(" ", strip=True) for c in rows[1].find_all(["th", "td"])]
            for h, v in zip(headers, vals):
                if h and v:
                    metrics[h] = v
                    if h.strip().upper() in VALID_TIMEFRAMES:
                        num_match = re.search(r"[-+]?\d*\.?\d+", v.replace(",", ""))
                        if num_match:
                            timelines[h] = float(num_match.group())

        # Case 2: Standard 2-column Key | Value tables (P/E, EPS, Market Cap, etc.)
        for row in rows:
            cells = [c.get_text(" ", strip=True) for c in row.find_all(["th", "td"])]
            if len(cells) == 2:
                key, val = cells[0], cells[1]
                # Skip sidebar rows listing other NSE stocks (e.g., "BRIT | Britam Holdings Ltd")
                if key.isupper() and 2 <= len(key) <= 6 and key not in VALID_TIMEFRAMES and key not in {"EPS", "P/E", "NAV", "ROE", "ROA"}:
                    continue
                metrics[key] = val
                if key.strip().upper() in VALID_TIMEFRAMES:
                    num_match = re.search(r"[-+]?\d*\.?\d+", val.replace(",", ""))
                    if num_match:
                        timelines[key] = float(num_match.group())

    order = ["YTD", "6MO", "1YR"]
    sorted_timelines = {k: timelines[k] for k in order if k in timelines}
    sorted_timelines.update({k: v for k, v in timelines.items() if k not in sorted_timelines})
    
    # Extract historical [timestamp_ms, price] pairs from AFX chart script
    history_df = pd.DataFrame(columns=["Date", "Price"])
    for script in soup.find_all("script"):
        txt = script.string or ""
        str_pairs = re.findall(r"\[\s*['\"](\d{4}-\d{2}-\d{2})['\"]\s*,\s*(\d+(?:\.\d+)?)\s*\]", txt)
        if len(str_pairs) >= 5:
            history_df = pd.DataFrame(str_pairs, columns=["Date", "Price"])
            history_df["Date"] = pd.to_datetime(history_df["Date"])
            history_df["Price"] = history_df["Price"].astype(float)
            history_df = history_df.sort_values("Date").drop_duplicates("Date")
            break

        # Fallback: Match [Date.UTC(2025, 10, 24), 34.70] (JS months are 0-indexed)
        utc_pairs = re.findall(r"Date\.UTC\(\s*(\d{4})\s*,\s*(\d{1,2})\s*,\s*(\d{1,2})\s*\)\s*,\s*(\d+(?:\.\d+)?)", txt)
        if len(utc_pairs) >= 5:
            rows_utc = [
                {"Date": pd.Timestamp(int(y), int(m) + 1, int(d)), "Price": float(p)}
                for y, m, d, p in utc_pairs
            ]
            history_df = pd.DataFrame(rows_utc).sort_values("Date").drop_duplicates("Date")
            break

    return metrics, history_df

def fetch_ticker_summary(ticker: str):
    metrics, timelines = load_stock_details(ticker)
    ytd_val = next(
        (v for k, v in timelines.items() if k.strip().upper() == "YTD" or "ytd" in k.lower() or "year to date" in k.lower()),
        None
    )
    pe_str = next((v for k, v in metrics.items() if "p/e" in k.lower() or "pe ratio" in k.lower()), None)
    pe_val = None
    if pe_str:
        m = re.search(r"[-+]?\d*\.?\d+", pe_str.replace(",", ""))
        if m:
            pe_val = float(m.group())
    return ticker, ytd_val, pe_val

@st.cache_data(ttl=3600, show_spinner=False)
def enrich_african_fundamentals(tickers: tuple, afx_slug: str) -> pd.DataFrame:
    if not afx_slug or not tickers:
        return pd.DataFrame(columns=["Ticker", "AFX_PE", "AFX_PB", "AFX_Div"])

    def _one(t):
        metrics, _ = load_stock_details(t, afx_slug)
        pe_val, pb_val, div_val = None, None, None
        for k, v in metrics.items():
            kl = k.rstrip(":").strip().lower()
            m = re.search(r"[-+]?\d*\.?\d+", str(v).replace(",", ""))
            if not m:
                continue
            num = float(m.group())
            if kl in {"p/e", "pe", "pe ratio", "p/e ratio"} or ("price" in kl and "earning" in kl):
                pe_val = num
            elif kl in {"p/b", "pb", "pb ratio", "p/b ratio", "price/book"} or ("price" in kl and ("book" in kl or "nav" in kl)):
                pb_val = num
            elif kl in {"dividend", "dps", "div", "dividend per share", "annual dividend"}:
                div_val = num
        return {"Ticker": t, "AFX_PE": pe_val, "AFX_PB": pb_val, "AFX_Div": div_val}
    with ThreadPoolExecutor(max_workers=10) as pool:
        rows = list(pool.map(_one, tickers))
    return pd.DataFrame(rows)

@st.cache_data(ttl=3600, show_spinner=False)
def enrich_missing_mcaps(tickers_prices: tuple, afx_slug: str, af_prefix: str = "") -> dict:
    if (not afx_slug and not af_prefix) or not tickers_prices:
        return {}
    session = get_http_session()

    def _parse_num_unit(raw_txt: str):
        # Strip parenthesized currency codes anywhere (e.g. "(USD) 4B" or "(NGN) 4.9B" -> "4B")
        s = re.sub(r"\([A-Za-z]{2,4}\)", " ", str(raw_txt)).strip()
        m = re.search(r"([\d,.]+)\s*([TBMK]?)", s.upper())
        if not m:
            return None
        try:
            num = float(m.group(1).replace(",", ""))
            mult = {"T": 1e12, "B": 1e9, "M": 1e6, "K": 1e3}.get(m.group(2), 1.0)
            return num * mult if num > 0 else None
        except ValueError:
            return None

    def _one_mcap(item):
        t, prc, exact_url = item
        mcap_v, shares_v = None, None
        # 1. Try AFX Kwayisi quote page
        if afx_slug:
            metrics, _ = load_stock_details(t, afx_slug)
            for k, v in metrics.items():
                kl = k.rstrip(":").strip().lower()
                if "market cap" in kl or "capitalization" in kl:
                    mcap_v = _parse_num_unit(v)
                elif "share" in kl or "issued" in kl:
                    shares_v = _parse_num_unit(v)
        # 2. Fallback to African Financials company profile page (e.g. /company/vx-omu/ -> "Market Cap (USD) 4B")
        if mcap_v is None:
            cand_urls = [exact_url] if exact_url else []
            if af_prefix:
                cand_urls += [
                    f"https://africanfinancials.com/company/{af_prefix}-{t.lower()}/",
                    f"https://africanfinancials.com/company/{t.lower()}-{af_prefix}/",
                ]
            for af_u in cand_urls:
                try:
                    r_af = session.get(af_u, timeout=8)
                    if r_af.status_code != 200:
                        continue
                    soup_af = BeautifulSoup(r_af.text, "lxml")
                    for el in soup_af.select("li, tr, p, div"):
                        txt = el.get_text(" ", strip=True)
                        if len(txt) > 140:
                            continue
                        low_t = txt.lower()
                        if "market cap" in low_t and mcap_v is None:
                            after = re.split(r"market\s*cap(?:italization)?\s*:?", txt, flags=re.I)[-1].strip()
                            mcap_v = _parse_num_unit(after)
                        elif ("issued shares" in low_t or "shares in issue" in low_t) and shares_v is None:
                            after = re.split(r"shares(?:\s+in\s+issue)?\s*:?", txt, flags=re.I)[-1].strip()
                            shares_v = _parse_num_unit(after)
                    if mcap_v is not None or shares_v is not None:
                        break
                except Exception:
                    continue
        if mcap_v is None and shares_v and prc and prc > 0:
            mcap_v = shares_v * float(prc)
        return t, mcap_v

    with ThreadPoolExecutor(max_workers=12) as pool:
        return {k: v for k, v in pool.map(_one_mcap, tickers_prices) if v and v > 0}

def auto_match_ticker(company_name: str, fund_df: pd.DataFrame) -> str:
    clean = str(company_name).strip().upper()
    # 1. Exact ticker match (e.g., "ABSA", "KCB", "NSE")
    if clean in fund_df["Ticker"].values:
        return clean
    # 2. Fuzzy match against Full Name in fundamentals.csv (e.g., "Equity Bank" -> "Equity Group Holdings Plc")
    full_names = fund_df["Full Name"].astype(str).tolist()
    matches = get_close_matches(str(company_name).strip(), full_names, n=1, cutoff=0.45)
    if matches:
        return fund_df.loc[fund_df["Full Name"] == matches[0], "Ticker"].values[0]
    return clean

SA_SLUG_TO_EX_ID = {
    "nairobi-stock-exchange": "NASE",
    "nigerian-stock-exchange": "NGX",
    "ghana-stock-exchange": "GHSE",
    "tanzania-stock-exchange": "DAR",
    "uganda-securities-exchange": "UGSE",
    "lusaka-stock-exchange": "LUSE",
    "botswana-stock-exchange": "BSM",
    "mauritius-stock-exchange": "MUSE",
    "malawi-stock-exchange": "MAL",
    "zimbabwe-stock-exchange": "ZMWE",
    "johannesburg-stock-exchange": "JSE",
    "egyptian-stock-exchange": "EGX",
    "casablanca-stock-exchange": "CBSE",
}

@st.cache_data(ttl=3600, show_spinner=False)
def load_live_valuations(sa_slug: str = "nairobi-stock-exchange"):
    if not sa_slug:
        return pd.DataFrame(columns=["Ticker"])
    session = get_http_session()
    merged_out = pd.DataFrame()

    ex_id_api = SA_SLUG_TO_EX_ID.get(sa_slug)
    if ex_id_api:
        try:
            base_api = "/".join(["https:/", "stockanalysis.com", "_api", "endpoints", "screener", "table"])
            api_u = (
                f"{base_api}?type=a&m=marketCap&s=desc"
                f"&c=s,n,marketCap,price,change,trYTD,volume,peRatio,pbRatio,dps,dividendYield"
                f"&sc=marketCap&f=exchangeCode-is-{ex_id_api},subtype-is-stock&i=symbols"
            )
            r_api = session.get(api_u, headers={"Referer": "https://stockanalysis.com"}, timeout=12)
            if r_api.status_code == 200:
                items = r_api.json().get("data", {}).get("data", [])
                if items:
                    api_rows = []
                    for it in items:
                        raw_s = str(it.get("s", "")).strip()
                        sym = (raw_s.split("/")[-1] if "/" in raw_s else raw_s).split(".")[0].strip().upper()
                        if sym == "CARB":
                            sym = "CRBC"
                        if not sym:
                            continue
                        p_num = pd.to_numeric(it.get("price"), errors="coerce")
                        c_num = pd.to_numeric(it.get("change"), errors="coerce")
                        api_rows.append({
                            "Ticker": sym,
                            "SA_Name": str(it.get("n") or "").strip() or None,
                            "Live_Price": float(p_num) if pd.notnull(p_num) else None,
                            "Live_Chg": f"{float(c_num):+.2f}%" if pd.notnull(c_num) else "0.00%",
                            "Live_MCap": pd.to_numeric(it.get("marketCap"), errors="coerce"),
                            "Live_PE": pd.to_numeric(it.get("peRatio"), errors="coerce"),
                            "Live_PB": pd.to_numeric(it.get("pbRatio"), errors="coerce"),
                            "SA_YTD": pd.to_numeric(it.get("trYTD"), errors="coerce"),
                            "SA_Vol": pd.to_numeric(it.get("volume"), errors="coerce"),
                            "Live_Div": pd.to_numeric(it.get("dps"), errors="coerce"),
                            "Live_Yld": pd.to_numeric(it.get("dividendYield"), errors="coerce"),
                        })
                    if api_rows:
                        merged_out = pd.DataFrame(api_rows).drop_duplicates("Ticker")
        except Exception:
            pass

    for suffix in ["", "valuation/", "dividends/", "performance/", "price/"]:
        url = f"https://stockanalysis.com/list/{sa_slug}/{suffix}"
        try:
            resp = session.get(url, headers={"Referer": "https://stockanalysis.com"}, timeout=12)
            if resp.status_code != 200:
                continue
            tables = pd.read_html(StringIO(resp.text), flavor="bs4")
            if not tables:
                continue
            sa_df = max(tables, key=len).copy()
            sym_col = next((c for c in sa_df.columns if "symbol" in str(c).lower() or "ticker" in str(c).lower()), None)
            if not sym_col:
                continue

            sub = pd.DataFrame()
            sub["Ticker"] = sa_df[sym_col].astype(str).str.split(".").str[0].str.strip().str.upper().replace({"CARB": "CRBC"})
            name_col = next((c for c in sa_df.columns if "company" in str(c).lower() or "name" in str(c).lower()), None)
            mcap_col = next((c for c in sa_df.columns if "market cap" in str(c).lower()), None)
            pe_col = next((c for c in sa_df.columns if "pe" in str(c).lower() or "p/e" in str(c).lower()), None)
            pb_col = next((c for c in sa_df.columns if "pb" in str(c).lower() or "p/b" in str(c).lower()), None)
            ytd_col = next((c for c in sa_df.columns if "ytd" in str(c).lower()), None)
            vol_col = next((c for c in sa_df.columns if "volume" in str(c).lower()), None)
            div_col = next((c for c in sa_df.columns if "annual dividend" in str(c).lower() or "dividend" in str(c).lower()), None)
            yld_col = next((c for c in sa_df.columns if "yield" in str(c).lower()), None)

            for sa_key, sa_col_name in [("1w", "SA_1W"), ("1m", "SA_1M"), ("3m", "SA_3M"), ("6m", "SA_6M"), ("1y", "SA_1Y")]:
                p_match = next((c for c in sa_df.columns if str(c).strip().lower() in {sa_key, f"{sa_key} change", f"perf. {sa_key}"}), None)
                if p_match:
                    sub[sa_col_name] = pd.to_numeric(
                        sa_df[p_match].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(),
                        errors="coerce"
                    )

            def _parse_sa_mcap(val):
                s = re.sub(r"[^0-9.TBMK]", "", str(val).upper())
                m = re.match(r"^([\d.]+)([TBMK]?)$", s)
                if not m:
                    return None
                num = float(m.group(1))
                mult = {"T": 1e12, "B": 1e9, "M": 1e6, "K": 1e3}.get(m.group(2), 1.0)
                return num * mult

            if name_col:
                sub["SA_Name"] = sa_df[name_col].astype(str).str.strip()
            if mcap_col:
                sub["Live_MCap"] = sa_df[mcap_col].apply(_parse_sa_mcap)
            if pe_col:
                sub["Live_PE"] = pd.to_numeric(sa_df[pe_col], errors="coerce")
            if pb_col:
                sub["Live_PB"] = pd.to_numeric(sa_df[pb_col], errors="coerce")
            if ytd_col:
                sub["SA_YTD"] = pd.to_numeric(sa_df[ytd_col].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(), errors="coerce")
            if vol_col:
                sub["SA_Vol"] = pd.to_numeric(sa_df[vol_col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")
            if div_col:
                sub["Live_Div"] = pd.to_numeric(sa_df[div_col].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce")
            if yld_col:
                sub["Live_Yld"] = pd.to_numeric(sa_df[yld_col].astype(str).str.replace("%", "", regex=False).str.strip(), errors="coerce")

            if merged_out.empty:
                merged_out = sub
            else:
                new_cols = ["Ticker"] + [c for c in sub.columns if c not in merged_out.columns]
                if len(new_cols) > 1:
                    merged_out = pd.merge(merged_out, sub[new_cols].drop_duplicates("Ticker"), on="Ticker", how="left")
        except Exception:
            continue

    return merged_out if not merged_out.empty else pd.DataFrame(columns=["Ticker"])

@st.cache_data(ttl=86400, show_spinner=False)
def get_rwf_to_kes_rate() -> float:
    try:
        resp = requests.get("https://open.er-api.com/v6/latest/RWF", timeout=8)
        resp.raise_for_status()
        rate = resp.json().get("rates", {}).get("KES")
        if rate and float(rate) > 0:
            return float(rate)
    except Exception:
        pass
    return 0.092

@st.cache_data(ttl=1800, show_spinner=False)
def load_market_table():
    session = get_http_session()
    url = "https://africanfinancials.com/nairobi-securities-exchange-kenya-share-prices/"
    resp = session.get(url, timeout=25)
    resp.raise_for_status()

    tables = pd.read_html(StringIO(resp.text), flavor="bs4")
    df = max(tables, key=len).copy()

    # Extract exact NSE ticker from each company's hyperlink on African Financials (e.g., /eqty-ke/ -> EQTY)
    soup = BeautifulSoup(resp.text, "lxml")
    name_to_ticker = {}
    for a in soup.select("table a[href]"):
        label = a.get_text(strip=True)
        href = a.get("href", "").lower()
        m = re.search(r"/(?:ke-([a-z0-9-]+)|([a-z0-9-]+)-ke)/?$", href)
        if label and m:
            ticker_code = (m.group(1) or m.group(2)).upper()
            name_to_ticker[label] = "CRBC" if ticker_code == "CARB" else ticker_code

    comp_col = next((c for c in df.columns if "company" in str(c).lower()), df.columns[0])
    df["Company_Clean"] = df[comp_col].astype(str).str.strip()
    df["Ticker"] = df["Company_Clean"].map(name_to_ticker).fillna(df["Company_Clean"].str.upper())

    price_col = next((c for c in df.columns if "price" in str(c).lower()), "Price")
    df["Price_num"] = pd.to_numeric(
        df[price_col].astype(str).str.replace(",", "", regex=False).str.replace("KES", "", regex=False).str.strip(),
        errors="coerce"
    )

    change_col = next((c for c in df.columns if "change" in str(c).lower()), None)
    chg_num = pd.to_numeric(df[change_col].astype(str).str.replace("%", "", regex=False).str.strip(), errors="coerce") if change_col else None
    df["Change"] = chg_num.apply(lambda x: f"{x:+.2f}%" if pd.notnull(x) else "") if chg_num is not None else ""

    ytd_col = next((c for c in df.columns if "ytd" in str(c).lower()), None)
    df["YTD (%)"] = pd.to_numeric(
        df[ytd_col].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(),
        errors="coerce"
    ) if ytd_col else None

    vol_col = next((c for c in df.columns if "volume" in str(c).lower()), None)
    if vol_col:
        df["Volume_num"] = pd.to_numeric(df[vol_col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce")

    sector_col = next((c for c in df.columns if "sector" in str(c).lower()), None)
    df["Sector"] = df[sector_col].astype(str).str.strip().replace({"nan": "Other", "": "Other"}) if sector_col else "Other"

    # Merge live P/E, P/B, and full names from StockAnalysis
    val_df = load_live_valuations()
    if not val_df.empty:
        df = pd.merge(df, val_df, on="Ticker", how="left")

    # Merge fundamentals.csv as backup for names, EPS, and BVPS
    if os.path.exists("fundamentals.csv"):
        fund_df = pd.read_csv("fundamentals.csv")
        fund_df["Ticker"] = fund_df["Ticker"].astype(str).str.strip().str.upper()
        df = pd.merge(df, fund_df, on="Ticker", how="left")
    else:
        df["Full Name"] = None
        df["EPS"] = None
        df["BVPS"] = None

    sa_names = df["SA_Name"] if "SA_Name" in df.columns else pd.Series(index=df.index, dtype=object)
    df["Full Name"] = sa_names.fillna(df["Full Name"]).fillna(df["Company_Clean"])

    calc_pe = df.apply(lambda r: round(r["Price_num"] / r["EPS"], 2) if pd.notnull(r.get("EPS")) and r["EPS"] > 0 and pd.notnull(r["Price_num"]) else None, axis=1)
    calc_pb = df.apply(lambda r: round(r["Price_num"] / r["BVPS"], 2) if pd.notnull(r.get("BVPS")) and r["BVPS"] > 0 and pd.notnull(r["Price_num"]) else None, axis=1)

    df["P/E"] = df["Live_PE"].fillna(calc_pe) if "Live_PE" in df.columns else calc_pe
    df["P/B"] = df["Live_PB"].fillna(calc_pb) if "Live_PB" in df.columns else calc_pb
    df["Market_Cap_num"] = df["Live_MCap"] if "Live_MCap" in df.columns else None


    # Fast local merge from nse_dividends_backup.csv (zero extra network requests)
    df["Dividend"] = None
    df["Div Yield (%)"] = None
    if os.path.exists("nse_dividends_backup.csv"):
        div_bak = pd.read_csv("nse_dividends_backup.csv")
        if "Ticker" in div_bak.columns:
            div_bak["Ticker"] = div_bak["Ticker"].astype(str).str.strip().str.upper()
            div_col = next((c for c in div_bak.columns if c.lower() in {"dividend", "dps"}), None)
            yld_col = next((c for c in div_bak.columns if "yield" in c.lower()), None)

            div_bak["_div_num"] = pd.to_numeric(div_bak[div_col].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce") if div_col else None
            div_bak["_yld_num"] = pd.to_numeric(div_bak[yld_col].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce") if yld_col else None

                        # Convert cross-listed BKG dividend from RWF to KES before calculating yield
            rwf_to_kes = get_rwf_to_kes_rate()
            bkg_mask = div_bak["Ticker"] == "BKG"
            if bkg_mask.any():
                div_bak.loc[bkg_mask, "_div_num"] = (div_bak.loc[bkg_mask, "_div_num"] * rwf_to_kes).round(2)

            df = pd.merge(
                df.drop(columns=["Dividend", "Div Yield (%)"]),
                div_bak[["Ticker", "_div_num", "_yld_num"]].drop_duplicates("Ticker"),
                on="Ticker",
                how="left"
            ).rename(columns={"_div_num": "Dividend", "_yld_num": "Div Yield (%)"})

            # Recalculate Div Yield (%) in KES for all tickers (including converted BKG)
            df["Div Yield (%)"] = df.apply(
                lambda r: round((r["Dividend"] / r["Price_num"]) * 100, 2)
                if pd.notnull(r["Dividend"]) and r["Dividend"] > 0 and pd.notnull(r["Price_num"]) and r["Price_num"] > 0
                else r["Div Yield (%)"],
                axis=1
            )


    df.to_csv("nse_snapshot_backup.csv", index=False)
    return df

@st.cache_data(ttl=1800, show_spinner=False)
def load_global_market(selected_labels_tuple: tuple) -> pd.DataFrame:
    uni = load_global_universe()
    if uni.empty:
        return pd.DataFrame()
    if not selected_labels_tuple:
        return uni.head(25).copy()
    chosen_pairs = {
        (
            lbl.split(" — ")[0].strip().upper(),
            lbl.rsplit("(", 1)[-1].split("|")[0].strip(),
        )
        for lbl in selected_labels_tuple
    }
    mask = uni.apply(lambda r: (r["Ticker"], r["Exchange"]) in chosen_pairs, axis=1)
    return uni[mask].copy()

AFX_EXCHANGE_SLUGS = {
    "NGX": "ngx",
    "GSE": "gse",
    "USE": "use",
    "LUSE": "luse",
    "BSE": "bse",
    "MSE": "mse",
    "ZSE": "zse",
}
def _apply_african_fundamentals_csv(df: pd.DataFrame, ex_code: str) -> pd.DataFrame:
    if df is None or df.empty or not os.path.exists("african_fundamentals.csv"):
        return df
    try:
        af_fund = pd.read_csv("african_fundamentals.csv")
        af_fund["Exchange"] = af_fund["Exchange"].astype(str).str.strip().str.upper()
        af_fund["Ticker"] = af_fund["Ticker"].astype(str).str.strip().str.upper()
        sub_fund = af_fund[af_fund["Exchange"] == ex_code.upper()].drop_duplicates("Ticker").copy()
        if not sub_fund.empty:
            # 1. Exact Ticker merge
            df = pd.merge(
                df,
                sub_fund[["Ticker", "EPS", "BVPS", "Dividend"]].rename(
                    columns={"EPS": "_af_eps", "BVPS": "_af_bvps", "Dividend": "_af_div"}
                ),
                on="Ticker",
                how="left"
            )

            # 2. Prefix fallback (matches 6-char AF tickers like ACCESS -> ACCESSCORP, AIRTEL -> AIRTELAFRI)
            sub_fund["_t6"] = sub_fund["Ticker"].str.slice(0, 6)
            pref_fund = sub_fund.dropna(subset=["EPS", "BVPS", "Dividend"], how="all").drop_duplicates("_t6")
            df["_t6"] = df["Ticker"].astype(str).str.slice(0, 6)
            df = pd.merge(
                df,
                pref_fund[["_t6", "EPS", "BVPS", "Dividend"]].rename(
                    columns={"EPS": "_p_eps", "BVPS": "_p_bvps", "Dividend": "_p_div"}
                ),
                on="_t6",
                how="left"
            )

            df["EPS"] = df["_af_eps"].fillna(df["_p_eps"])
            df["BVPS"] = df["_af_bvps"].fillna(df["_p_bvps"])
            merged_div = df["_af_div"].fillna(df["_p_div"])

            unit_div = 100.0 if ex_code.upper() == "VFEX" else 1.0
            calc_pe = df.apply(
                lambda r: round((r["Price_num"] / unit_div) / r["EPS"], 2)
                if pd.notnull(r.get("EPS")) and r["EPS"] > 0 and pd.notnull(r.get("Price_num")) else None,
                axis=1
            )
            calc_pb = df.apply(
                lambda r: round((r["Price_num"] / unit_div) / r["BVPS"], 2)
                if pd.notnull(r.get("BVPS")) and r["BVPS"] > 0 and pd.notnull(r.get("Price_num")) else None,
                axis=1
            )
            df["P/E"] = df["P/E"].fillna(calc_pe)
            df["P/B"] = df["P/B"].fillna(calc_pb)
            df["Dividend"] = df["Dividend"].fillna(merged_div * unit_div)
            df["Div Yield (%)"] = df.apply(
                lambda r: round((r["Dividend"] / r["Price_num"]) * 100, 2)
                if pd.notnull(r.get("Dividend")) and r["Dividend"] > 0 and pd.notnull(r["Price_num"]) and r["Price_num"] > 0
                else r["Div Yield (%)"],
                axis=1
            )
            df = df.drop(
                columns=["_af_eps", "_af_bvps", "_af_div", "_t6", "_p_eps", "_p_bvps", "_p_div"],
                errors="ignore"
            )
    except Exception:
        pass
    return df

YF_EXCHANGE_SUFFIXES = {
    "JSE": ".JO",
    "EGX": ".CA",
    "CSE": ".CS",
}

@st.cache_data(ttl=3600, show_spinner=False)
def enrich_ytd_vol_from_yf(tickers: tuple, ex_code: str) -> pd.DataFrame:
    sfx = YF_EXCHANGE_SUFFIXES.get(ex_code.upper())
    if not sfx or not tickers:
        return pd.DataFrame(columns=["Ticker", "YF_YTD", "YF_Vol"])
    yf_syms = [f"{t}{sfx}" for t in tickers]
    jan1 = f"{pd.Timestamp.today().year}-01-01"
    rows = []
    try:
        data = yf.download(yf_syms, start=jan1, group_by="ticker", progress=False, threads=True)
        if not data.empty:
            for t, sym in zip(tickers, yf_syms):
                try:
                    sub = data[sym] if isinstance(data.columns, pd.MultiIndex) else data
                    closes = sub["Close"].dropna().astype(float)
                    vols = sub["Volume"].dropna() if "Volume" in sub.columns else pd.Series(dtype=float)
                    ytd_v = None
                    if len(closes) >= 2 and closes.iloc[0] > 0:
                        p0, p1 = float(closes.iloc[0]), float(closes.iloc[-1])
                        # Fix JSE ZAc (cents) <-> ZAR (rand) 100x unit switches mid-year
                        if ex_code.upper() == "JSE" and p1 / p0 > 40:
                            p1 = p1 / 100.0
                        elif ex_code.upper() == "JSE" and p0 / p1 > 40:
                            p0 = p0 / 100.0
                        raw_ytd = ((p1 - p0) / p0) * 100
                        if -98.0 <= raw_ytd <= 400.0:
                            ytd_v = round(raw_ytd, 2)
                    vol_v = float(vols.iloc[-1]) if not vols.empty and float(vols.iloc[-1]) > 0 else None
                    if ytd_v is not None or vol_v is not None:
                        rows.append({"Ticker": t, "YF_YTD": ytd_v, "YF_Vol": vol_v})
                except Exception:
                    continue
    except Exception:
        pass
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["Ticker", "YF_YTD", "YF_Vol"])

def _infer_sector(name: str) -> str:
    n = str(name).lower()
    if any(w in n for w in ["etf", "ametf", "satrix", "sygnia", "coreshares", "1nvest", "newgold", "fund"]):
        return "ETFs & Funds"
    if any(w in n for w in ["bank", "banc", "finan", "insur", "assur", "capital", "invest", "credit", "holding", "sanlam", "old mutual", "absa", "firstrand", "nedbank", "capitec", "attijari", "bcp", "cih", "wafa", "hermes", "cib", "crdb", "nmb", "dcb", "mcb", "mkcb", "yetu", "mbp", "ticl", "tiga", "dse", "access", "zenith", "uba", "gtco", "fbn", "stanbic", "fidelity", "wema", "sterling", "jaiz"]):
        return "Financials & Banking"
    if any(w in n for w in ["gold", "plat", "mining", "mine", "mineral", "coal", "steel", "metal", "copper", "anglo", "impala", "sibanye", "harmony", "bhp", "glencore", "managem", "alum", "iron", "acacia"]):
        return "Mining & Materials"
    if any(w in n for w in ["telecom", "mobile", "mtn", "vodacom", "telkom", "maroc telecom", "iam", "tech", "software", "digital", "data", "naspers", "prosus", "fawry", "e-finance"]):
        return "Telecom & Technology"
    if any(w in n for w in ["oil", "gas", "energy", "power", "electr", "petrol", "sasol", "total", "taqa", "afriquia", "elsewedy", "solar", "tol", "swala"]):
        return "Energy & Utilities"
    if any(w in n for w in ["prop", "reit", "real estate", "cement", "construct", "build", "lafarge", "talaat", "palm hills", "emaar", "sodic", "addoha", "alliances", "growthpoint", "redefine", "tpcc", "twiga", "tanga"]):
        return "Real Estate & Construction"
    if any(w in n for w in ["pharma", "health", "hosp", "medic", "aspen", "netcare", "mediclinic", "life health", "sothema"]):
        return "Healthcare & Pharma"
    if any(w in n for w in ["retail", "shop", "food", "bev", "brew", "sugar", "agri", "tobacco", "consumer", "store", "woolworths", "pick n pay", "bidcorp", "tiger brands", "cosumar", "lesieur", "label vie", "juhayna", "edita", "eastern", "tbl", "tcc", "tatepa"]):
        return "Consumer & Retail"
    return "Industrials & Services"


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_sa_screener_ytd_vol(exchange_code_sa: str) -> pd.DataFrame:
    if not exchange_code_sa:
        return pd.DataFrame(columns=["Ticker", "API_YTD", "API_Vol"])
    session = get_http_session()
    try:
        base_api = "/".join(["https:/", "stockanalysis.com", "_api", "endpoints", "screener", "table"])
        api_url = (
            f"{base_api}?type=a&m=marketCap&s=desc&c=no,s,volume,trYTD"
            f"&sc=marketCap&f=exchangeCode-is-{exchange_code_sa.upper()},subtype-is-stock&i=symbols"
        )
        resp = session.get(api_url, headers={"Referer": "https://stockanalysis.com/"}, timeout=12)
        if resp.status_code == 200:
            payload = resp.json()
            data_rows = payload.get("data", {}).get("data", [])
            if data_rows:
                out = pd.DataFrame(data_rows)
                out["Ticker"] = out["s"].astype(str).str.split("/").str[-1].str.strip().str.upper()
                out["API_YTD"] = pd.to_numeric(out.get("trYTD"), errors="coerce")
                out["API_Vol"] = pd.to_numeric(out.get("volume"), errors="coerce")
                return out[["Ticker", "API_YTD", "API_Vol"]].drop_duplicates("Ticker")
    except Exception:
        pass
    return pd.DataFrame(columns=["Ticker", "API_YTD", "API_Vol"])

@st.cache_data(ttl=1800, show_spinner=False)
def load_african_exchange(af_url: str, af_prefix: str, ex_curr: str, ex_code: str = "", sa_list: str = "") -> pd.DataFrame:
    session = get_http_session()

    # 1. Try African Financials Share Prices Page
    if af_url:
        try:
            resp = session.get(af_url, headers={"Referer": "https://africanfinancials.com"}, timeout=18)
            resp.raise_for_status()
            tables = pd.read_html(StringIO(resp.text), flavor="bs4")
            if tables:
                df = max(tables, key=len).copy()
                comp_col = next((c for c in df.columns if "company" in str(c).lower()), df.columns[0])
                df["Full Name"] = df[comp_col].astype(str).str.strip()

                soup = BeautifulSoup(resp.text, "lxml")
                name_to_ticker = {}
                name_to_url = {}
                for a in soup.select("table a[href]"):
                    label = a.get_text(strip=True)
                    raw_href = a.get("href", "").strip()
                    if label and raw_href:
                        full_u = raw_href if raw_href.startswith("http") else f"https://africanfinancials.com/{raw_href.lstrip('/')}"
                        name_to_url[label] = full_u
                    href = raw_href.strip("/").lower()
                    last_seg = href.split("/")[-1] if href else ""
                    if label and last_seg:
                        if last_seg.startswith(f"{af_prefix}-"):
                            name_to_ticker[label] = last_seg[len(af_prefix) + 1:].upper()
                        elif last_seg.endswith(f"-{af_prefix}"):
                            name_to_ticker[label] = last_seg[: -(len(af_prefix) + 1)].upper()

                df["_af_profile_url"] = df["Full Name"].map(name_to_url).fillna("")
                df["Ticker"] = df["Full Name"].map(name_to_ticker).fillna(
                    df["Full Name"].str.split().str[0].str.upper()
                )
                df["Currency"] = ex_curr

                price_col = next((c for c in df.columns if "price" in str(c).lower()), "Price")
                df["Price_num"] = pd.to_numeric(df[price_col].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce")

                change_col = next((c for c in df.columns if "change" in str(c).lower()), None)
                chg_num = pd.to_numeric(df[change_col].astype(str).str.replace("%", "", regex=False).str.strip(), errors="coerce") if change_col else None
                df["Change"] = chg_num.apply(lambda x: f"{x:+.2f}%" if pd.notnull(x) else "") if chg_num is not None else ""

                ytd_col = next((c for c in df.columns if "ytd" in str(c).lower()), None)
                df["YTD (%)"] = pd.to_numeric(df[ytd_col].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(), errors="coerce") if ytd_col else None

                vol_col = next((c for c in df.columns if "volume" in str(c).lower()), None)
                df["Volume_num"] = pd.to_numeric(df[vol_col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce") if vol_col else None

                sector_col = next((c for c in df.columns if "sector" in str(c).lower()), None)
                df["Sector"] = df[sector_col].astype(str).str.strip().replace({"nan": "Other", "": "Other"}) if sector_col else "Other"

                def _parse_af_mcap_cell(val):
                    s = re.sub(r"[^0-9.TBMK]", "", str(val).upper())
                    m = re.match(r"^([\d.]+)([TBMK]?)$", s)
                    if not m:
                        return None
                    mult = {"T": 1e12, "B": 1e9, "M": 1e6, "K": 1e3}.get(m.group(2), 1.0)
                    return float(m.group(1)) * mult

                af_mcap_col = next((c for c in df.columns if "market cap" in str(c).lower() or "mcap" in str(c).lower()), None)
                df["AF_MCap"] = df[af_mcap_col].apply(_parse_af_mcap_cell) if af_mcap_col else None
                df["Market_Cap_num"] = df["AF_MCap"]

                for col in ["P/E", "P/B", "Dividend", "Div Yield (%)"]:
                    df[col] = None

                if sa_list:
                    val_df = load_live_valuations(sa_list)
                    if not val_df.empty:
                        df = pd.merge(df, val_df, on="Ticker", how="left")
                        if "SA_Name" in df.columns:
                            # Replace ticker-only names (e.g. "FBC", "CBZ", "NMB", "MASH") with full company names
                            is_abbrev = (
                                (df["Full Name"].str.upper() == df["Ticker"].str.upper())
                                | (df["Full Name"].str.len() <= 6)
                            )
                            df.loc[is_abbrev, "Full Name"] = df.loc[is_abbrev, "SA_Name"].fillna(df.loc[is_abbrev, "Full Name"])
                        if "Live_PE" in df.columns:
                            df["P/E"] = df["Live_PE"]
                        if "Live_PB" in df.columns:
                            df["P/B"] = df["Live_PB"]
                        if "Live_Div" in df.columns:
                            df["Dividend"] = df["Live_Div"]
                        if "Live_Yld" in df.columns:
                            df["Div Yield (%)"] = df["Live_Yld"]
                        if "Live_MCap" in df.columns:
                            live_mc = pd.to_numeric(df["Live_MCap"], errors="coerce")
                            af_mc = pd.to_numeric(df["AF_MCap"], errors="coerce")
                            df["Market_Cap_num"] = live_mc.fillna(af_mc)
                        # Prefix (_t6, _t4) & company-name fuzzy match for truncated African Financials tickers
                        if df["Market_Cap_num"].isna().any() and "Live_MCap" in val_df.columns:
                            v_pref = val_df.dropna(subset=["Live_MCap"]).copy()
                            v_pref["_t6"] = v_pref["Ticker"].astype(str).str.slice(0, 6)
                            v_pref["_t4"] = v_pref["Ticker"].astype(str).str.slice(0, 4)
                            p6_map = v_pref.drop_duplicates("_t6").set_index("_t6")["Live_MCap"].to_dict()
                            p4_map = v_pref.drop_duplicates("_t4").set_index("_t4")["Live_MCap"].to_dict()
                            df["Market_Cap_num"] = df["Market_Cap_num"].fillna(df["Ticker"].astype(str).str.slice(0, 6).map(p6_map))
                            df["Market_Cap_num"] = df["Market_Cap_num"].fillna(df["Ticker"].astype(str).str.slice(0, 4).map(p4_map))
                            if "SA_Name" in v_pref.columns and df["Market_Cap_num"].isna().any():
                                sa_names_list = v_pref["SA_Name"].dropna().astype(str).tolist()
                                sa_name_to_mcap = v_pref.dropna(subset=["SA_Name"]).drop_duplicates("SA_Name").set_index("SA_Name")["Live_MCap"].to_dict()
                                for idx_r, r_miss in df[df["Market_Cap_num"].isna()].iterrows():
                                    m_nm = get_close_matches(str(r_miss["Full Name"]), sa_names_list, n=1, cutoff=0.6)
                                    if m_nm:
                                        df.at[idx_r, "Market_Cap_num"] = sa_name_to_mcap[m_nm[0]]
                    # Append any additional tickers listed on StockAnalysis that were missing from African Financials
                    try:
                        sa_resp = session.get(f"https://stockanalysis.com/list/{sa_list}/", timeout=12)
                        if sa_resp.status_code == 200:
                            sa_tables = pd.read_html(StringIO(sa_resp.text), flavor="bs4")
                            if sa_tables:
                                sa_df = max(sa_tables, key=len).copy()
                                sym_c = next((c for c in sa_df.columns if "symbol" in str(c).lower() or "ticker" in str(c).lower()), None)
                                nam_c = next((c for c in sa_df.columns if "company" in str(c).lower() or "name" in str(c).lower()), sym_c)
                                prc_c = next((c for c in sa_df.columns if "price" in str(c).lower()), None)
                                chg_c = next((c for c in sa_df.columns if "change" in str(c).lower()), None)
                                vol_c = next((c for c in sa_df.columns if "volume" in str(c).lower()), None)
                                if sym_c:
                                    sem_known_dups = {
                                        "IBLL", "SHEL", "MBL", "EMTL", "MSE", "NRL", "LOTO",
                                        "ENLG", "HWF", "POL", "MOR", "MUAL", "TAD", "DEL", "ABCB", "GCL", "ALTG"
                                    }
                                    existing_base = {str(x).split(".")[0].strip().upper() for x in df["Ticker"]}
                                    existing_t6 = {b[:6] for b in existing_base if len(b) >= 5}
                                    existing_t4 = {b[:4] for b in existing_base if len(b) >= 4}
                                    # Strip trailing currency tags like "(MUR)", "(US$)", "(USc)", "(GBP)" before fuzzy name check
                                    existing_names = [
                                        re.sub(r"\s*\((?:MUR|US\$|USc|USD|GBP|EUR)\)\s*$", "", str(n), flags=re.I).strip()
                                        for n in df["Full Name"].dropna().astype(str).tolist()
                                    ]
                                    extra_rows = []
                                    for _, sr in sa_df.iterrows():
                                        raw_sym = str(sr[sym_c]).strip().upper()
                                        base_sym = raw_sym.split(".")[0].strip()
                                        full_n = str(sr[nam_c]).strip()
                                        clean_fn = re.sub(r"\s*\((?:MUR|US\$|USc|USD|GBP|EUR)\)\s*$", "", full_n, flags=re.I).strip()
                                        if (
                                            not base_sym
                                            or (ex_code.upper() == "SEM" and base_sym in sem_known_dups)
                                            or base_sym in existing_base
                                            or base_sym[:6] in existing_t6
                                            or base_sym[:4] in existing_t4
                                            or bool(get_close_matches(clean_fn, existing_names, n=1, cutoff=0.62))
                                        ):
                                            continue
                                        p_val = pd.to_numeric(re.sub(r"[^\d.]", "", str(sr[prc_c])), errors="coerce") if prc_c else None
                                        if pd.isna(p_val) or float(p_val) <= 0:
                                            continue
                                        c_val = pd.to_numeric(str(sr[chg_c]).replace("%", "").replace("+", "").strip(), errors="coerce") if chg_c else None
                                        v_val = pd.to_numeric(str(sr[vol_c]).replace(",", "").strip(), errors="coerce") if vol_c else None
                                        full_n = str(sr[nam_c]).strip()
                                        extra_rows.append({
                                            "Ticker": base_sym,
                                            "Full Name": full_n,
                                            "Sector": _infer_sector(full_n),
                                            "Currency": ex_curr,
                                            "Price_num": float(p_val) if pd.notnull(p_val) else None,
                                            "Change": f"{c_val:+.2f}%" if pd.notnull(c_val) else "0.00%",
                                            "YTD (%)": None,
                                            "Volume_num": float(v_val) if pd.notnull(v_val) else None,
                                            "P/E": None,
                                            "P/B": None,
                                            "Dividend": None,
                                            "Div Yield (%)": None,
                                        })
                                        existing_names.append(full_n)
                                        existing_t4.add(base_sym[:4])
                                    if extra_rows:
                                        extra_df = pd.DataFrame(extra_rows)
                                        if not val_df.empty:
                                            v_clean = val_df.copy()
                                            v_clean["Ticker"] = v_clean["Ticker"].astype(str).str.split(".").str[0].str.strip().str.upper()
                                            merge_c = ["Ticker"] + [c for c in ["SA_YTD", "Live_MCap", "Live_PE", "Live_PB", "Live_Div", "Live_Yld"] if c in v_clean.columns]
                                            extra_df = pd.merge(extra_df, v_clean[merge_c].drop_duplicates("Ticker"), on="Ticker", how="left")
                                            if "SA_YTD" in extra_df.columns:
                                                extra_df["YTD (%)"] = extra_df["SA_YTD"]
                                            if "Live_MCap" in extra_df.columns:
                                                extra_df["Market_Cap_num"] = extra_df["Live_MCap"]
                                            if "Live_PE" in extra_df.columns:
                                                extra_df["P/E"] = extra_df["Live_PE"]
                                            if "Live_PB" in extra_df.columns:
                                                extra_df["P/B"] = extra_df["Live_PB"]
                                            if "Live_Div" in extra_df.columns:
                                                extra_df["Dividend"] = extra_df["Live_Div"]
                                            if "Live_Yld" in extra_df.columns:
                                                extra_df["Div Yield (%)"] = extra_df["Live_Yld"]
                                        df = pd.concat([df, extra_df], ignore_index=True)
                                        df["YTD (%)"] = pd.to_numeric(df["YTD (%)"], errors="coerce")
                    except Exception:
                        pass
            afx_s = AFX_EXCHANGE_SLUGS.get(ex_code.upper(), "")
            if (afx_s or af_prefix) and df["Market_Cap_num"].isna().any():
                missing_tp = tuple(
                    (
                        r["Ticker"],
                        float(r["Price_num"]) if pd.notnull(r["Price_num"]) else 0.0,
                        str(r.get("_af_profile_url", "")),
                    )
                    for _, r in df[df["Market_Cap_num"].isna()].iterrows()
                )
                mcap_fill = enrich_missing_mcaps(missing_tp, afx_s, af_prefix)
                if mcap_fill:
                    df["Market_Cap_num"] = df["Market_Cap_num"].fillna(df["Ticker"].map(mcap_fill))
            # Upgrade any single-word or ticker-only Full Name using StockAnalysis SA_Name (exact, prefix, or fuzzy) + Title Case
            if sa_list and not val_df.empty and "SA_Name" in val_df.columns:
                vn = val_df.dropna(subset=["SA_Name"]).copy()
                vn["Ticker_Clean"] = vn["Ticker"].astype(str).str.split(".").str[0].str.strip().str.upper()
                vn["_t6"] = vn["Ticker_Clean"].str.slice(0, 6)
                vn["_t4"] = vn["Ticker_Clean"].str.slice(0, 4)
                exact_nmap = vn.drop_duplicates("Ticker_Clean").set_index("Ticker_Clean")["SA_Name"].to_dict()
                n6_map = vn.drop_duplicates("_t6").set_index("_t6")["SA_Name"].to_dict()
                n4_map = vn.drop_duplicates("_t4").set_index("_t4")["SA_Name"].to_dict()
                sa_name_pool = vn["SA_Name"].astype(str).tolist()

                ticker_aliases = {
                    "FMHL": "FML", "CARB": "CRBC",
                    "ENL": "ENLG", "VIVO": "SHEL", "IBL": "IBLL", "PBL": "MBL",
                    "EMTEL": "EMTL", "MEDINE": "MSE", "LUX": "NRL", "LOTTO": "LOTO",
                    "INNODIS": "HWF", "POLICY": "POL", "MORIL": "MOR", "MUA": "MUAL",
                    "TADVEST": "TAD", "GRITUSD": "DEL", "ABCH": "ABCB",
                }
                sem_manual_names = {
                    "AEIB": "African Export-Import Bank (Afreximbank)",
                    "MCBG": "MCB Group Limited",
                    "MCBGP": "MCB Group Limited (Preference)",
                    "SBMH": "SBM Holdings Ltd",
                    "NMHL": "New Mauritius Hotels Limited",
                    "NITL": "National Investment Trust Ltd",
                    "BMHL": "Beau Vallon / BMH Ltd",
                    "ARINDO": "Arindo Holdings (Mauritius) Ltd",
                    "BAYP": "Bayport Management Ltd",
                    "AFRP": "Africure Pharmaceuticals Ltd",
                    "ZIWETO": "Ziweto Holdings Ltd",
                    "ACES": "African Clean Energy Solutions Ltd",
                    "STFI": "Stellaris Financial Services Ltd",
                    "TSAH": "Trans Switch Africa Holdings Ltd",
                }

            # SEM (Mauritius) normalization: convert (US$), (USc), and (GBP) prices into MUR before stripping tags
            if ex_code.upper() == "SEM":
                fx_m = get_fx_rates_to_kes()
                mur_per_kes = 1.0 / fx_m.get("MUR", 2.8)
                usd_to_mur = fx_m.get("USD", 130.0) * mur_per_kes
                gbp_to_mur = fx_m.get("GBP", 165.0) * mur_per_kes

                def _sem_fx_mult(r):
                    tk = str(r.get("Ticker", "")).upper()
                    nm = str(r.get("Full Name", "")).upper()
                    if tk == "AEIB" or "(US$)" in nm or "(USD)" in nm:
                        return usd_to_mur
                    if "(USC)" in nm:
                        return usd_to_mur / 100.0
                    if "(GBP)" in nm:
                        return gbp_to_mur
                    return 1.0

                sem_mults = df.apply(_sem_fx_mult, axis=1)
                df["Price_num"] = (pd.to_numeric(df["Price_num"], errors="coerce") * sem_mults).round(2)

            # Upgrade any single-word or ticker-only Full Name using StockAnalysis SA_Name + Title Case
            if sa_list and not val_df.empty and "SA_Name" in val_df.columns:
                def _upgrade_full_name(r):
                    raw_n = str(r.get("Full Name", "")).strip()
                    tk = str(r.get("Ticker", "")).split(".")[0].strip().upper()
                    if ex_code.upper() == "SEM" and tk in sem_manual_names:
                        return sem_manual_names[tk]

                    # Strip trailing currency tags like "(MUR)", "(US$)", "(USc)", "(GBP)" before checking if name is short
                    cur_n = re.sub(r"\s*\((?:MUR|US\$|USc|USD|GBP|EUR)\)\s*$", "", raw_n, flags=re.I).strip()
                    lookup_tk = ticker_aliases.get(tk, tk)
                    is_short_or_one_word = (
                        not cur_n
                        or cur_n.upper() == tk
                        or len(cur_n) <= 6
                        or (" " not in cur_n and len(cur_n) <= 14)
                    )
                    if not is_short_or_one_word:
                        chosen = cur_n
                    else:
                        cand = exact_nmap.get(lookup_tk) or n6_map.get(lookup_tk[:6]) or n4_map.get(lookup_tk[:4])
                        if not cand and len(cur_n) >= 4:
                            m_list = get_close_matches(cur_n, sa_name_pool, n=1, cutoff=0.45)
                            if m_list:
                                cand = m_list[0]
                        chosen = str(cand).strip() if cand else cur_n

                    chosen = re.sub(r"(?i)starafrica\s*corporation", "Starafrica Corporation", chosen)
                    if chosen.isupper() or chosen.islower():
                        chosen = " ".join(w if (w.isupper() and len(w) <= 5) else w.capitalize() for w in chosen.split())
                    return chosen

                df["Full Name"] = df.apply(_upgrade_full_name, axis=1)

            # Final pass: strip leftover currency tags and ensure clean Title Case
            def _clean_title_case(name_val):
                s = re.sub(r"\s*\((?:MUR|US\$|USc|USD|GBP|EUR)\)\s*$", "", str(name_val), flags=re.I).strip()
                if s.islower() or (s.isupper() and len(s) > 5):
                    return " ".join(w if (w.isupper() and len(w) <= 5) else w.capitalize() for w in s.split())
                return s

            df["Full Name"] = df["Full Name"].apply(_clean_title_case)
            df = df.drop(columns=["_af_profile_url"], errors="ignore")
            df = _apply_african_fundamentals_csv(df, ex_code)

            # ZSE final normalization:
            # 1) Compare AF price against SA full-ZWG Live_Price (if ~100x higher, AF quoted in ZWG cents -> /100)
            # 2) Keep 4 decimals when price < 1.0 ZWG so micro-priced stocks (e.g. ZECO) don't round to 0.00
            # 3) SA dividends are in ZWG cents (/100 -> full ZWG)
            # 4) AF company profile Market Cap replaces SA's 12x pre-denomination Market Cap
            if ex_code.upper() == "ZSE":
                # Drop duplicate FML row if FMHL (First Mutual Holdings) is already present
                if "FMHL" in set(df["Ticker"]) and "FML" in set(df["Ticker"]):
                    df = df[df["Ticker"] != "FML"].copy()

                def _norm_zse_price(r):
                    p = pd.to_numeric(r.get("Price_num"), errors="coerce")
                    sa_p = pd.to_numeric(r.get("Live_Price"), errors="coerce")
                    if pd.isna(p):
                        val = float(sa_p) if pd.notnull(sa_p) else None
                    elif pd.notnull(sa_p) and sa_p > 0:
                        ratio = p / sa_p
                        if ratio > 20.0:
                            val = float(p) / 100.0
                        elif ratio < 0.05:
                            val = float(sa_p)
                        else:
                            val = float(p)
                    else:
                        # Unmatched AF tickers >= 50 cents (e.g. ZIMR=64c, RIOZ=84c, TNCI=85.09c) are quoted in ZWG cents
                        val = float(p) / 100.0 if p >= 50.0 else float(p)
                    if val is None:
                        return None
                    return round(val, 4) if val < 1.0 else round(val, 2)

                df["Price_num"] = df.apply(_norm_zse_price, axis=1)
                df["Dividend"] = (pd.to_numeric(df["Dividend"], errors="coerce") / 100.0).round(2)
                zse_tp = tuple(
                    (r["Ticker"], float(r["Price_num"]) if pd.notnull(r["Price_num"]) else 0.0, "")
                    for _, r in df.iterrows()
                )
                af_zse_mcaps = enrich_missing_mcaps(zse_tp, afx_s, af_prefix)
                if af_zse_mcaps:
                    df["Market_Cap_num"] = df["Ticker"].map(af_zse_mcaps).fillna(df["Market_Cap_num"])
                df["Div Yield (%)"] = df.apply(
                    lambda r: round((r["Dividend"] / r["Price_num"]) * 100, 2)
                    if pd.notnull(r.get("Dividend")) and r["Dividend"] > 0 and pd.notnull(r.get("Price_num")) and r["Price_num"] > 0
                    else None,
                    axis=1
                )

            return df
        except Exception:
            pass

    # 2. Fallback: AFX Kwayisi Static Exchange Table
    afx_slug = AFX_EXCHANGE_SLUGS.get(ex_code.upper())
    if afx_slug:
        try:
            afx_resp = session.get(f"https://afx.kwayisi.org/{afx_slug}/", timeout=15)
            afx_resp.raise_for_status()
            afx_tables = pd.read_html(StringIO(afx_resp.text), flavor="bs4")
            stock_tables = [t for t in afx_tables if any("ticker" in str(c).lower() for c in t.columns)]
            if stock_tables:
                df = max(stock_tables, key=len).copy()
                t_col = next(c for c in df.columns if "ticker" in str(c).lower())
                n_col = next((c for c in df.columns if "name" in str(c).lower()), t_col)
                p_col = next((c for c in df.columns if "price" in str(c).lower()), None)
                c_col = next((c for c in df.columns if "change" in str(c).lower()), None)
                v_col = next((c for c in df.columns if "volume" in str(c).lower()), None)

                df["Ticker"] = df[t_col].astype(str).str.strip().str.upper()
                df["Full Name"] = df[n_col].astype(str).str.strip()
                df["Sector"] = df["Full Name"].apply(_infer_sector)
                df["Currency"] = ex_curr
                df["Price_num"] = pd.to_numeric(df[p_col].astype(str).str.replace(",", "", regex=False), errors="coerce") if p_col else None
                chg_num = pd.to_numeric(df[c_col].astype(str).str.replace("%", "", regex=False).str.strip(), errors="coerce") if c_col else None
                df["Change"] = chg_num.apply(lambda x: f"{x:+.2f}%" if pd.notnull(x) else "0.00%") if chg_num is not None else "0.00%"
                df["YTD (%)"] = None
                df["Volume_num"] = pd.to_numeric(df[v_col].astype(str).str.replace(",", "", regex=False), errors="coerce") if v_col else None
                for col in ["P/E", "P/B", "Dividend", "Div Yield (%)"]:
                    df[col] = None
                if sa_list:
                    val_df = load_live_valuations(sa_list)
                    if not val_df.empty:
                        extra_cols = ["Ticker"] + [c for c in ["SA_YTD", "SA_Vol"] if c in val_df.columns]
                        if len(extra_cols) > 1:
                            df = pd.merge(df, val_df[extra_cols].drop_duplicates("Ticker"), on="Ticker", how="left")
                            if "SA_YTD" in df.columns:
                                df["YTD (%)"] = pd.to_numeric(df["SA_YTD"], errors="coerce")
                            if "SA_Vol" in df.columns:
                                df["Volume_num"] = df["Volume_num"].fillna(df["SA_Vol"])
                if ex_code.upper() in YF_EXCHANGE_SUFFIXES:
                    yf_df = enrich_ytd_vol_from_yf(tuple(df["Ticker"].tolist()), ex_code)
                    if not yf_df.empty:
                        df = pd.merge(df, yf_df.drop_duplicates("Ticker"), on="Ticker", how="left")
                        df["YTD (%)"] = pd.to_numeric(df["YTD (%)"], errors="coerce").fillna(df["YF_YTD"])
                        df["Volume_num"] = pd.to_numeric(df["Volume_num"], errors="coerce").fillna(df["YF_Vol"])
                        df = df.drop(columns=["YF_YTD", "YF_Vol"], errors="ignore")
                return _apply_african_fundamentals_csv(df, ex_code)
        except Exception:
            pass

    # 3. Fallback: StockAnalysis Exchange List (supports CSE Morocco, EGX Egypt, JSE, DSE, SEM, VFEX)
    if sa_list:
        try:
            sa_resp = session.get(f"https://stockanalysis.com/list/{sa_list}/", headers={"Referer": "https://stockanalysis.com"}, timeout=12)
            sa_resp.raise_for_status()
            sa_tables = pd.read_html(StringIO(sa_resp.text), flavor="bs4")
            if sa_tables:
                sa_df = max(sa_tables, key=len).copy()
                sym_col = next((c for c in sa_df.columns if "symbol" in str(c).lower() or "ticker" in str(c).lower()), None)
                name_col = next((c for c in sa_df.columns if "company" in str(c).lower() or "name" in str(c).lower()), sym_col)
                p_col = next((c for c in sa_df.columns if "price" in str(c).lower()), None)
                c_col = next((c for c in sa_df.columns if "change" in str(c).lower()), None)
                v_col = next((c for c in sa_df.columns if "volume" in str(c).lower()), None)
                if sym_col:
                    df = pd.DataFrame()
                    df["Ticker"] = sa_df[sym_col].astype(str).str.strip().str.upper()
                    df["Full Name"] = sa_df[name_col].astype(str).str.strip()
                    df["Sector"] = df["Full Name"].apply(_infer_sector)
                    df["Currency"] = ex_curr
                    df["Price_num"] = pd.to_numeric(sa_df[p_col].astype(str).str.replace(r"[^\d.]", "", regex=True), errors="coerce") if p_col else None
                    chg_num = pd.to_numeric(sa_df[c_col].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(), errors="coerce") if c_col else None
                    df["Change"] = chg_num.apply(lambda x: f"{x:+.2f}%" if pd.notnull(x) else "0.00%") if chg_num is not None else "0.00%"
                    df["YTD (%)"] = None
                    df["Volume_num"] = pd.to_numeric(sa_df[v_col].astype(str).str.replace(",", "", regex=False).str.strip(), errors="coerce") if v_col else None
                    for col in ["P/E", "P/B", "Dividend", "Div Yield (%)"]:
                        df[col] = None
                    val_df = load_live_valuations(sa_list)
                    if not val_df.empty:
                        # Append any tickers beyond the 100-row HTML table from the full JSON screener
                        missing_from_html = val_df[~val_df["Ticker"].isin(df["Ticker"])].copy()
                        if not missing_from_html.empty and "SA_Name" in missing_from_html.columns:
                            extra_jse = pd.DataFrame({
                                "Ticker": missing_from_html["Ticker"],
                                "Full Name": missing_from_html["SA_Name"].fillna(missing_from_html["Ticker"]),
                                "Sector": missing_from_html["SA_Name"].fillna("").apply(_infer_sector),
                                "Currency": ex_curr,
                                "Price_num": pd.to_numeric(missing_from_html.get("Live_Price"), errors="coerce"),
                                "Change": missing_from_html.get("Live_Chg", "0.00%"),
                                "YTD (%)": pd.to_numeric(missing_from_html.get("SA_YTD"), errors="coerce"),
                                "Volume_num": pd.to_numeric(missing_from_html.get("SA_Vol"), errors="coerce"),
                                "P/E": pd.to_numeric(missing_from_html.get("Live_PE"), errors="coerce"),
                                "P/B": pd.to_numeric(missing_from_html.get("Live_PB"), errors="coerce"),
                                "Dividend": pd.to_numeric(missing_from_html.get("Live_Div"), errors="coerce"),
                                "Div Yield (%)": pd.to_numeric(missing_from_html.get("Live_Yld"), errors="coerce"),
                            })
                            df = pd.concat([df, extra_jse], ignore_index=True)

                        extra_cols = ["Ticker"] + [c for c in ["SA_YTD", "SA_Vol", "Live_MCap", "Live_PE", "Live_PB", "Live_Div", "Live_Yld"] if c in val_df.columns]
                        if len(extra_cols) > 1:
                            df = pd.merge(df, val_df[extra_cols].drop_duplicates("Ticker"), on="Ticker", how="left")
                            if "SA_YTD" in df.columns:
                                df["YTD (%)"] = pd.to_numeric(df["YTD (%)"], errors="coerce").fillna(pd.to_numeric(df["SA_YTD"], errors="coerce"))
                            if "SA_Vol" in df.columns:
                                df["Volume_num"] = df["Volume_num"].fillna(df["SA_Vol"])
                            if "Live_MCap" in df.columns:
                                df["Market_Cap_num"] = df["Live_MCap"]
                            if "Live_PE" in df.columns:
                                df["P/E"] = df["P/E"].fillna(df["Live_PE"])
                            if "Live_PB" in df.columns:
                                df["P/B"] = df["P/B"].fillna(df["Live_PB"])
                            if "Live_Div" in df.columns:
                                df["Dividend"] = df["Dividend"].fillna(df["Live_Div"])
                            if "Live_Yld" in df.columns:
                                df["Div Yield (%)"] = df["Div Yield (%)"].fillna(df["Live_Yld"])

                    # Convert ALL JSE share prices from ZAc (cents) to ZAR (Rands) & recalculate Div Yield (%)
                    if ex_code.upper() == "JSE":
                        df["Price_num"] = (pd.to_numeric(df["Price_num"], errors="coerce") / 100.0).round(2)
                        df["Div Yield (%)"] = df.apply(
                            lambda r: round((r["Dividend"] / r["Price_num"]) * 100, 2)
                            if pd.notnull(r.get("Dividend")) and r["Dividend"] > 0 and pd.notnull(r.get("Price_num")) and r["Price_num"] > 0
                            else r["Div Yield (%)"],
                            axis=1
                        )

                    # Auto-detect & convert USD-denominated EGX share classes (e.g., FAITA, EGBE, SAIB, VLMR, EGSA, SEIGA, SAUD) to EGP
                    if ex_code.upper() == "EGX":
                        usd_egx_known = {"FAITA", "EGBE", "SAIB", "VLMR", "EGSA", "SEIGA", "SAUD", "GPPL", "TRTO", "NDRL"}
                        fx_m = get_fx_rates_to_kes()
                        usd_to_egp = fx_m.get("USD", 130.0) / fx_m.get("EGP", 2.60)

                        def _is_usd_egx_row(r):
                            if str(r.get("Ticker", "")).upper() in usd_egx_known:
                                return True
                            p_v = r.get("Price_num")
                            d_v = r.get("Dividend")
                            y_v = r.get("Live_Yld")
                            if pd.notnull(p_v) and p_v > 0 and pd.notnull(d_v) and d_v > 0 and pd.notnull(y_v) and y_v > 0:
                                raw_yld = (d_v / p_v) * 100.0
                                if raw_yld / y_v > 25.0:
                                    return True
                            return False

                        usd_mask = df.apply(_is_usd_egx_row, axis=1)
                        if usd_mask.any():
                            df.loc[usd_mask, "Price_num"] = (pd.to_numeric(df.loc[usd_mask, "Price_num"], errors="coerce") * usd_to_egp).round(2)
                            df["Div Yield (%)"] = df.apply(
                                lambda r: round((r["Dividend"] / r["Price_num"]) * 100, 2)
                                if pd.notnull(r.get("Dividend")) and r["Dividend"] > 0 and pd.notnull(r.get("Price_num")) and r["Price_num"] > 0
                                else r["Div Yield (%)"],
                                axis=1
                            )

                    if ex_code.upper() in YF_EXCHANGE_SUFFIXES:
                        yf_df = enrich_ytd_vol_from_yf(tuple(df["Ticker"].tolist()), ex_code)
                        if not yf_df.empty:
                            df = pd.merge(df, yf_df.drop_duplicates("Ticker"), on="Ticker", how="left")
                            df["YTD (%)"] = pd.to_numeric(df["YTD (%)"], errors="coerce").fillna(df["YF_YTD"])
                            df["Volume_num"] = pd.to_numeric(df["Volume_num"], errors="coerce").fillna(df["YF_Vol"])
                            df = df.drop(columns=["YF_YTD", "YF_Vol"], errors="ignore")
                    if active_ex.get("sa_quote"):
                        api_df = fetch_sa_screener_ytd_vol(active_ex["sa_quote"])
                        if not api_df.empty:
                            df = pd.merge(df, api_df, on="Ticker", how="left")
                            df["YTD (%)"] = pd.to_numeric(df["YTD (%)"], errors="coerce").fillna(df["API_YTD"])
                            df["Volume_num"] = pd.to_numeric(df["Volume_num"], errors="coerce").fillna(df["API_Vol"])
                            df = df.drop(columns=["API_YTD", "API_Vol"], errors="ignore")
                    return _apply_african_fundamentals_csv(df, ex_code)
        except Exception:
            pass

    raise ValueError(f"Live feed temporarily unavailable for {ex_code}.")

@st.cache_data(ttl=3600, show_spinner=False)
def color_pos_neg(val):
    if pd.isna(val):
        return ""
    try:
        num = float(str(val).replace("%", "").replace("+", "").replace(",", "").strip())
        if num > 0:
            return "color: #059669; font-weight: 600;"
        elif num < 0:
            return "color: #DC2626; font-weight: 600;"
    except ValueError:
        pass
    return ""

@st.cache_data(ttl=86400, show_spinner=False)
def get_fx_rates_to_kes() -> dict:
    # Fallback FX rates to KES
    fallback = {
        "KES": 1.0, "USD": 130.0, "ZAR": 7.3, "NGN": 0.085, "GHS": 8.4,
        "TZS": 0.050, "UGX": 0.035, "ZMW": 4.9, "BWP": 9.6, "MUR": 2.8,
        "MWK": 0.075, "EGP": 2.60, "MAD": 13.0, "CAD": 95.0, "ZWG": 5.0,
        "EUR": 141.0, "GBP": 165.0, "GBp": 1.65, "JPY": 0.86,
    }
    try:
        resp = requests.get("https://open.er-api.com/v6/latest/KES", timeout=8)
        resp.raise_for_status()
        rates_from_kes = resp.json().get("rates", {})
        if rates_from_kes:
            out = {"KES": 1.0}
            for code, per_kes in rates_from_kes.items():
                if per_kes and float(per_kes) > 0:
                    out[code] = 1.0 / float(per_kes)
            if "GBP" in out:
                out["GBp"] = out["GBP"] / 100.0
            # Guard against stale pre-redenomination ZWG quotes (> 15 KES per ZWG)
            if out.get("ZWG", 0) > 15.0 or out.get("ZWG", 0) <= 0:
                out["ZWG"] = 5.0
            return out
    except Exception:
        pass
    return fallback


try:
    from streamlit_js_eval import streamlit_js_eval
except ImportError:
    streamlit_js_eval = None

LS_BUNDLE_KEY = "pan_african_tracker_bundle_v2"

def _sync_to_browser_storage(portfolio_list: list, val_hist_list: list, tx_list: list):
    if streamlit_js_eval is None:
        return
    st.session_state["_ls_write_seq"] = st.session_state.get("_ls_write_seq", 0) + 1
    bundle_str = json.dumps({
        "p": portfolio_list,
        "h": val_hist_list,
        "t": tx_list,
    })
    streamlit_js_eval(
        js_expressions=f"localStorage.setItem('{LS_BUNDLE_KEY}', {json.dumps(bundle_str)})",
        key=f"ls_write_{st.session_state['_ls_write_seq']}"
    )

def _bootstrap_from_browser_storage():
    if streamlit_js_eval is None or st.session_state.get("_ls_bootstrapped"):
        return
    raw_ls = streamlit_js_eval(
        js_expressions=f"localStorage.getItem('{LS_BUNDLE_KEY}')",
        key="ls_read_boot"
    )
    if raw_ls is not None:
        st.session_state["_ls_bootstrapped"] = True
        try:
            parsed = json.loads(raw_ls) if isinstance(raw_ls, str) else raw_ls
            if isinstance(parsed, dict):
                if parsed.get("p") and not st.session_state.get("portfolio"):
                    st.session_state.portfolio = parsed["p"]
                prev_hist_len = len(st.session_state.get("val_history", []))
                ls_hist = parsed.get("h", [])
                if ls_hist:
                    merged_by_date = {x["Date"]: x for x in ls_hist if "Date" in x}
                    for cur_x in st.session_state.get("val_history", []):
                        if "Date" in cur_x:
                            merged_by_date[cur_x["Date"]] = cur_x
                    st.session_state["val_history"] = sorted(merged_by_date.values(), key=lambda d: d["Date"])
                if parsed.get("t") and not st.session_state.get("tx_history"):
                    st.session_state["tx_history"] = parsed["t"]
                if st.session_state.get("portfolio"):
                    save_portfolio(st.session_state.portfolio)
                    if len(st.session_state.get("val_history", [])) > prev_hist_len or parsed.get("p"):
                        st.rerun()
        except Exception:
            pass

EX_CODE_TO_CURRENCY = {
    "NSE": "KES", "NGX": "NGN", "GSE": "GHS", "DSE": "TZS",
    "USE": "UGX", "LUSE": "ZMW", "BSE": "BWP", "SEM": "MUR",
    "MSE": "MWK", "ZSE": "ZWG", "VFEX": "USD", "JSE": "ZAR",
    "EGX": "EGP", "CSE": "MAD", "LSE": "GBP", "XETRA": "EUR",
    "EURONEXT PARIS": "EUR", "TSE": "JPY", "TSX": "CAD",
    "NASDAQ": "USD", "NYSE": "USD", "GLOBAL": "USD",
}

def load_saved_portfolio():
    raw_p = st.query_params.get("p", "")
    if not raw_p:
        return []

    items = []
    for entry in str(raw_p).split(","):
        parts = entry.split(":")
        if len(parts) in {3, 4}:
            try:
                t_sym = parts[0].strip().upper()
                t_ex = parts[1].strip().upper() if len(parts) == 4 else "NSE"
                sh = float(parts[2] if len(parts) == 4 else parts[1])
                bp = float(parts[3] if len(parts) == 4 else parts[2])
                items.append({
                    "Ticker": t_sym,
                    "Exchange": t_ex,
                    "Country": "",
                    "Full Name": t_sym,
                    "Sector": _infer_sector(t_sym),
                    "Currency": EX_CODE_TO_CURRENCY.get(t_ex, "USD"),
                    "Shares": sh,
                    "Buy_Price": bp,
                    "Last_Price": bp,
                })
            except ValueError:
                continue
    return items

def save_portfolio(data):
    if st.session_state.get("_ls_bootstrapped"):
        _sync_to_browser_storage(
            data,
            st.session_state.get("val_history", []),
            st.session_state.get("tx_history", []),
        )
    if not data:
        for qk in ["p", "d"]:
            if qk in st.query_params:
                del st.query_params[qk]
        return
    encoded = ",".join(
        f"{item['Ticker']}:{item.get('Exchange', 'NSE')}:{item['Shares']:g}:{item['Buy_Price']:g}"
        for item in data
    )
    st.query_params["p"] = encoded
    if "d" not in st.query_params:
        st.query_params["d"] = pd.Timestamp.today().strftime("%Y-%m-%d")

HISTORY_FILE = "nse_price_history.csv"
INTRADAY_FILE = "nse_intraday_history.csv"

def record_daily_nse_snapshot(market_df: pd.DataFrame):
    now_ts = pd.Timestamp.now(tz="Africa/Nairobi").tz_localize(None)
    today_str = now_ts.strftime("%Y-%m-%d")
    hour_bucket = now_ts.strftime("%Y-%m-%d %H:00:00")

    snap = market_df[["Ticker", "Price_num"]].dropna().copy()
    snap["Date"] = today_str
    snap = snap.rename(columns={"Price_num": "Price"})[["Date", "Ticker", "Price"]]

    if os.path.exists(HISTORY_FILE):
        try:
            existing = pd.read_csv(HISTORY_FILE)
            combined = pd.concat([existing, snap], ignore_index=True)
            combined = combined.drop_duplicates(subset=["Date", "Ticker"], keep="last")
            combined.to_csv(HISTORY_FILE, index=False)
        except Exception:
            snap.to_csv(HISTORY_FILE, index=False)
    else:
        snap.to_csv(HISTORY_FILE, index=False)

    # Record hourly intraday ticks for 1D chart resolution
    intra_snap = market_df[["Ticker", "Price_num"]].dropna().copy()
    intra_snap["Timestamp"] = hour_bucket
    intra_snap = intra_snap.rename(columns={"Price_num": "Price"})[["Timestamp", "Ticker", "Price"]]
    if os.path.exists(INTRADAY_FILE):
        try:
            ex_i = pd.read_csv(INTRADAY_FILE)
            comb_i = pd.concat([ex_i, intra_snap], ignore_index=True).drop_duplicates(subset=["Timestamp", "Ticker"], keep="last")
            # Keep last 7 days of hourly intraday ticks
            cutoff_i = (now_ts - pd.Timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
            comb_i = comb_i[comb_i["Timestamp"] >= cutoff_i]
            comb_i.to_csv(INTRADAY_FILE, index=False)
            return
        except Exception:
            pass
    intra_snap.to_csv(INTRADAY_FILE, index=False)

def build_stock_history(ticker: str, current_price: float, change_str: str, ytd_pct: float, live_metrics: dict) -> pd.DataFrame:
    if not current_price or current_price <= 0:
        return pd.DataFrame(columns=["Date", "Price"])

    today = pd.Timestamp.today().normalize()
    points = [{"Date": today, "Price": round(float(current_price), 2)}]

    # 1. Add real recorded daily snapshots from nse_price_history.csv
    if os.path.exists(HISTORY_FILE):
        try:
            hist_csv = pd.read_csv(HISTORY_FILE)
            sub = hist_csv[hist_csv["Ticker"] == ticker.upper()].copy()
            for _, r in sub.iterrows():
                dt = pd.to_datetime(r["Date"], errors="coerce")
                pr = float(r["Price"])
                if pd.notnull(dt) and pr > 0:
                    points.append({"Date": dt.normalize(), "Price": round(pr, 2)})
        except Exception:
            pass

    # 2. Add exact verified anchor prices back-calculated from live Change %, 1W, 1M, 3M, 6M, YTD, and 1Y
    def _parse_pct(val):
        if val is None or (isinstance(val, float) and pd.isna(val)):
            return None
        m = re.search(r"[-+]?\d*\.?\d+", str(val).replace(",", ""))
        return float(m.group()) if m else None

    chg_pct = _parse_pct(change_str)
    if chg_pct is not None and (1 + chg_pct / 100) > 0:
        prev_close = current_price / (1 + chg_pct / 100)
        points.append({"Date": today - pd.Timedelta(days=1), "Price": round(prev_close, 2)})

    for key_set, offset in [
        ({"1W", "1WK", "1W CHANGE"}, pd.Timedelta(days=7)),
        ({"1M", "1MO", "1M CHANGE"}, pd.DateOffset(months=1)),
        ({"3M", "3MO", "3M CHANGE"}, pd.DateOffset(months=3)),
        ({"6M", "6MO", "6M CHANGE"}, pd.DateOffset(months=6)),
    ]:
        raw_v = next((v for k, v in live_metrics.items() if k.strip().upper() in key_set), None)
        pct_v = _parse_pct(raw_v)
        if pct_v is not None and (1 + pct_v / 100) > 0:
            points.append({"Date": today - offset, "Price": round(current_price / (1 + pct_v / 100), 2)})

    if ytd_pct is not None and pd.notnull(ytd_pct) and (1 + float(ytd_pct) / 100) > 0:
        jan1 = pd.Timestamp(year=today.year, month=1, day=1)
        points.append({"Date": jan1, "Price": round(current_price / (1 + float(ytd_pct) / 100), 2)})

    one_y_raw = next((v for k, v in live_metrics.items() if k.strip().upper() in {"1Y", "1YR", "1 YEAR CHANGE", "1Y CHANGE"}), None)
    one_y_pct = _parse_pct(one_y_raw)
    if one_y_pct is not None and (1 + one_y_pct / 100) > 0:
        points.append({"Date": today - pd.DateOffset(years=1), "Price": round(current_price / (1 + one_y_pct / 100), 2)})

    out = pd.DataFrame(points).sort_values("Date").drop_duplicates("Date", keep="last")
    return out

@st.cache_data(ttl=1800, show_spinner=False)
def load_global_history(ticker: str, tf_label: str) -> pd.DataFrame:
    period_map = {
        "1D": ("5d", "15m"),
        "5D": ("5d", "1h"),
        "1M": ("1mo", "1d"),
        "6M": ("6mo", "1d"),
        "YTD": ("ytd", "1d"),
        "1Y": ("1y", "1d"),
        "5Y": ("5y", "1d"),
        "Max": ("max", "1d"),
    }
    period, interval = period_map.get(tf_label, ("1y", "1d"))
    try:
        hist = yf.Ticker(ticker).history(period=period, interval=interval)
        if not hist.empty:
            hist = hist.reset_index()
            date_col = "Datetime" if "Datetime" in hist.columns else "Date"
            out = hist[[date_col, "Close"]].rename(columns={date_col: "Date", "Close": "Price"}).dropna()
            if tf_label == "1D" and not out.empty:
                latest_day = pd.to_datetime(out["Date"]).dt.date.max()
                day_slice = out[pd.to_datetime(out["Date"]).dt.date == latest_day]
                if len(day_slice) >= 2:
                    return day_slice
            return out
    except Exception:
        pass
    return pd.DataFrame(columns=["Date", "Price"])

def filter_history_by_timeframe(full_df: pd.DataFrame, tf_label: str) -> pd.DataFrame:
    if full_df.empty:
        return full_df
    df_c = full_df.copy()
    df_c["Date"] = pd.to_datetime(df_c["Date"], errors="coerce")
    df_c = df_c.dropna(subset=["Date"]).sort_values("Date")
    if df_c.empty:
        return df_c

    latest_date = pd.Timestamp(df_c["Date"].max())
    cutoffs = {
        "1D": latest_date - pd.Timedelta(days=1),
        "1M": latest_date - pd.DateOffset(months=1),
        "3M": latest_date - pd.DateOffset(months=3),
        "6M": latest_date - pd.DateOffset(months=6),
        "YTD": pd.Timestamp(year=latest_date.year, month=1, day=1),
        "1Y": latest_date - pd.DateOffset(years=1),
    }

    if tf_label in cutoffs:
        sliced = df_c[df_c["Date"] >= pd.Timestamp(cutoffs[tf_label])]
        return sliced if len(sliced) >= 2 else df_c.tail(2)
    return df_c

@st.cache_data(ttl=3600, show_spinner=False)
def load_af_company_profile(ticker: str, sa_quote_slug: str = "nase"):
    t_slug = "carb" if ticker.upper() == "CRBC" else ticker.strip().lower()
    t_upper = ticker.strip().upper()
    low_52, high_52 = None, None
    div_hist_df = pd.DataFrame()
    session = get_http_session()

    # 1. StockAnalysis NSE Dividend History (/quote/nase/{TICKER}/dividend/)
    try:
        sa_resp = session.get(f"https://stockanalysis.com/quote/{sa_quote_slug}/{t_upper}/dividend/", timeout=8)
        sa_resp.raise_for_status()
        sa_tables = pd.read_html(StringIO(sa_resp.text), flavor="bs4")
        for t in sa_tables:
            cols_lower = [str(c).lower().strip() for c in t.columns]
            if any("ex-dividend" in c or "pay date" in c or "record date" in c or "amount" in c for c in cols_lower):
                clean_t = t.dropna(how="all").copy()
                if not clean_t.empty:
                    div_hist_df = clean_t
                    break
    except Exception:
        pass

    # 2. African Financials Company Page (52-Week High & Low Range for Chart Overlay)
    try:
        resp = session.get(f"https://africanfinancials.com/{t_slug}/", timeout=8)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        for li in soup.select("li"):
            txt = li.get_text(" ", strip=True)
            if "52 week range" in txt.lower():
                nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", txt)]
                range_nums = [n for n in nums if n != 52.0]
                if len(range_nums) >= 2:
                    low_52, high_52 = min(range_nums), max(range_nums)
                break
    except Exception:
        pass

    return low_52, high_52, div_hist_df

try:
    loader_box = st.empty()
    loader_box.markdown(f"""
    <div style="padding: 18px; border-radius: 12px; background: rgba(255,255,255,0.10); border: 1px solid rgba(255,255,255,0.2); color: #FFFFFF; margin-bottom: 18px;">
        <div style="font-weight: 600; font-size: 1.05rem; margin-bottom: 6px;">⏳ Syncing Live {selected_ex_label} Feed...</div>
        <div style="color: #CBD5E1; font-size: 0.9rem;">Pulling real-time {curr} share prices, YTD returns & valuation multiples</div>
    </div>
    """, unsafe_allow_html=True)

    try:
        if ex_code == "NSE":
            df = load_market_table()
            df["Currency"] = "KES"
            record_daily_nse_snapshot(df)
        elif ex_code == "GLOBAL":
            df = load_global_market(tuple(global_selected_labels))
        else:
            df = load_african_exchange(
                active_ex["af_url"],
                active_ex["af_prefix"],
                curr,
                ex_code,
                active_ex.get("sa_list", "")
            )

    except Exception as fetch_err:
        if ex_code == "NSE" and os.path.exists("nse_snapshot_backup.csv"):
            st.warning(f"Live connection timed out ({fetch_err}). Showing last saved snapshot.")
            df = pd.read_csv("nse_snapshot_backup.csv")
            df["Currency"] = "KES"
        else:
            loader_box.empty()
            raise fetch_err

    loader_box.empty()

    if "market_cache" not in st.session_state:
        st.session_state["market_cache"] = {}
    for _, m_row in df.iterrows():
        key_id = f"{ex_code}:{m_row['Ticker']}"
        st.session_state["market_cache"][key_id] = {
            "Full Name": m_row.get("Full Name", m_row["Ticker"]),
            "Sector": m_row.get("Sector", "Other"),
            "Currency": m_row.get("Currency", curr),
            "Price_num": float(m_row["Price_num"]) if pd.notnull(m_row.get("Price_num")) else None,
            "Change": m_row.get("Change", "0"),
            "Dividend": float(m_row["Dividend"]) if "Dividend" in m_row and pd.notnull(m_row.get("Dividend")) else 0.0,
        }


    # ==========================================
    # SECTION A: MARKET MOVERS CHART & STOCK DEEP-DIVE
    # ==========================================
    st.subheader(f"{ex_code} Year-to-Date (YTD %) Market Movers")

    df["YTD (%)"] = pd.to_numeric(df["YTD (%)"], errors="coerce")
    ytd_df = df.dropna(subset=["YTD (%)"]).copy()
    if not ytd_df.empty:
        top_gainers = ytd_df.nlargest(10, "YTD (%)")
        top_losers = ytd_df.nsmallest(5, "YTD (%)")
        movers_df = (
            pd.concat([top_gainers, top_losers])
            .drop_duplicates(subset=["Ticker"])
            .sort_values("YTD (%)", ascending=True)
        )
        movers_df["Label"] = movers_df["Ticker"]
        movers_df["Direction"] = movers_df["YTD (%)"].apply(lambda x: "Gainer" if x >= 0 else "Loser")

        fig_movers = px.bar(
            movers_df,
            x="YTD (%)",
            y="Label",
            orientation="h",
            color="Direction",
            color_discrete_map={"Gainer": "#059669", "Loser": "#DC2626"},
            text="YTD (%)",
            hover_data={"Full Name": True, "Price_num": ":.2f", "Label": False, "Direction": False},
            title="Top 10 Gainers & Top 5 Losers (YTD %)"
        )
        fig_movers.update_traces(
            texttemplate="%{text:+.1f}%",
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y} — %{customdata[0]}</b><br>YTD Return: %{x:+.2f}%<br>Price: %{customdata[1]:,.2f}<extra></extra>"
        )
        fig_movers.add_vline(x=0, line_width=1.5, line_color="#1E3A8A")
        min_val = movers_df["YTD (%)"].min()
        max_val = movers_df["YTD (%)"].max()
        pad_left = min(min_val * 1.45, -max_val * 0.28, -60)
        pad_right = max_val * 1.32

        fig_movers.update_layout(
            template="plotly_white",
            showlegend=False,
            autosize=True,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", size=11),
            title=dict(text="Top 10 Gainers & Top 5 Losers (YTD %)", font=dict(color="#0F172A", size=14), x=0.02),
            xaxis=dict(
                range=[pad_left, pad_right],
                title=dict(text="YTD Return (%)", font=dict(color="#0F172A", size=11)),
                tickfont=dict(color="#0F172A", size=10)
            ),
            yaxis=dict(
                title="",
                automargin=True,
                tickfont=dict(color="#0F172A", size=11)
            ),
            height=480,
            margin=dict(l=12, r=48, t=55, b=35)
        )
        st.plotly_chart(
            fig_movers,
            width="stretch",
            config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False}
        )

    st.divider()

    for vk in ["_tbl_v_t5", "_tbl_v_port", "_tbl_v_scr"]:
        if vk not in st.session_state:
            st.session_state[vk] = 0

    # Single-Stock Selector & Open Metrics Table Below the Chart
    st.markdown("<div id='single-stock-metrics-anchor'></div>", unsafe_allow_html=True)
    st.subheader("Single-Stock Fundamentals & Metrics")
    ticker_options = df["Ticker"].tolist()
    default_idx = ticker_options.index("NSE") if "NSE" in ticker_options else 0

    if "_pending_ticker" in st.session_state:
        pend_t = st.session_state.pop("_pending_ticker")
        st.session_state.pop("_pending_cross_stock", None)
        if pend_t in ticker_options:
            st.session_state["single_stock_sel"] = pend_t
            components.html(
                "<script>window.parent.document.getElementById('single-stock-metrics-anchor')?.scrollIntoView({behavior:'smooth'});</script>",
                height=0
            )

    if "single_stock_sel" not in st.session_state or st.session_state["single_stock_sel"] not in ticker_options:
        st.session_state["single_stock_sel"] = ticker_options[default_idx] if ticker_options else None

    cross_stock = st.session_state.get("_pending_cross_stock")
    display_ticker_options = list(ticker_options)
    cross_label_map = {}

    if cross_stock:
        c_ex_code, c_ticker = cross_stock
        c_ex_obj = next((v for v in EXCHANGES.values() if v["code"] == c_ex_code), active_ex)
        c_df = (
            load_market_table().assign(Currency="KES") if c_ex_code == "NSE"
            else (load_global_universe() if c_ex_code == "GLOBAL"
                  else load_african_exchange(c_ex_obj["af_url"], c_ex_obj["af_prefix"], c_ex_obj["currency"], c_ex_code, c_ex_obj.get("sa_list", "")))
        )
        match_c = c_df[c_df["Ticker"] == c_ticker] if not c_df.empty else pd.DataFrame()
        if not match_c.empty:
            c_row = match_c.iloc[0]
            cross_key = f"{c_ex_code}:{c_ticker}"
            cross_label_map[cross_key] = f"{c_ticker} — {c_row['Full Name']} ({c_ex_code} Portfolio)"
            display_ticker_options = [cross_key] + display_ticker_options
            st.session_state["single_stock_sel"] = cross_key
            selected_ticker = c_ticker
            stock_row = c_row
            inspect_ex_code = c_ex_code
            inspect_ex_obj = c_ex_obj
            stock_curr = stock_row["Currency"] if "Currency" in stock_row and pd.notnull(stock_row["Currency"]) else c_ex_obj["currency"]
        else:
            st.session_state.pop("_pending_cross_stock", None)
            cross_stock = None

    def _on_single_stock_change():
        val = st.session_state.get("single_stock_sel", "")
        if ":" not in str(val):
            st.session_state.pop("_pending_cross_stock", None)

    col_sel, col_hint = st.columns([1.4, 1.6])
    with col_sel:
        picked_opt = st.selectbox(
            "Inspect Stock Fundamentals:",
            options=display_ticker_options,
            key="single_stock_sel",
            on_change=_on_single_stock_change,
            format_func=lambda t: cross_label_map[t] if t in cross_label_map else f"{t} — {df.loc[df['Ticker'] == t, 'Full Name'].values[0]}"
        )
    with col_hint:
        st.markdown("<div style='height: 31px;'></div>", unsafe_allow_html=True)
        if cross_stock:
            if st.button(f"✕ Back to {ex_code} Stocks", key="clear_cross_stock_btn"):
                st.session_state.pop("_pending_cross_stock", None)
                st.session_state["single_stock_sel"] = ticker_options[default_idx] if ticker_options else None
                st.rerun()
        else:
            st.caption("💡 Tip: Click any row in Top 5, Portfolio, or Screener below to inspect it here.")

    if not cross_stock:
        selected_ticker = picked_opt
        stock_row = df[df["Ticker"] == selected_ticker].iloc[0]
        inspect_ex_code = ex_code
        inspect_ex_obj = active_ex
        stock_curr = stock_row["Currency"] if "Currency" in stock_row and pd.notnull(stock_row["Currency"]) else curr

    afx_slug_active = "nse" if inspect_ex_code == "NSE" else AFX_EXCHANGE_SLUGS.get(inspect_ex_code, "")
    if afx_slug_active:
        live_metrics, _ = load_stock_details(selected_ticker, afx_slug_active)
    else:
        live_metrics = {}

    # Fallback / Enrichment from StockAnalysis Quote Overview (/quote/{sa_quote}/{TICKER}/)
    if not live_metrics and inspect_ex_obj.get("sa_quote"):
        try:
            sa_q_url = f"https://stockanalysis.com/quote/{inspect_ex_obj['sa_quote']}/{selected_ticker.upper()}/"
            sa_q_resp = get_http_session().get(sa_q_url, headers={"Referer": "https://stockanalysis.com"}, timeout=10)
            if sa_q_resp.status_code == 200:
                sa_soup = BeautifulSoup(sa_q_resp.text, "lxml")
                for tr in sa_soup.select("table tr"):
                    cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
                    if len(cells) >= 2 and cells[0] and cells[1]:
                        live_metrics[cells[0]] = cells[1]
                    if len(cells) >= 4 and cells[2] and cells[3]:
                        live_metrics[cells[2]] = cells[3]
                for dt in sa_soup.select("dt"):
                    dd = dt.find_next_sibling("dd")
                    if dd:
                        k_s, v_s = dt.get_text(" ", strip=True), dd.get_text(" ", strip=True)
                        if k_s and v_s:
                            live_metrics[k_s] = v_s
        except Exception:
            pass
    # Secondary fallback from African Financials company page (bypasses StockAnalysis exchange restrictions on NSE, USE, DSE, etc.)
    if (not live_metrics or "1 Year change" not in live_metrics) and inspect_ex_obj.get("af_prefix"):
        try:
            t_slug = "carb" if selected_ticker.upper() == "CRBC" else selected_ticker.strip().lower()
            af_c_url = f"https://africanfinancials.com/company/{inspect_ex_obj['af_prefix']}-{t_slug}/"
            af_resp = get_http_session().get(af_c_url, timeout=8)
            if af_resp.status_code == 200:
                af_soup = BeautifulSoup(af_resp.text, "lxml")
                for el in af_soup.select("li, tr, div"):
                    txt = el.get_text(" ", strip=True)
                    if len(txt) > 120:
                        continue
                    for label in ["Market Cap", "52 week range", "1 Year change", "Today's volume", "P/E", "EPS", "Dividend per share"]:
                        if txt.lower().startswith(label.lower()) and label not in live_metrics:
                            val_part = txt[len(label):].strip(" :")
                            if val_part and len(val_part) > 1:
                                live_metrics[label] = val_part
        except Exception:
            pass

    if inspect_ex_code == "GLOBAL":
        live_metrics = {}
        try:
            g_info = yf.Ticker(selected_ticker).info or {}
            if g_info.get("sector"):
                live_metrics["Sector"] = g_info["sector"]
            if g_info.get("industry"):
                live_metrics["Industry"] = g_info["industry"]
            if g_info.get("marketCap"):
                live_metrics["Market Cap"] = f"{stock_curr} {g_info['marketCap']:,.0f}"
            if g_info.get("fiftyTwoWeekHigh"):
                live_metrics["52-Week High"] = f"{stock_curr} {g_info['fiftyTwoWeekHigh']:,.2f}"
            if g_info.get("fiftyTwoWeekLow"):
                live_metrics["52-Week Low"] = f"{stock_curr} {g_info['fiftyTwoWeekLow']:,.2f}"
            if g_info.get("trailingEps"):
                live_metrics["EPS"] = f"{g_info['trailingEps']:.2f}"
            if g_info.get("forwardPE"):
                live_metrics["Forward P/E"] = f"{g_info['forwardPE']:.2f}x"
            if g_info.get("dividendRate"):
                live_metrics["Annual Dividend"] = f"{stock_curr} {g_info['dividendRate']:.2f}"
            if g_info.get("beta"):
                live_metrics["Beta"] = f"{g_info['beta']:.2f}"
        except Exception:
            pass
    def _clean_base_val(raw_str):
        if not raw_str:
            return None
        return re.split(r"\s+", str(raw_str).strip())[0]

    def _fmt_mcap(raw_mcap: str, curr_code: str) -> str:
        if not raw_mcap:
            return None
        s = str(raw_mcap).strip()
        # Strip any parenthesized currency prefix like "(NGN) 4.9B" -> "4.9B"
        s_clean = re.sub(r"^\([A-Z]{2,4}\)\s*", "", s).strip()
        # Format raw integer Market Cap from yfinance (e.g. "USD 3,450,000,000,000" -> "USD 3.45T")
        m_num = re.search(r"([A-Z]{3})?\s*([\d,]{7,})", s_clean)
        if m_num:
            c_pfx = m_num.group(1) or curr_code
            val = float(m_num.group(2).replace(",", ""))
            if val >= 1e12:
                return f"{c_pfx} {val / 1e12:.2f}T"
            if val >= 1e9:
                return f"{c_pfx} {val / 1e9:.2f}B"
            if val >= 1e6:
                return f"{c_pfx} {val / 1e6:.2f}M"
        # Otherwise clean StockAnalysis / AF string (e.g. "139.05B (+92.1%)" or "4.9B" -> "NGN 4.9B")
        base_tok = re.split(r"\s+", s_clean)[0]
        return base_tok if curr_code in base_tok else f"{curr_code} {base_tok}"

    afx_mcap_raw = next((v for k, v in live_metrics.items() if "market cap" in k.lower() or "capitalization" in k.lower()), None)
    afx_pe = _clean_base_val(next((v for k, v in live_metrics.items() if k.rstrip(":").strip().lower() in {"p/e", "pe", "pe ratio", "p/e ratio"}), None))
    clean_mcap = _fmt_mcap(afx_mcap_raw, stock_curr)

    price_unit_lbl = "USc" if inspect_ex_code == "VFEX" else stock_curr
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric(
        label=f"{selected_ticker} Price",
        value=f"{price_unit_lbl} {stock_row['Price_num']:,.2f}" if pd.notnull(stock_row["Price_num"]) else "N/A",
        delta=str(stock_row["Change"]) if "Change" in stock_row and stock_row["Change"] else None
    )
    m2.metric("P/E Ratio", f"{stock_row['P/E']:.2f}x" if pd.notnull(stock_row["P/E"]) else (afx_pe if afx_pe else "N/A"))
    m3.metric("P/B Ratio", f"{stock_row['P/B']:.2f}x" if pd.notnull(stock_row["P/B"]) else "N/A")
    m4.metric("YTD Return", f"{stock_row['YTD (%)']:+.2f}%" if pd.notnull(stock_row["YTD (%)"]) else "N/A")

    if clean_mcap:
        m5.metric("Market Cap", clean_mcap)
    elif pd.notnull(stock_row.get("Div Yield (%)")) and stock_row["Div Yield (%)"] > 0:
        m5.metric("Div Yield", f"{stock_row['Div Yield (%)']:.2f}%")
    else:
        m5.metric("Market Cap", "N/A")
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    if inspect_ex_code == "GLOBAL":
        PERIOD_MAP = {"1D": "1D", "5D": "5D", "1M": "1M", "6M": "6M", "YTD": "YTD", "1Y": "1Y", "5Y": "5Y", "Max": "Max"}
        default_idx = 5
    else:
        PERIOD_MAP = {"1D": "1D", "1M": "1M", "3M": "3M", "6M": "6M", "YTD": "YTD", "1Y": "1Y", "All Recorded": "Max"}
        default_idx = 5

    tf_choice = st.radio(
        "Historical Chart Timeframe:",
        options=list(PERIOD_MAP.keys()),
        index=default_idx,
        horizontal=True,
        key="single_stock_tf"
    )

    cur_p = float(stock_row["Price_num"]) if pd.notnull(stock_row["Price_num"]) else None
    low_52, high_52, div_hist_df = None, None, pd.DataFrame()

    if inspect_ex_code == "GLOBAL":
        hist_df = load_global_history(selected_ticker, PERIOD_MAP[tf_choice])
    else:
        full_hist_df = build_stock_history(
            selected_ticker,
            cur_p,
            stock_row.get("Change", ""),
            stock_row.get("YTD (%)"),
            live_metrics
        )
        hist_df = filter_history_by_timeframe(full_hist_df, PERIOD_MAP[tf_choice])

        # If 1D is selected, overlay hourly intraday ticks recorded in nse_intraday_history.csv
        if PERIOD_MAP[tf_choice] == "1D" and os.path.exists(INTRADAY_FILE):
            try:
                idf = pd.read_csv(INTRADAY_FILE)
                sub_i = idf[idf["Ticker"] == selected_ticker.upper()].copy()
                if not sub_i.empty:
                    sub_i["Date"] = pd.to_datetime(sub_i["Timestamp"], errors="coerce")
                    sub_i = sub_i.dropna(subset=["Date"]).sort_values("Date")
                    latest_d = sub_i["Date"].dt.date.max()
                    today_ticks = sub_i[sub_i["Date"].dt.date == latest_d][["Date", "Price"]]
                    if len(today_ticks) >= 2:
                        hist_df = today_ticks
            except Exception:
                pass
        if inspect_ex_obj.get("sa_quote"):
            low_52, high_52, div_hist_df = load_af_company_profile(selected_ticker, inspect_ex_obj["sa_quote"])

    if not hist_df.empty:
        start_p = float(hist_df["Price"].iloc[0])
        end_p = float(hist_df["Price"].iloc[-1])
        pct_chg = ((end_p - start_p) / start_p) * 100 if start_p > 0 else 0.0
        line_color = "#059669" if pct_chg >= 0 else "#DC2626"
        fill_color = "rgba(5, 150, 105, 0.14)" if pct_chg >= 0 else "rgba(220, 38, 38, 0.14)"

        fig_hist = px.area(
            hist_df,
            x="Date",
            y="Price",
            title=f"{selected_ticker} — {tf_choice} Trend ({pct_chg:+.2f}%)",
            labels={"Price": f"Price ({stock_curr})", "Date": ""}
        )
        hover_fmt_str = "%b %d, %Y %H:%M" if tf_choice == "1D" else "%b %d, %Y"
        fig_hist.update_traces(
            line=dict(color=line_color, width=2.5),
            fillcolor=fill_color,
            hovertemplate=f"<b>%{{x|{hover_fmt_str}}}</b><br>Price: {stock_curr} %{{y:,.2f}}<extra></extra>"
        )
        fig_hist.update_layout(
            template="plotly_white",
            autosize=True,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font=dict(color="#0F172A", size=11),
            title=dict(font=dict(color="#0F172A", size=14), x=0.02),
            xaxis=dict(tickfont=dict(color="#0F172A", size=10)),
            yaxis=dict(tickprefix=f"{stock_curr} ", tickfont=dict(color="#0F172A", size=10)),
            height=340,
            margin=dict(l=14, r=18, t=52, b=20)
        )

        if high_52 is not None:
            fig_hist.add_hline(
                y=high_52,
                line_dash="dash",
                line_color="#059669",
                annotation_text=f"52W High: {stock_curr} {high_52:,.2f}",
                annotation_position="top left",
            )
        if low_52 is not None:
            fig_hist.add_hline(
                y=low_52,
                line_dash="dash",
                line_color="#DC2626",
                annotation_text=f"52W Low: {stock_curr} {low_52:,.2f}",
                annotation_position="bottom left",
            )

        st.plotly_chart(
            fig_hist,
            width="stretch",
            config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False}
        )
    else:
        horizon_order = ["1W", "1M", "3M", "6M", "6MO", "YTD", "1Y", "1YR"]
        horizon_points = []
        for h_key in horizon_order:
            match_val = next((v for k, v in live_metrics.items() if k.strip().upper() == h_key), None)
            if match_val:
                num_m = re.search(r"[-+]?\d*\.?\d+", str(match_val).replace(",", ""))
                if num_m:
                    horizon_points.append({"Horizon": h_key, "Return (%)": float(num_m.group())})

        if horizon_points:
            h_df = pd.DataFrame(horizon_points)
            fig_fb = px.bar(
                h_df,
                x="Horizon",
                y="Return (%)",
                text="Return (%)",
                title=f"{stock_row['Full Name']} ({selected_ticker}) — Multi-Horizon Returns (AFX Live)",
                color=h_df["Return (%)"].apply(lambda x: "Positive" if x >= 0 else "Negative"),
                color_discrete_map={"Positive": "#059669", "Negative": "#DC2626"}
            )
            fig_fb.update_traces(texttemplate="%{text:+.2f}%", textposition="outside")
            fig_fb.update_layout(
                template="plotly_white",
                showlegend=False,
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(color="#0F172A"),
                title=dict(font=dict(color="#0F172A", size=15)),
                height=340,
                margin=dict(l=20, r=25, t=50, b=25)
            )
            st.plotly_chart(
                fig_fb,
                width="stretch",
                config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False}
            )
        else:
            st.info(f"Historical price series is not indexed for {selected_ticker}—see live metrics below.")
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    synced_metrics = dict(live_metrics)
    if pd.notnull(stock_row.get("EPS")):
        for k in list(synced_metrics.keys()):
            kl = k.rstrip(":").strip().lower()
            if kl in {"eps", "earnings per share"}:
                old_tail = re.search(r"([+-]\d[\d,.]*%)", str(synced_metrics[k]))
                synced_metrics[k] = f"{stock_row['EPS']:.2f}" + (f" {old_tail.group(1)}" if old_tail else "")
    if pd.notnull(stock_row.get("P/E")):
        for k in list(synced_metrics.keys()):
            kl = k.rstrip(":").strip().lower()
            if kl in {"pe", "p/e", "pe ratio", "p/e ratio"} or ("price" in kl and "earning" in kl):
                synced_metrics[k] = f"{stock_row['P/E']:.2f}x"

    def _style_metric_html(metric_key: str, val) -> str:
        s = str(val).strip()
        # Style standalone percentage rows (e.g. YTD, 6MO, 1YR, Change)
        if metric_key.strip().upper() in {"YTD", "6MO", "1YR", "1W", "1M", "3M", "6M", "1Y", "CHANGE", "% CHANGE"}:
            m_p = re.search(r"([+-]?\d[\d,.]*%)", s)
            if m_p:
                num_v = float(m_p.group(1).replace("%", "").replace("+", "").replace(",", ""))
                clr = "#059669" if num_v > 0 else ("#DC2626" if num_v < 0 else "#0F172A")
                return f"<span style='color:{clr}; font-weight:600;'>{s}</span>"
        # Style trailing YoY growth or yield in smaller colored brackets: 139.05B (+92.1%)
        m = re.match(r"^(.+?)\s+\(?([+-]?\d[\d,.]*%)\)?$", s)
        if m:
            base_part, pct_part = m.group(1), m.group(2)
            num_v = float(pct_part.replace("%", "").replace("+", "").replace(",", ""))
            clr = "#059669" if num_v > 0 else ("#DC2626" if num_v < 0 else "#64748B")
            return f"{base_part} <span style='color:{clr}; font-size:0.82rem; font-weight:600;'>({pct_part})</span>"
        return s

    display_metrics = {
        "Ticker": selected_ticker,
        "Company Name": stock_row["Full Name"],
        **synced_metrics
    }
    rows_html = "".join(
        f"<tr style='border-bottom:1px solid #E2E8F0;'>"
        f"<td style='padding:8px 14px; color:#334155; font-weight:500; width:45%;'>{k}</td>"
        f"<td style='padding:8px 14px; color:#0F172A; font-weight:500;'>{_style_metric_html(k, v)}</td>"
        f"</tr>"
        for k, v in display_metrics.items()
    )
    st.markdown(
        f"""
        <div style="background:#FFFFFF; border-radius:10px; overflow:hidden; box-shadow:0 4px 12px rgba(0,0,0,0.18);">
            <table style="width:100%; border-collapse:collapse; font-size:0.9rem;">
                <thead>
                    <tr style="background:#F8FAFC; border-bottom:1px solid #CBD5E1; text-align:left;">
                        <th style="padding:9px 14px; color:#64748B; font-weight:600;">Metric</th>
                        <th style="padding:9px 14px; color:#64748B; font-weight:600;">Value</th>
                    </tr>
                </thead>
                <tbody>{rows_html}</tbody>
            </table>
        </div>
        """,
        unsafe_allow_html=True
    )
    if not div_hist_df.empty:
        st.markdown(
            f"<h4 style='color: #FFFFFF; font-size: 1.15rem; margin-top: 14px; margin-bottom: 8px;'>{stock_row['Full Name']} ({selected_ticker}) — Historical Dividend Declarations</h4>",
            unsafe_allow_html=True
        )
        st.dataframe(
            div_hist_df,
            width="stretch",
            hide_index=True,
            height=(len(div_hist_df) + 1) * 35 + 3,
        )

    else:
        st.caption(f"No historical dividend declarations recorded on StockAnalysis for {selected_ticker}.")

    st.divider()

    # ==========================================
    # TOP 5 LOWEST VALUATION MULTIPLES (P/E & P/B)
    # ==========================================
    st.subheader("Top 5 Lowest Valuation Multiples (Graham P/E × P/B Screen)")
    st.caption(f"Quantitative screen ranking profitable {ex_code} equities with the lowest combined valuation multiples (P/E × P/B Graham multiple). For informational screening only—not investment advice. DYOR before investing.")

    MAX_PE = 10.0
    MAX_PB = 1.0

    # Tier 1: All profitable stocks with BOTH P/E > 0 and P/B > 0 (ranked by P/E * P/B Graham Multiple)
    # Tier 1: All actively traded profitable stocks with BOTH P/E > 0 and P/B > 0
    active_mask = df["Volume_num"].fillna(0) > 0 if "Volume_num" in df.columns else True
    both_df = df[
        active_mask &
        (df["P/E"].notna()) & (df["P/E"] > 0) &
        (df["P/B"].notna()) & (df["P/B"] > 0)
    ].copy()
    if not both_df.empty:
        both_df["Value_Score"] = both_df["P/E"] * both_df["P/B"]
        both_df = both_df.sort_values("Value_Score", ascending=True)

    # Tier 2: Fill remaining spots up to 5 using single-metric stocks (only if P/E <= 10.0 or P/B <= 1.0)
    remaining_needed = max(0, 5 - len(both_df))
    pe_only_df = df[
        (~df["Ticker"].isin(both_df["Ticker"])) &
        (df["P/E"].notna()) & (df["P/E"] > 0) & (df["P/E"] <= MAX_PE)
    ].sort_values("P/E", ascending=True).head(remaining_needed).copy()
    pe_only_df["Value_Score"] = 10000 + pe_only_df["P/E"]

    still_needed = max(0, 5 - len(both_df) - len(pe_only_df))
    used_tickers = set(both_df["Ticker"]).union(set(pe_only_df["Ticker"]))
    pb_only_df = df[
        (~df["Ticker"].isin(used_tickers)) &
        (df["P/B"].notna()) & (df["P/B"] > 0) & (df["P/B"] <= MAX_PB)
    ].sort_values("P/B", ascending=True).head(still_needed).copy()
    pb_only_df["Value_Score"] = 20000 + pb_only_df["P/B"]

    val_candidates = pd.concat([both_df, pe_only_df, pb_only_df], ignore_index=True)

    if not val_candidates.empty:
        top5_val = val_candidates.head(5).copy()
        top5_val.insert(0, "Rank", list(range(1, len(top5_val) + 1)))

        top5_cols = [
            c for c in ["Rank", "Ticker", "Full Name", "Exchange", "Country", "Sector", "Currency", "Price_num", "Change", "P/E", "P/B", "Dividend", "Div Yield (%)", "YTD (%)"]
            if c in top5_val.columns and (c != "Currency" or ex_code == "GLOBAL")
        ]
        clean_t5 = top5_val[top5_cols].astype(object).where(pd.notnull(top5_val[top5_cols]), pd.NA)
        styled_top5 = (
            clean_t5
            .style.map(color_pos_neg, subset=["Change", "YTD (%)"])
            .format(na_rep="—", subset=[c for c in ["P/E", "P/B", "Dividend", "Div Yield (%)"] if c in top5_cols])
        )

        p_fmt_t5 = "%.2f" if ex_code == "GLOBAL" else f"{curr} %.2f"
        ev_t5 = st.dataframe(
            styled_top5,
            width="stretch",
            on_select="rerun",
            selection_mode="single-row",
            key=f"top5_tbl_sel_{st.session_state['_tbl_v_t5']}",
            height=(len(top5_val) + 1) * 35 + 3,
            column_config={
                "_index": None,
                "Price_num": st.column_config.NumberColumn(f"Price ({curr if ex_code != 'GLOBAL' else 'Local'})", format=p_fmt_t5),
                "P/E": st.column_config.NumberColumn("P/E Ratio", format="%.2fx"),
                "P/B": st.column_config.NumberColumn("P/B Ratio", format="%.2fx"),
                "Dividend": st.column_config.NumberColumn(f"Dividend ({curr if ex_code != 'GLOBAL' else 'Local'})", format=p_fmt_t5),
                "Div Yield (%)": st.column_config.NumberColumn("Div Yield", format="%.2f%%"),
                "YTD (%)": st.column_config.NumberColumn("YTD (%)", format="%+.2f%%"),
            },
        )
        t5_rows = ev_t5.selection.rows if ev_t5 and hasattr(ev_t5, "selection") else []
        if t5_rows and t5_rows[0] < len(top5_val) and st.session_state.get("_last_t5_click") != (ex_code, st.session_state["_tbl_v_t5"], t5_rows[0]):
            st.session_state["_last_t5_click"] = (ex_code, st.session_state["_tbl_v_t5"], t5_rows[0])
            st.session_state["_tbl_v_port"] += 1
            st.session_state["_tbl_v_scr"] += 1
            st.session_state["_pending_ticker"] = top5_val.iloc[t5_rows[0]]["Ticker"]
            st.rerun()
    else:
        st.info(f"No {ex_code} equities currently meet the value screening thresholds (P/E ≤ {MAX_PE:.0f}x or P/B ≤ {MAX_PB:.0f}x).")
    st.divider()


    # ==========================================
    # SECTION C: UNIFIED MULTI-EXCHANGE PORTFOLIO TRACKER
    # ==========================================
    p_hdr_col, p_curr_col = st.columns([3.4, 1.0])
    with p_hdr_col:
        st.subheader("Unified Multi-Exchange Portfolio Tracker")
    with p_curr_col:
        disp_curr = st.selectbox(
            "Display Currency:",
            options=["KES", "USD", "ZAR", "NGN", "GHS", "TZS", "UGX", "ZMW", "BWP", "MUR", "MWK", "EGP", "MAD", "ZWG", "GBP", "EUR", "JPY", "CAD"],
            index=0,
            key="port_display_currency"
        )

    _bootstrap_from_browser_storage()
    fx_to_kes = get_fx_rates_to_kes()
    kes_to_disp = 1.0 / fx_to_kes.get(disp_curr, 1.0)

    if not isinstance(st.session_state.get("portfolio"), list):
        st.session_state.portfolio = load_saved_portfolio()
    if "tx_history" not in st.session_state:
        st.session_state["tx_history"] = []
    if "val_history" not in st.session_state:
        st.session_state["val_history"] = []

    def _log_portfolio_tx(
        action: str, ticker: str, exchange: str, country: str, shares: float,
        price: float, curr_c: str, note: str = "",
        buy_cost: float = None, sale_value: float = None, realized_pnl: float = None
    ):
        ts = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state["tx_history"].insert(0, {
            "Timestamp": ts,
            "Action": action,
            "Ticker": ticker,
            "Exchange": exchange,
            "Country": country or "Global",
            "Shares": round(float(shares), 4),
            "Price": round(float(price), 2),
            "Currency": curr_c,
            "Buy Cost": f"{curr_c} {buy_cost:,.2f}" if buy_cost is not None else "—",
            "Sale Value": f"{curr_c} {sale_value:,.2f}" if sale_value is not None else "—",
            "Realized P&L": f"{curr_c} {realized_pnl:+,.2f}" if realized_pnl is not None else "—",
            "Notes": note,
        })

    def _record_portfolio_val_snapshot(total_kes: float, cost_kes: float):
        if total_kes <= 0:
            return
        today_s = pd.Timestamp.today().strftime("%Y-%m-%d")
        start_d = st.query_params.get("d", today_s)
        hist = [x for x in st.session_state["val_history"] if x.get("Date") != today_s]
        if start_d < today_s and not any(x.get("Date") == start_d for x in hist):
            hist.append({
                "Date": start_d,
                "Value_KES": round(float(cost_kes), 2),
                "Cost_KES": round(float(cost_kes), 2),
            })
        hist.append({
            "Date": today_s,
            "Value_KES": round(float(total_kes), 2),
            "Cost_KES": round(float(cost_kes), 2),
        })
        st.session_state["val_history"] = sorted(hist, key=lambda d: d["Date"])

    ex_country_map = {
        "NSE": "Kenya", "NGX": "Nigeria", "GSE": "Ghana",
        "DSE": "Tanzania", "USE": "Uganda", "LUSE": "Zambia",
        "BSE": "Botswana", "SEM": "Mauritius", "MSE": "Malawi",
        "ZSE": "Zimbabwe", "VFEX": "Zimbabwe", "JSE": "South Africa",
        "EGX": "Egypt", "CSE": "Morocco",
        "NASDAQ": "United States", "NYSE": "United States",
        "LSE": "United Kingdom", "XETRA": "Germany",
        "EURONEXT PARIS": "France", "TSE": "Japan", "TSX": "Canada",
    }

    p_col0, p_col1, p_col2, p_col3 = st.columns([0.9, 2.0, 0.9, 1.1])
    with p_col0:
        trade_side = st.selectbox("Order Type:", options=["Buy", "Sell"], key="port_trade_side")
    with p_col1:
        if trade_side == "Sell" and st.session_state.portfolio:
            p_options = [
                f"{item['Ticker']} ({item.get('Exchange', 'NSE')}) — Held: {item['Shares']:g} shares @ {item['Buy_Price']:,.2f}"
                for item in st.session_state.portfolio
            ]
        else:
            p_options = [f"{r['Ticker']} — {r['Full Name']}" for _, r in df.iterrows()]
        p_choice = st.selectbox(f"Select {'Held' if trade_side == 'Sell' else ex_code} Stock:", options=p_options, key="port_stock_sel")
    with p_col2:
        p_shares = st.number_input("Shares:", min_value=0.01, value=100.0, step=10.0, key="port_shares")
    with p_col3:
        port_curr_label = "Local" if ex_code == "GLOBAL" else curr
        if trade_side == "Sell":
            sel_t_sell = p_choice.split(" (")[0].strip()
            sel_ex_sell = p_choice.split(" (")[1].split(")")[0].strip() if " (" in p_choice else ex_code
            held_match = next(
                (i for i in st.session_state.portfolio if i["Ticker"] == sel_t_sell and i.get("Exchange", "NSE") == sel_ex_sell),
                {}
            )
            cache_sell = st.session_state.get("market_cache", {}).get(f"{sel_ex_sell}:{sel_t_sell}", {})
            live_sell_val = float(cache_sell["Price_num"]) if cache_sell.get("Price_num") else float(held_match.get("Last_Price", held_match.get("Buy_Price", 0.0)))
            sell_curr_lbl = held_match.get("Currency", port_curr_label)
            st.number_input(
                f"Sell Price ({sell_curr_lbl} — Live):",
                min_value=0.0,
                value=round(live_sell_val, 2),
                disabled=True,
                help="Sell orders execute automatically at the current live market price.",
                key=f"port_cost_sell_{sel_ex_sell}_{sel_t_sell}"
            )
            p_cost = live_sell_val
        else:
            p_cost = st.number_input(
                f"Buy Price ({port_curr_label}, 0 = Live):",
                min_value=0.0,
                value=0.0,
                step=0.5,
                key="port_cost"
            )

    exec_col, preview_col = st.columns([1.3, 2.7])
    with preview_col:
        if trade_side == "Buy":
            prev_t = p_choice.split(" — ")[0].strip()
            prev_rows = df[df["Ticker"] == prev_t]
            if not prev_rows.empty:
                pr_r = prev_rows.iloc[0]
                pr_live = float(pr_r["Price_num"]) if pd.notnull(pr_r["Price_num"]) else 0.0
                pr_unit = p_cost if p_cost > 0 else pr_live
                pr_curr = pr_r.get("Currency", curr)
                pr_ex = pr_r.get("Exchange", ex_code) if ex_code == "GLOBAL" else ex_code
                pr_fx = fx_to_kes.get(pr_curr, 1.0)
                if pr_ex.upper() == "VFEX" and pr_curr == "USD":
                    pr_fx = pr_fx / 100.0
                est_total_disp = p_shares * pr_unit * pr_fx * kes_to_disp
                pr_unit_lbl = "USc" if pr_ex.upper() == "VFEX" else pr_curr
                st.markdown(
                    f"""
                    <div style="background-color: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.28); padding: 8px 14px; border-radius: 8px; color: #FFFFFF; font-size: 0.92rem;">
                        <strong>Est. Buy Cost:</strong> <span style="color: #34D399; font-weight: 700;">{disp_curr} {est_total_disp:,.2f}</span>
                        <span style="color: #CBD5E1; font-size: 0.84rem;"> &nbsp;({p_shares:g} shares @ {pr_unit_lbl} {pr_unit:,.2f})</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        elif trade_side == "Sell" and st.session_state.portfolio:
            sell_fx = fx_to_kes.get(sell_curr_lbl, 1.0)
            if sel_ex_sell.upper() == "VFEX" and sell_curr_lbl == "USD":
                sell_fx = sell_fx / 100.0
            held_sh_avail = float(held_match.get("Shares", p_shares))
            eff_sell_sh = min(float(p_shares), held_sh_avail)
            avg_buy_p = float(held_match.get("Buy_Price", p_cost))

            est_buy_cost_disp = eff_sell_sh * avg_buy_p * sell_fx * kes_to_disp
            est_sale_val_disp = eff_sell_sh * p_cost * sell_fx * kes_to_disp
            est_pnl_disp = est_sale_val_disp - est_buy_cost_disp
            est_pnl_pct = ((p_cost - avg_buy_p) / avg_buy_p * 100) if avg_buy_p > 0 else 0.0
            pnl_clr = "#34D399" if est_pnl_disp >= 0 else "#F87171"

            st.markdown(
                f"""
                <div style="background-color: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.28); padding: 8px 14px; border-radius: 8px; color: #FFFFFF; font-size: 0.90rem;">
                    <strong>Sale Value:</strong> <span style="color: #FBBF24; font-weight: 700;">{disp_curr} {est_sale_val_disp:,.2f}</span>
                    &nbsp;|&nbsp;
                    <strong>Buy Cost:</strong> <span style="color: #E2E8F0; font-weight: 600;">{disp_curr} {est_buy_cost_disp:,.2f}</span>
                    &nbsp;|&nbsp;
                    <strong>Est. P&amp;L:</strong> <span style="color: {pnl_clr}; font-weight: 700;">{disp_curr} {est_pnl_disp:+,.2f} ({est_pnl_pct:+.2f}%)</span>
                </div>
                """,
                unsafe_allow_html=True
            )

    btn_label = "🟢 Execute Buy Order" if trade_side == "Buy" else "🔴 Execute Sell Order"
    with exec_col:
        exec_clicked = st.button(btn_label, key="port_add_btn", width="stretch")

    if exec_clicked:
        st.session_state["_prev_portfolio"] = [dict(x) for x in st.session_state.portfolio]

        if trade_side == "Buy":
            chosen_t = p_choice.split(" — ")[0].strip()
            row_match = df[df["Ticker"] == chosen_t].iloc[0]
            live_p = float(row_match["Price_num"])
            exec_price = p_cost if p_cost > 0 else live_p
            target_ex = row_match.get("Exchange", ex_code) if ex_code == "GLOBAL" else ex_code
            target_country = row_match.get("Country", "Global") if ex_code == "GLOBAL" else ex_country_map.get(ex_code, ex_code)
            target_curr = row_match.get("Currency", curr)

            existing = next((item for item in st.session_state.portfolio if item["Ticker"] == chosen_t and item.get("Exchange", "NSE") == target_ex), None)
            if existing:
                old_sh, old_bp = float(existing["Shares"]), float(existing["Buy_Price"])
                tot_sh = old_sh + p_shares
                w_avg = ((old_sh * old_bp) + (p_shares * exec_price)) / tot_sh
                existing["Shares"] = round(tot_sh, 4)
                existing["Buy_Price"] = round(w_avg, 4)
                existing["Last_Price"] = live_p
                _log_portfolio_tx("BUY (ADD)", chosen_t, target_ex, target_country, p_shares, exec_price, target_curr, f"New total: {tot_sh:g} shares @ avg {w_avg:,.2f}", buy_cost=p_shares * exec_price)
            else:
                st.session_state.portfolio.append({
                    "Ticker": chosen_t, "Exchange": target_ex, "Country": target_country,
                    "Full Name": row_match.get("Full Name", chosen_t), "Sector": row_match.get("Sector", "Other"),
                    "Currency": target_curr, "Shares": round(p_shares, 4), "Buy_Price": round(exec_price, 4),
                    "Last_Price": live_p, "Buy_Date": pd.Timestamp.today().strftime("%Y-%m-%d"),
                })
                _log_portfolio_tx("BUY (NEW)", chosen_t, target_ex, target_country, p_shares, exec_price, target_curr, "Opened new position", buy_cost=p_shares * exec_price)
            save_portfolio(st.session_state.portfolio)
            st.rerun()

        elif trade_side == "Sell" and st.session_state.portfolio:
            chosen_t = p_choice.split(" (")[0].strip()
            chosen_ex_part = p_choice.split(" (")[1].split(")")[0].strip() if " (" in p_choice else ex_code
            existing = next((item for item in st.session_state.portfolio if item["Ticker"] == chosen_t and item.get("Exchange", "NSE") == chosen_ex_part), None)
            if existing:
                old_sh = float(existing["Shares"])
                sell_sh = min(float(p_shares), old_sh)
                live_hit = st.session_state.get("market_cache", {}).get(f"{chosen_ex_part}:{chosen_t}", {})
                exec_price = float(live_hit["Price_num"]) if live_hit.get("Price_num") else float(existing.get("Last_Price", existing["Buy_Price"]))
                buy_cost_total = float(existing["Buy_Price"]) * sell_sh
                sale_val_total = exec_price * sell_sh
                realized_pnl = sale_val_total - buy_cost_total
                rem_sh = round(old_sh - sell_sh, 4)
                tx_country = existing.get("Country") or ex_country_map.get(chosen_ex_part.upper(), chosen_ex_part)
                if rem_sh <= 0:
                    st.session_state.portfolio = [i for i in st.session_state.portfolio if not (i["Ticker"] == chosen_t and i.get("Exchange", "NSE") == chosen_ex_part)]
                    note_s = f"Closed position @ avg buy {existing['Buy_Price']:,.2f}"
                else:
                    existing["Shares"] = rem_sh
                    existing["Last_Price"] = exec_price
                    note_s = f"Remaining: {rem_sh:g} shares @ avg buy {existing['Buy_Price']:,.2f}"
                _log_portfolio_tx("SELL", chosen_t, chosen_ex_part, tx_country, sell_sh, exec_price, existing.get("Currency", "KES"), note_s, buy_cost=buy_cost_total, sale_value=sale_val_total, realized_pnl=realized_pnl)
                save_portfolio(st.session_state.portfolio)
                st.rerun()

    if st.session_state.portfolio:
        fx_to_kes = get_fx_rates_to_kes()
        ex_country_map = {
            "NSE": "Kenya", "NGX": "Nigeria", "GSE": "Ghana",
            "DSE": "Tanzania", "USE": "Uganda", "LUSE": "Zambia",
            "BSE": "Botswana", "SEM": "Mauritius", "MSE": "Malawi",
            "ZSE": "Zimbabwe", "VFEX": "Zimbabwe", "JSE": "South Africa",
            "EGX": "Egypt", "CSE": "Morocco",
            "NASDAQ": "United States", "NYSE": "United States",
            "LSE": "United Kingdom", "XETRA": "Germany",
            "EURONEXT PARIS": "France", "TSE": "Japan", "TSX": "Canada",
        }
        port_rows = []

        for item in st.session_state.portfolio:
            t_sym = item["Ticker"]
            t_ex = item.get("Exchange", "NSE")
            cache_hit = st.session_state.get("market_cache", {}).get(f"{t_ex}:{t_sym}")

            # 1. Active exchange match -> 2. Session cache -> 3. Live yfinance fallback for GLOBAL -> 4. Stored fallback
            if t_ex == ex_code and not df[df["Ticker"] == t_sym].empty:
                r = df[df["Ticker"] == t_sym].iloc[0]
                cur_price = float(r["Price_num"]) if pd.notnull(r["Price_num"]) else item.get("Last_Price", item["Buy_Price"])
                full_name = r["Full Name"]
                sector = r.get("Sector", "Other")
                item_curr = r.get("Currency", curr)
                if item.get("Last_Price") != cur_price or item.get("Sector") != sector:
                    item["Last_Price"] = cur_price
                    item["Full Name"] = full_name
                    item["Sector"] = sector
                    item["Currency"] = item_curr
                    save_portfolio(st.session_state.portfolio)
                day_chg_pct = pd.to_numeric(str(r.get("Change", "0")).replace("%", "").replace("+", "").strip(), errors="coerce")
                day_chg_pct = float(day_chg_pct) if pd.notnull(day_chg_pct) else 0.0
                div_ps = float(r["Dividend"]) if "Dividend" in r and pd.notnull(r["Dividend"]) else 0.0
            elif cache_hit:
                cur_price = cache_hit["Price_num"] or item.get("Last_Price", item["Buy_Price"])
                full_name = cache_hit["Full Name"]
                sector = cache_hit["Sector"]
                item_curr = cache_hit["Currency"]
                day_chg_pct = pd.to_numeric(str(cache_hit.get("Change", "0")).replace("%", "").replace("+", "").strip(), errors="coerce")
                day_chg_pct = float(day_chg_pct) if pd.notnull(day_chg_pct) else 0.0
                div_ps = cache_hit.get("Dividend", 0.0)
            else:
                # Auto-hydrate cross-exchange holdings from their home exchange feed so prices & sectors never reset
                global_ex_set = {"GLOBAL", "NASDAQ", "NYSE", "LSE", "XETRA", "EURONEXT PARIS", "TSE", "TSX"}
                if t_ex.upper() in global_ex_set:
                    src_df = load_global_universe()
                elif t_ex.upper() == "NSE":
                    src_df = load_market_table().assign(Currency="KES")
                else:
                    ex_meta = next((v for v in EXCHANGES.values() if v["code"] == t_ex.upper()), None)
                    src_df = (
                        load_african_exchange(ex_meta["af_url"], ex_meta["af_prefix"], ex_meta["currency"], t_ex.upper(), ex_meta.get("sa_list", ""))
                        if ex_meta else pd.DataFrame()
                    )

                hit_df = src_df[src_df["Ticker"] == t_sym] if not src_df.empty else pd.DataFrame()
                if not hit_df.empty:
                    r = hit_df.iloc[0]
                    cur_price = float(r["Price_num"]) if pd.notnull(r.get("Price_num")) else item.get("Last_Price", item["Buy_Price"])
                    full_name = r.get("Full Name", t_sym)
                    sector = r.get("Sector") or _infer_sector(full_name)
                    item_curr = r.get("Currency") or EX_CODE_TO_CURRENCY.get(t_ex.upper(), "USD")
                    day_chg_pct = pd.to_numeric(str(r.get("Change", "0")).replace("%", "").replace("+", "").strip(), errors="coerce")
                    day_chg_pct = float(day_chg_pct) if pd.notnull(day_chg_pct) else 0.0
                    div_ps = float(r["Dividend"]) if "Dividend" in r and pd.notnull(r["Dividend"]) else 0.0
                    st.session_state["market_cache"][f"{t_ex}:{t_sym}"] = {
                        "Full Name": full_name, "Sector": sector, "Currency": item_curr,
                        "Price_num": cur_price, "Change": r.get("Change", "0"), "Dividend": div_ps,
                    }
                else:
                    cur_price = item.get("Last_Price", item["Buy_Price"])
                    full_name = item.get("Full Name", t_sym)
                    raw_sec = item.get("Sector", "Other")
                    sector = _infer_sector(full_name) if not raw_sec or raw_sec == "Other" else raw_sec
                    item_curr = EX_CODE_TO_CURRENCY.get(t_ex.upper(), item.get("Currency", "USD"))
                    day_chg_pct, div_ps = 0.0, 0.0

            fx_mult = fx_to_kes.get(item_curr, 1.0)
            if t_ex.upper() == "VFEX" and item_curr == "USD":
                fx_mult = fx_mult / 100.0
            cost_val_kes = item["Shares"] * item["Buy_Price"] * fx_mult
            mkt_val_kes = item["Shares"] * cur_price * fx_mult
            pnl_pct = ((cur_price - item["Buy_Price"]) / item["Buy_Price"] * 100) if item["Buy_Price"] > 0 else 0.0
            today_str_p = pd.Timestamp.today().strftime("%Y-%m-%d")
            effective_today_rate = pnl_pct if item.get("Buy_Date") == today_str_p else day_chg_pct
            est_div_kes = item["Shares"] * div_ps * fx_mult

            port_rows.append({
                "Ticker": t_sym,
                "Exchange": t_ex,
                "Country": item.get("Country") or ex_country_map.get(t_ex.upper(), t_ex),
                "Company Name": full_name,
                "Sector": sector,
                "Currency": item_curr,
                "Shares": item["Shares"],
                "Buy Price": item["Buy_Price"],
                "Current Price": cur_price,
                "Value (KES)": mkt_val_kes,
                "Day Chg (%)": effective_today_rate,
                "Total Return (%)": pnl_pct,
                "Est. Div (KES)": est_div_kes,
                "_cost_val_kes": cost_val_kes,
            })

        port_df = pd.DataFrame(port_rows)
        total_val_kes = port_df["Value (KES)"].sum()
        total_cost_kes = port_df["_cost_val_kes"].sum()
        _record_portfolio_val_snapshot(total_val_kes, total_cost_kes)

        kes_to_disp = 1.0 / fx_to_kes.get(disp_curr, 1.0)
        val_col_disp = f"Value ({disp_curr})"
        div_col_disp = f"Est. Div ({disp_curr})"
        port_df[val_col_disp] = port_df["Value (KES)"] * kes_to_disp
        port_df[div_col_disp] = port_df["Est. Div (KES)"] * kes_to_disp

        total_val_disp = total_val_kes * kes_to_disp
        total_cost_disp = total_cost_kes * kes_to_disp
        total_pnl_disp = total_val_disp - total_cost_disp
        total_return_pct = ((total_val_kes - total_cost_kes) / total_cost_kes * 100) if total_cost_kes > 0 else 0.0
        weighted_day_rate = ((port_df["Value (KES)"] * port_df["Day Chg (%)"]).sum() / total_val_kes) if total_val_kes > 0 else 0.0
        total_est_div_disp = port_df[div_col_disp].sum()

        port_df["Allocation (%)"] = (port_df["Value (KES)"] / total_val_kes * 100) if total_val_kes > 0 else 0.0

        psort_col, _ = st.columns([1.4, 2.6])
        with psort_col:
            port_sort_by = st.selectbox(
                "Sort Portfolio By:",
                options=[
                    "Default Order",
                    "Value (Highest → Lowest)",
                    "Value (Smallest → Largest)",
                    "Total Return % (Highest → Lowest)",
                    "Total Return % (Lowest → Highest)",
                    "Ticker (A → Z)",
                ],
                index=0,
                key="port_sort_selector"
            )
        p_sort_map = {
            "Value (Highest → Lowest)": ("Value (KES)", False),
            "Value (Smallest → Largest)": ("Value (KES)", True),
            "Total Return % (Highest → Lowest)": ("Total Return (%)", False),
            "Total Return % (Lowest → Highest)": ("Total Return (%)", True),
            "Ticker (A → Z)": ("Ticker", True),
        }
        if port_sort_by in p_sort_map:
            ps_c, ps_a = p_sort_map[port_sort_by]
            port_df = port_df.sort_values(by=ps_c, ascending=ps_a, na_position="last")

        port_df = port_df.reset_index(drop=True)
        port_df.insert(0, "No.", range(1, len(port_df) + 1))

        pk1, pk2, pk3, pk4 = st.columns(4)
        pk1.metric(f"Total Portfolio ({disp_curr})", f"{disp_curr} {total_val_disp:,.2f}")
        pk2.metric("Today's Portfolio Rate", f"{weighted_day_rate:+.2f}%")
        pk3.metric("Total Return (P&L)", f"{total_return_pct:+.2f}%", delta=f"{disp_curr} {total_pnl_disp:+,.2f}")
        pk4.metric(f"Est. Annual Div ({disp_curr})", f"{disp_curr} {total_est_div_disp:,.2f}")

        show_p_cols = ["No.", "Ticker", "Exchange", "Country", "Company Name", "Sector", "Currency", "Shares", "Buy Price", "Current Price", val_col_disp, "Allocation (%)", "Total Return (%)", div_col_disp]
        styled_port = (
            port_df[show_p_cols]
            .style.map(color_pos_neg, subset=["Total Return (%)"])
            .format(na_rep="—")
        )
        ev_port = st.dataframe(
            styled_port,
            width="stretch",
            on_select="rerun",
            selection_mode="single-row",
            key=f"port_tbl_sel_{st.session_state['_tbl_v_port']}",
            height=(len(port_df) + 1) * 35 + 3,
            column_config={
                "_index": None,
                "Shares": st.column_config.NumberColumn("Shares", format="%.2f"),
                "Buy Price": st.column_config.NumberColumn("Buy (Local)", format="%.2f"),
                "Current Price": st.column_config.NumberColumn("Price (Local)", format="%.2f"),
                val_col_disp: st.column_config.NumberColumn(val_col_disp, format=f"{disp_curr} %,.2f"),
                "Allocation (%)": st.column_config.NumberColumn("Weight (%)", format="%.1f%%"),
                "Total Return (%)": st.column_config.NumberColumn("Return (%)", format="%+.2f%%"),
                div_col_disp: st.column_config.NumberColumn(div_col_disp, format=f"{disp_curr} %,.2f"),
            }
        )
        p_sel_rows = ev_port.selection.rows if ev_port and hasattr(ev_port, "selection") else []
        if p_sel_rows:
            clicked_p = port_df.iloc[p_sel_rows[0]]
            click_sig = (clicked_p["Exchange"], clicked_p["Ticker"], st.session_state["_tbl_v_port"], p_sel_rows[0])
            if st.session_state.get("_last_port_click") != click_sig:
                st.session_state["_last_port_click"] = click_sig
                st.session_state["_tbl_v_t5"] += 1
                st.session_state["_tbl_v_scr"] += 1
                target_ex_code = str(clicked_p["Exchange"]).upper()
                global_ex_names = {"NASDAQ", "NYSE", "LSE", "XETRA", "EURONEXT PARIS", "TSE", "TSX"}
                if target_ex_code in global_ex_names:
                    target_ex_code = "GLOBAL"
                if target_ex_code == ex_code:
                    st.session_state.pop("_pending_cross_stock", None)
                    st.session_state["_pending_ticker"] = clicked_p["Ticker"]
                else:
                    st.session_state["_pending_cross_stock"] = (target_ex_code, clicked_p["Ticker"])
                    components.html(
                        "<script>window.parent.document.getElementById('single-stock-metrics-anchor')?.scrollIntoView({behavior:'smooth'});</script>",
                        height=0
                    )
                st.rerun()

        # Individual Stock Remover + Undo Last Change
        rem_col1, rem_col2, rem_col3 = st.columns([2.2, 1.0, 1.0])
        with rem_col1:
            held_tickers = [item["Ticker"] for item in st.session_state.portfolio]
            rem_ticker = st.selectbox(
                "Select Stock to Remove:",
                options=held_tickers,
                label_visibility="collapsed",
                key="port_remove_sel"
            )
        with rem_col2:
            if st.button("❌ Remove Stock", key="port_remove_btn", width="stretch"):
                st.session_state["_prev_portfolio"] = list(st.session_state.portfolio)
                st.session_state.portfolio = [
                    item for item in st.session_state.portfolio if item["Ticker"] != rem_ticker
                ]
                save_portfolio(st.session_state.portfolio)
                st.rerun()
        with rem_col3:
            if st.button("↩️ Undo Edit", key="port_undo_btn", width="stretch"):
                if "_prev_portfolio" in st.session_state:
                    st.session_state.portfolio = st.session_state["_prev_portfolio"]
                    save_portfolio(st.session_state.portfolio)
                    st.rerun()


        # Action Row: Clear Portfolio + Export JSON + Import JSON
        act_col1, act_col2, act_col3 = st.columns([1.0, 1.2, 1.8])
        with act_col1:
            if st.button("🗑️ Clear Portfolio", key="port_clear_btn", width="stretch"):
                st.session_state.portfolio = []
                save_portfolio([])
                st.rerun()
        with act_col2:
            bundle_obj = {
                "portfolio": st.session_state.portfolio,
                "val_history": st.session_state.get("val_history", []),
                "tx_history": st.session_state.get("tx_history", []),
            }
            port_json_bytes = json.dumps(bundle_obj, indent=2).encode("utf-8")
            st.download_button(
                label="📥 Export Portfolio JSON",
                data=port_json_bytes,
                file_name="my_nse_portfolio.json",
                mime="application/json",
                width="stretch",
                key="port_export_json_btn"
            )
        with act_col3:
            uploaded_port = st.file_uploader(
                "Import Portfolio JSON",
                type=["json"],
                label_visibility="collapsed",
                key="port_import_filled"
            )
            if uploaded_port is not None and st.session_state.get("_last_import_id") != uploaded_port.file_id:
                try:
                    imported_data = json.loads(uploaded_port.getvalue().decode("utf-8"))
                    if isinstance(imported_data, dict) and "portfolio" in imported_data:
                        st.session_state["_last_import_id"] = uploaded_port.file_id
                        st.session_state.portfolio = imported_data["portfolio"]
                        st.session_state["val_history"] = imported_data.get("val_history", [])
                        st.session_state["tx_history"] = imported_data.get("tx_history", [])
                        save_portfolio(st.session_state.portfolio)
                        st.rerun()
                    elif isinstance(imported_data, list):
                        st.session_state["_last_import_id"] = uploaded_port.file_id
                        st.session_state.portfolio = imported_data
                        save_portfolio(imported_data)
                        st.rerun()
                    else:
                        st.error("Invalid portfolio JSON format.")
                except Exception as err:
                    st.error(f"Could not read JSON file: {err}")

        if st.session_state.get("val_history"):
            try:
                p_hist_df = pd.DataFrame(st.session_state["val_history"]).dropna(subset=["Date", "Value_KES"])
                if not p_hist_df.empty:
                    p_hist_df["Date"] = pd.to_datetime(p_hist_df["Date"]).dt.normalize()
                    p_hist_df = p_hist_df.sort_values("Date").drop_duplicates("Date", keep="last")

                    raw_start_d = st.query_params.get("d")
                    earliest_recorded = p_hist_df["Date"].min()
                    purchase_dt = pd.to_datetime(raw_start_d, errors="coerce") if raw_start_d else earliest_recorded
                    if pd.isna(purchase_dt) or earliest_recorded < purchase_dt:
                        purchase_dt = earliest_recorded
                    purchase_dt = purchase_dt.normalize()

                    today_norm = pd.Timestamp.today().normalize()
                    if purchase_dt <= today_norm:
                        daily_grid = pd.date_range(purchase_dt, today_norm, freq="D")
                        hist_csv_df = pd.read_csv(HISTORY_FILE) if os.path.exists(HISTORY_FILE) else pd.DataFrame()
                        if not hist_csv_df.empty and "Date" in hist_csv_df.columns:
                            hist_csv_df["Date"] = pd.to_datetime(hist_csv_df["Date"], errors="coerce").dt.normalize()

                        series_list = []
                        global_ex_set_p = {"GLOBAL", "NASDAQ", "NYSE", "LSE", "XETRA", "EURONEXT PARIS", "TSE", "TSX"}
                        for _, pr_row in port_df.iterrows():
                            tk_p = str(pr_row["Ticker"]).upper()
                            ex_p = str(pr_row["Exchange"]).upper()
                            sh_p = float(pr_row["Shares"])
                            curr_p = str(pr_row["Currency"])
                            fx_p = fx_to_kes.get(curr_p, 1.0)
                            if ex_p == "VFEX" and curr_p == "USD":
                                fx_p = fx_p / 100.0

                            s_prices = pd.Series(index=daily_grid, dtype=float)
                            if ex_p in global_ex_set_p:
                                gh = load_global_history(tk_p, "1M")
                                if not gh.empty:
                                    gh_d = gh.copy()
                                    gh_d["Date"] = pd.to_datetime(gh_d["Date"]).dt.tz_localize(None).dt.normalize()
                                    gh_d = gh_d.drop_duplicates("Date", keep="last").set_index("Date")["Price"]
                                    s_prices.update(gh_d)
                            elif not hist_csv_df.empty:
                                sub_h = hist_csv_df[hist_csv_df["Ticker"] == tk_p].dropna(subset=["Date", "Price"])
                                if not sub_h.empty:
                                    sub_s = sub_h.drop_duplicates("Date", keep="last").set_index("Date")["Price"]
                                    s_prices.update(sub_s)

                            s_prices.iloc[0] = float(pr_row["Buy Price"]) if pd.isna(s_prices.iloc[0]) else s_prices.iloc[0]
                            s_prices.iloc[-1] = float(pr_row["Current Price"])
                            s_prices = s_prices.ffill().bfill()
                            series_list.append(s_prices * sh_p * fx_p)

                        if series_list:
                            recon_val = sum(series_list)
                            recon_df = pd.DataFrame({
                                "Date": daily_grid,
                                "Value_KES": recon_val.values,
                                "Cost_KES": float(total_cost_kes),
                            })
                            merged_p = pd.concat([recon_df, p_hist_df[p_hist_df["Date"] >= purchase_dt]], ignore_index=True)
                            p_hist_df = merged_p.sort_values("Date").drop_duplicates("Date", keep="last")

                    pt_tf = st.radio(
                        "Portfolio Trend Timeframe:",
                        options=["1D", "7D", "1M", "3M", "6M", "YTD", "1Y", "All"],
                        index=7,
                        horizontal=True,
                        key="port_trend_tf"
                    )

                    has_intraday_ticks = False
                    if pt_tf == "1D":
                        if os.path.exists(INTRADAY_FILE):
                            try:
                                idf_p = pd.read_csv(INTRADAY_FILE)
                                if not idf_p.empty:
                                    idf_p["Date"] = pd.to_datetime(idf_p["Timestamp"], errors="coerce")
                                    idf_p = idf_p.dropna(subset=["Date"]).sort_values("Date")
                                    latest_day_p = idf_p["Date"].dt.date.max()
                                    day_ticks_p = idf_p[idf_p["Date"].dt.date == latest_day_p]
                                    ts_grid = sorted(day_ticks_p["Date"].unique())
                                    if len(ts_grid) >= 2:
                                        intra_series = []
                                        for _, pr_row in port_df.iterrows():
                                            tk_p = str(pr_row["Ticker"]).upper()
                                            ex_p = str(pr_row["Exchange"]).upper()
                                            sh_p = float(pr_row["Shares"])
                                            curr_p = str(pr_row["Currency"])
                                            fx_p = fx_to_kes.get(curr_p, 1.0)
                                            if ex_p == "VFEX" and curr_p == "USD":
                                                fx_p = fx_p / 100.0
                                            sp_i = pd.Series(index=pd.DatetimeIndex(ts_grid), dtype=float)
                                            sub_tk = day_ticks_p[day_ticks_p["Ticker"] == tk_p].drop_duplicates("Date", keep="last").set_index("Date")["Price"]
                                            sp_i.update(sub_tk)
                                            sp_i.iloc[-1] = float(pr_row["Current Price"])
                                            sp_i = sp_i.ffill().bfill()
                                            intra_series.append(sp_i * sh_p * fx_p)
                                        if intra_series:
                                            p_hist_df = pd.DataFrame({
                                                "Date": pd.DatetimeIndex(ts_grid),
                                                "Value_KES": sum(intra_series).values,
                                                "Cost_KES": float(total_cost_kes),
                                            })
                                            has_intraday_ticks = True
                            except Exception:
                                pass
                        if not has_intraday_ticks:
                            p_hist_df = p_hist_df.tail(2)
                    else:
                        latest_dt = p_hist_df["Date"].max()
                        pt_cutoffs = {
                            "7D": latest_dt - pd.Timedelta(days=7),
                            "1M": latest_dt - pd.DateOffset(months=1),
                            "3M": latest_dt - pd.DateOffset(months=3),
                            "6M": latest_dt - pd.DateOffset(months=6),
                            "YTD": pd.Timestamp(year=latest_dt.year, month=1, day=1),
                            "1Y": latest_dt - pd.DateOffset(years=1),
                        }
                        if pt_tf in pt_cutoffs:
                            eff_cut = max(purchase_dt, pt_cutoffs[pt_tf])
                            sliced_p = p_hist_df[p_hist_df["Date"] >= eff_cut]
                            if not sliced_p.empty:
                                p_hist_df = sliced_p

                    p_hist_df["Value_Disp"] = p_hist_df["Value_KES"] * kes_to_disp
                    if "Cost_KES" in p_hist_df.columns:
                        p_hist_df["Cost_Disp"] = p_hist_df["Cost_KES"] * kes_to_disp

                    p_start_val = float(p_hist_df["Value_Disp"].iloc[0])
                    p_end_val = float(p_hist_df["Value_Disp"].iloc[-1])
                    p_pct_chg = ((p_end_val - p_start_val) / p_start_val * 100.0) if p_start_val > 0 else 0.0
                    ptrend_title = f"Portfolio Value Trend ({pt_tf}: {p_pct_chg:+.2f}% — {disp_curr})"

                    p_hover_fmt = "%b %d, %Y %H:%M" if has_intraday_ticks else "%b %d, %Y"
                    fig_ptrend = px.area(
                        p_hist_df,
                        x="Date",
                        y="Value_Disp",
                        markers=True,
                        title=ptrend_title,
                        labels={"Value_Disp": f"Value ({disp_curr})", "Date": ""}
                    )
                    fig_ptrend.update_traces(
                        name=f"Market Value ({disp_curr})",
                        showlegend=True,
                        line=dict(color="#059669", width=2.5),
                        marker=dict(size=7, color="#059669"),
                        fillcolor="rgba(5, 150, 105, 0.14)",
                        hovertemplate=f"<b>%{{x|{p_hover_fmt}}}</b><br>Market Value: {disp_curr} %{{y:,.2f}}<extra></extra>"
                    )
                    if "Cost_Disp" in p_hist_df.columns:
                        fig_ptrend.add_scatter(
                            x=p_hist_df["Date"],
                            y=p_hist_df["Cost_Disp"],
                            mode="lines+markers",
                            name=f"Invested Cost ({disp_curr})",
                            line=dict(color="#EAB308", width=2.3),
                            marker=dict(size=6, color="#EAB308"),
                            hovertemplate=f"<b>%{{x|{p_hover_fmt}}}</b><br>Invested Cost: {disp_curr} %{{y:,.2f}}<extra></extra>"
                        )

                    x_cfg = dict(tickformat=p_hover_fmt, tickfont=dict(color="#0F172A", size=10))
                    if has_intraday_ticks:
                        x_cfg["nticks"] = 6
                    else:
                        day_span = (p_hist_df["Date"].max() - p_hist_df["Date"].min()).days
                        if day_span <= 10:
                            x_cfg["tickmode"] = "array"
                            x_cfg["tickvals"] = pd.date_range(p_hist_df["Date"].min(), p_hist_df["Date"].max(), freq="D").tolist()
                        else:
                            x_cfg["nticks"] = 7

                    fig_ptrend.update_layout(
                        template="plotly_white",
                        autosize=True,
                        paper_bgcolor="#FFFFFF",
                        plot_bgcolor="#FFFFFF",
                        font=dict(color="#0F172A", size=11),
                        title=dict(text=ptrend_title, font=dict(color="#0F172A", size=14), x=0.02),
                        legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="center", x=0.5),
                        yaxis=dict(title=f"Value ({disp_curr})", tickprefix=f"{disp_curr} ", tickfont=dict(color="#0F172A", size=10)),
                        xaxis=x_cfg,
                        height=350,
                        margin=dict(l=18, r=28, t=58, b=40)
                    )
                    st.plotly_chart(fig_ptrend, width="stretch", config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False})
            except Exception:
                pass

        # Row 1: Full-width Portfolio Weight by Stock (Ticker) for maximum label visibility
        fig_alloc = px.pie(
            port_df,
            names="Ticker",
            values=val_col_disp,
            hole=0.45,
            title="Portfolio Weight by Stock (Ticker)",
            color_discrete_sequence=["#047857", "#1E3A8A", "#5C2D16", "#0F766E", "#1D4ED8", "#78350F"]
        )
        fig_alloc.update_traces(
            textinfo="label+percent",
            insidetextfont=dict(color="#FFFFFF", size=12),
            outsidetextfont=dict(color="#0F172A", size=11),
            hovertemplate=f"<b>Ticker: %{{label}}</b><br>Value: {disp_curr} %{{value:,.2f}}<br>Weight: %{{percent}}<extra></extra>"
        )
        fig_alloc.update_layout(
            autosize=True,
            paper_bgcolor="#FFFFFF",
            font=dict(color="#0F172A"),
            title=dict(font=dict(color="#0F172A", size=15)),
            legend=dict(orientation="h", yanchor="top", y=-0.08, xanchor="center", x=0.5),
            height=410,
            margin=dict(l=20, r=35, t=55, b=55)
        )
        st.plotly_chart(
            fig_alloc,
            width="stretch",
            config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False}
        )

        # Row 2: Sector and Country Weights side by side
        w_col1, w_col2 = st.columns(2)
        with w_col1:
            sector_alloc = port_df.groupby("Sector", as_index=False)[val_col_disp].sum()
            fig_sec = px.pie(
                sector_alloc,
                names="Sector",
                values=val_col_disp,
                hole=0.45,
                title="Portfolio Weight by Sector",
                color_discrete_sequence=["#047857", "#1E3A8A", "#5C2D16", "#0F766E", "#1D4ED8", "#78350F"]
            )
            fig_sec.update_traces(
                textinfo="label+percent",
                insidetextfont=dict(color="#FFFFFF", size=12),
                outsidetextfont=dict(color="#0F172A", size=11),
                hovertemplate=f"<b>Sector: %{{label}}</b><br>Value: {disp_curr} %{{value:,.2f}}<br>Weight: %{{percent}}<extra></extra>"
            )
            fig_sec.update_layout(
                autosize=True,
                paper_bgcolor="#FFFFFF",
                font=dict(color="#0F172A"),
                title=dict(font=dict(color="#0F172A", size=15)),
                legend=dict(orientation="h", yanchor="top", y=-0.08, xanchor="center", x=0.5),
                height=390,
                margin=dict(l=20, r=35, t=55, b=55)
            )
            st.plotly_chart(
                fig_sec,
                width="stretch",
                config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False}
            )

        with w_col2:
            country_alloc = port_df.groupby("Country", as_index=False)[val_col_disp].sum()
            fig_ctry = px.pie(
                country_alloc,
                names="Country",
                values=val_col_disp,
                hole=0.45,
                title="Portfolio Weight by Country",
                color_discrete_sequence=["#047857", "#1E3A8A", "#5C2D16", "#0F766E", "#1D4ED8", "#78350F"]
            )
            fig_ctry.update_traces(
                textinfo="label+percent",
                insidetextfont=dict(color="#FFFFFF", size=12),
                outsidetextfont=dict(color="#0F172A", size=11),
                hovertemplate=f"<b>Country: %{{label}}</b><br>Value: {disp_curr} %{{value:,.2f}}<br>Weight: %{{percent}}<extra></extra>"
            )
            fig_ctry.update_layout(
                autosize=True,
                paper_bgcolor="#FFFFFF",
                font=dict(color="#0F172A"),
                title=dict(font=dict(color="#0F172A", size=15)),
                legend=dict(orientation="h", yanchor="top", y=-0.08, xanchor="center", x=0.5),
                height=390,
                margin=dict(l=20, r=35, t=55, b=55)
            )
            st.plotly_chart(
                fig_ctry,
                width="stretch",
                config={"displayModeBar": "hover", "scrollZoom": False, "displaylogo": False}
            )

    else:
        empty_col1, empty_col2 = st.columns([2.2, 1.3])
        with empty_col1:
            st.info("Add stocks and share counts above—or upload a saved portfolio JSON file to restore your holdings.")
        with empty_col2:
            uploaded_empty = st.file_uploader(
                "Restore Portfolio JSON",
                type=["json"],
                label_visibility="collapsed",
                key="port_import_empty"
            )
            if uploaded_empty is not None and st.session_state.get("_last_import_id") != uploaded_empty.file_id:
                try:
                    imported_data = json.loads(uploaded_empty.getvalue().decode("utf-8"))
                    if isinstance(imported_data, dict) and "portfolio" in imported_data:
                        st.session_state["_last_import_id"] = uploaded_empty.file_id
                        st.session_state.portfolio = imported_data["portfolio"]
                        st.session_state["val_history"] = imported_data.get("val_history", [])
                        st.session_state["tx_history"] = imported_data.get("tx_history", [])
                        save_portfolio(st.session_state.portfolio)
                        st.rerun()
                    elif isinstance(imported_data, list):
                        st.session_state["_last_import_id"] = uploaded_empty.file_id
                        st.session_state.portfolio = imported_data
                        save_portfolio(imported_data)
                        st.rerun()
                    else:
                        st.error("Invalid portfolio JSON format.")
                except Exception as err:
                    st.error(f"Could not read JSON file: {err}")

    if st.session_state.get("tx_history"):
        tx_df = pd.DataFrame(st.session_state["tx_history"])
        with st.expander(f"📜 Portfolio Transaction & Edit History ({len(tx_df)} records)", expanded=False):
            st.dataframe(tx_df, width="stretch", hide_index=True, height=min((len(tx_df) + 1) * 35 + 3, 320))

    # ==========================================
    # SECTION B: FULL MARKET SCREENER TABLE
    # ==========================================
    if "show_filters" not in st.session_state:
        st.session_state.show_filters = True
    for k, default in [("filter_stocks", []), ("filter_countries", []), ("filter_sectors", []), ("filter_profitable", False), ("filter_gainers", False), ("filter_dividends", False)]:
        if k not in st.session_state:
            st.session_state[k] = default

    head_col, toggle_col = st.columns([4.8, 1.2])
    with head_col:
        st.subheader(f"Full {ex_code} Market Screener")
    with toggle_col:
        if st.button("Hide Filters" if st.session_state.show_filters else "Show Filters", width="stretch"):
            st.session_state.show_filters = not st.session_state.show_filters
            st.rerun()

    country_list = sorted([c for c in df["Country"].dropna().unique() if c and c != "None"]) if "Country" in df.columns else []
    has_multi_countries = len(country_list) > 1

    if st.session_state.show_filters:
        t_list = df["Ticker"].dropna().astype(str).tolist()
        n_list = df["Full Name"].dropna().astype(str).tolist()
        ex_sample_t = next(iter(t_list), "TICKER")
        ex_sample_n = next(iter(n_list[1:]), next(iter(n_list), "Company"))

        if has_multi_countries:
            f_col1, f_col_c, f_col2 = st.columns([1.2, 0.9, 0.9])
            with f_col_c:
                st.multiselect(
                    "Filter by Country:",
                    options=country_list,
                    key="filter_countries",
                    placeholder="All Countries..."
                )
        else:
            f_col1, f_col2 = st.columns([1.2, 1.0])

        with f_col1:
            search_options = [f"{row['Ticker']} — {row['Full Name']}" for _, row in df.iterrows()]
            st.multiselect(
                "Search & Filter Stocks:",
                options=search_options,
                key="filter_stocks",
                placeholder=f"Type ticker or name (e.g. {ex_sample_t}, {ex_sample_n})..."
            )
        with f_col2:
            sector_list = sorted([s for s in df["Sector"].dropna().unique() if s and s != "None"]) if "Sector" in df.columns else []
            st.multiselect(
                "Filter by Sector:",
                options=sector_list,
                key="filter_sectors",
                placeholder="All Sectors..."
            )

        # Row 2: Three checkboxes aligned horizontally right below the search bars
        cb_col1, cb_col2, cb_col3 = st.columns(3)
        with cb_col1:
            st.checkbox("Profitable only (with P/E)", key="filter_profitable")
        with cb_col2:
            st.checkbox("Positive YTD gainers only", key="filter_gainers")
        with cb_col3:
            st.checkbox("Dividend payers only", key="filter_dividends")

    sort_col1, g_curr_col, _ = st.columns([1.4, 1.1, 1.5])
    scr_curr_opts = ["Local Currency", "USD", "KES", "ZAR", "NGN", "GHS", "TZS", "UGX", "ZMW", "BWP", "MUR", "MWK", "EGP", "MAD", "ZWG", "EUR", "GBP"]
    with g_curr_col:
        scr_disp_curr = st.selectbox(
            "Screener Currency:",
            options=scr_curr_opts,
            index=1 if ex_code == "GLOBAL" else 0,
            key=f"screener_curr_sel_{ex_code}"
        )

    with sort_col1:
        screener_sort = st.selectbox(
            "Sort Screener By:",
            options=[
                "Market Cap (Largest → Smallest)",
                "Market Cap (Smallest → Largest)",
                "YTD Return (Highest → Lowest)",
                "Price (Highest → Lowest)",
                "P/E Ratio (Lowest → Highest)",
                "Div Yield (Highest → Lowest)",
            ],
            index=0,
            key="screener_sort_by"
        )

    filtered_df = df.copy()
    is_local_scr = (scr_disp_curr == "Local Currency") or (ex_code != "GLOBAL" and scr_disp_curr == curr and ex_code != "VFEX")
    active_scr_curr = (curr if ex_code != "GLOBAL" else "") if is_local_scr else scr_disp_curr

    if not is_local_scr:
        fx_kes_map = get_fx_rates_to_kes()
        target_kes_rate = fx_kes_map.get(scr_disp_curr, 130.0)
        if "Currency" in filtered_df.columns:
            base_kes_series = filtered_df["Currency"].map(lambda c: fx_kes_map.get(str(c), 1.0))
        else:
            base_kes_series = pd.Series(fx_kes_map.get(curr, 1.0), index=filtered_df.index)

        mcap_conv = base_kes_series / target_kes_rate
        subunit_div = 100.0 if ex_code == "VFEX" else 1.0
        price_conv = mcap_conv / subunit_div

        filtered_df["Price_num"] = pd.to_numeric(filtered_df["Price_num"], errors="coerce") * price_conv
        if "Market_Cap_num" in filtered_df.columns:
            filtered_df["Market_Cap_num"] = pd.to_numeric(filtered_df["Market_Cap_num"], errors="coerce") * mcap_conv
        if "Dividend" in filtered_df.columns:
            filtered_df["Dividend"] = pd.to_numeric(filtered_df["Dividend"], errors="coerce") * price_conv
        filtered_df["Currency"] = scr_disp_curr
    if st.session_state.filter_stocks:
        chosen_tickers = [s.split(" — ")[0].strip() for s in st.session_state.filter_stocks]
        filtered_df = filtered_df[filtered_df["Ticker"].isin(chosen_tickers)]
    if has_multi_countries and st.session_state.filter_countries:
        filtered_df = filtered_df[filtered_df["Country"].isin(st.session_state.filter_countries)]
    if st.session_state.filter_sectors and "Sector" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["Sector"].isin(st.session_state.filter_sectors)]
    if st.session_state.filter_profitable:
        filtered_df = filtered_df.dropna(subset=["P/E"])
    if st.session_state.filter_gainers:
        filtered_df = filtered_df[filtered_df["YTD (%)"].notna() & (filtered_df["YTD (%)"] > 0)]
    if st.session_state.filter_dividends and "Div Yield (%)" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["Div Yield (%)"].notna() & (filtered_df["Div Yield (%)"] > 0)]

    # Market Breadth Summary Bar + Refresh Data + Export CSV on one row
    chg_series = pd.to_numeric(
        filtered_df["Change"].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(),
        errors="coerce"
    )
    advancers = int((chg_series > 0).sum())
    decliners = int((chg_series < 0).sum())
    unchanged = int((chg_series == 0).sum())

    breadth_col, refresh_col, dl_col = st.columns([4.2, 1.1, 1.1])
    with breadth_col:
        st.markdown(
            f"""
            <div style="background-color: rgba(255,255,255,0.12); padding: 9px 16px; border-radius: 8px; color: #FFFFFF; font-size: 0.95rem;">
                <strong>Showing {len(filtered_df)} of {len(df)} Counters</strong> &nbsp;•&nbsp;
                <span style="color: #34D399; font-weight: 700;">▲ {advancers} Gainers</span> &nbsp;|&nbsp;
                <span style="color: #F87171; font-weight: 700;">▼ {decliners} Losers</span> &nbsp;|&nbsp;
                <span style="color: #CBD5E1; font-weight: 600;">■ {unchanged} Unchanged</span>
            </div>
            """,
            unsafe_allow_html=True
        )
    with refresh_col:
        if st.button("🔄 Refresh Data", width="stretch"):
            st.cache_data.clear()
            st.rerun()
    with dl_col:
        if "Market_Cap_num" in filtered_df.columns:
            filtered_df["Market_Cap_M"] = pd.to_numeric(filtered_df["Market_Cap_num"], errors="coerce") / 1e6
        export_cols = [
            c for c in ["Ticker", "Full Name", "Sector", "Currency", "Price_num", "Market_Cap_M", "Change", "YTD (%)", "Volume_num", "P/E", "P/B", "Dividend", "Div Yield (%)"]
            if c in filtered_df.columns
        ]
        st.download_button(
            "📥 Export CSV",
            data=filtered_df[export_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"{ex_code.lower()}_market_screener.csv",
            mime="text/csv",
            width="stretch"
        )

    sort_map = {
        "Market Cap (Largest → Smallest)": ("Market_Cap_num", False),
        "Market Cap (Smallest → Largest)": ("Market_Cap_num", True),
        "YTD Return (Highest → Lowest)": ("YTD (%)", False),
        "Price (Highest → Lowest)": ("Price_num", False),
        "P/E Ratio (Lowest → Highest)": ("P/E", True),
        "Div Yield (Highest → Lowest)": ("Div Yield (%)", False),
    }
    if screener_sort in sort_map and sort_map[screener_sort][0] in filtered_df.columns:
        s_col, s_asc = sort_map[screener_sort]
        filtered_df = filtered_df.sort_values(by=s_col, ascending=s_asc, na_position="last")

    if "Market_Cap_num" in filtered_df.columns:
        filtered_df["Market_Cap_M"] = pd.to_numeric(filtered_df["Market_Cap_num"], errors="coerce") / 1e6

    if "Change" in filtered_df.columns:
        filtered_df["Change_num"] = pd.to_numeric(
            filtered_df["Change"].astype(str).str.replace("%", "", regex=False).str.replace("+", "", regex=False).str.strip(),
            errors="coerce"
        )

    base_cols = ["Ticker", "Full Name"]
    if ex_code == "GLOBAL":
        base_cols += ["Exchange", "Country"]
    base_cols.append("Sector")
    if ex_code == "GLOBAL":
        base_cols.append("Currency")
    base_cols += ["Price_num", "Market_Cap_M", "Change_num", "YTD (%)", "Volume_num", "P/E", "P/B", "Dividend", "Div Yield (%)"]

    screener_view = filtered_df.reset_index(drop=True).copy()
    screener_view.insert(0, "No.", range(1, len(screener_view) + 1))

    display_cols = ["No."] + [c for c in base_cols if c in screener_view.columns]
    curr_hdr = "USc" if (ex_code == "VFEX" and is_local_scr) else (active_scr_curr if active_scr_curr else "Local")
    curr_pfx = "USc " if (ex_code == "VFEX" and is_local_scr) else (f"{active_scr_curr} " if active_scr_curr else "")
    mcap_curr_hdr = active_scr_curr if active_scr_curr else "Local"
    mcap_curr_pfx = f"{active_scr_curr} " if active_scr_curr else ""
    mcap_lbl = f"Market Cap ({mcap_curr_hdr} M)"

    color_cols = [c for c in ["Change_num", "YTD (%)"] if c in display_cols]
    num_fmt_dict = {
        "Price_num": (lambda v: f"{curr_pfx}{v:,.4f}" if pd.notnull(v) and 0 < abs(float(v)) < 1.0 else (f"{curr_pfx}{v:,.2f}" if pd.notnull(v) else "—")),
        "Market_Cap_M": f"{mcap_curr_pfx}{{:,.2f}}M",
        "Change_num": "{:+.2f}%",
        "YTD (%)": "{:+.2f}%",
        "Volume_num": "{:,.0f}",
        "P/E": "{:.2f}x",
        "P/B": "{:.2f}x",
        "Dividend": f"{curr_pfx}{{:,.2f}}",
        "Div Yield (%)": "{:.2f}%",
    }
    active_fmt = {k: v for k, v in num_fmt_dict.items() if k in display_cols}

    clean_view = screener_view[display_cols].astype(object).where(pd.notnull(screener_view[display_cols]), pd.NA)
    styled_full_df = (
        clean_view
        .style.map(color_pos_neg, subset=color_cols)
        .format(active_fmt, na_rep="—")
    )

    ev_scr = st.dataframe(
        styled_full_df,
        width="stretch",
        on_select="rerun",
        selection_mode="single-row",
        key=f"screener_tbl_sel_{st.session_state['_tbl_v_scr']}",
        height=(len(screener_view) + 1) * 35 + 3,
        column_config={
            "_index": None,
            "No.": st.column_config.NumberColumn("No.", format="%d", width="small"),
            "Price_num": st.column_config.NumberColumn(f"Price ({curr_hdr})"),
            "Market_Cap_M": st.column_config.NumberColumn(mcap_lbl),
            "Change_num": st.column_config.NumberColumn("Change"),
            "YTD (%)": st.column_config.NumberColumn("YTD (%)"),
            "Volume_num": st.column_config.NumberColumn("Volume"),
            "P/E": st.column_config.NumberColumn("P/E Ratio"),
            "P/B": st.column_config.NumberColumn("P/B Ratio"),
            "Dividend": st.column_config.NumberColumn(f"Dividend ({curr_hdr})"),
            "Div Yield (%)": st.column_config.NumberColumn("Div Yield"),
        },
    )

    scr_rows = ev_scr.selection.rows if ev_scr and hasattr(ev_scr, "selection") else []
    if scr_rows and scr_rows[0] < len(screener_view) and st.session_state.get("_last_scr_click") != (ex_code, st.session_state["_tbl_v_scr"], scr_rows[0]):
        st.session_state["_last_scr_click"] = (ex_code, st.session_state["_tbl_v_scr"], scr_rows[0])
        st.session_state["_tbl_v_t5"] += 1
        st.session_state["_tbl_v_port"] += 1
        st.session_state["_pending_ticker"] = screener_view.iloc[scr_rows[0]]["Ticker"]
        st.rerun()
    st.divider()
    st.caption("Data sourced from AfricanFinancials.com, StockAnalysis.com, afx.kwayisi.org & Finance.Yahoo.com. Prices may be delayed. For informational purposes only—not investment advice.")

except Exception as e:
    st.error(f"Error loading dashboard: {e}")
    st.info("Tip: If afx.kwayisi.org temporarily blocked rapid requests from your IP, wait 2–3 minutes and press R to refresh.")
