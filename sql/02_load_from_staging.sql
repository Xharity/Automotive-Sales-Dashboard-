-- =====================================================================
-- 02  Load the star schema from stg_sales
-- =====================================================================
INSERT INTO dim_model
SELECT ROW_NUMBER() OVER (ORDER BY brand, model), brand, model
FROM (SELECT DISTINCT TRIM(Brand) AS brand, TRIM(Model) AS model FROM stg_sales) m;

INSERT INTO dim_vehicle_spec
SELECT ROW_NUMBER() OVER (ORDER BY body_type, fuel_type, transmission), body_type, fuel_type, transmission,
       fuel_type IN ('Electric', 'Hybrid')
FROM (SELECT DISTINCT Body_Type AS body_type, Fuel_Type AS fuel_type, Transmission AS transmission FROM stg_sales) s;

INSERT INTO dim_region SELECT ROW_NUMBER() OVER (ORDER BY city), city FROM (SELECT DISTINCT Region AS city FROM stg_sales) r;
INSERT INTO dim_dealer SELECT ROW_NUMBER() OVER (ORDER BY dealer), dealer FROM (SELECT DISTINCT Dealer AS dealer FROM stg_sales) d;

INSERT INTO dim_date
SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d, year(d), quarter(d), month(d), strftime(d, '%b')
FROM (SELECT CAST(r AS DATE) AS d FROM range(DATE '2019-01-01', DATE '2025-01-01', INTERVAL 1 DAY) t(r)) c;

INSERT INTO fact_sale
SELECT s.Car_ID,
       CAST(strftime(s.sale_date, '%Y%m%d') AS INTEGER),
       m.model_key, v.spec_key, r.region_key, dl.dealer_key,
       s.Customer_Type, s.Year, s.Sales_Units, s.Unit_Price, s.Total_Sales
FROM stg_sales s
JOIN dim_model m        ON m.brand = TRIM(s.Brand) AND m.model = TRIM(s.Model)
JOIN dim_vehicle_spec v ON v.body_type = s.Body_Type AND v.fuel_type = s.Fuel_Type AND v.transmission = s.Transmission
JOIN dim_region r       ON r.city = s.Region
JOIN dim_dealer dl      ON dl.dealer = s.Dealer;
