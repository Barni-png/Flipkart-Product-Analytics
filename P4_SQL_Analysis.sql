-- seller_performance-- ============================================================
-- Flipkart Product Analytics & Business Intelligence Dashboard
-- Phase 4: SQL Business Analysis (18 Queries)
-- ============================================================
-- Covers every requirement from the project document:
--   COUNT, SUM, AVG, MIN, MAX, WHERE, GROUP BY, HAVING,
--   ORDER BY, LIMIT, Subquery, UNION ALL, VIEW + JOIN, CASE
-- Prerequisite: Run P3_DB_Creation.sql first so flipkart_db exists.
-- ============================================================

USE flipkart_db;

-- ------------------------------------------------------------
-- Q1: Total number of product listings and average customer rating
-- Expected: Total_Products = 32895, Average_Rating = 3.99
-- ------------------------------------------------------------
SELECT
    COUNT(*) AS Total_Products,
    ROUND(AVG(Rating), 2) AS Average_Rating
FROM flipkart_products;

-- ------------------------------------------------------------
-- Q2: Minimum, maximum, and average retail price
-- Expected: Min = 2414.31, Max = 149978.54, Avg = 97461.92
-- ------------------------------------------------------------
SELECT
    MIN(Retail_Price) AS Min_Retail_Price,
    MAX(Retail_Price) AS Max_Retail_Price,
    ROUND(AVG(Retail_Price), 2) AS Avg_Retail_Price
FROM flipkart_products;

-- ------------------------------------------------------------
-- Q3: Minimum, maximum, and average discount percentage
-- Expected: Min = 0.00, Max = 99.66, Avg = 49.54
-- ------------------------------------------------------------
SELECT
    MIN(Discount_Percentage) AS Min_Discount_Pct,
    MAX(Discount_Percentage) AS Max_Discount_Pct,
    ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount_Pct
FROM flipkart_products;

-- ------------------------------------------------------------
-- Q4: Products with a discount percentage greater than 30%
-- Showing top 20 highest discounts here (total matching rows = 23008)
-- ------------------------------------------------------------
SELECT
    Product_ID,
    Product_Name,
    Category,
    Discount_Percentage
FROM flipkart_products
WHERE Discount_Percentage > 30
ORDER BY Discount_Percentage DESC
LIMIT 20;

-- ------------------------------------------------------------
-- Q5: Products with a customer rating of 4.0 or higher
-- Showing top 20 by rating & review count (total matching rows = 17571)
-- ------------------------------------------------------------
SELECT
    Product_ID,
    Product_Name,
    Category,
    Rating,
    Num_Reviews
FROM flipkart_products
WHERE Rating >= 4.0
ORDER BY Rating DESC, Num_Reviews DESC
LIMIT 20;

-- ------------------------------------------------------------
-- Q6: Number of product listings in each category and sub-category
-- ------------------------------------------------------------
SELECT
    Category,
    Sub_Category,
    COUNT(*) AS Product_Count
FROM flipkart_products
GROUP BY Category, Sub_Category
ORDER BY Category, Product_Count DESC;

-- ------------------------------------------------------------
-- Q7: Average discount percentage for each category
-- ------------------------------------------------------------
SELECT
    Category,
    ROUND(AVG(Retail_Price), 2) AS Avg_Retail_Price,
    ROUND(AVG(Discount_Price), 2) AS Avg_Discount_Price,
    ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount_Pct
FROM flipkart_products
GROUP BY Category
ORDER BY Avg_Discount_Pct DESC;

-- ------------------------------------------------------------
-- Q8: Categories having more than 100 product listings (HAVING)
-- Note: All 3 categories in this dataset exceed 100 products.
-- ------------------------------------------------------------
SELECT
    Category,
    COUNT(*) AS Product_Count
FROM flipkart_products
GROUP BY Category
HAVING COUNT(*) > 100
ORDER BY Product_Count DESC;

-- ------------------------------------------------------------
-- Q9: Brands having more than 10 product listings (HAVING)
-- Note: All 10 brands in this dataset exceed 10 products.
-- ------------------------------------------------------------
SELECT
    Brand,
    COUNT(*) AS Product_Count
FROM flipkart_products
GROUP BY Brand
HAVING COUNT(*) > 10
ORDER BY Product_Count DESC;

-- ------------------------------------------------------------
-- Q10: Top 10 products with the highest discount percentage
-- ------------------------------------------------------------
SELECT
    Product_ID,
    Product_Name,
    Brand,
    Retail_Price,
    Discount_Price,
    Discount_Percentage
