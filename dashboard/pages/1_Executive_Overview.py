"""Page 1 — Executive Overview.

KPI cards (Revenue, Orders, Customers, AOV, Avg Review Score, On-time %),
monthly revenue line chart, revenue by category bar chart, revenue by state.
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from db import build_where, render_sidebar, run_query

st.set_page_config(page_title="Executive Overview", layout="wide")
render_sidebar()

st.title("Executive Overview")
st.markdown("The business at a glance — revenue, orders, customers and delivery quality.")

# --- KPI cards --------------------------------------------------------------
where, params = build_where(has_customer=True)
kpis = run_query(
    f"""
    WITH order_reviews AS (
        SELECT order_id, AVG(review_score) AS avg_review_score
        FROM olist_order_reviews_dataset GROUP BY 1
    )
    SELECT
        COUNT(DISTINCT o.order_id) AS orders,
        COUNT(DISTINCT c.customer_unique_id) AS customers,
        ROUND(SUM(oi.price), 2) AS revenue,
        ROUND(SUM(oi.price) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS aov,
        ROUND(AVG(r.avg_review_score), 2) AS avg_review_score,
        ROUND(100.0 * COUNT(DISTINCT o.order_id) FILTER (WHERE o.is_late IS FALSE)
            / NULLIF(COUNT(DISTINCT o.order_id) FILTER (WHERE o.is_late IS NOT NULL), 0), 1) AS ontime_pct
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
    JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
    LEFT JOIN order_reviews r ON r.order_id = o.order_id
    {where}
    """,
    params,
).iloc[0]

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Revenue", f"${kpis['revenue']/1e6:,.2f}M")
c2.metric("Orders", f"{int(kpis['orders']):,}")
c3.metric("Customers", f"{int(kpis['customers']):,}")
c4.metric("Avg order value", f"${kpis['aov']:,.2f}")
c5.metric("Avg review score", f"{kpis['avg_review_score']:.2f} / 5")
c6.metric("On-time delivery", f"{kpis['ontime_pct']:.1f}%")

# --- Monthly revenue --------------------------------------------------------
where_m, params_m = build_where()
monthly = run_query(
    f"""
    SELECT DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
           ROUND(SUM(oi.price), 2) AS revenue,
           COUNT(DISTINCT o.order_id) AS orders
    FROM olist_orders_dataset o
    JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
    {where_m}
    GROUP BY 1 ORDER BY 1
    """,
    params_m,
)
st.subheader("Monthly revenue")
st.caption("Delivered orders only. Hover a point for the exact revenue and order count.")
fig = px.line(monthly, x="month", y="revenue", markers=True,
              labels={"month": "Month", "revenue": "Revenue ($)"})
fig.update_layout(hovermode="x unified")
st.plotly_chart(fig, width="stretch")

# --- Revenue by category + by state -----------------------------------------
col_a, col_b = st.columns(2)
with col_a:
    where_c, params_c = build_where(has_items=True, has_product=True)
    cats = run_query(
        f"""
        SELECT p.product_category_name_english AS category,
               ROUND(SUM(oi.price), 2) AS revenue
        FROM olist_order_items_dataset oi
        JOIN olist_orders_dataset o ON o.order_id = oi.order_id
        JOIN olist_products_dataset p ON p.product_id = oi.product_id
        {where_c}
        GROUP BY 1 ORDER BY 2 DESC LIMIT 10
        """,
        params_c,
    )
    st.subheader("Top 10 categories by revenue")
    st.caption("The categories that bring in the most money.")
    fig = px.bar(cats, x="revenue", y="category", orientation="h",
                 labels={"revenue": "Revenue ($)", "category": ""})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, width="stretch")

with col_b:
    where_s, params_s = build_where(has_customer=True)
    states = run_query(
        f"""
        SELECT c.customer_state AS state,
               ROUND(SUM(oi.price), 2) AS revenue
        FROM olist_orders_dataset o
        JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
        JOIN olist_order_items_dataset oi ON oi.order_id = o.order_id
        {where_s}
        GROUP BY 1 ORDER BY 2 DESC LIMIT 10
        """,
        params_s,
    )
    st.subheader("Top 10 states by revenue")
    st.caption("Where the customers who spend the most live (state of delivery).")
    fig = px.bar(states, x="revenue", y="state", orientation="h",
                 labels={"revenue": "Revenue ($)", "state": ""})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, width="stretch")
