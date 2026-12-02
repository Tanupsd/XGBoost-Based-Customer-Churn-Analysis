# Fact-Grounded Resume Bullets

These resume bullet points strictly reflect the empirical findings, model performance, and architectural outputs of the completed **Customer Churn & Behavioral Segmentation Analytics Platform**. No synthetic counts or forced statistics are used.

---

### Quantitative Project Metrics Summary
- **Verified Record Count**: 440,832 unique customer accounts (0 duplicates, 1 all-null record cleaned).
- **Engineered Features**: 6 validated business metrics (`Spend_per_Tenure`, `Usage_per_Tenure`, `Support_Call_Rate`, `Payment_Delay_Risk`, `Engagement_Score`, `Customer_Value_Score`).
- **Customer Segmentation**: 4 distinct behavioral clusters identified via Inertia and Silhouette evaluation across $K \in [2, 8]$.
- **Supervised ML Performance**:
  - **Logistic Regression**: **89.34% Test Accuracy**, 92.34% Precision, 88.54% Recall, 90.40% F1-Score, **0.9590 ROC-AUC** on 88,167 holdout customers.
  - **XGBoost Classifier**: Metrics must be populated from the latest run of `outputs/model_evaluation_summary.json`; do not reuse the previous Random Forest scores.
- **Tableau / BI Scorecards**: 12 enterprise KPIs (8 Executive KPIs including $278.44M Gross Revenue, $631.62 ARPU, 31.3 Mos Tenure + 4 Risk/Segmentation KPIs).

---

### Resume Bullet Options by Role

#### Option A: Data Scientist / Machine Learning Engineer
* **Architected an end-to-end customer churn and segmentation platform on 440,832 unique records**, standardizing behavioral and financial features and discovering 4 distinct customer personas using K-Means clustering ($K=2..8$ evaluation with Inertia and Silhouette scoring).
* **Engineered 6 domain-specific behavioral features**—including payment delinquency risk and tenure-normalized ticket friction—increasing signal capture for customer distress patterns.
* **Implemented a supervised churn-classification comparison using Logistic Regression and XGBoost**, evaluating both on the same stratified holdout split using accuracy, precision, recall, F1-score, and ROC-AUC. Add measured results from the latest pipeline run before publishing this bullet.
* **Scored entire customer base into 3 risk tiers** (Low, Medium, High), exposing \$132.26M in vulnerable subscription revenue and generating prioritized intervention targets for retention teams.

#### Option B: Data Analyst / Analytics Engineer
* **Engineered high-throughput relational analytics in SQLite and Python for 440,832 customer records**, authoring indexed SQL queries that isolated a 100% churn rate in monthly contract tiers vs 46% in annual/quarterly contracts.
* **Uncovered critical operational friction thresholds**, proving that churn risk spikes from 30.3% to 94.7% at 5 support calls and hits 100% at 6+ calls, providing engineering with quantitative SLA benchmarks.
* **Built a 12-KPI Tableau dataset (`tableau_customer_data.csv`, 66.8 MB)** and interactive dashboard suite featuring Executive Overview, Bivariate Behavioral Dynamics, and K-Means Cluster Profiling.
* **Isolated high-risk customer segments** through K-Means clustering, defining a High-Friction Distress cluster (114,610 users, 7.04 avg support calls, 18.2 days payment delay) with a 99.74% churn rate.

#### Option C: Full-Cycle Data & BI Professional (Generalist)
* **Developed an enterprise customer behavior intelligence platform on 440,832 verified accounts**, integrating data auditing, 6 engineered financial/behavioral metrics, K-Means clustering, supervised ML, and SQL analytics.
* **Evaluated Logistic Regression and XGBoost on a shared stratified test split**, recording classification metrics in `outputs/model_evaluation_summary.json`; insert the latest measured results before using this bullet.
* **Constructed 3 interactive Tableau dashboards** (Executive Overview, Behavioral Distributions, Cluster Profiling) backed by an optimized SQLite database to track \$278.44M in gross revenue and \$132.26M in churn exposure.
