-- =====================================================================
-- Automotive Sales Analytics, Nigeria 2019 to 2024
-- 01  Star schema (grain: one row per sales transaction)
-- Engine: DuckDB (ANSI SQL; ports to SQL Server with minor type changes)
-- =====================================================================

DROP TABLE IF EXISTS fact_sale;
DROP TABLE IF EXISTS dim_model;
DROP TABLE IF EXISTS dim_vehicle_spec;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS dim_dealer;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_model (
    model_key         INTEGER PRIMARY KEY,
    brand             VARCHAR(20) NOT NULL,
    model             VARCHAR(30) NOT NULL,
    UNIQUE (brand, model)
);

-- Junk dimension: the specification a car was sold with
CREATE TABLE dim_vehicle_spec (
    spec_key          INTEGER PRIMARY KEY,
    body_type         VARCHAR(12) NOT NULL,
    fuel_type         VARCHAR(10) NOT NULL,
    transmission      VARCHAR(10) NOT NULL,
    is_electrified    BOOLEAN NOT NULL,                 -- Electric or Hybrid
    UNIQUE (body_type, fuel_type, transmission)
);

CREATE TABLE dim_region (
    region_key        INTEGER PRIMARY KEY,
    city              VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE dim_dealer (
    dealer_key        INTEGER PRIMARY KEY,
    dealer            VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE dim_date (
    date_key          INTEGER PRIMARY KEY,              -- yyyymmdd, every day 2019 to 2024
    full_date         DATE NOT NULL,
    year_no           SMALLINT NOT NULL,
    quarter_no        SMALLINT NOT NULL,
    month_no          SMALLINT NOT NULL,
    month_name        VARCHAR(3) NOT NULL
);

CREATE TABLE fact_sale (
    sale_id           INTEGER PRIMARY KEY,              -- source Car_ID
    date_key          INTEGER NOT NULL REFERENCES dim_date(date_key),
    model_key         INTEGER NOT NULL REFERENCES dim_model(model_key),
    spec_key          INTEGER NOT NULL REFERENCES dim_vehicle_spec(spec_key),
    region_key        INTEGER NOT NULL REFERENCES dim_region(region_key),
    dealer_key        INTEGER NOT NULL REFERENCES dim_dealer(dealer_key),
    customer_type     VARCHAR(10) NOT NULL,             -- New or Returning
    model_year        SMALLINT NOT NULL,
    units             SMALLINT NOT NULL,
    unit_price        DECIMAL(14,2) NOT NULL,           -- naira
    revenue           DECIMAL(16,2) NOT NULL            -- naira
);
