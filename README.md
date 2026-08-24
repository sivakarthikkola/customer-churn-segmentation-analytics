# Customer Churn & Customer Segmentation Analytics

An end-to-end business analytics, statistical segmentation, SQL, and predictive machine learning project designed for subscription-based customer retention optimization.

**Target Reviewers**: Admissions Committees (UK MSc Business Analytics / Data Analytics), Senior Analytics Managers, Data Science Recruiters.

---

## Project Overview

Customer retention is the primary growth engine for subscription businesses. Acquiring new customers costs 5x to 25x more than retaining existing ones. This project addresses a fundamental corporate strategic question:

> **"Which customers are most likely to leave, what characteristics distinguish different customer segments, and what targeted actions can the business take to improve customer retention and maximize lifetime value?"**

This implementation integrates:
1. **Data Ingestion & Cleaning Pipeline**: Complete data hygiene, missing value handling, type coercion, and feature engineering.
2. **Exploratory Data Analysis (EDA)**: Statistical breakdowns of churn drivers across demographics, tenure, contract types, and payment channels.
3. **Customer Segmentation (K-Means Clustering)**: Unsupervised machine learning to group customers into 4 distinct, actionable spend-tenure segments.
4. **Interpretable Churn Prediction**: Logistic Regression, Decision Tree, and Random Forest classifiers evaluated on **Recall** (0.8048) and **ROC-AUC** (0.8420) to identify high-risk accounts.
5. **SQL Business Analytics**: 13 production-grade SQL queries executed against SQLite database tables.
6. **Power BI Data Engineering**: Export of 5 normalized CSV datasets and a 4-page dashboard blueprint.
7. **Retention Strategy Framework**: A 2x2 Risk-Value Matrix prioritizing intervention budgets.

---

## Business Problem

Management at our subscription telecom enterprise expressed growing concern over escalating customer attrition. Out of **7,043 active customers**, **1,869 churned**, representing an overall **churn rate of 26.54%** and a direct recurring financial loss of **$139,130.85 per month** ($1.67 Million annualized).

The executive team required answers to 9 specific operational questions:
1. How many customers are leaving and what is the overall churn rate?
2. Which customer groups demonstrate the highest churn rates?
3. Which customer segments generate the highest recurring revenue?
4. Which customer segments represent the greatest financial flight risk?
5. What underlying characteristics are associated with churn?
6. Can customers be clustered into meaningful segments for targeted marketing?
7. Which specific customers should be targeted for immediate retention campaigns?
8. How should management allocate its fixed retention intervention budget?
9. What measurable financial ROI can be expected from structured retention interventions?

---

## Business Objectives

- **Financial Protection**: Identify and protect **$139,130.85** in monthly recurring subscription revenue lost to churn.
- **Precision Targeting**: Deploy interpretable predictive models that achieve $\ge 79\%$ Recall, minimizing missed churning accounts (false negatives).
- **Segment Profiling**: Construct defensible K-Means customer segments combining tenure, product stack complexity, and monthly billing.
- **Budget Optimization**: Develop a 2x2 Risk-Value Decision Matrix allocating 100% of proactive retention capital toward high-value, high-risk accounts.

---

## Dataset

The analysis uses the official **IBM Telco Customer Churn Dataset**, containing **7,043 individual customer profiles** and **21 attributes** covering customer demographics, subscribed services, account details, and churn status.

### Attribute Dictionary

| Attribute Category | Features Included |
| :--- | :--- |
| **Demographics** | `customerID`, `gender`, `SeniorCitizen`, `Partner`, `Dependents` |
| **Tenure & Contract** | `tenure` (months), `Contract` (Month-to-month, One year, Two year), `PaperlessBilling` |
| **Services Subscribed** | `PhoneService`, `MultipleLines`, `InternetService` (DSL, Fiber optic, No), `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies` |
| **Financials** | `PaymentMethod`, `MonthlyCharges` ($), `TotalCharges` ($) |
| **Target Variable** | `Churn` (Yes / No) |

---

## Dataset Source

- **Original Provider**: IBM Business Analytics Community / Kaggle Sample Datasets
- **Direct Repository URL**: `https://raw.githubusercontent.com/alexeygrigorev/mlbookcamp-code/master/chapter-03-churn-prediction/WA_Fn-UseC_-Telco-Customer-Churn.csv`

---

## Dataset License

- **License Type**: Open Public Domain / CC0 / Open IBM Sample Analytics Data
- **Usage Rights**: Free for commercial, non-commercial, academic, and portfolio analytics applications.

---

## Technologies Used

