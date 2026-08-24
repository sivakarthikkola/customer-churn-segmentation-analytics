"""
Data Cleaning & Feature Engineering Module
-------------------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer
Dataset: IBM Telco Customer Churn Dataset (7,043 rows, 21 initial columns)

This module handles:
1. Raw dataset ingestion & validation
2. Data quality checks (duplicates, nulls, invalid spaces in TotalCharges)
3. Data type coercion & missing value handling
4. Feature engineering (Service_Count, Tenure_Group, Monthly_Value_Tier, Churn_Numeric, CLV_Proxy)
5. Export of standardized clean dataset to data/processed/cleaned_customer_data.csv
"""

import os
import pandas as pd
import numpy as np

def load_raw_data(raw_path: str) -> pd.DataFrame:
    """Loads raw dataset from local directory."""
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw data file not found at: {raw_path}")
    df = pd.read_csv(raw_path)
    print(f"[INFO] Raw dataset successfully loaded. Initial Shape: {df.shape}")
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Performs rigorous data cleaning, validation, and feature engineering."""
    df_clean = df.copy()

    # 1. Check for duplicates
    initial_len = len(df_clean)
    df_clean = df_clean.drop_duplicates(subset=['customerID'])
    duplicates_removed = initial_len - len(df_clean)
    print(f"[INFO] Duplicate Customer IDs check: {duplicates_removed} duplicates found and removed.")

    # 2. Fix TotalCharges formatting (coercing whitespace to NaN)
    # Note: 11 rows in the IBM dataset have empty string ' ' for TotalCharges where tenure == 0
    df_clean['TotalCharges'] = pd.to_numeric(df_clean['TotalCharges'].astype(str).str.strip(), errors='coerce')
    
    # Impute missing TotalCharges for 0-tenure new customers as 0.0 or tenure * MonthlyCharges
    null_total_charges = df_clean['TotalCharges'].isnull().sum()
    print(f"[INFO] Invalid/blank TotalCharges found: {null_total_charges} rows.")
    df_clean['TotalCharges'] = df_clean['TotalCharges'].fillna(df_clean['tenure'] * df_clean['MonthlyCharges'])

    # 3. Target Variable Encoding (Churn -> Churn_Numeric)
    df_clean['Churn_Numeric'] = df_clean['Churn'].apply(lambda x: 1 if str(x).strip().lower() == 'yes' else 0)

    # 4. Feature Engineering: Service Count
    service_cols = [
        'PhoneService', 'MultipleLines', 'OnlineSecurity', 'OnlineBackup',
        'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies'
    ]
    
    def count_active_services(row):
        count = 0
        for col in service_cols:
            val = str(row[col]).strip()
            if val == 'Yes':
                count += 1
        return count

    df_clean['Service_Count'] = df_clean.apply(count_active_services, axis=1)

    # 5. Feature Engineering: Tenure Cohorts (Tenure_Group)
    bins = [-1, 12, 24, 48, 72]
    labels = ['0-12 Months', '13-24 Months', '25-48 Months', '49-72 Months']
    df_clean['Tenure_Group'] = pd.cut(df_clean['tenure'], bins=bins, labels=labels)

    # 6. Feature Engineering: Monthly Spending Tier
    spend_bins = [-1, 35, 75, np.inf]
    spend_labels = ['Low Spending (<$35)', 'Medium Spending ($35-$75)', 'High Spending (>$75)']
    df_clean['Monthly_Value_Tier'] = pd.cut(df_clean['MonthlyCharges'], bins=spend_bins, labels=spend_labels)

    # 7. Feature Engineering: Customer Lifetime Revenue Proxy (CLV_Proxy)
    # Using realized historical revenue (TotalCharges) plus tenure-based expectation
    df_clean['CLV_Proxy'] = np.where(df_clean['TotalCharges'] > 0, df_clean['TotalCharges'], df_clean['MonthlyCharges'])

    # 8. Service Stack Complexity Categorization
    df_clean['Has_Internet'] = df_clean['InternetService'].apply(lambda x: 0 if x == 'No' else 1)
    df_clean['Has_TechSupport'] = df_clean['TechSupport'].apply(lambda x: 1 if x == 'Yes' else 0)
    df_clean['Has_OnlineSecurity'] = df_clean['OnlineSecurity'].apply(lambda x: 1 if x == 'Yes' else 0)

    print(f"[INFO] Data cleaning complete. Final Cleaned Shape: {df_clean.shape}")
    return df_clean

def save_processed_data(df: pd.DataFrame, output_path: str):
    """Saves cleaned dataset to CSV."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"[INFO] Cleaned dataset saved to: {output_path}")

def run_pipeline():
    raw_path = os.path.join("data", "raw", "Telco-Customer-Churn.csv")
    output_path = os.path.join("data", "processed", "cleaned_customer_data.csv")
    
    df_raw = load_raw_data(raw_path)
    df_clean = clean_data(df_raw)
    save_processed_data(df_clean, output_path)
    return df_clean

if __name__ == "__main__":
    run_pipeline()
