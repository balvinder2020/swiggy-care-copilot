
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    accuracy_score, precision_score,
    recall_score, f1_score, roc_auc_score,
    confusion_matrix
)

def make_model_features(df):

    X = df.select_dtypes(include=["number", "bool"]).copy()

    X = X.drop(
        columns=["refund_requested", "segment"],
        errors="ignore"
    )

    segment = pd.get_dummies(
        pd.Categorical(df["segment"], categories=[0, 1, 2]),
        prefix="segment",
        dtype=int
    )

    segment.index = X.index

    return pd.concat([X, segment], axis=1)

def load_split():

    df = pd.read_csv("data/processed/orders_model.csv")

    X = make_model_features(df)
    y = df["refund_requested"]

    return train_test_split(
        X, y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

if __name__ == "__main__":

    X_train, X_test, y_train, y_test = load_split()

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            max_iter=2000,
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    confusion = pd.DataFrame(
        confusion_matrix(y_test, predictions),
        index=["Actual No Refund", "Actual Refund"],
        columns=["Predicted No Refund", "Predicted Refund"]
    )

    metrics = {
        "Accuracy": accuracy_score(y_test, predictions),
        "Precision": precision_score(y_test, predictions, zero_division=0),
        "Recall": recall_score(y_test, predictions, zero_division=0),
        "F1 Score": f1_score(y_test, predictions, zero_division=0),
        "ROC AUC": roc_auc_score(y_test, probabilities)
    }

    baseline = (y_test == 0).mean()

    counts = pd.DataFrame({
        "Train": y_train.value_counts(),
        "Test": y_test.value_counts()
    })

    print("Training Records:", len(X_train))
    print("Testing Records:", len(X_test))
    print(counts)
    print("Always No Refund Accuracy:", baseline)
    print(confusion)
    print(pd.Series(metrics))

    path = Path("docs/modelling_report.md")
    report = path.read_text(encoding="utf-8")
    report = report.split("\n## Train-Test Split")[0]

    report += (
        "\n## Train-Test Split\n\n"
        + counts.to_markdown()
        + f"\n\nAlways-no-refund accuracy: {baseline:.4f}\n"
        + "\nAccuracy can be misleading because refunds are uncommon. "
        + "A model can achieve high accuracy while missing all refund cases.\n"
        + "\n## Logistic Regression\n\n"
        + confusion.to_markdown()
        + "\n\n"
        + pd.Series(metrics).to_markdown()
    )

    path.write_text(report, encoding="utf-8")

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from xgboost import XGBClassifier

def baseline_models():

    return {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                max_iter=2000, random_state=42
            ))
        ]),

        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            oob_score=True,
            random_state=42,
            n_jobs=2
        ),

        "XGBoost": XGBClassifier(
            n_estimators=120,
            max_depth=3,
            eval_metric="logloss",
            random_state=42,
            n_jobs=2
        )
    }

def compare_models():

    X_train, X_test, y_train, y_test = load_split()

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    results = []
    fitted_models = {}

    for name, model in baseline_models().items():

        scores = cross_val_score(
            model, X_train, y_train,
            cv=cv, scoring="roc_auc"
        )

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]

        train_auc = roc_auc_score(
            y_train,
            model.predict_proba(X_train)[:, 1]
        )

        results.append({
            "Model": name,
            "Precision": precision_score(
                y_test, predictions, zero_division=0
            ),
            "Recall": recall_score(
                y_test, predictions, zero_division=0
            ),
            "F1": f1_score(
                y_test, predictions, zero_division=0
            ),
            "Test ROC AUC": roc_auc_score(
                y_test, probabilities
            ),
            "CV Mean": scores.mean(),
            "CV Std": scores.std(),
            "Train ROC AUC": train_auc,
            "Overfitting Gap": train_auc - scores.mean()
        })

        fitted_models[name] = model

    results = pd.DataFrame(results)

    best_name = results.loc[
        results["CV Mean"].idxmax(), "Model"
    ]

    joblib.dump(
        fitted_models[best_name],
        "models/model_v1.pkl"
    )

    print(results.to_string(index=False))
    print("\nBest Baseline Model:", best_name)

    path = Path("docs/modelling_report.md")
    report = path.read_text(encoding="utf-8")
    report = report.split("\n## Model Comparison")[0]

    report += (
        "\n## Model Comparison\n\n"
        + results.to_markdown(index=False)
        + f"\n\nBest baseline by CV ROC AUC: {best_name}\n"
    )

    for _, row in results.iterrows():
        gap = row["Overfitting Gap"]
        report += (
            f"\n- {row['Model']}: training minus CV "
            f"ROC AUC gap = {gap:.4f}."
        )

    path.write_text(report, encoding="utf-8")

    return results

if __name__ == "__main__":
    compare_models()

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from xgboost import XGBClassifier

def baseline_models():

    return {
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                max_iter=2000, random_state=42
            ))
        ]),

        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            oob_score=True,
            random_state=42,
            n_jobs=2
        ),

        "XGBoost": XGBClassifier(
            n_estimators=120,
            max_depth=3,
            eval_metric="logloss",
            random_state=42,
            n_jobs=2
        )
    }

def compare_models():

    X_train, X_test, y_train, y_test = load_split()

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    results = []
    fitted_models = {}

    for name, model in baseline_models().items():

        scores = cross_val_score(
            model, X_train, y_train,
            cv=cv, scoring="roc_auc"
        )

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)[:, 1]

        train_auc = roc_auc_score(
            y_train,
            model.predict_proba(X_train)[:, 1]
        )

        results.append({
            "Model": name,
            "Precision": precision_score(
                y_test, predictions, zero_division=0
            ),
            "Recall": recall_score(
                y_test, predictions, zero_division=0
            ),
            "F1": f1_score(
                y_test, predictions, zero_division=0
            ),
            "Test ROC AUC": roc_auc_score(
                y_test, probabilities
            ),
            "CV Mean": scores.mean(),
            "CV Std": scores.std(),
            "Train ROC AUC": train_auc,
            "Overfitting Gap": train_auc - scores.mean()
        })

        fitted_models[name] = model

    results = pd.DataFrame(results)

    best_name = results.loc[
        results["CV Mean"].idxmax(), "Model"
    ]

    joblib.dump(
        fitted_models[best_name],
        "models/model_v1.pkl"
    )

    print(results.to_string(index=False))
    print("\nBest Baseline Model:", best_name)

    path = Path("docs/modelling_report.md")
    report = path.read_text(encoding="utf-8")
    report = report.split("\n## Model Comparison")[0]

    report += (
        "\n## Model Comparison\n\n"
        + results.to_markdown(index=False)
        + f"\n\nBest baseline by CV ROC AUC: {best_name}\n"
    )

    for _, row in results.iterrows():
        gap = row["Overfitting Gap"]
        report += (
            f"\n- {row['Model']}: training minus CV "
            f"ROC AUC gap = {gap:.4f}."
        )

    path.write_text(report, encoding="utf-8")

    return results

if __name__ == "__main__":
    compare_models()
