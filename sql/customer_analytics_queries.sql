-- ==============================================================================
-- Customer Churn & Segmentation Analytics - Relational SQL Analysis Suite
-- Dialect: SQLite / ANSI SQL compatible
-- Table: customers
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- 1. Executive Summary & Aggregate KPIs
-- ------------------------------------------------------------------------------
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


-- ------------------------------------------------------------------------------
-- 2. Subscription Type Performance & Economics
-- Evaluates customer volume, average spend, and churn rate across subscription tiers.
-- ------------------------------------------------------------------------------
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


-- ------------------------------------------------------------------------------
-- 3. Contract Length Vulnerability Analysis
-- Highlights why Monthly contracts experience drastic churn compared to Annual/Quarterly.
-- ------------------------------------------------------------------------------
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


-- ------------------------------------------------------------------------------
-- 4. Support Friction Breakpoint Analysis
-- Discovers the critical threshold where support escalations correlate with near 100% churn.
-- ------------------------------------------------------------------------------
SELECT
    "Support Calls",
    COUNT(*) AS customer_count,
    ROUND(AVG("Payment Delay"), 2) AS avg_payment_delay,
    ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
    ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
FROM customers
GROUP BY "Support Calls"
ORDER BY "Support Calls" ASC;


-- ------------------------------------------------------------------------------
-- 5. Payment Delay Tiers & Churn Risk
-- Segments payment delay into 5-day intervals to evaluate revenue collection friction.
-- ------------------------------------------------------------------------------
SELECT
    CASE 
        WHEN "Payment Delay" = 0 THEN '0 Days (On-Time)'
        WHEN "Payment Delay" <= 5 THEN '1-5 Days'
        WHEN "Payment Delay" <= 15 THEN '6-15 Days'
        WHEN "Payment Delay" <= 25 THEN '16-25 Days'
        ELSE '26-30 Days (Delinquent)'
    END AS delay_tier,
    COUNT(*) AS customer_count,
    ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
    ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
FROM customers
GROUP BY delay_tier
ORDER BY MIN("Payment Delay") ASC;


-- ------------------------------------------------------------------------------
-- 6. K-Means Customer Segmentation Profile
-- Core analytical table breaking down behavioral & financial averages across the 4 clusters.
-- ------------------------------------------------------------------------------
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


-- ------------------------------------------------------------------------------
-- 7. High-Value At-Risk Customer Identification
-- Identifies top tier spenders at immediate risk of churning (for targeted VIP retention).
-- ------------------------------------------------------------------------------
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
    "churn_probability",
    "risk_category"
FROM customers
WHERE "risk_category" = 'High Risk' AND "Total Spend" >= 850.0
ORDER BY "Total Spend" DESC, "churn_probability" DESC
LIMIT 20;


-- ------------------------------------------------------------------------------
-- 8. Demographic Breakdown: Age Group & Gender
-- Analyzes how demographic segments intersect with relationship length and churn.
-- ------------------------------------------------------------------------------
SELECT
    "Age_Group",
    "Gender",
    COUNT(*) AS customer_count,
    ROUND(AVG("Tenure"), 2) AS avg_tenure,
    ROUND(AVG("Total Spend"), 2) AS avg_total_spend,
    ROUND(AVG("Churn") * 100.0, 2) AS churn_rate_pct
FROM customers
GROUP BY "Age_Group", "Gender"
ORDER BY "Age_Group", "Gender";


-- ------------------------------------------------------------------------------
-- 9. Engineered Feature Validation
-- Evaluates the business validity of the composite scores across risk categories.
-- ------------------------------------------------------------------------------
SELECT
    "risk_category",
    COUNT(*) AS customer_count,
    ROUND(AVG("Spend_per_Tenure"), 2) AS avg_spend_per_tenure,
    ROUND(AVG("Usage_per_Tenure"), 2) AS avg_usage_per_tenure,
    ROUND(AVG("Support_Call_Rate"), 4) AS avg_support_call_rate,
    ROUND(AVG("Payment_Delay_Risk"), 4) AS avg_payment_delay_risk,
    ROUND(AVG("Engagement_Score"), 4) AS avg_engagement_score,
    ROUND(AVG("Customer_Value_Score"), 4) AS avg_customer_value_score
FROM customers
GROUP BY "risk_category"
ORDER BY avg_customer_value_score DESC;
