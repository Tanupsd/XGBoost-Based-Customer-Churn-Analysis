# Customer Churn & Behavioral Segmentation Analytics Platform

An end-to-end customer analytics project covering data cleaning, behavioral feature engineering, K-Means segmentation, XGBoost churn prediction, SQL analytics, and interactive business intelligence. It ships as a **Streamlit web app** with a live churn prediction page and an analytics dashboard. Built on the Kaggle [Customer Churn Dataset](https://www.kaggle.com/datasets/muhammadshahidazeem/customer-churn-dataset) by `muhammadshahidazeem`.

**Live app:** *add your Streamlit Community Cloud URL here after deploying (see [Deployment](#deployment))*

---

## Features

- **Churn prediction page:** enter customer details and get a churn prediction, churn probability, and risk tier from the trained XGBoost pipeline.
- **Analytics dashboard page:** the interactive dashboard suite (`dashboards/index.html`) embedded inside the same app.
- **Customer segmentation:** K-Means evaluated for K = 2..8, with K = 4 selected for four behavioral personas.
- **Data quality audit:** 440,833 raw records processed, 1 all-null record removed, 440,832 remaining, 0 duplicates.
- **Feature engineering:** six business features (spend, usage, support friction, payment delinquency, customer value, engagement) plus an age group.
- **SQL analytics:** indexed SQLite database with nine business queries.
- **Tableau export:** customer-level CSV with features, clusters, predictions, probabilities, and risk tiers.

---

## Key Results

| Item | Value |
| :--- | :--- |
| Customers analyzed | **440,832** |
| Total gross revenue | **$278.44M** |
| Baseline churn rate | **56.71%** (249,999 churned accounts) |
| Revenue tied to churned accounts | **$132.26M** |
| Customer segments | 4 (K-Means, K = 4) |
| Models compared | Logistic Regression vs XGBoost (stratified 80/20 split) |

### Main findings

- **Monthly contracts churn at 100%** in this dataset. Moving customers to longer terms is the clearest lever.
- **Support calls are a strong early signal.** Churn rises from 31.6% at 2 calls to 58.5% at 4 calls and 94.7% at 5 calls. An escalation trigger at call 3 is recommended.
- **One segment holds almost all the risk.** The High-Friction Distress cluster (26.0% of customers) churns at 99.74%, driven by about 7 support calls and about 18 days of payment delay.

---

## Streamlit Web Application

| Page | File | What it does |
| :--- | :--- | :--- |
| Churn Prediction | `app.py` | Form for customer details; shows prediction, probability, and risk tier from `models/xgboost_pipeline.joblib` |
| Analytics Dashboard | `pages/1_Analytics_Dashboard.py` | Embeds `dashboards/index.html` so the dashboards open inside the app |

Use the sidebar page navigation to switch between the two pages.

---

## Customer Segments (K-Means, K = 4)

Clustering used standardized `Tenure`, `Usage Frequency`, `Support Calls`, `Payment Delay` and `Total Spend`. K = 4 was chosen for interpretability and a clear inertia drop (inertia 1,402,166.81, silhouette 0.1625).

| Cluster | Persona | Accounts | Avg Tenure | Avg Spend | Avg Support Calls | Churn |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| 0 | Early-Tenure Mainstream | 119,149 (27.0%) | 12.7 mo | $710.84 | 2.34 | 41.75% |
| 1 | High-Engagement Power Users | 102,254 (23.2%) | 43.5 mo | $702.85 | 2.44 | 40.59% |
| 2 | High-Friction Distress | 114,610 (26.0%) | 29.1 mo | $420.98 | 7.04 | 99.74% |
| 3 | Loyal Low-Usage Casuals | 104,819 (23.8%) | 42.8 mo | $702.38 | 2.43 | 42.39% |

---

## Engineered Features

| Feature | Formula | Meaning |
| :--- | :--- | :--- |
| `Spend_per_Tenure` | Total Spend / max(Tenure, 1) | Monetization per active month |
| `Usage_per_Tenure` | Usage Frequency / max(Tenure, 1) | Product adoption density |
| `Support_Call_Rate` | Support Calls / max(Tenure, 1) | Support friction over time |
| `Payment_Delay_Risk` | Payment Delay / 30 | Delinquency index vs billing cycle |
| `Engagement_Score` | (Usage / 30) x (1 - Payment Delay / 60) | Usage health, discounted by billing friction |
| `Customer_Value_Score` | (Total Spend / 1000) x (Tenure / 60) | Normalized long-term value |

---

## Model Evaluation

Both models were trained on the same stratified 80/20 split (352,665 train / 88,167 test). Results below are from the latest pipeline run; full detail, including the confusion matrix, is in `outputs/model_evaluation_summary.json`.

| Metric | Logistic Regression | XGBoost |
| :--- | ---: | ---: |
| Accuracy | 89.34% | 99.96% |
| ROC-AUC | 0.9590 | 1.0000 |
| Precision | 92.34% | 100.00% |
| Recall | 88.54% | 99.93% |
| F1-score | 90.40% | 99.97% |
| Test-set size | 88,167 | 88,167 |

**Confusion matrices (test set)**

| | LR: predicted stay | LR: predicted churn | XGB: predicted stay | XGB: predicted churn |
| :--- | ---: | ---: | ---: | ---: |
| **Actually stayed** | 34,494 | 3,673 | 38,167 | 0 |
| **Actually churned** | 5,730 | 44,270 | 34 | 49,966 |

XGBoost is the production model used by the Streamlit app.

### XGBoost feature importance (top drivers)

| Feature | Importance |
| :--- | ---: |
| Total Spend | 0.237 |
| Support Calls | 0.205 |
| Contract Length: Monthly | 0.172 |
| Payment Delay | 0.150 |
| Age | 0.075 |
| Gender: Male | 0.073 |
| Last Interaction | 0.043 |

### Risk tiers (all 440,832 customers)

High Risk: 249,445, Low Risk: 190,901, Medium Risk: 486. Almost no customers fall in Medium because XGBoost probabilities sit very close to 0 or 1.

> **Important caveat:** An XGBoost ROC-AUC of 1.0000 and 99.96% accuracy is almost never a sign of a great model. It usually means the target is (nearly) a deterministic function of the features. Together with 100% churn for monthly contracts and 99.74% churn in one cluster, this strongly suggests the dataset is synthetically generated with rule-based churn labels, or that a feature leaks the label. These results show that XGBoost can recover the pattern in this dataset. They should not be read as evidence it would predict real-world churn this well. Check feature importances, and confirm every feature would be available at prediction time, before using it beyond a portfolio demo. Predictions are model estimates, not guaranteed outcomes for individual customers.

---

## Project Structure

```text
customer_churn_analytics/
├── app.py                              # Streamlit churn prediction page
├── pages/
│   └── 1_Analytics_Dashboard.py        # Streamlit dashboard page
├── models/
│   └── xgboost_pipeline.joblib         # Saved fitted XGBoost pipeline (generated)
├── data/
│   ├── raw/customer_churn_dataset-training-master.csv
│   └── customer_churn.db               # SQLite database (generated)
├── outputs/
│   ├── tableau_customer_data.csv       # 1 row per customer, 24 columns (generated)
│   ├── cluster_profile.csv
│   ├── cluster_evaluation_metrics.json
│   ├── model_evaluation_summary.json
│   └── sql_query_results.json
├── sql/customer_analytics_queries.sql  # 9 business queries
├── src/
│   ├── config.py
│   ├── data_loader.py
│   ├── feature_engineering.py
│   ├── clustering.py
│   ├── modeling.py                     # Logistic Regression + XGBoost, saves the model
│   ├── sql_pipeline.py
│   └── run_pipeline.py                 # Master pipeline
├── dashboards/
│   ├── index.html
│   └── tableau_dashboard_specs.md
├── reports/
│   ├── executive_summary.md
│   └── resume_bullets.md
├── requirements.txt
└── README.md
```

---

## Installation and Setup

Run all commands from the project root.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Suggested `requirements.txt` (pin versions to the ones you trained with, so the saved model loads correctly):

```text
streamlit
pandas
numpy
scikit-learn
xgboost
joblib
```

### 1. Run the data and model pipeline

```bash
python src/run_pipeline.py
```

This audits and cleans the data, engineers features, evaluates and fits K-Means, trains both models, builds the SQLite database, runs the SQL queries, and writes everything to `outputs/`. It must also save the fitted XGBoost pipeline to `models/xgboost_pipeline.joblib`. If it does not, add a `joblib.dump(...)` step to `src/modeling.py`, because the prediction page loads that file.

### 2. Launch the Streamlit app

```bash
python -m streamlit run app.py
```

Open the local URL shown in the terminal.

---

## Deployment

### Streamlit Community Cloud (recommended, free)

1. Run the pipeline locally so `models/xgboost_pipeline.joblib` exists, and make sure it is **committed** to the repo and not listed in `.gitignore`.
2. Commit a `requirements.txt` with the packages above, pinned to your training versions.
3. Keep large generated files (`outputs/tableau_customer_data.csv`, `data/customer_churn.db`) out of the repo via `.gitignore` or Git LFS. The app does not need them.
4. Push to GitHub, then go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub, click **Create app**, pick this repo and branch, set the main file to `app.py`, and deploy.
5. Paste the resulting URL into the **Live app** line at the top of this README.

### Dashboard only, as a static page (optional)

If you only want the dashboards, enable **GitHub Pages** (Settings > Pages, `main` branch) and open `dashboards/index.html` at `https://<username>.github.io/<repo-name>/dashboards/`. The prediction page needs Streamlit and will not work there.

---

## Other Project Outputs

| File | Purpose |
| :--- | :--- |
| `outputs/tableau_customer_data.csv` | Customer-level export for Tableau (66.63 MB, 440,832 rows, 24 columns) |
| `outputs/cluster_profile.csv` | Behavioral cluster profiles |
| `outputs/cluster_evaluation_metrics.json` | Inertia and silhouette scores for K = 2..8 |
| `outputs/model_evaluation_summary.json` | Classification metrics and confusion matrix |
| `outputs/sql_query_results.json` | Results from the SQL business queries |
| `data/customer_churn.db` | SQLite analytics database |
| `dashboards/index.html` | Dashboard content embedded in Streamlit |

### Tableau

1. In Tableau Desktop, choose **Connect to a File > Text file**.
2. Select `outputs/tableau_customer_data.csv`.
3. Follow `dashboards/tableau_dashboard_specs.md`.

---

## Business Recommendations

1. **Restructure monthly plans:** move monthly subscribers to 6-month or annual terms with onboarding incentives.
2. **Escalate at support call 3:** route customers to senior support before the sharp churn increase at calls 4-5.
3. **Target high-value at-risk accounts:** prioritize account-manager outreach for Cluster 2 customers with high lifetime spend and payment delays over 15 days.

These are analytical signals from historical data, not proof that an action will reduce churn. Validate them with experiments before rollout.

---

## Reports

- `reports/executive_summary.md`: executive summary and business recommendations
- `reports/resume_bullets.md`: project resume bullets
- `dashboards/tableau_dashboard_specs.md`: Tableau dashboard guide

## Tech Stack

Python, pandas, NumPy, scikit-learn, XGBoost, K-Means, SQLite / SQL, Streamlit, Tableau.

## Data Source

[Customer Churn Dataset on Kaggle](https://www.kaggle.com/datasets/muhammadshahidazeem/customer-churn-dataset). Please check the dataset's license before redistributing the raw file.