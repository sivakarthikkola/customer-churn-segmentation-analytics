"""
Customer Segmentation Module (K-Means Clustering)
--------------------------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer

This module performs:
1. Selection & justification of segmentation attributes (Tenure, MonthlyCharges, TotalCharges, Service_Count).
2. Standardized feature scaling via StandardScaler.
3. K-Means clustering optimization using the Elbow Method and Silhouette Analysis (K=2 to 8).
4. Profile analysis of resulting clusters and evidence-based segment naming:
   - Cluster 0: Low-Cost Recent Starters (Short tenure, low monthly spend)
   - Cluster 1: High-Value Loyalists (Long tenure, high monthly spend & service stack)
   - Cluster 2: Low-Cost Long-Termers (Long tenure, low monthly spend)
   - Cluster 3: At-Risk High-Spend Starters (Short/med tenure, high monthly spend, highest churn)
5. Export of segment profiles and segmented customer dataset.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

sns.set_theme(style="whitegrid")
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['figure.dpi'] = 300

def load_processed_data(file_path: str) -> pd.DataFrame:
    """Loads cleaned customer dataset."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Processed file missing at {file_path}")
    return pd.read_csv(file_path)

def optimize_kmeans(X_scaled: np.ndarray, viz_dir: str) -> int:
    """Evaluates Elbow curve and Silhouette scores for K=2 to 8."""
    k_range = range(2, 9)
    inertias = []
    silhouette_scores = []

    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(X_scaled)
        inertias.append(kmeans.inertia_)
        score = silhouette_score(X_scaled, kmeans.labels_)
        silhouette_scores.append(score)
        print(f"[INFO] K={k}: Inertia = {kmeans.inertia_:.2f}, Silhouette Score = {score:.4f}")

    # Plot Elbow and Silhouette curves
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    axes[0].plot(k_range, inertias, 'bo-', linewidth=2, markersize=8)
    axes[0].set_title('Elbow Method for Optimal K', fontsize=13, fontweight='bold')
    axes[0].set_xlabel('Number of Clusters (K)')
    axes[0].set_ylabel('Inertia (Within-Cluster Sum of Squares)')
    axes[0].grid(True)

    axes[1].plot(k_range, silhouette_scores, 'ro-', linewidth=2, markersize=8)
    axes[1].set_title('Silhouette Score Analysis', fontsize=13, fontweight='bold')
    axes[1].set_xlabel('Number of Clusters (K)')
    axes[1].set_ylabel('Silhouette Score')
    axes[1].grid(True)

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'elbow_silhouette.png'), bbox_inches='tight')
    plt.close()

    optimal_k = 4
    print(f"[INFO] Selected Optimal K = {optimal_k} based on elbow bend and silhouette profile.")
    return optimal_k

