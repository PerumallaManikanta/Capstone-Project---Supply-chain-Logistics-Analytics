# 🚚 Supply Chain & Logistics Analytics

```{=html}
<p align="center">
```
`<strong>`{=html}Turning operational data into smarter supply chain
decisions`</strong>`{=html}`<br>`{=html} End-to-end analytics project
using MySQL, Python, Streamlit and Power BI
```{=html}
</p>
```
```{=html}
<p align="center">
```
`<img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white">`{=html}
`<img alt="MySQL" src="https://img.shields.io/badge/MySQL-Database-4479A1?logo=mysql&logoColor=white">`{=html}
`<img alt="Power BI" src="https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black">`{=html}
`<img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white">`{=html}
`<img alt="Pandas" src="https://img.shields.io/badge/Pandas-Analysis-150458?logo=pandas&logoColor=white">`{=html}
`<img alt="Project" src="https://img.shields.io/badge/Status-Completed-success">`{=html}
```{=html}
</p>
```
## 📌 Project Overview

This project analyses the supply chain and logistics operations of
**SwiftKart Distribution Pvt. Ltd.**, a fictional Hyderabad-based
distribution company. It demonstrates an end-to-end analytics workflow:
preparing operational data, analysing it with SQL and Python, building
an interactive Streamlit application, and presenting business KPIs
through Power BI dashboards.

The project focuses on identifying where logistics costs, delivery
delays, inventory inefficiencies and supplier or carrier performance may
be affecting operational performance.

> **Project scenario:** Sales are relatively steady, but profitability
> is shrinking and customer complaints are increasing. The operations
> team needs a clearer view of where supply chain costs and delays are
> emerging and which areas require investigation.

## 🎯 Business Objectives

-   Monitor sales, freight expenses and contribution after freight.
-   Evaluate delivery performance across carriers, routes and
    warehouses.
-   Identify operational patterns associated with delays and complaints.
-   Review inventory availability and potential overstock or stockout
    risks.
-   Compare supplier performance and lead-time patterns.
-   Convert analysis into practical, measurable business
    recommendations.

## 🧰 Technology Stack

  -----------------------------------------------------------------------
  Tool / Technology                   How it is used
  ----------------------------------- -----------------------------------
  MySQL                               Data storage, querying, joins and
                                      SQL analysis

  Python                              Data preparation, exploratory
                                      analysis and business investigation

  Pandas & NumPy                      Data manipulation and numerical
                                      analysis

  Matplotlib & Seaborn                Exploratory data visualisation

  SQLAlchemy & PyMySQL                Python-to-MySQL connectivity

  Streamlit                           Interactive analytics application

  Power BI                            Business intelligence dashboards

  DAX                                 Measures, KPIs and time-based
                                      calculations
  -----------------------------------------------------------------------

## 🗂️ Dataset Overview

The project uses eight CSV data sources:

  -----------------------------------------------------------------------
  Dataset                             Purpose
  ----------------------------------- -----------------------------------
  `orders.csv`                        Order dates, sales, quantities and
                                      order-level details

  `shipments.csv`                     Shipment, carrier, delivery,
                                      freight and route information

  `products.csv`                      Product attributes and
                                      product-related information

  `suppliers.csv`                     Supplier details and supplier
                                      performance attributes

  `carriers.csv`                      Carrier reference information

  `warehouses.csv`                    Warehouse reference information

  `inventory.csv`                     Inventory quantities and warehouse
                                      stock information

  `customer_complaints.csv`           Customer complaints and resolution
                                      information
  -----------------------------------------------------------------------

The fictional business case is designed around a distribution operation
with multiple suppliers, warehouses, carriers and cities. Dataset sizes
and business-scale figures should be treated as scenario context, not as
independently verified live-company statistics.

## 🧹 Data Preparation

The data preparation workflow covers:

-   Reviewing column names, data types and table structure.
-   Handling missing values and blank strings.
-   Removing or investigating duplicate records.
-   Standardising text, categories, city names and status values.
-   Validating date, numeric and Boolean fields.
-   Checking invalid values and unusual observations.
-   Reviewing key fields and relationships before analysis.
-   Exporting prepared data for downstream reporting where required.

Cleaning decisions should be documented alongside the relevant script or
notebook so that the process can be reproduced.

## 🛢️ SQL Analysis

MySQL is used to explore and validate the datasets and to answer
operational questions.

**SQL concepts applied include:**

-   `SELECT`, `WHERE`, `DISTINCT`, `ORDER BY` and `LIMIT`
-   Aggregate functions such as `COUNT`, `SUM`, `AVG`, `MIN` and `MAX`
-   `GROUP BY` and `HAVING`
-   `CASE WHEN` conditional logic
-   Inner and outer joins
-   Subqueries and Common Table Expressions (CTEs)
-   Window functions such as `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`
    and `LEAD`
