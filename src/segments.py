
import pandas as pd
import joblib
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

orders = pd.read_csv("data/processed/orders_features.csv")

columns = [
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days"
]

customers = orders[
    ["customer_id"] + columns
].drop_duplicates("customer_id").copy()

scaler = StandardScaler()
X = scaler.fit_transform(customers[columns])

results = []

for k in range(2, 7):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X)

    results.append({
        "K": k,
        "Inertia": model.inertia_,
        "Silhouette": silhouette_score(X, labels)
    })

results = pd.DataFrame(results)

best_k = int(
    results.loc[results["Silhouette"].idxmax(), "K"]
)

kmeans = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=10
)

customers["segment"] = kmeans.fit_predict(X)

orders = orders.merge(
    customers[["customer_id", "segment"]],
    on="customer_id",
    validate="many_to_one"
)

Path("models").mkdir(exist_ok=True)

joblib.dump({
    "scaler": scaler,
    "model": kmeans
}, "models/segmenter.pkl")

customers[["customer_id", "segment"]].to_csv(
    "data/processed/customer_segments.csv",
    index=False
)

orders.to_csv(
    "data/processed/orders_model.csv",
    index=False
)

profile = customers.groupby("segment").agg(
    customer_count=("customer_id", "count"),
    average_orders=("orders_last_90d", "mean"),
    average_value=("avg_order_value_inr", "mean"),
    average_tenure=("customer_tenure_days", "mean")
)

profile["refund_rate_pct"] = (
    orders.groupby("segment")["refund_requested"].mean() * 100
)

print(results.to_string(index=False))
print("\nBest K:", best_k)
print("\nTotal Customers:", len(customers))
print("\nSegment Profiles:")
print(profile)

Path("docs/modelling_report.md").write_text(
    "# Modelling Report\n\n"
    "## Customer Segmentation\n\n"
    + results.to_markdown(index=False)
    + f"\n\nSelected K: {best_k} (highest silhouette score).\n\n"
    + profile.to_markdown(),
    encoding="utf-8"
)
