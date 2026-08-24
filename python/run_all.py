"""
Master Pipeline Execution & Quality Verification Runner
-------------------------------------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer
"""

import os
import sys

def run_full_pipeline():
    print("==================================================")
    print("STARTING FULL END-TO-END PIPELINE EXECUTION")
    print("==================================================")

    # 1. Data Cleaning
    print("\n[STEP 1/6] Running Data Cleaning Pipeline...")
    import data_cleaning
    data_cleaning.run_pipeline()

    # 2. Exploratory Analysis
    print("\n[STEP 2/6] Running Exploratory Data Analysis...")
    import exploratory_analysis
    exploratory_analysis.run_pipeline()

    # 3. Customer Segmentation
    print("\n[STEP 3/6] Running Customer Segmentation (K-Means)...")
    import customer_segmentation
    customer_segmentation.run_pipeline()

    # 4. Churn Prediction Modeling
    print("\n[STEP 4/6] Running Churn Prediction Modeling...")
    import churn_prediction
    churn_prediction.run_pipeline()

    # 5. SQL Business Analytics
    print("\n[STEP 5/6] Running SQL Business Analytics...")
    import run_sql_analytics
    run_sql_analytics.run_sql_queries()

    # 6. Power BI Data Engineering
    print("\n[STEP 6/6] Exporting Power BI Datasets...")
    import export_powerbi_data
    export_powerbi_data.export_powerbi_datasets()

    print("\n==================================================")
    print("FULL PIPELINE EXECUTED SUCCESSFULLY WITH ZERO ERRORS!")
    print("==================================================")

if __name__ == "__main__":
    sys.path.append(os.path.join(os.path.dirname(__file__)))
    run_full_pipeline()
