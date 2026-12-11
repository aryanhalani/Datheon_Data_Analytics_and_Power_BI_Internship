# Power BI Build Guide – Superstore Executive Dashboard
Dataset: superstore_sales (2).csv  (806 non-order rows hain – Order Date blank wali rows Power Query me remove karo)

## 1. Power Query (M) – Get Data > Text/CSV > Transform Data
Fact_Orders query (advanced editor):
```
let
  Src = Csv.Document(File.Contents("C:\path\superstore_sales (2).csv"),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),
  H = Table.PromoteHeaders(Src),
  NoBlank = Table.SelectRows(H, each [Order Date] <> null and [Order Date] <> ""),   // removes 806 non-order rows (People/Returns sheet leftovers)
  Typed = Table.TransformColumnTypes(NoBlank,{{"Order Date",type date},{"Ship Date",type date},{"Sales",type number},{"Quantity",Int64.Type},{"Discount",type number},{"Profit",type number}},"en-US"),
  Out = Table.SelectColumns(Typed,{"Row ID","Order ID","Order Date","Ship Date","Ship Mode","Customer ID","Product ID","Region","State","City","Sales","Quantity","Discount","Profit"})
in Out
```
Dim_Customer: reference Fact -> keep Customer ID, Customer Name, Segment, Country, City, State, Postal Code, Region -> Remove Duplicates (Customer ID).
Dim_Product: reference -> Product ID, Category, Sub-Category, Product Name -> Remove Duplicates (Product ID). (Agar duplicate Product ID ke alag naam hon to Group By Product ID, first Name.)
Dim_Date: new blank query:
```
let S=#date(2015,1,1), E=#date(2018,12,31),
 L=List.Dates(S,Duration.Days(E-S)+1,#duration(1,0,0,0)),
 T=Table.FromList(L,Splitter.SplitByNothing(),{"Date"}),
 Y=Table.TransformColumnTypes(T,{{"Date",type date}}),
 A=Table.AddColumn(Y,"Year",each Date.Year([Date]),Int64.Type),
 B=Table.AddColumn(A,"Month No",each Date.Month([Date]),Int64.Type),
 C=Table.AddColumn(B,"Month",each Date.ToText([Date],"MMM"),type text),
 D=Table.AddColumn(C,"Quarter",each "Q"&Text.From(Date.QuarterOfYear([Date])),type text)
in D
```
Remove Customer/Product columns from Fact except IDs.

## 2. Model (Star Schema) – Model view
- Dim_Date[Date] 1→* Fact_Orders[Order Date]   (Mark Dim_Date as Date table)
- Dim_Customer[Customer ID] 1→* Fact_Orders[Customer ID]
- Dim_Product[Product ID] 1→* Fact_Orders[Product ID]
Single direction filters.

## 3. DAX Measures
```
Total Sales = SUM(Fact_Orders[Sales])
Total Profit = SUM(Fact_Orders[Profit])
Total Orders = DISTINCTCOUNT(Fact_Orders[Order ID])
Profit Margin % = DIVIDE([Total Profit],[Total Sales],0)
Sales LY = CALCULATE([Total Sales], SAMEPERIODLASTYEAR(Dim_Date[Date]))
YoY Sales Growth % = DIVIDE([Total Sales]-[Sales LY],[Sales LY],0)
Avg Order Value = DIVIDE([Total Sales],[Total Orders],0)
```

## 4. Visuals
Page 1 – Overview: 4 KPI Cards (Total Sales, Total Profit, Profit Margin %, Total Orders; YoY as card subtitle) | Line chart: Dim_Date[Month] axis, Total Sales (Year legend) | Column chart: Year vs Sales + YoY % | Slicers: Dim_Date[Date] (Between), Region (tile/dropdown).
Page 2 – Performance: Treemap (Region → Total Sales) | Treemap (Category > Sub-Category, Values = Total Sales, Tooltip = Profit Margin %) | Clustered column Category Sales vs Profit.
Page 3 – Profitability: Matrix (Rows Category>Sub-Category, Columns Region, Values Total Profit, Profit Margin %) with Conditional formatting (background color: red-yellow-green on Profit Margin %).
Sync slicers across pages (View > Sync slicers).

## 5. Export
File > Save As > Superstore_Dashboard.pbix ; File > Export > Export to PDF.
