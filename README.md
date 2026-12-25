# MarketRadar

Open [dashboard/index.html](dashboard/index.html) in Chrome or Edge. Keep styles.css and app.js beside it. The market snapshot is embedded, so no server, installation or network is required. Company report links are optional and online.

Select an industry to see its entire local sample. This replaces the saved filters. Defaults restores ₹1,000 crore and RS 70. Click headers to sort, a star to save, and a ticker to inspect comparisons. The three-month comparison columns show percentages and score changes show points. CSV exports the visible columns of the current result. Preferences and stars belong to this browser and local path. Storage restrictions can limit them to one session.

## First snapshot

24 December 2026 was the last date returned by both [StockScan industry strength](https://www.stockscans.in/market-scans) and Zerodha Nifty 500 candles. StockScan screen and ratios supply latest values without their own explicit date. Their date is inferred from that batch. Four NSE closing prices matched Zerodha. StockScan screenStocks returned the largest 100 of 187 matches by capitalization. The strength service counts 114 members across those industries. These provider universes differ. Breadth and rank come directly from strength, while Scanned counts local rows.

The snapshot has 40 Pharma Formulations, 14 Pharma API, 13 Pharma CRAMS, 23 Aerospace and Defence Equipment, 8 Bearings and 2 CNC Machines companies. Daily OHLCV covers HAL, SUNPHARMA, SKFINDIA and JYOTICNC plus the benchmark. Other themes await verified industry mappings. No market-wide ranking is available for this sample.

## Maintenance

Ask Codex to **refresh MarketRadar** in this folder. See [AGENTS.md](AGENTS.md) for the acquisition contract. Python 3.11+ uses only the standard library. If the Windows python alias fails, use the Python executable bundled with Codex.

- Run `python src/build_dashboard.py` to rebuild from processed data.
- Run `python src/build_dashboard.py data/raw/20261226T0130IST` to reprocess this batch while it is current. This updates the refresh timestamp.
- Run `python -m unittest discover -s tests` and `python tests/browser.py` on Windows with Chrome or Edge to verify the build.

Edit dashboard/template.html, dashboard/app.js and dashboard/styles.css for design changes. The generated index.html is disposable. config/settings.json contains thresholds. config/sectors.json maps themes to exact StockScan industries. Empty mappings are inactive.

[Methodology](METHODOLOGY.md) describes data limits. Technical discovery precedes business quality, management execution, financial economics, valuation and thesis risk review. No composite recommendation is produced.
