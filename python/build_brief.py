"""
Write report/executive_brief.html (preview) and report/brief_content.json (read by build_pptx.js).
All figures were checked by validate_findings.py. Render page images with render_brief.py.
Layout: insight first in every box, then the chart. Colours from the original Power BI dashboard.
"""
import json
from pathlib import Path

import duckdb
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "automotive.duckdb"), read_only=True)
N = "₦"
top10 = con.execute("SELECT revenue_rank, brand, model, units, revenue, avg_price FROM vw_model "
                    "WHERE revenue_rank <= 10 ORDER BY revenue_rank").fetchall()
TOP10 = [[str(k), b, m, f"{int(u):,}", f"{N}{float(r) / 1e9:.2f}bn", f"{N}{float(p) / 1e6:.1f}m"] for k, b, m, u, r, p in top10]
TOP10_ROWS = "".join(f"<tr><td class=n>{a}</td><td>{b} {c}</td><td class=r>{d}</td><td class=r>{e}</td><td class=r>{f}</td></tr>"
                     for a, b, c, d, e, f in TOP10)

CSS = """
<style>
  @font-face { font-family: "Barlow Condensed"; src: url("../assets/fonts/barlow-condensed-latin-600-normal.woff2") format("woff2"); font-weight: 600; }
  @font-face { font-family: "Barlow Condensed"; src: url("../assets/fonts/barlow-condensed-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
  @font-face { font-family: "Barlow"; src: url("../assets/fonts/barlow-latin-400-normal.woff2") format("woff2"); font-weight: 400; }
  @font-face { font-family: "Barlow"; src: url("../assets/fonts/barlow-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
  @font-face { font-family: "Barlow"; src: url("../assets/fonts/barlow-latin-600-normal.woff2") format("woff2"); font-weight: 600; }
  @font-face { font-family: "Barlow"; src: url("../assets/fonts/barlow-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
  :root { --indigo: #3F4CB0; --navy: #17237C; --peri: #BCC2FA; --sky: #3EA2FF; --tint: #EEF0FD; --line: #D9DCEC;
          --copper: #C86F47; --copper-tint: #FBEDE6; --copper-ink: #9C4A25; --ink: #1E2233; --sub: #3A3F55; --page: #F6F7FC; }
  @page { size: 1600px 1680px; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Barlow", Arial, sans-serif; color: var(--ink); background: #fff; width: 1600px; font-variant-numeric: tabular-nums; }
  .page { width: 1600px; height: 1680px; position: relative; background: var(--page); }
  .band { padding: 40px 60px 0; }
  .meta { display: flex; justify-content: space-between; font-size: 15px; }
  .meta .where { font-weight: 600; color: var(--sub); }
  .meta .who { text-align: right; line-height: 1.45; }
  h1 { font-family: "Barlow Condensed", "Arial Narrow", sans-serif; font-weight: 700; font-size: 44px; line-height: 1.08; margin-top: 12px; max-width: 1400px; color: var(--ink); }
  .lede { font-size: 17.5px; line-height: 1.55; margin-top: 12px; max-width: 1360px; }
  .kpis { display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-top: 22px; }
  .kpis.three { grid-template-columns: repeat(3, 1fr); }
  .kpi { background: #fff; border-left: 7px solid var(--indigo); border-radius: 6px; padding: 13px 16px; box-shadow: 0 1px 2px rgba(23,35,124,.08); }
  .kpi.alert { background: var(--copper-tint); border-left-color: var(--copper); }
  .kpi .top { display: flex; justify-content: space-between; align-items: flex-start; }
  .kpi .l { font-size: 14px; font-weight: 600; padding-top: 3px; }
  .kpi .ic { width: 36px; height: 36px; border-radius: 50%; background: var(--tint); color: var(--indigo); display: flex; align-items: center; justify-content: center; flex: none; }
  .kpi .ic svg { width: 22px; height: 22px; }
  .kpi.alert .ic { background: #F6D8CA; color: var(--copper-ink); }
  .kpi .v { font-family: "Barlow Condensed", sans-serif; font-size: 38px; font-weight: 700; color: var(--ink); margin-top: -4px; line-height: 1.1; }
  .kpi.alert .v { color: var(--copper-ink); }
  .kpi .s { font-size: 14.5px; margin-top: 1px; font-weight: 600; }
  .content { padding: 20px 60px 0; }
  .hero { display: grid; grid-template-columns: 2fr 1fr; gap: 16px; height: 540px; }
  .row3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-top: 16px; height: 610px; }
  .quad { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 610px 560px; gap: 16px; }
  .card { background: #fff; border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }
  .card .head { padding: 15px 20px 0; }
  .card .k { font-size: 14px; font-weight: 600; color: var(--sub); }
  .card.alert .k { color: var(--copper-ink); }
  .card h3 { font-family: "Barlow Condensed", sans-serif; font-size: 25px; line-height: 1.1; font-weight: 700; margin-top: 3px; color: var(--ink); }
  .card .story { margin: 8px 16px 16px; padding: 13px 16px; background: #E6E9F4; border-radius: 6px; font-size: 17px; line-height: 1.45; font-weight: 600; color: #11141F; }
  .card.alert .story { background: #F8E1D5; }
  .card img { width: 100%; display: block; padding: 6px 10px 0; flex: 1 1 0; min-height: 0; object-fit: contain; }
  .card .sub { font-size: 14.5px; color: var(--sub); padding-top: 4px; font-weight: 500; }
  .card table { margin: 10px 20px 4px; width: auto; }
  .foot { position: absolute; left: 60px; right: 60px; bottom: 18px; font-size: 12.5px; color: var(--sub); display: flex; justify-content: space-between; }
  table { border-collapse: collapse; font-size: 16px; font-weight: 600; }
  th { text-align: left; background: #DFE3F2; padding: 8px 12px; font-weight: 700; color: var(--ink); }
  td { padding: 6.5px 12px; border-top: 1px solid var(--line); }
  td.n { color: var(--sub); width: 28px; }
  .r { text-align: right; }
  h2 { font-family: "Barlow Condensed", sans-serif; font-size: 28px; font-weight: 700; color: var(--ink); margin: 4px 0 10px; }
  .pairs { display: grid; gap: 10px; }
  .pair { background: #fff; display: grid; grid-template-columns: 0.9fr 1.55fr; border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; }
  .pair .f { background: #E6E9F4; padding: 11px 18px; font-weight: 700; font-size: 16.5px; line-height: 1.42; }
  .pair.alert .f { background: var(--copper-tint); }
  .pair .a { padding: 11px 18px; font-size: 16.5px; line-height: 1.42; font-weight: 600; }
  .pair.head { background: none; border: none; }
  .pair.head .f, .pair.head .a { background: none; font-family: "Barlow Condensed", sans-serif; font-size: 23px; font-weight: 700; color: var(--ink); padding: 0 18px 2px; }
  .two { display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin-top: 20px; align-items: start; }
  .panel { background: #fff; border: 1.5px solid var(--line); border-radius: 10px; padding: 16px 20px; }
  .panel p { font-size: 16px; line-height: 1.5; margin-bottom: 9px; font-weight: 500; }
  .panel.note { background: var(--copper-tint); border-color: #F0CDBB; margin-top: 16px; }
  .panel img { width: 100%; display: block; margin-top: 6px; }
  .panel .sub { font-size: 13px; color: var(--sub); }
</style>
"""

