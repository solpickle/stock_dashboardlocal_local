# MarketRadar

Ask Codex to execute a Markdown prompt. Each run produces a standalone HTML research report and a matching JSON file. Open the HTML in Chrome or Edge, even offline. No installation or server is needed to read reports.

[Open the five-industry RS scan](reports/2026-12-26/sector_rs_scan.html) · [Normalized data](reports/2026-12-26/sector_rs_scan.json)

## Report 01 · Sector-wise RS scanner

[Open the pharma acceptance scan](reports/2026-12-26/pharma_rs_scan.html) · [Normalized JSON](reports/2026-12-26/pharma_rs_scan_data.json) · [Validation](reports/2026-12-26/pharma_rs_scan_validation.md)

Execute prompts/01_SECTOR_RS_SCAN.md for Pharma CRAMS, Pharma Formulations and Pharma API with a minimum market cap of ₹1,000 crore and no minimum RS.

## Report 02 · Company snapshot

[Open the AKUMS acceptance snapshot](reports/2026-12-26/02_company_snapshot_AKUMS.html) · [Normalized JSON](reports/2026-12-26/02_company_snapshot_AKUMS_data.json)

[Open Laurus Labs](reports/2026-12-26/company_snapshot_LAURUSLABS.html) · [Normalized JSON](reports/2026-12-26/company_snapshot_LAURUSLABS_data.json) · [Methodology](framework/COMPANY_SNAPSHOT_METHODOLOGY.md)

Execute prompts/02_COMPANY_SNAPSHOT.md for LAURUSLABS.

Supply a company name or exchange symbol, research date, chart period, daily or weekly timeframe and number of quarters. Defaults are today in India, three years, weekly candles and eight quarters. Hover to read OHLCV, drag to pan and scroll to zoom. Switch growth comparisons with YoY and QoQ. The report contains all chart code and data.

To render the archived batch again, run `python scripts/company_snapshot.py data/raw/20261226T0148IST_LAURUSLABS --date 2026-12-26`. New research requires the prompt to retrieve current sources.

## Examples

- Execute prompts/01_SECTOR_RADAR.md.
- Execute prompts/02_SECTOR_RS_SCAN.md for Bearings.
- Execute prompts/03_EMERGING_LEADERS.md with minimum market cap ₹2,000 crore.
- Execute prompts/04_COMPANY_DEEP_DIVE.md for AKUMS.
- Compare the latest Pharma report against the previous Pharma report.

The deep dive uses the [Indian Equity Research Playbook — Version 3](framework/CHEETAH_INVESTMENT_PLAYBOOK_V3.md). Specify the cutoff date, investment horizon and investor style (Cheetah, Compounder or Conservative) to tailor the research.

## Reading reports

The folder records the research date in India. Check the market date inside the report. Repeated names receive version suffixes. The scan opens with its requested filters and sort. Clear shows all companies, an industry row drills into its constituents, and CSV exports visible columns for filtered results. Saved stars depend on the browser and local path. External company links are optional.

The 26 December 2026 acceptance run uses 24 December market data. Five unfiltered screens returned 162 stocks, including 44 meeting ₹1,000 crore and RS 70. Nine companies have independent daily histories. Latest StockScan ratios have inferred dates. The universe is too narrow for a market-wide rating.

## Repository guide

- [Execution instructions](AGENTS.md) cover acquisition, input formats and render commands.
- framework/ holds [RS methodology](framework/RS_METHODOLOGY.md) and [industry research rules](framework/SECTOR_SCAN_FRAMEWORK.md).
- prompts/ contains the four entry points. templates/ contains scan and general research layouts.
- scripts/ holds Python 3.11+ standard-library calculations, validation and rendering. Codex handles MCP access.
- reports/ contains dated output pairs and the earlier [validation audit](reports/data_validation.md).
- data/ preserves public sources and earlier normalized snapshots. config/ retains defaults. dashboard/ supplies the shared CSS and JavaScript and the previous local view. tests/ contains unit and headless browser checks.

To reproduce the acceptance scan locally from archived data, run the following from this folder. The output uses today's IST date and preserves any existing pair.

```powershell
python scripts/report.py scan data/raw/20261226T0143IST "Pharma CRAMS" "Pharma Formulations" "Pharma API" Bearings "CNC Machines" --note "Archived data including same-session membership and stock histories from 0137 IST."
```
