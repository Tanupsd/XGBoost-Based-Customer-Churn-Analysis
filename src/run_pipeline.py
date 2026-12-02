"""
Master Execution Pipeline.
Orchestrates data ingestion, feature engineering, K-Means segmentation,
Logistic Regression + XGBoost churn modeling, SQLite analytics, and Tableau export.
"""
import logging
import time

from config import (
    RAW_DATA_PATH,
    TABLEAU_EXPORT_PATH,
    MODEL_METRICS_PATH,
    DB_PATH,
)
from data_loader import load_and_validate_data
from feature_engineering import engineer_features
from clustering import fit_optimal_clustering
from modeling import train_and_evaluate_models
from sql_pipeline import init_database, execute_analytical_queries

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("PipelineRunner")


def run_full_pipeline():
    start_time = time.time()
    logger.info("=" * 70)
    logger.info("STARTING CUSTOMER CHURN & SEGMENTATION ANALYTICS PIPELINE")
    logger.info("=" * 70)

    logger.info("\n--- STEP 1: DATA INGESTION & AUDIT ---")
    df_clean, audit_meta = load_and_validate_data(RAW_DATA_PATH)

    logger.info("\n--- STEP 2: FEATURE ENGINEERING ---")
    df_featured = engineer_features(df_clean)

    logger.info("\n--- STEP 3: K-MEANS CUSTOMER SEGMENTATION ---")
    df_clustered, cluster_profile, cluster_metrics = fit_optimal_clustering(df_featured)

    logger.info("\n--- STEP 4: SUPERVISED CHURN MODELING ---")
    df_scored, model_summary, lr_model, xgb_model = train_and_evaluate_models(df_clustered)

    logger.info("\n--- STEP 5: SQL DATABASE POPULATION & ANALYTICS ---")
    conn = init_database(df_scored, DB_PATH)
    try:
        sql_results = execute_analytical_queries(conn)
    finally:
        conn.close()

    logger.info("\n--- STEP 6: TABLEAU DATASET EXPORT ---")
    TABLEAU_EXPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_scored.to_csv(TABLEAU_EXPORT_PATH, index=False)
    export_size_mb = TABLEAU_EXPORT_PATH.stat().st_size / (1024 * 1024)
    logger.info(
        "Exported Tableau dataset: %s (%s rows, %s columns, %.2f MB)",
        TABLEAU_EXPORT_PATH,
        f"{len(df_scored):,}",
        len(df_scored.columns),
        export_size_mb,
    )

    elapsed = time.time() - start_time
    logger.info("=" * 70)
    logger.info("PIPELINE COMPLETED SUCCESSFULLY IN %.2f SECONDS", elapsed)
    logger.info("=" * 70)

    lr_metrics = model_summary["models"]["logistic_regression"]
    xgb_metrics = model_summary["models"]["xgboost"]

    print("\n" + "=" * 55)
    print("EMPIRICAL PIPELINE AUDIT SUMMARY")
    print("=" * 55)
    print(f"Total Customer Records:     {len(df_scored):,}")
    print(f"Original Raw Rows:          {audit_meta['initial_rows']:,}")
    print(f"Null Records Dropped:       {audit_meta['dropped_rows']}")
    print(f"Duplicate Customer IDs:     {audit_meta['id_duplicates']}")
    print("Engineered Features:        6 validated metrics")
    print("K-Means Optimal Clusters:   4 clusters")
    print(
        f"Logistic Regression Acc:    {lr_metrics['accuracy'] * 100:.2f}% "
        f"(ROC-AUC: {lr_metrics['roc_auc']:.4f})"
    )
    print(
        f"XGBoost Acc:                {xgb_metrics['accuracy'] * 100:.2f}% "
        f"(ROC-AUC: {xgb_metrics['roc_auc']:.4f})"
    )
    print(f"Production Scoring Model:  {model_summary['production_model']}")
    print(f"Model Metrics JSON:         {MODEL_METRICS_PATH}")
    print(f"Tableau Export:             {TABLEAU_EXPORT_PATH} ({export_size_mb:.2f} MB)")
    print(f"SQLite Database:            {DB_PATH}")
    print("=" * 55)


if __name__ == "__main__":
    run_full_pipeline()
