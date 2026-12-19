
import pandas as pd

from pathlib import Path
from src.llm import answer, MIN_SCORE, REFUSAL
from src.rag_eval import QUESTIONS, OUT_OF_SCOPE

calibration = pd.read_csv(
    "data/processed/rag_calibration.csv"
)

results = []

for question, policy in QUESTIONS:

    response = answer(question)

    results.append({
        "Question": question,
        "Expected Policy": policy,
        "Answer": response,
        "Correct": response.endswith(f"[{policy}]")
    })

for question in OUT_OF_SCOPE:

    response = answer(question)

    results.append({
        "Question": question,
        "Expected Policy": "None",
        "Answer": response,
        "Correct": response == REFUSAL
    })

results = pd.DataFrame(results)

results["Top-1 Score"] = results["Question"].map(
    calibration.set_index("Question")["Score"]
)

in_scope = results[
    results["Expected Policy"] != "None"
]

out_scope = results[
    results["Expected Policy"] == "None"
]

correct_policy = int(in_scope["Correct"].sum())
correct_refusal = int(out_scope["Correct"].sum())

incorrect_refusal = int(
    (in_scope["Answer"] == REFUSAL).sum()
)

print("MIN_SCORE:", MIN_SCORE)
print("Correct Policy Answers:", correct_policy, "/12")
print("Correct Refusals:", correct_refusal, "/3")
print("Incorrect Refusals:", incorrect_refusal)

results.to_csv(
    "data/processed/rag_final_evaluation.csv",
    index=False
)

path = Path("docs/rag_report.md")

report = path.read_text(encoding="utf-8")
report = report.split("\n## Hallucination Check")[0]

report += (
    "\n## Hallucination Check\n\n"
    f"MIN_SCORE: {MIN_SCORE}\n\n"
    f"Correct Policy Answers: {correct_policy}/12\n\n"
    f"Correct Refusals: {correct_refusal}/3\n\n"
    f"Incorrect Refusals: {incorrect_refusal}\n\n"
    "The threshold was selected from the observed "
    "in-scope and out-of-scope similarity scores. "
    "These are calibration-set results, not independent "
    "generalization evidence.\n\n"
    + results.to_markdown(index=False)
    + """

## RAG versus Fine-Tuning

- RAG retrieves information from the current policy handbook.
- Updated policies can be indexed without retraining a model.
- Policy citations make answers easier to verify.
- Changes to refund timelines or delay thresholds can be reflected quickly.
- Retrieval can fail if the wrong policy is ranked first.
- A similarity threshold helps reject irrelevant questions.
- Trained classification models are better suited to predicting ticket categories from examples.
- The deterministic mock LLM uses retrieved context and requires no paid API.
"""
)

path.write_text(report, encoding="utf-8")

print("Final RAG report updated successfully")
