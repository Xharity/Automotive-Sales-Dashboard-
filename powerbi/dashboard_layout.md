# Power BI dashboard layout

Canvas 1280 × 720, theme `theme_automotive.json`. Light blue-grey page, white boxes. Each box: title with the finding, a one-line description, the visual, then the insight in a shaded strip below it. Copper marks problems only.

## Page 1: Sales performance

| Zone | Position (x, y, w, h) | Visual | Content |
|---|---|---|---|
| Header | 0, 0, 1280, 120 | Text | Headline and summary |
| KPI row | y 125, h 80, 5 cards | Cards | Revenue, Cars Sold, Average Price, 2024 Revenue with YoY (copper), Electric and Hybrid Share |
| Row 1 | y 215, h 245 | Combo (840 wide) + donut (400 wide) | Revenue by year with Revenue YoY % labels and Electric and Hybrid Share line; Share of Revenue by fuel type |
| Row 2 | y 470, h 240, w 405 each | Column, bar, stacked column | Revenue by month of year (Jan to Mar copper, Oct to Dec navy); Cars Sold by brand with Average Price; Revenue by city with Electric Share |

## Page 2: Models, dealers and customers

| Zone | Position (x, y, w, h) | Visual | Content |
|---|---|---|---|
| Header | 0, 0, 1280, 110 | Text + 3 cards | Top model, leading dealer, revenue share of 21 to 25 car sales |
| Row 1 | y 205, h 250, w 620 each | Table, matrix | Top 10 models by Revenue (Model Revenue Rank ≤ 10); dealer × city matrix with conditional formatting, weakest city per dealer outlined |
| Row 2 | y 465, h 245, w 620 each | Clustered column, line | Share of transactions and revenue by Deal Size; Returning Customer Share by year with a 50% reference line |
| Slicers | collapsible right panel | Year, Brand, City, Dealer |
