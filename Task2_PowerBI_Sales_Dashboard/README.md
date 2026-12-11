# Task 2 – Executive Sales & Profit Dashboard (Superstore)
**Tools:** Power BI (DAX, Power Query), Python (pandas, matplotlib)

- `PowerBI_Build_Guide.md` – Power Query (M) cleaning, star schema (Fact_Orders, Dim_Customer, Dim_Product, Dim_Date), DAX measures (`[Total Sales]`, `[Total Profit]`, `[Profit Margin %]`, `[YoY Sales Growth %]`) and visual layout.
- `Superstore_Interactive_Dashboard.html` – interactive executive dashboard (open in any browser): KPI cards, Year & Region slicers, monthly sales/profit trend, category/sub-category treemap, region performance and sub-category profit. All visuals filter together.
- `dashboard_report.py` – generates the executive PDF report from the data.
- `output/Superstore_Executive_Dashboard.pdf` – KPI cards, monthly sales trend, YoY growth, region & sub-category treemaps, profitability matrix, insights.

**Highlights:** Sales $2.30M, Profit $286K, Margin 12.5%, 2018 YoY +20.4%. Tables, Bookcases and Supplies are loss-making; Central has the lowest margin (7.9%).

Run: `python dashboard_report.py`
