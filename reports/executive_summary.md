# Executive Summary & Analytical Report: Customer Churn & Segmentation

## 1. Executive Summary
This report presents findings from an analysis of the Kaggle Customer Churn dataset (`muhammadshahidazeem/customer-churn-dataset`). The analysis covered **440,832 unique customer accounts** representing **$278.44M in total gross revenue**. 

Across the customer base, the baseline churn rate is **56.71%**, representing **249,999 churned accounts** and **$132.26M in vulnerable subscription revenue**. Through unsupervised K-Means segmentation ($K=4$) and supervised machine learning, we uncovered the root drivers of churn and mapped the customer base into actionable behavioral segments.

---

## 2. Dataset Schema & Empirical Verification

| Column | Actual Type | Role | Empirical Description & Bounds |
| :--- | :--- | :--- | :--- |
| `CustomerID` | Integer | Identifier | Unique account identifier (IDs 2 to 449,999; 0 duplicates) |
| `Age` | Float | Demographic | Customer age (Min: 18, Max: 65, Mean: 39.37) |
| `Gender` | String | Demographic | Account holder gender (Female: 52.6%, Male: 47.4%) |
| `Tenure` | Float | Relationship | Relationship length in months (Min: 1, Max: 60, Mean: 31.26) |
| `Usage Frequency` | Float | Behavioral | Monthly sessions/interactions (Min: 1, Max: 30, Mean: 15.81) |
| `Support Calls` | Float | Behavioral | Inbound support tickets (Min: 0, Max: 10, Mean: 3.60) |
| `Payment Delay` | Float | Behavioral | Days past due date (Min: 0, Max: 30, Mean: 12.97) |
| `Subscription Type` | String | Relationship | Plan tier: Basic (32.4%), Standard (33.8%), Premium (33.7%) |
| `Contract Length` | String | Relationship | Term: Annual (40.2%), Quarterly (40.0%), Monthly (19.8%) |
| `Total Spend` | Float | Financial | Lifetime revenue (Min: $100, Max: $1,000, Mean: $631.62) |
| `Last Interaction` | Float | Behavioral | Days since last active contact (Min: 1, Max: 30, Mean: 14.48) |
| `Churn` | Integer | Target | Binary outcome (0: 190,833 accounts, 1: 249,999 accounts) |

*Data Integrity Note*: Row 199,295 contained all-null values and was cleaned. Zero duplicate customer IDs or duplicate feature records exist.

---

## 3. Feature Engineering Methodology
Six business-grounded features were engineered strictly from available columns:

1. **`Spend_per_Tenure`** $= \frac{\text{Total Spend}}{\max(\text{Tenure}, 1)}$
   - *Mean: $45.94/mo (Max: $1,000)*. Captures the monetization velocity per active month.
2. **`Usage_per_Tenure`** $= \frac{\text{Usage Frequency}}{\max(\text{Tenure}, 1)}$
   - *Mean: 1.15 sessions/mo*. Reflects product adoption density over relationship age.
3. **`Support_Call_Rate`** $= \frac{\text{Support Calls}}{\max(\text{Tenure}, 1)}$
   - *Mean: 0.27 calls/mo*. Measures ticket friction accumulation rate.
4. **`Payment_Delay_Risk`** $= \frac{\text{Payment Delay}}{30.0}$
   - *Mean: 0.43 (Range: 0.0 - 1.0)*. Normalized delinquency index against the 30-day billing cycle.
5. **`Engagement_Score`** $= \left(\frac{\text{Usage Frequency}}{30.0}\right) \times \left(1.0 - \frac{\text{Payment Delay}}{60.0}\right)$
   - *Mean: 0.41 (Range: 0.0 - 1.0)*. Blended health score rewarding usage while discounting billing friction.
6. **`Customer_Value_Score`** $= \left(\frac{\text{Total Spend}}{1000.0}\right) \times \left(\frac{\text{Tenure}}{60.0}\right)$
   - *Mean: 0.33 (Range: 0.0 - 1.0)*. Normalized long-term customer enterprise value.

---

## 4. K-Means Customer Segmentation ($K=4$)

