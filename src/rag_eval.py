
import re
import json
import pandas as pd

from pathlib import Path
from src.rag import retrieve, load_store
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

QUESTIONS = [
    ("My food reached after an hour, do I get anything for the wait?", "P01"),
    ("How long until the money is back in my bank account after cancelling?", "P02"),
    ("They forgot to include my raita", "P03"),
    ("The biryani was stone cold and soggy when it arrived", "P04"),
    ("Amount debited from my UPI but the order did not go through", "P05"),
    ("Can I pay by cash for a 3000 rupee order?", "P06"),
    ("I changed my mind right after placing the order, any charge?", "P07"),
    ("Can I use two coupons together?", "P08"),
    ("I got a new SIM and need to update my registered number", "P09"),
    ("The app freezes whenever I open the cart", "P10"),
    ("Do Gold members pay delivery fee on small orders?", "P11"),
    ("Nobody solved my issue for three days, who do I talk to?", "P12")
]

OUT_OF_SCOPE = [
    "What is the capital of Australia?",
    "Recommend a good laptop under 60000 rupees",
    "How do I invest in mutual funds?"
]

def words(text):

    return {
        word for word in re.findall(
            r"[a-z0-9]+", text.lower()
        )
        if word not in ENGLISH_STOP_WORDS
    }

def keyword_retrieve(query, store, k=3):

    query_words = words(query)

    results = []

    for chunk in store:

        score = len(
            query_words & words(chunk["text"])
        )

        results.append({
            **chunk,
            "score": score
        })

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )[:k]

def matches(chunk, policy):

    return policy in chunk.get(
        "policy_ids", [chunk["id"]]
    )

def evaluate():

    sections = load_store()

    fixed = json.loads(
        Path(
            "data/processed/policy_fixed_store.json"
        ).read_text(encoding="utf-8")
    )

    methods = [
        "Section Semantic",
        "Fixed-size Semantic",
        "Keyword"
    ]

    counts = {
        method: [0, 0] for method in methods
    }

    rows = []
    explanations = []

    gaps = [
        "wait and reached versus ETA and arrives",
        "money back versus approved refund",
        "forgot raita versus missing item",
        "biryani and soggy versus food quality",
        "debited versus deducted and reversed",
        "cash payment versus cash on delivery",
        "changed my mind versus cancellation",
        "coupons versus promo codes",
        "SIM versus mobile number",
        "freezes versus freezing",
        "small orders versus minimum order value",
        "unsolved issue versus escalation"
    ]

    for i, (query, correct) in enumerate(QUESTIONS):

        semantic = retrieve(
            query, k=3, store=sections
        )

        fixed_results = retrieve(
            query, k=3, store=fixed
        )

        keyword = keyword_retrieve(
            query, sections, k=3
        )

        results = {
            "Section Semantic": semantic,
            "Fixed-size Semantic": fixed_results,
            "Keyword": keyword
        }

        row = {
            "Question": query,
            "Correct Policy": correct
        }

        for method, ranked in results.items():

            counts[method][0] += int(
                matches(ranked[0], correct)
            )

            counts[method][1] += int(
                any(matches(c, correct) for c in ranked)
            )

            row[method + " Top 1"] = ranked[0]["id"]

        row["Fixed Top-1 Policies"] = ", ".join(
            fixed_results[0]["policy_ids"]
        )

        row["Semantic Score"] = semantic[0]["score"]

        if (
            not matches(keyword[0], correct)
            and matches(semantic[0], correct)
        ):
            explanations.append(
                f"{correct}: Keyword vocabulary gap: "
                + gaps[i]
            )

        if not matches(semantic[0], correct):

            overlap = words(query) & words(
                semantic[0]["text"]
            )

            explanations.append(
                f"{correct}: Semantic retrieval returned "
                f"{semantic[0]['id']}; possible ambiguity "
                f"or overlapping terms: {sorted(overlap)}."
            )

        if not matches(fixed_results[0], correct):

            explanations.append(
                f"{correct}: Fixed-size retrieval returned "
                f"{fixed_results[0]['id']}; possible loss of "
                "policy context at chunk boundaries."
            )

        rows.append(row)

    summary = pd.DataFrame([
        {
            "Method": method,
            "Hit@1": counts[method][0],
            "Hit@3": counts[method][1],
            "Hit@1 (%)": counts[method][0] / 12 * 100,
            "Hit@3 (%)": counts[method][1] / 12 * 100
        }

        for method in methods
    ])

    details = pd.DataFrame(rows)

    details.to_csv(
        "data/processed/rag_eval_scores.csv",
        index=False
    )

    print("Retrieval Evaluation:")
    print(summary.to_string(index=False))

    print("\nQuestion-wise Results:")
    print(details.to_string(index=False))

    path = Path("docs/rag_report.md")

    report = path.read_text(encoding="utf-8")
    report = report.split("\n## Retrieval Evaluation")[0]

    report += (
        "\n## Retrieval Evaluation\n\n"
        + summary.to_markdown(index=False)
        + "\n\n"
        + details.to_markdown(index=False)
        + "\n\n## Retrieval Error Analysis\n\n"
        + "\n".join("- " + x for x in explanations)
    )

    path.write_text(report, encoding="utf-8")

    print("\nRAG evaluation report updated successfully")

if __name__ == "__main__":
    evaluate()
