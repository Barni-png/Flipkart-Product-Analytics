-- ============================================================
-- Flipkart Product Analytics & Business Intelligence Dashboard
-- Phase 3: MySQL Database Design & Table Creation
-- ============================================================
-- How to run this file in MySQL Workbench:
-- 1. Copy 'other_products_cleaned.csv' into MySQL's Uploads folder:
--    C:\ProgramData\MySQL\MySQL Server 8.0\Uploads\
-- 2. Open this script in MySQL Workbench and click the lightning icon (Run All).
-- Note: On Windows CSV files use '\r\n' line endings.
--       If you run on Mac/Linux, change LINES TERMINATED BY '\r\n' to '\n'.
-- ============================================================

-- Step 1: Create the database (only if it does not already exist)
CREATE DATABASE IF NOT EXISTS flipkart_db;
USE flipkart_db;

-- Step 2: Drop old tables/views safely so this script can be re-run cleanly
DROP VIEW IF EXISTS seller_summary;
DROP TABLE IF EXISTS category_catalog;
DROP TABLE IF EXISTS seller_performance;
DROP TABLE IF EXISTS flipkart_products;

-- Step 3: Create the main product table with proper data types & Primary Key
CREATE TABLE flipkart_products (
    Product_ID          INT PRIMARY KEY,
    Product_Name        VARCHAR(150) NOT NULL,
    Category            VARCHAR(50)  NOT NULL,
    Sub_Category        VARCHAR(50)  NOT NULL,
    Brand               VARCHAR(50)  NOT NULL,
    Retail_Price        DECIMAL(10, 2) NOT NULL,
    Discount_Price      DECIMAL(10, 2) NOT NULL,
    Discount_Percentage DECIMAL(5, 2)  NOT NULL,
    Discount_Amount     DECIMAL(10, 2) NOT NULL,
    Price_Difference    DECIMAL(10, 2) NOT NULL,
    Rating              DECIMAL(3, 2)  NOT NULL,
    Num_Reviews         INT NOT NULL,
    Seller_Name         VARCHAR(100) NOT NULL,
    Stock_Status        VARCHAR(30)  NOT NULL,
    Rating_Category     VARCHAR(20)  NOT NULL
);

-- Step 4: Load the cleaned CSV file into flipkart_products
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/other_products_cleaned.csv'
INTO TABLE flipkart_products
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Product_ID,
    Product_Name,
    Category,
    Sub_Category,
    Brand,
    Retail_Price,
    Discount_Price,
    Discount_Percentage,
    Discount_Amount,
    Price_Difference,
    Rating,
    Num_Reviews,
    Seller_Name,
    Stock_Status,
    Rating_Category
);

-- Note: If LOAD DATA INFILE shows a 'secure-file-priv' error,
-- check the allowed folder using: SHOW VARIABLES LIKE 'secure_file_priv';
-- and place 'other_products_cleaned.csv' inside that folder.

-- Step 5: Create category_catalog table (unique category & sub-category pairs)
-- Note: Since we only have one source CSV (no product_url column exists),
--       we store the unique category/subcategory combinations here.
CREATE TABLE category_catalog (
    Catalog_ID   INT AUTO_INCREMENT PRIMARY KEY,
    Category     VARCHAR(50) NOT NULL,
    Sub_Category VARCHAR(50) NOT NULL
);

INSERT INTO category_catalog (Category, Sub_Category)
SELECT DISTINCT
    Category,
    Sub_Category
FROM flipkart_products
ORDER BY Category, Sub_Category;

-- Step 6: Create seller_performance table (one summary row per seller)
CREATE TABLE seller_performance (
    Seller_Name    VARCHAR(100) PRIMARY KEY,
    Product_Count  INT NOT NULL,
    Avg_Rating     DECIMAL(3, 2) NOT NULL,
    Avg_Discount   DECIMAL(5, 2) NOT NULL,
    Total_Reviews  BIGINT NOT NULL
);

INSERT INTO seller_performance (Seller_Name, Product_Count, Avg_Rating, Avg_Discount, Total_Reviews)
SELECT
    Seller_Name,
    COUNT(*) AS Product_Count,
    ROUND(AVG(Rating), 2) AS Avg_Rating,
    ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount,
    SUM(Num_Reviews) AS Total_Reviews
FROM flipkart_products
GROUP BY Seller_Name
ORDER BY Product_Count DESC;

-- Step 7: Create seller_summary VIEW (required for Phase 4 Question 15)
-- A VIEW is a saved virtual table that always shows up-to-date seller totals.
CREATE OR REPLACE VIEW seller_summary AS
SELECT
    Seller_Name,
    COUNT(*) AS Seller_Product_Count,
    ROUND(AVG(Rating), 2) AS Seller_Avg_Rating,
    SUM(Num_Reviews) AS Seller_Total_Reviews,
    ROUND(AVG(Discount_Percentage), 2) AS Seller_Avg_Discount
FROM flipkart_products
GROUP BY Seller_Name;

-- ============================================================
-- Step 8: Data Validation Checks (verify after import)
-- ============================================================

-- 1. Check row counts
-- Expected: flipkart_products = 32895, category_catalog = 9, seller_performance = 7
SELECT 'flipkart_products'  AS Table_Name, COUNT(*) AS Row_Count FROM flipkart_products
UNION ALL
SELECT 'category_catalog'   AS Table_Name, COUNT(*) AS Row_Count FROM category_catalog
UNION ALL
SELECT 'seller_performance' AS Table_Name, COUNT(*) AS Row_Count FROM seller_performance;

-- 2. Check for hidden carriage return (\r) characters in Rating_Category
SELECT DISTINCT Rating_Category, LENGTH(Rating_Category) AS Char_Length
FROM flipkart_products;

-- 3. Check for invalid prices, ratings, or negative reviews (all should be 0)
SELECT
    SUM(CASE WHEN Retail_Price <= 0 THEN 1 ELSE 0 END) AS Invalid_Retail_Price,
    SUM(CASE WHEN Discount_Price > Retail_Price THEN 1 ELSE 0 END) AS Discount_Higher_Than_Retail,
    SUM(CASE WHEN Rating < 0 OR Rating > 5 THEN 1 ELSE 0 END) AS Invalid_Rating,
    SUM(CASE WHEN Num_Reviews < 0 THEN 1 ELSE 0 END) AS Negative_Reviews
FROM flipkart_products;

-- 4. Preview tables
SELECT * FROM flipkart_products LIMIT 5;
SELECT * FROM category_catalog;
SELECT * FROM seller_performance;
SELECT * FROM seller_summary;
