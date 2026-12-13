# Business Insights Report
## Flipkart Product Analytics & Business Intelligence Dashboard

> All statistics in this report are verified directly from the cleaned dataset (`other_products_cleaned.csv`, **32,895 valid product listings**).

---

## 1. Executive Summary

An end-to-end analytics pipeline was built using **Python (Pandas, Matplotlib, Seaborn)**, **MySQL**, **Streamlit**, and **Power BI** to analyze Flipkart product listings across catalog structure, pricing, discounting, customer ratings, reviews, and seller performance.

| Key Metric | Verified Value |
| :--- | :--- |
| Total Raw Records | 33,334 |
| Valid Cleaned Records | **32,895** *(439 post-imputation invalid price rows dropped)* |
| Total Customer Reviews | **331,147,123** |
| Average Customer Rating | **3.99 / 5.00** |
| Average Retail Price | **₹97,461.92** |
| Average Discount Price | **₹48,966.37** |
| Average Discount Percentage | **49.54%** |
| Average Discount Amount | **₹48,495.55** |
| In Stock Products | **22,922 (69.68%)** |
| Limited Stock Products | **6,620 (20.12%)** |
| Out of Stock Products | **3,353 (10.19%)** |

---

## 2. Category & Sub-Category Performance

| Category | Products | Share | Avg Retail Price | Avg Discount Price | Avg Discount % | Avg Rating | Total Reviews |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Electronics** | 19,882 | 60.4% | ₹97,541.54 | ₹48,988.99 | 49.54% | 3.99 | 200,395,088 |
| **Fashion** | 6,571 | 20.0% | ₹97,208.41 | ₹49,011.55 | 49.39% | 3.99 | 66,199,904 |
| **Sports** | 6,442 | 19.6% | ₹97,474.75 | ₹48,850.47 | 49.68% | 4.00 | 64,552,131 |

- **Electronics dominates the catalog** with **60.4% of all listings** (`19,882` products), roughly 3× larger than Fashion or Sports.
- Within sub-categories, **Audio** is the largest (`6,553` products), followed by **Laptops** (`3,348`), **Wearables** (`3,341`), **Footwear** (`3,330`), and **Mobiles** (`3,330`).
- **Brand distribution is balanced:** All 10 brands have between `3,187` (`Cosco`) and `3,348` (`Dell`) listings.

---

## 3. Pricing & Discount Strategy

- **Deep discounting across all ranges:**
  - `0% – 19%`: **6,547** products
  - `20% – 39%`: **6,731** products
  - `40% – 59%`: **6,665** products
  - `60% – 79%`: **6,680** products
  - `80% – 100%`: **6,272** products
- **23,008 products (69.9%)** carry discounts above **30%**.
- **Average discount % is nearly uniform across categories** (`49.39%` to `49.68%`), meaning promotional depth is not heavily differentiated by category.
- **Highest discount percentage product:** *Nike Leather Cricket Bat Top Grade (84178)* at **99.66%** off (₹148,778.17 → ₹511.07).
- **Highest discount amount product:** *Realme Wireless Earbuds Air 5 (78390)* at **₹148,909.90** off (₹149,777.05 → ₹867.15).

---

## 4. Ratings, Reviews & Customer Satisfaction

- **Rating category breakdown:**
  - **Average (3.0–3.9):** `15,324` products (**46.58%**)
  - **Good (4.0–4.4):** `8,896` products (**27.04%**)
  - **Excellent (4.5–5.0):** `8,675` products (**26.37%**)
- **Over half the catalog (`17,571` products, 53.4%)** achieves a rating of `4.0` or higher.
- **Near-zero correlations discovered:**
  - `Rating` vs. `Num_Reviews`: **r = 0.0168** (popular products are not necessarily rated higher).
  - `Rating` vs. `Discount_Percentage`: **r = -0.0051** (deeper discounts do not correlate with lower or higher customer ratings).

---

## 5. Seller Performance & Stock Health

| Seller Name | Products | Avg Rating | Avg Discount % | Total Reviews | In Stock | Limited Stock | Out of Stock |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **OmniTechRetail** | 6,636 | 3.99 | 49.13% | 67,055,331 | 4,562 | 1,373 | 701 |
| **SuperComNet** | 6,610 | 4.00 | 50.14% | 66,294,783 | 4,643 | 1,352 | 615 |
| **PrimeSportsHub** | 6,603 | 3.99 | 49.30% | 65,946,609 | 4,619 | 1,296 | 688 |
| **Flashstar Commerce** | 3,303 | 3.98 | 50.06% | 33,446,892 | 2,319 | 635 | 349 |
| **ApparelKing** | 3,284 | 3.99 | 49.75% | 32,760,332 | 2,317 | 636 | 331 |
| **RetailNet** | 3,261 | 4.00 | 49.11% | 33,130,840 | 2,256 | 677 | 328 |
| **TechGlobe** | 3,198 | 3.99 | 49.35% | 32,512,336 | 2,206 | 651 | 341 |

- **Top 3 sellers** (`OmniTechRetail`, `SuperComNet`, `PrimeSportsHub`) each list ~**6,600 products** (~2× the volume of the remaining 4 sellers).
- **Highest average discount:** `SuperComNet` (**50.14%**).
- **Consistent service quality:** Average ratings across all 7 sellers are tightly clustered between `3.98` and `4.00`.
- **Restocking opportunity:** **3,353 products (10.19%)** are currently `Out of Stock` and **6,620 (20.12%)** are `Limited Stock` across all sellers.

---

## 6. Actionable Business Recommendations

1. **Prioritize inventory restocking for high-demand items:** Set automated alerts for `Out of Stock` and `Limited Stock` products (30.3% of the catalog combined), starting with items rated `≥ 4.5`.
2. **Optimize extreme discounts (> 80%):** Review the **6,272 products** discounted by 80%–100% to verify margins and prevent unsustainable markdowns.
3. **Expand Fashion & Sports assortment:** Electronics accounts for 60.4% of listings; growing Fashion and Sports reduces category concentration risk.
4. **Target quality improvements on `Average`-rated items:** Nearly half (`46.58%`) of products sit between 3.0 and 3.9 stars — analyzing customer feedback for these SKUs offers the biggest upside to overall satisfaction.
5. **Strengthen seller SLAs:** Monitor `Out of Stock` counts across the top 3 high-volume sellers (`OmniTechRetail`: 701, `PrimeSportsHub`: 688, `SuperComNet`: 615).

---

## 7. Data Limitations (Transparency Note)

- **Single source CSV:** Only `flipkart_other_products.csv` was provided (no separate URL or timestamp table).
- **No date column:** Time-series sales/trend analysis cannot be performed without inventing dates.
- **439 rows dropped during cleaning:** Rows with missing `retail_price` whose `discount_price` exceeded the subcategory median retail price were dropped to prevent negative discounts.
- **Synthetic/uniform traits:** Near-uniform distributions across brands, discount bands, and review counts suggest a simulated dataset; insights reflect actual values in the data rather than causal marketplace claims.
