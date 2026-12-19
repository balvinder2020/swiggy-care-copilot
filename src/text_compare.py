
import pandas as pd
import json

from pathlib import Path
from sklearn.metrics import f1_score

tfidf = pd.read_csv(
    "data/processed/ticket_tfidf_predictions.csv"
)

mlp = pd.read_csv(
    "data/processed/ticket_mlp_predictions.csv"
)

labels = sorted(tfidf["category"].unique())

models = {
    "TF-IDF": tfidf,
    "PyTorch MLP": mlp
}

results = []
scores = {}

for name, df in models.items():

    macro = f1_score(
        df["category"],
        df["predicted_category"],
        average="macro"
    )

    scores[name] = macro

    per_class = f1_score(
        df["category"],
        df["predicted_category"],
        labels=labels,
        average=None
    )

    row = {
        "Model": name,
        "Macro F1": macro
    }

    row.update(dict(zip(labels, per_class)))

    results.append(row)

comparison = pd.DataFrame(results)

best_model = max(scores, key=scores.get)

# Error analysis

errors = []
seen = set()

ordered_models = sorted(
    models,
    key=lambda name: scores[name],
    reverse=True
)

for name in ordered_models:

    df = models[name]

    wrong = df[
        df["category"] != df["predicted_category"]
    ]

    for _, row in wrong.iterrows():

        if row["ticket_id"] in seen:
            continue

        seen.add(row["ticket_id"])

        text = row["ticket_text"]

        if "also" in text.lower():
            cause = "Second distracting complaint"
        else:
            cause = (
                "Possible ambiguity or overlapping "
                "vocabulary between categories"
            )

        errors.append({
            "Ticket ID": row["ticket_id"],
            "Classifier": name,
            "Ticket Text": text,
            "Actual": row["category"],
            "Predicted": row["predicted_category"],
            "Likely Cause": cause
        })

        if len(errors) >= 5:
            break

    if len(errors) >= 5:
        break

error_table = pd.DataFrame(errors)

print(comparison.to_string(index=False))
print("\nBest Classifier:", best_model)
print("\nError Analysis:")
print(error_table.to_string(index=False))

Path("models/ticket_router.json").write_text(
    json.dumps({"model": best_model}),
    encoding="utf-8"
)

path = Path("docs/text_report.md")

report = path.read_text(encoding="utf-8")
report = report.split("\n## Model Comparison")[0]

report += (
    "\n## Model Comparison\n\n"
    + comparison.to_markdown(index=False)
    + f"\n\nSelected classifier: {best_model}"
    + "\nThe classifier was selected by test Macro F1 "
      "as required by the project. An independent "
      "evaluation set would be needed for a final "
      "unbiased estimate."
    + "\n\n## Error Analysis\n\n"
    + error_table.to_markdown(index=False)
)

path.write_text(report, encoding="utf-8")

print("\nNLP comparison report updated successfully")
