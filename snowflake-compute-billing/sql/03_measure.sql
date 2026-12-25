-- 03_measure.sql: credits actually billed to each POC warehouse (last 24 hours).
-- Rows showed up within two minutes in our run. Re-run if one is missing.
SELECT warehouse_name AS wh,
       SUM(credits_used_compute) AS credits,
       ROUND(SUM(credits_used_compute) / 0.0225, 1) AS vs_gen2
FROM TABLE(COMPUTE_BILLING_POC.INFORMATION_SCHEMA.WAREHOUSE_METERING_HISTORY(DATEADD('day', -1, CURRENT_TIMESTAMP())))
WHERE warehouse_name LIKE 'POC_%'
GROUP BY warehouse_name
ORDER BY credits;