ICONS = {
    "money": '<rect x="2.5" y="6" width="19" height="12" rx="2"/><circle cx="12" cy="12" r="2.8"/><path d="M6 9.5v5M18 9.5v5"/>',
    "car": '<path d="M5 16V12l2-5h10l2 5v4"/><path d="M3.5 16h17v2.5h-17z"/><circle cx="7.5" cy="18.5" r="1.6"/><circle cx="16.5" cy="18.5" r="1.6"/><path d="M5 12h14"/>',
    "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.4"/>',
    "down": '<path d="M3 6l6 6 4-4 8 8"/><path d="M15 16h6v-6"/>',
    "bolt": '<path d="M13 2L5 13.5h6L10 22l8-11.5h-6z"/>',
    "star": '<path d="M12 3l2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-3-5.4 3 1.1-6-4.5-4.2 6.1-.8z"/>',
    "store": '<path d="M4 10v10h16V10"/><path d="M3 10l2-6h14l2 6z"/><path d="M10 20v-5h4v5"/>',
    "fleet": '<rect x="2.5" y="11" width="9" height="6" rx="1.5"/><rect x="12.5" y="11" width="9" height="6" rx="1.5"/><rect x="7.5" y="4" width="9" height="6" rx="1.5"/>',
}

SPEC = {"pages": []}


