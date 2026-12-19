
import re
import json
import numpy as np

from pathlib import Path
from src.text_mlp import encode_texts
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parents[1]

STORE_PATH = (
    ROOT / "data/processed/policy_store.json"
)

# Section-based chunking

def section_chunks(text):

    matches = list(
        re.finditer(
            r"^##\s+(P\d{2})\b.*$",
            text,
            re.MULTILINE
        )
    )

    chunks = []

    for i, match in enumerate(matches):

        end = (
            matches[i + 1].start()
            if i + 1 < len(matches)
            else len(text)
        )

        chunks.append({
            "id": match.group(1),
            "text": text[match.start():end].strip(),
            "start": match.start(),
            "end": end
        })

    return chunks

# Fixed-size chunking

def fixed_size_chunks(text, size=200):

    sections = section_chunks(text)
    chunks = []

    for start in range(0, len(text), size):

        end = min(start + size, len(text))

        policy_ids = [
            s["id"] for s in sections
            if start < s["end"] and end > s["start"]
        ]

        chunks.append({
            "id": f"F{len(chunks) + 1:02d}",
            "text": text[start:end],
            "policy_ids": policy_ids,
            "start": start,
            "end": end
        })

    return chunks

# Manual cosine similarity

def cosine_sim(a, b):

    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    denominator = (
        np.linalg.norm(a) * np.linalg.norm(b)
    )

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)

# Convert chunks into embeddings

def embed_chunks(chunks):

    vectors = encode_texts([
        chunk["text"] for chunk in chunks
    ])

    assert vectors.shape[1] == 384

    return [
        {
            **chunk,
            "vector": vector.tolist()
        }

        for chunk, vector in zip(chunks, vectors)
    ]

# Load policy vector store

def load_store():

    return json.loads(
        STORE_PATH.read_text(encoding="utf-8")
    )

# Retrieve relevant policies

def retrieve(query, k=3, store=None):

    if store is None:
        store = load_store()

    query_vector = encode_texts([query])[0]

    results = []

    for chunk in store:

        results.append({
            **chunk,
            "score": cosine_sim(
                query_vector,
                chunk["vector"]
            )
        })

    return sorted(
        results,
        key=lambda x: x["score"],
        reverse=True
    )[:k]

def build_store():

    text = (
        ROOT / "data/raw/policies.md"
    ).read_text(encoding="utf-8")

    sections = section_chunks(text)
    fixed = fixed_size_chunks(text)

    assert len(sections) == 12

    section_store = embed_chunks(sections)
    fixed_store = embed_chunks(fixed)

    STORE_PATH.write_text(
        json.dumps(section_store, indent=2),
        encoding="utf-8"
    )

    fixed_path = (
        ROOT / "data/processed/policy_fixed_store.json"
    )

    fixed_path.write_text(
        json.dumps(fixed_store, indent=2),
        encoding="utf-8"
    )

    # Verify manual cosine similarity

    differences = []

    for i in range(20):

        a = section_store[i % 12]["vector"]
        b = section_store[(i + 3) % 12]["vector"]

        manual = cosine_sim(a, b)

        library = cosine_similarity(
            [a], [b]
        )[0, 0]

        differences.append(abs(manual - library))

    max_difference = max(differences)

    assert max_difference < 1e-6

    print("Section Chunks:", len(sections))
    print("Fixed-size Chunks:", len(fixed))
    print("Embedding Dimensions: 384")
    print("Maximum Cosine Difference:", max_difference)
    print("Cosine Similarity Test Passed")

    # Find real examples of split boundaries

    examples = []

    for chunk in fixed:

        start, end = chunk["start"], chunk["end"]

        cut_start = (
            start > 0
            and text[start - 1].isalnum()
            and text[start].isalnum()
        )

        cut_end = (
            end < len(text)
            and text[end - 1].isalnum()
            and text[end].isalnum()
        )

        if cut_start or cut_end:
            examples.append(chunk)

    report = (
        "# RAG Policy Assistant Report\n\n"
        f"Section chunks: {len(sections)}\n\n"
        f"Fixed-size chunks: {len(fixed)}\n\n"
        "Embedding dimensions: 384\n\n"
        f"Maximum cosine difference: {max_difference}\n\n"
        "## Fixed-size Chunk Examples\n\n"
    )

    for chunk in examples[:3]:

        report += (
            f"### {chunk['id']}\n\n"
            f"{chunk['text']}\n\n"
        )

    report += (
        "Fixed-size boundaries can split words and sentences, "
        "making policy conditions harder to interpret. "
        "Section-based chunking preserves complete policy context.\n"
    )

    (ROOT / "docs/rag_report.md").write_text(
        report, encoding="utf-8"
    )

if __name__ == "__main__":
    build_store()