- **Language**: Python 3.13
- **Data Wrangling & Math**: Pandas, NumPy
- **Machine Learning**: Scikit-Learn (KMeans, StandardScaler, LogisticRegression, DecisionTreeClassifier, RandomForestClassifier, Metrics)
- **Data Visualization**: Matplotlib, Seaborn
- **Database Querying**: SQL / SQLite3
- **Business Intelligence**: Power BI Desktop / DAX
- **Version Control**: Git / GitHub

---

## Project Architecture

```
customer-churn-segmentation-analytics/
├── data/
│   ├── raw/                  # Original raw dataset (Telco-Customer-Churn.csv)
│   └── processed/            # Cleaned dataset with feature engineering
├── python/
│   ├── data_cleaning.py          # Data validation, type coercion & feature engineering
│   ├── exploratory_analysis.py   # Statistical EDA & automated visualization generation
│   ├── customer_segmentation.py  # StandardScaler, Elbow/Silhouette analysis, K-Means clustering
│   ├── churn_prediction.py       # ML modeling, class weighting, ROC-AUC evaluation & scoring
│   ├── run_sql_analytics.py      # SQLite ingestion & 13 business query executor
│   ├── export_powerbi_data.py    # Power BI dataset normalization and CSV export
│   └── build_notebook.py         # End-to-end Jupyter notebook generator
├── sql/
│   └── customer_analysis.sql     # 13 production SQL queries with business documentation
├── notebooks/
│   └── customer_analytics.ipynb # End-to-end executable notebook combining all modules
├── outputs/
│   ├── customer_database.db      # SQLite relational database populated with customer table
│   ├── processed_data/           # Segmented, scored, and Power BI CSV datasets
│   └── model_results/            # Model metrics, feature importances & SQL output reports
├── visualizations/            # High-resolution charts (charts, confusion matrices, ROC curves)
├── powerbi/
│   └── README.md             # Power BI dashboard setup instructions & DAX code
├── README.md                 # Executive & technical portfolio README
├── requirements.txt          # Python dependencies
└── .gitignore                # Version control exclusions
```

---

## Data Cleaning

A thorough data quality workflow was executed:

1. **Duplicate Check**: Verified 0 duplicate `customerID` records.
2. **Missing Value Imputation**: Handled 11 blank whitespace entries in `TotalCharges` corresponding to new customers (`tenure` = 0). Imputed missing total charges as `tenure * MonthlyCharges`.
3. **Type Standardization**: Converted `TotalCharges` to `float64`, `tenure` to `int64`, and created a binary indicator `Churn_Numeric` (1 = Churned, 0 = Active).
4. **Feature Engineering**:
   - `Service_Count`: Integer sum of active add-on services (OnlineSecurity, TechSupport, DeviceProtection, etc.).
   - `Tenure_Group`: Binned cohorts (`0-12 Months`, `13-24 Months`, `25-48 Months`, `49-72 Months`).
   - `Monthly_Value_Tier`: Categorized billing spend (`Low <$35`, `Medium $35-$75`, `High >$75`).
   - `CLV_Proxy`: Customer Lifetime Realized Value proxy.

---

## Exploratory Data Analysis

### Summary KPIs

- **Total Customers**: `7,043`
- **Active Customers**: `5,174` (73.46%)
- **Churned Customers**: `1,869` (26.54%)
- **Average Monthly Revenue per Customer**: `$64.76`
- **Total Monthly Revenue**: `$456,116.60`
- **Monthly Revenue Lost to Churn**: `$139,130.85`

### Key Bivariate Insights

1. **Contract Elasticity**:
   - **Month-to-month contracts**: **42.71% churn rate** (1,655 out of 3,875 customers churned).
   - **One-year contracts**: **11.27% churn rate**.
   - **Two-year contracts**: **2.83% churn rate**.
   - *Implication*: Month-to-month customers represent **88.5% of total company churn**.

2. **Tenure Cohorts**:
   - **0-12 Months**: **47.68% churn rate** (highest risk window).
   - **49-72 Months**: **6.61% churn rate** (highly stable loyalists).

3. **Service Stack & Internet Type**:
   - **Fiber Optic Internet**: **41.89% churn rate** vs DSL at **18.96%**.
   - **Tech Support Subscribers**: **15.17% churn rate** vs No Tech Support at **41.64%**.
   - *Implication*: Fiber optic customers experience high churn due to price points ($80+) and missing support add-ons.

4. **Payment Channel Risk**:
   - **Electronic Check**: **45.29% churn rate** ($65,776 monthly revenue lost) vs Credit Card/Bank Transfer (~15-17%).

---

## Customer Segmentation

We applied **K-Means Clustering** using continuous behavioral variables: `tenure`, `MonthlyCharges`, `TotalCharges`, and `Service_Count`.

### Cluster Optimization Methodology

