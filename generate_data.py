"""Generate a synthetic sales dataset for the dashboard demo.

Everything here is invented: company, customers, products and amounts.
Run:  python generate_data.py
"""
import csv
import random
from datetime import date, timedelta

random.seed(20260101)

REGIONS = ["Cairo", "Giza", "Alexandria", "Delta", "Upper Egypt"]
REGION_WEIGHT = [0.34, 0.22, 0.19, 0.15, 0.10]
CATEGORIES = ["Electronics", "Home & Kitchen", "Apparel", "Beauty", "Grocery"]
CATEGORY_WEIGHT = [0.30, 0.24, 0.18, 0.15, 0.13]
CHANNELS = ["Online", "Retail", "Partner"]
CHANNEL_WEIGHT = [0.52, 0.31, 0.17]

CATALOGUE = {
    "Electronics": [("Wireless earbuds", 1450), ("Bluetooth speaker", 980), ("Power bank 20000mAh", 620),
                    ("Smart watch", 2350), ("USB-C charger 65W", 540)],
    "Home & Kitchen": [("Air fryer 5L", 3200), ("Blender 1.5L", 1250), ("Cookware set 7pc", 2100),
                       ("Vacuum flask 1L", 480), ("Table lamp", 640)],
    "Apparel": [("Cotton shirt", 520), ("Running shoes", 1650), ("Winter jacket", 1890),
                ("Denim trousers", 780), ("Sports t-shirt", 340)],
    "Beauty": [("Skincare set", 890), ("Hair dryer", 1420), ("Perfume 100ml", 1750),
               ("Makeup kit", 1120), ("Face serum", 460)],
    "Grocery": [("Coffee beans 1kg", 390), ("Olive oil 2L", 520), ("Dates 1kg", 210),
                ("Tea 500g", 175), ("Nuts mix 1kg", 480)],
}

MONTH_WEIGHT = [0.062, 0.066, 0.074, 0.079, 0.083, 0.086, 0.088, 0.090, 0.086, 0.092, 0.096, 0.098]

rows = []
order_id = 0
start = date(2025, 1, 1)

for month in range(1, 13):
    month_orders = int(340 * MONTH_WEIGHT[month - 1] / 0.0833)
    for _ in range(month_orders):
        order_id += 1
        day = random.randint(1, 28)
        order_date = date(2025, month, day)
        region = random.choices(REGIONS, REGION_WEIGHT)[0]
        category = random.choices(CATEGORIES, CATEGORY_WEIGHT)[0]
        channel = random.choices(CHANNELS, CHANNEL_WEIGHT)[0]
        product, unit_price = random.choice(CATALOGUE[category])
        units = random.choices([1, 1, 1, 2, 2, 3, 4], [0.40, 0.18, 0.12, 0.14, 0.07, 0.06, 0.03])[0]
        discount = random.choices([0, 0, 0, 0.05, 0.10, 0.15], [0.52, 0.14, 0.09, 0.12, 0.08, 0.05])[0]
        # a small price drift over the year, plus regional variation
        price = round(unit_price * (1 + 0.0006 * month) * random.uniform(0.97, 1.03), 2)
        revenue = round(units * price * (1 - discount), 2)
        cost = round(revenue * random.uniform(0.58, 0.74), 2)
        rows.append({
            "order_id": f"ORD-{order_id:05d}",
            "order_date": order_date.isoformat(),
            "region": region,
            "channel": channel,
            "category": category,
            "product": product,
            "units": units,
            "unit_price": price,
            "discount": discount,
            "revenue": revenue,
            "cost": cost,
            "customer_id": f"CUST-{random.randint(1, 1800):04d}",
        })

with open("sales_orders.csv", "w", newline="", encoding="utf-8") as fh:
    writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"wrote {len(rows)} orders to sales_orders.csv")
print(f"total revenue: {sum(r['revenue'] for r in rows):,.2f}")
