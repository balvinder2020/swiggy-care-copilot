
import re

from src.text_mlp import encode_texts
from src.rag import cosine_sim

MAX_CONTEXT_TOKENS = 150

class Memory:

    def __init__(self):

        self.buffer = []
        self.key_facts = {}
        self.vector_memory = []
        self.turn_number = 0

    def update_facts(self, text):

        name = re.search(
            r"\b(?i:i am|my name is)\s+"
            r"([A-Z][A-Za-z'-]+(?:\s+[A-Z][A-Za-z'-]+)*)",
            text
        )

        city = re.search(
            r"\b(?i:from)\s+"
            r"([A-Z][A-Za-z'-]+(?:\s+[A-Z][A-Za-z'-]+)*)",
            text
        )

        order_ids = re.findall(
            r"\bORD\d{6}\b",
            text,
            re.IGNORECASE
        )

        if name:
            self.key_facts["name"] = name.group(1)

        if city:
            self.key_facts["city"] = city.group(1)

        if order_ids:
            self.key_facts["last_order_id"] = (
                order_ids[-1].upper()
            )

    def add_turn(self, role, text):

        self.buffer.append({
            "role": role,
            "text": text
        })

        if role.lower() == "user":

            self.turn_number += 1

            self.update_facts(text)

            vector = encode_texts([text])[0]

            self.vector_memory.append({
                "turn": self.turn_number,
                "text": text,
                "vector": vector.tolist()
            })

    def recall(self, query, k=2):

        if not self.vector_memory:
            return []

        query_vector = encode_texts([query])[0]

        results = []

        for item in self.vector_memory:

            results.append({
                "turn": item["turn"],
                "text": item["text"],
                "score": cosine_sim(
                    query_vector,
                    item["vector"]
                )
            })

        return sorted(
            results,
            key=lambda x: x["score"],
            reverse=True
        )[:k]

    def history_for_prompt(self):

        selected = []
        tokens = 0

        for turn in reversed(self.buffer):

            count = len(turn["text"].split())

            if tokens + count > MAX_CONTEXT_TOKENS:
                break

            selected.append(turn)
            tokens += count

        return list(reversed(selected))

    def buffer_tokens(self):

        return sum(
            len(turn["text"].split())
            for turn in self.history_for_prompt()
        )
