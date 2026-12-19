
import pandas as pd
import numpy as np
import platform

from pathlib import Path
from src.data import read_orders, clean_orders
from src.features import build_features

Path("data/processed").mkdir(parents=True, exist_ok=True)
Path("docs").mkdir(exist_ok=True)

orders = read_orders("data/raw/orders.csv")
cleaned = clean_orders(orders)
features = build_features(cleaned)

cleaned.to_csv(
    "data/processed/orders_clean.csv",
    index=False
)

features.to_csv(
    "data/processed/orders_features.csv",
    index=False
)

assert len(cleaned) == 4000
assert cleaned.isnull().sum().sum() == 0
assert cleaned["order_id"].is_unique

# Data Audit

audit = pd.DataFrame({
    "Data Type": orders.dtypes.astype(str),
    "Missing Values": orders.isnull().sum()
})

report = "# Data Audit Report\n\n"

report += f"Raw shape: {orders.shape}\n\n"
report += f"Duplicate rows: {orders.duplicated().sum()}\n\n"
report += f"Cleaned shape: {cleaned.shape}\n\n"
report += f"Missing after cleaning: {cleaned.isnull().sum().sum()}\n\n"

report += "## Column Audit\n\n"
report += audit.to_markdown()

report += "\n\n## Descriptive Statistics\n\n"
report += orders.describe().to_markdown()

report += """

## Cleaning and Feature Engineering

- Exact duplicate records were removed.
- Missing customer ages and restaurant ratings were
  filled using medians, which resist extreme values.
- IQR outliers were flagged rather than deleted.
- Raw data was preserved.
- Distance bands: 0–3 km, above 3–7 km, above 7 km.
- Membership encoding: Basic=0, Silver=1, Gold=2.
- Alphabetical encoding would incorrectly place Gold
  before Silver. Ordinal encoding preserves the hierarchy.
- Scaling is fitted within model training only.
- Cleaning and segmentation on all rows are known
  methodological simplifications required by the brief.
"""

report += f"\n\nPython: {platform.python_version()}"
report += f"\n\nPandas: {pd.__version__}"
report += f"\n\nNumPy: {np.__version__}"

Path("docs/data_audit.md").write_text(
    report, encoding="utf-8"
)

# EDA Report

columns = [
    "order_value_inr",
    "delivery_distance_km",
    "actual_delivery_min",
    "restaurant_rating"
]

summary = orders[columns].describe().loc[
    ["min", "25%", "50%", "75%", "max"]
].T

outliers = {}

for col in columns:

    q1 = orders[col].quantile(0.25)
    q3 = orders[col].quantile(0.75)
    iqr = q3 - q1

    outliers[col] = (
        (orders[col] < q1 - 1.5 * iqr)
        | (orders[col] > q3 + 1.5 * iqr)
    ).sum()

skew = orders[columns].skew()

correlation = orders.select_dtypes(
    include="number"
).corr()["refund_requested"]

correlation = correlation.reindex(
    correlation.abs().sort_values(
        ascending=False
    ).index
)

eda = "# Exploratory Data Analysis\n\n"
eda += "Analysis based on raw orders.\n\n"

eda += "## Five Number Summary\n\n"
eda += summary.to_markdown()

eda += "\n\n## IQR Outliers\n\n"
eda += pd.Series(outliers, name="Count").to_markdown()

eda += "\n\n## Skewness\n\n"
eda += skew.to_markdown()

eda += (
    f"\n\nMost skewed column: {skew.abs().idxmax()}, "
    "because it has the highest absolute skewness."
)

eda += "\n\n## Correlation with Refund Requested\n\n"
eda += correlation.to_markdown()

for group in ["city_tier", "payment_mode", "weather"]:

    rate = orders.groupby(group)[
        "refund_requested"
    ].mean() * 100

    eda += f"\n\n## Refund Rate by {group}\n\n"
    eda += rate.to_markdown()

Path("docs/eda_findings.md").write_text(
    eda, encoding="utf-8"
)

print("Part A reproduction completed")
print("Cleaned Dataset:", cleaned.shape)
print("Feature Dataset:", features.shape)
