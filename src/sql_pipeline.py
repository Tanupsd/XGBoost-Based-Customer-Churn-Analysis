"""
SQL Database & Analytical Query Execution Engine.
Loads customer dataset into SQLite and executes the business analytics query suite.
"""
import sqlite3
import json
import logging
import pandas as pd
from pathlib import Path

try:
    from .config import DB_PATH, OUTPUTS_DIR
except ImportError:
    from config import DB_PATH, OUTPUTS_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def init_database(df: pd.DataFrame, db_path: Path = DB_PATH) -> sqlite3.Connection:
    """
    Initializes SQLite database and populates table 'customers' with indexed primary key.
    """
    logger.info(f"Populating SQLite database at: {db_path}")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))

    # Write customers table
    df.to_sql("customers", conn, if_exists="replace", index=False)

    # Create index on CustomerID and key filtering columns for speed
    with conn:
        conn.execute("CREATE INDEX IF NOT EXISTS idx_customer_id ON customers (CustomerID);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_customer_cluster ON customers (customer_cluster);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_risk_category ON customers (risk_category);")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_subscription_type ON customers (\"Subscription Type\");")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_contract_length ON customers (\"Contract Length\");")

    logger.info(f"Database successfully populated with {len(df):,} records and indexed.")
    return conn


def execute_analytical_queries(conn: sqlite3.Connection) -> dict:
    """
    Executes core business queries and stores results into a structured dictionary.
    """
    logger.info("Executing analytical SQL query suite...")
    queries = {
        "executive_summary": """
            SELECT 
                COUNT(*) AS total_customers,
                ROUND(SUM("Total Spend"), 2) AS total_customer_spend,
                ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
                ROUND(AVG("Tenure"), 2) AS avg_tenure_months,
                ROUND(AVG("Usage Frequency"), 2) AS avg_usage_frequency,
                ROUND(AVG("Support Calls"), 2) AS avg_support_calls,
                ROUND(AVG("Payment Delay"), 2) AS avg_payment_delay_days,
                ROUND(AVG("Age"), 2) AS avg_age,
                ROUND(AVG("Churn") * 100.0, 2) AS overall_churn_rate_pct
            FROM customers;
        """,
        "subscription_performance": """
            SELECT
                "Subscription Type",
                COUNT(*) AS customers,
                ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customers), 2) AS customer_pct,
                ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
                ROUND(AVG("Usage Frequency"), 2) AS avg_usage_frequency,
                ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
            FROM customers
            GROUP BY "Subscription Type"
            ORDER BY avg_total_spend DESC;
        """,
        "contract_vulnerability": """
            SELECT
                "Contract Length",
                COUNT(*) AS customers,
                ROUND(AVG("Support Calls"), 2) AS avg_support_calls,
                ROUND(AVG("Payment Delay"), 2) AS avg_payment_delay,
                ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
                ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
            FROM customers
            GROUP BY "Contract Length"
            ORDER BY churn_rate_pct DESC;
        """,
        "support_friction_threshold": """
            SELECT
                "Support Calls",
                COUNT(*) AS customer_count,
                ROUND(AVG("Payment Delay"), 2) AS avg_payment_delay,
                ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
                ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
            FROM customers
            GROUP BY "Support Calls"
            ORDER BY "Support Calls" ASC;
        """,
        "cluster_profiles": """
            SELECT
                "customer_cluster",
                "cluster_name",
                COUNT(*) AS customer_count,
                ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customers), 2) AS pct_of_base,
                ROUND(AVG("Tenure"), 2) AS avg_tenure,
                ROUND(AVG("Usage Frequency"), 2) AS avg_usage_frequency,
                ROUND(AVG("Support Calls"), 2) AS avg_support_calls,
                ROUND(AVG("Payment Delay"), 2) AS avg_payment_delay,
                ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
                ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
            FROM customers
            GROUP BY "customer_cluster", "cluster_name"
            ORDER BY "customer_cluster" ASC;
        """,
        "risk_category_summary": """
            SELECT
                "risk_category",
                COUNT(*) AS customer_count,
                ROUND(SUM("Total Spend"), 2) AS revenue_exposed,
                ROUND(AVG("Total Spend"), 2) AS avg_spend,
                ROUND(AVG("churn_probability") * 100.0, 2) AS avg_churn_prob_pct,
                ROUND(AVG("Churn") * 100.0, 2) AS actual_churn_rate_pct
            FROM customers
            GROUP BY "risk_category"
            ORDER BY actual_churn_rate_pct DESC;
        """,
        "top_at_risk_vip_customers": """
            SELECT
                "CustomerID",
                "Age",
                "Gender",
                "Subscription Type",
                "Contract Length",
                "Tenure",
                "Total Spend",
                "Support Calls",
                "Payment Delay",
                "churn_probability"
            FROM customers
            WHERE "risk_category" = 'High Risk' AND "Total Spend" >= 850.0
            ORDER BY "Total Spend" DESC, "churn_probability" DESC
            LIMIT 10;
        """,
    }

    results = {}
    for name, sql in queries.items():
        df_res = pd.read_sql_query(sql, conn)
        results[name] = df_res.to_dict(orient="records")
        logger.info(f"Query '{name}' executed successfully ({len(df_res)} records returned).")

    # Export query results as JSON
    results_path = OUTPUTS_DIR / "sql_query_results.json"
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    logger.info(f"SQL analytical results saved to: {results_path}")

    return results


if __name__ == "__main__":
    from data_loader import load_and_validate_data
    from feature_engineering import engineer_features
    from clustering import fit_optimal_clustering
    from modeling import train_and_evaluate_models

    df_clean, _ = load_and_validate_data()
    df_feat = engineer_features(df_clean)
    df_clust, _, _ = fit_optimal_clustering(df_feat)
    df_final, _, _, _ = train_and_evaluate_models(df_clust)
    conn = init_database(df_final)
    res = execute_analytical_queries(conn)
    print("\nExecutive Summary SQL Result:")
    print(res["executive_summary"])
