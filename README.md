# MarketRadar

Open [dashboard/index.html](dashboard/index.html) in Chrome or Edge. Keep styles.css and app.js beside it. The market snapshot is embedded, so no server, installation or network is required. Company report links are optional and online.

Select an industry to see its complete local list. This replaces the saved filters. Defaults restores ₹1,000 crore and RS 70. Click headers to sort, a star to save, and a ticker to inspect comparisons. The three-month comparison columns show percentages and score changes show points. CSV exports the visible columns of the current result. Preferences and stars belong to this browser and local path. Storage restrictions can limit them to one session.

## Verified snapshot

24 December 2026 was the last date returned by both [StockScan industry strength](https://www.stockscans.in/market-scans) and Zerodha Nifty 500 candles. StockScan screen and ratios supply latest values without their own explicit date. Their date is inferred from that batch. All eight validation closes matched Zerodha. Six unfiltered StockScan screens returned 187 distinct companies including all 114 members listed by the strength service. Breadth and rank come directly from strength, while Scanned counts local rows.

The snapshot has 91 Pharma Formulations, 28 Pharma API, 21 Pharma CRAMS, 25 Aerospace and Defence Equipment, 19 Bearings and 3 CNC Machines companies. Daily OHLCV covers eleven companies and Nifty 500. See the [validation report](reports/data_validation.md). Other themes await verified industry mappings. No market-wide ranking is available for this sample.

## Maintenance

Ask Codex to **refresh MarketRadar** in this folder. See [AGENTS.md](AGENTS.md) for the acquisition contract. Python 3.11+ uses only the standard library. If the Windows python alias fails, use the Python executable bundled with Codex.

- Run `python src/build_dashboard.py` to rebuild from processed data.
- Run `python src/build_dashboard.py data/raw/20261226T0137IST` to reprocess this batch while it is current. This updates the refresh timestamp.
- Run `python -m unittest discover -s tests` and `python tests/browser.py` on Windows with Chrome or Edge to verify the build.

Edit dashboard/template.html, dashboard/app.js and dashboard/styles.css for design changes. The generated index.html is disposable. config/settings.json contains thresholds. config/sectors.json maps themes to exact StockScan industries. Empty mappings are inactive.

[Methodology](METHODOLOGY.md) describes data limits. Technical discovery precedes business quality, management execution, financial economics, valuation and thesis risk review. No composite recommendation is produced.
