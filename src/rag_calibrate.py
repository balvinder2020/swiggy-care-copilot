
import pandas as pd
import json

from pathlib import Path
from src.rag import retrieve
from src.rag_eval import QUESTIONS, OUT_OF_SCOPE

results = []

for question, policy in QUESTIONS:

    top = retrieve(question, k=1)[0]

    results.append({
        "Question": question,
        "Scope": "In Scope",
        "Expected Policy": policy,
        "Retrieved Policy": top["id"],
        "Score": top["score"]
    })

for question in OUT_OF_SCOPE:

    top = retrieve(question, k=1)[0]

    results.append({
        "Question": question,
        "Scope": "Out of Scope",
        "Expected Policy": "None",
        "Retrieved Policy": top["id"],
        "Score": top["score"]
    })

results = pd.DataFrame(results)

min_scope = results.loc[
    results["Scope"] == "In Scope", "Score"
].min()

max_outside = results.loc[
    results["Scope"] == "Out of Scope", "Score"
].max()

if min_scope > max_outside:

    threshold = (
        min_scope + max_outside
    ) / 2

else:

    threshold = max_outside + 0.001

results["Accepted"] = results["Score"] >= threshold

false_refusals = (
    (results["Scope"] == "In Scope")
    & (~results["Accepted"])
).sum()

Path("models/rag_threshold.json").write_text(
    json.dumps({
        "MIN_SCORE": float(threshold)
    }),
    encoding="utf-8"
)

results.to_csv(
    "data/processed/rag_calibration.csv",
    index=False
)

print(results.to_string(index=False))

print("\nLowest In-Scope Score:", min_scope)
print("Highest Out-of-Scope Score:", max_outside)
print("Selected MIN_SCORE:", threshold)
print("In-Scope Questions Refused:", false_refusals)