def kpi(l, v, s, icon, alert=False):
    SPEC["pages"][-1]["kpis"].append(dict(label=l, value=v, sub=s, icon=icon, alert=alert))
    svg = (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
           f'stroke-linejoin="round">{ICONS[icon]}</svg>')
    return (f'<div class="kpi{" alert" if alert else ""}"><div class="top"><div class="l">{l}</div><div class="ic">{svg}</div></div>'
            f'<div class="v">{v}</div><div class="s">{s}</div></div>')


def card(k, h3, story, img, sub, alert=False, table=None):
    SPEC["pages"][-1]["cards"].append(dict(kicker=k, title=h3, sub=sub, img=img, story=story, alert=alert, table=bool(table)))
    body = table if table else f'<img src="../images/dashboard/{img}" alt="{k}">'
    return (f'<div class="card{" alert" if alert else ""}"><div class="head"><div class="k">{k}</div><h3>{h3}</h3>'
            f'<div class="sub">{sub}</div></div>{body}<div class="story">{story}</div></div>')


def band(where, h1, lede, kpis=""):
    SPEC["pages"][-1].update(where=where, title=h1, lede=lede)
    return (f'<div class="band"><div class="meta"><div class="where">{where}</div>'
            f'<div class="who">Prepared by <b>Charity Umoh</b><br>Business Analyst, Business Intelligence</div></div>'
            f'<h1>{h1}</h1>{f"<p class=lede>{lede}</p>" if lede else ""}{kpis}</div>')


WHERE = "Vehicle sales in five Nigerian cities, 2019 to 2024"

# ---------------------------------------------------------------- Page 1
SPEC["pages"].append({"kpis": [], "cards": [], "layout": "hero"})
p1 = band(
    WHERE,
    "Revenue fell for two years, and the reason changed.",
    f"Across the five cities, the dataset recorded 12,925 vehicles sold for {N}334.95bn between 2019 and 2024. Revenue "
    f"peaked at {N}59.4bn in 2022 and fell to {N}55.2bn in 2024, 7.1% below the peak. Lower sales volume drove the 2023 "
    "decline. In 2024, the bigger factor was a lower average selling price. Over the same period, electric and hybrid "
    "vehicles grew from 47.3% of revenue in 2019 to 54.2% in 2024.",
    '<div class="kpis">'
    + kpi("Total revenue", f"{N}334.95bn", "2019 to 2024", "money")
    + kpi("Vehicles sold", "12,925", "in 1,000 transactions", "car")
    + kpi("Average selling price", f"{N}25.9m", "per vehicle", "tag")
    + kpi("Revenue in 2024", f"{N}55.2bn", "down 4.0% on 2023", "down", True)
    + kpi("Electric and hybrid", "54%", "of 2024 revenue", "bolt")
    + "</div>",
) + '<div class="content"><div class="hero">' + card(
    "Revenue by year", "Fewer cars drove the 2023 decline. A lower average price drove most of the 2024 decline.",
    f"In 2023, vehicles sold fell 7.1% and revenue fell 3.2%. In 2024, volumes fell just 1.1%, while the average "
    f"selling price fell from {N}26.9m to {N}26.1m. Revenue declined 4.0%.",
    "01_revenue_trend.png", "Revenue by year with change on the year before. The line is the electric and hybrid share of revenue.",
    True) + card(
    "Fuel mix", "Electric and hybrid vehicles accounted for 54% of 2024 revenue",
    "Across the full six years, the four fuel types each contributed roughly a quarter of revenue. The annual mix "
    "shifted over time, with electric and hybrid together accounting for more than half of revenue every year since 2021.",
    "02_fuel_donut.png", "Share of revenue by fuel type, 2019 to 2024") + '</div><div class="row3">' + "".join([
    card("Revenue by month", "The second half accounted for 56% of revenue",
         "Across the six years combined, Q4 generated 29.1% of revenue and Q1 generated 18.6%. November was the "
         "highest-revenue month and February the lowest.",
         "03_month_of_year.png", f"Revenue by month of the year, six years combined ({N}bn)"),
    card("Brand performance", "Hyundai led on units sold. Nissan led on average selling price.",
         f"Hyundai sold 1,454 vehicles at an average of {N}24.7m. Nissan sold 1,139 at an average of {N}29.7m and "
         "ranked fifth on revenue. All ten brands contributed between 8.4% and 11.1% of recorded revenue.",
         "04_brand.png", "Vehicles sold by brand, with average selling price"),
    card("City performance", "Port Harcourt led revenue and had the highest electric share",
         f"Port Harcourt generated {N}71.8bn, with electric vehicles accounting for 31.1% of its revenue. In Kano, "
         "hybrid vehicles accounted for 30.8% of city revenue. These differences give stock planners a starting "
         "point for reviewing the mix by city.",
         "05_city.png", "Revenue by city, with the electric share inside each bar"),
]) + "</div></div>"

