"""
K-Means Customer Segmentation Module.
Evaluates K=2..8 with Inertia and Silhouette scores, fits optimal K=4 model,
and generates customer clusters and business cluster profiles.
"""
import json
import logging
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

try:
    from .config import (
        CLUSTERING_FEATURES,
        K_RANGE,
        OPTIMAL_K,
        RANDOM_SEED,
        CLUSTER_PROFILE_PATH,
        CLUSTER_METRICS_PATH,
    )
except ImportError:
    from config import (
        CLUSTERING_FEATURES,
        K_RANGE,
        OPTIMAL_K,
        RANDOM_SEED,
        CLUSTER_PROFILE_PATH,
        CLUSTER_METRICS_PATH,
    )

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

CLUSTER_LABELS = {
    0: "Early-Tenure Mainstream",
    1: "High-Engagement Power Users",
    2: "High-Friction Distress / Churn Risk",
    3: "Loyal Low-Usage Casuals",
}


def evaluate_clusters(
    df: pd.DataFrame, sample_size: int = 15000
) -> tuple[dict, StandardScaler, np.ndarray]:
    """
    Evaluates KMeans clustering across K_RANGE (2..8) using Inertia and Silhouette scores.
    Uses a representative sample for Silhouette score to maintain memory and computational efficiency.
    """
    logger.info(f"Preparing clustering features: {CLUSTERING_FEATURES}")
    X_raw = df[CLUSTERING_FEATURES].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_raw)

    # Subsample for silhouette calculation
    np.random.seed(RANDOM_SEED)
    sample_indices = np.random.choice(
        len(X_scaled), size=min(sample_size, len(X_scaled)), replace=False
    )
    X_sample = X_scaled[sample_indices]

    metrics = {}
    logger.info("Evaluating K from 2 to 8...")
    for k in K_RANGE:
        km = KMeans(n_clusters=k, random_state=RANDOM_SEED, n_init=10)
        km.fit(X_scaled)

        # Silhouette evaluated on representative subsample
        sample_preds = km.predict(X_sample)
        sil = float(silhouette_score(X_sample, sample_preds))
        inertia = float(km.inertia_)

        metrics[k] = {
            "k": k,
            "inertia": round(inertia, 2),
            "silhouette_score": round(sil, 4),
        }
        logger.info(f"K={k} -> Inertia: {inertia:,.2f}, Silhouette: {sil:.4f}")

    return metrics, scaler, X_scaled


def fit_optimal_clustering(
    df: pd.DataFrame, k: int = OPTIMAL_K
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """
    Runs full evaluation across K=2..8, fits optimal KMeans model with k=OPTIMAL_K,
    appends 'customer_cluster' and 'cluster_name' to df, and generates cluster profiles.
    """
    metrics, scaler, X_scaled = evaluate_clusters(df)

    logger.info(f"Fitting final KMeans model with optimal K={k}...")
    final_kmeans = KMeans(n_clusters=k, random_state=RANDOM_SEED, n_init=10)
    cluster_labels = final_kmeans.fit_predict(X_scaled)

    df_out = df.copy()
    df_out["customer_cluster"] = cluster_labels
    df_out["cluster_name"] = df_out["customer_cluster"].map(CLUSTER_LABELS)

    # Create cluster profile table
    profile_rows = []
    has_churn = "Churn" in df_out.columns

    for cluster_id in range(k):
        sub = df_out[df_out["customer_cluster"] == cluster_id]
        row_data = {
            "cluster": int(cluster_id),
            "cluster_name": CLUSTER_LABELS.get(cluster_id, f"Cluster {cluster_id}"),
            "customer_count": int(len(sub)),
            "percentage_of_total": round(len(sub) / len(df_out) * 100, 2),
            "average_tenure": round(float(sub["Tenure"].mean()), 2),
            "average_usage_frequency": round(float(sub["Usage Frequency"].mean()), 2),
            "average_support_calls": round(float(sub["Support Calls"].mean()), 2),
            "average_payment_delay": round(float(sub["Payment Delay"].mean()), 2),
            "average_total_spend": round(float(sub["Total Spend"].mean()), 2),
        }
        if has_churn:
            row_data["churn_rate"] = round(float(sub["Churn"].mean()) * 100, 2)

        profile_rows.append(row_data)

    df_profile = pd.DataFrame(profile_rows)

    # Save artifacts
    CLUSTER_PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_profile.to_csv(CLUSTER_PROFILE_PATH, index=False)
    logger.info(f"Cluster profile saved to: {CLUSTER_PROFILE_PATH}")

    with open(CLUSTER_METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    logger.info(f"Cluster evaluation metrics saved to: {CLUSTER_METRICS_PATH}")

    return df_out, df_profile, metrics


if __name__ == "__main__":
    from data_loader import load_and_validate_data
    from feature_engineering import engineer_features

    df_clean, _ = load_and_validate_data()
    df_feat = engineer_features(df_clean)
    df_clustered, profile, metrics = fit_optimal_clustering(df_feat)
    print("\nOptimal Cluster Profiles (K=4):")
    print(profile.to_string(index=False))
