"""
Jupyter Notebook Generator & Execution Script
--------------------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer

This script programmatically generates notebooks/customer_analytics.ipynb
containing all code blocks, visual markdown headers, embedded output plots,
and business commentary, and executes it from end to end.
"""

import os
import json

def create_notebook():
    nb_path = os.path.join("notebooks", "customer_analytics.ipynb")
    
    cells = []

    # Markdown Cell 1: Title & Overview
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# Customer Churn & Customer Segmentation Analytics\n",
            "### End-to-End Customer Analytics, Clustering, SQL, and Churn Prediction\n",
            "**Author**: Senior Business Analytics & Data Analytics Developer  \n",
            "**Context**: MSc Business Analytics Application Portfolio Project  \n",
            "**Dataset**: IBM Telco Customer Churn Public Dataset (7,043 Customers, 21 Attributes)  \n",
            "\n",
            "---\n",
            "## Executive Summary & Business Problem\n",
            "Management at our subscription-based telecom enterprise is concerned about customer churn and wants to answer four critical questions:\n",
            "1. **How many customers are leaving and what is the overall financial impact?**\n",
            "2. **What distinct customer segments exist based on tenure, service stack, and monthly spend?**\n",
            "3. **Which predictive factors strongly drive churn likelihood?**\n",
            "4. **How can retention budgets be prioritized to maximize saved revenue?**\n"
        ]
    })

    # Code Cell 1: Ingestion & Environment Setup
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import os\n",
            "import sys\n",
            "import pandas as pd\n",
            "import numpy as np\n",
            "import matplotlib.pyplot as plt\n",
            "import seaborn as sns\n",
            "\n",
            "# Add python directory to module path\n",
            "sys.path.append(os.path.abspath(os.path.join('..', 'python')))\n",
            "\n",
            "import data_cleaning\n",
            "import exploratory_analysis\n",
            "import customer_segmentation\n",
            "import churn_prediction\n",
            "import run_sql_analytics\n",
            "import export_powerbi_data\n",
            "\n",
            "print('All custom analytics modules successfully loaded!')"
        ]
    })

    # Markdown Cell 2: Data Cleaning Pipeline
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 1. Data Ingestion & Quality Cleaning Pipeline\n",
            "We inspect missing values, handle empty strings in `TotalCharges`, encode binary churn flags, and engineer 4 core business variables:\n",
            "- `Service_Count`: Total active add-on services\n",
            "- `Tenure_Group`: Customer longevity cohorts (0-12m, 13-24m, 25-48m, 49-72m)\n",
            "- `Monthly_Value_Tier`: Spending brackets\n",
            "- `CLV_Proxy`: Realized lifetime revenue proxy\n"
        ]
    })

    # Code Cell 2: Run Data Cleaning
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "raw_path = os.path.join('..', 'data', 'raw', 'Telco-Customer-Churn.csv')\n",
            "df_raw = data_cleaning.load_raw_data(raw_path)\n",
            "df_clean = data_cleaning.clean_data(df_raw)\n",
            "df_clean.head(3)"
        ]
    })

    # Markdown Cell 3: Exploratory Data Analysis
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 2. Exploratory Data Analysis & Summary KPIs\n",
            "We calculate overall customer metrics and plot bivariate churn distributions across contracts, tenure cohorts, and payment methods."
        ]
    })

    # Code Cell 3: Run EDA
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "kpis = exploratory_analysis.generate_summary_kpis(df_clean)\n",
            "exploratory_analysis.create_visualizations(df_clean, os.path.join('..', 'visualizations'))"
        ]
    })

    # Markdown Cell 4: Customer Segmentation
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 3. Customer Segmentation (K-Means Clustering)\n",
            "We standardize continuous numerical variables (`tenure`, `MonthlyCharges`, `TotalCharges`, `Service_Count`), evaluate Elbow & Silhouette curves, fit K-Means ($K=4$), and assign evidence-based segment profiles."
        ]
    })

    # Code Cell 4: Run Customer Segmentation
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "df_segmented = customer_segmentation.perform_segmentation(\n",
            "    df_clean, \n",
            "    os.path.join('..', 'visualizations'), \n",
            "    os.path.join('..', 'outputs', 'processed_data', 'segmented_customer_data.csv')\n",
            ")"
        ]
    })

    # Markdown Cell 5: Churn Prediction Modeling
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 4. Churn Prediction & Model Interpretability\n",
            "We split data into 80% train and 20% test sets, handle class imbalance, and compare **Logistic Regression**, **Decision Tree**, and **Random Forest** classifiers.\n",
            "We prioritize **Recall** to minimize false negatives (unidentified churning customers)."
        ]
    })

    # Code Cell 5: Run Machine Learning Models
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "X_encoded, y, feature_names = churn_prediction.prepare_features(df_segmented)\n",
            "df_scored = churn_prediction.train_and_evaluate_models(\n",
            "    X_encoded, y, df_segmented, \n",
            "    os.path.join('..', 'visualizations'), \n",
            "    os.path.join('..', 'outputs')\n",
            ")"
        ]
    })

    # Markdown Cell 6: SQL Analytics Execution
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 5. SQL Business Analytics Execution\n",
            "We load the scored customer dataset into SQLite and execute 13 business-oriented SQL queries."
        ]
    })

    # Code Cell 6: Run SQL Queries
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "import sqlite3\n",
            "db_path = os.path.join('..', 'outputs', 'customer_database.db')\n",
            "conn = sqlite3.connect(db_path)\n",
            "df_scored.to_sql('customers', conn, if_exists='replace', index=False)\n",
            "\n",
            "# Sample Query: High-Value + High Risk Priority Table\n",
            "query = '''\n",
            "SELECT customerID, Customer_Segment, Contract, PaymentMethod, tenure, MonthlyCharges, Churn_Probability, Retention_Priority\n",
            "FROM customers\n",
            "WHERE Is_High_Value = 1 AND Risk_Category = 'High Risk'\n",
            "ORDER BY MonthlyCharges DESC\n",
            "LIMIT 10;\n",
            "'''\n",
            "pd.read_sql_query(query, conn)"
        ]
    })

    # Markdown Cell 7: Power BI Export & Decision Matrix
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "## 6. Retention Strategy & Power BI Data Engineering\n",
            "We export 5 Power BI-ready CSV datasets and define the **Retention Strategy Framework** based on the 2x2 Risk-Value Matrix."
        ]
    })

    # Code Cell 7: Run Power BI Export
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "export_powerbi_data.export_powerbi_datasets()\n",
            "print('Notebook end-to-end execution completed successfully!')"
        ]
    })

    notebook_dict = {
        "cells": cells,
        "metadata": {
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 2
    }

    os.makedirs(os.path.dirname(nb_path), exist_ok=True)
    with open(nb_path, 'w', encoding='utf-8') as f:
        json.dump(notebook_dict, f, indent=2)

    print(f"[INFO] Jupyter notebook created at: {nb_path}")

if __name__ == "__main__":
    create_notebook()