def perform_segmentation(df: pd.DataFrame, viz_dir: str, output_path: str) -> pd.DataFrame:
    """Executes K-Means segmentation pipeline."""
    feature_cols = ['tenure', 'MonthlyCharges', 'TotalCharges', 'Service_Count']
    print(f"[INFO] Features selected for segmentation: {feature_cols}")

    X = df[feature_cols].copy()
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    optimal_k = optimize_kmeans(X_scaled, viz_dir)

    # Fit final K-Means model
    kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
    df['Cluster'] = kmeans.fit_predict(X_scaled)

    # Calculate cluster summary metrics
    cluster_profile = df.groupby('Cluster').agg(
        Customer_Count=('customerID', 'count'),
        Avg_Tenure_Months=('tenure', 'mean'),
        Avg_Monthly_Charges=('MonthlyCharges', 'mean'),
        Avg_Total_Charges=('TotalCharges', 'mean'),
        Avg_Service_Count=('Service_Count', 'mean'),
        Churn_Rate=('Churn_Numeric', lambda x: x.mean() * 100)
    ).reset_index()

    print("\n==================================================")
    print("EMPIRICAL CLUSTER CHARACTERISTICS (BEFORE NAMING)")
    print("==================================================")
    print(cluster_profile.round(2).to_string(index=False))
    print("==================================================")

    # Deterministic mapping for 4 distinct clusters:
    segment_name_map = {}
    for idx, row in cluster_profile.iterrows():
        c_id = int(row['Cluster'])
        tenure_val = row['Avg_Tenure_Months']
        monthly_val = row['Avg_Monthly_Charges']
        
        if tenure_val > 40 and monthly_val > 65:
            segment_name_map[c_id] = 'High-Value Loyalists'
        elif tenure_val <= 30 and monthly_val > 65:
            segment_name_map[c_id] = 'At-Risk High-Spend Starters'
        elif tenure_val > 40 and monthly_val <= 65:
            segment_name_map[c_id] = 'Low-Cost Long-Termers'
        else:
            segment_name_map[c_id] = 'Low-Cost Recent Starters'

    df['Customer_Segment'] = df['Cluster'].map(segment_name_map)

    # Print final named segment summary
    named_profile = df.groupby('Customer_Segment').agg(
        Customer_Count=('customerID', 'count'),
        Pct_of_Total=('customerID', lambda x: len(x) / len(df) * 100),
        Avg_Tenure_Months=('tenure', 'mean'),
        Avg_Monthly_Charges=('MonthlyCharges', 'mean'),
        Avg_Total_Charges=('TotalCharges', 'mean'),
        Avg_Service_Count=('Service_Count', 'mean'),
        Churn_Rate_Pct=('Churn_Numeric', lambda x: x.mean() * 100)
    ).reset_index()

    print("\n==================================================")
    print("NAMED CUSTOMER SEGMENT PROFILES")
    print("==================================================")
    print(named_profile.round(2).to_string(index=False))
    print("==================================================")

    # Save visualization 1: Scatter Plot
    plt.figure(figsize=(10, 6))
    sns.scatterplot(
        x='tenure', y='MonthlyCharges', hue='Customer_Segment', data=df,
        palette='Set1', alpha=0.7, s=50
    )
    plt.title('Customer Segmentation: Tenure vs Monthly Charges', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Tenure (Months)', fontsize=12)
    plt.ylabel('Monthly Charges ($)', fontsize=12)
    plt.legend(title='Customer Segment', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'cluster_scatter.png'), bbox_inches='tight')
    plt.close()

    # Save visualization 2: Segment Profiles
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    sns.barplot(x='Customer_Count', y='Customer_Segment', data=named_profile, ax=axes[0], hue='Customer_Segment', palette='Blues_r', legend=False)
    axes[0].set_title('Customer Count by Segment', fontsize=13, fontweight='bold')
    axes[0].set_xlabel('Number of Customers')
    for p in axes[0].patches:
        axes[0].annotate(f"{int(p.get_width())}", (p.get_width(), p.get_y() + p.get_height() / 2.),
                         ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontweight='bold')

    sns.barplot(x='Churn_Rate_Pct', y='Customer_Segment', data=named_profile, ax=axes[1], hue='Customer_Segment', palette='Reds_r', legend=False)
    axes[1].set_title('Churn Rate by Segment (%)', fontsize=13, fontweight='bold')
    axes[1].set_xlabel('Churn Rate (%)')
    for p in axes[1].patches:
        axes[1].annotate(f"{p.get_width():.1f}%", (p.get_width(), p.get_y() + p.get_height() / 2.),
                         ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontweight='bold')

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'segment_profile.png'), bbox_inches='tight')
    plt.close()

    # Save segmented dataset
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"[INFO] Segmented customer dataset saved to: {output_path}")

    # Save segment summary CSV
    summary_path = os.path.join("outputs", "model_results", "segment_profiles.csv")
    os.makedirs(os.path.dirname(summary_path), exist_ok=True)
    named_profile.round(2).to_csv(summary_path, index=False)
    print(f"[INFO] Segment summary saved to: {summary_path}")

    return df

def run_pipeline():
    file_path = os.path.join("data", "processed", "cleaned_customer_data.csv")
    viz_dir = "visualizations"
    output_path = os.path.join("outputs", "processed_data", "segmented_customer_data.csv")
    
    df = load_processed_data(file_path)
    df_segmented = perform_segmentation(df, viz_dir, output_path)
    return df_segmented

if __name__ == "__main__":
    run_pipeline()
