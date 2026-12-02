"""
Data Loader & Schema Verification Module.
Handles raw dataset ingestion, schema validation, missing value cleanup, and integrity audits.
"""
import pandas as pd
import numpy as np
from pathlib import Path
import logging

try:
    from .config import RAW_DATA_PATH, TARGET_COLUMN, ID_COLUMN
except ImportError:
    from config import RAW_DATA_PATH, TARGET_COLUMN, ID_COLUMN

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

EXPECTED_BASE_COLUMNS = [
    "CustomerID",
    "Age",
    "Gender",
    "Tenure",
    "Usage Frequency",
    "Support Calls",
    "Payment Delay",
    "Subscription Type",
    "Contract Length",
    "Total Spend",
]


def load_and_validate_data(file_path: Path = RAW_DATA_PATH) -> tuple[pd.DataFrame, dict]:
    """
    Loads the customer dataset, validates the schema against expected columns,
    cleans missing values, checks for duplicates, and returns cleaned data and audit metadata.
    """
    logger.info(f"Loading dataset from: {file_path}")
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found at: {file_path}")

    df_raw = pd.read_csv(file_path)
    initial_rows, initial_cols = df_raw.shape
    logger.info(f"Raw dataset shape: {initial_rows} rows, {initial_cols} columns")

    # Schema inspection
    raw_columns = list(df_raw.columns)
    missing_expected = [col for col in EXPECTED_BASE_COLUMNS if col not in raw_columns]
    additional_cols = [col for col in raw_columns if col not in EXPECTED_BASE_COLUMNS]

    logger.info(f"Columns present: {raw_columns}")
    logger.info(f"Missing expected columns: {missing_expected}")
    logger.info(f"Additional columns detected: {additional_cols}")

    # Null value inspection
    null_counts = df_raw.isnull().sum().to_dict()
    total_nulls = df_raw.isnull().sum().sum()
    logger.info(f"Total null cells: {total_nulls}")

    # Cleaning: Drop rows where CustomerID or all features are null
    df_clean = df_raw.dropna(subset=[ID_COLUMN]).copy()
    cleaned_rows = len(df_clean)
    dropped_rows = initial_rows - cleaned_rows
    logger.info(f"Dropped {dropped_rows} null row(s). Cleaned dataset rows: {cleaned_rows}")

    # Ensure CustomerID is integer
    df_clean[ID_COLUMN] = df_clean[ID_COLUMN].astype(int)

    # Check for duplicates on CustomerID
    id_duplicates = df_clean[ID_COLUMN].duplicated().sum()
    # Check for duplicates on non-ID feature vector
    feature_cols = [c for c in df_clean.columns if c != ID_COLUMN]
    feature_duplicates = df_clean[feature_cols].duplicated().sum()

    logger.info(f"CustomerID duplicate count: {id_duplicates}")
    logger.info(f"Feature vector duplicate count: {feature_duplicates}")

    # Verify presence of Churn target
    has_target = TARGET_COLUMN in df_clean.columns
    if has_target:
        df_clean[TARGET_COLUMN] = df_clean[TARGET_COLUMN].astype(int)
        churn_distribution = df_clean[TARGET_COLUMN].value_counts(normalize=True).to_dict()
        logger.info(f"Target '{TARGET_COLUMN}' detected. Distribution: {churn_distribution}")
    else:
        logger.warning(f"Target column '{TARGET_COLUMN}' NOT found.")
        churn_distribution = {}

    metadata = {
        "initial_rows": initial_rows,
        "cleaned_rows": cleaned_rows,
        "dropped_rows": dropped_rows,
        "columns": raw_columns,
        "additional_columns": additional_cols,
        "id_duplicates": int(id_duplicates),
        "feature_duplicates": int(feature_duplicates),
        "has_target": has_target,
        "churn_distribution": churn_distribution,
    }

    return df_clean, metadata


if __name__ == "__main__":
    df, meta = load_and_validate_data()
    print("Cleaned Dataset Sample:")
    print(df.head(3))
    print("\nAudit Metadata:")
    print(meta)
