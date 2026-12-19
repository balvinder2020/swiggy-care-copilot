
import torch
import torch.nn as nn
import pandas as pd
import numpy as np

from pathlib import Path
from functools import lru_cache
from sentence_transformers import SentenceTransformer
from src.text import clean_text
from src.text_train import split_tickets

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score,
    accuracy_score
)

MODEL_NAME = "all-MiniLM-L6-v2"

@lru_cache(maxsize=1)
def get_embedder():

    return SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )

def encode_texts(texts):

    vectors = get_embedder().encode(
        list(texts),
        convert_to_numpy=True,
        show_progress_bar=False
    )

    assert vectors.shape[1] == 384

    return vectors

class TicketMLP(nn.Module):

    def __init__(self, num_classes):

        super().__init__()

        self.network = nn.Sequential(
            nn.Linear(384, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, num_classes)
        )

    def forward(self, x):

        return self.network(x)

def train_mlp():

    torch.manual_seed(42)
    np.random.seed(42)

    train, test = split_tickets()

    labels = sorted(train["category"].unique())

    mapping = {
        label: i for i, label in enumerate(labels)
    }

    train_text = train["ticket_text"].apply(
        lambda s: " ".join(clean_text(s))
    )

    test_text = test["ticket_text"].apply(
        lambda s: " ".join(clean_text(s))
    )

    X_train = torch.tensor(
        encode_texts(train_text),
        dtype=torch.float32
    )

    X_test = torch.tensor(
        encode_texts(test_text),
        dtype=torch.float32
    )

    y_train = torch.tensor(
        train["category"].map(mapping).values,
        dtype=torch.long
    )

    model = TicketMLP(len(labels))

    criterion = nn.CrossEntropyLoss()

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.003
    )

    history = []

    # Training for 100 epochs

    model.train()

    for epoch in range(1, 101):

        optimizer.zero_grad()
        outputs = model(X_train)
        loss = criterion(outputs, y_train)
        loss.backward()
        optimizer.step()

        if epoch % 10 == 0:

            history.append({
                "Epoch": epoch,
                "Loss": loss.item()
            })

            print(
                f"Epoch {epoch}/100, "
                f"Loss: {loss.item():.6f}"
            )

    # Evaluation

    model.eval()

    with torch.no_grad():

        train_pred = model(X_train).argmax(dim=1)
        test_pred = model(X_test).argmax(dim=1)

    predictions = [
        labels[i] for i in test_pred.tolist()
    ]

    train_predictions = [
        labels[i] for i in train_pred.tolist()
    ]

    train_f1 = f1_score(
        train["category"],
        train_predictions,
        average="macro"
    )

    macro_f1 = f1_score(
        test["category"],
        predictions,
        average="macro"
    )

    accuracy = accuracy_score(
        test["category"],
        predictions
    )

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

    torch.save({
        "state_dict": model.state_dict(),
        "classes": labels,
        "embedding_model": MODEL_NAME
    }, "models/ticket_mlp_v1.pt")

    test = test.copy()

    test["predicted_category"] = predictions

    test.to_csv(
        "data/processed/ticket_mlp_predictions.csv",
        index=False
    )

    print("\nEmbedding Shape:", X_train.shape)
    print("Training Macro F1:", train_f1)
    print("Test Accuracy:", accuracy)
    print("Test Macro F1:", macro_f1)
    print(report)
    print(confusion.to_string())

    path = Path("docs/text_report.md")

    text = path.read_text(encoding="utf-8")
    text = text.split("\n## PyTorch Classifier")[0]

    text += (
        "\n## PyTorch Classifier\n\n"
        "- Model: all-MiniLM-L6-v2\n"
        "- Architecture: 384 -> 128 -> 6\n"
        "- Activation: ReLU\n"
        "- Optimizer: Adam, learning rate 0.003\n"
        "- Epochs: 100\n"
        "- Loss: CrossEntropyLoss on raw logits\n"
        "- Dropout: 20% to help reduce overfitting\n\n"
        "### Training Loss\n\n"
        + pd.DataFrame(history).to_markdown(index=False)
        + f"\n\nTraining Macro F1: {train_f1:.6f}"
        + f"\n\nTest Macro F1: {macro_f1:.6f}"
        + f"\n\nTest Accuracy: {accuracy:.6f}"
        + "\n\n"
        + report.to_markdown()
        + "\n\n### Confusion Matrix\n\n"
        + confusion.to_markdown()
    )

    path.write_text(text, encoding="utf-8")

    print("\nPyTorch model saved successfully")

if __name__ == "__main__":
    train_mlp()
