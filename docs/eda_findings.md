# Exploratory Data Analysis

Analysis based on raw orders.

## Five Number Summary

|                      |   min |    25% |   50% |   75% |   max |
|:---------------------|------:|-------:|------:|------:|------:|
| order_value_inr      |  95   | 244.75 | 312   | 430   |  8874 |
| delivery_distance_km |   0.4 |   2.4  |   3.7 |   5.4 |    14 |
| actual_delivery_min  |  13   |  39    |  49   |  59   |   290 |
| restaurant_rating    |   2.5 |   3.7  |   4.1 |   4.4 |     5 |

## IQR Outliers

|                      |   Count |
|:---------------------|--------:|
| order_value_inr      |     421 |
| delivery_distance_km |     106 |
| actual_delivery_min  |     108 |
| restaurant_rating    |      13 |

## Skewness

|                      |         0 |
|:---------------------|----------:|
| order_value_inr      | 12.342    |
| delivery_distance_km |  1.05935  |
| actual_delivery_min  |  2.62939  |
| restaurant_rating    | -0.138545 |

Most skewed column: order_value_inr, because it has the highest absolute skewness.

## Correlation with Refund Requested

|                      |   refund_requested |
|:---------------------|-------------------:|
| refund_requested     |         1          |
| actual_delivery_min  |         0.334324   |
| restaurant_rating    |        -0.120365   |
| order_hour           |         0.0769163  |
| items_count          |         0.0511569  |
| orders_last_90d      |        -0.03367    |
| avg_order_value_inr  |         0.0333707  |
| delivery_distance_km |         0.0197072  |
| promised_eta_min     |         0.0170142  |
| customer_tenure_days |        -0.0153894  |
| customer_age         |        -0.00618309 |
| order_value_inr      |         0.00040502 |

## Refund Rate by city_tier

| city_tier   |   refund_requested |
|:------------|-------------------:|
| Metro       |            10.0555 |
| Tier-2      |            13.1265 |

## Refund Rate by payment_mode

| payment_mode     |   refund_requested |
|:-----------------|-------------------:|
| Card             |            10.9499 |
| Cash on Delivery |            12.069  |
| UPI              |            10.0091 |
| Wallet           |            11.4833 |

## Refund Rate by weather

| weather   |   refund_requested |
|:----------|-------------------:|
| Clear     |            9.79085 |
| Rain      |           14.4686  |