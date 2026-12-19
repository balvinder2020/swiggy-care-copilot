# Modelling Report

## Customer Segmentation

|   K |   Inertia |   Silhouette |
|----:|----------:|-------------:|
|   2 |  1473.63  |     0.533694 |
|   3 |   465.906 |     0.700049 |
|   4 |   362.448 |     0.58247  |
|   5 |   305.302 |     0.576987 |
|   6 |   260.357 |     0.491843 |

Selected K: 3 (highest silhouette score).

|   segment |   customer_count |   average_orders |   average_value |   average_tenure |   refund_rate_pct |
|----------:|-----------------:|-----------------:|----------------:|-----------------:|------------------:|
|         0 |              366 |          2.22131 |         325.948 |          60.9863 |          11.4074  |
|         1 |              412 |         14.0049  |         278.585 |         704.573  |           9.90403 |
|         2 |              270 |          5.12222 |         740.004 |         510.993  |          12.7778  |
## Train-Test Split

|   refund_requested |   Train |   Test |
|-------------------:|--------:|-------:|
|                  0 |    2858 |    715 |
|                  1 |     342 |     85 |

Always-no-refund accuracy: 0.8938

Accuracy can be misleading because refunds are uncommon. A model can achieve high accuracy while missing all refund cases.

## Logistic Regression

|                  |   Predicted No Refund |   Predicted Refund |
|:-----------------|----------------------:|-------------------:|
| Actual No Refund |                   713 |                  2 |
| Actual Refund    |                    67 |                 18 |

|           |        0 |
|:----------|---------:|
| Accuracy  | 0.91375  |
| Precision | 0.9      |
| Recall    | 0.211765 |
| F1 Score  | 0.342857 |
| ROC AUC   | 0.790111 |
## Model Comparison

| Model               |   Precision |   Recall |       F1 |   Test ROC AUC |   CV Mean |    CV Std |   Train ROC AUC |   Overfitting Gap |
|:--------------------|------------:|---------:|---------:|---------------:|----------:|----------:|----------------:|------------------:|
| Logistic Regression |    0.9      | 0.211765 | 0.342857 |       0.790111 |  0.763641 | 0.0245021 |        0.786664 |         0.0230234 |
| Random Forest       |    0.941176 | 0.188235 | 0.313725 |       0.720584 |  0.742181 | 0.0280822 |        1        |         0.257819  |
| XGBoost             |    0.607143 | 0.2      | 0.300885 |       0.707067 |  0.707406 | 0.0135888 |        0.989127 |         0.281721  |

Best baseline by CV ROC AUC: Logistic Regression

- Logistic Regression: training minus CV ROC AUC gap = 0.0230.
- Random Forest: training minus CV ROC AUC gap = 0.2578.
- XGBoost: training minus CV ROC AUC gap = 0.2817.
## Hyperparameter Tuning

ROC AUC was selected because the target is imbalanced and it measures discrimination across thresholds.

- Grid Search combinations: 9
- Randomized Search combinations: 12
- Random Forest parameters: {'max_depth': 8, 'min_samples_leaf': 10}
- XGBoost parameters: {'subsample': 0.8, 'reg_lambda': 5, 'n_estimators': 100, 'max_depth': 2, 'learning_rate': 0.1}

| Model               |   CV ROC AUC |   Test ROC AUC |   Precision |   Recall |       F1 |
|:--------------------|-------------:|---------------:|------------:|---------:|---------:|
| Best Baseline       |     0.763641 |       0.790111 |    0.9      | 0.211765 | 0.342857 |
| Tuned Random Forest |     0.763002 |       0.76979  |    1        | 0.176471 | 0.3      |
| Tuned XGBoost       |     0.770425 |       0.789272 |    0.826087 | 0.223529 | 0.351852 |

Champion selected by CV ROC AUC: Tuned XGBoost

## Decision Threshold and Cost Analysis

