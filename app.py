import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from functools import reduce
import os

# ==========================================
# Page Configuration
# ==========================================
st.set_page_config(page_title="ShopEasy Dashboard", layout="wide")


# ==========================================
# Data Loading
# ==========================================
@st.cache_data
def load_data():
    sales = pd.read_csv("sales_data.csv")
    sales['date_of_sale'] = pd.to_datetime(sales['date_of_sale'])

    inventory = pd.read_csv("inventory_data.csv")
    inventory['last_updated'] = pd.to_datetime(inventory['last_updated'])
    return sales, inventory


sales_df, inventory_df = load_data()

# ==========================================
# Sidebar Filters
# ==========================================
st.sidebar.title("Dashboard Filters")

# --- Sales Filters ---
st.sidebar.header("Sales Analytics Filters")
categories_sales = sorted(sales_df['category'].unique().tolist())
selected_category_sales = st.sidebar.selectbox("Filter by Category (Sales)", ["All"] + categories_sales)

min_date = sales_df['date_of_sale'].min().date()
max_date = sales_df['date_of_sale'].max().date()
# 改进：使用两个独立的日期选择器
st.sidebar.subheader("Date Range (Sales)")
col_start, col_end = st.sidebar.columns(2)
with col_start:
    start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date, key="sales_start")
with col_end:
    end_date = st.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date, key="sales_end")

# 确保开始日期不晚于结束日期
if start_date > end_date:
    st.sidebar.error("⚠️ Start date must be before end date!")
    start_date, end_date = end_date, start_date

# --- Inventory Filters ---
st.sidebar.header("Inventory Management Filters")
categories_inv = sorted(inventory_df['category'].unique().tolist())
selected_category_inv = st.sidebar.selectbox("Filter by Category (Inventory)", ["All"] + categories_inv)

min_date_inv = inventory_df['last_updated'].min().date()
max_date_inv = inventory_df['last_updated'].max().date()

# 改进：使用两个独立的日期选择器
st.sidebar.subheader("Date Range (Inventory)")
col_start_inv, col_end_inv = st.sidebar.columns(2)
with col_start_inv:
    start_date_inv = st.date_input("Start Date", value=min_date_inv, min_value=min_date_inv, max_value=max_date_inv, key="inv_start")
with col_end_inv:
    end_date_inv = st.date_input("End Date", value=max_date_inv, min_value=min_date_inv, max_value=max_date_inv, key="inv_end")

# 确保开始日期不晚于结束日期
if start_date_inv > end_date_inv:
    st.sidebar.error("⚠️ Start date must be before end date!")
    start_date_inv, end_date_inv = end_date_inv, start_date_inv


# ==========================================
# Data Filtering Logic
# ==========================================
filtered_sales = sales_df.copy()
if selected_category_sales != "All":
    filtered_sales = filtered_sales[filtered_sales['category'] == selected_category_sales]
filtered_sales = filtered_sales[
    (filtered_sales['date_of_sale'].dt.date >= start_date) & (filtered_sales['date_of_sale'].dt.date <= end_date)]

filtered_inventory = inventory_df.copy()
if selected_category_inv != "All":
    filtered_inventory = filtered_inventory[filtered_inventory['category'] == selected_category_inv]
filtered_inventory = filtered_inventory[(filtered_inventory['last_updated'].dt.date >= start_date_inv) & (
            filtered_inventory['last_updated'].dt.date <= end_date_inv)]

# ==========================================
# Main Dashboard
# ==========================================
st.title("ShopEasy Sdn Bhd: Sales & Inventory Dashboard")

# ==========================================
# Section B(a): Sales Analytics Interface
# ==========================================
st.header("1. Sales Analytics Overview")

with st.expander("View Filtered Sales Dataset", expanded=False):
    st.dataframe(filtered_sales, use_container_width=True)

total_revenue = (filtered_sales['quantity_sold'] * filtered_sales['unit_price']).sum()
total_units_sold = filtered_sales['quantity_sold'].sum()
avg_selling_price = filtered_sales['unit_price'].mean() if not filtered_sales.empty else 0

st.subheader("Key Business Metrics")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Total Revenue",
        value=f"RM {total_revenue:,.2f}",
        delta=None
    )

with col2:
    st.metric(
        label="Total Units Sold",
        value=f"{int(total_units_sold):,} units",
        delta=None
    )

with col3:
    st.metric(
        label="Average Selling Price",
        value=f"RM {avg_selling_price:,.2f}",
        delta=None
    )

