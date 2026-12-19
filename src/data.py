
import pandas as pd

def read_orders(path):
    return pd.read_csv(path)

def read_tickets(path):
    return pd.read_csv(path)

def audit_orders(df):
    return {
        "shape": df.shape,
        "data_types": df.dtypes,
        "missing_values": df.isnull().sum(),
        "duplicates": df.duplicated().sum(),
        "statistics": df.describe()
    }

def clean_orders(df):
    df = df.drop_duplicates().copy()

    df["order_date"] = pd.to_datetime(
        df["order_date"], format="%d-%m-%Y"
    )

    for column in ["restaurant_rating", "customer_age"]:
        df[column] = df[column].fillna(df[column].median())

    Q1 = df["order_value_inr"].quantile(0.25)
    Q3 = df["order_value_inr"].quantile(0.75)
    IQR = Q3 - Q1

    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    df["is_high_value_order"] = (
        (df["order_value_inr"] < lower) |
        (df["order_value_inr"] > upper)
    )

    return df
