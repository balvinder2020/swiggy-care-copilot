# Data Audit Report

Raw shape: (4080, 21)

Duplicate rows: 80

Cleaned shape: (4000, 22)

Missing after cleaning: 0

## Column Audit

|                      | Data Type   |   Missing Values |
|:---------------------|:------------|-----------------:|
| order_id             | object      |                0 |
| customer_id          | object      |                0 |
| order_date           | object      |                0 |
| order_hour           | int64       |                0 |
| city                 | object      |                0 |
| city_tier            | object      |                0 |
| cuisine_category     | object      |                0 |
| membership_level     | object      |                0 |
| payment_mode         | object      |                0 |
| weather              | object      |                0 |
| items_count          | int64       |                0 |
| order_value_inr      | int64       |                0 |
| delivery_distance_km | float64     |                0 |
| promised_eta_min     | int64       |                0 |
| actual_delivery_min  | int64       |                0 |
| restaurant_rating    | float64     |              169 |
| customer_age         | float64     |              195 |
| customer_tenure_days | int64       |                0 |
| orders_last_90d      | int64       |                0 |
| avg_order_value_inr  | int64       |                0 |
| refund_requested     | int64       |                0 |

## Descriptive Statistics

|       |   order_hour |   items_count |   order_value_inr |   delivery_distance_km |   promised_eta_min |   actual_delivery_min |   restaurant_rating |   customer_age |   customer_tenure_days |   orders_last_90d |   avg_order_value_inr |   refund_requested |
|:------|-------------:|--------------:|------------------:|-----------------------:|-------------------:|----------------------:|--------------------:|---------------:|-----------------------:|------------------:|----------------------:|-------------------:|
| count |   4080       |    4080       |          4080     |             4080       |         4080       |             4080      |         3911        |      3885      |               4080     |        4080       |              4080     |        4080        |
| mean  |     17.2833  |       3.58922 |           397.344 |                4.13203 |           36.5123  |               50.9583 |            4.08405  |        40.7977 |                557.574 |          10.913   |               370.72  |           0.106863 |
| std   |      3.78039 |       1.58362 |           370.4   |                2.36874 |            9.91718 |               18.8397 |            0.491884 |        13.8887 |                293.422 |           5.77506 |               184.174 |           0.308977 |
| min   |     10       |       1       |            95     |                0.4     |           15       |               13      |            2.5      |        18      |                  3     |           1       |               156     |           0        |
| 25%   |     14       |       2       |           244.75  |                2.4     |           29       |               39      |            3.7      |        28      |                417.75  |           5       |               262     |           0        |
| 50%   |     18       |       3       |           312     |                3.7     |           35       |               49      |            4.1      |        41      |                588     |          13       |               298.5   |           0        |
| 75%   |     20       |       5       |           430     |                5.4     |           42       |               59      |            4.4      |        53      |                755     |          15       |               355     |           0        |
| max   |     23       |       9       |          8874     |               14       |           80       |              290      |            5        |        65      |               1309     |          22       |               963     |           1        |

## Cleaning and Feature Engineering

- Exact duplicate records were removed.
- Missing customer ages and restaurant ratings were
  filled using medians, which resist extreme values.
- IQR outliers were flagged rather than deleted.
- Raw data was preserved.
- Distance bands: 0–3 km, above 3–7 km, above 7 km.
- Membership encoding: Basic=0, Silver=1, Gold=2.
- Alphabetical encoding would incorrectly place Gold
  before Silver. Ordinal encoding preserves the hierarchy.
- Scaling is fitted within model training only.
- Cleaning and segmentation on all rows are known
  methodological simplifications required by the brief.


Python: 3.13.18

Pandas: 2.2.3

NumPy: 2.4.6

## Data Reproducibility Notes

- Raw datasets are generated using src/generate_data.py.
- Raw data is preserved without manual changes.
- All cleaning and transformations are written to data/processed.
- The reusable preparation pipeline is available in src/prepare.py.
