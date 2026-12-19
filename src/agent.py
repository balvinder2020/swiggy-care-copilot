
import re
import json

from src.memory import Memory
from src.text import classify_ticket
from src.llm import build_prompt, mock_llm, MIN_SCORE
from src.tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy
)

def run_agent(message, session):

    message = str(message).strip()
    lower = message.lower()

    trace = []

    # PERCEIVE

    order_tokens = re.findall(
        r"\bORD\d[A-Za-z0-9_-]*\b",
        message,
        re.IGNORECASE
    )

    order_tokens += [
        token for token in re.findall(
            r"\bORD[A-Z_-]+[A-Z0-9_-]*\b", message
        )
        if token not in ["ORDER", "ORDERS", "ORDINARY"]
    ]

    order_id = (
        order_tokens[0].upper()
        if order_tokens else None
    )

    perception = {
        "message": message,
        "order_id": order_id,
        "category": None
    }

    # REASON: validate before tool execution

    invalid_id = any(
        not re.fullmatch(r"ORD\d{6}", token.upper())
        for token in order_tokens
    )

    if not message or invalid_id:

        response = (
            "Please enter a valid customer message."
            if not message else
            "Please provide a valid order ID with "
            "ORD followed by six digits."
        )

        session.add_turn("user", message)
        session.add_turn("AI", response)

        return {
            "answer": response,
            "trace": [],
            "perception": perception,
            "recalled": [],
            "buffer_tokens": session.buffer_tokens()
        }

    category, confidence = classify_ticket(message)

    perception["category"] = category
    perception["confidence"] = confidence

    recalled = session.recall(message, k=2)

    session.add_turn("user", message)

    # ACT: record actual tool calls

    def call_tool(function, thought, argument):

        observation = function(argument)

        trace.append({
            "thought": thought,
            "action": function.__name__,
            "action_input": argument,
            "observation": observation
        })

        return observation

    def finish(chunks=None, direct_answer=None):

        history = {
            "key_facts": session.key_facts,
            "buffer": session.history_for_prompt(),
            "recalled": recalled
        }

        if direct_answer is None:

            prompt = build_prompt(
                message, chunks or [], history
            )

            response = mock_llm(prompt)

        else:

            response = direct_answer

        session.add_turn("AI", response)

        return {
            "answer": response,
            "trace": trace,
            "perception": perception,
            "recalled": recalled,
            "buffer_tokens": session.buffer_tokens(),
            "older_turns_dropped": (
                len(session.history_for_prompt())
                < len(session.buffer)
            )
        }

    # Remember an order for compensation follow-ups

    if not order_id and any(
        word in lower
        for word in ["compensation", "late", "delay"]
    ):

        order_id = session.key_facts.get(
            "last_order_id"
        )

    # Order-based tools

    if order_id:

        details = call_tool(
            get_order_details,
            "Validate order and retrieve delivery details.",
            order_id
        )

        if "error" in details:

            return finish(
                direct_answer=(
                    "Sorry, I could not find this order. "
                    "Please verify your order ID."
                )
            )

        compensation = call_tool(
            check_delay_compensation,
            "Apply policy P01 to the verified delivery delay.",
            order_id
        )

        fact = (
            f"Order {order_id} had a promised delivery "
            f"time of {details['promised_eta_min']} minutes "
            f"and actual delivery time of "
            f"{details['actual_delivery_min']} minutes. "
            f"The delivery delay was "
            f"{compensation['delay_min']} minutes. "
            f"Eligible delay compensation is "
            f"INR {compensation['compensation_inr']}."
        )

        extra = [details, compensation]

        if "refund" in lower or "risk" in lower:

            risk = call_tool(
                predict_refund_risk,
                "Evaluate refund risk for the order.",
                order_id
            )

            fact += (
                f" Predicted refund risk is "
                f"{risk['risk_probability']:.2%}. "
                "This is a prediction, not a refund decision."
            )

            extra.append(risk)

        return finish([
            {"id": "P01", "text": fact},
            {
                "id": "MEMORY",
                "text": json.dumps(extra)
            }
        ])

    # Key-facts memory questions

    if (
        "my name" in lower
        or "which order" in lower
    ):

        name = session.key_facts.get(
            "name", "not provided"
        )

        remembered_order = session.key_facts.get(
            "last_order_id", "not provided"
        )

        return finish([{
            "id": "MEMORY",
            "text": (
                f"Your name is {name}. "
                f"The order you mentioned was "
                f"{remembered_order}."
            )
        }])

    # Vector-memory questions

    if any(
        phrase in lower
        for phrase in [
            "what did i ask",
            "what did i say",
            "earlier",
            "previously"
        ]
    ) and recalled:

        previous = recalled[0]

        return finish([{
            "id": "MEMORY",
            "text": (
                f"In turn {previous['turn']}, "
                f"you asked: {previous['text']}"
            )
        }])

    # Greeting

    if re.search(
        r"^(hi|hello|hey)\b", lower
    ):

        name = session.key_facts.get(
            "name", "customer"
        )

        return finish(
            direct_answer=(
                f"Hello {name}! "
                "How can I help you today?"
            )
        )

    # Policy questions and complaints

    policies = call_tool(
        search_policy,
        f"Retrieve care policies for category {category}.",
        message
    )["results"]

    if not policies or policies[0]["score"] < MIN_SCORE:

        policies = []

    return finish(policies)
