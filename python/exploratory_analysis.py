"""
Exploratory Data Analysis (EDA) Module
--------------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer

This module performs:
1. Descriptive statistical analysis of customer demographics, tenure, and services.
2. Calculation of key business KPIs (Overall Churn Rate, Active/Churned counts, Revenue at risk).
3. Bivariate churn rate breakdowns across contracts, services, tenure cohorts, and payment methods.
4. Generation and export of publication-grade visual charts saved to visualizations/.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set global visual aesthetics
sns.set_theme(style="whitegrid")
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 300

def load_data(processed_path: str) -> pd.DataFrame:
    """Loads processed customer dataset."""
    if not os.path.exists(processed_path):
        raise FileNotFoundError(f"Processed file not found at {processed_path}. Run data_cleaning.py first.")
    df = pd.read_csv(processed_path)
    print(f"[INFO] Loaded cleaned dataset for EDA. Shape: {df.shape}")
    return df

def generate_summary_kpis(df: pd.DataFrame) -> dict:
    """Calculates overall business KPIs."""
    total_cust = len(df)
    churned_cust = df['Churn_Numeric'].sum()
    active_cust = total_cust - churned_cust
    churn_rate = (churned_cust / total_cust) * 100
    avg_monthly_rev = df['MonthlyCharges'].mean()
    total_monthly_rev = df['MonthlyCharges'].sum()
    monthly_rev_at_risk = df[df['Churn_Numeric'] == 1]['MonthlyCharges'].sum()

    kpis = {
        "Total Customers": total_cust,
        "Active Customers": active_cust,
        "Churned Customers": churned_cust,
        "Overall Churn Rate (%)": round(churn_rate, 2),
        "Average Monthly Revenue ($)": round(avg_monthly_rev, 2),
        "Total Monthly Revenue ($)": round(total_monthly_rev, 2),
        "Monthly Revenue Lost to Churn ($)": round(monthly_rev_at_risk, 2)
    }

    print("==================================================")
    print("EXECUTIVE BUSINESS SUMMARY KPIs")
    print("==================================================")
    for key, val in kpis.items():
        print(f"{key}: {val}")
    print("==================================================")
    return kpis

def create_visualizations(df: pd.DataFrame, viz_dir: str):
    """Generates and saves visual charts."""
    os.makedirs(viz_dir, exist_ok=True)

    # 1. Churn Distribution Pie & Bar Chart
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    churn_counts = df['Churn'].value_counts()
    colors = ['#2b5c8f', '#d9534f']
    
    axes[0].pie(churn_counts, labels=churn_counts.index, autopct='%1.1f%%', startangle=90, colors=colors, explode=(0, 0.08))
    axes[0].set_title('Overall Customer Churn Distribution', fontsize=13, fontweight='bold')

    sns.barplot(x=churn_counts.index, y=churn_counts.values, ax=axes[1], hue=churn_counts.index, palette=colors, legend=False)
    axes[1].set_title('Customer Count by Churn Status', fontsize=13, fontweight='bold')
    axes[1].set_ylabel('Number of Customers')
    for p in axes[1].patches:
        axes[1].annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height()),
                         ha='center', va='center', xytext=(0, 5), textcoords='offset points', fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'churn_distribution.png'), bbox_inches='tight')
    plt.close()

    # 2. Churn Rate by Contract Type
    plt.figure(figsize=(8, 5))
    contract_churn = df.groupby('Contract')['Churn_Numeric'].agg(['count', 'mean']).reset_index()
    contract_churn['Churn_Rate'] = contract_churn['mean'] * 100

    ax = sns.barplot(x='Contract', y='Churn_Rate', data=contract_churn, hue='Contract', palette='Blues_r', legend=False)
    plt.title('Churn Rate by Contract Type (%)', fontsize=14, fontweight='bold', pad=15)
    plt.ylabel('Churn Rate (%)', fontsize=12)
    plt.xlabel('Contract Duration', fontsize=12)
    plt.ylim(0, 50)

    for p in ax.patches:
        height = p.get_height()
        ax.annotate(f"{height:.1f}%", (p.get_x() + p.get_width() / 2., height),
                    ha='center', va='bottom', xytext=(0, 3), textcoords='offset points', fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'churn_by_contract.png'), bbox_inches='tight')
    plt.close()

    # 3. Churn Rate by Tenure Group
    plt.figure(figsize=(9, 5))
    tenure_churn = df.groupby('Tenure_Group', observed=False)['Churn_Numeric'].agg(['count', 'mean']).reset_index()
    tenure_churn['Churn_Rate'] = tenure_churn['mean'] * 100

    ax = sns.barplot(x='Tenure_Group', y='Churn_Rate', data=tenure_churn, hue='Tenure_Group', palette='Reds_r', legend=False)
    plt.title('Churn Rate by Tenure Cohort (%)', fontsize=14, fontweight='bold', pad=15)
    plt.ylabel('Churn Rate (%)', fontsize=12)
    plt.xlabel('Customer Tenure Group', fontsize=12)
    plt.ylim(0, 60)

    for p in ax.patches:
        height = p.get_height()
        ax.annotate(f"{height:.1f}%", (p.get_x() + p.get_width() / 2., height),
                    ha='center', va='bottom', xytext=(0, 3), textcoords='offset points', fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'churn_by_tenure_group.png'), bbox_inches='tight')
    plt.close()

    # 4. Churn by Internet Service Type & Tech Support
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    internet_churn = df.groupby('InternetService')['Churn_Numeric'].mean().reset_index()
    internet_churn['Churn_Rate'] = internet_churn['Churn_Numeric'] * 100
    sns.barplot(x='InternetService', y='Churn_Rate', data=internet_churn, ax=axes[0], hue='InternetService', palette='viridis', legend=False)
    axes[0].set_title('Churn Rate by Internet Service Type (%)', fontsize=13, fontweight='bold')
    axes[0].set_ylabel('Churn Rate (%)')
    for p in axes[0].patches:
        axes[0].annotate(f"{p.get_height():.1f}%", (p.get_x() + p.get_width() / 2., p.get_height()),
                         ha='center', va='bottom', xytext=(0, 3), textcoords='offset points', fontweight='bold')

    tech_churn = df.groupby('TechSupport')['Churn_Numeric'].mean().reset_index()
    tech_churn['Churn_Rate'] = tech_churn['Churn_Numeric'] * 100
    sns.barplot(x='TechSupport', y='Churn_Rate', data=tech_churn, ax=axes[1], hue='TechSupport', palette='flare', legend=False)
    axes[1].set_title('Churn Rate by Tech Support Subscription (%)', fontsize=13, fontweight='bold')
    axes[1].set_ylabel('Churn Rate (%)')
    for p in axes[1].patches:
        axes[1].annotate(f"{p.get_height():.1f}%", (p.get_x() + p.get_width() / 2., p.get_height()),
                         ha='center', va='bottom', xytext=(0, 3), textcoords='offset points', fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'churn_by_service_stack.png'), bbox_inches='tight')
    plt.close()

    # 5. Monthly Charges Distribution: Churned vs Active
    plt.figure(figsize=(10, 5))
    sns.kdeplot(df[df['Churn'] == 'No']['MonthlyCharges'], fill=True, color='#2b5c8f', label='Active Customers (No Churn)')
    sns.kdeplot(df[df['Churn'] == 'Yes']['MonthlyCharges'], fill=True, color='#d9534f', label='Churned Customers (Churn)')
    plt.title('Monthly Charges Density Distribution by Churn Status', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Monthly Charges ($)', fontsize=12)
    plt.ylabel('Density', fontsize=12)
    plt.legend(title='Customer Status')
    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'charges_density_by_churn.png'), bbox_inches='tight')
    plt.close()

    # 6. Payment Method Churn Risk Profile
    plt.figure(figsize=(10, 5))
    pay_churn = df.groupby('PaymentMethod')['Churn_Numeric'].mean().reset_index()
    pay_churn['Churn_Rate'] = pay_churn['Churn_Numeric'] * 100
    pay_churn = pay_churn.sort_values(by='Churn_Rate', ascending=False)

    ax = sns.barplot(x='Churn_Rate', y='PaymentMethod', data=pay_churn, hue='PaymentMethod', palette='YlOrRd_r', legend=False)
    plt.title('Churn Rate by Payment Method (%)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Churn Rate (%)', fontsize=12)
    plt.ylabel('Payment Method', fontsize=12)
    
    for p in ax.patches:
        width = p.get_width()
        ax.annotate(f"{width:.1f}%", (width, p.get_y() + p.get_height() / 2.),
                    ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'payment_method_churn.png'), bbox_inches='tight')
    plt.close()

    print(f"[INFO] 6 EDA visualizations saved successfully to {viz_dir}/")

def run_pipeline():
    processed_path = os.path.join("data", "processed", "cleaned_customer_data.csv")
    viz_dir = "visualizations"
    df = load_data(processed_path)
    kpis = generate_summary_kpis(df)
    create_visualizations(df, viz_dir)
    return kpis

if __name__ == "__main__":
    run_pipeline()
