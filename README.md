# Swiggy Care Copilot

## Overview

Swiggy Care Copilot is an educational AI-powered customer
support system built using synthetic food delivery data.

The project combines:

- Part A: Data cleaning and feature engineering
- Part B: Customer segmentation and refund risk prediction
- Part C: NLP and deep learning ticket classification
- Part D: Retrieval-Augmented Generation (RAG)
- Part E: AI agent with tools and conversational memory
- Part F: FastAPI serving and performance evaluation

This is an independent educational prototype, not an
official Swiggy application.

## Setup

Install all required dependencies:

    pip install -r requirements.txt

All commands must be executed from the repository root.
The API runs locally and requires no paid LLM service.
The embedding model requires internet access on its
first download.

## How to reproduce

### Part A - Data Preparation

    python src/generate_data.py
    python -m src.prepare

### Part B - Machine Learning

    python -m src.segments
    python -m src.train
    python -m src.tune
    python -m src.threshold
    python -m src.interpret
    python -m src.fairness

### Part C - NLP and Deep Learning

    python -m src.text_eda
    python -m src.text_train
    python -m src.text_mlp
    python -m src.text_compare

### Part D - RAG

    python -m src.rag
    python -m src.rag_eval
    python -m src.rag_calibrate
    python -m src.llm_eval

### Part E - AI Agent

    python -m src.agent_eval

### Part F - API Serving

Start the local server in one terminal:

    python -m uvicorn app:app --host 127.0.0.1 --port 8000

Run API evaluation in another terminal:

    python -m src.api_eval

## Repository layout

    swiggy-care-copilot/
    |-- README.md
    |-- requirements.txt
    |-- app.py
    |-- src/
    |-- data/
    |   |-- raw/
    |   |-- processed/
    |-- models/
    |-- prompts/
    |-- docs/

## Versions used

- Python: 3.13.18
- NumPy: 2.4.6
- pandas: 2.2.3
- Other dependencies: see requirements.txt

## Dataset summary

| Dataset | Records |
|---|---:|
| Raw orders | 4080 |
| Duplicate orders removed | 80 |
| Clean orders | 4000 |
| Unique customers | 1048 |
| Refund requests | 427 |
| Support tickets | 900 |
| Ticket categories | 6 |
| Policy documents | 12 |

All datasets and policies are synthetic.

## Results summary

### Part B - Machine Learning

| Metric | Result |
|---|---:|
| Best baseline | Logistic Regression |
| Champion model | Tuned XGBoost |
| Champion CV ROC AUC | 0.770425 |
| Champion Test ROC AUC | 0.789272 |
| Precision at threshold 0.5 | 0.826087 |
| Recall at threshold 0.5 | 0.223529 |
| F1 at threshold 0.5 | 0.351852 |
| Selected decision threshold | 0.20 |
| Precision at selected threshold | 0.363636 |
| Recall at selected threshold | 0.470588 |
| F1 at selected threshold | 0.410256 |
| Minimum estimated cost | INR 6450 |
| Customer segments | 3 |
| Silhouette score | 0.700049 |

### Part C - Ticket Classification

| Model | Accuracy | Macro F1 |
|---|---:|---:|
| TF-IDF classifier | 95.56% | 0.955441 |
| Embeddings + PyTorch MLP | 97.78% | 0.977767 |

The MLP was selected for ticket classification.

### Part D - RAG Evaluation

| Retrieval method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section Semantic | 83.33% | 91.67% |
| Fixed-size Semantic | 83.33% | 91.67% |
| Keyword | 41.67% | 66.67% |

- Similarity threshold: 0.207178
- Correct policy answers: 10/12
- Correct out-of-scope refusals: 3/3
- Incorrect refusals: 0/12

### Part E - Agent Evaluation

| Test | Result |
|---|---|
| Agent scenarios | 8/8 passed |
| Memory checks | 4/4 passed |
| Empty input validation | Passed |
| Context window limit | Passed |

### Part F - API Evaluation

| Test | Result |
|---|---|
| API tests | 9/9 passed |
| Average single prediction | 40.96 ms |
| Batch prediction: 4000 orders | 218.01 ms |
| Batch per-order prediction | 0.0545 ms |
| Maximum probability difference | 0.0 |
| Single/batch consistency | Passed |

