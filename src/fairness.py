
import pandas as pd
import joblib
from pathlib import Path

from src.train import load_split
from src.predict import RISK_THRESHOLD

from sklearn.metrics import (
    precision_score,
    recall_score,
    confusion_matrix
)

X_train, X_test, y_train, y_test = load_split()

orders = pd.read_csv(
    "data/processed/orders_model.csv"
)

model = joblib.load("models/model_v2.pkl")

probabilities = model.predict_proba(X_test)[:, 1]

predictions = (
    probabilities >= RISK_THRESHOLD
).astype(int)

test = pd.DataFrame({
    "city_tier": orders.loc[X_test.index, "city_tier"],
    "actual": y_test,
    "predicted": predictions
})

results = []

for group, df in test.groupby("city_tier"):

    tn, fp, fn, tp = confusion_matrix(
        df["actual"],
        df["predicted"],
        labels=[0, 1]
    ).ravel()

    results.append({
        "Group": group,
        "Sample Size": len(df),
        "Actual Refunds": df["actual"].sum(),
        "Risk Prediction Rate": df["predicted"].mean(),
        "Precision": precision_score(
            df["actual"],
            df["predicted"],
            zero_division=0
        ),
        "Recall": recall_score(
            df["actual"],
            df["predicted"],
            zero_division=0
        ),
        "False Positive Rate": fp / (fp + tn)
    })

fairness = pd.DataFrame(results)

metrics = [
    "Risk Prediction Rate",
    "Precision",
    "Recall",
    "False Positive Rate"
]

gaps = pd.DataFrame({
    "Absolute Gap": [
        fairness[m].max() - fairness[m].min()
        for m in metrics
    ]
}, index=metrics)

gaps["Assessment"] = gaps["Absolute Gap"].apply(
    lambda x: "Within illustrative tolerance"
    if x <= 0.10 else "Needs investigation"
)

print("Fairness Results:")
print(fairness.to_string(index=False))

print("\nFairness Gaps:")
print(gaps)

path = Path("docs/modelling_report.md")

report = path.read_text(encoding="utf-8")
report = report.split("\n## Business Interpretation")[0]

report += (
    "\n## Business Interpretation\n\n"
    "Delivery delay and delay ratio are important signals, "
    "which makes business sense because late deliveries "
    "can lead to refund requests. Some high-ranking "
    "impurity features have non-positive permutation "
    "importance and may provide limited independent signal.\n"
    "\n## Fairness Analysis\n\n"
    + fairness.to_markdown(index=False)
    + "\n\n"
    + gaps.to_markdown()
    + "\n\nA 10 percentage-point gap is used as an "
      "illustrative tolerance, not proof of fairness."
    + "\nSmall positive sample sizes make group estimates uncertain."
    + "\nMitigation: collect more representative data "
      "and evaluate reweighting on a new validation set."
)

path.write_text(report, encoding="utf-8")
