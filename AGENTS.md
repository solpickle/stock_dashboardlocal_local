# MarketRadar execution contract

Run on demand in Codex. Start with the requested file under prompts/ and the named framework documents. Treat “Refresh MarketRadar” as a new run of prompt 02 for the last requested scan scope and thresholds, using the latest completed session. Read the most recent compatible report JSON for defaults. Ask for scope when it cannot be inferred. Never start services, schedule work, publish or push.

## Every invocation

1. Resolve prompt, companies or industry names, thresholds, sort and requested market date. The folder date is always the execution date in Asia/Kolkata. For comparisons use stored JSON, match company keys and compatible periods, show additions, removals and changed coverage. Never backdate latest-only observations.
2. Discover Codex MCP tools and read their actual schemas. Verify public market access with relevant calls only. StockScan is primary. Use Zerodha market search and daily history when required. Never access accounts, brokerage portfolios, holdings, positions, funds, orders or private watchlists. Never trade. Do not store credentials, link IDs or authentication metadata.
3. Confirm the last completed trading day from dated strength and available benchmark candles. Exclude intraday data. A historical request needs matching dated evidence. Report exact connector failures. Stop when necessary facts are unavailable. Document optional omissions and source disagreement. Never invent values, fill missing metrics with zero or merge stale observations.
4. Save original public response text under a unique data/raw/YYYYMMDDTHHMMSSIST-KEY.txt prefix. Reuse verified same-session data with attribution. Normalize, check totals, dates, duplicates, units and missingness. Read framework/RS_METHODOLOGY.md. Use scripts/calculate_rs.py, calculate_stage.py and validate_data.py as applicable. Python cannot call the agent connectors.
5. Render via scripts/report.py as below. It embeds all assets and saves exclusive HTML/JSON pairs under reports/YYYY-MM-DD, adding _v2 etc. Keep prior outputs. Check metadata and open locally. Return absolute paths, actual coverage, as-of, limitations and evidence used.

## Report 02 · Company snapshot

For a single-company snapshot follow prompts/02_COMPANY_SNAPSHOT.md and framework/COMPANY_SNAPSHOT_METHODOLOGY.md. Use scripts/company_snapshot.py with templates/company_snapshot.html and the bundled vendor library. Save uppercase symbol HTML and _data.json together. Verify the LAURUSLABS acceptance file with python tests/snapshot_browser.py reports/2026-12-26/company_snapshot_LAURUSLABS.html. Use prompts/01_SECTOR_RS_SCAN.md as the Report 01 entry point. It forwards to the existing sector RS scan procedure.

## Scan input for sector RS and emerging leaders

- Save StockScan getSectorStrength as groups, ensuring all requested industries appear. For each exact industry use screenStocks with industries=[name], no filters and limit 100 as screen0, screen1, etc. Pair each with getSectorStrength(name, limit=100) as members0, members1, etc. Include only requested industries in this batch. If truncated, reconcile disjoint complete results before publication. Never silently sample.
- Request getRatios in batches of up to 20 unique company keys as ratio0, ratio20, etc. Use FIELDS in scripts/normalize_data.py, removing the unit suffix on Market Capitalization. Check provider dates and header IDs. Label undated latest metrics.
- For independent checks, confirm NSE identifiers by exact instrument search. Save searches as search or sSYMBOL, daily candles as benchmark for Nifty 500 and SYMBOL for stocks. Prefer 253 or more aligned sessions. Missing optional histories leave estimates unavailable. Use --note to disclose reuse or limitations.
- Run `python scripts/report.py scan data/raw/PREFIX "Bearings" --cap 1000 --rs 70 --sort rs`. Supply more quoted names as positional arguments. Optional --asc, --change, --name and --note. Apply filters at display time. Do not invoke the legacy build_dashboard.py for research runs.

## Research input for 01, 03 and 04

Normalize the evidence into a unique UTF-8 input JSON under data/raw. Include day (ISO market date), title, coverage, parameters, sources, warnings and methodology as plain strings. Include sections as a list of objects with heading, analysis, columns (string array) and rows (arrays matching column count, numeric values or null where appropriate). Include source references and periods. Validate each table against preserved evidence. Run `python scripts/report.py research INPUT.json --name sector_radar` with the correct prompt name. Use templates/research.html. For 04 read the user-supplied Indian Equity Research Playbook — Version 3 in framework/CHEETAH_INVESTMENT_PLAYBOOK_V3.md before research. Follow all six steps, the four lenses and required outputs A–H. If missing, request the original.

## Maintenance

Keep the existing visual design and small standard-library scripts. Run `python -m unittest discover -s tests` after changes. Run `python tests/browser.py reports/2026-12-26/sector_rs_scan.html` for the five-industry acceptance case. The browser regression uses specific companies and thresholds from that case. Existing dashboard and historical snapshots remain available separately.
