
import pandas as pd
import joblib

from pathlib import Path
from src.text import preprocess

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    accuracy_score
)

def split_tickets():

    tickets = pd.read_csv("data/raw/tickets.csv")

    return train_test_split(
        tickets,
        test_size=0.20,
        random_state=42,
        stratify=tickets["category"]
    )

def train_classifier():

    train, test = split_tickets()

    model = Pipeline([
        ("tfidf", TfidfVectorizer(
            preprocessor=preprocess,
            lowercase=False,
            ngram_range=(1, 2)
        )),

        ("classifier", LogisticRegression(
            C=4.0,
            max_iter=2000,
            random_state=42
        ))
    ])

    model.fit(
        train["ticket_text"],
        train["category"]
    )

    predictions = model.predict(test["ticket_text"])

    labels = sorted(test["category"].unique())

    report = pd.DataFrame(
        classification_report(
            test["category"],
            predictions,
            labels=labels,
            output_dict=True,
            zero_division=0
        )
    ).T

    confusion = pd.DataFrame(
        confusion_matrix(
            test["category"],
            predictions,
            labels=labels
        ),
        index=labels,
        columns=labels
    )

    accuracy = accuracy_score(
        test["category"], predictions
    )

    macro_f1 = f1_score(
        test["category"],
        predictions,
        average="macro"
    )

    joblib.dump(
        model,
        "models/ticket_tfidf_v1.pkl"
    )

    test = test.copy()

    test["predicted_category"] = predictions

    test.to_csv(
        "data/processed/ticket_tfidf_predictions.csv",
        index=False
    )

    print("Training Tickets:", len(train))
    print("Testing Tickets:", len(test))

    print("\nAccuracy:", accuracy)
    print("Macro F1:", macro_f1)

    print("\nClassification Report:")
    print(report)

    print("\nConfusion Matrix:")
    print(confusion.to_string())

    path = Path("docs/text_report.md")

    text = path.read_text(encoding="utf-8")
    text = text.split("\n## TF-IDF Classifier")[0]

    text += (
        "\n## TF-IDF Classifier\n\n"
        f"Training tickets: {len(train)}\n\n"
        f"Testing tickets: {len(test)}\n\n"
        f"Accuracy: {accuracy:.6f}\n\n"
        f"Macro F1: {macro_f1:.6f}\n\n"
        + report.to_markdown()
        + "\n\n## Confusion Matrix\n\n"
        + confusion.to_markdown()
    )

    path.write_text(text, encoding="utf-8")

    print("\nTicket classification model saved successfully")

if __name__ == "__main__":
    train_classifier()
