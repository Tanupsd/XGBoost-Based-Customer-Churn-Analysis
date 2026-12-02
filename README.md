# Customer Churn & Behavioral Segmentation Analytics Platform

An end-to-end enterprise data science, SQL analytics, and business intelligence platform built on the Kaggle dataset [`muhammadshahidazeem/customer-churn-dataset`](https://www.kaggle.com/datasets/muhammadshahidazeem/customer-churn-dataset).

---

## Key Highlights

- **440,832 Verified Unique Customers**: Audited, cleaned of 1 all-null record, with 0 duplicate records.
- **6 Business-Grounded Engineered Features**: Mathematically sound, fully documented metrics capturing spend velocity, usage density, support friction, payment delinquency risk, and customer lifetime value.
- **K-Means Customer Segmentation ($K=4$)**: Evaluated across $K=2..8$ using Inertia and Silhouette scores to isolate 4 actionable behavioral personas (Early-Tenure, Power Users, High-Friction Distress, Casuals).
- **Supervised Machine Learning**:
  - **Logistic Regression**: **89.34% test accuracy** (0.9590 ROC-AUC) on 88,167 held-out customers.
  - **XGBoost**: boosted-tree classifier; run the updated pipeline to generate its measured test metrics. Do not reuse the previous Random Forest scores.
- **Flat Tableau Dataset (`outputs/tableau_customer_data.csv`)**: 66.8 MB CSV containing 24 customer-level features, cluster assignments, predictions, churn probabilities, and risk tiers.
- **Relational SQL Database (`data/customer_churn.db`)**: Pre-populated and indexed SQLite database with 9 production business queries analyzing revenue, friction thresholds, and churn risks.
- **Interactive Generative UI Dashboard**: Standalone single-page web app in `dashboards/index.html` presenting all 3 Tableau dashboards with interactive KPI cards and charts.

---

## Directory Structure

```text
customer_churn_analytics/
├── data/
│   ├── raw/
│   │   └── customer_churn_dataset-training-master.csv
│   └── customer_churn.db              # SQLite relational database (indexed)
├── outputs/
│   ├── tableau_customer_data.csv       # Flat 1-row-per-customer export (440,832 rows, 24 cols)
│   ├── cluster_profile.csv            # K-Means cluster profiling metrics
│   ├── cluster_evaluation_metrics.json# Inertia and silhouette scores for K=2..8
│   ├── model_evaluation_summary.json  # Accuracy, Precision, Recall, F1, ROC-AUC, Confusion Matrix
│   └── sql_query_results.json         # Output from SQL analytical queries
├── sql/
│   └── customer_analytics_queries.sql # Relational SQL queries with analytical notes
├── src/
│   ├── config.py                      # Constants, paths, hyperparameters
│   ├── data_loader.py                 # Ingestion, schema audit, null cleaning
│   ├── feature_engineering.py         # 6 domain-specific features + Age Group
│   ├── clustering.py                  # K-Means clustering (K=2..8 evaluation & K=4 fit)
│   ├── modeling.py                    # Logistic Regression & XGBoost pipelines
│   ├── sql_pipeline.py                # Database population and query execution engine
│   └── run_pipeline.py                # Master execution pipeline
├── dashboards/
│   ├── index.html                     # Interactive Generative UI dashboard suite
│   └── tableau_dashboard_specs.md     # Tableau dashboard creation guide & calculated fields
├── reports/
│   ├── executive_summary.md           # Business report with actionable churn recommendations
│   └── resume_bullets.md              # Fact-grounded resume bullets reflecting empirical metrics
└── README.md
```

---

## Quickstart & Execution

### 1. Run the Complete Pipeline
From the project directory:
```bash
python -m pip install xgboost
python src/run_pipeline.py
```
This executes data auditing, feature engineering, clustering evaluation, supervised model training, database indexing, SQL queries, and exports `outputs/tableau_customer_data.csv`.

### 2. View the Interactive Dashboards
Double-click `dashboards/index.html` or run:
```bash
start dashboards/index.html
```
This opens the multi-tab interactive dashboard in your browser with interactive KPI cards and charts.

### 3. Open in Tableau
1. In Tableau Desktop, select **Connect to a File** $\rightarrow$ **Text file**.
2. Select `outputs/tableau_customer_data.csv`.
3. Follow the visual layout in [`dashboards/tableau_dashboard_specs.md`](dashboards/tableau_dashboard_specs.md).

---

## Model Evaluation Summary

| Metric | Logistic Regression | XGBoost Classifier |
| :--- | :--- | :--- |
| **Accuracy** | Regenerated on pipeline run | Regenerated on pipeline run |
| **Precision** | Regenerated on pipeline run | Regenerated on pipeline run |
| **Recall** | Regenerated on pipeline run | Regenerated on pipeline run |
| **F1-Score** | Regenerated on pipeline run | Regenerated on pipeline run |
| **ROC-AUC** | Regenerated on pipeline run | Regenerated on pipeline run |
| **Test Set Size** | Regenerated on pipeline run | Regenerated on pipeline run |

---

## Fact-Grounded Resume Bullets
See [`reports/resume_bullets.md`](reports/resume_bullets.md) for tailored bullet points for Data Scientist, Analytics Engineer, and Data Analyst roles.


> **Model update:** Random Forest has been replaced by XGBoost in the supervised modeling pipeline. The performance table above is intentionally marked for regeneration; run the pipeline and use `outputs/model_evaluation_summary.json` for the actual results.