FROM flipkart_products
ORDER BY Discount_Percentage DESC
LIMIT 10;

-- ------------------------------------------------------------
-- Q11: Compare sellers by average rating, total reviews & product count
-- ------------------------------------------------------------
SELECT
    Seller_Name,
    COUNT(*) AS Product_Count,
    ROUND(AVG(Rating), 2) AS Average_Rating,
    ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount_Pct,
    SUM(Num_Reviews) AS Total_Reviews
FROM flipkart_products
GROUP BY Seller_Name
ORDER BY Average_Rating DESC, Total_Reviews DESC;

-- ------------------------------------------------------------
-- Q12: Sellers with more than 10,000 total customer reviews (HAVING)
-- Note: All 7 sellers in this dataset exceed 10,000 total reviews.
-- ------------------------------------------------------------
SELECT
    Seller_Name,
    SUM(Num_Reviews) AS Total_Reviews
FROM flipkart_products
GROUP BY Seller_Name
HAVING SUM(Num_Reviews) > 10000
ORDER BY Total_Reviews DESC;

-- ------------------------------------------------------------
-- Q13: Products whose discount price is higher than the average (Subquery)
-- Showing top 20 here (total matching rows = 14751, avg = 48966.37)
-- ------------------------------------------------------------
SELECT
    Product_ID,
    Product_Name,
    Category,
    Discount_Price
FROM flipkart_products
WHERE Discount_Price > (
    SELECT AVG(Discount_Price)
    FROM flipkart_products
)
ORDER BY Discount_Price DESC
LIMIT 20;

-- ------------------------------------------------------------
-- Q14: Combine records using UNION ALL (with NULL for unavailable columns)
-- Note: Our project uses one main product table (flipkart_products) and
--       one lookup table (category_catalog). We add a Source_Table label
--       and use NULL for columns that do not exist in category_catalog.
-- ------------------------------------------------------------
(
    SELECT
        'flipkart_products' AS Source_Table,
        Product_ID,
        Product_Name,
        Category,
        Sub_Category,
        Seller_Name
    FROM flipkart_products
    LIMIT 10
)
UNION ALL
(
    SELECT
        'category_catalog' AS Source_Table,
        NULL AS Product_ID,
        NULL AS Product_Name,
        Category,
        Sub_Category,
        NULL AS Seller_Name
    FROM category_catalog
);

-- ------------------------------------------------------------
-- Q15: Join flipkart_products with seller_summary VIEW on Seller_Name
-- Displays product details alongside overall seller rating & review totals.
-- ------------------------------------------------------------
SELECT
    p.Product_Name,
    p.Rating,
    p.Num_Reviews,
    p.Stock_Status,
    s.Seller_Avg_Rating,
    s.Seller_Total_Reviews
FROM flipkart_products p
JOIN seller_summary s
    ON p.Seller_Name = s.Seller_Name
ORDER BY p.Num_Reviews DESC
LIMIT 20;

-- ============================================================
-- Bonus Queries (Helpful for Power BI Validation & Insights)
-- ============================================================

-- Q16: Product distribution across discount ranges (using CASE WHEN)
SELECT
    CASE
        WHEN Discount_Percentage < 20 THEN '0% - 19%'
        WHEN Discount_Percentage < 40 THEN '20% - 39%'
        WHEN Discount_Percentage < 60 THEN '40% - 59%'
        WHEN Discount_Percentage < 80 THEN '60% - 79%'
        ELSE '80% - 100%'
    END AS Discount_Range,
    COUNT(*) AS Product_Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM flipkart_products), 2) AS Share_Pct
FROM flipkart_products
GROUP BY Discount_Range
ORDER BY Discount_Range;

-- Q17: Stock availability breakdown by seller (In Stock / Limited / Out of Stock)
SELECT
    Seller_Name,
    SUM(CASE WHEN Stock_Status = 'In Stock' THEN 1 ELSE 0 END) AS In_Stock,
    SUM(CASE WHEN Stock_Status = 'Limited Stock' THEN 1 ELSE 0 END) AS Limited_Stock,
    SUM(CASE WHEN Stock_Status = 'Out of Stock' THEN 1 ELSE 0 END) AS Out_of_Stock,
    COUNT(*) AS Total_Products
FROM flipkart_products
GROUP BY Seller_Name
ORDER BY Total_Products DESC;

-- Q18: Top brands inside each category by product count
SELECT
    Category,
    Brand,
    COUNT(*) AS Product_Count
FROM flipkart_products
GROUP BY Category, Brand
ORDER BY Category, Product_Count DESC;
