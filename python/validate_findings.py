"""
Recompute every figure in the brief from the raw CSV with pandas and check it
against the SQL views. Exits 1 if any figure differs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "automotive.duckdb"), read_only=True)
q = lambda s: float(con.execute(s).fetchone()[0])  # noqa: E731

d = pd.read_csv(ROOT / "data" / "raw" / "automotive_sales.csv")
d["dt"] = pd.to_datetime(d.Date, format="%d/%m/%Y")
d["y"] = d.dt.dt.year
R = d.Total_Sales.sum()
U = d.Sales_Units.sum()
BN, M = 1e9, 1e6
rows = []


def check(name, a, b, fmt="{:,.1f}", tol=0.051):
    rows.append((name, fmt.format(a), fmt.format(b), "OK" if abs(a - b) < tol else "MISMATCH"))


# Headline
check("Revenue (bn)", q("SELECT revenue FROM vw_headline") / BN, R / BN, "{:,.2f}", 0.005)
check("Cars sold", q("SELECT units FROM vw_headline"), U, "{:,.0f}")
check("Transactions", q("SELECT transactions FROM vw_headline"), len(d), "{:,.0f}")
check("Average price per car (m)", q("SELECT avg_price FROM vw_headline") / M, R / U / M, "{:.2f}", 0.005)

# Years
yr = d.groupby("y").agg(rev=("Total_Sales", "sum"), u=("Sales_Units", "sum"))
for y in (2019, 2022, 2024):
    check(f"Revenue {y} (bn)", q(f"SELECT revenue FROM vw_yearly WHERE year_no={y}") / BN, yr.loc[y, "rev"] / BN)
for y in (2022, 2023, 2024):
    check(f"Revenue change {y} %", q(f"SELECT revenue_yoy_pct FROM vw_yearly WHERE year_no={y}"),
          100 * (yr.loc[y, "rev"] / yr.loc[y - 1, "rev"] - 1))
    check(f"Units change {y} %", q(f"SELECT units_yoy_pct FROM vw_yearly WHERE year_no={y}"),
          100 * (yr.loc[y, "u"] / yr.loc[y - 1, "u"] - 1))
for y in (2023, 2024):
    check(f"Average price {y} (m)", q(f"SELECT revenue / units FROM vw_yearly WHERE year_no={y}") / M, yr.loc[y, "rev"] / yr.loc[y, "u"] / M)
check("2022 is the peak year", 2022, yr.rev.idxmax(), "{:.0f}")
check("2024 below peak %", 100 * (1 - q("SELECT revenue FROM vw_yearly WHERE year_no=2024") / q("SELECT MAX(revenue) FROM vw_yearly")),
      100 * (1 - yr.loc[2024, "rev"] / yr.rev.max()))
el = d[d.Fuel_Type.isin(["Electric", "Hybrid"])].groupby("y").Total_Sales.sum() / yr.rev
for y in (2019, 2023, 2024):
    check(f"Electric and hybrid share {y} %", 100 * q(f"SELECT electrified_share FROM vw_yearly WHERE year_no={y}"), 100 * el.loc[y])
check("Electric and hybrid above half every year from 2021", 4, int((el.loc[2021:] > 0.5).sum()), "{:.0f}")
ele = d[d.Fuel_Type == "Electric"].groupby("y").Total_Sales.sum() / yr.rev
check("Electric share 2019 %", 100 * q("SELECT electric_share FROM vw_yearly WHERE year_no=2019"), 100 * ele.loc[2019])
check("Electric share 2023 %", 100 * q("SELECT electric_share FROM vw_yearly WHERE year_no=2023"), 100 * ele.loc[2023])

# Seasonality
qs = d.groupby(d.dt.dt.quarter).Total_Sales.sum() / R
check("Jan to Mar share %", 100 * q("SELECT SUM(share_of_revenue) FROM vw_month_of_year WHERE quarter_no=1"), 100 * qs.loc[1])
check("Oct to Dec share %", 100 * q("SELECT SUM(share_of_revenue) FROM vw_month_of_year WHERE quarter_no=4"), 100 * qs.loc[4])
check("Jul to Dec share %", 100 * q("SELECT SUM(share_of_revenue) FROM vw_month_of_year WHERE quarter_no>=3"), 100 * (qs.loc[3] + qs.loc[4]))
mo = d.groupby(d.dt.dt.month).Total_Sales.sum() / BN
check("February revenue (bn, lowest month)", q("SELECT MIN(revenue) FROM vw_month_of_year") / BN, mo.min())
check("February is the lowest month", 2, mo.idxmin(), "{:.0f}")
check("November revenue (bn, highest month)", q("SELECT MAX(revenue) FROM vw_month_of_year") / BN, mo.max())
check("November is the highest month", 11, mo.idxmax(), "{:.0f}")

# Fuel
fu = d.groupby("Fuel_Type").Total_Sales.sum() / R
for f in ("Hybrid", "Electric", "Petrol", "Diesel"):
    check(f"{f} share %", 100 * q(f"SELECT share_of_revenue FROM vw_fuel WHERE fuel_type='{f}'"), 100 * fu.loc[f])

# Brands
b = d.groupby("Brand").agg(rev=("Total_Sales", "sum"), u=("Sales_Units", "sum"))
b["avg"] = b.rev / b.u
for nm in ("Hyundai", "Nissan", "Kia", "BMW"):
    check(f"{nm} cars sold", q(f"SELECT units FROM vw_brand WHERE brand='{nm}'"), b.loc[nm, "u"], "{:,.0f}")
    check(f"{nm} average price (m)", q(f"SELECT avg_price FROM vw_brand WHERE brand='{nm}'") / M, b.loc[nm, "avg"] / M, "{:.1f}")
    check(f"{nm} revenue (bn)", q(f"SELECT revenue FROM vw_brand WHERE brand='{nm}'") / BN, b.loc[nm, "rev"] / BN)
check("Hyundai sold the most cars", 1, int(b.u.idxmax() == "Hyundai"), "{:.0f}")
check("Hyundai has the lowest average price", 1, int(b.avg.idxmin() == "Hyundai"), "{:.0f}")
check("Nissan has the highest average price", 1, int(b.avg.idxmax() == "Nissan"), "{:.0f}")
check("Nissan revenue rank", q("SELECT revenue_rank FROM vw_brand WHERE brand='Nissan'"),
      b.rev.rank(ascending=False).loc["Nissan"], "{:.0f}")
check("Nissan units rank", q("SELECT units_rank FROM vw_brand WHERE brand='Nissan'"), b.u.rank(ascending=False).loc["Nissan"], "{:.0f}")
check("Lowest brand share %", 100 * q("SELECT MIN(share_of_revenue) FROM vw_brand"), 100 * b.rev.min() / R)
check("Highest brand share %", 100 * q("SELECT MAX(share_of_revenue) FROM vw_brand"), 100 * b.rev.max() / R)

# Cities
c = d.groupby("Region").Total_Sales.sum()
ce = d[d.Fuel_Type == "Electric"].groupby("Region").Total_Sales.sum() / c
ch = d[d.Fuel_Type == "Hybrid"].groupby("Region").Total_Sales.sum() / c
check("Port Harcourt revenue (bn)", q("SELECT revenue FROM vw_region WHERE city='Port Harcourt'") / BN, c.loc["Port Harcourt"] / BN)
check("Port Harcourt share %", 100 * q("SELECT share_of_revenue FROM vw_region WHERE city='Port Harcourt'"), 100 * c.loc["Port Harcourt"] / R)
check("Port Harcourt electric share %", 100 * q("SELECT electric_share FROM vw_region WHERE city='Port Harcourt'"), 100 * ce.loc["Port Harcourt"])
check("Port Harcourt has the highest electric share", 1, int(ce.idxmax() == "Port Harcourt"), "{:.0f}")
check("Kano revenue (bn)", q("SELECT revenue FROM vw_region WHERE city='Kano'") / BN, c.loc["Kano"] / BN)
check("Kano hybrid share %", 100 * q("SELECT hybrid_share FROM vw_region WHERE city='Kano'"), 100 * ch.loc["Kano"])
check("Kano has the highest hybrid share", 1, int(ch.idxmax() == "Kano"), "{:.0f}")

# Models
m = d.groupby(["Brand", "Model"]).agg(rev=("Total_Sales", "sum"), u=("Sales_Units", "sum"))
m["avg"] = m.rev / m.u
top = m.sort_values("rev", ascending=False).head(10)
for (br, mdl), r in top.iterrows():
    check(f"{br} {mdl} revenue (bn)", q(f"SELECT revenue FROM vw_model WHERE brand='{br}' AND model='{mdl}' AND revenue_rank<=10") / BN,
          r.rev / BN, "{:.2f}", 0.005)
check("Top ten models share of revenue %", 100 * q("SELECT SUM(revenue) FROM vw_model WHERE revenue_rank<=10") / R, 100 * top.rev.sum() / R)
check("Sentra average price (m)", q("SELECT avg_price FROM vw_model WHERE model='Sentra'") / M, m.loc[("Nissan", "Sentra"), "avg"] / M)
check("Sentra highest average price in top ten", 1, int(top.avg.idxmax() == ("Nissan", "Sentra")), "{:.0f}")

# Dealers
dl = d.groupby("Dealer").agg(rev=("Total_Sales", "sum"), u=("Sales_Units", "sum"))
check("SpeedHub revenue (bn)", q("SELECT revenue FROM vw_dealer WHERE dealer='SpeedHub'") / BN, dl.loc["SpeedHub", "rev"] / BN)
check("SpeedHub average price (m)", q("SELECT avg_price FROM vw_dealer WHERE dealer='SpeedHub'") / M,
      dl.loc["SpeedHub", "rev"] / dl.loc["SpeedHub", "u"] / M)
check("SpeedHub has the highest average price of the dealers", 1, int((dl.rev / dl.u).idxmax() == "SpeedHub"), "{:.0f}")
check("SpeedHub leads on revenue", 1, int(dl.rev.idxmax() == "SpeedHub"), "{:.0f}")
dc = d.pivot_table(index="Dealer", columns="Region", values="Total_Sales", aggfunc="sum") / BN
for dealer, city in (("DriveX", "Ibadan"), ("DriveX", "Abuja"), ("MegaMotors", "Port Harcourt"), ("MegaMotors", "Ibadan")):
    check(f"{dealer} in {city} (bn)", q(f"SELECT revenue FROM vw_dealer_city WHERE dealer='{dealer}' AND city='{city}'") / BN, dc.loc[dealer, city])
check("DriveX best city is Ibadan", 1, int(dc.loc["DriveX"].idxmax() == "Ibadan"), "{:.0f}")
check("DriveX weakest city is Abuja", 1, int(dc.loc["DriveX"].idxmin() == "Abuja"), "{:.0f}")
check("MegaMotors weakest city is Ibadan", 1, int(dc.loc["MegaMotors"].idxmin() == "Ibadan"), "{:.0f}")
check("Lowest dealer and city cell (bn)", q("SELECT MIN(revenue) FROM vw_dealer_city") / BN, dc.values.min())
check("Highest dealer and city cell (bn)", q("SELECT MAX(revenue) FROM vw_dealer_city") / BN, dc.values.max())

# Deal size
ds = pd.cut(d.Sales_Units, [0, 5, 10, 15, 20, 25], labels=["a", "b", "c", "d", "e"])
for lab, sql in (("e", "21 to 25"), ("a", "1 to 5")):
    check(f"{sql} cars, share of transactions %", 100 * q(f"SELECT share_of_transactions FROM vw_deal_size WHERE deal_size='{sql}'"),
          100 * (ds == lab).mean())
    check(f"{sql} cars, share of revenue %", 100 * q(f"SELECT share_of_revenue FROM vw_deal_size WHERE deal_size='{sql}'"),
          100 * d[ds == lab].Total_Sales.sum() / R)
check("16 cars or more, share of transactions %", 100 * q("SELECT SUM(share_of_transactions) FROM vw_deal_size WHERE sort_order>=16"),
      100 * (d.Sales_Units >= 16).mean())
check("16 cars or more, share of revenue %", 100 * q("SELECT SUM(share_of_revenue) FROM vw_deal_size WHERE sort_order>=16"),
      100 * d[d.Sales_Units >= 16].Total_Sales.sum() / R)

# Customers
ct = d.groupby(["y", "Customer_Type"]).Total_Sales.sum().unstack()
rs = ct.Returning / ct.sum(axis=1)
for y in (2019, 2023, 2024):
    check(f"Returning share {y} %", 100 * q(f"SELECT share_of_year FROM vw_customer_year WHERE year_no={y} AND customer_type='Returning'"), 100 * rs.loc[y])
check("2023 is the only year returning passed half", 1, int((rs > 0.5).sum() == 1 and rs.idxmax() == 2023), "{:.0f}")
check("Returning share drop 2023 to 2024, points", 100 * (q("SELECT share_of_year FROM vw_customer_year WHERE year_no=2023 AND customer_type='Returning'") - q("SELECT share_of_year FROM vw_customer_year WHERE year_no=2024 AND customer_type='Returning'")), 100 * (rs.loc[2023] - rs.loc[2024]))
check("Returning share, all years %", 100 * q("SELECT SUM(revenue) FILTER (WHERE customer_type='Returning') / SUM(revenue) FROM vw_customer_year"),
      100 * ct.Returning.sum() / R)

# Data notes
check("Sales with model year after the sale year", q("SELECT COUNT(*) FROM fact_sale f JOIN dim_date d USING (date_key) WHERE f.model_year > d.year_no"),
      (d.Year > d.y).sum(), "{:.0f}")
check("Models sold under more than one body type", 40, int((d.groupby("Model").Body_Type.nunique() > 1).sum()), "{:.0f}")

out = pd.DataFrame(rows, columns=["figure", "sql_view", "pandas_raw", "status"])
print(out.to_string(index=False))
bad = (out.status != "OK").sum()
print(f"\n{len(out) - bad} of {len(out)} figures match")
sys.exit(1 if bad else 0)
