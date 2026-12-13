# 🛒 Flipkart Product Analytics & Business Intelligence Dashboard

An end-to-end Data Analytics and Business Intelligence project that cleans raw Flipkart product data using **Python & Pandas**, stores it in **MySQL**, answers 18 business questions with **SQL**, delivers an interactive multi-page **Streamlit** web application (with live CRUD and SQL Explorer), and provides a 3-page **Power BI** dashboard guide.

---

## 📌 Problem Statement

E-commerce platforms generate large volumes of raw product, pricing, rating, and seller data across CSV files and databases. Without cleaning and structured reporting, business teams struggle to monitor product performance, discount strategies, customer satisfaction, and seller health.

This project builds a complete, beginner-friendly analytics pipeline from raw CSV to interactive executive dashboards.

---

## 🎯 Objectives

1. Understand and audit raw Flipkart product data.
2. Clean missing values, validate prices/discounts/ratings, and perform EDA using Python & Pandas.
3. Design and populate a MySQL database (`flipkart_db`) with tables and views.
4. Run business-oriented SQL queries (`COUNT`, `AVG`, `MIN`, `MAX`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, subquery, `UNION ALL`, `VIEW` + `JOIN`).
5. Build an interactive, secure Streamlit dashboard with dynamic filters, CRUD operations, and a SQL Query Explorer.
6. Design a 3-page Power BI dashboard answering all 17 visualization questions.
7. Summarize real, data-backed business insights and recommendations.

---

## 📂 Project Structure

```text
Flipkart_Anti/
├── flipkart_other_products.csv                 # Original raw dataset (untouched)
├── other_products_cleaned.csv                  # Cleaned dataset (32,895 rows, 0 nulls)
├── Flipkart_P1_P2_Cleaning_EDA.ipynb   # Google Colab / Jupyter Notebook (Phases 1 & 2)
├── P3_DB_Creation.sql                          # MySQL schema, CSV import, view & validation (Phase 3)
├── P4_SQL_Analysis.sql                         # 18 SQL business queries (Phase 4)
├── app.py                                      # Multi-page Streamlit app (Phase 5)
├── .streamlit/config.toml                      # Flipkart-inspired Streamlit theme
├── .env                              # Safe DB credential template
├── .gitignore                                  # Prevents committing secrets (.env)
├── requirements.txt                            # Python dependencies
├── PowerBI_Dashboard_Guide.md                  # 3-page Power BI build guide & DAX (Phase 6)
├── Business_Insights_Report.md                 # Verified executive findings & recommendations
└── README.md                                   # Project documentation
```

---

## 🏗️ Project Architecture

```text
Raw CSV (33,334 rows)
   │
   ▼  Python / Pandas (Google Colab Notebook)
Cleaned CSV (32,895 rows, 0 nulls, 0 duplicates)
   │
   ├──▶ MySQL Database (flipkart_db)
   │       ├── flipkart_products (table)
   │       ├── category_catalog (table)
   │       ├── seller_performance (table)
   │       └── seller_summary (view)
   │              │
   │              ├──▶ SQL Business Analysis (18 Queries)
   │              └──▶ Streamlit Dashboard (app.py — Live KPIs, CRUD, SQL Explorer)
   │
   └──▶ Power BI Dashboard (3 Report Pages, 17 Visualization Questions)
```

---

## 📊 Dataset Summary

- **Source File:** `flipkart_other_products.csv` (`33,334` rows × `15` columns)
- **Cleaned File:** `other_products_cleaned.csv` (`32,895` rows × `15` columns)
- **Why 439 rows were dropped:** Those rows had missing `retail_price` AND a high `discount_price` that exceeded the subcategory median retail price after imputation. Dropping them prevented negative discounts and kept pricing analysis accurate.
- **Scope:** `3` categories (`Electronics`, `Fashion`, `Sports`), `9` sub-categories, `10` brands, `7` sellers.

---

## 🛠️ Technologies Used

- **Python 3** — Pandas, NumPy, Matplotlib, Seaborn, Plotly
- **Google Colab / Jupyter Notebook** — Data Cleaning & EDA
- **MySQL 8.0 & MySQL Workbench** — Relational Database & SQL Analysis
- **Streamlit & `streamlit-option-menu`** — Interactive Web Dashboard
- **SQLAlchemy & PyMySQL** — Database Connectivity
- **Power BI Desktop & DAX** — Business Intelligence Dashboards

---

## ⚙️ Setup & Installation Instructions

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up the MySQL Database
1. Copy `other_products_cleaned.csv` into your MySQL Uploads directory:
   ```text
   C:\ProgramData\MySQL\MySQL Server 8.0\Uploads\
   ```
2. Open **`P3_DB_Creation.sql`** in MySQL Workbench and run the entire script.
3. Verify row counts: `flipkart_products` = **32,895**, `category_catalog` = **9**, `seller_performance` = **7**.
4. Open **`P4_SQL_Analysis.sql`** to run all 18 business analysis queries.

### 3. Configure Database Credentials Securely
1. Copy `.env.example` and rename the copy to `.env`.
2. Enter your MySQL password inside `.env`:
   ```env
   MYSQL_USER=root
   MYSQL_PASSWORD=your_actual_mysql_password
   MYSQL_HOST=localhost
   MYSQL_PORT=3306
   MYSQL_DB=flipkart_db
   ```
   *(Your `.env` file is listed in `.gitignore`, so it will never be pushed to GitHub.)*

### 4. Run the Streamlit Dashboard
```bash
streamlit run app.py
```
The dashboard includes 6 pages:
- **Dashboard** — KPI cards & executive overview charts
- **Analysis** — Category, brand, pricing, discount, rating & seller deep-dive
- **Data Explorer** — Search, filter, inspect, and download CSV
- **CRUD Operations** — Create, Read, Update & Delete products directly in MySQL
- **SQL Query Explorer** — Run 16 predefined SQL queries with tables and charts
- **Business Insights** — Dynamically computed findings and dataset limitations

### 5. Build the Power BI Dashboard
Follow the step-by-step instructions and DAX measures in **`PowerBI_Dashboard_Guide.md`** to build all 3 pages:
1. **Product & Category Analysis** (Questions 1–4)
2. **Pricing & Discount Analysis** (Questions 5–9)
3. **Ratings & Seller Performance** (Questions 10–17)

---

## 💡 Key Business Insights (Highlights)

- **Electronics leads the catalog** with **19,882 products (60.4%)**, followed by Fashion (`6,571`) and Sports (`6,442`).
- **Average discount is 49.54%** (₹97,461.92 avg retail → ₹48,966.37 avg discount price); **69.9%** of products are discounted above 30%.
- **Overall rating averages 3.99 / 5.00**; **53.4%** of products are rated `4.0` or higher.
- **Stock availability:** **69.68%** In Stock, **20.12%** Limited Stock, **10.19%** Out of Stock.
- **Near-zero correlation** between rating and review count (`r = 0.0168`).

See **`Business_Insights_Report.md`** for full verified tables and recommendations.
