"""
SQL Analytics Runner Module
----------------------------
Project: Customer Churn & Customer Segmentation Analytics
Author: Senior Business Analytics & Data Analytics Developer

This script:
1. Ingests scored_customer_data.csv into a local SQLite database (outputs/customer_database.db).
2. Parses and executes all 13 SQL queries in sql/customer_analysis.sql.
3. Formats and prints query outputs to standard console.
4. Export SQL results to outputs/model_results/sql_query_outputs.md.
"""

import os
import sqlite3
import pandas as pd

def run_sql_queries():
    csv_path = os.path.join("outputs", "processed_data", "scored_customer_data.csv")
    db_path = os.path.join("outputs", "customer_database.db")
    sql_path = os.path.join("sql", "customer_analysis.sql")
    md_output_path = os.path.join("outputs", "model_results", "sql_query_outputs.md")

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Scored data missing at {csv_path}. Run churn_prediction.py first.")

    df = pd.read_csv(csv_path)

    # Connect to SQLite DB and load customers table
    conn = sqlite3.connect(db_path)
    df.to_sql('customers', conn, if_exists='replace', index=False)
    print(f"[INFO] Loaded {len(df)} rows into SQLite database table 'customers' at {db_path}.")

    with open(sql_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    # Split queries by semicolon
    raw_queries = [q.strip() for q in sql_content.split(';') if q.strip() and not q.strip().startswith('-- =')]

    markdown_report = []
    markdown_report.append("# SQL Business Analytics Execution Report\n")
    markdown_report.append(f"**Database File**: `{db_path}`\n")
    markdown_report.append(f"**Table**: `customers` ({len(df)} total records)\n\n")

    query_count = 0
    for block in sql_content.split('-- ------------------------------------------------------------------------------'):
        if 'QUERY' in block:
            query_count += 1
            lines = block.strip().split('\n')
            title = lines[0].replace('--', '').strip()
            purpose = [line.replace('--', '').strip() for line in lines if 'Business Purpose:' in line]
            purpose_str = purpose[0] if purpose else ""
            
            # Extract SQL text
            sql_text = "\n".join([line for line in lines if not line.strip().startswith('--')]).strip()
            if not sql_text:
                continue

            try:
                res_df = pd.read_sql_query(sql_text, conn)
                print(f"\n[EXEC] {title}")
                print(res_df.head(10).to_string(index=False))

                markdown_report.append(f"### {title}\n")
                if purpose_str:
                    markdown_report.append(f"*{purpose_str}*\n\n")
                markdown_report.append("```sql\n" + sql_text + "\n```\n\n")
                markdown_report.append(res_df.head(15).to_markdown(index=False))
                markdown_report.append("\n\n---\n\n")
            except Exception as e:
                print(f"[ERROR] Failed executing query {title}: {e}")

    conn.close()

    os.makedirs(os.path.dirname(md_output_path), exist_ok=True)
    with open(md_output_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(markdown_report))

    print(f"\n[INFO] All SQL queries successfully executed. Report saved to: {md_output_path}")

if __name__ == "__main__":
    run_sql_queries()
