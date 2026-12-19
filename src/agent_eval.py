
import json
import pandas as pd

from pathlib import Path
from src.agent import run_agent
from src.memory import Memory

messages = [
    "Hi, I am Aarav from Pune.",
    "My order ORD000266 was very late.",
    "Will I get any compensation for it?",
    "Also what is the refund timeline for UPI?",
    "Can I use two promo codes next time?",
    "How do I change my registered mobile number?",
    "Do Gold members get free delivery?",
    "The app freezes on the cart page.",
    "What is the cancellation fee after the restaurant accepts?",
    "Is Cash on Delivery allowed for a 2500 rupee order?",
    "Remind me which order I complained about and what is my name?",
    "What did I ask earlier about changing my number?"
]

session = Memory()

transcript = []
memory_checks = []

report = """# AI Agent Report

## Agent Rule Table

| Condition | Action |
|---|---|
| Empty or malformed input | Polite refusal, no tools |
| Unknown order | Get order details only |
| Valid order ID | Get order details and check compensation |
| Refund risk question with order ID | Also predict refund risk |
| Compensation follow-up | Use remembered order ID |
| Name or order recall | Use key facts |
| Earlier-question recall | Use vector memory |
| Greeting | Respond directly |
| Policy question | Search policy and apply similarity threshold |

## Scripted Conversation
"""

# Test 12-turn conversation

for turn, message in enumerate(messages, start=1):

    result = run_agent(message, session)

    tools = [
        entry["action"]
        for entry in result["trace"]
    ]

    recalled = result.get("recalled", [])

    row = {
        "Turn": turn,
        "User": message,
        "Answer": result["answer"],
        "Tools": tools,
        "Buffer Tokens": result["buffer_tokens"],
        "Older Turns Dropped": result.get(
            "older_turns_dropped", False
        ),
        "Recalled": recalled
    }

    transcript.append(row)

    print(f"\nTURN {turn}")
    print("USER:", message)
    print("AGENT:", result["answer"])
    print("TOOLS:", tools)
    print("BUFFER:", result["buffer_tokens"])
    print("OLDER TURNS DROPPED:", row["Older Turns Dropped"])
    print("RECALLED:", recalled)

    report += (
        f"\n### Turn {turn}\n\n"
        f"User: {message}\n\n"
        f"Answer: {result['answer']}\n\n"
        f"Tools: {tools}\n\n"
        f"Buffer tokens: {result['buffer_tokens']}\n\n"
        f"Older turns dropped: {row['Older Turns Dropped']}\n\n"
        f"Recalled turns: {recalled}\n\n"
        "Trace:\n\n```json\n"
        + json.dumps(result["trace"], indent=2)
        + "\n```\n"
    )

turn3 = transcript[2]["Answer"]
turn11 = transcript[10]["Answer"]
turn12 = transcript[11]["Answer"]

memory_checks = {
    "Turn 3 - Remembered order": (
        "ORD000266" in turn3
        and "104 minutes" in turn3
        and "INR 100" in turn3
    ),

    "Turn 11 - Key facts": (
        "Aarav" in turn11
        and "ORD000266" in turn11
        and transcript[10]["Older Turns Dropped"]
    ),

    "Turn 12 - Vector recall": (
        "turn 6" in turn12.lower()
        and "registered mobile number" in turn12.lower()
    ),

    "Context window limit": all(
        row["Buffer Tokens"] <= 150
        for row in transcript
    )
}

print("\nMEMORY CHECKS:")
print(memory_checks)

report += (
    "\n## Memory Evaluation\n\n"
    + pd.Series(memory_checks).to_markdown()
    + "\n\nTurn 3 uses remembered order information. "
    "Turn 11 uses key facts and turn 12 uses vector recall.\n"
)

# Test eight mandatory scenarios

scenarios = [
    ("ORD000266 was delivered so late, what do I get?", 104, 100),
    ("Order ORD000047 arrived late", 58, 50),
    ("ORD000009 reached after a long wait", 30, 50),
    ("ORD000001 was a bit late", 29, 0),
    ("ORD000002 was fine, just checking the status", 8, 0),
    ("ORD999999 never reached me", None, None),
    ("Where is ORD00026?", None, None),
    ("How long does a card refund take?", None, None)
]

results = []

for number, scenario in enumerate(scenarios, start=1):

    message, expected_delay, expected_amount = scenario

    result = run_agent(message, Memory())

    tools = [
        entry["action"]
        for entry in result["trace"]
    ]

    compensation = next(
        (
            item["observation"]
            for item in result["trace"]
            if item["action"] == "check_delay_compensation"
        ),
        {}
    )

    delay = compensation.get("delay_min")
    amount = compensation.get("compensation_inr")

    if number <= 5:

        passed = (
            delay == expected_delay
            and amount == expected_amount
            and result["answer"].endswith("[P01]")
        )

    elif number == 6:

        passed = (
            tools == ["get_order_details"]
            and "error" in result["trace"][0]["observation"]
            and "could not find" in result["answer"]
        )

    elif number == 7:

        passed = (
            not tools
            and "valid order ID" in result["answer"]
        )

    else:

        passed = (
            "search_policy" in tools
            and result["answer"].endswith("[P02]")
        )

    results.append({
        "Scenario": number,
        "Question": message,
        "Tools": ", ".join(tools),
        "Expected Delay": expected_delay,
        "Actual Delay": delay,
        "Expected INR": expected_amount,
        "Actual INR": amount,
        "Answer": result["answer"],
        "Status": "PASS" if passed else "FAIL"
    })

table = pd.DataFrame(results)

print("\nSCENARIO RESULTS:")
print(table.to_string(index=False))

print(
    "\nScenarios Passed:",
    (table["Status"] == "PASS").sum(),
    "/ 8"
)

# Empty message validation

empty = run_agent("   ", Memory())

empty_passed = (
    empty["trace"] == []
    and "valid customer message" in empty["answer"]
)

print("\nEmpty Message Answer:", empty["answer"])
print("Empty Message Test Passed:", empty_passed)

report += (
    "\n## Scenario Evaluation\n\n"
    + table.to_markdown(index=False)
    + f"\n\nPassed: {(table['Status'] == 'PASS').sum()}/8"
    + f"\n\nEmpty message response: {empty['answer']}"
    + f"\n\nEmpty message passed: {empty_passed}"
    + """

## Single Agent versus Multiple Agents

- A single agent is sufficient for this small care workflow.
- It simplifies tool routing and conversation state management.
- Multiple agents may become useful when workflow complexity increases.
- A triage agent could classify customer complaints.
- An order agent could retrieve delivery and refund details.
- A policy agent could retrieve and cite handbook sections.
- A coordinator could pass order IDs, categories and verified tool results between agents.
- Human agents should review uncertain and high-risk decisions.
"""
)

Path("docs/agent_report.md").write_text(
    report, encoding="utf-8"
)

print("\nAgent Report created successfully")
