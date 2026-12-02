"""
Feature Engineering Module.
Creates meaningful, business-grounded derived features strictly from available columns.
"""
import pandas as pd
import numpy as np
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

ENGINEERED_FEATURE_DEFINITIONS = {
    "Spend_per_Tenure": (
        "Total Spend divided by Tenure (clipped at 1 month minimum). "
        "Represents the average financial yield per month of customer tenure."
    ),
    "Usage_per_Tenure": (
        "Usage Frequency divided by Tenure (clipped at 1 month minimum). "
        "Captures the intensity of product interaction per month of relationship."
    ),
    "Support_Call_Rate": (
        "Support Calls divided by Tenure (clipped at 1 month minimum). "
        "Measures operational friction density over account lifetime."
    ),
    "Payment_Delay_Risk": (
        "Payment Delay in days divided by 30.0 (the standard billing cycle). "
        "Normalized scale from 0.0 (prompt payment) to 1.0 (30-day critical billing delinquency)."
    ),
    "Engagement_Score": (
        "(Usage Frequency / 30.0) * (1.0 - (Payment Delay / 60.0)). "
        "Composite metric measuring healthy platform utilization discounted by payment friction."
    ),
    "Customer_Value_Score": (
        "(Total Spend / 1000.0) * (Tenure / 60.0). "
        "Composite lifetime value and relationship longevity score, bounded [0, 1]."
    ),
    "Age_Group": (
        "Binned demographic segmentation: '18-30', '31-45', '46-60', '60+' for executive reporting."
    ),
}


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes and appends validated derived features to the customer dataframe.
    """
    logger.info("Computing engineered features...")
    df_out = df.copy()

    # Safe tenure denominator (clip to minimum 1 to prevent division by zero)
    safe_tenure = df_out["Tenure"].clip(lower=1)

    # 1. Spend per Tenure
    df_out["Spend_per_Tenure"] = (df_out["Total Spend"] / safe_tenure).round(4)

    # 2. Usage per Tenure
    df_out["Usage_per_Tenure"] = (df_out["Usage Frequency"] / safe_tenure).round(4)

    # 3. Support Call Rate
    df_out["Support_Call_Rate"] = (df_out["Support Calls"] / safe_tenure).round(4)

    # 4. Payment Delay Risk (normalized to 30-day billing cycle)
    df_out["Payment_Delay_Risk"] = (df_out["Payment Delay"] / 30.0).clip(lower=0.0, upper=1.0).round(4)

    # 5. Engagement Score (Usage scaled by 30, penalized by delay)
    usage_factor = (df_out["Usage Frequency"] / 30.0).clip(lower=0.0, upper=1.0)
    delay_penalty = (1.0 - (df_out["Payment Delay"] / 60.0)).clip(lower=0.0, upper=1.0)
    df_out["Engagement_Score"] = (usage_factor * delay_penalty).round(4)

    # 6. Customer Value Score (Total spend / 1000 * Tenure / 60)
    spend_factor = (df_out["Total Spend"] / 1000.0).clip(lower=0.0, upper=1.0)
    tenure_factor = (df_out["Tenure"] / 60.0).clip(lower=0.0, upper=1.0)
    df_out["Customer_Value_Score"] = (spend_factor * tenure_factor).round(4)

    # 7. Age Group demographic dimension for dashboard filtering
    df_out["Age_Group"] = pd.cut(
        df_out["Age"],
        bins=[17, 30, 45, 60, 100],
        labels=["18-30", "31-45", "46-60", "60+"],
    ).astype(str)

    # Integrity verification
    new_cols = [
        "Spend_per_Tenure",
        "Usage_per_Tenure",
        "Support_Call_Rate",
        "Payment_Delay_Risk",
        "Engagement_Score",
        "Customer_Value_Score",
    ]
    nulls = df_out[new_cols].isnull().sum().to_dict()
    infs = np.isinf(df_out[new_cols]).sum().to_dict()

    logger.info(f"Engineered features computed. Null check: {nulls}, Inf check: {infs}")
    return df_out


if __name__ == "__main__":
    from data_loader import load_and_validate_data

    df_clean, _ = load_and_validate_data()
    df_featured = engineer_features(df_clean)
    print("Engineered Features Summary:")
    print(df_featured[["Spend_per_Tenure", "Usage_per_Tenure", "Support_Call_Rate", "Payment_Delay_Risk", "Engagement_Score", "Customer_Value_Score"]].describe().T)
