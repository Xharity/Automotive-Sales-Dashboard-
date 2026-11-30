"""
Build the Automotive Sales Analytics database in DuckDB.

Steps
    1. Stage automotive_sales.csv (dates parsed)
    2. Run sql/01 to sql/03: schema, load, analysis views
    3. Run sql/04: stop if a blocking check fails, log the flags
    4. Export model tables to data/model/*.csv for Power BI

Usage
    python build_database.py
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
SQL = ROOT / "sql"
DB = ROOT / "data" / "automotive.duckdb"
EXPORT = ROOT / "data" / "model"
MODEL_TABLES = ["fact_sale", "dim_model", "dim_vehicle_spec", "dim_region", "dim_dealer", "dim_date"]
log = logging.getLogger("build")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    stg_sales = pd.read_csv(RAW / "automotive_sales.csv")
    stg_sales["sale_date"] = pd.to_datetime(stg_sales["Date"], format="%d/%m/%Y").dt.date
    log.info("Staged %s sales", f"{len(stg_sales):,}")

    DB.unlink(missing_ok=True)
    con = duckdb.connect(str(DB))
    con.execute("CREATE TABLE stg_sales AS SELECT * FROM stg_sales")
    for f in ("01_create_schema.sql", "02_load_from_staging.sql", "03_analysis_views.sql"):
        log.info("Running %s", f)
        con.execute((SQL / f).read_text())

    checks = con.execute((SQL / "04_data_quality_checks.sql").read_text()).df()
    for r in checks.itertuples():
        log.info("DQ %-8s %-45s %s", r.level, r.check_name, r.failures)
    if checks.query("level == 'Blocking'").failures.sum() > 0:
        log.error("Blocking data quality check failed. Model not exported.")
        return 1

    EXPORT.mkdir(parents=True, exist_ok=True)
    for t in MODEL_TABLES:
        con.execute(f"COPY {t} TO '{EXPORT / (t + '.csv')}' (HEADER, DELIMITER ',')")
        log.info("Exported %-16s %s rows", t, f"{con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:,}")
    con.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
