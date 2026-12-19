# API Testing Report

## Server Startup Command

python -m uvicorn app:app --host 127.0.0.1 --port 8000


## POST /predict-risk

Status: 200

Response time: 86.845 ms

Request:

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```

Response:

```json
{
  "order_id": "ORD001627",
  "risk_probability": 0.2567170262336731,
  "threshold": 0.2,
  "is_risky": true
}
```


## POST /predict-risk

Status: 200

Response time: 41.047 ms

Request:

```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_high_value_order": false
}
```

Response:

```json
{
  "order_id": "ORD001259",
  "risk_probability": 0.028651941567659378,
  "threshold": 0.2,
  "is_risky": false
}
```


## POST /predict-risk

Status: 422

Response time: 5.069 ms

Request:

```json
{
  "order_id": "INVALID"
}
```

Response:

```json
{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": [
        "body",
        "order_id"
      ],
      "msg": "String should match pattern '^ORD\\d{6}$'",
      "input": "INVALID",
      "ctx": {
        "pattern": "^ORD\\d{6}$"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_id"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_date"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_hour"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "cuisine_category"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "membership_level"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "weather"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "delivery_distance_km"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "actual_delivery_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "restaurant_rating"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_age"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_tenure_days"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "orders_last_90d"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "avg_order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "is_high_value_order"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "INVALID"
      }
    }
  ]
}
```


## POST /triage

Status: 200

Response time: 1509.590 ms

Request:

```json
{
  "text": "My order is very late"
}
```

Response:

```json
{
  "category": "late_delivery",
  "confidence": 0.9978066086769104
}
```


## POST /triage

Status: 200

Response time: 28.370 ms

Request:

```json
{
  "text": "Money deducted twice"
}
```

Response:

```json
{
  "category": "payment_failure",
  "confidence": 0.9922972321510315
}
```


## POST /triage

Status: 422

Response time: 3.758 ms

Request:

```json
{
  "text": ""
}
```

Response:

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "text"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```


## POST /ask

Status: 200

Response time: 80.500 ms

Request:

```json
{
  "message": "My order ORD000266 was late",
  "session_id": "6e84826ee98744479062b0c5322a409b"
}
```

Response:

```json
{
  "answer": "Order ORD000266 had a promised delivery time of 30 minutes and actual delivery time of 134 minutes. The delivery delay was 104 minutes. Eligible delay compensation is INR 100. [P01]",
  "trace": [
    {
      "thought": "Validate order and retrieve delivery details.",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Apply policy P01 to the verified delivery delay.",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ],
  "perception": {
    "message": "My order ORD000266 was late",
    "order_id": "ORD000266",
    "category": "late_delivery",
    "confidence": 0.9596084356307983
  },
  "recalled": [],
  "buffer_tokens": 35,
  "older_turns_dropped": false
}
```


## POST /ask

Status: 200

Response time: 82.174 ms

Request:

```json
{
  "message": "Will I get any compensation for it?",
  "session_id": "6e84826ee98744479062b0c5322a409b"
}
```

Response:

```json
{
  "answer": "Order ORD000266 had a promised delivery time of 30 minutes and actual delivery time of 134 minutes. The delivery delay was 104 minutes. Eligible delay compensation is INR 100. [P01]",
  "trace": [
    {
      "thought": "Validate order and retrieve delivery details.",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Apply policy P01 to the verified delivery delay.",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ],
  "perception": {
    "message": "Will I get any compensation for it?",
    "order_id": null,
    "category": "refund_status",
    "confidence": 0.7815279960632324
  },
  "recalled": [
    {
      "turn": 1,
      "text": "My order ORD000266 was late",
      "score": 0.12813945856180153
    }
  ],
  "buffer_tokens": 72,
  "older_turns_dropped": false
}
```


## POST /ask

Status: 422

Response time: 3.636 ms

Request:

```json
{
  "message": "",
  "session_id": "6e84826ee98744479062b0c5322a409b"
}
```

Response:

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```


## API Test Summary

| Endpoint      |   Expected |   Actual |   Time ms | Status   |
|:--------------|-----------:|---------:|----------:|:---------|
| /predict-risk |        200 |      200 |    86.845 | PASS     |
| /predict-risk |        200 |      200 |    41.047 | PASS     |
| /predict-risk |        422 |      422 |     5.069 | PASS     |
| /triage       |        200 |      200 |  1509.59  | PASS     |
| /triage       |        200 |      200 |    28.37  | PASS     |
| /triage       |        422 |      422 |     3.758 | PASS     |
| /ask          |        200 |      200 |    80.5   | PASS     |
| /ask          |        200 |      200 |    82.174 | PASS     |
| /ask          |        422 |      422 |     3.636 | PASS     |

## Batch versus Real-Time Prediction

| Mode   |   Orders |   Total Time ms |   Per Order ms |
|:-------|---------:|----------------:|---------------:|
| Single |      100 |        4096.28  |     40.9628    |
| Batch  |     4000 |         218.007 |      0.0545018 |

Maximum probability difference: 0.0

Single predictions support live customer care.
Batch predictions support nightly proactive checks.
## Final API Performance Assessment

All nine API validation tests passed successfully.

The average single-order prediction time was
40.96 milliseconds, making single prediction
suitable for live customer support requests.

Batch prediction processed 4000 orders in
218.01 milliseconds in the test environment,
making it suitable for scheduled risk screening.

The maximum probability difference between
single and batch predictions was 0.0.

API performance may vary depending on hardware,
concurrent requests and deployment conditions.
Batch processing reduces repeated computation.
Both modes use the same trained model.
Human review is required for consequential refund decisions.
