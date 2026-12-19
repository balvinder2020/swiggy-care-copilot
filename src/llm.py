
import re
import json

from pathlib import Path
from src.rag import retrieve

ROOT = Path(__file__).resolve().parents[1]

MIN_SCORE = json.loads(
    (ROOT / "models/rag_threshold.json").read_text()
)["MIN_SCORE"]

REFUSAL = "No policy found for this question."

def build_prompt(query, chunks, history=None):

    template = (
        ROOT / "prompts/system_prompt.md"
    ).read_text(encoding="utf-8")

    if not chunks:

        context = "INSUFFICIENT"

    else:

        lines = []

        for chunk in chunks:

            tag = chunk.get(
                "id", "MEMORY"
            ).strip("[]")

            content = json.dumps(
                {"text": chunk["text"]},
                ensure_ascii=False
            )

            lines.append(f"[{tag}] {content}")

        context = "\n".join(lines)

    return template.format(
        query=json.dumps(query, ensure_ascii=False),
        history=json.dumps(history or [], default=str),
        context=context
    )

def mock_llm(prompt):

    context = prompt.split(
        "\nContext:\n", 1
    )[1].split(
        "\nConstraint:\n", 1
    )[0].strip()

    if not context or context == "INSUFFICIENT":

        return REFUSAL

    first_line = context.splitlines()[0]

    match = re.match(
        r"^\[(P\d{2}|MEMORY)\]\s+(.*)$",
        first_line
    )

    if not match:

        return REFUSAL

    tag = match.group(1)

    content = json.loads(
        match.group(2)
    )["text"]

    # Remove Markdown policy heading

    content = re.sub(
        r"^##[^\n]*\n",
        "",
        content
    )

    words = content.split()

    response = " ".join(words[:78])

    return f"{response} [{tag}]"

def answer(query):

    chunks = retrieve(query, k=3)

    if not chunks or chunks[0]["score"] < MIN_SCORE:
        chunks = []

    prompt = build_prompt(
        query,
        chunks,
        history=[]
    )

    return mock_llm(prompt)
