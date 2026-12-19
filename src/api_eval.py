
import json
import time
import uuid
import requests
import pandas as pd
import numpy as np

from pathlib import Path
from src.predict import predict_one, predict_batch

BASE_URL = "http://127.0.0.1:8000"

orders = pd.read_csv(
    "data/processed/orders_clean.csv"
)

cleaned = orders.drop(
    columns=["refund_requested"],
    errors="ignore"
)

payloads = json.loads(
    cleaned.head(2).to_json(orient="records")
)

session_id = uuid.uuid4().hex

tests = [
    ("/predict-risk", payloads[0], 200),
    ("/predict-risk", payloads[1], 200),
    ("/predict-risk", {"order_id": "INVALID"}, 422),

    ("/triage", {"text": "My order is very late"}, 200),
    ("/triage", {"text": "Money deducted twice"}, 200),
    ("/triage", {"text": ""}, 422),

    ("/ask", {
        "message": "My order ORD000266 was late",
        "session_id": session_id
    }, 200),

    ("/ask", {
        "message": "Will I get any compensation for it?",
        "session_id": session_id
    }, 200),

    ("/ask", {
        "message": "",
        "session_id": session_id
    }, 422)
]

report = "# API Testing Report\n\n"

report += "## Server Startup Command\n\n"
report += "python -m uvicorn app:app --host 127.0.0.1 --port 8000\n\n"

results = []

fence = chr(96) * 3

for endpoint, payload, expected in tests:

    start = time.perf_counter()

    response = requests.post(
        BASE_URL + endpoint,
        json=payload,
        timeout=180
    )

    elapsed = (
        time.perf_counter() - start
    ) * 1000

    passed = response.status_code == expected

    results.append({
        "Endpoint": endpoint,
        "Expected": expected,
        "Actual": response.status_code,
        "Time ms": round(elapsed, 3),
        "Status": "PASS" if passed else "FAIL"
    })

    try:
        response_body = response.json()
    except ValueError:
        response_body = response.text

    report += f"\n## POST {endpoint}\n\n"
    report += f"Status: {response.status_code}\n\n"
    report += f"Response time: {elapsed:.3f} ms\n\n"

    report += "Request:\n\n" + fence + "json\n"
    report += json.dumps(payload, indent=2)
    report += "\n" + fence + "\n\n"

    report += "Response:\n\n" + fence + "json\n"
    report += json.dumps(response_body, indent=2)
    report += "\n" + fence + "\n\n"

table = pd.DataFrame(results)

print(table.to_string(index=False))

print(
    "\nAPI Tests Passed:",
    (table["Status"] == "PASS").sum(),
    "/ 9"
)

report += "\n## API Test Summary\n\n"
report += table.to_markdown(index=False)

# Single prediction timing

predict_one(cleaned.iloc[0].to_dict())

start = time.perf_counter()

for _, row in cleaned.head(100).iterrows():

    predict_one(row.to_dict())

single_time = time.perf_counter() - start

# Batch prediction timing

start = time.perf_counter()

batch = predict_batch(
    "data/processed/orders_clean.csv",
    "data/processed/refund_predictions.csv"
)

batch_time = time.perf_counter() - start

timing = pd.DataFrame([
    {
        "Mode": "Single",
        "Orders": 100,
        "Total Time ms": single_time * 1000,
        "Per Order ms": single_time * 1000 / 100
    },
    {
        "Mode": "Batch",
        "Orders": len(batch),
        "Total Time ms": batch_time * 1000,
        "Per Order ms": batch_time * 1000 / len(batch)
    }
])

# Prediction consistency test

sample = cleaned.sample(20, random_state=42)

single = [
    predict_one(row.to_dict())
    for _, row in sample.iterrows()
]

batch_values = batch.loc[
    sample.index,
    "risk_probability"
].to_numpy()

difference = np.max(
    np.abs(np.asarray(single) - batch_values)
)

np.testing.assert_allclose(
    single,
    batch_values,
    atol=1e-9,
    rtol=0
)

print("\nPrediction Timing:")
print(timing.to_string(index=False))

print("\nMaximum Probability Difference:", difference)
print("Single and Batch Consistency Test: PASS")

report += "\n\n## Batch versus Real-Time Prediction\n\n"
report += timing.to_markdown(index=False)
report += f"\n\nMaximum probability difference: {difference}\n"
report += "\nSingle predictions support live customer care."
report += "\nBatch predictions support nightly proactive checks."
report += "\nBatch processing reduces repeated computation."
report += "\nBoth modes use the same trained model."
report += "\nHuman review is required for consequential refund decisions."

Path("docs/api_log.md").write_text(
    report,
    encoding="utf-8"
)

print("\nAPI Log created successfully")
