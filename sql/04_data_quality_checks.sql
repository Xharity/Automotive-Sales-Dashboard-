-- =====================================================================
-- 04  Data quality checks
-- "Blocking" checks must return 0. "Flag" checks report known quirks in the
-- source that stay visible in the report.
-- =====================================================================
SELECT 'Blocking' AS level, 'Row count matches staging' AS check_name,
       ABS((SELECT COUNT(*) FROM fact_sale) - (SELECT COUNT(*) FROM stg_sales)) AS failures
UNION ALL
SELECT 'Blocking', 'Duplicate sale IDs', COUNT(*) - COUNT(DISTINCT sale_id) FROM fact_sale
UNION ALL
SELECT 'Blocking', 'Revenue differs from units x unit price (over 1 naira)',
       COUNT(*) FROM fact_sale WHERE ABS(revenue - units * unit_price) > 1
UNION ALL
SELECT 'Blocking', 'Revenue reconciles to staging (naira)',
       CAST(ABS((SELECT SUM(revenue) FROM fact_sale) - (SELECT SUM(Total_Sales) FROM stg_sales)) AS INTEGER)
UNION ALL
SELECT 'Blocking', 'Sales dated outside 2019 to 2024', COUNT(*) FROM stg_sales WHERE year(sale_date) NOT BETWEEN 2019 AND 2024
UNION ALL
SELECT 'Blocking', 'Units outside 1 to 25', COUNT(*) FROM fact_sale WHERE units NOT BETWEEN 1 AND 25
UNION ALL
SELECT 'Flag', 'Model year later than the sale year',
       COUNT(*) FROM fact_sale f JOIN dim_date d ON d.date_key = f.date_key WHERE f.model_year > d.year_no
UNION ALL
SELECT 'Flag', 'Models sold under more than one body type',
       COUNT(*) FROM (SELECT model_key FROM fact_sale f JOIN dim_vehicle_spec v USING (spec_key)
                      GROUP BY model_key HAVING COUNT(DISTINCT v.body_type) > 1) x;