### Cluster Evaluation ($K=2$ to $8$)
Clustering was performed on standardized numerical features: `Tenure`, `Usage Frequency`, `Support Calls`, `Payment Delay`, `Total Spend`.

| Clusters ($K$) | Inertia (WCSS) | Silhouette Score | Business Evaluation |
| :--- | :--- | :--- | :--- |
| **$K=2$** | 1,783,748.27 | 0.2060 | Under-segmented: only splits tenure extremes |
| **$K=3$** | 1,556,196.87 | 0.1655 | Leaves out distinct usage tiers |
| **$K=4$ (Selected)** | **1,402,166.81** | **0.1625** | **Optimal balance of inertia drop and clear business personas** |
| **$K=5$** | 1,275,255.95 | 0.1679 | Splits high-churn group redundantly |
| **$K=6$** | 1,172,859.37 | 0.1775 | Creates fragmented sub-clusters |
| **$K=7$** | 1,101,189.10 | 0.1655 | Diminishing returns |
| **$K=8$** | 1,048,015.34 | 0.1616 | Over-fitting / uninterpretable groups |

### Final 4 Cluster Personas

```text
Cluster 0: Early-Tenure Mainstream (119,149 accounts / 27.0%)
├── Avg Tenure: 12.7 mos | Avg Spend: $710.84 | Avg Calls: 2.34 | Churn: 41.75%
└── Profile: Fast-ramping newer customers with high spend and low support friction.

Cluster 1: High-Engagement Power Users (102,254 accounts / 23.2%)
├── Avg Tenure: 43.5 mos | Avg Spend: $702.85 | Avg Calls: 2.44 | Churn: 40.59%
└── Profile: Core tenured brand champions with highest usage frequency (23.69 sessions/mo).

Cluster 2: High-Friction Distress / Churn Risk (114,610 accounts / 26.0%)
├── Avg Tenure: 29.1 mos | Avg Spend: $420.98 | Avg Calls: 7.04 | Churn: 99.74%
└── Profile: Distressed customers plagued by support friction (7.04 calls) and late payments (18.2 days).

Cluster 3: Loyal Low-Usage Casuals (104,819 accounts / 23.8%)
├── Avg Tenure: 42.8 mos | Avg Spend: $702.38 | Avg Calls: 2.43 | Churn: 42.39%
└── Profile: Stable, tenured accounts with low platform activity (7.40 sessions/mo) yet low churn.
```

---

## 5. Supervised Machine Learning Evaluation

The supervised pipeline now benchmarks **Logistic Regression** against **XGBoost** using the same stratified 80/20 train-test split. The test-set size and all evaluation metrics are regenerated each time the pipeline runs.

| Metric | Logistic Regression | XGBoost Classifier |
| :--- | :--- | :--- |
| **Test Accuracy** | Regenerate from `outputs/model_evaluation_summary.json` | Regenerate from `outputs/model_evaluation_summary.json` |
| **Precision** | Regenerate from output | Regenerate from output |
| **Recall** | Regenerate from output | Regenerate from output |
| **F1-Score** | Regenerate from output | Regenerate from output |
| **ROC-AUC** | Regenerate from output | Regenerate from output |

**Important validation note:** The previously reported Random Forest metrics are not XGBoost results and must not be attributed to XGBoost. Re-run the updated pipeline before reporting model performance. Also inspect feature/label relationships for target leakage and validate that every predictor would be available at the time a real churn-risk prediction is made.

## 6. Strategic Business Recommendations

1. **Eliminate or Restructure Monthly Subscriptions**:
   - Monthly contracts show a 100% churn rate. Transition accounts toward discounted 6-month or annual commitments with initial onboarding incentives.
2. **Automated Escalation Alert at Call 4**:
   - Churn rate rises sharply from 31.6% at 2 calls to 58.5% at 4 calls and 94.7% at 5 calls. Implement a CRM automated trigger at **Call 3** to route users to senior technical support or customer success before the churn threshold is crossed.
3. **VIP Outreach for Cluster 2 Spenders**:
   - We identified high-risk accounts with lifetime spend approaching \$1,000. Prioritize account manager intervention for top-tier spenders experiencing payment delays $>15$ days.
