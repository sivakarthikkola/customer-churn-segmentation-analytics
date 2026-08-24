# Power BI Dashboard Implementation Guide

## Overview

This guide provides comprehensive instructions, DAX measures, data modeling relationships, and visualization specifications to construct the 4-page executive Power BI dashboard for the **Customer Churn & Customer Segmentation Analytics** project.

The datasets used by Power BI are stored in `outputs/processed_data/`:
1. `powerbi_customer_overview.csv`
2. `powerbi_customer_segmentation.csv`
3. `powerbi_churn_retention.csv`
4. `powerbi_retention_prioritization.csv`
5. `powerbi_kpi_summary.csv`

---

## Data Model & Relationships

Import the CSV files into Power BI Desktop (`Home -> Get Data -> Text/CSV`).

Establish the following relationships in Model View using `customerID` as the primary key:

```mermaid
erDiagram
    POWERBI_CUSTOMER_OVERVIEW ||--|| POWERBI_CUSTOMER_SEGMENTATION : "customerID (1:1)"
    POWERBI_CUSTOMER_OVERVIEW ||--|| POWERBI_CHURN_RETENTION : "customerID (1:1)"
    POWERBI_CUSTOMER_OVERVIEW ||--|| POWERBI_RETENTION_PRIORITIZATION : "customerID (1:1)"
```

- **Primary Key**: `customerID`
- **Cardinality**: 1-to-1 (Both directions / Single direction)
- **Cross Filter Direction**: Both

---

## Calculated DAX Measures

Create a dedicated Measure Table `_Measures` in Power BI and paste the following DAX code:

```dax
// 1. Total Customer Count
Total Customers = COUNT(powerbi_customer_overview[customerID])

// 2. Active Customer Count
Active Customers = CALCULATE([Total Customers], powerbi_customer_overview[Churn_Numeric] = 0)

// 3. Churned Customer Count
Churned Customers = CALCULATE([Total Customers], powerbi_customer_overview[Churn_Numeric] = 1)

// 4. Overall Churn Rate (%)
Churn Rate % = DIVIDE([Churned Customers], [Total Customers], 0) * 100

// 5. Average Monthly Revenue ($)
Average Monthly Revenue = AVERAGE(powerbi_customer_overview[MonthlyCharges])

// 6. Total Monthly Revenue ($)
Total Monthly Revenue = SUM(powerbi_customer_overview[MonthlyCharges])

// 7. Monthly Revenue Lost to Churn ($)
Monthly Revenue Lost = CALCULATE([Total Monthly Revenue], powerbi_customer_overview[Churn_Numeric] = 1)

// 8. High Risk Customer Count
High Risk Customers = CALCULATE([Total Customers], powerbi_churn_retention[Risk_Category] = "High Risk")

// 9. Tier 1 VIP Revenue at Risk ($)
Tier 1 Revenue at Risk = CALCULATE(SUM(powerbi_retention_prioritization[MonthlyCharges]), powerbi_retention_prioritization[Retention_Priority] = "Tier 1 - Urgent VIP Retention")
```

---

## Page-by-Page Dashboard Layout & Visual Specifications

### PAGE 1 — CUSTOMER OVERVIEW

**Header KPIs (Card Visuals)**:
- Total Customers: `7,043`
- Active Customers: `5,174`
- Churn Rate: `26.54%`
- Average Customer Revenue: `$64.76`
- Total Revenue Lost to Churn: `$139,130.85 / mo`

**Visual Layout**:
1. **Donut Chart**: Customer Composition (Active vs. Churned)
   - *Legend*: `Churn`
   - *Values*: `Total Customers`
2. **Bar Chart**: Churn Rate by Contract Duration (%)
   - *X-Axis*: `Contract` (Month-to-month, One year, Two year)
   - *Y-Axis*: `Churn Rate %`
3. **Column Chart**: Churn Rate by Tenure Cohort (%)
   - *X-Axis*: `Tenure_Group` (0-12m, 13-24m, 25-48m, 49-72m)
   - *Y-Axis*: `Churn Rate %`
4. **Horizontal Bar Chart**: Churn Rate by Payment Method
   - *Y-Axis*: `PaymentMethod`
   - *X-Axis*: `Churn Rate %`

---

### PAGE 2 — CUSTOMER SEGMENTATION

**Header KPIs**:
- Number of Customer Segments: `4`
- Top Segment by Volume: `At-Risk High-Spend Starters (31.5%)`
- Lowest Churn Segment: `Low-Cost Long-Termers (5.46%)`

**Visual Layout**:
1. **Clustered Bar Chart**: Customer Count & Revenue by Segment
   - *Y-Axis*: `Customer_Segment`
   - *X-Axis*: `Total Customers`, `Total Monthly Revenue`
2. **Scatter Plot**: Tenure vs. Monthly Charges by Segment
   - *X-Axis*: `tenure`
   - *Y-Axis*: `MonthlyCharges`
   - *Legend*: `Customer_Segment`
3. **Table Visual**: Segment Performance Matrix
   - *Columns*: `Customer_Segment`, `Total Customers`, `Avg_Tenure_Months`, `Avg_Monthly_Charges`, `Churn Rate %`

---

### PAGE 3 — CHURN & RETENTION ANALYTICS

**Header KPIs**:
- High Risk Customers: `2,218`
- Average Predicted Churn Probability: `34.8%`

**Visual Layout**:
1. **Stacked Bar Chart**: Churn Rate by Internet & Tech Support Stack
   - *X-Axis*: `InternetService`
   - *Y-Axis*: `Churn Rate %`
   - *Legend*: `TechSupport`
2. **Donut Chart**: Churn Risk Category Distribution
   - *Legend*: `Risk_Category` (Low Risk, Medium Risk, High Risk)
   - *Values*: `Total Customers`
3. **Heatmap / Grid**: Churn Probability by Contract & Tenure
   - *Rows*: `Contract`
   - *Columns*: `Tenure_Group`
   - *Values*: `Average Churn Probability`

---

### PAGE 4 — RETENTION PRIORITIZATION MATRIX

**Decision-Support Matrix**:
1. **Priority Matrix Table**:
   - *Columns*: `customerID`, `Customer_Segment`, `Contract`, `MonthlyCharges`, `Churn_Probability`, `Risk_Category`, `Retention_Priority`
   - *Filter*: `Retention_Priority` = `"Tier 1 - Urgent VIP Retention"`
2. **Bar Chart**: Monthly Revenue at Risk by Retention Priority Tier
   - *X-Axis*: `Retention_Priority`
   - *Y-Axis*: `Monthly_Revenue_At_Risk`
3. **Executive Callout Card**:
   - Focus 100% of proactive retention budget on **Tier 1 (High Value + High Churn Risk)** to protect `$100,000+` in monthly recurring subscription revenue.

---

## Instructions for Opening & Recreating

1. Open Power BI Desktop.
2. Select `Get Data` -> `Text/CSV` and select all 5 CSV files from `outputs/processed_data/`.
3. Verify column data types in Power Query Editor.
4. Set up 1:1 model relationships on `customerID`.
5. Add DAX measures to `_Measures` table.
6. Create the 4 pages following the visual specifications above.
7. Save workbook as `customer_churn_analytics_dashboard.pbix`.
