"""
Flipkart Product Analytics & Business Intelligence Dashboard
Phase 5: Interactive Multi-Page Streamlit Application

How to run:
    1. Copy .env.example to .env and enter your MySQL password.
    2. Make sure P3_DB_Creation.sql has been executed in MySQL Workbench.
    3. Run:  streamlit run app.py
"""

import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from streamlit_option_menu import option_menu


# ============================================================
# 1. PAGE CONFIG & THEME STYLING
# ============================================================

st.set_page_config(
    page_title="Flipkart Product Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Consistent Flipkart-inspired color palette
PRIMARY_BLUE = "#2874F0"
ACCENT_ORANGE = "#FB641B"
ACCENT_GREEN = "#388E3C"
ACCENT_AMBER = "#FF9F00"
ACCENT_RED = "#E53935"
COLOR_SEQ = [PRIMARY_BLUE, ACCENT_ORANGE, ACCENT_GREEN, ACCENT_AMBER, "#6366F1", "#0EA5E9", "#14B8A6"]

st.markdown(
    """
    <style>
        .main .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
        }
        .hero-header {
            background: linear-gradient(90deg, #2874F0 0%, #1E5BBF 100%);
            color: white;
            padding: 1.2rem 1.6rem;
            border-radius: 12px;
            margin-bottom: 1.2rem;
        }
        .hero-header h1 {
            color: white;
            margin: 0;
            font-size: 1.7rem;
            font-weight: 700;
        }
        .hero-header p {
            color: #E0ECFF;
            margin: 0.25rem 0 0 0;
            font-size: 0.95rem;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-top: 4px solid #2874F0;
            border-radius: 10px;
            padding: 1rem 1.2rem;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        }
        .kpi-card.orange { border-top-color: #FB641B; }
        .kpi-card.green  { border-top-color: #388E3C; }
        .kpi-card.amber  { border-top-color: #FF9F00; }
        .kpi-label {
            color: #6B7280;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 0.25rem;
        }
        .kpi-value {
            color: #111827;
            font-size: 1.6rem;
            font-weight: 700;
            margin: 0;
        }
        .insight-box {
            background: #FFFFFF;
            border-left: 4px solid #2874F0;
            border-radius: 8px;
            padding: 0.9rem 1.1rem;
            margin-bottom: 0.8rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
        }
        .insight-box.orange { border-left-color: #FB641B; }
        .insight-box.green  { border-left-color: #388E3C; }
        .insight-box.amber  { border-left-color: #FF9F00; }
    </style>
    """,
    unsafe_allow_html=True,
)


def show_header(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="hero-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_kpi_card(label: str, value: str, accent: str = ""):
    st.markdown(
        f"""
        <div class="kpi-card {accent}">
            <div class="kpi-label">{label}</div>
            <p class="kpi-value">{value}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def classify_rating(rating: float) -> str:
    """Match the exact Rating_Category rules from Phase 2 cleaning."""
    if rating >= 4.5:
        return "Excellent"
    elif rating >= 4.0:
        return "Good"
    return "Average"


# ============================================================
# 2. SECURE DATABASE CONNECTION (NO HARDCODED PASSWORD)
# ============================================================

def load_local_env():
    """Simple reader for a local .env file so passwords stay out of app.py."""
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_db_setting(key: str, default: str = "") -> str:
    """Read setting from Streamlit secrets or environment variables."""
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)


@st.cache_resource
def get_engine():
    """Create a reusable SQLAlchemy MySQL engine."""
    load_local_env()
    db_user = get_db_setting("MYSQL_USER", "root")
    db_password = get_db_setting("MYSQL_PASSWORD", "")
    db_host = get_db_setting("MYSQL_HOST", "localhost")
    db_port = get_db_setting("MYSQL_PORT", "3306")
    db_name = get_db_setting("MYSQL_DB", "flipkart_db")

    url = (
        f"mysql+pymysql://{db_user}:{quote_plus(db_password)}"
        f"@{db_host}:{db_port}/{db_name}"
    )
    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=300)
def load_products(_engine) -> pd.DataFrame:
    """Load flipkart_products from MySQL and cache for 5 minutes."""
    return pd.read_sql("SELECT * FROM flipkart_products", _engine)


def run_sql_query(engine, sql: str) -> pd.DataFrame:
    """Execute a read-only SQL query and return results as a DataFrame."""
    return pd.read_sql(sql, engine)


# Connect to MySQL safely
try:
    engine = get_engine()
    df = load_products(engine)
except Exception as err:
    show_header(
        "Flipkart Product Analytics Dashboard",
        "Database connection required to load product data",
    )
    st.error(f"Could not connect to MySQL database `flipkart_db`. Details: {err}")
    st.info(
        "**Quick setup checklist:**\n"
        "1. Make sure MySQL Server is running.\n"
        "2. Run `P3_DB_Creation.sql` in MySQL Workbench.\n"
        "3. Copy `.env.example` to `.env` in this folder and set your `MYSQL_PASSWORD`.\n"
        "4. Restart the app with `streamlit run app.py`."
    )
    st.stop()


# ============================================================
# 3. SIDEBAR NAVIGATION & DYNAMIC FILTERS
# ============================================================

with st.sidebar:
    st.markdown("## 🛒 Flipkart Analytics")
    st.caption("Product & Business Intelligence")

    selected_page = option_menu(
        menu_title="Navigation",
        options=[
            "Dashboard",
            "Analysis",
            "Data Explorer",
            "CRUD Operations",
            "SQL Query Explorer",
            "Business Insights",
        ],
        icons=[
            "speedometer2",
            "bar-chart-line",
            "table",
            "pencil-square",
            "database",
            "lightbulb",
        ],
        menu_icon="grid-fill",
        default_index=0,
        styles={
            "container": {"padding": "4px", "background-color": "#FFFFFF"},
            "icon": {"color": PRIMARY_BLUE, "font-size": "15px"},
            "nav-link": {"font-size": "14px", "text-align": "left", "margin": "2px 0"},
            "nav-link-selected": {"background-color": PRIMARY_BLUE, "color": "white"},
        },
    )

    st.markdown("---")
    st.markdown("### 🎛️ Global Filters")

    all_categories = sorted(df["Category"].dropna().unique().tolist())
    sel_categories = st.multiselect("Category", all_categories)

    # Narrow sub-category options based on selected categories
    sub_source = df[df["Category"].isin(sel_categories)] if sel_categories else df
    sel_subcategories = st.multiselect(
        "Sub-Category", sorted(sub_source["Sub_Category"].dropna().unique().tolist())
    )

    sel_brands = st.multiselect("Brand", sorted(df["Brand"].dropna().unique().tolist()))
    sel_sellers = st.multiselect("Seller", sorted(df["Seller_Name"].dropna().unique().tolist()))
    sel_stock = st.multiselect("Stock Status", sorted(df["Stock_Status"].dropna().unique().tolist()))

    min_rating, max_rating = float(df["Rating"].min()), float(df["Rating"].max())
    rating_range = st.slider(
        "Rating Range", min_rating, max_rating, (min_rating, max_rating), step=0.1
    )

    min_price, max_price = float(df["Retail_Price"].min()), float(df["Retail_Price"].max())
    price_range = st.slider(
        "Retail Price (₹)", min_price, max_price, (min_price, max_price)
    )

    disc_range = st.slider("Discount Percentage (%)", 0.0, 100.0, (0.0, 100.0), step=1.0)


# Apply all active filters
filtered_df = df.copy()
if sel_categories:
    filtered_df = filtered_df[filtered_df["Category"].isin(sel_categories)]
if sel_subcategories:
    filtered_df = filtered_df[filtered_df["Sub_Category"].isin(sel_subcategories)]
if sel_brands:
    filtered_df = filtered_df[filtered_df["Brand"].isin(sel_brands)]
if sel_sellers:
    filtered_df = filtered_df[filtered_df["Seller_Name"].isin(sel_sellers)]
if sel_stock:
    filtered_df = filtered_df[filtered_df["Stock_Status"].isin(sel_stock)]

filtered_df = filtered_df[
    filtered_df["Rating"].between(rating_range[0], rating_range[1])
    & filtered_df["Retail_Price"].between(price_range[0], price_range[1])
    & filtered_df["Discount_Percentage"].between(disc_range[0], disc_range[1])
]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(filtered_df):,}** of **{len(df):,}** products")


def guard_empty_data() -> bool:
    """Stop rendering charts cleanly if active filters match 0 rows."""
    if filtered_df.empty:
        st.warning("No products match your current filters. Please relax one or more sidebar filters.")
        return True
    return False


# ============================================================
# 4. PAGE 1 — DASHBOARD
# ============================================================

if selected_page == "Dashboard":
    show_header(
        "🛒 Flipkart Product Analytics Dashboard",
        "Executive KPI overview connected live to MySQL (flipkart_db)",
    )

    if not guard_empty_data():
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            show_kpi_card("Total Products", f"{len(filtered_df):,}")
        with c2:
            show_kpi_card("Average Rating", f"{filtered_df['Rating'].mean():.2f} / 5.0", "green")
        with c3:
            show_kpi_card("Average Discount", f"{filtered_df['Discount_Percentage'].mean():.2f}%", "orange")
        with c4:
            show_kpi_card("Average Retail Price", f"₹{filtered_df['Retail_Price'].mean():,.0f}", "amber")

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            cat_df = (
                filtered_df.groupby("Category", as_index=False)
                .size()
                .rename(columns={"size": "Products"})
                .sort_values("Products", ascending=False)
            )
            fig_cat = px.bar(
                cat_df,
                x="Category",
                y="Products",
                color="Category",
                text="Products",
                title="Products by Category",
                template="plotly_white",
                color_discrete_sequence=COLOR_SEQ,
            )
            fig_cat.update_traces(texttemplate="%{text:,}", textposition="outside")
            fig_cat.update_layout(showlegend=False)
            st.plotly_chart(fig_cat, use_container_width=True)

        with col2:
            stock_df = (
                filtered_df.groupby("Stock_Status", as_index=False)
                .size()
                .rename(columns={"size": "Count"})
            )
            fig_stock = px.pie(
                stock_df,
                names="Stock_Status",
                values="Count",
                hole=0.5,
                title="Stock Status Distribution",
                template="plotly_white",
                color="Stock_Status",
                color_discrete_map={
                    "In Stock": ACCENT_GREEN,
                    "Limited Stock": ACCENT_AMBER,
                    "Out of Stock": ACCENT_RED,
                },
            )
            st.plotly_chart(fig_stock, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            rating_cat_df = (
                filtered_df.groupby("Rating_Category", as_index=False)
                .size()
                .rename(columns={"size": "Count"})
            )
            fig_rc = px.pie(
                rating_cat_df,
                names="Rating_Category",
                values="Count",
                hole=0.5,
                title="Rating Category Distribution",
                template="plotly_white",
                color="Rating_Category",
                color_discrete_map={
                    "Excellent": ACCENT_GREEN,
                    "Good": PRIMARY_BLUE,
                    "Average": ACCENT_AMBER,
                },
            )
            st.plotly_chart(fig_rc, use_container_width=True)

        with col4:
            brand_df = (
                filtered_df.groupby("Brand", as_index=False)
                .size()
                .rename(columns={"size": "Products"})
                .sort_values("Products", ascending=False)
                .head(10)
            )
            fig_brand = px.bar(
                brand_df,
                x="Products",
                y="Brand",
                orientation="h",
                title="Top 10 Brands by Listings",
                template="plotly_white",
                color="Products",
                color_continuous_scale="Blues",
            )
            fig_brand.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False)
            st.plotly_chart(fig_brand, use_container_width=True)


# ============================================================
# 5. PAGE 2 — DETAILED BUSINESS ANALYSIS
# ============================================================

elif selected_page == "Analysis":
    show_header(
        "📊 Complete Business Analysis",
        "Product, pricing, discount, customer rating, and seller performance deep-dive",
    )

    if not guard_empty_data():
        tab1, tab2, tab3, tab4 = st.tabs(
            ["📦 Category & Brand", "💰 Pricing & Discount", "⭐ Ratings & Reviews", "🏪 Seller Performance"]
        )

        with tab1:
            c1, c2 = st.columns(2)
            with c1:
                sub_df = (
                    filtered_df.groupby(["Category", "Sub_Category"], as_index=False)
                    .size()
                    .rename(columns={"size": "Products"})
                    .sort_values("Products", ascending=False)
                )
                fig_sub = px.bar(
                    sub_df,
                    x="Products",
                    y="Sub_Category",
                    color="Category",
                    orientation="h",
                    title="Products by Sub-Category",
                    template="plotly_white",
                    color_discrete_sequence=COLOR_SEQ,
                )
                fig_sub.update_layout(yaxis={"categoryorder": "total ascending"})
                st.plotly_chart(fig_sub, use_container_width=True)

            with c2:
                cb_df = (
                    filtered_df.groupby(["Category", "Brand"], as_index=False)
                    .size()
                    .rename(columns={"size": "Products"})
                    .sort_values(["Category", "Products"], ascending=[True, False])
                )
                fig_cb = px.bar(
                    cb_df,
                    x="Brand",
                    y="Products",
                    color="Category",
                    title="Brands Across Product Categories",
                    template="plotly_white",
                    color_discrete_sequence=COLOR_SEQ,
                )
                st.plotly_chart(fig_cb, use_container_width=True)

        with tab2:
            c1, c2 = st.columns(2)
            with c1:
                price_df = (
                    filtered_df.groupby("Category", as_index=False)[["Retail_Price", "Discount_Price"]]
                    .mean()
                    .round(2)
                )
                fig_price = px.bar(
                    price_df,
                    x="Category",
                    y=["Retail_Price", "Discount_Price"],
                    barmode="group",
                    title="Average Retail Price vs. Discount Price by Category",
                    template="plotly_white",
                    color_discrete_sequence=[PRIMARY_BLUE, ACCENT_ORANGE],
                )
                st.plotly_chart(fig_price, use_container_width=True)

            with c2:
                fig_disc = px.histogram(
                    filtered_df,
                    x="Discount_Percentage",
                    nbins=20,
                    title="Discount Percentage Distribution",
                    template="plotly_white",
                    color_discrete_sequence=[PRIMARY_BLUE],
                )
                st.plotly_chart(fig_disc, use_container_width=True)

            st.subheader("Top 10 Products by Discount Percentage")
            top_disc = (
                filtered_df.sort_values("Discount_Percentage", ascending=False)[
                    ["Product_ID", "Product_Name", "Brand", "Category", "Retail_Price", "Discount_Price", "Discount_Percentage", "Rating"]
                ]
                .head(10)
            )
            st.dataframe(top_disc, use_container_width=True, hide_index=True)

        with tab3:
            c1, c2 = st.columns(2)
            with c1:
                fig_rating = px.histogram(
                    filtered_df,
                    x="Rating",
                    nbins=20,
                    title="Product Rating Distribution",
                    template="plotly_white",
                    color_discrete_sequence=[ACCENT_GREEN],
                )
                st.plotly_chart(fig_rating, use_container_width=True)

            with c2:
                # Sample up to 600 products so the scatter chart stays fast & readable
                sample_df = filtered_df.sample(min(len(filtered_df), 600), random_state=42)
                fig_scatter = px.scatter(
                    sample_df,
                    x="Rating",
                    y="Num_Reviews",
                    color="Category",
                    hover_name="Product_Name",
                    title="Rating vs. Number of Reviews (Sample)",
                    template="plotly_white",
                    color_discrete_sequence=COLOR_SEQ,
                    opacity=0.7,
                )
                st.plotly_chart(fig_scatter, use_container_width=True)

            st.subheader("Top 10 Most Reviewed Products")
            top_rev = (
                filtered_df.sort_values("Num_Reviews", ascending=False)[
                    ["Product_ID", "Product_Name", "Category", "Brand", "Rating", "Num_Reviews", "Seller_Name"]
                ]
                .head(10)
            )
            st.dataframe(top_rev, use_container_width=True, hide_index=True)

        with tab4:
            seller_df = (
                filtered_df.groupby("Seller_Name", as_index=False)
                .agg(
                    Products=("Product_ID", "count"),
                    Avg_Rating=("Rating", "mean"),
                    Avg_Discount=("Discount_Percentage", "mean"),
                    Total_Reviews=("Num_Reviews", "sum"),
                )
                .round(2)
                .sort_values("Products", ascending=False)
            )

            c1, c2 = st.columns(2)
            with c1:
                fig_s1 = px.bar(
                    seller_df,
                    x="Seller_Name",
                    y="Products",
                    color="Seller_Name",
                    title="Product Listings by Seller",
                    template="plotly_white",
                    color_discrete_sequence=COLOR_SEQ,
                )
                fig_s1.update_layout(showlegend=False)
                st.plotly_chart(fig_s1, use_container_width=True)

            with c2:
                stock_seller = (
                    filtered_df.groupby(["Seller_Name", "Stock_Status"], as_index=False)
                    .size()
                    .rename(columns={"size": "Count"})
                )
                fig_s2 = px.bar(
                    stock_seller,
                    x="Seller_Name",
                    y="Count",
                    color="Stock_Status",
                    title="Stock Availability by Seller",
                    template="plotly_white",
                    barmode="stack",
                    color_discrete_map={
                        "In Stock": ACCENT_GREEN,
                        "Limited Stock": ACCENT_AMBER,
                        "Out of Stock": ACCENT_RED,
                    },
                )
                st.plotly_chart(fig_s2, use_container_width=True)

            st.subheader("Seller Performance Summary Table")
            st.dataframe(seller_df, use_container_width=True, hide_index=True)


# ============================================================
# 6. PAGE 3 — DATA EXPLORER
# ============================================================

elif selected_page == "Data Explorer":
    show_header(
        "🔎 Interactive Data Explorer",
        "Search, inspect, and export filtered Flipkart product records",
    )

    if not guard_empty_data():
        search_text = st.text_input(
            "Search by Product Name, Brand, Seller, or Product ID",
            placeholder="e.g., Apple, Dell, SuperComNet, 66667",
        ).strip()

        view_df = filtered_df.copy()
        if search_text:
            mask = (
                view_df["Product_Name"].astype(str).str.contains(search_text, case=False, na=False)
                | view_df["Brand"].astype(str).str.contains(search_text, case=False, na=False)
                | view_df["Seller_Name"].astype(str).str.contains(search_text, case=False, na=False)
                | view_df["Product_ID"].astype(str).str.contains(search_text, case=False, na=False)
            )
            view_df = view_df[mask]

        col_info, col_dl = st.columns([3, 1])
        with col_info:
            st.write(f"Displaying **{len(view_df):,}** matching products.")
        with col_dl:
            csv_bytes = view_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download Filtered CSV",
                data=csv_bytes,
                file_name="flipkart_filtered.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.dataframe(view_df, use_container_width=True, hide_index=True)


# ============================================================
# 7. PAGE 4 — CRUD OPERATIONS (MySQL)
# ============================================================

elif selected_page == "CRUD Operations":
    show_header(
        "🛠️ Product CRUD Operations",
        "Create, Read, Update, and Delete records directly in MySQL (flipkart_products)",
    )

    tab_create, tab_read, tab_update, tab_delete = st.tabs(
        ["➕ Create", "👁️ Read", "✏️ Update", "🗑️ Delete"]
    )

    # --- CREATE ---
    with tab_create:
        st.subheader("Add a New Product")
        with st.form("create_product_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                next_id = int(df["Product_ID"].max()) + 1 if not df.empty else 100001
                new_id = st.number_input("Product ID", min_value=1, value=next_id, step=1)
                new_name = st.text_input("Product Name", placeholder="e.g., Samsung Galaxy Buds Pro")
                new_cat = st.selectbox("Category", sorted(df["Category"].unique().tolist()))
                new_sub = st.text_input("Sub-Category", placeholder="e.g., Audio")
                new_brand = st.text_input("Brand", placeholder="e.g., Samsung")
            with c2:
                new_retail = st.number_input("Retail Price (₹)", min_value=1.0, value=10000.0, step=100.0)
                new_discount_price = st.number_input("Discount Price (₹)", min_value=1.0, value=7500.0, step=100.0)
                new_rating = st.slider("Rating", 0.0, 5.0, 4.2, 0.1)
                new_reviews = st.number_input("Number of Reviews", min_value=0, value=100, step=10)
                new_seller = st.selectbox("Seller Name", sorted(df["Seller_Name"].unique().tolist()))
                new_stock = st.selectbox("Stock Status", ["In Stock", "Limited Stock", "Out of Stock"])

            submitted = st.form_submit_button("Add Product to MySQL", type="primary")
            if submitted:
                if not new_name.strip() or not new_sub.strip() or not new_brand.strip():
                    st.error("Product Name, Sub-Category, and Brand cannot be empty.")
                elif new_discount_price > new_retail:
                    st.error("Discount Price cannot be higher than Retail Price.")
                elif new_id in set(df["Product_ID"].tolist()):
                    st.error(f"Product ID {int(new_id)} already exists. Choose a unique ID.")
                else:
                    disc_amt = round(new_retail - new_discount_price, 2)
                    disc_pct = round((disc_amt / new_retail) * 100, 2)
                    rating_cat = classify_rating(new_rating)

                    insert_sql = text(
                        """
                        INSERT INTO flipkart_products (
                            Product_ID, Product_Name, Category, Sub_Category, Brand,
                            Retail_Price, Discount_Price, Discount_Percentage,
                            Discount_Amount, Price_Difference, Rating, Num_Reviews,
                            Seller_Name, Stock_Status, Rating_Category
                        ) VALUES (
                            :pid, :pname, :cat, :sub, :brand,
                            :rp, :dp, :dpct,
                            :damt, :pdiff, :rating, :reviews,
                            :seller, :stock, :rcat
                        )
                        """
                    )
                    try:
                        with engine.begin() as conn:
                            conn.execute(
                                insert_sql,
                                {
                                    "pid": int(new_id),
                                    "pname": new_name.strip(),
                                    "cat": new_cat,
                                    "sub": new_sub.strip(),
                                    "brand": new_brand.strip(),
                                    "rp": round(new_retail, 2),
                                    "dp": round(new_discount_price, 2),
                                    "dpct": disc_pct,
                                    "damt": disc_amt,
                                    "pdiff": disc_amt,
                                    "rating": round(new_rating, 2),
                                    "reviews": int(new_reviews),
                                    "seller": new_seller,
                                    "stock": new_stock,
                                    "rcat": rating_cat,
                                },
                            )
                        st.cache_data.clear()
                        st.success(f"Product ID {int(new_id)} ('{new_name.strip()}') added! Refreshing...")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Database insert failed: {exc}")

    # --- READ ---
    with tab_read:
        st.subheader("Look Up a Product by ID")
        lookup_id = st.number_input("Enter Product ID to view", min_value=1, value=int(df["Product_ID"].min()), step=1)
        if st.button("Fetch Product"):
            with engine.connect() as conn:
                row_df = pd.read_sql(
                    text("SELECT * FROM flipkart_products WHERE Product_ID = :pid"),
                    conn,
                    params={"pid": int(lookup_id)},
                )
            if row_df.empty:
                st.warning(f"No product found with Product ID {int(lookup_id)}.")
            else:
                st.dataframe(row_df, use_container_width=True, hide_index=True)

    # --- UPDATE ---
    with tab_update:
        st.subheader("Update an Existing Product")
        upd_id = st.number_input("Product ID to update", min_value=1, value=int(df["Product_ID"].min()), step=1, key="upd_id")
        match_rows = df[df["Product_ID"] == int(upd_id)]

        if match_rows.empty:
            st.warning(f"Product ID {int(upd_id)} not found.")
        else:
            current = match_rows.iloc[0]
            st.info(f"Editing: **{current['Product_Name']}** ({current['Category']} • {current['Brand']})")
            with st.form("update_product_form"):
                c1, c2 = st.columns(2)
                with c1:
                    upd_retail = st.number_input("Retail Price (₹)", min_value=1.0, value=float(current["Retail_Price"]), step=100.0)
                    upd_discount_price = st.number_input("Discount Price (₹)", min_value=1.0, value=float(current["Discount_Price"]), step=100.0)
                    upd_rating = st.slider("Rating", 0.0, 5.0, float(current["Rating"]), 0.1)
                with c2:
                    upd_reviews = st.number_input("Number of Reviews", min_value=0, value=int(current["Num_Reviews"]), step=10)
                    seller_options = sorted(df["Seller_Name"].unique().tolist())
                    upd_seller = st.selectbox("Seller Name", seller_options, index=seller_options.index(current["Seller_Name"]))
                    stock_options = ["In Stock", "Limited Stock", "Out of Stock"]
                    upd_stock = st.selectbox("Stock Status", stock_options, index=stock_options.index(current["Stock_Status"]))

                if st.form_submit_button("Save Changes", type="primary"):
                    if upd_discount_price > upd_retail:
                        st.error("Discount Price cannot exceed Retail Price.")
                    else:
                        disc_amt = round(upd_retail - upd_discount_price, 2)
                        disc_pct = round((disc_amt / upd_retail) * 100, 2)
                        rating_cat = classify_rating(upd_rating)

                        update_sql = text(
                            """
                            UPDATE flipkart_products
                            SET Retail_Price = :rp,
                                Discount_Price = :dp,
                                Discount_Percentage = :dpct,
                                Discount_Amount = :damt,
                                Price_Difference = :pdiff,
                                Rating = :rating,
                                Num_Reviews = :reviews,
                                Seller_Name = :seller,
                                Stock_Status = :stock,
                                Rating_Category = :rcat
                            WHERE Product_ID = :pid
                            """
                        )
                        try:
                            with engine.begin() as conn:
                                conn.execute(
                                    update_sql,
                                    {
                                        "rp": round(upd_retail, 2),
                                        "dp": round(upd_discount_price, 2),
                                        "dpct": disc_pct,
                                        "damt": disc_amt,
                                        "pdiff": disc_amt,
                                        "rating": round(upd_rating, 2),
                                        "reviews": int(upd_reviews),
                                        "seller": upd_seller,
                                        "stock": upd_stock,
                                        "rcat": rating_cat,
                                        "pid": int(upd_id),
                                    },
                                )
                            st.cache_data.clear()
                            st.success(f"Product ID {int(upd_id)} updated successfully!")
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Database update failed: {exc}")

    # --- DELETE ---
    with tab_delete:
        st.subheader("Delete a Product")
        del_id = st.number_input("Product ID to delete", min_value=1, value=int(df["Product_ID"].max()), step=1, key="del_id")
        del_row = df[df["Product_ID"] == int(del_id)]

        if del_row.empty:
            st.warning(f"Product ID {int(del_id)} not found.")
        else:
            st.warning(f"About to delete: **{del_row.iloc[0]['Product_Name']}** (ID: {int(del_id)})")
            confirm = st.checkbox("I confirm I want to permanently delete this product from MySQL.")
            if st.button("Delete Product", type="primary", disabled=not confirm):
                try:
                    with engine.begin() as conn:
                        conn.execute(
                            text("DELETE FROM flipkart_products WHERE Product_ID = :pid"),
                            {"pid": int(del_id)},
                        )
                    st.cache_data.clear()
                    st.success(f"Product ID {int(del_id)} deleted successfully!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Database delete failed: {exc}")


# ============================================================
# 8. PAGE 5 — SQL QUERY EXPLORER (16 Predefined Queries)
# ============================================================

elif selected_page == "SQL Query Explorer":
    show_header(
        "🗄️ SQL Query Explorer",
        "Run predefined Phase 4 business queries directly against MySQL",
    )

    QUERIES = {
        "Q1: Total Products & Average Rating": (
            "SELECT COUNT(*) AS Total_Products, ROUND(AVG(Rating), 2) AS Average_Rating FROM flipkart_products;",
            None,
        ),
        "Q2: Min, Max & Avg Retail Price": (
            "SELECT MIN(Retail_Price) AS Min_Price, MAX(Retail_Price) AS Max_Price, ROUND(AVG(Retail_Price), 2) AS Avg_Price FROM flipkart_products;",
            None,
        ),
        "Q3: Min, Max & Avg Discount %": (
            "SELECT MIN(Discount_Percentage) AS Min_Discount, MAX(Discount_Percentage) AS Max_Discount, ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount FROM flipkart_products;",
            None,
        ),
        "Q4: Products with Discount > 30% (Top 20)": (
            "SELECT Product_ID, Product_Name, Category, Discount_Percentage FROM flipkart_products WHERE Discount_Percentage > 30 ORDER BY Discount_Percentage DESC LIMIT 20;",
            None,
        ),
        "Q5: Products with Rating >= 4.0 (Top 20)": (
            "SELECT Product_ID, Product_Name, Category, Rating, Num_Reviews FROM flipkart_products WHERE Rating >= 4.0 ORDER BY Rating DESC, Num_Reviews DESC LIMIT 20;",
            None,
        ),
        "Q6: Product Count by Category & Sub-Category": (
            "SELECT Category, Sub_Category, COUNT(*) AS Product_Count FROM flipkart_products GROUP BY Category, Sub_Category ORDER BY Category, Product_Count DESC;",
            ("Sub_Category", "Product_Count", "Products by Sub-Category"),
        ),
        "Q7: Average Discount % by Category": (
            "SELECT Category, ROUND(AVG(Retail_Price), 2) AS Avg_Retail_Price, ROUND(AVG(Discount_Price), 2) AS Avg_Discount_Price, ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount_Pct FROM flipkart_products GROUP BY Category ORDER BY Avg_Discount_Pct DESC;",
            ("Category", "Avg_Discount_Pct", "Average Discount % by Category"),
        ),
        "Q8: Categories with > 100 Products (HAVING)": (
            "SELECT Category, COUNT(*) AS Product_Count FROM flipkart_products GROUP BY Category HAVING COUNT(*) > 100 ORDER BY Product_Count DESC;",
            ("Category", "Product_Count", "Categories (>100 Products)"),
        ),
        "Q9: Brands with > 10 Products (HAVING)": (
            "SELECT Brand, COUNT(*) AS Product_Count FROM flipkart_products GROUP BY Brand HAVING COUNT(*) > 10 ORDER BY Product_Count DESC;",
            ("Brand", "Product_Count", "Brands (>10 Products)"),
        ),
        "Q10: Top 10 Highest Discount Products": (
            "SELECT Product_ID, Product_Name, Brand, Retail_Price, Discount_Price, Discount_Percentage FROM flipkart_products ORDER BY Discount_Percentage DESC LIMIT 10;",
            ("Product_Name", "Discount_Percentage", "Top 10 Highest Discount Products"),
        ),
        "Q11: Seller Comparison (Rating, Discount, Reviews)": (
            "SELECT Seller_Name, COUNT(*) AS Product_Count, ROUND(AVG(Rating), 2) AS Average_Rating, ROUND(AVG(Discount_Percentage), 2) AS Avg_Discount_Pct, SUM(Num_Reviews) AS Total_Reviews FROM flipkart_products GROUP BY Seller_Name ORDER BY Average_Rating DESC, Total_Reviews DESC;",
            ("Seller_Name", "Total_Reviews", "Total Reviews by Seller"),
        ),
        "Q12: Sellers with > 10,000 Total Reviews (HAVING)": (
            "SELECT Seller_Name, SUM(Num_Reviews) AS Total_Reviews FROM flipkart_products GROUP BY Seller_Name HAVING SUM(Num_Reviews) > 10000 ORDER BY Total_Reviews DESC;",
            ("Seller_Name", "Total_Reviews", "Sellers (>10,000 Reviews)"),
        ),
        "Q13: Discount Price > Average (Subquery, Top 20)": (
            "SELECT Product_ID, Product_Name, Category, Discount_Price FROM flipkart_products WHERE Discount_Price > (SELECT AVG(Discount_Price) FROM flipkart_products) ORDER BY Discount_Price DESC LIMIT 20;",
            None,
        ),
        "Q14: UNION ALL (flipkart_products + category_catalog)": (
            "(SELECT 'flipkart_products' AS Source_Table, Product_ID, Product_Name, Category, Sub_Category, Seller_Name FROM flipkart_products LIMIT 10) UNION ALL (SELECT 'category_catalog' AS Source_Table, NULL AS Product_ID, NULL AS Product_Name, Category, Sub_Category, NULL AS Seller_Name FROM category_catalog);",
            None,
        ),
        "Q15: JOIN Products with seller_summary VIEW (Top 20)": (
            "SELECT p.Product_Name, p.Rating, p.Num_Reviews, p.Stock_Status, s.Seller_Avg_Rating, s.Seller_Total_Reviews FROM flipkart_products p JOIN seller_summary s ON p.Seller_Name = s.Seller_Name ORDER BY p.Num_Reviews DESC LIMIT 20;",
            None,
        ),
        "Q16: Product Distribution by Discount Range": (
            "SELECT CASE WHEN Discount_Percentage < 20 THEN '0% - 19%' WHEN Discount_Percentage < 40 THEN '20% - 39%' WHEN Discount_Percentage < 60 THEN '40% - 59%' WHEN Discount_Percentage < 80 THEN '60% - 79%' ELSE '80% - 100%' END AS Discount_Range, COUNT(*) AS Product_Count FROM flipkart_products GROUP BY Discount_Range ORDER BY Discount_Range;",
            ("Discount_Range", "Product_Count", "Products by Discount Range"),
        ),
    }

    chosen = st.selectbox("Choose a SQL Business Query", list(QUERIES.keys()))
    sql_text, chart_spec = QUERIES[chosen]

    with st.expander("View SQL Query", expanded=True):
        st.code(sql_text, language="sql")

    if st.button("▶ Run Query", type="primary"):
        try:
            res_df = run_sql_query(engine, sql_text)
            st.success(f"Query executed successfully — returned {len(res_df):,} row(s).")
            st.dataframe(res_df, use_container_width=True, hide_index=True)

            if chart_spec:
                x_col, y_col, title = chart_spec
                fig_q = px.bar(
                    res_df,
                    x=x_col,
                    y=y_col,
                    title=title,
                    template="plotly_white",
                    color=x_col,
                    color_discrete_sequence=COLOR_SEQ,
                )
                fig_q.update_layout(showlegend=False)
                st.plotly_chart(fig_q, use_container_width=True)
        except Exception as exc:
            st.error(f"SQL execution error: {exc}")


# ============================================================
# 9. PAGE 6 — BUSINESS INSIGHTS (Verified Live Metrics)
# ============================================================

elif selected_page == "Business Insights":
    show_header(
        "💡 Key Business Insights & Recommendations",
        "All insights below are calculated dynamically from your live MySQL dataset",
    )

    if not guard_empty_data():
        cat_counts = filtered_df["Category"].value_counts()
        top_cat, top_cat_n = cat_counts.index[0], int(cat_counts.iloc[0])
        top_cat_pct = top_cat_n / len(filtered_df) * 100

        brand_counts = filtered_df["Brand"].value_counts()
        top_brand, top_brand_n = brand_counts.index[0], int(brand_counts.iloc[0])

        seller_counts = filtered_df["Seller_Name"].value_counts()
        top_seller, top_seller_n = seller_counts.index[0], int(seller_counts.iloc[0])

        best_cat_rating = filtered_df.groupby("Category")["Rating"].mean()
        best_cat_name, best_cat_val = best_cat_rating.idxmax(), float(best_cat_rating.max())

        in_stock_pct = (filtered_df["Stock_Status"] == "In Stock").mean() * 100
        out_stock_pct = (filtered_df["Stock_Status"] == "Out of Stock").mean() * 100

        corr_val = filtered_df["Rating"].corr(filtered_df["Num_Reviews"])

        st.markdown(
            f"""
            <div class="insight-box">
                <strong>📦 Dominant Category:</strong> <b>{top_cat}</b> leads the catalog with
                <b>{top_cat_n:,} products ({top_cat_pct:.1f}%)</b>. Marketing and inventory planning
                should prioritize {top_cat} while growing under-represented categories.
            </div>
            <div class="insight-box orange">
                <strong>💰 Aggressive Discounting Strategy:</strong> Products average a
                <b>{filtered_df['Discount_Percentage'].mean():.2f}% discount</b>
                (avg retail ₹{filtered_df['Retail_Price'].mean():,.0f} → avg selling price
                ₹{filtered_df['Discount_Price'].mean():,.0f}).
            </div>
            <div class="insight-box green">
                <strong>⭐ Customer Satisfaction:</strong> Average rating is
                <b>{filtered_df['Rating'].mean():.2f} / 5.0</b>. The highest-rated category is
                <b>{best_cat_name}</b> ({best_cat_val:.2f}).
                <b>{(filtered_df['Rating'] >= 4.0).mean() * 100:.1f}%</b> of listed products are rated 4.0 or higher.
            </div>
            <div class="insight-box amber">
                <strong>🏪 Seller & Brand Concentration:</strong> Top brand is <b>{top_brand}</b>
                ({top_brand_n:,} listings) and most active seller is <b>{top_seller}</b>
                ({top_seller_n:,} listings).
            </div>
            <div class="insight-box">
                <strong>📉 Stock Health:</strong> <b>{in_stock_pct:.1f}%</b> of products are In Stock,
                while <b>{out_stock_pct:.1f}%</b> are Out of Stock — restocking alerts should focus on
                high-rating, high-review out-of-stock SKUs.
            </div>
            <div class="insight-box orange">
                <strong>🔬 Rating vs. Review Correlation:</strong> Pearson correlation is
                <b>r = {corr_val:.3f}</b>, meaning higher review volume does <em>not</em> automatically
                imply a higher rating in this dataset.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### 📌 Dataset Scope & Limitations (Transparency Note)")
        st.info(
            "- Dataset contains **3 categories**, **9 sub-categories**, **10 brands**, and **7 sellers**.\n"
            "- **439 raw rows** with missing `retail_price` had `discount_price > subcategory median retail_price` "
            "after imputation and were removed during Phase 2 cleaning to preserve pricing validity.\n"
            "- No date/timestamp or `product_url` column exists in the raw CSV, so time-series trends are excluded."
        )
