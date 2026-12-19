
from datetime import date
from typing import Literal, Annotated

from fastapi import FastAPI, HTTPException

from pydantic import (
    BaseModel,
    Field,
    ConfigDict,
    StringConstraints
)

from src.predict import predict_one, RISK_THRESHOLD
from src.text import classify_ticket
from src.agent import run_agent
from src.memory import Memory

app = FastAPI(
    title="Swiggy Care Copilot",
    version="1.0.0"
)

sessions = {}

NonEmptyText = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=4000
    )
]

class OrderInput(BaseModel):

    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(pattern=r"^ORD\d{6}$")
    customer_id: str = Field(pattern=r"^C\d{4}$")

    order_date: date

    order_hour: int = Field(ge=0, le=23)

    city: str

    city_tier: Literal["Metro", "Tier-2"]

    cuisine_category: Literal[
        "North Indian", "South Indian", "Biryani",
        "Fast Food", "Desserts", "Chinese"
    ]

    membership_level: Literal[
        "Basic", "Silver", "Gold"
    ]

    payment_mode: Literal[
        "UPI", "Card", "Cash on Delivery", "Wallet"
    ]

    weather: Literal["Clear", "Rain"]

    items_count: int = Field(gt=0)

    order_value_inr: float = Field(gt=0)

    delivery_distance_km: float = Field(gt=0)

    promised_eta_min: int = Field(gt=0)
    actual_delivery_min: int = Field(gt=0)

    restaurant_rating: float = Field(ge=0, le=5)

    customer_age: float = Field(ge=18, le=120)

    customer_tenure_days: int = Field(ge=0)

    orders_last_90d: int = Field(ge=0)

    avg_order_value_inr: float = Field(gt=0)

    is_high_value_order: bool

class TicketInput(BaseModel):

    text: NonEmptyText

class AskInput(BaseModel):

    message: NonEmptyText
    session_id: NonEmptyText

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "model_version": "v2"
    }

@app.post("/predict-risk")
def predict_risk(order: OrderInput):

    try:

        probability = predict_one(
            order.model_dump(mode="json")
        )

        return {
            "order_id": order.order_id,
            "risk_probability": probability,
            "threshold": RISK_THRESHOLD,
            "is_risky": probability >= RISK_THRESHOLD
        }

    except (ValueError, KeyError) as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

@app.post("/triage")
def triage(ticket: TicketInput):

    category, confidence = classify_ticket(
        ticket.text
    )

    return {
        "category": category,
        "confidence": confidence
    }

@app.post("/ask")
def ask(request: AskInput):

    if request.session_id not in sessions:

        sessions[request.session_id] = Memory()

    return run_agent(
        request.message,
        sessions[request.session_id]
    )
