# Sales analytics dashboard

![Sales performance 2025](dashboard.png)

**The question:** where does revenue come from, and is it growing for a reason we can repeat?

A one-page view of a year of sales for an invented Egyptian retailer: revenue, order volume, average
order value, the monthly trend, the categories that carry the business and the regional split.

## Headline numbers (FY2025, sample data)

| Measure | Value |
| --- | --- |
| Total revenue | EGP 6,336,278 |
| Orders | 4,078 |
| Average order value | EGP 1,554 |
| Units sold | 5,687 |
| Gross margin | 34.1% |
| Top category | Home & Kitchen, 33.9% of revenue (EGP 2,149,347) |
| Peak month | December, EGP 613,233 |
| Weakest month | January, EGP 387,972 |
| Largest region | Cairo, 34.6% of revenue |

Revenue grows from EGP 388K in January to EGP 613K in December, and the growth is not only volume:
the average order value holds while order count rises, so the trend is real rather than a bigger
number of small baskets. Home & Kitchen and Electronics together carry 65% of revenue; Grocery is
the smallest category at 4% but has the most orders per pound, which is the one to look at if the
question is frequency rather than value.

## What the dashboard shows

Five KPI tiles across the top, then six panels: revenue by category (donut), orders by channel
(donut), revenue by month, revenue by region (ranked), average order value by category, and the top
ten products by revenue.

## What is in this repository

| File | What it is |
| --- | --- |
| `dashboard.png` | The dashboard, 1600x900, dark theme |
| `dashboard.py` | Python that reads the data and renders the image (pandas + matplotlib) |
| `generate_data.py` | The script that produced the sample dataset, seeded so it is reproducible |
| `sales_orders.csv` | The dataset, 4,078 orders |
| `build_workbook.py` | Builds the Excel version of the same analysis |
| `sales_analysis.xlsx` | Excel workbook: formulas, monthly/category/region tables, two native charts |

## The data

`sales_orders.csv` - one row per order, 4,078 rows, calendar year 2025:

`order_id`, `order_date`, `region`, `channel`, `category`, `product`, `units`, `unit_price`,
`discount`, `revenue`, `cost`, `customer_id`

**All of it is invented.** The company, the products, the customers and the amounts are synthetic
sample data generated for this dashboard. No real business or person appears in the file.

## Run it

```bash
pip install pandas matplotlib
python generate_data.py     # writes sales_orders.csv
python dashboard.py         # writes dashboard.png
```

The Excel workbook is rebuilt with:

```bash
pip install openpyxl
python build_workbook.py    # writes sales_analysis.xlsx
```

## Excel version

`sales_analysis.xlsx` answers the same questions in Excel, so the numbers can be checked without
reading Python: the `Orders` sheet holds the data as an Excel table, and the `Summary` sheet computes
every figure with `SUM`, `COUNTA`, `SUMIF`, `COUNTIFS` and `EOMONTH`, with a line chart of monthly
revenue and a bar chart of revenue by category. Replace the rows in `Orders` and the summary
recalculates. The workbook totals match the dashboard exactly.
