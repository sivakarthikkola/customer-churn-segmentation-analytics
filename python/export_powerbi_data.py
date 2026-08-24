"""
Power BI Data Engineering Module
--------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer

This script exports 5 clean, normalized, Power BI-ready CSV files to outputs/processed_data/
specifically structured for building Power BI visual dashboards:
1. powerbi_customer_overview.csv
2. powerbi_customer_segmentation.csv
3. powerbi_churn_retention.csv
4. powerbi_retention_prioritization.csv
5. powerbi_kpi_summary.csv
"""

import os
import pandas as pd
import numpy as np

def export_powerbi_datasets():
    input_path = os.path.join("outputs", "processed_data", "scored_customer_data.csv")
    output_dir = os.path.join("outputs", "processed_data")

    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Scored data missing at {input_path}")

    df = pd.read_csv(input_path)

    # 1. Customer Overview Dataset
    df_overview = df[[
        'customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents',
        'tenure', 'Tenure_Group', 'Contract', 'PaymentMethod', 'PaperlessBilling',
        'MonthlyCharges', 'TotalCharges', 'Churn', 'Churn_Numeric'
    ]].copy()
    df_overview.to_csv(os.path.join(output_dir, 'powerbi_customer_overview.csv'), index=False)

    # 2. Customer Segmentation Dataset
    df_segmentation = df[[
        'customerID', 'Customer_Segment', 'Cluster', 'tenure', 'MonthlyCharges',
        'TotalCharges', 'Service_Count', 'Monthly_Value_Tier', 'Churn', 'Churn_Numeric'
    ]].copy()
    df_segmentation.to_csv(os.path.join(output_dir, 'powerbi_customer_segmentation.csv'), index=False)

    # 3. Churn & Retention Dataset
    df_retention = df[[
        'customerID', 'Tenure_Group', 'Contract', 'InternetService', 'TechSupport',
        'OnlineSecurity', 'PaymentMethod', 'Churn', 'Churn_Numeric',
        'Churn_Probability', 'Risk_Category'
    ]].copy()
    df_retention.to_csv(os.path.join(output_dir, 'powerbi_churn_retention.csv'), index=False)

    # 4. Retention Prioritization Matrix Dataset
    df_priority = df[[
        'customerID', 'Customer_Segment', 'Contract', 'MonthlyCharges', 'TotalCharges',
        'Is_High_Value', 'Churn_Probability', 'Risk_Category', 'Retention_Priority',
        'Churn_Numeric'
    ]].copy()
    df_priority['Monthly_Revenue_At_Risk'] = np.where(df_priority['Risk_Category'] == 'High Risk', df_priority['MonthlyCharges'], 0.0)
    df_priority.to_csv(os.path.join(output_dir, 'powerbi_retention_prioritization.csv'), index=False)

    # 5. KPI Summary Table
    total_cust = len(df)
    churned_cust = df['Churn_Numeric'].sum()
    active_cust = total_cust - churned_cust
    churn_rate = (churned_cust / total_cust) * 100
    avg_rev = df['MonthlyCharges'].mean()
    total_rev = df['MonthlyCharges'].sum()
    at_risk_rev = df[df['Churn_Numeric'] == 1]['MonthlyCharges'].sum()

    kpi_df = pd.DataFrame([{
        'Total_Customers': total_cust,
        'Active_Customers': active_cust,
        'Churned_Customers': churned_cust,
        'Churn_Rate_Pct': round(churn_rate, 2),
        'Avg_Monthly_Revenue': round(avg_rev, 2),
        'Total_Monthly_Revenue': round(total_rev, 2),
        'Monthly_Revenue_Lost_To_Churn': round(at_risk_rev, 2)
    }])
    kpi_df.to_csv(os.path.join(output_dir, 'powerbi_kpi_summary.csv'), index=False)

    print(f"[INFO] 5 Power BI-ready CSV datasets exported successfully to {output_dir}/")

if __name__ == "__main__":
    export_powerbi_datasets()
