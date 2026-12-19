
import re

from nltk.stem import SnowballStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

stemmer = SnowballStemmer("english")

stop_words = set(ENGLISH_STOP_WORDS) - {
    "no", "not", "never"
}

def clean_text(s):

    s = str(s).lower()

    # Remove URLs
    s = re.sub(r"https?://\S+|www\.\S+", " ", s)

    # Remove order references
    s = re.sub(r"\border\s*#?\s*ord\d+\b", " ", s)
    s = re.sub(r"#?\bord\d+\b", " ", s)

    # Remove mentions and hashtags
    s = re.sub(r"@\w+|#\w+", " ", s)

    # Remove punctuation and digits
    s = re.sub(r"[^a-z\s]", " ", s)

    # Tokenization
    return s.split()

def preprocess(s):

    tokens = clean_text(s)

    tokens = [
        stemmer.stem(word)
        for word in tokens
        if word not in stop_words
    ]

    return " ".join(tokens)

import math

def tfidf_manual(corpus, doc_index, term):

    documents = [doc.split() for doc in corpus]

    document = documents[doc_index]

    if not document:
        return 0.0

    tf = document.count(term) / len(document)

    document_frequency = sum(
        term in doc for doc in documents
    )

    if document_frequency == 0:
        return 0.0

    idf = math.log(
        len(documents) / document_frequency
    )

    return tf * idf

import json
import joblib

from pathlib import Path
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]

@lru_cache(maxsize=1)
def load_ticket_router():

    config = json.loads(
        (ROOT / "models/ticket_router.json").read_text()
    )

    if config["model"] == "TF-IDF":

        model = joblib.load(
            ROOT / "models/ticket_tfidf_v1.pkl"
        )

        return config["model"], model, None

    import torch
    from src.text_mlp import TicketMLP

    checkpoint = torch.load(
        ROOT / "models/ticket_mlp_v1.pt",
        map_location="cpu",
        weights_only=True
    )

    labels = checkpoint["classes"]

    model = TicketMLP(len(labels))
    model.load_state_dict(checkpoint["state_dict"])
    model.eval()

    return config["model"], model, labels

def classify_ticket(text):

    name, model, labels = load_ticket_router()

    if name == "TF-IDF":

        probabilities = model.predict_proba([text])[0]

        idx = probabilities.argmax()

        return (
            str(model.classes_[idx]),
            float(probabilities[idx])
        )

    import torch
    from src.text_mlp import encode_texts

    cleaned = " ".join(clean_text(text))

    vector = torch.tensor(
        encode_texts([cleaned]),
        dtype=torch.float32
    )

    with torch.no_grad():

        probabilities = torch.softmax(
            model(vector), dim=1
        )[0]

    idx = int(probabilities.argmax())

    return labels[idx], float(probabilities[idx])
