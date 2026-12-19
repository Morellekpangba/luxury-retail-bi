-- Annual review. Ratios are calculated after aggregation.
SELECT substr(period,1,4) AS year, sum(tickets) AS volume,
       sum(revenue) AS net_sales, sum(contribution) AS contribution,
       round(100.0*sum(contribution)/sum(revenue),2) AS margin_pct,
       round(100.0*sum(returns)/sum(tickets),2) AS return_pct
FROM monthly GROUP BY year;

-- Rank segments by additional returns, including volume effects.
WITH segments AS (
    SELECT channel, category,
           sum(CASE WHEN period LIKE '2024-%' THEN returns ELSE 0 END) AS old_returns,
           sum(CASE WHEN period LIKE '2025-%' THEN returns ELSE 0 END) AS new_returns,
           sum(CASE WHEN period LIKE '2024-%' THEN tickets ELSE 0 END) AS old_volume,
           sum(CASE WHEN period LIKE '2025-%' THEN tickets ELSE 0 END) AS new_volume
    FROM monthly GROUP BY channel, category
)
SELECT *, new_returns-old_returns AS increase,
       round(new_returns-new_volume*1.0*old_returns/old_volume,1) AS rate_effect
FROM segments ORDER BY increase DESC;

-- Three percentage points fewer returns, uniform effect across tickets.
SELECT count(*)*0.03 AS retained_units,
       round(0.03*sum(paid-cost+18)) AS incremental_contribution
FROM economics WHERE period LIKE '2025-%'
AND category='Prêt-à-porter' AND channel='Web';
