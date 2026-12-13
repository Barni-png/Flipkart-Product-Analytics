# Power BI Dashboard Build Guide (Phase 6)
## Flipkart Product Analytics & Business Intelligence Dashboard

This beginner-friendly guide walks you step by step through building a **3-page, interactive Power BI dashboard** that answers **all 17 visualization questions** from the project Word document.

---

## 1. Connect Data to Power BI

You can connect using **either** option (Option A is simplest for beginners):

### Option A — Import Cleaned CSV (Recommended)
1. Open **Power BI Desktop**.
2. Click **Home → Get Data → Text/CSV**.
3. Select `other_products_cleaned.csv` and click **Load**.
4. Verify the table is named `flipkart_products` (rename it in the **Data** pane if needed by right-clicking → **Rename**).

### Option B — Connect Live to MySQL
1. Click **Home → Get Data → More… → Database → MySQL database**.
2. Server: `localhost` | Database: `flipkart_db`.
3. Select `flipkart_products` (and optionally `seller_performance`), then click **Load**.

### Data Model & Relationships Check (Avoid Many-to-Many!)
- If you load **only** `flipkart_products` (Option A), you do **not** need any table relationships at all — every visual aggregates cleanly with **zero duplicate counts**!
- If you also load `seller_performance` from MySQL:
  - Go to **Model view** (left sidebar).
  - Connect `seller_performance[Seller_Name]` (**1**) → `flipkart_products[Seller_Name]` (`*` Many).
  - Cross-filter direction: **Single**.
  - **Do NOT** connect `category_catalog` directly on `Category` (that creates a many-to-many relationship and causes wrong totals).

---

## 2. Recommended Report Theme Colors

Use this exact **Flipkart-inspired color palette** across all 3 pages (matches your Streamlit dashboard!):

| Role | Color Name | Hex Code |
| :--- | :--- | :--- |
| Primary | Flipkart Blue | `#2874F0` |
| Accent / Discounts | Flipkart Orange | `#FB641B` |
| Positive / In Stock / Excellent | Green | `#388E3C` |
| Warning / Limited / Average | Amber | `#FF9F00` |
| Alert / Out of Stock | Red | `#E53935` |
| Canvas Background | Soft Slate Gray | `#F5F7FA` |
| Card / Visual Background | White | `#FFFFFF` |

---

## 3. Create Calculated Columns (In `flipkart_products`)

Go to **Table view** → click **New column** and paste these one by one:

```dax
Discount Range =
SWITCH(
    TRUE(),
    flipkart_products[Discount_Percentage] < 20, "0% - 19%",
    flipkart_products[Discount_Percentage] < 40, "20% - 39%",
    flipkart_products[Discount_Percentage] < 60, "40% - 59%",
    flipkart_products[Discount_Percentage] < 80, "60% - 79%",
    "80% - 100%"
)
```

```dax
Rating Range =
SWITCH(
    TRUE(),
    flipkart_products[Rating] < 3.5, "3.0 - 3.4",
    flipkart_products[Rating] < 4.0, "3.5 - 3.9",
    flipkart_products[Rating] < 4.5, "4.0 - 4.4",
    "4.5 - 5.0"
)
```

---

## 4. Create DAX Measures

Right-click `flipkart_products` → **New measure** and add each measure below:

```dax
Total Products = COUNTROWS(flipkart_products)
```

```dax
Avg Rating = AVERAGE(flipkart_products[Rating])
```

```dax
Avg Retail Price = AVERAGE(flipkart_products[Retail_Price])
```

```dax
Avg Discount Price = AVERAGE(flipkart_products[Discount_Price])
```

```dax
Avg Discount % = AVERAGE(flipkart_products[Discount_Percentage]) / 100
```
*(Format as **Percentage** with 2 decimal places.)*

```dax
Total Reviews = SUM(flipkart_products[Num_Reviews])
```

```dax
In Stock Products =
CALCULATE(
    [Total Products],
    flipkart_products[Stock_Status] = "In Stock"
)
```

```dax
Out of Stock Products =
CALCULATE(
    [Total Products],
    flipkart_products[Stock_Status] = "Out of Stock"
)
```

```dax
Top Brand Rank In Category =
RANKX(
    ALLSELECTED(flipkart_products[Brand]),
    [Total Products],
    ,
    DESC,
    DENSE
)
```

### Quick Number Check (Use These to Verify Your KPI Cards!)
When no slicers are selected, your KPI cards should show:
- **Total Products:** `32,895`
- **Avg Rating:** `3.99`
- **Avg Discount %:** `49.54%`
- **Avg Retail Price:** `₹97,462`

---

## 5. Page 1 — Product & Category Analysis *(Questions 1–4)*

Rename bottom tab to: **`Product & Category`**

### Top Row: 4 KPI Cards
1. **Card 1:** Values → `Total Products` (`32,895`)
2. **Card 2:** Values → `Avg Rating` (`3.99`)
3. **Card 3:** Values → `Avg Discount %` (`49.54%`)
4. **Card 4:** Values → `Avg Retail Price` (`₹97.46K` or `₹97,462`)

### Slicers (Top or Left Panel)
- `Category` (Dropdown or Tile)
- `Sub_Category` (Dropdown)
- `Brand` (Dropdown)
- `Stock_Status` (Dropdown)