|   Threshold |   TN |   FP |   FN |   TP |   Precision |   Recall |       F1 |   Total Cost INR |
|------------:|-----:|-----:|-----:|-----:|------------:|---------:|---------:|-----------------:|
|         0.2 |  645 |   70 |   45 |   40 |    0.363636 | 0.470588 | 0.410256 |             6450 |
|         0.3 |  692 |   23 |   56 |   29 |    0.557692 | 0.341176 | 0.423358 |             7065 |
|         0.4 |  704 |   11 |   61 |   24 |    0.685714 | 0.282353 | 0.4      |             7485 |
|         0.5 |  711 |    4 |   66 |   19 |    0.826087 | 0.223529 | 0.351852 |             7980 |

Selected threshold: 0.2
Minimum cost: INR 6450.0
The threshold was selected using the test set as specified in the project brief. This is a limitation of the evaluation.

## Regularization

| Regularization   |   Zero Coefficients |
|:-----------------|--------------------:|
| L1               |                   8 |
| L2               |                   0 |

L1 removed features: ['delivery_distance_km', 'promised_eta_min', 'value_per_item', 'cuisine_category_North Indian', 'payment_mode_Card', 'payment_mode_Wallet', 'segment_1', 'segment_2']
Both models used liblinear and C=1.0.

## Feature Importance

OOB Score: 0.9031

| Feature              |   Impurity Importance |   Permutation Importance |   Permutation Std |
|:---------------------|----------------------:|-------------------------:|------------------:|
| delay_ratio          |             0.107096  |               0.0215599  |        0.0158147  |
| delay_min            |             0.106803  |               0.0221218  |        0.018681   |
| actual_delivery_min  |             0.0901106 |               0.00654545 |        0.00815918 |
| value_per_item       |             0.0583032 |              -0.00170465 |        0.0083416  |
| order_value_inr      |             0.0560321 |              -0.00385849 |        0.0084439  |
| avg_order_value_inr  |             0.0539884 |              -0.0112661  |        0.00665172 |
| restaurant_rating    |             0.0526735 |               0.00659235 |        0.0127925  |
| delivery_distance_km |             0.0520988 |              -0.00412916 |        0.00832697 |
| customer_tenure_days |             0.0519763 |              -0.00474126 |        0.00414135 |
| promised_eta_min     |             0.0475536 |              -0.0128531  |        0.00892303 |

Non-positive permutation importance: ['value_per_item', 'order_value_inr', 'avg_order_value_inr', 'delivery_distance_km', 'customer_tenure_days', 'promised_eta_min']
These features show no positive measured signal in this permutation test.
## Business Interpretation

Delivery delay and delay ratio are important signals, which makes business sense because late deliveries can lead to refund requests. Some high-ranking impurity features have non-positive permutation importance and may provide limited independent signal.

## Fairness Analysis

| Group   |   Sample Size |   Actual Refunds |   Risk Prediction Rate |   Precision |   Recall |   False Positive Rate |
|:--------|--------------:|-----------------:|-----------------------:|------------:|---------:|----------------------:|
| Metro   |           634 |               67 |               0.118297 |    0.4      | 0.447761 |             0.0793651 |
| Tier-2  |           166 |               18 |               0.210843 |    0.285714 | 0.555556 |             0.168919  |

|                      |   Absolute Gap | Assessment                    |
|:---------------------|---------------:|:------------------------------|
| Risk Prediction Rate |      0.0925468 | Within illustrative tolerance |
| Precision            |      0.114286  | Needs investigation           |
| Recall               |      0.107794  | Needs investigation           |
| False Positive Rate  |      0.0895538 | Within illustrative tolerance |

A 10 percentage-point gap is used as an illustrative tolerance, not proof of fairness.
Small positive sample sizes make group estimates uncertain.
Mitigation: collect more representative data and evaluate reweighting on a new validation set.
## Customer Segment Business Interpretation

| Segment | Customers | Business Profile |
|---|---:|---|
| 0 | 366 | New and low-frequency customers |
| 1 | 412 | Loyal and frequent customers |
| 2 | 270 | Established, moderate-frequency customers |

K=3 was selected because it achieved the highest
silhouette score of 0.700049 among the tested values.

Segment 2 has the highest observed refund rate
of 12.78%, making it a useful group for further
service-quality investigation.
