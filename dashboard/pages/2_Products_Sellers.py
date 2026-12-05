"""Page 2 — Products & Sellers.

Category revenue treemap, top 10 sellers table, price vs freight scatter,
category review-score bar chart.
"""

import plotly.express as px
import streamlit as st

from db import build_where, render_sidebar, run_query

st.set_page_config(page_title="Products & Sellers", layout="wide")
render_sidebar()

st.title("Products & Sellers")
st.markdown("What sells, who sells it, and what customers think of it.")

# --- Category treemap -------------------------------------------------------
where_c, params_c = build_where(has_items=True, has_product=True)
cats = run_query(
    f"""
    SELECT p.product_category_name_english AS category,
           COUNT(DISTINCT oi.order_id) AS orders,
           ROUND(SUM(oi.price), 2) AS revenue,
           ROUND(AVG(oi.price), 2) AS avg_item_price
    FROM olist_order_items_dataset oi
    JOIN olist_orders_dataset o ON o.order_id = oi.order_id
    JOIN olist_products_dataset p ON p.product_id = oi.product_id
    {where_c}
    GROUP BY 1
    """,
    params_c,
)
st.subheader("Category revenue treemap")
st.caption("Bigger box = more revenue. Hover for orders and average item price.")
fig = px.treemap(cats, path=["category"], values="revenue",
                 color="revenue", color_continuous_scale="Blues",
                 hover_data={"orders": True, "avg_item_price": True})
st.plotly_chart(fig, width="stretch")

col_a, col_b = st.columns(2)
with col_a:
    # --- Top 10 sellers -----------------------------------------------------
    where_sl, params_sl = build_where(has_customer=True, has_product=True)
    sellers = run_query(
        f"""
        SELECT oi.seller_id,
               s.seller_state AS state,
               COUNT(DISTINCT oi.order_id) AS orders,
               ROUND(SUM(oi.price), 2) AS revenue
        FROM olist_order_items_dataset oi
        JOIN olist_orders_dataset o ON o.order_id = oi.order_id
        JOIN olist_sellers_dataset s ON s.seller_id = oi.seller_id
        JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
        JOIN olist_products_dataset p ON p.product_id = oi.product_id
        {where_sl}
        GROUP BY 1, 2
        ORDER BY 4 DESC
        LIMIT 10
        """,
        params_sl,
    )
    sellers.insert(0, "rank", range(1, len(sellers) + 1))
    st.subheader("Top 10 sellers by revenue")
    st.caption("Ranked by delivered-order revenue. No single seller dominates — "
               "the top seller holds under 2% of revenue.")
    st.dataframe(sellers, width="stretch", hide_index=True)

with col_b:
    # --- Price vs freight scatter -------------------------------------------
    where_s, params_s = build_where(has_items=True, has_product=True)
    scatter = run_query(
        f"""
        SELECT oi.price, oi.freight_value,
               p.product_category_name_english AS category
        FROM olist_order_items_dataset oi
        JOIN olist_orders_dataset o ON o.order_id = oi.order_id
        JOIN olist_products_dataset p ON p.product_id = oi.product_id
        {where_s} AND oi.price < 1000 AND oi.freight_value < 200
        """,
        params_s,
    )
    if len(scatter) > 20000:
        scatter = scatter.sample(20000, random_state=42)
    st.subheader("Price vs freight value")
    st.caption("Each dot is one item sold. Freight usually grows with price — "
               "dots far above the trend are expensive to ship for their price.")
    fig = px.scatter(scatter, x="price", y="freight_value", color="category",
                     labels={"price": "Item price ($)", "freight_value": "Freight ($)"},
                     opacity=0.5)
    st.plotly_chart(fig, width="stretch")

# --- Category review scores -------------------------------------------------
where_r, params_r = build_where(has_items=True, has_product=True)
reviews = run_query(
    f"""
    WITH order_reviews AS (
        SELECT order_id, AVG(review_score) AS avg_review_score
        FROM olist_order_reviews_dataset GROUP BY 1
    )
    SELECT p.product_category_name_english AS category,
           COUNT(DISTINCT oi.order_id) AS reviewed_orders,
           ROUND(AVG(r.avg_review_score), 2) AS avg_review_score
    FROM olist_order_items_dataset oi
    JOIN olist_orders_dataset o ON o.order_id = oi.order_id
    JOIN olist_products_dataset p ON p.product_id = oi.product_id
    JOIN order_reviews r ON r.order_id = oi.order_id
    {where_r}
    GROUP BY 1
    HAVING COUNT(DISTINCT oi.order_id) >= 30
    ORDER BY 3 ASC
    LIMIT 10
    """,
    params_r,
)
st.subheader("Categories with the lowest review scores")
st.caption("Only categories with at least 30 reviewed orders. Low scores here "
           "are the first place to look for quality problems.")
fig = px.bar(reviews, x="avg_review_score", y="category", orientation="h",
             labels={"avg_review_score": "Average review score (1–5)", "category": ""},
             color="avg_review_score", color_continuous_scale="Reds")
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, width="stretch")
