"""Page 3 — Delivery & Satisfaction.

Average delivery days by state, on-time vs late donut, review score by
delivery status, late deliveries trend line.
"""

import plotly.express as px
import streamlit as st

from db import build_where, render_sidebar, run_query

st.set_page_config(page_title="Delivery & Satisfaction", layout="wide")
render_sidebar()

st.title("Delivery & Satisfaction")
st.markdown("How long delivery takes, how often it is late, and what lateness "
            "does to review scores.")

col_a, col_b = st.columns(2)
with col_a:
    where_d, params_d = build_where(has_customer=True)
    delivery = run_query(
        f"""
        SELECT c.customer_state AS state,
               COUNT(*) AS orders,
               ROUND(AVG(o.delivery_days), 1) AS avg_delivery_days
        FROM olist_orders_dataset o
        JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
        {where_d} AND o.delivery_days IS NOT NULL
        GROUP BY 1 ORDER BY 3 DESC LIMIT 12
        """,
        params_d,
    )
    st.subheader("Slowest states — average delivery days")
    st.caption("Delivery time by customer state. Remote northern states wait longest.")
    fig = px.bar(delivery, x="avg_delivery_days", y="state", orientation="h",
                 labels={"avg_delivery_days": "Avg delivery days", "state": ""})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, width="stretch")

with col_b:
    where_o, params_o = build_where()
    ontime = run_query(
        f"""
        SELECT CASE WHEN o.is_late THEN 'Late' ELSE 'On time' END AS status,
               COUNT(*) AS orders
        FROM olist_orders_dataset o
        {where_o} AND o.is_late IS NOT NULL
        GROUP BY 1
        """,
        params_o,
    )
    st.subheader("On-time vs late deliveries")
    st.caption("Share of delivered orders that arrived after the estimated date.")
    fig = px.pie(ontime, values="orders", names="status",
                 color="status",
                 color_discrete_map={"On time": "#2ca02c", "Late": "#d62728"})
    st.plotly_chart(fig, width="stretch")

# --- Review score by delivery status ----------------------------------------
where_r, params_r = build_where()
reviews = run_query(
    f"""
    WITH order_reviews AS (
        SELECT order_id, AVG(review_score) AS avg_review_score
        FROM olist_order_reviews_dataset GROUP BY 1
    )
    SELECT CASE WHEN o.is_late THEN 'Late' ELSE 'On time' END AS status,
           ROUND(AVG(r.avg_review_score), 2) AS avg_review_score,
           COUNT(r.order_id) AS reviewed_orders
    FROM olist_orders_dataset o
    LEFT JOIN order_reviews r ON r.order_id = o.order_id
    {where_r} AND o.is_late IS NOT NULL
    GROUP BY 1
    """,
    params_r,
)
st.subheader("Review score by delivery status")
st.caption("Late delivery costs almost a full star on average — delivery "
           "reliability is the biggest lever on customer satisfaction.")
fig = px.bar(reviews, x="status", y="avg_review_score", color="status",
             labels={"avg_review_score": "Average review score (1–5)", "status": ""},
             color_discrete_map={"On time": "#2ca02c", "Late": "#d62728"},
             range_y=[0, 5])
st.plotly_chart(fig, width="stretch")

# --- Late delivery trend -----------------------------------------------------
where_t, params_t = build_where()
trend = run_query(
    f"""
    SELECT DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
           COUNT(*) AS orders,
           ROUND(100.0 * COUNT(*) FILTER (WHERE o.is_late IS TRUE) / COUNT(*), 1) AS late_pct
    FROM olist_orders_dataset o
    {where_t} AND o.is_late IS NOT NULL
    GROUP BY 1 ORDER BY 1
    """,
    params_t,
)
st.subheader("Late deliveries over time")
st.caption("Share of delivered orders that were late, by purchase month.")
fig = px.line(trend, x="month", y="late_pct", markers=True,
              labels={"month": "Month", "late_pct": "Late orders (%)"})
fig.update_layout(hovermode="x unified")
st.plotly_chart(fig, width="stretch")
