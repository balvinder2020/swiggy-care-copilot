
import re
import pandas as pd

from pathlib import Path
from functools import lru_cache

from src.predict import predict_one, RISK_THRESHOLD
from src.rag import retrieve

ROOT = Path(__file__).resolve().parents[1]

@lru_cache(maxsize=1)
def load_orders():

    return pd.read_csv(
        ROOT / "data/processed/orders_clean.csv"
    ).set_index("order_id", drop=False)

def lookup_order(order_id):

    if not isinstance(order_id, str):
        return {"error": "Invalid order ID."}

    if not re.fullmatch(r"ORD\d{6}", order_id):

        return {
            "error": "Order ID must contain ORD followed by six digits."
        }

    orders = load_orders()

    if order_id not in orders.index:

        return {"error": "Order not found."}

    return orders.loc[order_id].to_dict()

# Tool 1: Get Order Details

def get_order_details(order_id):
    """Look up an order and return its delivery details."""

    row = lookup_order(order_id)

    if "error" in row:
        return row

    delay = (
        row["actual_delivery_min"]
        - row["promised_eta_min"]
    )

    return {
        "order_id": order_id,
        "city": row["city"],
        "payment_mode": row["payment_mode"],
        "promised_eta_min": int(row["promised_eta_min"]),
        "actual_delivery_min": int(row["actual_delivery_min"]),
        "delay_min": int(delay),
        "order_value_inr": float(row["order_value_inr"]),
        "membership_level": row["membership_level"]
    }

# Tool 2: Check Delay Compensation

def check_delay_compensation(order_id):
    """Calculate delay compensation according to policy P01."""

    details = get_order_details(order_id)

    if "error" in details:
        return details

    delay = details["delay_min"]

    if delay >= 60:
        amount = 100

    elif delay >= 30:
        amount = 50

    else:
        amount = 0

    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": amount,
        "policy_id": "P01"
    }

# Tool 3: Predict Refund Risk

def predict_refund_risk(order_id):
    """Predict refund risk using the champion model."""

    row = lookup_order(order_id)

    if "error" in row:
        return row

    probability = predict_one(row)

    return {
        "order_id": order_id,
        "risk_probability": probability,
        "threshold": RISK_THRESHOLD,
        "is_risky": probability >= RISK_THRESHOLD
    }

# Tool 4: Search Policy

def search_policy(query):
    """Retrieve the three most relevant policies."""

    results = retrieve(query, k=3)

    return {
        "results": [
            {
                "id": result["id"],
                "text": result["text"],
                "score": result["score"]
            }
            for result in results
        ]
    }
