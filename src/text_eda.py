
import pandas as pd
import math

from pathlib import Path
from src.text import clean_text, preprocess, tfidf_manual

from sklearn.feature_extraction.text import (
    CountVectorizer,
    TfidfVectorizer
)

tickets = pd.read_csv("data/raw/tickets.csv")

corpus = tickets["ticket_text"].apply(
    preprocess
).tolist()

# Bag of Words

bow_vectorizer = CountVectorizer()
bow = bow_vectorizer.fit_transform(corpus)

# TF-IDF

tfidf_vectorizer = TfidfVectorizer()
tfidf = tfidf_vectorizer.fit_transform(corpus)

def sparsity(matrix):
    total = matrix.shape[0] * matrix.shape[1]
    return (1 - matrix.nnz / total) * 100

summary = pd.DataFrame([
    {
        "Method": "Bag of Words",
        "Vocabulary": len(bow_vectorizer.vocabulary_),
        "Shape": str(bow.shape),
        "Zero Cells (%)": sparsity(bow)
    },
    {
        "Method": "TF-IDF",
        "Vocabulary": len(tfidf_vectorizer.vocabulary_),
        "Shape": str(tfidf.shape),
        "Zero Cells (%)": sparsity(tfidf)
    }
])

# Manual TF-IDF example

doc_index = next(
    i for i, doc in enumerate(corpus)
    if "refund" in doc.split()
)

term = "refund"
words = corpus[doc_index].split()

tf = words.count(term) / len(words)

df = sum(
    term in doc.split()
    for doc in corpus
)

idf = math.log(len(corpus) / df)

score = tfidf_manual(corpus, doc_index, term)

top5 = sorted(
    [
        (word, tfidf_manual(corpus, doc_index, word))
        for word in set(words)
    ],
    key=lambda item: (-item[1], item[0])
)[:5]

examples = tickets[["ticket_text"]].head().copy()

examples["Cleaned"] = examples["ticket_text"].apply(
    lambda s: " ".join(clean_text(s))
)

examples["Preprocessed"] = examples["ticket_text"].apply(
    preprocess
)

balance = tickets["category"].value_counts()

print("Vectorization Results:")
print(summary.to_string(index=False))

print("\nManual TF-IDF:", score)
print("\nTop 5 Terms:", top5)
print("\nTicket Categories:")
print(balance)

report = (
    "# NLP Ticket Classification Report\n\n"
    "## Text Cleaning Examples\n\n"
    + examples.to_markdown(index=False)
    + "\n\n## Stemming vs Lemmatization\n\n"
    "Snowball stemming was selected because it efficiently "
    "groups related word forms for ticket classification.\n\n"
    "| Word | Stem | Lemma |\n"
    "|---|---|---|\n"
    "| delivery | deliveri | delivery |\n"
    "| quality | qualiti | quality |\n"
    "| received | receiv | receive |\n\n"
    "## Bag of Words and TF-IDF\n\n"
    + summary.to_markdown(index=False)
    + "\n\n## Manual TF-IDF Calculation\n\n"
    f"Ticket index: {doc_index}\n\n"
    f"Term: {term}\n\n"
    f"TF = {words.count(term)} / {len(words)} = {tf:.6f}\n\n"
    f"IDF = log({len(corpus)} / {df}) = {idf:.6f}\n\n"
    f"TF-IDF = {tf:.6f} x {idf:.6f} = {score:.6f}\n\n"
    "## Top Five Terms\n\n"
    + pd.DataFrame(
        top5, columns=["Term", "TF-IDF"]
    ).to_markdown(index=False)
    + "\n\n## Class Balance\n\n"
    + balance.to_markdown()
)

Path("docs/text_report.md").write_text(
    report, encoding="utf-8"
)

print("\nNLP Report created successfully")