-   Date functions and data-quality checks

Example business questions: 1. Which carriers have the highest delay
rates? 2. Which routes have comparatively high freight cost per
kilometre? 3. Which warehouses show potential inventory imbalances? 4.
Which suppliers have longer lead-time patterns? 5. How do complaints
vary by category, location and delivery performance?

## 🐍 Python Analysis

Python is used for data preparation, exploratory analysis and deeper
investigation of business patterns.

**Core workflow:**

1.  Load the source datasets.
2.  Inspect schema, missingness, duplicates and data types.
3.  Clean and standardise relevant fields.
4.  Connect to MySQL when database-based analysis is required.
5.  Calculate operational and financial indicators.
6.  Compare performance across periods and business dimensions.
7.  Visualise patterns and investigate potential drivers.
8.  Translate supported observations into recommendations.

The analysis includes comparisons of recent periods using comparable
date windows where the available data permits. Any thresholds used to
flag carrier or route hotspots are project-specific screening rules, not
universal industry standards.

## 📊 Power BI Dashboards

The Power BI report is organised into five analytical pages:

  -----------------------------------------------------------------------
  Dashboard page                      Main analytical focus
  ----------------------------------- -----------------------------------
  **1. Supply Chain Performance**     High-level operational KPIs and
                                      overall performance

  **2. Carrier & Logistics            Carrier delays, route performance
  Performance**                       and freight cost

  **3. Profitability Analysis**       Sales, freight expenses and
                                      contribution after freight

  **4. Inventory Intelligence**       Stock position, warehouse inventory
                                      and inventory risks

  **5. Supplier Intelligence**        Supplier performance and lead-time
                                      patterns
  -----------------------------------------------------------------------

### Key KPIs

  -----------------------------------------------------------------------
  KPI                                 Meaning
  ----------------------------------- -----------------------------------
  Total Sales                         Eligible sales value in the
                                      selected context

  Total Freight Cost                  Freight expenses included in the
                                      analysis

  Freight Cost % of Sales             Freight cost divided by eligible
                                      sales

  On-Time Delivery %                  On-time shipments as a share of
                                      eligible shipments

  Delayed Delivery %                  Delayed shipments as a share of
                                      eligible shipments

  Average Delay Days                  Average delay for the eligible
                                      delayed shipments

  Freight Cost per Order              Freight cost divided by eligible
                                      orders

  Freight Cost per KM                 Total freight cost divided by total
                                      distance

  Total Complaints                    Complaint records included in the
                                      selected context

  Complaints per 100 Orders           Complaint count per 100 eligible
                                      orders

  Average Resolution Days             Average time to resolve eligible
                                      complaints

  Contribution After Freight          Eligible sales less total freight
                                      cost
  -----------------------------------------------------------------------

**Financial interpretation:** Contribution After Freight is a limited
operational indicator. It is calculated as eligible sales minus freight
cost. It is **not accounting net profit**, because the calculation does
not include every cost such as product cost, labour, warehousing,
overhead, taxes, refunds or other expenses.

## 🌐 Streamlit Application

The Streamlit application provides an interactive way to explore the
project data and analytical outputs.

The app includes five topic areas aligned with the Power BI report:

-   Supply Chain Performance
-   Carrier & Logistics Performance
-   Profitability Analysis
-   Inventory Intelligence
-   Supplier Intelligence

Application capabilities include:

-   CSV or MySQL data-source workflow, depending on the configured
    connection.
-   Year, month and warehouse filters.
-   Light and dark visual themes.
-   Data-quality review.
-   Download options for cleaned CSV outputs.

Database credentials should be stored securely using environment
variables or Streamlit secrets. Do not commit passwords, access tokens
or private connection details to GitHub.

## 🔎 Analytical Considerations

The datasets represent different levels of detail, or **grains**. For
example, orders may be recorded at order level, shipments at shipment
level, complaints at complaint level and inventory at
product/warehouse/snapshot level.

To avoid overstating totals:

-   Aggregate shipment-level freight to the appropriate order grain
    before combining it with order-level sales.
-   Check one-to-many relationships before joining tables.
-   Avoid directly summing repeated order values after joining to
    multiple shipment or complaint rows.
-   Define the eligible population for each KPI.
-   Treat inventory snapshots as time-specific observations.
-   Validate unmatched keys and inconsistent identifiers before drawing
    conclusions.

Complaint and inventory measures should be interpreted according to
their actual record grain and reporting period.

## 💡 Business Recommendations

