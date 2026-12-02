from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from src.config import (
    MODEL_ARTIFACT_PATH,
    LOW_RISK_THRESHOLD,
    HIGH_RISK_THRESHOLD,
)

st.set_page_config(
    page_title="Customer Churn Analytics",
    page_icon="📊",
    layout="wide",
)

st.title("Customer Churn Prediction")
st.write(
    "Enter customer details to estimate churn probability "
    "using the trained XGBoost model."
)

st.caption(
    "This is a project demonstration. Predictions are estimates, "
    "not guaranteed customer outcomes."
)


@st.cache_resource
def load_model():
    if not MODEL_ARTIFACT_PATH.exists():
        raise FileNotFoundError(
            f"Saved model not found at {MODEL_ARTIFACT_PATH}. "
            "Run the training pipeline first."
        )

    return joblib.load(MODEL_ARTIFACT_PATH)


try:
    model = load_model()
except Exception as exc:
    st.error(f"Could not load the model: {exc}")
    st.info("Run `python src/run_pipeline.py` to train and save it.")
    st.stop()


with st.form("customer_details"):
    st.subheader("Customer details")

    col1, col2, col3 = st.columns(3)

    with col1:
        age = st.number_input(
            "Age", min_value=18, max_value=65, value=35
        )
        tenure = st.number_input(
            "Tenure (months)", min_value=1, max_value=60, value=12
        )
        usage_frequency = st.number_input(
            "Usage Frequency", min_value=0, max_value=30, value=15
        )

    with col2:
        support_calls = st.number_input(
            "Support Calls", min_value=0, max_value=10, value=2
        )
        payment_delay = st.number_input(
            "Payment Delay (days)", min_value=0, max_value=30, value=5
        )
        total_spend = st.number_input(
            "Total Spend", min_value=0.0, max_value=10000.0, value=500.0
        )

    with col3:
        last_interaction = st.number_input(
            "Last Interaction (days)", min_value=0, max_value=365, value=10
        )
        gender = st.selectbox("Gender", ["Female", "Male"])
        subscription_type = st.selectbox(
            "Subscription Type", ["Basic", "Standard", "Premium"]
        )
        contract_length = st.selectbox(
            "Contract Length", ["Monthly", "Quarterly", "Annual"]
        )

    submitted = st.form_submit_button(
        "Predict Churn",
        type="primary",
        use_container_width=True,
    )


if submitted:
    customer = pd.DataFrame(
        [
            {
                "Gender": gender,
                "Subscription Type": subscription_type,
                "Contract Length": contract_length,
                "Age": age,
                "Tenure": tenure,
                "Usage Frequency": usage_frequency,
                "Support Calls": support_calls,
                "Payment Delay": payment_delay,
                "Total Spend": total_spend,
                "Last Interaction": last_interaction,
            }
        ]
    )

    try:
        probability = float(model.predict_proba(customer)[0, 1])
        prediction = int(probability >= 0.5)

        if probability < LOW_RISK_THRESHOLD:
            risk = "Low Risk"
        elif probability < HIGH_RISK_THRESHOLD:
            risk = "Medium Risk"
        else:
            risk = "High Risk"

        st.divider()
        st.subheader("Prediction results")

        result_col1, result_col2 = st.columns(2)

        with result_col1:
            st.metric("Estimated churn probability", f"{probability:.1%}")

        with result_col2:
            st.metric("Risk category", risk)

        if prediction == 1:
            st.warning("Model prediction: Likely to churn")
        else:
            st.success("Model prediction: Not likely to churn")

        st.caption(
            "The prediction uses a 0.50 probability threshold. "
            "Risk categories use the project's configured thresholds."
        )

    except Exception as exc:
        st.error(f"Prediction failed: {exc}")