### Visuals on Page 1
| Question | Visual Type | Drag These Exact Fields |
| :--- | :--- | :--- |
| **Q1:** Total products by category & sub-category | **Clustered bar chart** | **Y-axis:** `Category`, `Sub_Category` (expand hierarchy) • **X-axis:** `Total Products` • **Tooltips:** `Avg Rating`, `Avg Discount %` |
| **Q2:** Highest & lowest product categories | **Clustered column chart** | **X-axis:** `Category` • **Y-axis:** `Total Products` • Enable **Data labels** (`Electronics`: 19,882; `Fashion`: 6,571; `Sports`: 6,442) |
| **Q3:** Top brands by product listings | **Clustered bar chart** | **Y-axis:** `Brand` • **X-axis:** `Total Products` • Sort descending (`Dell`: 3,348 highest) |
| **Q4:** Top 5 brands within each category | **Table** or **Clustered bar chart** | **Rows/Y-axis:** `Category`, `Brand` • **Values/X-axis:** `Total Products` • **Visual Filter:** Drag `Top Brand Rank In Category` to Filters on this visual → set **is less than or equal to `5`** → Apply filter. *(Note: Electronics has 6 brands, so this shows its top 5: Dell, Samsung, Apple, Philips, Sony; Fashion has 2 and Sports has 2.)* |

---

## 6. Page 2 — Pricing & Discount Analysis *(Questions 5–9)*

Rename bottom tab to: **`Pricing & Discounts`**

### Top Row: 4 KPI Cards
- `Avg Retail Price` (`₹97,462`)
- `Avg Discount Price` (`₹48,966`)
- `Avg Discount %` (`49.54%`)
- `Discount_Amount` (Average: `₹48,496`)

### Slicers
- `Category`, `Sub_Category`, `Brand`, `Retail_Price` (Between slider)

### Visuals on Page 2
| Question | Visual Type | Drag These Exact Fields |
| :--- | :--- | :--- |
| **Q5:** Avg retail price vs. avg discount price by category | **Clustered column chart** | **X-axis:** `Category` • **Y-axis:** `Avg Retail Price`, `Avg Discount Price` • Color: Blue `#2874F0` & Orange `#FB641B` |
| **Q6:** Categories with highest avg discount % | **Clustered bar chart** | **Y-axis:** `Category` • **X-axis:** `Avg Discount %` • Enable **Data labels** (`Sports`: 49.68% highest) |
| **Q7:** Top products by discount amount | **Table** | **Columns:** `Product_Name`, `Category`, `Retail_Price`, `Discount_Price`, `Discount_Amount`, `Discount_Percentage` • **Filter:** `Product_Name` → Top N → Top **10** by `Discount_Amount` (Sum) |
| **Q8:** Categories with highest avg discount price | **Clustered column chart** | **X-axis:** `Category` • **Y-axis:** `Avg Discount Price` • Enable **Data labels** (`Fashion`: ₹49,012 highest) |
| **Q9:** Product distribution across discount ranges | **Clustered column chart** | **X-axis:** `Discount Range` (calculated column) • **Y-axis:** `Total Products` • Sort by axis ascending (`0% - 19%` to `80% - 100%`) |

---

## 7. Page 3 — Ratings & Seller Performance *(Questions 10–17)*

Rename bottom tab to: **`Ratings & Sellers`**

### Top Row: 4 KPI Cards
- `Avg Rating` (`3.99`)
- `Total Reviews` (`331.15M`)
- `In Stock Products` (`22,922`)
- `Out of Stock Products` (`3,353`)

### Slicers
- `Category`, `Seller_Name`, `Rating` (Between slider), `Stock_Status`

### Visuals on Page 3
| Question | Visual Type | Drag These Exact Fields |
| :--- | :--- | :--- |
| **Q10:** Rating distribution | **Donut chart** (or Column chart) | **Legend/X-axis:** `Rating_Category` (or `Rating Range`) • **Values/Y-axis:** `Total Products` |
| **Q11:** Avg rating by category | **Clustered bar chart** | **Y-axis:** `Category` • **X-axis:** `Avg Rating` • Set X-axis range `3.5` to `4.2` so small differences are readable |
| **Q12:** Top products by customer reviews | **Table** | **Columns:** `Product_Name`, `Category`, `Brand`, `Rating`, `Num_Reviews`, `Seller_Name` • **Filter:** `Product_Name` → Top N → Top **10** by `Num_Reviews` (Sum) |
| **Q13:** Relationship between ratings & review counts | **Scatter chart** | **X-axis:** `Rating` (Don't summarize) • **Y-axis:** `Num_Reviews` (Don't summarize) • **Values:** `Product_ID` • **Legend:** `Category` • **Tooltips:** `Product_Name` |
| **Q14:** Seller-wise product listings | **Clustered bar chart** | **Y-axis:** `Seller_Name` • **X-axis:** `Total Products` • Sort descending (`OmniTechRetail`: 6,636 highest) |
| **Q15:** Seller rating comparison | **Clustered column chart** | **X-axis:** `Seller_Name` • **Y-axis:** `Avg Rating` • Enable **Data labels** |
| **Q16:** Avg seller discount | **Clustered bar chart** | **Y-axis:** `Seller_Name` • **X-axis:** `Avg Discount %` • Enable **Data labels** (`SuperComNet`: 50.14% highest) |
| **Q17:** In-stock vs. out-of-stock by seller | **Stacked bar chart** | **Y-axis:** `Seller_Name` • **X-axis:** `Total Products` • **Legend:** `Stock_Status` • Colors: Green (`In Stock`), Amber (`Limited Stock`), Red (`Out of Stock`) |

---

## 8. Final Polish Checklist Before Saving `.pbix`
- [ ] Save file as `Flipkart_Analytics_Dashboard.pbix` inside your project folder.
- [ ] Turn on **Page titles** and align visuals on a clean grid with equal spacing.
- [ ] Turn off unnecessary chart backgrounds/borders where they feel cluttered; keep soft drop shadows subtle.
- [ ] Test slicers on every page (click `Electronics` → confirm KPI cards & all visuals update cleanly).
- [ ] Take screenshots of all 3 pages to include in your final submission or presentation!
