"""Build the sales dashboard image from sales_orders.csv.

Style follows the reference dashboard: white background, five KPI tiles with coloured header bars
and a large number, then a grid of panels - two donuts, a vertical bar chart, a ranked horizontal
bar chart, and a right-hand column with a small bar chart and a long ranked list.

Run:  python dashboard.py      ->  dashboard.png (1600x900)
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np

WHITE = "#FFFFFF"
PANEL_EDGE = "#DCDCDC"
TITLE = "#2B2B2B"
TEXT = "#3A3A3A"
MUTED = "#6E6E6E"
GREEN = "#2FBF71"
YELLOW = "#F5C242"
RED = "#F0686A"
PURPLE = "#C9A0DC"
CYAN = "#29B6D8"

df = pd.read_csv("sales_orders.csv", parse_dates=["order_date"])
df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()

revenue = df["revenue"].sum()
orders = len(df)
aov = revenue / orders
units = df["units"].sum()
margin = (revenue - df["cost"].sum()) / revenue * 100

monthly = df.groupby("month")["revenue"].sum()
by_cat = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
by_region = df.groupby("region")["revenue"].sum().sort_values(ascending=True)
by_channel = df.groupby("channel")["order_id"].count().sort_values(ascending=False)
cat_aov = (df.groupby("category")["revenue"].sum()
           / df.groupby("category")["order_id"].count()).sort_values(ascending=False)
top_products = (df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(10))

fig = plt.figure(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor(WHITE)

fig.text(0.5, 0.975, "Sales performance 2025", fontsize=23, fontweight="bold",
         color=TITLE, ha="center", va="top")
fig.text(0.5, 0.936, "Sample data  ·  4,078 invented orders, 5 regions, 5 categories, 3 channels  ·  amounts in EGP",
         fontsize=10, color=MUTED, ha="center", va="top")

# ------------------------------------------------------------------ KPI tiles
kpis = [
    ("Total revenue", f"{revenue/1e6:,.2f}M", GREEN),
    ("Orders", f"{orders:,}", YELLOW),
    ("Avg order value", f"{aov:,.0f}", RED),
    ("Units sold", f"{units:,}", PURPLE),
    ("Gross margin", f"{margin:.1f}%", CYAN),
]
tile_x, tile_w, gap, tile_y, tile_h = 0.022, 0.128, 0.011, 0.775, 0.135
for i, (label, value, colour) in enumerate(kpis):
    x = tile_x + i * (tile_w + gap)
    fig.patches.append(Rectangle((x, tile_y), tile_w, tile_h, transform=fig.transFigure,
                                 facecolor=WHITE, edgecolor=PANEL_EDGE, linewidth=1, zorder=1))
    fig.patches.append(Rectangle((x, tile_y + tile_h - 0.030), tile_w, 0.030, transform=fig.transFigure,
                                 facecolor=colour, edgecolor=colour, linewidth=1, zorder=2))
    fig.text(x + tile_w / 2, tile_y + tile_h - 0.015, label, fontsize=10.5, color=WHITE,
             ha="center", va="center", zorder=3, fontweight="bold")
    fig.text(x + tile_w / 2, tile_y + 0.042, value, fontsize=29, color="#1A1A1A",
             ha="center", va="center", zorder=3, fontweight="bold")

def panel(ax, title, box):
    """White panel with a thin grey border drawn behind the axes, title centred at the top."""
    fig.patches.append(Rectangle((box[0], box[1]), box[2], box[3], transform=fig.transFigure,
                                 facecolor=WHITE, edgecolor=PANEL_EDGE, linewidth=1, zorder=-1))
    ax.set_facecolor(WHITE)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(title, fontsize=12, color=TITLE, pad=8)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    ax.grid(False)

# ------------------------------------------------------------------ donut: revenue by category
ax1 = fig.add_axes([0.045, 0.470, 0.270, 0.230])
panel(ax1, "Revenue by category", [0.022, 0.430, 0.315, 0.320])
cat_colours = [GREEN, CYAN, PURPLE, YELLOW, RED]
wedges, _, _ = ax1.pie(
    by_cat.values, colors=cat_colours, startangle=90, counterclock=False, radius=0.82,
    wedgeprops=dict(width=0.42, edgecolor=WHITE, linewidth=2),
    autopct=lambda p: f"{p:.1f}%", pctdistance=1.24,
    textprops=dict(color=TEXT, fontsize=8.5))
ax1.legend(wedges, by_cat.index, loc="lower center", bbox_to_anchor=(0.5, -0.18),
           ncol=3, frameon=False, fontsize=8.5, labelcolor=TEXT, handlelength=0.9,
           columnspacing=1.0, handletextpad=0.4)
ax1.set_aspect("equal")

# ------------------------------------------------------------------ donut: orders by channel
ax2 = fig.add_axes([0.375, 0.470, 0.270, 0.230])
panel(ax2, "Orders by channel", [0.352, 0.430, 0.315, 0.320])
chan_colours = [GREEN, PURPLE, YELLOW]
wedges2, _, _ = ax2.pie(
    by_channel.values, colors=chan_colours, startangle=90, counterclock=False, radius=0.82,
    wedgeprops=dict(width=0.42, edgecolor=WHITE, linewidth=2),
    autopct=lambda p: f"{int(round(p * by_channel.sum() / 100)):,} ({p:.1f}%)", pctdistance=1.34,
    textprops=dict(color=TEXT, fontsize=8))
ax2.legend(wedges2, by_channel.index, loc="lower center", bbox_to_anchor=(0.5, -0.14),
           ncol=3, frameon=False, fontsize=9, labelcolor=TEXT, handlelength=0.9,
           columnspacing=1.4, handletextpad=0.4)
ax2.set_aspect("equal")

# ------------------------------------------------------------------ vertical bars: monthly revenue
ax3 = fig.add_axes([0.035, 0.095, 0.290, 0.225])
panel(ax3, "Revenue by month", [0.022, 0.065, 0.315, 0.290])
x = np.arange(len(monthly))
ax3.bar(x, monthly.values, color=GREEN, width=0.62)
ax3.set_xticks(x)
ax3.set_xticklabels([d.strftime("%b") for d in monthly.index], fontsize=8)
ax3.set_ylim(0, monthly.max() * 1.25)
ax3.set_yticks([])
for xi, v in zip(x, monthly.values):
    ax3.text(xi, v + monthly.max() * 0.03, f"{v/1e3:,.0f}K", ha="center", color=TEXT, fontsize=7.5)

# ------------------------------------------------------------------ ranked bars: revenue by region
ax4 = fig.add_axes([0.400, 0.095, 0.255, 0.225])
panel(ax4, "Revenue by region", [0.352, 0.065, 0.315, 0.290])
share = by_region / revenue * 100
ax4.barh(by_region.index, share.values, color=GREEN, height=0.6)
ax4.set_xlim(0, share.max() * 1.22)
ax4.set_xticks([])
for y, v in enumerate(share.values):
    ax4.text(v + share.max() * 0.02, y, f"{v:.1f}%", va="center", color=TEXT, fontsize=9)
ax4.tick_params(axis="y", labelsize=9)

# ------------------------------------------------------------------ right top: margin by category
ax5 = fig.add_axes([0.742, 0.688, 0.222, 0.188])
panel(ax5, "Average order value by category", [0.712, 0.630, 0.268, 0.275])
xc = np.arange(len(cat_aov))
ax5.bar(xc, cat_aov.values, color=CYAN, width=0.55)
ax5.set_xticks(xc)
ax5.set_xticklabels([c.replace(" & ", " &\n") for c in cat_aov.index], fontsize=7.5)
ax5.set_yticks([])
ax5.set_ylim(0, cat_aov.max() * 1.22)
for xi, v in zip(xc, cat_aov.values):
    ax5.text(xi, v + cat_aov.max() * 0.03, f"{v:,.0f}", ha="center", color=TEXT, fontsize=8.5)

# ------------------------------------------------------------------ right bottom: top products
ax6 = fig.add_axes([0.818, 0.095, 0.148, 0.450])
panel(ax6, "Top products by revenue", [0.712, 0.065, 0.268, 0.520])
ax6.barh(top_products.index[::-1], top_products.values[::-1], color=GREEN, height=0.62)
ax6.set_xlim(0, top_products.max() * 1.20)
ax6.set_xticks([])
for y, v in enumerate(top_products.values[::-1]):
    ax6.text(v + top_products.max() * 0.02, y, f"{v/1e3:,.0f}K", va="center", color=TEXT, fontsize=8)
ax6.tick_params(axis="y", labelsize=8)

fig.text(0.022, 0.012,
         "Built with Python (pandas, matplotlib) from sales_orders.csv  ·  all figures are synthetic sample data",
         fontsize=8.5, color=MUTED)

fig.savefig("dashboard.png", facecolor=WHITE, dpi=100)
print(f"revenue {revenue:,.2f} orders {orders} aov {aov:,.2f} units {units} margin {margin:.1f}%")
print("category share:", {k: round(v / revenue * 100, 1) for k, v in by_cat.items()})
print("channel orders:", dict(by_channel))
print("region share:", {k: round(v, 1) for k, v in share.items()})
print("category aov:", {k: round(v) for k, v in cat_aov.items()})
print("top products:", {k: int(v) for k, v in top_products.items()})
