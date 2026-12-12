"""
Project 8 — comparison of machine-learning models.

Dataset: Breast Cancer Wisconsin (Diagnostic), distributed with scikit-learn
and originally published in the UCI Machine Learning Repository. The task is
to classify a tumor as malignant or benign from 30 numeric measurements.

Preprocessing fits the scaler on the training split only. Models compared:
linear regression, logistic regression, a neural network, a support-vector
machine, a decision tree, and a random forest.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

RANDOM_STATE = 42


def load_dataset() -> dict:
    data = load_breast_cancer()
    frame = pd.DataFrame(data.data, columns=data.feature_names)
    return {
        "features": frame,
        "target": pd.Series(data.target, name="diagnosis"),
        "target_names": list(data.target_names),
        "missing": int(frame.isna().sum().sum()),
    }


def _scores(y_true, y_pred, y_score) -> dict[str, float]:
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "f1": float(f1_score(y_true, y_pred, average="macro")),
        "mse": float(mean_squared_error(y_true, y_score)),
    }


def _threshold(scores: np.ndarray) -> np.ndarray:
    return (scores >= 0.5).astype(int)


def build_models() -> dict:
    scaled = lambda model: Pipeline([("scaler", StandardScaler()), ("model", model)])
    return {
        "Linear regression": scaled(LinearRegression()),
        "Logistic regression": scaled(LogisticRegression(max_iter=2000, random_state=RANDOM_STATE)),
        "Neural network": scaled(
            MLPClassifier(hidden_layer_sizes=(32, 16), max_iter=500, random_state=RANDOM_STATE)
        ),
        "SVM": scaled(
            CalibratedClassifierCV(SVC(kernel="rbf", random_state=RANDOM_STATE), ensemble=False)
        ),
        "Decision tree": DecisionTreeClassifier(random_state=RANDOM_STATE),
        "Random forest": RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE),
    }


def evaluate() -> dict:
    dataset = load_dataset()
    x_train, x_test, y_train, y_test = train_test_split(
        dataset["features"],
        dataset["target"],
        test_size=0.2,
        random_state=RANDOM_STATE,
        stratify=dataset["target"],
    )
    rows = []
    matrices = {}
    for name, model in build_models().items():
        model.fit(x_train, y_train)
        if name == "Linear regression":
            train_score = model.predict(x_train)
            test_score = model.predict(x_test)
        else:
            train_score = model.predict_proba(x_train)[:, 1]
            test_score = model.predict_proba(x_test)[:, 1]
        train_pred = _threshold(np.asarray(train_score))
        test_pred = _threshold(np.asarray(test_score))
        test_metrics = _scores(y_test, test_pred, test_score)
        train_accuracy = float(accuracy_score(y_train, train_pred))
        rows.append(
            {
                "model": name,
                "accuracy": test_metrics["accuracy"],
                "f1": test_metrics["f1"],
                "mse": test_metrics["mse"],
                "train_accuracy": train_accuracy,
            }
        )
        matrices[name] = confusion_matrix(y_test, test_pred).tolist()

    table = pd.DataFrame(rows).sort_values(["f1", "accuracy"], ascending=False).reset_index(drop=True)
    best = table.iloc[0]
    return {
        "dataset": dataset,
        "train_size": int(len(x_train)),
        "test_size": int(len(x_test)),
        "class_counts": {int(key): int(value) for key, value in dataset["target"].value_counts().items()},
        "table": table,
        "matrices": matrices,
        "best_model": str(best["model"]),
    }


def format_report(result: dict) -> str:
    names = result["dataset"]["target_names"]
    counts = result["class_counts"]
    lines = [
        "Breast Cancer Wisconsin (Diagnostic) — model comparison",
        f"Samples: {len(result['dataset']['target'])}    Features: {result['dataset']['features'].shape[1]}    Missing values: {result['dataset']['missing']}",
        f"Classes: {names[0]}={counts.get(0, 0)}, {names[1]}={counts.get(1, 0)}",
        f"Split: {result['train_size']} train / {result['test_size']} test, stratified, random_state={RANDOM_STATE}",
        "Preprocessing: StandardScaler is fitted on the training fold only, and only for linear regression, logistic regression, the neural network, and the SVM.",
        "The decision tree and random forest use the raw measurements because splits do not depend on scale.",
        "Metrics: accuracy, macro F1, and mean squared error of the predicted probability (or the raw regression score).",
        "",
        f"{'Model':<22}{'Accuracy':>10}{'Macro F1':>10}{'MSE':>10}{'Train acc.':>12}",
    ]
    for row in result["table"].itertuples(index=False):
        lines.append(
            f"{row.model:<22}{row.accuracy:>10.4f}{row.f1:>10.4f}{row.mse:>10.4f}{row.train_accuracy:>12.4f}"
        )
    best_name = result["best_model"]
    matrix = result["matrices"][best_name]
    lines.extend(
        [
            "",
            f"Best test macro F1: {best_name}",
            f"Confusion matrix for {best_name} (rows are true {names[0]}/{names[1]}, columns are predicted):",
            f"  {matrix[0]}",
            f"  {matrix[1]}",
            "",
            "Reading the table:",
            "- Logistic regression is the classification form of regression. Plain linear regression is included because the brief asks for a regression model and for MSE.",
            "- Macro F1 treats malignant and benign equally, so a model cannot look strong by predicting only the larger class.",
            "- A large gap between train accuracy and test accuracy would show overfitting. Compare the decision tree with the random forest on that gap.",
            "- These figures describe this train/test split. They are not a medical device and must not be used to diagnose a person.",
        ]
    )
    return "\n".join(lines)


def save_figures(result: dict, output_dir: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir.mkdir(parents=True, exist_ok=True)
    table = result["table"]
    order = table["model"].tolist()
    colors = ["#4c78a8", "#f58518", "#54a24b", "#e45756", "#72b7b2", "#b279a2"]

    fig, ax = plt.subplots(figsize=(10, 4.4))
    x = np.arange(len(order))
    width = 0.36
    ax.bar(x - width / 2, table["accuracy"], width, label="Accuracy", color="#4c78a8")
    ax.bar(x + width / 2, table["f1"], width, label="Macro F1", color="#54a24b")
    ax.set_xticks(x, order, rotation=15, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Score")
    ax.set_title("Test accuracy and macro F1")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_dir / "project8_accuracy_f1.png", dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.bar(order, table["mse"], color=colors[: len(order)])
    ax.set_ylabel("Mean squared error")
    ax.set_title("Test mean squared error of predicted scores")
    plt.xticks(rotation=15, ha="right")
    fig.tight_layout()
    fig.savefig(output_dir / "project8_mse.png", dpi=140)
    plt.close(fig)


def run_demo(output_dir: Path | None = None) -> str:
    result = evaluate()
    text = format_report(result)
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        result["table"].to_csv(output_dir / "project8_metrics.csv", index=False)
        save_figures(result, output_dir)
    return text + "\n"
