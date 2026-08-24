-- ==============================================================================
-- SQL BUSINESS ANALYTICS SCRIPT
-- Project: Customer Churn & Customer Segmentation Analytics
-- Database: SQLite / ANSI SQL Compatible
-- Table Analyzed: customers (loaded from outputs/processed_data/scored_customer_data.csv)
-- ==============================================================================

-- ------------------------------------------------------------------------------
-- QUERY 1: Executive KPI Overview (Total, Active, Churned Customers, Overall Churn Rate)
-- Business Purpose: Establishes overall macro-level customer health and attrition baseline.
-- ------------------------------------------------------------------------------
SELECT 
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn_Numeric = 0 THEN 1 ELSE 0 END) AS active_customers,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(CAST(SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) AS overall_churn_rate_pct,
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_revenue,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_revenue
FROM customers;

-- ------------------------------------------------------------------------------
-- QUERY 2: Churn Rate and Revenue Distribution by Customer Segment
-- Business Purpose: Evaluates performance across K-Means derived customer segments.
-- ------------------------------------------------------------------------------
SELECT 
    Customer_Segment,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(CAST(SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) AS segment_churn_rate_pct,
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_revenue,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_revenue,
    ROUND(SUM(CASE WHEN Churn_Numeric = 1 THEN MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_at_risk
FROM customers
GROUP BY Customer_Segment
ORDER BY segment_churn_rate_pct DESC;

-- ------------------------------------------------------------------------------
-- QUERY 3: Churn Rate by Contract Type
-- Business Purpose: Measures commitment level elasticity and risk across contract durations.
-- ------------------------------------------------------------------------------
SELECT 
    Contract,
    COUNT(*) AS customer_count,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_count,
    ROUND(CAST(SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- ------------------------------------------------------------------------------
-- QUERY 4: Churn Rate by Tenure Group Cohort
-- Business Purpose: Pinpoints critical attrition windows in the customer lifespan.
-- ------------------------------------------------------------------------------
SELECT 
    Tenure_Group,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(CAST(SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) AS tenure_churn_rate_pct,
    ROUND(AVG(tenure), 1) AS avg_tenure_months
FROM customers
GROUP BY Tenure_Group
ORDER BY tenure_churn_rate_pct DESC;

-- ------------------------------------------------------------------------------
-- QUERY 5: Revenue Contribution by Customer Segment & Value Tier
-- Business Purpose: Identifies where total recurring revenue is concentrated.
-- ------------------------------------------------------------------------------
SELECT 
    Customer_Segment,
    Monthly_Value_Tier,
    COUNT(*) AS customer_count,
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_charges,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges
FROM customers
GROUP BY Customer_Segment, Monthly_Value_Tier
ORDER BY total_monthly_charges DESC;

-- ------------------------------------------------------------------------------
-- QUERY 6: Average Customer Revenue & Lifetime Realized Value Proxy
-- Business Purpose: Benchmarks customer monetary value metrics by contract type.
-- ------------------------------------------------------------------------------
SELECT 
    Contract,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_revenue,
    ROUND(AVG(TotalCharges), 2) AS avg_total_realized_revenue,
    ROUND(AVG(CLV_Proxy), 2) AS avg_clv_proxy
FROM customers
GROUP BY Contract;

-- ------------------------------------------------------------------------------
-- QUERY 7: High-Value Customer Identification (Top 25% Monthly Charges)
-- Business Purpose: Isolates top revenue generating customers for VIP protection.
-- ------------------------------------------------------------------------------
SELECT 
    customerID,
    Customer_Segment,
    Contract,
    tenure,
    MonthlyCharges,
    TotalCharges,
    Churn
FROM customers
WHERE MonthlyCharges >= 89.85 -- Top 75th percentile monthly spending benchmark
ORDER BY MonthlyCharges DESC
LIMIT 20;

-- ------------------------------------------------------------------------------
-- QUERY 8: At-Risk Customer Identification (Predicted Churn Probability > 60%)
-- Business Purpose: Filters customers with high modeled likelihood of leaving.
-- ------------------------------------------------------------------------------
SELECT 
    customerID,
    Customer_Segment,
    Contract,
    tenure,
    MonthlyCharges,
    Churn_Probability,
    Risk_Category
FROM customers
WHERE Churn_Probability >= 0.60
ORDER BY Churn_Probability DESC
LIMIT 20;

-- ------------------------------------------------------------------------------
-- QUERY 9: High-Value + High Churn Risk (Tier 1 Priority Action Table)
-- Business Purpose: Identifies top financial risk targets (high monthly spend + high churn risk).
-- ------------------------------------------------------------------------------
SELECT 
    customerID,
    Customer_Segment,
    Contract,
    PaymentMethod,
    tenure,
    MonthlyCharges,
    Churn_Probability,
    Retention_Priority
FROM customers
WHERE Is_High_Value = 1 AND Risk_Category = 'High Risk'
ORDER BY MonthlyCharges DESC, Churn_Probability DESC;

-- ------------------------------------------------------------------------------
-- QUERY 10: Add-on Tech Support & Security Adoption Impact on Churn Rate
-- Business Purpose: Evaluates value-added service bundling as a retention mechanism.
-- ------------------------------------------------------------------------------
SELECT 
    InternetService,
    Has_TechSupport,
    Has_OnlineSecurity,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(CAST(SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) AS churn_rate_pct
FROM customers
WHERE InternetService != 'No'
GROUP BY InternetService, Has_TechSupport, Has_OnlineSecurity
ORDER BY churn_rate_pct DESC;

-- ------------------------------------------------------------------------------
-- QUERY 11: Payment Method Churn Risk Profile & Monthly Charges Lost
-- Business Purpose: Quantifies revenue loss associated with friction in payment methods.
-- ------------------------------------------------------------------------------
SELECT 
    PaymentMethod,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(CAST(SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(*) * 100, 2) AS churn_rate_pct,
    ROUND(SUM(CASE WHEN Churn_Numeric = 1 THEN MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_lost
FROM customers
GROUP BY PaymentMethod
ORDER BY monthly_revenue_lost DESC;

-- ------------------------------------------------------------------------------
-- QUERY 12: Tenure Cohort Revenue at Risk Breakdown
-- Business Purpose: Maps financial exposure across customer life cycle stages.
-- ------------------------------------------------------------------------------
SELECT 
    Tenure_Group,
    COUNT(*) AS total_customers,
    SUM(CASE WHEN Churn_Numeric = 1 THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(SUM(CASE WHEN Churn_Numeric = 1 THEN MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_at_risk,
    ROUND(SUM(CASE WHEN Churn_Numeric = 1 THEN TotalCharges ELSE 0 END), 2) AS total_historical_revenue_lost
FROM customers
GROUP BY Tenure_Group
ORDER BY monthly_revenue_at_risk DESC;

-- ------------------------------------------------------------------------------
-- QUERY 13: Retention Strategy Priority Allocation Matrix
-- Business Purpose: Summarizes retention budget allocation tiers and revenue impact.
-- ------------------------------------------------------------------------------
SELECT 
    Retention_Priority,
    COUNT(*) AS customer_count,
    ROUND(CAST(COUNT(*) AS FLOAT) / (SELECT COUNT(*) FROM customers) * 100, 2) AS pct_of_customer_base,
    ROUND(SUM(MonthlyCharges), 2) AS total_monthly_revenue,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_revenue,
    ROUND(AVG(Churn_Probability) * 100, 2) AS avg_model_churn_prob_pct
FROM customers
GROUP BY Retention_Priority
ORDER BY avg_model_churn_prob_pct DESC;
