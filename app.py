
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="💹",
    layout="wide"
)

# HEADER
st.title("Sales Analytics Dashboard")
st.caption("Business Intelligence | Sales Performance Analysis")

# LOAD DATA
try:
    df = pd.read_csv("train.csv", encoding="utf-8-sig")
except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

# CLEAN COLUMN NAMES
df.columns = (
    df.columns.astype(str)
    .str.strip()
    .str.replace("\ufeff", "", regex=False)
)

# CHECK COLUMNS
required = ["Order Date", "Sales", "Category", "Product Name"]
missing = [col for col in required if col not in df.columns]

if missing:
    st.error(f"Missing columns: {missing}")
    st.write("Available columns:", df.columns.tolist())
    st.stop()

# DATA CLEANING
df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
df["Order Date"] = pd.to_datetime(
    df["Order Date"], errors="coerce"
)

df = df.dropna(
    subset=["Sales", "Order Date", "Category", "Product Name"]
)

df = df.drop_duplicates()

if df.empty:
    st.error("No valid sales data found.")
    st.stop()

# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

categories = sorted(df["Category"].unique())

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# APPLY FILTERS
data = df[df["Category"].isin(selected_categories)].copy()

if len(selected_dates) == 2:
    start_date, end_date = selected_dates

    data = data[
        (data["Order Date"].dt.date >= start_date) &
        (data["Order Date"].dt.date <= end_date)
    ]

if data.empty:
    st.warning("No records found for selected filters.")
    st.stop()

# BUSINESS OVERVIEW
st.subheader("Business Overview")

total_sales = data["Sales"].sum()

total_orders = (
    data["Order ID"].nunique()
    if "Order ID" in data.columns
    else len(data)
)

average_sales = (
    total_sales / total_orders
    if total_orders > 0 else 0
)

c1, c2, c3 = st.columns(3)

c1.metric("Total Sales", f"${total_sales:,.2f}")
c2.metric("Total Orders", f"{total_orders:,}")
c3.metric("Average Sales / Order", f"${average_sales:,.2f}")

st.divider()

# MONTHLY SALES TREND
st.subheader("Monthly Sales Trend")

monthly = (
    data.groupby(data["Order Date"].dt.to_period("M"))["Sales"]
    .sum()
    .reset_index()
)

monthly["Order Date"] = monthly["Order Date"].astype(str)

fig1 = px.line(
    monthly,
    x="Order Date",
    y="Sales",
    markers=True,
    title="Monthly Revenue",
    template="plotly_dark"
)

st.plotly_chart(fig1, use_container_width=True)

# CATEGORY ANALYSIS
st.subheader("Category-wise Sales")

category = (
    data.groupby("Category")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Sales", ascending=False)
)

fig2 = px.bar(
    category,
    x="Category",
    y="Sales",
    color="Category",
    title="Sales by Category",
    template="plotly_dark"
)

st.plotly_chart(fig2, use_container_width=True)

# TOP PRODUCTS
st.subheader("Top 10 Products")

top_products = (
    data.groupby("Product Name")["Sales"]
    .sum()
    .nlargest(10)
    .reset_index()
    .sort_values("Sales")
)

fig3 = px.bar(
    top_products,
    x="Sales",
    y="Product Name",
    orientation="h",
    title="Best Selling Products",
    template="plotly_dark"
)

st.plotly_chart(fig3, use_container_width=True)

# BUSINESS INSIGHTS
st.divider()
st.subheader("Business Insights")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Top Performing Category")

    best_category = category.iloc[0]["Category"]
    best_category_sales = category.iloc[0]["Sales"]

    st.success(
        f"{best_category} generated ${best_category_sales:,.2f} in sales."
    )

with col2:
    st.markdown("#### Best Selling Product")

    best_product = top_products.sort_values(
        "Sales", ascending=False
    ).iloc[0]["Product Name"]

    best_product_sales = top_products["Sales"].max()

    st.info(
        f"{best_product} generated ${best_product_sales:,.2f} in sales."
    )

st.markdown("#### Highest Revenue Month")

if not monthly.empty:
    highest_month = monthly.loc[
        monthly["Sales"].idxmax()
    ]

    st.metric(
        "Highest Revenue Month",
        highest_month["Order Date"],
        f"${highest_month['Sales']:,.2f}"
    )

# DATA TABLE
st.divider()
st.subheader("Sales Data")

st.dataframe(data, use_container_width=True)

# DOWNLOAD REPORT
csv = data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Sales Report",
    data=csv,
    file_name="sales_report.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")
