# Automotive Sales Analytics, Nigeria (2019 to 2024)

**Charity Umoh, Business Analyst | Business Intelligence**

A six-year review of **₦334.95bn in vehicle sales**: 12,925 cars, 10 brands, 5 cities and 5 dealers. I modelled the sales as a star schema, answered each question with SQL, reconciled every reported figure in Python, and wrote it up as a three page brief, delivered as an editable PowerPoint file.

**The question:** why did revenue fall for two years, and where is it coming from?

Practice dataset.

![Executive brief, page 1](images/brief_page1.png)

[Download the full brief (PowerPoint, editable)](report/executive_brief.pptx)

---

## What the data shows

| Theme | Finding | Evidence |
|---|---|---|
| Revenue by year | 2022 was the only year of growth | Up 13.1% to ₦59.4bn, then down 3.2% and 4.0% to ₦55.2bn, 7.1% below the peak |
| Why 2024 fell | Lower prices, not just fewer cars | Cars sold fell 1.1% but revenue fell 4.0%; average price ₦26.9m to ₦26.1m |
| Fuel | Electric and hybrid now earn more than half | 47.3% of revenue in 2019, 54.2% in 2024, above half every year since 2021 |
| Seasonality | The year is back-loaded | January to March 18.6% of revenue, October to December 29.1% |
| Brands | Volume and value differ | Hyundai sold the most (1,454) at the lowest price (₦24.7m); Nissan the highest price (₦29.7m) |
| Cities | Port Harcourt earns the most and leads on electric | ₦71.8bn, 21.4% of revenue; 31.1% of its revenue electric |
| Models | Ten models earned a third of revenue | 32.6%; Hyundai Santa Fe first at ₦14.03bn |
| Dealers | Every dealer has a weak city | DriveX ₦17.7bn in Ibadan, ₦9.1bn in Abuja; MegaMotors ₦17.5bn in Port Harcourt, ₦9.2bn in Ibadan |
| Deal size | Big deals carry the revenue | Sales of 16 or more cars: 40.8% of transactions, 64.9% of revenue |
| Customers | Returning customers passed half only in 2023 | 52.9% in 2023, 46.9% in 2024; 47.9% over six years |

## Proposed actions

1. **Explain the revenue decline.** Break down the 2022 increase by model, dealer, city and deal size. For 2024, check how much of the drop in average selling price came from the mix of vehicles sold, and, where pricing records exist, how much came from price changes or discounts.
2. **Protect large-deal revenue.** Review the pipeline for deals of 16 or more vehicles; where customer records exist, assign account owners and track upcoming orders and repeat purchases.
3. **Understand the returning-customer drop.** Check whether returning customers made fewer purchases, bought fewer vehicles per deal or spent less per vehicle.
4. **Close the dealer gaps by city.** Start with DriveX in Abuja and MegaMotors in Ibadan, comparing volumes, prices and deal sizes with each dealer's stronger city.
5. **Plan for a back-loaded year.** Use the Q4 pattern for stock and cash planning, and check recent unit sales, inventory turnover and margins before changing the electric mix in Port Harcourt or the hybrid mix in Kano.

![Executive brief, page 2](images/brief_page2.png)

![Executive brief, page 3](images/brief_page3.png)

---

## How I built it

| Layer | What it does | Files |
|---|---|---|
| **Database** | Star schema in DuckDB: `fact_sale` (1,000 rows) with `dim_model`, `dim_vehicle_spec`, `dim_region`, `dim_dealer` and `dim_date` | [`sql/01_create_schema.sql`](sql/01_create_schema.sql), [`sql/02_load_from_staging.sql`](sql/02_load_from_staging.sql) |
| **SQL** | 12 views, one per question, using CTEs and window functions (`LAG`, `RANK`, `SUM() OVER`, `FILTER`) | [`sql/03_analysis_views.sql`](sql/03_analysis_views.sql) |
| **Data quality** | 8 checks: 6 blocking (row counts, duplicates, revenue reconciliation, dates, units), 2 flags | [`sql/04_data_quality_checks.sql`](sql/04_data_quality_checks.sql) |
| **Python** | Build pipeline, 100 figure reconciliation, charts, data model diagram, brief (HTML preview and PowerPoint) | [`python/`](python/) |
| **Power BI** | Original report, model export, DAX measures (YoY, electric share, deal size), theme and layout | [`automotive sales perf.pbix`](automotive%20sales%20perf.pbix), [`powerbi/`](powerbi/) |

![Data model](images/model_automotive.png)

### Run it

```bash
pip install duckdb pandas matplotlib playwright
cd python
python build_database.py      # builds data/automotive.duckdb, runs quality checks, exports data/model/*.csv
python validate_findings.py   # 100 figures; exits 1 on any mismatch
python make_charts.py
python draw_data_model.py     # Power BI model view style, needs Playwright + Chrome
python build_brief.py         # HTML preview + report/brief_content.json
python render_brief.py        # page images for this README
node build_pptx.js            # report/executive_brief.pptx (needs pptxgenjs and sharp)
```

### Data notes

- This is a practice dataset, not real dealer records. Revenue equals units times unit price on every row.
- 356 of the 1,000 sales show a model year later than the sale date, and all 40 models appear under more than one body type (the Elantra is listed as a truck, for example). I kept these rows but left body type out of the findings.
- Money is in naira: bn is billion, m is million.