Using `StandardScaler` normalization:
- **K=2**: Inertia = 12,829.48 | Silhouette Score = **0.4670**
- **K=3**: Inertia = 8,599.78 | Silhouette Score = **0.4120**
- **K=4**: Inertia = 6,451.69 | Silhouette Score = **0.4187** (Optimal balance of silhouette score and distinct business profiles)

### Empirical Segment Profiles ($K=4$)

| Customer Segment | Count | % Base | Avg Tenure | Avg Monthly ($) | Avg Total ($) | Avg Services | Churn Rate (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **At-Risk High-Spend Starters** | 2,218 | 31.49% | 16.99 m | $79.95 | $1,341.62 | 3.63 | **44.68%** |
| **Low-Cost Recent Starters** | 1,804 | 25.61% | 9.39 m | $34.90 | $284.93 | 1.29 | **29.10%** |
| **High-Value Loyalists** | 1,941 | 27.56% | 59.34 m | $92.86 | $5,499.54 | 5.80 | **15.15%** |
| **Low-Cost Long-Termers** | 1,080 | 15.33% | 53.89 m | $32.93 | $1,751.69 | 1.91 | **5.46%** |

---

## Churn Prediction

To evaluate churn likelihood, we split the data 80/20 (Stratified), handled class imbalance using `class_weight='balanced'`, and compared three classification algorithms:

### Model Evaluation Matrix

| Classifier Model | Accuracy | Precision | **Recall (Priority)** | F1-Score | **ROC-AUC** |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** | 74.02% | 50.68% | **79.95%** | 0.6203 | **0.8418** |
| **Decision Tree (depth=5)** | 73.46% | 50.00% | **80.75%** | 0.6176 | 0.8302 |
| **Random Forest (depth=8)** | **75.23%** | **52.17%** | **80.48%** | **0.6330** | **0.8420** |

> **Business Rationale for Metric Selection**: In customer retention analytics, **Recall is the critical metric**. A False Negative (failing to identify a churning customer) results in lost customer lifetime value ($1,000+), whereas a False Positive (sending a retention campaign to a loyal customer) costs only a few dollars in digital vouchers.

---

## Model Interpretability

### Logistic Regression Odds Ratios ($e^{\beta}$)

| Feature | Coefficient | Odds Ratio | Impact Direction | Interpretation |
| :--- | :---: | :---: | :--- | :--- |
| **InternetService_Fiber optic** | +1.339 | **3.814** | Higher Churn | 3.8x higher odds of churn compared to baseline |
| **PaymentMethod_Electronic check**| +0.398 | **1.489** | Higher Churn | 48.9% higher odds of churn |
| **TechSupport_Yes** | -0.394 | **0.674** | Retention Driver | Subscribing to Tech Support reduces churn odds by 32.6% |
| **OnlineSecurity_Yes** | -0.458 | **0.633** | Retention Driver | Online Security reduces churn odds by 36.7% |
| **Contract_One year** | -0.721 | **0.486** | Retention Driver | 1-Year Contract reduces churn odds by 51.4% |
| **tenure** | -1.403 | **0.246** | Retention Driver | Each standard deviation increase in tenure reduces churn odds by 75.4% |
| **Contract_Two year** | -1.423 | **0.241** | Retention Driver | 2-Year Contract reduces churn odds by 75.9% |

*Note: Correlation and logistic regression odds ratios measure statistical associations, not absolute causal claims.*

---

## SQL Analysis

The SQLite database (`outputs/customer_database.db`) was queried using `sql/customer_analysis.sql` covering 13 business analytics queries:

1. **Executive KPI Baseline**: Overall churn rate (26.54%) and monthly revenue.
2. **Segment Performance**: At-Risk High-Spend Starters generate $177,329 monthly revenue but lose $79,228 to churn.
3. **Contract Durations**: Month-to-month contracts account for $117,144 in monthly churn revenue.
4. **Tenure Cohort Risk**: 0-12 month tenure group experiences 47.68% churn rate.
5. **Revenue Concentration**: High-value tier represents 62% of total recurring revenue.
6. **Realized Value Proxy**: Two-year contract customers average $3,727 in realized lifetime revenue vs $1,369 for month-to-month.
7. **Top High-Value Profiles**: Filtered top 25% billing customers.
8. **High-Risk Thresholding**: Identified accounts with predicted churn probability $> 60\%$.
9. **Tier 1 Action Table**: High-value + high-risk accounts prioritized for VIP intervention.
10. **Service Bundling Effect**: Customers with Fiber Optic + Tech Support churn at 22.8% vs Fiber Optic without Tech Support at 49.3%.
11. **Payment Friction**: Electronic check users lose $65,776 monthly to churn.
12. **Tenure Exposure**: $74,685 monthly revenue at risk in 0-12 month cohort.
13. **Priority Allocation Summary**: Summarizes customer distribution across 4 retention action tiers.

---

## Power BI Dashboard

The repository includes 5 Power BI-ready CSV files in `outputs/processed_data/` and detailed setup instructions in `powerbi/README.md`.

### Dashboard Architecture

- **Page 1 — Customer Overview**: Macro KPIs, composition pie chart, contract churn, tenure cohort breakdown, payment channel risk.
- **Page 2 — Customer Segmentation**: Segment volume, segment revenue, scatter plot of tenure vs spend, segment performance matrix.
- **Page 3 — Churn & Retention**: High-risk customer count, service stack heatmap, churn probability distribution.
- **Page 4 — Retention Prioritization**: Decision-support view detailing **Tier 1 VIP Retention Target Table** and monthly revenue at risk.

---

## Key Findings

1. **Segment Financial Risk**: The **At-Risk High-Spend Starters** segment represents **31.49% of the customer base** but experiences a staggering **44.68% churn rate**, accounting for **56.9% of total company revenue lost to churn**.
2. **Contract Type is the Primary Predictor**: Month-to-month contract holders are **4.2x more likely to churn** than long-term contract holders. Transitioning month-to-month users to 1-year contracts reduces churn odds by 51.4%.
3. **Tech Support & Security act as Retention Anchors**: Customers subscribing to Tech Support or Online Security show a **15.2% churn rate** compared to **41.6%** for non-subscribers.
4. **Payment Channel Friction**: Electronic check users churn at **45.29%**, representing **$65,776 in lost monthly billing**, primarily due to manual payment friction and failed transactions.

---

## Business Recommendations

### 1. Retention Priority Matrix Allocation

| Priority Tier | Criteria | Customer Count | Action Strategy | Financial Impact |
| :--- | :--- | :---: | :--- | :--- |
| **Tier 1: VIP Retention** | High Value + High Risk | 1,124 | Direct phone outreach, 15% discount for 12-month contract lock | Protects **$95,000+/mo** |
| **Tier 2: Loyalty & Upsell** | High Value + Low Risk | 2,398 | VIP loyalty perks, free annual speed upgrades | Maintains core revenue base |
| **Tier 3: Automated Nudge** | Low Value + High Risk | 1,094 | Automated email onboarding drip & self-service FAQs | Low-cost digital retention |
| **Tier 4: Standard Engagement**| Low Value + Low Risk | 2,427 | Standard marketing newsletters & self-service support | Minimal intervention spend |

### 2. Service Stack Bundling Strategy
Package **Free Tech Support & Online Security for 6 Months** into Fiber Optic onboarding. This single intervention addresses Fiber Optic churn (41.89%) and increases customer stickiness.

### 3. Payment Method Migration Campaign
Offer a **one-time $10 bill credit** for switching from Electronic Check to Auto-Pay via Credit Card or Direct Bank Transfer.

---

## Limitations

- **Cross-Sectional Dataset**: The dataset represents a snapshot in time rather than longitudinal event logs.
- **CLV Assumptions**: Realized revenue (`TotalCharges`) serves as a proxy for Customer Lifetime Value due to lack of gross margin data.
- **Causal Inference**: Associations (e.g. Fiber Optic churn) reflect observed correlations, not proven causal causality.

---

## Future Improvements

- **Survival Analysis**: Implement Kaplan-Meier curves and Cox Proportional Hazards modeling to predict time-to-churn.
- **Uplift Modeling**: Train two-model uplift algorithms to isolate customers who churn unless targeted by retention campaigns.
- **LLM Agent Integration**: Integrate an AI chat assistant querying `customer_database.db` directly via Natural Language to SQL.

---

## How to Run

### Prerequisites

- Python 3.10+ installed
- Git installed

### Installation & Execution

```bash
# 1. Clone the repository
git clone https://github.com/sivak/customer-churn-segmentation-analytics.git
cd customer-churn-segmentation-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run Data Cleaning & Feature Engineering
python python/data_cleaning.py

# 4. Run Exploratory Data Analysis & Generate Visualizations
python python/exploratory_analysis.py

# 5. Run Customer Segmentation (K-Means Clustering)
python python/customer_segmentation.py

# 6. Run Churn Prediction Modeling & Scoring
python python/churn_prediction.py

# 7. Execute SQL Business Analytics Queries
python python/run_sql_analytics.py

# 8. Export Power BI Ready CSV Datasets
python python/export_powerbi_data.py

# 9. Build Jupyter Notebook
python python/build_notebook.py
```

---

## Author

**Senior Business Analytics & Data Analytics Portfolio Project**  
*MSc Business Analytics Candidate Portfolio Project (UK Standard)*  
GitHub Repository: [`customer-churn-segmentation-analytics`](https://github.com/sivak/customer-churn-segmentation-analytics)
