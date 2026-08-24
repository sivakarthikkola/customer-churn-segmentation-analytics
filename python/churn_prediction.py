"""
Churn Prediction & Model Interpretability Module
------------------------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer

This module handles:
1. Dataset preparation, categorical encoding, and feature scaling.
2. Stratified train/test splitting (80/20).
3. Class imbalance handling via balanced class weighting.
4. Model training & comparison: Logistic Regression, Decision Tree, Random Forest.
5. Rigorous evaluation using Accuracy, Precision, Recall, F1-Score, and ROC-AUC.
6. Model interpretability via Logistic Regression Odds Ratios and Random Forest Feature Importance.
7. Export of scored customer probabilities and evaluation metrics.
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve
)

sns.set_theme(style="whitegrid")
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['figure.dpi'] = 300

def load_segmented_data(file_path: str) -> pd.DataFrame:
    """Loads segmented customer dataset."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Segmented data file missing at {file_path}. Run customer_segmentation.py first.")
    df = pd.read_csv(file_path)
    print(f"[INFO] Loaded segmented dataset for modeling. Shape: {df.shape}")
    return df

def prepare_features(df: pd.DataFrame):
    """Encodes categorical variables and splits features/target."""
    feature_cols = [
        'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure',
        'PhoneService', 'MultipleLines', 'InternetService', 'OnlineSecurity',
        'OnlineBackup', 'DeviceProtection', 'TechSupport', 'StreamingTV',
        'StreamingMovies', 'Contract', 'PaperlessBilling', 'PaymentMethod',
        'MonthlyCharges', 'TotalCharges', 'Service_Count', 'Customer_Segment'
    ]

    X_raw = df[feature_cols].copy()
    y = df['Churn_Numeric'].copy()

    # One-hot encode categorical features
    X_encoded = pd.get_dummies(X_raw, drop_first=True)
    feature_names = X_encoded.columns.tolist()

    print(f"[INFO] Prepared {X_encoded.shape[1]} features after one-hot encoding.")
    return X_encoded, y, feature_names

