# Tableau Dashboard Design Specification & Implementation Guide

This guide provides full step-by-step instructions, calculated field formulas, visual encoding rules, and dashboard layouts for creating the Tableau workbook from:
`outputs/tableau_customer_data.csv`

---

## 1. Data Connection & Metadata Setup

1. Open **Tableau Desktop** (or Tableau Public).
2. Select **To a File** $\rightarrow$ **Text file** $\rightarrow$ Browse to:
   `outputs/tableau_customer_data.csv`
3. Verify data types in the Data Source pane:
   - `CustomerID`: Discrete Number (Dimension)
   - `Age`: Continuous Number (Measure)
   - `Gender`: Dimension
   - `Tenure`: Continuous Number (Measure)
   - `Usage Frequency`: Continuous Number (Measure)
   - `Support Calls`: Continuous Number (Measure)
   - `Payment Delay`: Continuous Number (Measure)
   - `Subscription Type`: Dimension
   - `Contract Length`: Dimension
   - `Total Spend`: Continuous Number (Measure)
   - `Last Interaction`: Continuous Number (Measure)
   - `Churn`: Discrete Dimension (0 = Retained, 1 = Churned)
   - `Spend_per_Tenure`: Continuous Number (Measure)
   - `Usage_per_Tenure`: Continuous Number (Measure)
   - `Support_Call_Rate`: Continuous Number (Measure)
   - `Payment_Delay_Risk`: Continuous Number (Measure)
   - `Engagement_Score`: Continuous Number (Measure)
   - `Customer_Value_Score`: Continuous Number (Measure)
   - `Age_Group`: Dimension (`18-30`, `31-45`, `46-60`, `60+`)
   - `customer_cluster`: Discrete Dimension (`0`, `1`, `2`, `3`)
   - `cluster_name`: Dimension (`Early-Tenure Mainstream`, `High-Engagement Power Users`, `High-Friction Distress / Churn Risk`, `Loyal Low-Usage Casuals`)
   - `predicted_churn`: Discrete Dimension (`0`, `1`)
   - `churn_probability`: Continuous Number (Measure, formatted as Percentage)
   - `risk_category`: Dimension (`Low Risk`, `Medium Risk`, `High Risk`)

---

## 2. Tableau Calculated Fields

Create the following calculated fields in Tableau:

### Calculated Field 1: Total Customer Count
```tableau
COUNTD([CustomerID])
```

### Calculated Field 2: Total Revenue ($)
```tableau
SUM([Total Spend])
```

### Calculated Field 3: Average Spend per Customer
```tableau
AVG([Total Spend])
```

### Calculated Field 4: Churn Rate (%)
```tableau
AVG([Churn]) * 100
```

### Calculated Field 5: Churn Status Label
```tableau
IF [Churn] = 1 THEN "Churned" ELSE "Retained" END
```

### Calculated Field 6: High Risk Indicator
```tableau
IF [risk_category] = "High Risk" THEN 1 ELSE 0 END
```

### Calculated Field 7: Revenue at Risk ($)
```tableau
IF [risk_category] = "High Risk" THEN [Total Spend] ELSE 0 END
```

---

## 3. Dashboard 1 — Executive Overview

**Objective**: Provide senior leadership with enterprise KPIs, revenue performance, and high-level customer distributions.

### Visual Components:
1. **KPI Banner (8 Scorecards)**:
   - **Total Customers**: `COUNTD([CustomerID])` $\rightarrow$ **440,832**
   - **Total Customer Spend**: `SUM([Total Spend])` $\rightarrow$ **$278.44M**
   - **Average Total Spend**: `AVG([Total Spend])` $\rightarrow$ **$631.62**
   - **Average Tenure**: `AVG([Tenure])` $\rightarrow$ **31.3 Months**
   - **Average Usage Frequency**: `AVG([Usage Frequency])` $\rightarrow$ **15.8 Sessions/Mo**
   - **Average Support Calls**: `AVG([Support Calls])` $\rightarrow$ **3.6 Calls**
   - **Average Payment Delay**: `AVG([Payment Delay])` $\rightarrow$ **13.0 Days**
   - **Average Age**: `AVG([Age])` $\rightarrow$ **39.4 Years**

2. **Sheet 1.1: Revenue & Volume by Subscription Type**
   - *Rows*: `Subscription Type`
   - *Columns*: `SUM([Total Spend])`, `COUNTD([CustomerID])`
   - *Mark*: Horizontal Dual Bar Chart with `Churn Rate (%)` on Color.

3. **Sheet 1.2: Customer Churn & Volume by Contract Length**
   - *Rows*: `Contract Length`
   - *Columns*: `COUNTD([CustomerID])`
   - *Color*: `Churn Status Label` (Red = Churned, Green = Retained).
   - *Insight*: Immediately highlights 100% churn on Monthly contracts vs 46% on Annual/Quarterly.

4. **Sheet 1.3: Gender Distribution & Average Spend**
   - *Rows*: `Gender`
   - *Columns*: `COUNTD([CustomerID])` and `AVG([Total Spend])`

