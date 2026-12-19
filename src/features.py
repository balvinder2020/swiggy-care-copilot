
import pandas as pd
import numpy as np

def build_features(df):

    df = df.copy()

    # Date and time features
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.month
    df["order_dayofweek"] = df["order_date"].dt.dayofweek
    df["is_weekend"] = df["order_dayofweek"].isin([5, 6])

    # Delivery delay features
    df["delay_min"] = (
        df["actual_delivery_min"] - df["promised_eta_min"]
    )

    df["delay_ratio"] = (
        df["delay_min"] / df["promised_eta_min"]
    )

    # Order value per item
    df["value_per_item"] = (
        df["order_value_inr"] / df["items_count"]
    )

    # Distance categories
    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=[0, 3, 7, np.inf],
        labels=["Short", "Medium", "Long"],
        include_lowest=True
    )

    # Membership encoding
    df["membership_level_code"] = df["membership_level"].map({
        "Basic": 0,
        "Silver": 1,
        "Gold": 2
    })

    # One-hot encoding
    categories = {
        "city_tier": ["Metro", "Tier-2"],
        "cuisine_category": [
            "North Indian", "South Indian", "Biryani",
            "Fast Food", "Desserts", "Chinese"
        ],
        "payment_mode": [
            "UPI", "Card", "Cash on Delivery", "Wallet"
        ],
        "weather": ["Clear", "Rain"]
    }

    for column, levels in categories.items():
        encoded = pd.get_dummies(
            pd.Categorical(df[column], categories=levels),
            prefix=column,
            dtype=int
        )
        encoded.index = df.index
        df = pd.concat([df, encoded], axis=1)

    return df
