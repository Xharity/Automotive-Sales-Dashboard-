# Automotive Sales Analytics, Nigeria (2019 to 2024)

**Charity Umoh, Business Analyst | Business Intelligence**

**Power BI | Power Query | DAX | SQL | Python**

A six year review of **₦334.95bn in vehicle sales**: 12,925 cars, 10 brands, 5 cities and 5 dealers. I cleaned and prepared the data, modelled it as a star schema in Power BI with DAX measures and built the report. I answered each question with SQL, reconciled every reported figure in Python, and wrote the findings up as a three page brief, delivered as an editable PowerPoint file.

**The question:** why did revenue fall for two years, and where is it coming from?

Practice dataset.

![Executive brief, page 1](images/brief_page1.png)

[Download the full brief (PowerPoint, editable)](report/executive_brief.pptx)

---

## Project overview

Management needed to understand why vehicle revenue fell for two years running and where revenue now comes from, by brand, fuel type, city, dealer and customer, so sales and stock decisions rest on the numbers.

## Tools and technologies

| Stage | Tools |
|---|---|
| Data source | One CSV extract of 1,000 sales transactions, 2019 to 2024 |
| Data cleaning and preparation | Python (pandas), SQL, Power Query |
| Data model | Star schema: one fact table and five dimension tables |
| Measures | DAX |
| Visualisation | Power BI report pages, theme and layout; three page PowerPoint brief |
| Validation | SQL data quality checks and a Python script that recalculates every reported figure |

## Data cleaning and preparation

1. Converted sale dates (day, month, year) from text to date values.
2. Removed extra spaces from brand and model names.
3. Built a vehicle table that combines body type, fuel type and transmission, with a flag for electric and hybrid cars, plus city, dealer and date tables.
4. Ran eight data quality checks before loading the model. Six must pass: row counts match the source file, no duplicate sale IDs, revenue equals units times unit price, revenue reconciles to the naira, every sale falls between 2019 and 2024 and units sit between 1 and 25. Two are flagged for the reader: 356 sales with a model year later than the sale year and 40 models sold under more than one body type.

## Power BI

| Part | What I built | Files |
|---|---|---|
| Power BI report | My original report | [`automotive sales perf.pbix`](automotive%20sales%20perf.pbix) |
| Power Query | Loads the six cleaned model tables with the correct data types | [`data/model/`](data/model/) |
| Data model | Star schema: `fact_sale` with `dim_model`, `dim_vehicle_spec`, `dim_region`, `dim_dealer` and `dim_date` | [`images/model_automotive.png`](images/model_automotive.png) |
| DAX measures | Revenue, cars sold, average price, revenue last year, year on year change, electric and hybrid share, returning customer share and model revenue rank | [`powerbi/measures.dax`](powerbi/measures.dax) |
| Report | Two pages, sales performance, then models, dealers and customers: KPI cards across the top and each visual in its own box with its insight below it | [`powerbi/dashboard_layout.md`](powerbi/dashboard_layout.md) |
| Theme | Blue, with copper kept for problem areas only | [`powerbi/theme_automotive.json`](powerbi/theme_automotive.json) |

![Data model](images/model_automotive.png)

## Analysis areas

1. Revenue and cars sold by year, and why revenue fell after 2022.
2. The share of revenue from electric and hybrid cars.
3. How revenue spreads across the year.
4. Brands and models by volume, price and revenue.
5. Cities, dealers and returning customers.

## What the data shows