# ---------------------------------------------------------------- Page 2
SPEC["pages"].append({"kpis": [], "cards": [], "layout": "quad"})
table = ('<table><tr><th></th><th>Model</th><th class=r>Vehicles</th><th class=r>Revenue</th><th class=r>Avg price</th></tr>'
         + TOP10_ROWS + "</table>")
p2 = band(
    WHERE,
    "Deals of 16 or more vehicles generated nearly two-thirds of revenue.",
    "Transactions involving 16 or more vehicles accounted for 41% of deals and 65% of revenue. The Hyundai Santa Fe "
    "was the top model by revenue, and SpeedHub led the dealers overall. Dealer performance varied by city, while the "
    "revenue share from returning customers fell from 52.9% in 2023 to 46.9% in 2024.",
    '<div class="kpis three">'
    + kpi("Top model", "Hyundai Santa Fe", f"{N}14.03bn from 485 vehicles", "star")
    + kpi("Leading dealer", "SpeedHub", f"{N}73.1bn at {N}27.4m a vehicle", "store")
    + kpi("Deals of 21 to 25 vehicles", "37% of revenue", "from 20% of transactions", "fleet")
    + "</div>",
) + '<div class="content"><div class="quad">' + "".join([
    card("Top models", "Santa Fe led revenue, while Sentra earned the most per vehicle among the top ten",
         f"The Hyundai Santa Fe generated {N}14.03bn from 485 vehicles. The Nissan Sentra ranked second at "
         f"{N}12.24bn from 386 vehicles, with the highest average selling price in the top ten at {N}31.7m. "
         "Together, the ten leading models accounted for 32.6% of revenue.",
         None, "Models ranked by revenue, 2019 to 2024", table=table),
    card("Dealer performance", "SpeedHub led overall, and dealer results varied by city",
         f"SpeedHub generated {N}73.1bn and recorded the highest average selling price among dealers at {N}27.4m. "
         f"DriveX generated {N}17.7bn in Ibadan and {N}9.1bn in Abuja. MegaMotors generated {N}17.5bn in Port "
         f"Harcourt and {N}9.2bn in Ibadan.",
         "06_dealer_city.png", f"Revenue by dealer and city, 2019 to 2024 ({N}bn). Each dealer's lowest city is outlined.", True),
    card("Deal size", "Deals of 21 to 25 vehicles generated 37% of revenue",
         "These deals accounted for 20.3% of transactions and 36.8% of revenue. At the other end, deals of one to "
         "five vehicles accounted for 21.5% of transactions and 4.9% of revenue.",
         "07_deal_size.png", "Share of transactions and share of revenue, by vehicles per transaction"),
    card("Returning customers", "Returning customers' share of revenue fell six percentage points in 2024",
         "Returning customers accounted for 47.9% of revenue over the six years. Their share reached 52.9% in 2023 "
         "before falling to 46.9% in 2024. Compare their deal count, average deal size and revenue to see what drove "
         "the change.",
         "08_returning.png", "Returning customers' share of revenue, by year", True),
]) + "</div></div>"

