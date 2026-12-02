"""
Supervised Machine Learning Module.
Trains Logistic Regression and XGBoost classifiers for churn prediction,
evaluates test-set performance, extracts feature importance, and assigns risk tiers.
"""
import json
import logging
import joblib

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

try:
    from xgboost import XGBClassifier
except ImportError as exc:
    raise ImportError(
        "XGBoost is required. Install it with: python -m pip install xgboost"
    ) from exc

try:
    from .config import (
        TARGET_COLUMN,
        CATEGORICAL_FEATURES,
        NUMERICAL_FEATURES,
        RANDOM_SEED,
        MODEL_METRICS_PATH,
        LOW_RISK_THRESHOLD,
        HIGH_RISK_THRESHOLD,
        MODEL_ARTIFACT_PATH,
    )
except ImportError:
    from config import (
        TARGET_COLUMN,
        CATEGORICAL_FEATURES,
        NUMERICAL_FEATURES,
        RANDOM_SEED,
        MODEL_METRICS_PATH,
        LOW_RISK_THRESHOLD,
        HIGH_RISK_THRESHOLD,
        MODEL_ARTIFACT_PATH,
    )

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def _calculate_metrics(model_name, y_true, predictions, probabilities):
    """Return a consistent set of binary-classification metrics."""
    return {
        "model_name": model_name,
        "accuracy": round(float(accuracy_score(y_true, predictions)), 4),
        "precision": round(float(precision_score(y_true, predictions, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, predictions, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, predictions, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, probabilities)), 4),
        "confusion_matrix": confusion_matrix(y_true, predictions, labels=[0, 1]).tolist(),
    }


def train_and_evaluate_models(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict, Pipeline, Pipeline]:
    """
    Train Logistic Regression (baseline) and XGBoost (boosted-tree model).

    The XGBoost pipeline is used to score the complete customer dataset and
    produce predicted_churn, churn_probability, and risk_category columns.
    """
    logger.info("Initializing supervised churn modeling pipeline...")
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Target column '{TARGET_COLUMN}' not found in DataFrame.")

    feature_cols = CATEGORICAL_FEATURES + NUMERICAL_FEATURES
    missing_features = [column for column in feature_cols if column not in df.columns]
    if missing_features:
        raise ValueError(f"Missing required feature columns: {missing_features}")

    X = df[feature_cols].copy()
    y = df[TARGET_COLUMN].astype(int).copy()

    # Same stratified split is used for both models, making the comparison fair.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_SEED,
        stratify=y,
    )
    logger.info("Train size: %s, Test size: %s", f"{len(X_train):,}", f"{len(X_test):,}")

    # Logistic Regression benefits from numerical feature scaling.
    preprocessor_scaled = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERICAL_FEATURES),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )

    logger.info("Training Logistic Regression baseline...")
    lr_pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor_scaled),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    random_state=RANDOM_SEED,
                    C=1.0,
                ),
            ),
        ]
    )
    lr_pipeline.fit(X_train, y_train)
    lr_preds = lr_pipeline.predict(X_test)
    lr_probs = lr_pipeline.predict_proba(X_test)[:, 1]
    lr_metrics = _calculate_metrics("Logistic Regression", y_test, lr_preds, lr_probs)
    logger.info(
        "Logistic Regression: accuracy=%.4f, ROC-AUC=%.4f",
        lr_metrics["accuracy"],
        lr_metrics["roc_auc"],
    )

    # XGBoost is tree-based, so numerical scaling is not required.
    preprocessor_xgb = ColumnTransformer(
        transformers=[
            ("num", "passthrough", NUMERICAL_FEATURES),
            ("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ]
    )

    logger.info("Training XGBoost classifier...")
    xgb_pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor_xgb),
            (
                "classifier",
                XGBClassifier(
                    objective="binary:logistic",
                    eval_metric="logloss",
                    n_estimators=300,
                    max_depth=5,
                    learning_rate=0.05,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    reg_lambda=1.0,
                    random_state=RANDOM_SEED,
                    tree_method="hist",
                    n_jobs=-1,
                    verbosity=0,
                ),
            ),
        ]
    )
    xgb_pipeline.fit(X_train, y_train)
    MODEL_ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(xgb_pipeline, MODEL_ARTIFACT_PATH)

    logger.info("Saved XGBoost pipeline to: %s", MODEL_ARTIFACT_PATH)
    
    xgb_preds = xgb_pipeline.predict(X_test)
    xgb_probs = xgb_pipeline.predict_proba(X_test)[:, 1]
    xgb_metrics = _calculate_metrics("XGBoost Classifier", y_test, xgb_preds, xgb_probs)
    logger.info(
        "XGBoost: accuracy=%.4f, ROC-AUC=%.4f",
        xgb_metrics["accuracy"],
        xgb_metrics["roc_auc"],
    )

    # Feature importance from the fitted XGBoost estimator.
    xgb_model = xgb_pipeline.named_steps["classifier"]
    encoder = xgb_pipeline.named_steps["preprocessor"].named_transformers_["cat"]
    encoded_cat_names = encoder.get_feature_names_out(CATEGORICAL_FEATURES)
    all_feature_names = list(NUMERICAL_FEATURES) + list(encoded_cat_names)
    importances = dict(
        sorted(
            zip(
                all_feature_names,
                [round(float(value), 6) for value in xgb_model.feature_importances_],
            ),
            key=lambda item: item[1],
            reverse=True,
        )
    )

    # Use XGBoost as the current scoring model for every customer.
    logger.info("Scoring the complete customer dataset with XGBoost...")
    full_probs = xgb_pipeline.predict_proba(X)[:, 1]
    full_preds = (full_probs >= 0.5).astype(int)

    df_out = df.copy()
    df_out["predicted_churn"] = full_preds
    df_out["churn_probability"] = full_probs.round(4)

    def categorize_risk(probability):
        if probability < LOW_RISK_THRESHOLD:
            return "Low Risk"
        if probability < HIGH_RISK_THRESHOLD:
            return "Medium Risk"
        return "High Risk"

    df_out["risk_category"] = df_out["churn_probability"].apply(categorize_risk)

    summary = {
        "test_size": int(len(y_test)),
        "train_size": int(len(y_train)),
        "models": {
            "logistic_regression": lr_metrics,
            "xgboost": xgb_metrics,
        },
        "production_model": "xgboost",
        "feature_importances": importances,
        "risk_category_distribution": {
            str(key): int(value)
            for key, value in df_out["risk_category"].value_counts().items()
        },
    }

    MODEL_METRICS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MODEL_METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)
    logger.info("Model evaluation summary saved to: %s", MODEL_METRICS_PATH)

    return df_out, summary, lr_pipeline, xgb_pipeline


if __name__ == "__main__":
    try:
        from .data_loader import load_and_validate_data
        from .feature_engineering import engineer_features
    except ImportError:
        from data_loader import load_and_validate_data
        from feature_engineering import engineer_features

    df_clean, _ = load_and_validate_data()
    df_featured = engineer_features(df_clean)
    _, model_summary, _, _ = train_and_evaluate_models(df_featured)
    print("\nModel Evaluation Summary:")
    print(json.dumps(model_summary["models"], indent=2))
