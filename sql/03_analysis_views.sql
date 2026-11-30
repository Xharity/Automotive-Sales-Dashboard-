-- =====================================================================
-- 03  Analysis views: one per business question. Money is in naira.
-- =====================================================================

-- Q1. Headline figures
CREATE OR REPLACE VIEW vw_headline AS
SELECT SUM(revenue)                                   AS revenue,
       SUM(units)                                     AS units,
       COUNT(*)                                       AS transactions,
       ROUND(SUM(revenue) / SUM(units), 2)            AS avg_price,
       ROUND(SUM(units) * 1.0 / COUNT(*), 2)          AS units_per_transaction
FROM fact_sale;

-- Q2. Year by year, with change on the year before and the electrified share
CREATE OR REPLACE VIEW vw_yearly AS
WITH y AS (
    SELECT d.year_no,
           SUM(f.revenue)                                             AS revenue,
           SUM(f.units)                                               AS units,
           SUM(f.revenue) FILTER (WHERE v.is_electrified)             AS electrified_revenue,
           SUM(f.revenue) FILTER (WHERE v.fuel_type = 'Electric')     AS electric_revenue
    FROM fact_sale f
    JOIN dim_date d ON d.date_key = f.date_key
    JOIN dim_vehicle_spec v ON v.spec_key = f.spec_key
    GROUP BY d.year_no
)
SELECT year_no, revenue, units,
       LAG(revenue) OVER (ORDER BY year_no)                                         AS revenue_ly,
       ROUND((revenue / LAG(revenue) OVER (ORDER BY year_no) - 1) * 100, 1)         AS revenue_yoy_pct,
       ROUND((units * 1.0 / LAG(units) OVER (ORDER BY year_no) - 1) * 100, 1)       AS units_yoy_pct,
       ROUND(electrified_revenue / revenue, 4)                                      AS electrified_share,
       ROUND(electric_revenue / revenue, 4)                                         AS electric_share
FROM y;

-- Q3. Month of the year (all six years together) and quarter shares
CREATE OR REPLACE VIEW vw_month_of_year AS
SELECT d.month_no, d.month_name, d.quarter_no,
       SUM(f.revenue)                                                AS revenue,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 4)        AS share_of_revenue
FROM fact_sale f JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.month_no, d.month_name, d.quarter_no;

-- Q4. Fuel mix
CREATE OR REPLACE VIEW vw_fuel AS
SELECT v.fuel_type,
       SUM(f.revenue)                                                AS revenue,
       SUM(f.units)                                                  AS units,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 4)        AS share_of_revenue
FROM fact_sale f JOIN dim_vehicle_spec v ON v.spec_key = f.spec_key
GROUP BY v.fuel_type;

-- Q5. Brands: volume against value
CREATE OR REPLACE VIEW vw_brand AS
SELECT m.brand,
       SUM(f.units)                                                  AS units,
       SUM(f.revenue)                                                AS revenue,
       ROUND(SUM(f.revenue) / SUM(f.units), 2)                       AS avg_price,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 4)        AS share_of_revenue,
       RANK() OVER (ORDER BY SUM(f.units) DESC)                      AS units_rank,
       RANK() OVER (ORDER BY SUM(f.revenue) DESC)                    AS revenue_rank
FROM fact_sale f JOIN dim_model m ON m.model_key = f.model_key
GROUP BY m.brand;

-- Q6. Models ranked by revenue
CREATE OR REPLACE VIEW vw_model AS
SELECT m.brand, m.model,
       SUM(f.units)                                                  AS units,
       SUM(f.revenue)                                                AS revenue,
       ROUND(SUM(f.revenue) / SUM(f.units), 2)                       AS avg_price,
       RANK() OVER (ORDER BY SUM(f.revenue) DESC)                    AS revenue_rank
FROM fact_sale f JOIN dim_model m ON m.model_key = f.model_key
GROUP BY m.brand, m.model;

-- Q7. Cities, with the electric share of each city's revenue
CREATE OR REPLACE VIEW vw_region AS
SELECT r.city,
       SUM(f.revenue)                                                AS revenue,
       SUM(f.units)                                                  AS units,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 4)        AS share_of_revenue,
       ROUND(SUM(f.revenue) FILTER (WHERE v.fuel_type = 'Electric') / SUM(f.revenue), 4) AS electric_share,
       ROUND(SUM(f.revenue) FILTER (WHERE v.fuel_type = 'Hybrid') / SUM(f.revenue), 4)   AS hybrid_share
FROM fact_sale f
JOIN dim_region r ON r.region_key = f.region_key
JOIN dim_vehicle_spec v ON v.spec_key = f.spec_key
GROUP BY r.city;

-- Q8. Dealer by city: each dealer's best and weakest city
CREATE OR REPLACE VIEW vw_dealer_city AS
SELECT dl.dealer, r.city,
       SUM(f.revenue)                                                AS revenue,
       RANK() OVER (PARTITION BY dl.dealer ORDER BY SUM(f.revenue) DESC) AS rank_in_dealer
FROM fact_sale f
JOIN dim_dealer dl ON dl.dealer_key = f.dealer_key
JOIN dim_region r ON r.region_key = f.region_key
GROUP BY dl.dealer, r.city;

CREATE OR REPLACE VIEW vw_dealer AS
SELECT dl.dealer,
       SUM(f.revenue)                                                AS revenue,
       SUM(f.units)                                                  AS units,
       ROUND(SUM(f.revenue) / SUM(f.units), 2)                       AS avg_price,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 4)        AS share_of_revenue
FROM fact_sale f JOIN dim_dealer dl ON dl.dealer_key = f.dealer_key
GROUP BY dl.dealer;

-- Q9. Deal size: how many cars each transaction moves, and what each size brings in
CREATE OR REPLACE VIEW vw_deal_size AS
SELECT CASE WHEN units <= 5 THEN '1 to 5' WHEN units <= 10 THEN '6 to 10' WHEN units <= 15 THEN '11 to 15'
            WHEN units <= 20 THEN '16 to 20' ELSE '21 to 25' END                          AS deal_size,
       MIN(units)                                                    AS sort_order,
       COUNT(*)                                                      AS transactions,
       ROUND(COUNT(*) * 1.0 / SUM(COUNT(*)) OVER (), 4)              AS share_of_transactions,
       SUM(revenue)                                                  AS revenue,
       ROUND(SUM(revenue) / SUM(SUM(revenue)) OVER (), 4)            AS share_of_revenue
FROM fact_sale
GROUP BY 1;

-- Q10. New and returning customers by year
CREATE OR REPLACE VIEW vw_customer_year AS
SELECT d.year_no, f.customer_type,
       SUM(f.revenue)                                                AS revenue,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (PARTITION BY d.year_no), 4) AS share_of_year
FROM fact_sale f JOIN dim_date d ON d.date_key = f.date_key
GROUP BY d.year_no, f.customer_type;

-- Q11. Body type (read with the data note: the same model appears under several body types)
CREATE OR REPLACE VIEW vw_body_type AS
SELECT v.body_type,
       SUM(f.revenue)                                                AS revenue,
       ROUND(SUM(f.revenue) / SUM(SUM(f.revenue)) OVER (), 4)        AS share_of_revenue
FROM fact_sale f JOIN dim_vehicle_spec v ON v.spec_key = f.spec_key
GROUP BY v.body_type;
