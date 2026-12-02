@"
# Pan-African & Global Stock Market Analytics Dashboard

An interactive, multi-exchange equity analytics and portfolio tracking web application built with **Python** and **Streamlit**. The dashboard aggregates live share prices, year-to-date (YTD) returns, dividend yields, and valuation multiples across **14 African stock exchanges** and **600+ global equities**.

🔗 **Live App:** [https://whealthstockmarkettracker.streamlit.app/](https://whealthstockmarkettracker.streamlit.app/)  
👤 **Author:** [Lewis Githu](https://github.io/LewisGithu)

---

## Supported Exchanges

| Region | Exchange | Code | Currency |
| :--- | :--- | :---: | :---: |
| **East Africa** | Nairobi Securities Exchange (Kenya) | `NSE` | `KES` |
| **East Africa** | Dar es Salaam Stock Exchange (Tanzania) | `DSE` | `TZS` |
| **East Africa** | Uganda Securities Exchange (Uganda) | `USE` | `UGX` |
| **West Africa** | Nigerian Exchange (Nigeria) | `NGX` | `NGN` |
| **West Africa** | Ghana Stock Exchange (Ghana) | `GSE` | `GHS` |
| **Southern Africa** | Johannesburg Stock Exchange (South Africa) | `JSE` | `ZAR` |
| **Southern Africa** | Lusaka Securities Exchange (Zambia) | `LuSE` | `ZMW` |
| **Southern Africa** | Botswana Stock Exchange (Botswana) | `BSE` | `BWP` |
| **Southern Africa** | Stock Exchange of Mauritius (Mauritius) | `SEM` | `MUR` |
| **Southern Africa** | Malawi Stock Exchange (Malawi) | `MSE` | `MWK` |
| **Southern Africa** | Zimbabwe Stock Exchange & Victoria Falls (Zimbabwe) | `ZSE` / `VFEX` | `ZWG` / `USD` |
| **North Africa** | Egyptian Exchange (Egypt) | `EGX` | `EGP` |
| **North Africa** | Casablanca Stock Exchange (Morocco) | `CSE` | `MAD` |
| **Global Markets** | US (Nasdaq, NYSE), UK (LSE), Europe (XETRA, Euronext), Japan (TSE), Canada (TSX) | `GLOBAL` | Multi-Currency |

---

## Key Features

- **YTD Market Movers Visualization:** Horizontal Plotly bar chart ranking the top 10 gainers and top 5 losers for any selected exchange.
- **Single-Stock Fundamentals & Historical Trends:** Interactive stock deep-dive with KPI cards (`Price`, `P/E`, `P/B`, `YTD Return`, `Market Cap`), multi-timeframe price charts with 52-week high/low overlays, company metrics, and dividend declaration history.
- **Graham Value Screener (`P/E × P/B`):** Automated quantitative ranking of profitable companies with the lowest combined valuation multiples.
- **Unified Multi-Exchange Portfolio Tracker:**
  - Execute **Buy** (weighted-average cost basis) and **Sell** (live market execution with realized P&L) orders across any exchange.
  - Real-time FX conversion into `KES` via ExchangeRate-API (`://er-api.com`).
  - Zero-login per-user persistence via browser `localStorage`, shareable URL bookmarks (`?p=...`), and full JSON backup/restore.
  - Portfolio value trend chart, stock/sector allocation donut charts, and session transaction history log.
- **Interactive Market Screener:** Filter equities by ticker, company name, country, sector, profitability, positive YTD performance, or dividend yield, with one-click row inspection and CSV export.

---

## Tech Stack

- **Frontend & Framework:** Streamlit, `streamlit-js-eval`
- **Data Processing:** Pandas, BeautifulSoup4, `lxml`, `html5lib`
- **Data Ingestion:** `curl_cffi`, `requests`, `yfinance`, ExchangeRate-API
- **Visualization:** Plotly Express

---

## Run Locally

```bash
git clone https://github.com/Stock-Market-Tracker.git
cd Stock-Market-Tracker
pip install -r requirements.txt
streamlit run app.py
```

---

*Disclaimer: Market data is sourced from African Financials, StockAnalysis, AFX Kwayisi, Yahoo Finance, and ExchangeRate-API. Prices may be delayed. This project is for informational and educational purposes only and does not constitute investment advice.*
"@ | Out-File -FilePath README.md -Encoding utf8
