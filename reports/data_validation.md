# MarketRadar validation · 24 December 2026

Both MCP connections succeeded. StockScan industry rankings and Zerodha Nifty 500 daily bars agreed on the final session returned through 25 December IST. StockScan screens and ratios are undated latest values. The batch date is inferred for those fields. The eight NSE closes provide a cross-check, with no independent price check claimed for the entire universe.

## Coverage

| Industry | Unfiltered results | Strength members |
|---|---:|---:|
| Pharma CRAMS | 21 | 14 |
| Pharma Formulations | 91 | 47 |
| Pharma API | 28 | 18 |
| Bearings | 19 | 8 |
| CNC Machines | 3 | 3 |
| Aerospace and Defence Equipment | 25 | 24 |
| Total | 187 | 114 |

Each screen returned its declared total. All named [StockScan strength](https://www.stockscans.in/market-scans) members were present by key in the corresponding screen. The extra 73 rows are included in scanning but excluded from provider breadth. Clear the dashboard filters to see all 187. The previous 100 companies are retained.

Raw files begin with `data/raw/20261226T0137IST-`. Ten ratio batches cover the six screens. Zerodha supplied 305 daily bars each for the eight requested stocks and index. HAL, SUNPHARMA and SKFINDIA files were reused from the earlier same-session batch with an identical benchmark. No account or trading operations were used.

## Independent checks

Pairs show **StockScan / Zerodha**. Prices and simple averages are INR. Returns, distance below intraday high and relative performance are percentages. Run `python src/compare_data.py` to reproduce from local files.

| NSE | Close | 3M | 6M | Below 52W high | vs Nifty 500 3M | vs Nifty 500 6M |
|---|---:|---:|---:|---:|---:|---:|
| AKUMS | 960.80 / 960.80 | 17.50 / 16.70 | 56.60 / 56.58 | 0.70 / 0.74 | 12.01 / 13.11 | 53.08 / 53.03 |
| LAURUSLABS | 2916.00 / 2916.00 | 43.90 / 43.36 | 100.50 / 100.52 | 0.50 / 0.52 | 37.18 / 38.95 | 95.99 / 95.97 |
| AARTIPHARM | 1215.60 / 1215.60 | 30.10 / 29.31 | 71.20 / 71.20 | 2.40 / 2.35 | 24.02 / 25.32 | 67.35 / 67.31 |
| NRBBEARING | 512.95 / 512.95 | -3.00 / -5.19 | 19.40 / 19.40 | 8.40 / 8.39 | -7.53 / -8.11 | 16.72 / 16.69 |
| MENONBE | 371.50 / 371.50 | 26.70 / 23.32 | 119.40 / 119.41 | 9.30 / 9.32 | 20.78 / 19.52 | 114.47 / 114.42 |
| ROLEXRINGS | 189.25 / 189.25 | 4.30 / 3.09 | 28.00 / 27.98 | 14.00 / 13.98 | -0.57 / -0.09 | 25.12 / 25.07 |
| JYOTICNC | 1162.20 / 1162.20 | 8.40 / 5.58 | 49.40 / 49.41 | 5.00 / 4.96 | 3.34 / 2.33 | 46.04 / 46.02 |
| AZAD | 2784.80 / 2784.80 | 4.00 / 2.64 | 38.80 / 38.76 | 11.00 / 10.97 | -0.86 / -0.52 | 35.68 / 35.61 |

| NSE | SMA 50D | SMA 200D | SMA 30W | Estimated stage |
|---|---:|---:|---:|---|
| AKUMS | 788.23 / 788.23 | 670.37 / 670.37 | 736.89 / 736.89 | 2 |
| LAURUSLABS | 2436.96 / 2436.96 | 1738.53 / 1738.53 | 1995.81 / 1995.81 | 2 |
| AARTIPHARM | 1011.12 / 1011.12 | 807.23 / 807.23 | 861.38 / 861.38 | 2 |
| NRBBEARING | 470.08 / 470.08 | 412.43 / 412.43 | 461.34 / 461.34 | 2 |
| MENONBE | 327.71 / 327.71 | 226.22 / 226.22 | 267.59 / 267.59 | 2 |
| ROLEXRINGS | 189.29 / 189.29 | 160.23 / 160.23 | 171.22 / 171.22 | Unclassified |
| JYOTICNC | 1061.06 / 1061.06 | 878.73 / 878.73 | 940.51 / 940.51 | 2 |
| AZAD | 2569.13 / 2569.13 | 2335.15 / 2335.15 | 2538.57 / 2538.57 | 2 |

- All eight closes and 24 moving averages agree to ₹0.01. Six-month returns and 52-week gaps agree within 0.05 percentage points. The six-month reference date was 24 June. Zerodha's benchmark gained 2.3253% against StockScan's rounded 2.3%.
- For 3M, the 63-session baseline is 23 September. MENONBE has the largest return difference at 3.38 percentage points. Moving the baseline to 24 September reproduces all eight StockScan returns at one decimal place. Nifty 500 also moves from 3.1783% to 4.9283%, consistent with StockScan's 4.9%. This explains the observed differences without establishing the provider's internal rule. The scanner keeps provider period inputs and the chart uses session counts.
- Both relative series use the gross stock return divided by gross benchmark return, minus one. Provider rounding affects results. No proprietary RS comparison was made.
- The stage column uses Zerodha weekly aggregates and the [documented rules](../METHODOLOGY.md). StockScan supplied no equivalent stage field. Seven stocks met Stage 2. ROLEXRINGS was above the rising average but its four-week high fell from ₹220 to ₹212.50, so evidence was mixed.
- Adjustment conventions are unconfirmed. No daily close change above 25% in absolute value triggered the corporate-action check for these eight. Smaller adjustments remain possible.

## Missing observations

UNIONBE, RUSHABEAR and ASIANBRG lack close and capitalization. Missing counts include RS 5, changes over 1W/1M/3M/6M 6/7/9/13, P/E 33, forensic 42, returns over 1M/3M/6M/1Y 8/7/8/8, gap 3, SMA 50D/200D/30W 4/8/5 and relative 3M 7. The processed file includes remaining field counts. Of 187 stocks, 176 lack daily histories and two more have ambiguous stages. MarketRadar RS Rating is withheld for all 187 because the universe is narrow.

## Reliability

Two builds from the same batch produced identical normalized content excluding the refresh time, 187 unique keys and one 2026-12-24 snapshot. The snapshot matched latest.json byte for byte. Replaying the earlier 100-row screen failed the declared-count check and preserved SHA-256 hashes of the HTML, latest file and dated snapshot. The original raw batch remains intact. Only one market date was available.

Eleven Python tests passed, including simulated publication failure with rollback. Chrome rendered the local index with network access blocked. An isolated copy exercised sector drill-down, all filter controls, both numeric sort directions on populated visible columns, missing P/E, column visibility, filtered CSV content, leader views, chart rendering and watchlist add/remove. Relaunching Chrome with the same isolated profile restored the saved ticker and filter. The CSV check inspected the generated blob, without a download dialog.
