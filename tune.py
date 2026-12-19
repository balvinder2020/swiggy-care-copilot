
import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import (
    GridSearchCV,
    RandomizedSearchCV,
    StratifiedKFold,
    cross_val_score
)

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    precision_score, recall_score,
    f1_score, roc_auc_score
)

from xgboost import XGBClassifier
from src.train import load_split

X_train, X_test, y_train, y_test = load_split()

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Random Forest Grid Search

rf_grid = GridSearchCV(
    RandomForestClassifier(
        n_estimators=150,
        oob_score=True,
        random_state=42,
        n_jobs=1
    ),
    param_grid={
        "max_depth": [4, 8, 12],
        "min_samples_leaf": [2, 5, 10]
    },
    cv=cv,
    scoring="roc_auc",
    n_jobs=2
)

rf_grid.fit(X_train, y_train)

# XGBoost Randomized Search

xgb_search = RandomizedSearchCV(
    XGBClassifier(
        eval_metric="logloss",
        random_state=42,
        n_jobs=1
    ),
    param_distributions={
        "n_estimators": [50, 100, 150],
        "max_depth": [2, 3, 4],
        "learning_rate": [0.01, 0.05, 0.1],
        "subsample": [0.7, 0.8, 1.0],
        "reg_lambda": [1, 5, 10]
    },
    n_iter=12,
    cv=cv,
    scoring="roc_auc",
    random_state=42,
    n_jobs=2
)

xgb_search.fit(X_train, y_train)

# Compare baseline and tuned models

baseline = joblib.load("models/model_v1.pkl")

baseline_cv = cross_val_score(
    baseline, X_train, y_train,
    cv=cv, scoring="roc_auc"
).mean()

candidates = {
    "Best Baseline": (baseline, baseline_cv),
    "Tuned Random Forest": (
        rf_grid.best_estimator_,
        rf_grid.best_score_
    ),
    "Tuned XGBoost": (
        xgb_search.best_estimator_,
        xgb_search.best_score_
    )
}

results = []

for name, (model, cv_score) in candidates.items():

    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]

    results.append({
        "Model": name,
        "CV ROC AUC": cv_score,
        "Test ROC AUC": roc_auc_score(y_test, prob),
        "Precision": precision_score(
            y_test, pred, zero_division=0
        ),
        "Recall": recall_score(
            y_test, pred, zero_division=0
        ),
        "F1": f1_score(
            y_test, pred, zero_division=0
        )
    })

results = pd.DataFrame(results)

champion_name = max(
    candidates, key=lambda k: candidates[k][1]
)

champion = candidates[champion_name][0]

joblib.dump(champion, "models/model_v2.pkl")

print("Random Forest Best Parameters:")
print(rf_grid.best_params_)

print("\nXGBoost Best Parameters:")
print(xgb_search.best_params_)

print("\nModel Results:")
print(results.to_string(index=False))

print("\nChampion Model:", champion_name)

path = Path("docs/modelling_report.md")
report = path.read_text(encoding="utf-8")
report = report.split("\n## Hyperparameter Tuning")[0]

report += (
    "\n## Hyperparameter Tuning\n\n"
    "ROC AUC was selected because the target is imbalanced "
    "and it measures discrimination across thresholds.\n\n"
    f"- Grid Search combinations: {len(rf_grid.cv_results_['params'])}\n"
    f"- Randomized Search combinations: {len(xgb_search.cv_results_['params'])}\n"
    f"- Random Forest parameters: {rf_grid.best_params_}\n"
    f"- XGBoost parameters: {xgb_search.best_params_}\n\n"
    + results.to_markdown(index=False)
    + f"\n\nChampion selected by CV ROC AUC: {champion_name}\n"
)

path.write_text(report, encoding="utf-8")
