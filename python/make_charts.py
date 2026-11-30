"""
Dashboard charts drawn from the SQL views. Output: images/dashboard/*.png
Palette (from the original dashboard): indigo (core), navy (emphasis), periwinkle and sky blue tones, copper for problems only. Font: Barlow.
Money is in naira: bn = billion, m = million.
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "dashboard"
OUT.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "assets" / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
con = duckdb.connect(str(ROOT / "data" / "automotive.duckdb"), read_only=True)

# Colours from the original Power BI dashboard: indigo, navy, periwinkle, sky blue, with copper for problems
COPPER, COPPER_L, GRAPH, STEEL, STEEL_L, CRIMSON, INK = (
    "#3F4CB0", "#BCC2FA", "#17237C", "#3EA2FF", "#DDE1FB", "#C86F47", "#1E2233")
FAMILY = font_manager.FontProperties(fname=str(ROOT / "assets" / "fonts" / "barlow-400.ttf")).get_name()
plt.rcParams.update({"font.family": [FAMILY, "DejaVu Sans"], "font.size": 12, "font.weight": "bold", "axes.labelweight": "bold", "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
HERO, SMALL, HALF = (9.6, 3.6), (4.8, 3.55), (7.2, 3.6)
NAIRA = "₦"


def q(sql):
    return con.execute(sql).df()


def clean(ax):
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=180, facecolor="white")
    plt.close(fig)


def legend(ax, colors, labels, **kw):
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in colors], labels=labels, frameon=False,
              fontsize=11.2, **kw)


# ============================ Page 1: sales performance ============================
# 1. Hero: revenue by year (columns) with the electric and hybrid share of revenue (line)
df = q("SELECT * FROM vw_yearly ORDER BY year_no")
fig, ax = plt.subplots(figsize=HERO)
cols = [GRAPH if y == 2022 else CRIMSON if y == 2024 else COPPER for y in df.year_no]
ax.bar(df.year_no, df.revenue / 1e9, color=cols, width=0.55)
for r in df.itertuples():
    ax.text(r.year_no, r.revenue / 1e9 + 0.9, f"{NAIRA}{r.revenue / 1e9:.1f}bn", ha="center", fontsize=12.7,
            fontweight="bold")
    if r.year_no > 2019:
        ax.text(r.year_no, 3.0, f"{r.revenue_yoy_pct:+.1f}%", ha="center", fontsize=11.7, color="white",
                fontweight="bold")
ax.set_ylim(0, 84)
ax.set_yticks([])
ax.set_xticks(df.year_no)
ax.set_xticklabels(df.year_no, fontsize=12.7)
ax2 = ax.twinx()
ax2.plot(df.year_no, 100 * df.electrified_share, color=STEEL, lw=2.4, marker="o", ms=6, zorder=5)
for r in df.itertuples():
    ax2.text(r.year_no, 100 * r.electrified_share + 5, f"{100 * r.electrified_share:.0f}%", fontsize=11.7,
             color="#1F6FBF", fontweight="bold", ha="center")
ax2.set_ylim(-150, 64)   # keeps the share line in a band above the bars
ax2.set_yticks([])
clean(ax)
clean(ax2)
ax2.text(2018.55, 100 * df.electrified_share.iloc[0], "Electric and\nhybrid share", fontsize=10.8, color="#1F6FBF",
         ha="right", va="center")
ax.set_xlim(2017.75, 2024.5)
save(fig, "01_revenue_trend.png")

# 2. Revenue by fuel type (donut)
df = q("SELECT fuel_type, share_of_revenue, revenue FROM vw_fuel ORDER BY revenue DESC")
fig = plt.figure(figsize=SMALL)
ax = fig.add_axes([0.0, 0.0, 0.6, 1.0])
colors = {"Hybrid": STEEL, "Electric": GRAPH, "Petrol": COPPER, "Diesel": COPPER_L}
w, _ = ax.pie(df.share_of_revenue, colors=[colors[f] for f in df.fuel_type], startangle=90, counterclock=False,
              wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.6))
for wedge, v, f in zip(w, df.share_of_revenue, df.fuel_type):
    ang = np.deg2rad((wedge.theta1 + wedge.theta2) / 2)
    ax.text(0.79 * np.cos(ang), 0.79 * np.sin(ang), f"{100 * v:.0f}%", ha="center", va="center", fontsize=15,
            fontweight="bold", color=INK if f in ("Diesel",) else "white")
ax.text(0, 0.1, f"{NAIRA}335bn", ha="center", va="center", fontsize=19, fontweight="bold")
ax.text(0, -0.22, "2019 to 2024", ha="center", va="center", fontsize=12.5)
ax.set_xlim(-1.02, 1.02)
ax.set_ylim(-1.02, 1.02)
ax.set_aspect("equal")
fig.legend(w, [f"{f}   {100 * v:.1f}%" for f, v in zip(df.fuel_type, df.share_of_revenue)], frameon=False, fontsize=13.5,
           loc="center left", bbox_to_anchor=(0.6, 0.5), handlelength=1.1, handleheight=1.1, labelspacing=0.9)
fig.savefig(OUT / "02_fuel_donut.png", dpi=180, facecolor="white")
plt.close(fig)

# 3. Revenue by month of the year (six years combined)
df = q("SELECT * FROM vw_month_of_year ORDER BY month_no")
fig, ax = plt.subplots(figsize=SMALL)
cols = [CRIMSON if q_ == 1 else COPPER_L if q_ in (2, 3) else GRAPH for q_ in df.quarter_no]
ax.bar(range(12), df.revenue / 1e9, color=cols, width=0.7)
for i, r in df.iterrows():
    ax.text(i, r.revenue / 1e9 + 0.6, f"{r.revenue / 1e9:.0f}", ha="center", fontsize=10.5)
ax.set_xticks(range(12))
ax.set_xticklabels(df.month_name, fontsize=10.4)
ax.set_ylim(0, 44)
ax.set_yticks([])
clean(ax)
legend(ax, [CRIMSON, GRAPH], ["Jan to Mar", "Oct to Dec"], loc="upper left", ncol=2, bbox_to_anchor=(0, 1.04))
save(fig, "03_month_of_year.png")

# 4. Cars sold by brand, with average price
df = q("SELECT brand, units, avg_price FROM vw_brand ORDER BY units")
fig, ax = plt.subplots(figsize=(5.4, 3.5))
y = np.arange(len(df))
cols = [GRAPH if b == "Hyundai" else STEEL if b == "Nissan" else COPPER for b in df.brand]
ax.barh(y, df.units, color=cols, height=0.68)
for yy, r in zip(y, df.itertuples()):
    ax.text(r.units + 15, yy, f"{r.units:,.0f}   {NAIRA}{r.avg_price / 1e6:.1f}m", va="center", fontsize=14.6,
            fontweight="bold" if r.brand in ("Hyundai", "Nissan") else "normal")
ax.set_yticks(y)
ax.set_yticklabels(df.brand, fontsize=15.1)
ax.set_xlim(0, 2350)
ax.set_xticks([])
clean(ax)
save(fig, "04_brand.png")

# 5. Revenue by city, with the electric share
df = q("SELECT city, revenue, electric_share FROM vw_region ORDER BY revenue DESC")
fig, ax = plt.subplots(figsize=SMALL)
x = np.arange(len(df))
ax.bar(x, df.revenue / 1e9, color=[GRAPH if c == "Port Harcourt" else COPPER for c in df.city], width=0.6)
ax.bar(x, df.revenue / 1e9 * df.electric_share, color=STEEL, width=0.6)
for i, r in df.iterrows():
    ax.text(i, r.revenue / 1e9 + 1.2, f"{NAIRA}{r.revenue / 1e9:.1f}bn", ha="center", fontsize=13.8, fontweight="bold")
    ax.text(i, r.revenue / 1e9 * r.electric_share / 2, f"{100 * r.electric_share:.0f}%", ha="center", va="center",
            fontsize=13.4, color="white", fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels(["Port\nHarcourt" if c == "Port Harcourt" else c for c in df.city], fontsize=13.8)
ax.set_ylim(0, 86)
ax.set_yticks([])
clean(ax)
legend(ax, [COPPER, STEEL], ["Revenue", "Electric share"], loc="upper right", ncol=2)
save(fig, "05_city.png")

# ============================ Page 2: dealers and deals ============================
# 6. Dealer by city heatmap (naira bn)
df = q("SELECT dealer, city, revenue FROM vw_dealer_city")
grid = df.pivot(index="dealer", columns="city", values="revenue") / 1e9
order = q("SELECT dealer FROM vw_dealer ORDER BY revenue DESC").dealer.tolist()
grid = grid.loc[order, ["Port Harcourt", "Abuja", "Lagos", "Ibadan", "Kano"]]
fig, ax = plt.subplots(figsize=HALF)
cmap = LinearSegmentedColormap.from_list("c", ["#F3F4FE", COPPER_L, COPPER, GRAPH])
ax.imshow(grid.values, cmap=cmap, aspect="auto", vmin=8, vmax=18.5)
for i in range(grid.shape[0]):
    row = grid.values[i]
    for j in range(grid.shape[1]):
        v = row[j]
        weak = v == row.min()
        ax.text(j, i, f"{NAIRA}{v:.1f}bn", ha="center", va="center", fontsize=12.2,
                fontweight="bold" if v in (row.max(), row.min()) else "normal",
                color=INK if weak else ("white" if v >= 14.0 else INK))
        if weak:
            ax.add_patch(plt.Rectangle((j - 0.47, i - 0.47), 0.94, 0.94, fill=False, ec=CRIMSON, lw=2.6))
ax.set_xticks(range(5))
ax.set_xticklabels(grid.columns, fontsize=11.7)
ax.xaxis.tick_top()
ax.set_yticks(range(5))
ax.set_yticklabels(grid.index, fontsize=11.7)
clean(ax)
save(fig, "06_dealer_city.png")

# 7. Deal size: share of transactions against share of revenue
df = q("SELECT * FROM vw_deal_size ORDER BY sort_order")
fig, ax = plt.subplots(figsize=HALF)
x = np.arange(len(df))
ax.bar(x - 0.19, 100 * df.share_of_transactions, 0.36, color=STEEL_L)
ax.bar(x + 0.19, 100 * df.share_of_revenue, 0.36, color=[GRAPH if s == 21 else COPPER for s in df.sort_order])
for i, r in df.iterrows():
    ax.text(i - 0.19, 100 * r.share_of_transactions + 0.8, f"{100 * r.share_of_transactions:.0f}%", ha="center", fontsize=11.7)
    ax.text(i + 0.19, 100 * r.share_of_revenue + 0.8, f"{100 * r.share_of_revenue:.0f}%", ha="center", fontsize=11.7,
            fontweight="bold")
ax.set_xticks(x)
ax.set_xticklabels([f"{d}\nvehicles" for d in df.deal_size], fontsize=11.7)
ax.set_ylim(0, 42)
ax.set_yticks([])
clean(ax)
legend(ax, [STEEL_L, COPPER], ["Share of transactions", "Share of revenue"], loc="upper left")
save(fig, "07_deal_size.png")

# 8. Returning customers' share of revenue by year
df = q("SELECT year_no, share_of_year FROM vw_customer_year WHERE customer_type = 'Returning' ORDER BY year_no")
fig, ax = plt.subplots(figsize=HALF)
ax.axhline(50, color=STEEL_L, lw=1.2, ls="--")
ax.text(2024.35, 50.4, "Half of revenue", fontsize=10.7, color="#1F6FBF", ha="right", va="bottom")
ax.plot(df.year_no, 100 * df.share_of_year, color=COPPER, lw=2.4, marker="o", ms=6)
for r in df.itertuples():
    top = r.year_no == 2023
    ax.text(r.year_no, 100 * r.share_of_year + (0.9 if r.share_of_year < 0.5 or top else -1.8),
            f"{100 * r.share_of_year:.1f}%", ha="center", fontsize=11.7, fontweight="bold" if top else "normal",
            color=GRAPH if top else INK)
ax.scatter([2023], [100 * df[df.year_no == 2023].share_of_year.iloc[0]], s=70, color=GRAPH, zorder=5)
ax.set_xticks(df.year_no)
ax.set_xticklabels(df.year_no, fontsize=12.2)
ax.set_ylim(40, 56)
ax.set_yticks([])
ax.set_xlim(2018.6, 2024.5)
clean(ax)
save(fig, "08_returning.png")
print("8 charts written")
