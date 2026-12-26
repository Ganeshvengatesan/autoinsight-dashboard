"""Generate a realistic sample sales dataset for demonstrating the dashboard."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 1500

regions = ["North", "South", "East", "West", "Central"]
categories = {"Electronics": 450, "Furniture": 300, "Clothing": 60, "Groceries": 15, "Books": 20}
channels = ["Online", "Retail Store", "Distributor"]

dates = pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 730, n), unit="D")
cat = rng.choice(list(categories), n, p=[0.25, 0.15, 0.25, 0.2, 0.15])
base_price = np.array([categories[c] for c in cat])
unit_price = np.round(base_price * rng.uniform(0.7, 1.3, n), 2)
qty = rng.integers(1, 20, n)
# Slight growth over time so the trend analysis has something to find.
growth = 1 + (dates - dates.min()).days / 730 * 0.25
sales = np.round(unit_price * qty * growth, 2)
discount = np.round(rng.choice([0, 0.05, 0.1, 0.15, 0.2], n, p=[0.4, 0.2, 0.2, 0.1, 0.1]), 2)
profit = np.round(sales * rng.uniform(0.08, 0.3, n) - sales * discount * 0.5, 2)

df = pd.DataFrame({
    "Order ID": [f"ORD-{10000 + i}" for i in range(n)],
    "Order Date": dates.strftime("%Y-%m-%d"),
    "Region": rng.choice(regions, n),
    "Category": cat,
    "Sales Channel": rng.choice(channels, n, p=[0.5, 0.35, 0.15]),
    "Quantity": qty,
    "Unit Price": unit_price,
    "Discount": discount,
    "Sales": sales,
    "Profit": profit,
    "Customer Rating": np.round(rng.normal(4.0, 0.6, n).clip(1, 5), 1),
})

# Inject a few data-quality problems so the cleaning features can be demonstrated.
df.loc[rng.choice(n, 25, replace=False), "Customer Rating"] = np.nan
df.loc[rng.choice(n, 10, replace=False), "Region"] = np.nan
df.loc[rng.choice(n, 5, replace=False), "Sales"] = df["Sales"].max() * 4  # outliers
df = pd.concat([df, df.sample(12, random_state=1)], ignore_index=True)  # duplicates

out = Path(__file__).parent / "sales_data.csv"
df.to_csv(out, index=False)
print(f"Wrote {len(df)} rows to {out}")