# ---------------------------------------------------------------- Page 3
SPEC["pages"].append({"kpis": [], "cards": [], "layout": "findings"})
pairs = [
    ("Revenue grew 13.1% in 2022, then declined in both following years.",
     "Break down the 2022 increase by model, dealer, city and deal size. For 2024, check how much of the drop in "
     "average selling price came from the mix of vehicles sold. Where pricing records are available, check how much "
     "came from price changes or discounts on comparable vehicles.", True),
    ("Deals of 16 or more vehicles generated 65% of revenue.",
     "Review the pipeline for large deals. Where customer-level records are available, assign account owners and "
     "track upcoming orders and repeat purchases.", False),
    ("Returning customers contributed a smaller share of revenue in 2024.",
     "Check whether returning customers made fewer purchases, bought fewer vehicles per deal or spent less per vehicle.", True),
    ("Dealer revenue varied substantially by city.",
     "Start with DriveX in Abuja and MegaMotors in Ibadan. Compare volumes, average selling prices and deal sizes with "
     "each dealer's stronger city to identify what explains the gap.", True),
    ("Q4 brought in 29.1% of revenue, and the fuel mix varied by city.",
     "Use the historical pattern to plan stock and cash requirements. Check recent unit sales, inventory turnover and "
     "margins before changing the electric allocation in Port Harcourt or the hybrid allocation in Kano.", False),
]
HOW = ["I modelled 1,000 vehicle sales transactions in DuckDB using a star schema with model, vehicle specification, "
       "city, dealer and date dimensions.",
       "I built 12 SQL views and eight data-quality checks, then used Python to recalculate 100 reported figures from "
       "the source file. All 100 matched the SQL results.",
       "I exported the model for Power BI with DAX measures and a report theme."]
NOTE = ["This case study uses a practice dataset. In 356 transactions, the recorded model year was later than the sale "
        "date. All 40 models appeared under more than one body type.",
        "I retained the records for revenue and volume analysis, where the totals reconciled, and excluded body type "
        "from the findings."]
p3 = band(WHERE, "Explain the revenue decline and protect large-deal revenue.", "") + \
    '<div class="content"><div class="pairs"><div class="pair head"><div class="f">Finding</div><div class="a">Proposed action</div></div>' + \
    "".join(f'<div class="pair{" alert" if al else ""}"><div class="f">{f}</div><div class="a">{a}</div></div>' for f, a, al in pairs) + \
    '</div><div class="two"><div><div class="panel"><h2>How I built it</h2>' + "".join(f"<p>{h}</p>" for h in HOW) + \
    '</div><div class="panel note"><h2>Data note</h2>' + "".join(f"<p>{n}</p>" for n in NOTE) + '</div></div>' + \
    '<div class="panel"><h2>Data model</h2><div class="sub">Star schema as it appears in Power BI model view: one fact table of sales, five dimensions, one-to-many relationships.</div>' \
    '<img src="../images/model_automotive.png" alt="Data model"></div></div></div>'

FOOT = [f"Practice dataset. Source: 1,000 vehicle sales transactions, January 2019 to December 2024. Every figure is reconciled between SQL and the raw file. {N}bn is billion naira; {N}m is million naira.",
        "A transaction is one sale record and can include up to 25 vehicles. Models are ranked by revenue.",
        "Practice dataset. Findings by body type are left out because of the source quirks described in the data note."]
pages = [p1, p2, p3]
body = "".join(f'<section class="page">{p}<div class="foot"><span>{FOOT[i]}</span><span>Page {i + 1} of 3</span></div></section>\n'
               for i, p in enumerate(pages))
html = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Automotive Sales Analytics</title>\n'
        + CSS + '</head>\n<body>\n' + body + '</body>\n</html>\n')
(ROOT / "report").mkdir(exist_ok=True)
(ROOT / "report" / "executive_brief.html").write_text(html)

for pg in SPEC["pages"]:
    for c in pg["cards"]:
        if c["img"]:
            w, h = Image.open(ROOT / "images" / "dashboard" / c["img"]).size
            c["aspect"] = h / w
SPEC["pages"][1]["top10"] = TOP10
SPEC["pages"][2].update(pairs=[dict(finding=f, action=a, alert=al) for f, a, al in pairs], how=HOW, note=NOTE)
mw, mh = Image.open(ROOT / "images" / "model_automotive.png").size
SPEC.update(model_aspect=mh / mw, icons=ICONS, footers=FOOT)
(ROOT / "report" / "brief_content.json").write_text(json.dumps(SPEC, indent=1))
print("brief written")
