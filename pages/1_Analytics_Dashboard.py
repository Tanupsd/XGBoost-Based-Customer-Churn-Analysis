from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Customer Churn Analytics Dashboard",
    page_icon="📈",
    layout="wide",
)

st.title("Customer Churn & Behavioral Segmentation")
st.write(
    "Explore churn patterns, customer segments, business KPIs, "
    "and model results."
)

project_root = Path(__file__).resolve().parents[1]
dashboard_path = project_root / "dashboards" / "index.html"

if not dashboard_path.exists():
    st.error(f"Dashboard file not found: {dashboard_path}")
    st.stop()

html = dashboard_path.read_text(encoding="utf-8")

components.html(
    html,
    height=1400,
    scrolling=True,
)