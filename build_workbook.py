"""Build sales_analysis.xlsx - the same analysis as dashboard.py, in Excel.

Sheets: Read me | Summary (KPI formulas + monthly/category/region tables + charts) | Orders (the raw data)

Run:  python build_workbook.py
"""
import csv
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import LineChart, BarChart, Reference

NAVY = "1F3864"
LIGHT = "D9E2F3"
thin = Side(style="thin", color="BFBFBF")
box = Border(left=thin, right=thin, top=thin, bottom=thin)

with open("sales_orders.csv", newline="", encoding="utf-8") as fh:
    rows = list(csv.DictReader(fh))

N = len(rows)
END = N + 1

wb = Workbook()

# ---------------------------------------------------------------- Summary
ws = wb.active
ws.title = "Summary"
ws.sheet_view.showGridLines = False
ws["A1"] = "Sales performance 2025 - summary"
ws["A1"].font = Font(bold=True, size=16, color=NAVY)
ws["A2"] = "Sample data: invented orders, products and customers. Every number below is a formula over the Orders sheet."
ws["A2"].font = Font(size=9, color="595959")

kpis = [
    ("Total revenue", f"=SUM(Orders!$J$2:$J${END})", '#,##0.00'),
    ("Orders", f"=COUNTA(Orders!$A$2:$A${END})", '#,##0'),
    ("Average order value", f"=IFERROR(B5/B6,0)", '#,##0.00'),
    ("Units sold", f"=SUM(Orders!$G$2:$G${END})", '#,##0'),
    ("Gross margin %", f"=IFERROR((SUM(Orders!$J$2:$J${END})-SUM(Orders!$K$2:$K${END}))/SUM(Orders!$J$2:$J${END}),0)", '0.0%'),
]
ws["A4"] = "Measure"
ws["B4"] = "Value"
for c in ("A4", "B4"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)
for i, (label, formula, fmt) in enumerate(kpis):
    r = 5 + i
    ws.cell(row=r, column=1, value=label)
    cell = ws.cell(row=r, column=2, value=formula)
    cell.number_format = fmt
    cell.font = Font(bold=True, size=11, color=NAVY)

# monthly table
ws["D4"] = "Month"
ws["E4"] = "Revenue"
ws["F4"] = "Orders"
for c in ("D4", "E4", "F4"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)
for m in range(1, 13):
    r = 4 + m
    d = date(2025, m, 1)
    ws.cell(row=r, column=4, value=d).number_format = 'mmm yyyy'
    ws.cell(row=r, column=5, value=(
        f'=SUMIFS(Orders!$J$2:$J${END},Orders!$B$2:$B${END},">="&DATE(2025,{m},1),'
        f'Orders!$B$2:$B${END},"<="&EOMONTH(DATE(2025,{m},1),0))')).number_format = '#,##0'
    ws.cell(row=r, column=6, value=(
        f'=COUNTIFS(Orders!$B$2:$B${END},">="&DATE(2025,{m},1),'
        f'Orders!$B$2:$B${END},"<="&EOMONTH(DATE(2025,{m},1),0))')).number_format = '#,##0'

# category table
ws["H4"] = "Category"
ws["I4"] = "Revenue"
ws["J4"] = "Share"
for c in ("H4", "I4", "J4"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)
cats = ["Electronics", "Home & Kitchen", "Apparel", "Beauty", "Grocery"]
for i, cat in enumerate(cats):
    r = 5 + i
    ws.cell(row=r, column=8, value=cat)
    ws.cell(row=r, column=9, value=f'=SUMIF(Orders!$E$2:$E${END},$H{r},Orders!$J$2:$J${END})').number_format = '#,##0'
    ws.cell(row=r, column=10, value=f'=IFERROR($I{r}/$B$5,0)').number_format = '0.0%'

# region table
ws["H11"] = "Region"
ws["I11"] = "Revenue"
ws["J11"] = "Share"
for c in ("H11", "I11", "J11"):
    ws[c].font = Font(bold=True, color="FFFFFF")
    ws[c].fill = PatternFill("solid", fgColor=NAVY)
