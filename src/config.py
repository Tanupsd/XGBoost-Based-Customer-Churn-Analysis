"""
Configuration module for the Customer Churn & Segmentation Analytics Platform.
"""
from pathlib import Path

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "customer_churn_dataset-training-master.csv"
DB_PATH = DATA_DIR / "customer_churn.db"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLEAU_EXPORT_PATH = OUTPUTS_DIR / "tableau_customer_data.csv"
CLUSTER_PROFILE_PATH = OUTPUTS_DIR / "cluster_profile.csv"
MODEL_METRICS_PATH = OUTPUTS_DIR / "model_evaluation_summary.json"
CLUSTER_METRICS_PATH = OUTPUTS_DIR / "cluster_evaluation_metrics.json"
SQL_DIR = PROJECT_ROOT / "sql"
REPORTS_DIR = PROJECT_ROOT / "reports"
DASHBOARDS_DIR = PROJECT_ROOT / "dashboards"

# Random Seed for Reproducibility
RANDOM_SEED = 42

# Clustering Features (Behavioral & Financial numerical feature space)
CLUSTERING_FEATURES = [
    "Tenure",
    "Usage Frequency",
    "Support Calls",
    "Payment Delay",
    "Total Spend",
]

# K range for evaluation
K_RANGE = list(range(2, 9))
OPTIMAL_K = 4

# Supervised ML Target & Features
TARGET_COLUMN = "Churn"
ID_COLUMN = "CustomerID"
CATEGORICAL_FEATURES = ["Gender", "Subscription Type", "Contract Length"]
NUMERICAL_FEATURES = [
    "Age",
    "Tenure",
    "Usage Frequency",
    "Support Calls",
    "Payment Delay",
    "Total Spend",
    "Last Interaction",
]

# Risk Category Thresholds
LOW_RISK_THRESHOLD = 0.35
HIGH_RISK_THRESHOLD = 0.70

# Saved model artifact for the prediction app
MODEL_ARTIFACT_PATH = PROJECT_ROOT / "models" / "xgboost_pipeline.joblib"