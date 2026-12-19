
import pandas as pd
import joblib
import json

from pathlib import Path
from functools import lru_cache

from src.features import build_features
from src.train import make_model_features

ROOT = Path(__file__).resolve().parents[1]

RISK_THRESHOLD = json.loads(
    (ROOT / "models/risk_threshold.json").read_text()
)["RISK_THRESHOLD"]

@lru_cache(maxsize=2)
def load_model(version="v2"):

    if version not in ["v1", "v2"]:
        raise ValueError("Invalid model version")

    return joblib.load(
        ROOT / f"models/model_{version}.pkl"
    )

@lru_cache(maxsize=1)
def load_segments():

    return pd.read_csv(
        ROOT / "data/processed/customer_segments.csv"
    ).set_index("customer_id")["segment"]

def predict_orders(df):

    df = build_features(df)

    df["segment"] = df["customer_id"].map(
        load_segments()
    )

    # Assign segment for previously unseen customers
    missing = df["segment"].isna()

    if missing.any():

        segmenter = joblib.load(
            ROOT / "models/segmenter.pkl"
        )

        columns = [
            "orders_last_90d",
            "avg_order_value_inr",
            "customer_tenure_days"
        ]

        scaled = segmenter["scaler"].transform(
            df.loc[missing, columns]
        )

        df.loc[missing, "segment"] = (
            segmenter["model"].predict(scaled)
        )

    df["segment"] = df["segment"].astype(int)

    model = load_model("v2")

    X = make_model_features(df)
    X = X.loc[:, model.feature_names_in_]

    return model.predict_proba(X)[:, 1]

def predict_one(order_dict):

    df = pd.DataFrame([order_dict])

    return float(predict_orders(df)[0])

def predict_batch(input_csv, output_csv):

    df = pd.read_csv(input_csv)

    probabilities = predict_orders(df)

    results = pd.DataFrame({
        "order_id": df["order_id"],
        "risk_probability": probabilities,
        "is_risky": probabilities >= RISK_THRESHOLD
    })

    results.to_csv(output_csv, index=False)

    return results