st.markdown("---")

# ==========================================
# Section B(b): Sales Visualizations
# ==========================================
st.header("2. Sales Visualizations")

rev_by_cat = filtered_sales.copy()
rev_by_cat['revenue'] = rev_by_cat['quantity_sold'] * rev_by_cat['unit_price']
rev_by_cat_agg = rev_by_cat.groupby('category')['revenue'].sum().reset_index()

st.subheader("Total Revenue by Product Category")
if not rev_by_cat_agg.empty:
    fig1, ax1 = plt.subplots()
    sns.barplot(data=rev_by_cat_agg, x='category', y='revenue', ax=ax1, palette="viridis")
    plt.title("Revenue Distribution by Category")
    plt.xlabel("Product Category")
    plt.ylabel("Total Revenue (RM)")
    plt.xticks(rotation=45)
    st.pyplot(fig1)

st.subheader("Monthly Sales Trend Over Time")
if not filtered_sales.empty:
    trend_data = filtered_sales.copy()
    trend_data['revenue'] = trend_data['quantity_sold'] * trend_data['unit_price']
    trend_data['month'] = trend_data['date_of_sale'].dt.to_period('M')
    monthly_trend = trend_data.groupby('month')['revenue'].sum().reset_index()
    monthly_trend['month'] = monthly_trend['month'].astype(str)

    fig2, ax2 = plt.subplots()
    sns.lineplot(data=monthly_trend, x='month', y='revenue', marker='o', ax=ax2, color="teal")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue (RM)")
    plt.xticks(rotation=45)
    st.pyplot(fig2)

st.subheader("Category Share of Total Revenue")
if not rev_by_cat_agg.empty:
    fig3, ax3 = plt.subplots()
    ax3.pie(rev_by_cat_agg['revenue'], labels=rev_by_cat_agg['category'], autopct='%1.1f%%', startangle=140,
            colors=sns.color_palette("pastel"))
    ax3.axis('equal')
    plt.title("Revenue Share by Category")
    st.pyplot(fig3)

# ==========================================
# Section B(c): Inventory Management
# ==========================================
st.header("3. Inventory Management")

threshold = st.slider("Set Low Stock Alert Threshold", min_value=0, max_value=100, value=20, step=1)

# Functional Programming Implementation
inv_records = filtered_inventory.to_dict('records')
low_stock_records = list(filter(lambda x: x['stock_quantity'] < threshold, inv_records))

if len(low_stock_records) > 0:
    st.warning(f"⚠️ Alert: {len(low_stock_records)} product(s) have fallen below the threshold of {threshold} units!")
    stock_vals = map(lambda x: x['stock_quantity'], low_stock_records)
    total_at_risk = reduce(lambda acc, val: acc + val, stock_vals, 0)
    st.error(f"Total units at risk of stockout: **{total_at_risk}** units.")
else:
    st.success(f"✅ All {len(filtered_inventory)} product(s) are sufficiently stocked (above {threshold} units).")

st.subheader("Full Inventory Status (Filtered)")


def highlight_stock(val):
    color = 'background-color: #ffcccc; color: black;' if val < threshold else 'background-color: #ccffcc; color: black;'
    return color


try:
    styled_df = filtered_inventory.style.map(highlight_stock, subset=['stock_quantity'])
except AttributeError:
    styled_df = filtered_inventory.style.applymap(highlight_stock, subset=['stock_quantity'])

st.dataframe(styled_df, use_container_width=True)

# Metrics for filtered inventory items
merged_inv_sales = pd.merge(filtered_inventory, sales_df, on=['product_name', 'category'], how='left')
inv_total_revenue = (merged_inv_sales['quantity_sold'] * merged_inv_sales['unit_price']).sum()
inv_total_units = merged_inv_sales['quantity_sold'].sum()
inv_avg_price = merged_inv_sales['unit_price'].mean() if not merged_inv_sales.empty else 0

st.subheader("Inventory-Specific Business Metrics")
col4, col5, col6 = st.columns(3)

col4.metric("Total Revenue (Filtered Items)", f"RM {inv_total_revenue:,.2f}")
col5.metric("Total Units Sold (Filtered Items)", f"{int(inv_total_units):,}")
col6.metric("Avg Selling Price (Filtered Items)", f"RM {inv_avg_price:,.2f}")

st.subheader("Filtered Inventory Data Table")
st.dataframe(filtered_inventory, use_container_width=True)