5. **Sheet 1.4: Age Group Distribution**
   - *Rows*: `Age_Group`
   - *Columns*: `COUNTD([CustomerID])`
   - *Tooltip*: Average spend, average tenure, churn rate.

---

## 4. Dashboard 2 — Customer Behavior

**Objective**: Deep-dive into behavioral mechanics, support friction, payment delinquency, and engagement patterns.

### Visual Components:
1. **Sheet 2.1: Usage Frequency vs Total Spend**
   - *Columns*: `Usage Frequency` (Binned or Continuous)
   - *Rows*: `AVG([Total Spend])`
   - *Color*: `Contract Length`
   - *Mark*: Scatter plot or trendline showing how usage volume correlates with total spend.

2. **Sheet 2.2: Tenure vs Total Spend**
   - *Columns*: `Tenure` (Months 1 to 60)
   - *Rows*: `AVG([Total Spend])`
   - *Detail*: `Subscription Type`
   - *Trend*: Illustrates lifetime spend accumulation across tenure cohorts.

3. **Sheet 2.3: Support Calls vs Payment Delay Friction Matrix**
   - *Columns*: `Payment Delay` (Days 0 to 30)
   - *Rows*: `Support Calls` (0 to 10)
   - *Color*: `AVG([Churn]) * 100` (Stepped Diverging Palette: Cool Blue $\rightarrow$ Neutral Yellow $\rightarrow$ Crimson Red)
   - *Insight*: Pinpoints the upper-right critical danger zone (Support Calls $\ge 5$, Delay $\ge 15$ days) where churn reaches 95-100%.

4. **Sheet 2.4: Usage Frequency by Subscription Type**
   - *Rows*: `Subscription Type`
   - *Columns*: `AVG([Usage Frequency])`
   - *Box Plot*: Spread of usage sessions across Basic, Standard, and Premium tiers.

5. **Sheet 2.5: Total Spend by Contract Length**
   - *Rows*: `Contract Length`
   - *Columns*: `AVG([Total Spend])`
   - *Annotation*: Monthly accounts average $550.62 vs $651.70 for Annual.

6. **Sheet 2.6: Demographic Age Distribution Curve**
   - *Columns*: `Age` (Histogram bin = 5 years)
   - *Rows*: `COUNTD([CustomerID])`
   - *Color*: `risk_category`

---

## 5. Dashboard 3 — Customer Segmentation & Churn Risk

**Objective**: Unveil unsupervised K-Means behavioral segments and operationalize machine learning risk scores for targeted retention.

### Visual Components:
1. **Sheet 3.1: Customer Distribution by K-Means Cluster**
   - *Marks*: Donut chart or Treemap sized by `COUNTD([CustomerID])`
   - *Dimension*: `cluster_name`
   - *Labels*: Cluster Name, Count, % of Base (27.0% Early-Tenure, 23.2% Power Users, 26.0% High-Friction Distress, 23.8% Casuals).

2. **Sheet 3.2: Cluster Behavioral Benchmark Spider/Bar Matrix**
   - *Rows*: `cluster_name`
   - *Columns*:
     - `AVG([Tenure])`
     - `AVG([Usage Frequency])`
     - `AVG([Support Calls])`
     - `AVG([Payment Delay])`
     - `AVG([Total Spend])`
   - *Marks*: Side-by-side grouped horizontal bars comparing cluster averages.

3. **Sheet 3.3: Churn Rate & Probability by Cluster**
   - *Rows*: `cluster_name`
   - *Columns*: `AVG([Churn]) * 100` and `AVG([churn_probability]) * 100`
   - *Mark*: Bullet Graph or Bar Chart with 99.74% churn highlighted for Cluster 2.

4. **Sheet 3.4: Cluster Profile Table**
   - Structured crosstab with columns:
     - Cluster ID & Name
     - Customer Count & Share (%)
     - Avg Tenure (Months)
     - Avg Usage Frequency
     - Avg Support Calls
     - Avg Payment Delay (Days)
     - Avg Total Spend ($)
     - Churn Rate (%)

5. **Sheet 3.5: High-Risk VIP Customer Action Table**
   - Filtered for: `risk_category = 'High Risk'` and `Total Spend >= 850`
   - Columns: `CustomerID`, `Age`, `Gender`, `Subscription Type`, `Contract Length`, `Total Spend`, `Support Calls`, `Payment Delay`, `churn_probability`
   - Interactive Sorting: Highest `Total Spend` descending.

---

## 6. Recommended Dashboard Interactivity & Filters

Configure Tableau Actions:
1. **Global Quick Filters**:
   - `Subscription Type` (Multi-select dropdown)
   - `Contract Length` (Multi-select dropdown)
   - `Gender` (Radio button)
   - `Age_Group` (Multi-select list)
   - `risk_category` (High / Medium / Low)
2. **Filter Action on Cluster**:
   - Clicking any cluster on Sheet 3.1 updates the entire dashboard to display that specific cluster's behavioral profile and high-risk customer list.
3. **URL Action / Alert**:
   - Link selected Customer IDs to customer support CRM or outreach tooling.