regions = ["Cairo", "Giza", "Alexandria", "Delta", "Upper Egypt"]
for i, reg in enumerate(regions):
    r = 12 + i
    ws.cell(row=r, column=8, value=reg)
    ws.cell(row=r, column=9, value=f'=SUMIF(Orders!$C$2:$C${END},$H{r},Orders!$J$2:$J${END})').number_format = '#,##0'
    ws.cell(row=r, column=10, value=f'=IFERROR($I{r}/$B$5,0)').number_format = '0.0%'

for col, w in zip("ABCDEFGHIJ", [22, 16, 3, 14, 14, 10, 3, 18, 14, 10]):
    ws.column_dimensions[col].width = w

chart1 = LineChart()
chart1.title = "Monthly revenue"
chart1.height, chart1.width = 7.5, 15
chart1.y_axis.numFmt = '#,##0'
chart1.add_data(Reference(ws, min_col=5, min_row=4, max_row=16), titles_from_data=True)
chart1.set_categories(Reference(ws, min_col=4, min_row=5, max_row=16))
ws.add_chart(chart1, "D19")

chart2 = BarChart()
chart2.type = "bar"
chart2.title = "Revenue by category"
chart2.height, chart2.width = 7.5, 11
chart2.legend = None
chart2.add_data(Reference(ws, min_col=9, min_row=4, max_row=9), titles_from_data=True)
chart2.set_categories(Reference(ws, min_col=8, min_row=5, max_row=9))
ws.add_chart(chart2, "D34")

# ---------------------------------------------------------------- Orders
data = wb.create_sheet("Orders")
headers = ["Order ID", "Date", "Region", "Channel", "Category", "Product", "Units",
           "Unit price", "Discount", "Revenue", "Cost", "Customer"]
data.append(headers)
for c in range(1, len(headers) + 1):
    cell = data.cell(row=1, column=c)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=NAVY)
for r in rows:
    data.append([r["order_id"], date.fromisoformat(r["order_date"]), r["region"], r["channel"],
                 r["category"], r["product"], int(r["units"]), float(r["unit_price"]),
                 float(r["discount"]), float(r["revenue"]), float(r["cost"]), r["customer_id"]])
for i, w in enumerate([12, 11, 13, 10, 17, 26, 8, 11, 10, 12, 12, 12], start=1):
    data.column_dimensions[get_column_letter(i)].width = w
for r in range(2, END + 1):
    data.cell(row=r, column=2).number_format = 'yyyy-mm-dd'
    data.cell(row=r, column=9).number_format = '0%'
    for c in (8, 10, 11):
        data.cell(row=r, column=c).number_format = '#,##0.00'
data.freeze_panes = "A2"
t = Table(displayName="tblOrders", ref=f"A1:L{END}")
t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
data.add_table(t)

# ---------------------------------------------------------------- Read me
rm = wb.create_sheet("Read me")
rm["A1"] = "Sales analysis workbook"
rm["A1"].font = Font(bold=True, size=15, color=NAVY)
lines = [
    ("What this is", "A worked Excel version of the sales dashboard: the same data, the same questions, done with formulas and native charts."),
    ("Sheets", "Summary holds the measures, the monthly, category and region tables and two charts. Orders holds the raw data as an Excel table."),
    ("How to refresh", "Replace the rows in Orders and every figure on Summary recalculates. No pivot tables, no macros."),
    ("Data", f"{N:,} invented orders for 2025. Products, customers, regions and amounts are synthetic - no real company or person appears in this file."),
]
row = 3
for label, text in lines:
    rm.cell(row=row, column=1, value=label).font = Font(bold=True, size=10)
    c = rm.cell(row=row, column=2, value=text)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    row += 1
rm.column_dimensions["A"].width = 18
rm.column_dimensions["B"].width = 100

wb.calculation.fullCalcOnLoad = True
wb.save("sales_analysis.xlsx")
print("saved sales_analysis.xlsx with", N, "orders")
