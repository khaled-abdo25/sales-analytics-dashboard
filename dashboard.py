"""Build the sales performance dashboard image from sales_orders.csv.

Run:  python dashboard.py      ->  dashboard.png (1600x900)
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.ticker as mtick

BG = "#0D1117"
PANEL = "#161B22"
BORDER = "#30363D"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
BLUE = "#58A6FF"
GREEN = "#3FB950"
AMBER = "#D29922"
PURPLE = "#A371F7"
GRID = "#21262D"

df = pd.read_csv("sales_orders.csv", parse_dates=["order_date"])
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

revenue = df["revenue"].sum()
orders = len(df)
aov = revenue / orders
units = df["units"].sum()
gross_margin = (df["revenue"].sum() - df["cost"].sum()) / df["revenue"].sum()

monthly = df.groupby("month").agg(revenue=("revenue", "sum"), orders=("order_id", "count")).reset_index()
by_cat = df.groupby("category")["revenue"].sum().sort_values(ascending=True)
by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
region_share = by_region / revenue * 100
top_cat = by_cat.idxmax()
top_cat_share = by_cat.max() / revenue * 100
peak_month = monthly.loc[monthly["revenue"].idxmax()]

fig = plt.figure(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor(BG)

fig.text(0.045, 0.945, "Sales performance 2025", fontsize=27, fontweight="bold", color=TEXT)
fig.text(0.045, 0.905,
         f"Sample data  ·  {orders:,} invented orders across 5 regions, 5 categories and 3 channels  ·  currency: EGP",
         fontsize=11, color=MUTED)
fig.text(0.955, 0.945, "FY2025", fontsize=13, color=MUTED, ha="right")

kpis = [
    ("Total revenue", f"EGP {revenue/1e6:,.2f}M", BLUE, f"{units:,.0f} units sold"),
    ("Orders", f"{orders:,.0f}", GREEN, f"{monthly['orders'].mean():,.0f} per month on average"),
    ("Average order value", f"EGP {aov:,.0f}", AMBER, f"gross margin {gross_margin*100:,.1f}%"),
    ("Top category", top_cat, PURPLE, f"{top_cat_share:,.1f}% of revenue"),
]

tile_y, tile_h, tile_w, gap = 0.665, 0.145, 0.2155, 0.0145
for i, (label, value, colour, sub) in enumerate(kpis):
    x = 0.045 + i * (tile_w + gap)
    fig.patches.append(FancyBboxPatch((x, tile_y), tile_w, tile_h,
                                      boxstyle="round,pad=0.004,rounding_size=0.012",
                                      linewidth=1, edgecolor=BORDER, facecolor=PANEL,
                                      transform=fig.transFigure, zorder=1))
    fig.text(x + 0.016, tile_y + tile_h - 0.038, label, fontsize=10.5, color=MUTED, zorder=2)
    fig.text(x + 0.016, tile_y + 0.048, value, fontsize=23, fontweight="bold", color=colour, zorder=2)
    fig.text(x + 0.016, tile_y + 0.016, sub, fontsize=9.5, color=MUTED, zorder=2)

def panel(ax, title):
    ax.set_facecolor(PANEL)
    for spine in ax.spines.values():
        spine.set_color(BORDER)
    ax.tick_params(colors=MUTED, labelsize=9.5, length=0)
    ax.set_title(title, color=TEXT, fontsize=13, loc="left", pad=12)
    ax.grid(axis="y", color=GRID, linewidth=0.9)
    ax.set_axisbelow(True)

# monthly revenue
ax1 = fig.add_axes([0.045, 0.075, 0.485, 0.505])
panel(ax1, "Monthly revenue")
ax1.plot(monthly["month"], monthly["revenue"], color=BLUE, linewidth=2.4, marker="o",
         markersize=4.5, markerfacecolor=BLUE, markeredgecolor=BG, markeredgewidth=1.2)
ax1.fill_between(monthly["month"], monthly["revenue"], color=BLUE, alpha=0.14)
ax1.set_ylim(0, monthly["revenue"].max() * 1.18)
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v/1e6:,.1f}M"))
ax1.set_xticks(monthly["month"])
ax1.set_xticklabels([d.strftime("%b") for d in monthly["month"]])
ax1.annotate(f"peak {peak_month['month']:%b} · EGP {peak_month['revenue']/1e6:,.2f}M",
             xy=(peak_month["month"], peak_month["revenue"]),
             xytext=(-150, 22), textcoords="offset points",
             color=AMBER, fontsize=10, fontweight="bold")
ax1.annotate(f"low {monthly.loc[monthly['revenue'].idxmin(), 'month']:%b}",
             xy=(monthly.loc[monthly["revenue"].idxmin(), "month"],
                 monthly["revenue"].min()),
             xytext=(6, -18), textcoords="offset points", color=MUTED, fontsize=9)

# revenue by category
ax2 = fig.add_axes([0.625, 0.075, 0.165, 0.505])
panel(ax2, "Revenue by category")
colours = [BLUE if c != top_cat else GREEN for c in by_cat.index]
ax2.barh(by_cat.index, by_cat.values, color=colours, height=0.62)
ax2.set_xticks([])
ax2.grid(False)
for y, (name, value) in enumerate(by_cat.items()):
    ax2.text(value + by_cat.max() * 0.03, y, f"{value/1e6:,.2f}M", va="center",
             color=TEXT, fontsize=9.5)
ax2.set_xlim(0, by_cat.max() * 1.30)
ax2.tick_params(axis="y", labelsize=10)

# revenue by region
ax3 = fig.add_axes([0.825, 0.075, 0.135, 0.505])
panel(ax3, "Region split")
ax3.barh(by_region.index[::-1], region_share[::-1], color=PURPLE, height=0.6)
ax3.set_xticks([])
ax3.grid(False)
for y, (name, share) in enumerate(region_share[::-1].items()):
    ax3.text(share + 1.4, y, f"{share:,.0f}%", va="center", color=TEXT, fontsize=9.5)
ax3.set_xlim(0, max(region_share) * 1.35)
ax3.tick_params(axis="y", labelsize=10)

fig.text(0.045, 0.025,
         "Built with Python (pandas, matplotlib) from sales_orders.csv  ·  all figures are synthetic",
         fontsize=9.5, color=MUTED)

fig.savefig("dashboard.png", facecolor=BG, dpi=100)
print(f"revenue {revenue:,.2f} | orders {orders} | aov {aov:,.2f} | units {units} | margin {gross_margin*100:.1f}%")
print(f"top category {top_cat} {top_cat_share:.1f}% | peak {peak_month['month']:%b} {peak_month['revenue']:,.2f}")
print("region shares:", ", ".join(f"{k} {v:.1f}%" for k, v in region_share.items()))
print("category revenue:", ", ".join(f"{k} {v:,.0f}" for k, v in by_cat.items()))
