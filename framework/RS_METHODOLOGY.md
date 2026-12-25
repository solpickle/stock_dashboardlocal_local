# Indicator definitions

A simple holding-period return is 100 × (ending close / starting close − 1). Use consistent adjusted closes where verified and align trading dates. Record the actual endpoints. Industry-relative performance compares the stock with the provider industry return. It is not an industry percentile. Never infer unavailable performance from strength scores.

StockScan RS is proprietary. Weekly, one-, three- and six-month deltas are provider score points. Previous RS is current minus one-month change. Leader filters in config/settings.json default to RS ≥90, positive one-month change sorted descending, emerging RS ≥70 with change ≥15, RS ≥80 within 5% of the high, and former RS ≥80 with change ≤−15. RSI measures a different property and is unused.

StockScan strength uses its own membership, rank and status counts. A row represents an industry. Scanned counts every company returned by each unfiltered industry screen. Members counts the narrower strength list. The pipeline checks that every strength company key appears in its screen. Missing values are null, sort last and fail active numeric thresholds. A dash indicates unavailable data. Historical comparisons use earlier local market dates by company key and exact industry. No pre-launch observations are synthesized.

## Returns

The scanner uses StockScan period returns for both sides, in percentage units, computing 100 × ((100 + stock)/(100 + reference) − 1). Reference is Nifty 500 for 1, 3, 6 and 12 months or provider industry for 3 months. Rounded inputs constrain precision. For independent validation, scripts/compare_data.py uses 63 and 126 session intervals, the peak intraday high over the trailing 364 days excluding the starting boundary, simple means of 50 and 200 daily closes and 30 weekly closes. Calendar-month lookbacks can differ by one or more sessions. The 62-session sensitivity corresponds to 24 September for the December 2026 validation only. These comparisons are distinct from the daily chart. The chart divides stock close by Nifty 500 close and rebases the ratio to 100 at the start of 21, 63, 126 or 252 sessions. Endpoints above 100 indicate improvement. Missing aligned closes suppress that period. Volume ratio divides latest volume by the prior 20-session mean. The independent 200-session mean and close are shown beside provider data in stock detail.

Prefer verified adjusted data. Zerodha adjustment status is unconfirmed. Absolute daily changes over 25% flag possible corporate actions and exclude stage and rating. This heuristic can miss distortions. Raw prices and chart remain available for inspection.

## MarketRadar RS Rating

With 253 aligned closes, combine successive non-overlapping 63-session simple percentage returns, newest first, weighted 40%, 20%, 20%, 20%. Map ascending zero-based midrank i to round(1 + 98i/(N−1)). A broad representative universe must be verified explicitly via broadMarket=true in settings and at least minUniverse (default 500) eligible histories. Leave this disabled for targeted screens. No sector percentile is published. A future sector-only percentile must be called Sector RS Rank. This custom rating is independent of StockScan and IBD.

## Weinstein stage estimate

Aggregate daily bars by ISO week through the snapshot, including the latest week to date. Require 34 weekly bars. Slope is percentage change in the simple 30-week average over four weeks. Compare maximum highs and minimum lows of the latest four weeks with those of the preceding four.

- Stage 2 requires close above average, slope ≥2%, higher high and higher low.
- Stage 4 requires close below average, slope ≤−2%, lower high and lower low.
- For absolute slope below 2% and close within 5% of average, examine the 12-week return ending eight weeks ago. Stage 1 requires a decline greater than 10% and a non-decreasing low. Stage 3 requires a rise greater than 10% and a non-increasing high.
- All other cases are unclassified. stageSlope and band configure the 2% and 5% thresholds.

ROCE, operating margin, leverage, forensic score and valuation are separate fields. The research object reserves growth, cash flow, trend, execution and valuation notes for subsequent review.