Timings depend on the execution environment.

## Model card

### Intended use

Assist customer support teams with refund risk
assessment, ticket categorization, policy retrieval
and support recommendations.

The refund risk model uses post-delivery information.
It is not intended to predict risk before delivery.

### Training data

The project uses synthetic orders, customers, tickets
and policies. It contains no real customer records.

### Model performance

The refund risk champion is tuned XGBoost with a
test ROC AUC of 0.789272 and a decision threshold
of 0.20.

The selected ticket classification model achieves
a macro F1 of 0.977767 on synthetic test tickets.

### Fairness findings

| Metric | Metro | Tier-2 | Absolute gap |
|---|---:|---:|---:|
| Risk prediction rate | 11.83% | 21.08% | 9.25 pp |
| Precision | 40.00% | 28.57% | 11.43 pp |
| Recall | 44.78% | 55.56% | 10.78 pp |
| False positive rate | 7.94% | 16.89% | 8.96 pp |

Metro test sample: 634 orders, 67 actual refunds.

Tier-2 test sample: 166 orders, 18 actual refunds.

Using an illustrative tolerance of 10 percentage
points, precision and recall gaps need investigation.
Risk prediction rate and false positive rate gaps
are within that illustrative tolerance.

These results do not establish fairness in production.
Collect more representative data, increase Tier-2
representation and evaluate mitigation on independent
validation data.

### Known limitations

- Synthetic data may not represent real customers.
- Refund requests are an imbalanced target.
- Refund prediction recall remains limited.
- Customer overlap between data splits may affect results.
- Synthetic ticket patterns may inflate NLP performance.
- Classification confidence is not calibrated.
- RAG can retrieve incorrect policies.
- Threshold selection requires independent validation.
- Production performance has not been established.

### Human oversight

A support agent must review high-risk predictions,
uncertain policy answers, refund rejections and
financial decisions.

No customer refund should be automatically denied
or approved solely on the basis of a model prediction.

## Monitoring and retraining

| Signal | Proposed trigger |
|---|---|
| Refund rate | Change of 2 percentage points for 7 days |
| Median delivery delay | Change of 10 minutes for 7 days |
| Ticket category mix | Change of 10 percentage points for 14 days |
| Ticket classification macro F1 | Falls below 0.85 |
| Group fairness gaps | Exceed 10 percentage points |
| Policy changes | Rebuild and validate the retrieval index |

When a model trigger is reached, start a retraining
and evaluation cycle using updated representative
data. Promote a replacement model only after
performance, fairness and human review checks.

This is a proposed monitoring plan, not an active
production monitoring system.

## Versioning

Git tracks source code, configuration, requirements,
prompts, documentation and evaluation scripts.

For this educational submission, synthetic datasets
and trained model files are also committed to Git.

In production, DVC or an equivalent system should
track datasets, model binaries and data lineage.

Code alone cannot reproduce a model without the
matching training dataset, preprocessing, dependency
versions, hyperparameters and random seeds.

Model versions are documented in
models/model_registry.md.

## Responsible AI checklist

| Item | Status | Evidence or reason |
|---|---|---|
| Data representativeness | Not met | Synthetic data only |
| Missing data and outliers handled | Met | docs/data_audit.md |
| Bias evaluated on all groups | Not met | Only city-tier groups evaluated |
| Stability under cross-validation | Met | docs/modelling_report.md |
| Explainability | Met | Feature importance analysis in modelling report |
| Privacy | Met | Synthetic records; no real customer data |
| Human oversight for high-risk decisions | Not met | Review rule documented but not enforced by the demo |
| Continuous monitoring | Not met | Monitoring plan proposed but not deployed |

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Health check |
| POST | /predict-risk | Refund risk prediction |
| POST | /triage | Ticket classification |
| POST | /ask | AI customer support agent |

## Conclusion

Swiggy Care Copilot demonstrates an end-to-end
machine learning, NLP, RAG and agent-based customer
support workflow with local API serving.

The prototype is intended for educational evaluation
and requires further validation before production use.

## Project Scope

The project is intended for educational demonstration
using synthetic data and local execution only.