Recommendations should be prioritised after validating the relevant
patterns in the underlying data.

  -----------------------------------------------------------------------
  Focus area              Recommended action      Intended outcome
  ----------------------- ----------------------- -----------------------
  Freight cost            Review high-cost        Improve logistics cost
                          routes, freight         visibility
                          contracts and cost      
                          allocation              

  Carrier performance     Discuss recurring       Improve delivery
                          delays with carriers    reliability
                          and agree corrective    
                          actions                 

  Route efficiency        Validate distance,      Identify avoidable
                          route selection and     route expenses
                          shipment patterns       

  Warehouse operations    Audit locations with    Improve inventory
                          unusual stock or        handling
                          fulfilment patterns     

  Customer complaints     Trace complaint         Reduce repeat service
                          categories against      issues
                          order and delivery      
                          records                 

  Inventory planning      Review reorder points,  Balance availability
                          safety stock and        and holding cost
                          slow-moving items       

  Supplier performance    Review lead-time        Improve replenishment
                          consistency and         planning
                          supplier exceptions     
  -----------------------------------------------------------------------

### 🚀 Suggested 30--60--90 Day Action Plan

  -----------------------------------------------------------------------
  Timeline                            Suggested activity
  ----------------------------------- -----------------------------------
  **First 30 days**                   Validate KPI definitions, review
                                      high-cost routes and identify
                                      recurring carrier or warehouse
                                      exceptions

  **Days 31--60**                     Agree corrective actions with
                                      priority carriers and suppliers;
                                      review inventory parameters and
                                      complaint-handling processes

  **Days 61--90**                     Monitor agreed KPIs, compare
                                      results with the baseline and
                                      refine actions based on measured
                                      outcomes
  -----------------------------------------------------------------------

## ⚠️ Assumptions & Limitations

-   SwiftKart Distribution Pvt. Ltd. is a fictional business scenario
    created for analytics practice.
-   Findings should be treated as dataset-based observations, not claims
    about a real company.
-   Data quality issues, missing values and unmatched identifiers may
    affect selected calculations.
-   Missing discount values may be treated as zero where that assumption
    is applied; this should be validated against the business
    definition.
-   Freight attribution requires careful handling when an order has
    multiple shipment records.
-   Complaint and inventory structures may differ from order-level data
    and should not be combined without grain checks.
-   Contribution After Freight is not equivalent to net profit.
-   Any analytical thresholds are project-specific investigation aids,
    not universal standards.
-   Results and recommendations should be revalidated if the source data
    or business rules change.

## 🔮 Future Enhancements

-   Automate data ingestion and scheduled refreshes.
-   Add a formal data dictionary and KPI definition catalogue.
-   Develop a dedicated calendar dimension for consistent time
    intelligence.
-   Introduce demand, inventory and delivery-delay forecasting.
-   Add supplier lead-time and carrier SLA monitoring.
-   Expand cost visibility to include additional operating expenses.
-   Add role-based access and production-ready deployment controls.
-   Establish business-approved KPI targets and alert thresholds.

## 📁 Suggested GitHub Repository Structure

``` text
Supply-Chain-Logistics-Analytics/
│
├── data/
│   ├── orders.csv
│   ├── shipments.csv
│   ├── products.csv
│   ├── suppliers.csv
│   ├── carriers.csv
│   ├── warehouses.csv
│   ├── inventory.csv
│   └── customer_complaints.csv
│
├── sql/
│   └── sql_analysis_queries.sql
│
├── python/
│   ├── data_cleaning.py
│   ├── exploratory_analysis.py
│   └── business_analysis.py
│
├── streamlit_app/
│   ├── app.py
│   └── pages/
│
├── power_bi/
│   └── supply_chain_logistics_analytics.pbix
│
├── images/
│   └── dashboard_screenshots/
│
├── requirements.txt
├── .gitignore
└── README.md
```

This is a suggested structure. Keep only files and folders that actually
exist in your repository, and update filenames to match your project.

## ⚙️ Running the Streamlit App

1.  Clone the repository.
2.  Create and activate a Python virtual environment.
3.  Install the dependencies listed in `requirements.txt`.
4.  Configure the required CSV paths or MySQL connection securely.
5.  Start the app using the command below.

``` bash
streamlit run streamlit_app/app.py
```

The command assumes the entry-point file is located at
`streamlit_app/app.py`. Change the path if your actual project structure
is different.

## 👤 Author

**P. Manikanta**\
Aspiring Data Analyst \| SQL \| Python \| Power BI \| Excel

This project demonstrates practical work across data cleaning, SQL
querying, Python analysis, dashboard development and business
storytelling.

------------------------------------------------------------------------

```{=html}
<p align="center">
```
`<strong>`{=html}📈 From raw operational data to actionable supply chain
insights.`</strong>`{=html}`<br>`{=html} Thank you for visiting this
project!
```{=html}
</p>
```