def train_and_evaluate_models(X_encoded: pd.DataFrame, y: pd.Series, df_full: pd.DataFrame, viz_dir: str, outputs_dir: str):
    """Trains and compares 3 models: Logistic Regression, Decision Tree, Random Forest."""
    X_train, X_test, y_train, y_test = train_test_split(
        X_encoded, y, test_size=0.20, random_state=42, stratify=y
    )

    # Scale continuous numerical features
    num_cols = ['tenure', 'MonthlyCharges', 'TotalCharges', 'Service_Count']
    scaler = StandardScaler()
    
    X_train_scaled = X_train.copy()
    X_test_scaled = X_test.copy()
    
    X_train_scaled[num_cols] = scaler.fit_transform(X_train[num_cols])
    X_test_scaled[num_cols] = scaler.transform(X_test[num_cols])

    models = {
        'Logistic Regression': LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42),
        'Decision Tree': DecisionTreeClassifier(class_weight='balanced', max_depth=5, random_state=42),
        'Random Forest': RandomForestClassifier(class_weight='balanced', n_estimators=100, max_depth=8, random_state=42)
    }

    results = []
    trained_models = {}
    probs = {}

    for name, model in models.items():
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        y_prob = model.predict_proba(X_test_scaled)[:, 1]

        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred)
        rec = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        auc = roc_auc_score(y_test, y_prob)

        results.append({
            'Model': name,
            'Accuracy': round(acc, 4),
            'Precision': round(prec, 4),
            'Recall (Priority)': round(rec, 4),
            'F1-Score': round(f1, 4),
            'ROC-AUC': round(auc, 4)
        })

        trained_models[name] = model
        probs[name] = y_prob

    results_df = pd.DataFrame(results)
    print("\n==================================================")
    print("CHURN PREDICTION MODEL PERFORMANCE EVALUATION")
    print("==================================================")
    print(results_df.to_string(index=False))
    print("==================================================")

    # Save model evaluation summary CSV
    perf_path = os.path.join(outputs_dir, "model_results", "model_performance.csv")
    os.makedirs(os.path.dirname(perf_path), exist_ok=True)
    results_df.to_csv(perf_path, index=False)
    print(f"[INFO] Model performance metrics saved to: {perf_path}")

    # Plot Confusion Matrix for Logistic Regression & Random Forest
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    lr_cm = confusion_matrix(y_test, trained_models['Logistic Regression'].predict(X_test_scaled))
    rf_cm = confusion_matrix(y_test, trained_models['Random Forest'].predict(X_test_scaled))

    sns.heatmap(lr_cm, annot=True, fmt='d', cmap='Blues', ax=axes[0], cbar=False)
    axes[0].set_title('Logistic Regression Confusion Matrix', fontsize=13, fontweight='bold')
    axes[0].set_xlabel('Predicted Label')
    axes[0].set_ylabel('True Label')
    axes[0].set_xticklabels(['Retained', 'Churned'])
    axes[0].set_yticklabels(['Retained', 'Churned'])

    sns.heatmap(rf_cm, annot=True, fmt='d', cmap='Greens', ax=axes[1], cbar=False)
    axes[1].set_title('Random Forest Confusion Matrix', fontsize=13, fontweight='bold')
    axes[1].set_xlabel('Predicted Label')
    axes[1].set_ylabel('True Label')
    axes[1].set_xticklabels(['Retained', 'Churned'])
    axes[1].set_yticklabels(['Retained', 'Churned'])

    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'confusion_matrix.png'), bbox_inches='tight')
    plt.close()

    # Plot ROC Curves
    plt.figure(figsize=(8, 6))
    for name in models.keys():
        fpr, tpr, _ = roc_curve(y_test, probs[name])
        plt.plot(fpr, tpr, label=f"{name} (AUC = {results_df[results_df['Model'] == name]['ROC-AUC'].values[0]:.3f})", linewidth=2)

    plt.plot([0, 1], [0, 1], 'k--', label='Random Chance Baseline')
    plt.title('ROC Curve Comparison - Churn Prediction', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('False Positive Rate (1 - Specificity)', fontsize=12)
    plt.ylabel('True Positive Rate (Recall)', fontsize=12)
    plt.legend(loc='lower right')
    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'roc_curve.png'), bbox_inches='tight')
    plt.close()

    # Model Interpretability: Logistic Regression Odds Ratios & Coefficients
    lr_model = trained_models['Logistic Regression']
    coef_df = pd.DataFrame({
        'Feature': X_encoded.columns,
        'Coefficient': lr_model.coef_[0],
        'Odds_Ratio': np.exp(lr_model.coef_[0])
    }).sort_values(by='Coefficient', ascending=False)

    print("\n==================================================")
    print("TOP FACTORS ASSOCIATED WITH HIGHER CHURN (ODDS RATIO > 1)")
    print("==================================================")
    print(coef_df.head(7).round(3).to_string(index=False))

    print("\n==================================================")
    print("TOP FACTORS ASSOCIATED WITH RETENTION (ODDS RATIO < 1)")
    print("==================================================")
    print(coef_df.tail(7).round(3).to_string(index=False))
    print("==================================================")

    # Plot Top 10 Feature Importances (Random Forest)
    rf_model = trained_models['Random Forest']
    importances = pd.DataFrame({
        'Feature': X_encoded.columns,
        'Importance': rf_model.feature_importances_
    }).sort_values(by='Importance', ascending=False)

    plt.figure(figsize=(10, 6))
    ax = sns.barplot(x='Importance', y='Feature', data=importances.head(10), palette='Blues_r', hue='Feature', legend=False)
    plt.title('Top 10 Feature Importances (Random Forest Classifier)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Relative Feature Importance', fontsize=12)
    plt.ylabel('Feature', fontsize=12)
    plt.tight_layout()
    plt.savefig(os.path.join(viz_dir, 'feature_importance.png'), bbox_inches='tight')
    plt.close()

    # Save feature importances and coefficients CSVs
    importances.round(4).to_csv(os.path.join(outputs_dir, "model_results", "feature_importance.csv"), index=False)
    coef_df.round(4).to_csv(os.path.join(outputs_dir, "model_results", "logistic_regression_coefficients.csv"), index=False)

    # Score full dataset with Logistic Regression Churn Probabilities & Risk Tiers
    # Re-scale full dataset features
    X_full_scaled = X_encoded.copy()
    X_full_scaled[num_cols] = scaler.transform(X_encoded[num_cols])

    df_scored = df_full.copy()
    df_scored['Churn_Probability'] = np.round(lr_model.predict_proba(X_full_scaled)[:, 1], 4)
    
    # Categorize Risk Category based on probability thresholds
    risk_bins = [-0.01, 0.35, 0.65, 1.00]
    risk_labels = ['Low Risk', 'Medium Risk', 'High Risk']
    df_scored['Risk_Category'] = pd.cut(df_scored['Churn_Probability'], bins=risk_bins, labels=risk_labels)

    # Priority Matrix Tier:
    # High Value defined as TotalCharges >= median TotalCharges or MonthlyCharges >= median
    median_val = df_scored['MonthlyCharges'].median()
    df_scored['Is_High_Value'] = df_scored['MonthlyCharges'] >= median_val

    def assign_retention_priority(row):
        is_hv = row['Is_High_Value']
        risk = str(row['Risk_Category'])

        if is_hv and risk == 'High Risk':
            return 'Tier 1 - Urgent VIP Retention'
        elif is_hv and risk in ['Medium Risk', 'Low Risk']:
            return 'Tier 2 - High-Value Loyalty & Upsell'
        elif not is_hv and risk == 'High Risk':
            return 'Tier 3 - Low-Cost Automated Nudge'
        else:
            return 'Tier 4 - Standard Engagement'

    df_scored['Retention_Priority'] = df_scored.apply(assign_retention_priority, axis=1)

    scored_path = os.path.join(outputs_dir, "processed_data", "scored_customer_data.csv")
    os.makedirs(os.path.dirname(scored_path), exist_ok=True)
    df_scored.to_csv(scored_path, index=False)
    print(f"[INFO] Full scored customer dataset with probabilities & retention tiers saved to: {scored_path}")

    return df_scored

def run_pipeline():
    segmented_path = os.path.join("outputs", "processed_data", "segmented_customer_data.csv")
    viz_dir = "visualizations"
    outputs_dir = "outputs"

    df = load_segmented_data(segmented_path)
    X_encoded, y, feature_names = prepare_features(df)
    df_scored = train_and_evaluate_models(X_encoded, y, df, viz_dir, outputs_dir)
    return df_scored

if __name__ == "__main__":
    run_pipeline()