| Theme | Finding | Evidence |
|---|---|---|
| Revenue by year | 2022 was the only year of growth | Up 13.1% to ₦59.4bn, then down 3.2% and 4.0% to ₦55.2bn, 7.1% below the peak |
| Why 2024 fell | Lower prices, not just fewer cars | Cars sold fell 1.1% but revenue fell 4.0%; average price ₦26.9m to ₦26.1m |
| Fuel | Electric and hybrid now earn more than half | 47.3% of revenue in 2019, 54.2% in 2024, above half every year since 2021 |
| Seasonality | Sales build towards the end of the year | January to March 18.6% of revenue, October to December 29.1% |
| Brands | Volume and value differ | Hyundai sold the most (1,454) at the lowest price (₦24.7m); Nissan the highest price (₦29.7m) |
| Cities | Port Harcourt earns the most and leads on electric | ₦71.8bn, 21.4% of revenue; 31.1% of its revenue electric |
| Models | Ten models earned a third of revenue | 32.6%; Hyundai Santa Fe first at ₦14.03bn |
| Dealers | Every dealer has a weak city | DriveX ₦17.7bn in Ibadan, ₦9.1bn in Abuja; MegaMotors ₦17.5bn in Port Harcourt, ₦9.2bn in Ibadan |
| Deal size | Big deals carry the revenue | Sales of 16 or more cars: 40.8% of transactions, 64.9% of revenue |
| Customers | Returning customers passed half only in 2023 | 52.9% in 2023, 46.9% in 2024; 47.9% over six years |

## Proposed actions

1. **Explain the revenue decline.** Break down the 2022 increase by model, dealer, city and deal size. For 2024, check how much of the drop in average selling price came from the mix of vehicles sold, and, where pricing records exist, how much came from price changes or discounts.
2. **Protect revenue from large deals.** Review the pipeline for deals of 16 or more vehicles; where customer records exist, assign account owners and track upcoming orders and repeat purchases.
3. **Understand the drop in returning customers.** Check whether returning customers made fewer purchases, bought fewer vehicles per deal or spent less per vehicle.
4. **Close the dealer gaps by city.** Start with DriveX in Abuja and MegaMotors in Ibadan, comparing volumes, prices and deal sizes with each dealer's stronger city.
5. **Plan for a year that builds towards the end.** Use the Q4 pattern for stock and cash planning, and check recent unit sales, inventory turnover and margins before changing the electric mix in Port Harcourt or the hybrid mix in Kano.

![Executive brief, page 2](images/brief_page2.png)

![Executive brief, page 3](images/brief_page3.png)

---

## How I validated it

| Layer | What it does | Files |
|---|---|---|
| **Database** | Star schema in DuckDB: `fact_sale` (1,000 rows) with `dim_model`, `dim_vehicle_spec`, `dim_region`, `dim_dealer` and `dim_date` | [`sql/01_create_schema.sql`](sql/01_create_schema.sql), [`sql/02_load_from_staging.sql`](sql/02_load_from_staging.sql) |
| **SQL** | 12 views, one per question, using CTEs and window functions (`LAG`, `RANK`, `SUM() OVER`, `FILTER`) | [`sql/03_analysis_views.sql`](sql/03_analysis_views.sql) |
| **Data quality** | 8 checks: 6 blocking (row counts, duplicates, revenue reconciliation, dates, units), 2 flags | [`sql/04_data_quality_checks.sql`](sql/04_data_quality_checks.sql) |
| **Python** | Build pipeline, 100 figure reconciliation, charts, data model diagram, brief (HTML preview and PowerPoint) | [`python/`](python/) |

### Run it

```bash
pip install duckdb pandas matplotlib playwright
cd python
python build_database.py      # builds data/automotive.duckdb, runs quality checks, exports data/model/*.csv
python validate_findings.py   # 100 figures; exits 1 on any mismatch
python make_charts.py
python draw_data_model.py     # Power BI model view style, needs Playwright and Chrome
python build_brief.py         # HTML preview + report/brief_content.json
python render_brief.py        # page images for this README
node build_pptx.js            # report/executive_brief.pptx (needs pptxgenjs and sharp)
```

### Data notes

- This is a practice dataset, not real dealer records. Revenue equals units times unit price on every row.
- 356 of the 1,000 sales show a model year later than the sale date, and all 40 models appear under more than one body type (the Elantra is listed as a truck, for example). I kept these rows but left body type out of the findings.
- Money is in naira: bn is billion, m is million.
