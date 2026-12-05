"""Page 4 — Customers.

New vs returning customers by month, RFM segment counts, cohort retention
matrix, payment method share.
"""

import plotly.express as px
import streamlit as st

from db import build_where, render_sidebar, run_query

st.set_page_config(page_title="Customers", layout="wide")
render_sidebar()

st.title("Customers")
st.markdown("Who keeps coming back, who is most valuable, and how they pay.")

# --- New vs returning by month ----------------------------------------------
where_n, params_n = build_where(has_customer=True)
new_ret = run_query(
    f"""
    WITH first_purchase AS (
        SELECT c.customer_unique_id,
               DATE_TRUNC('month', MIN(o.order_purchase_timestamp)) AS cohort_month
        FROM olist_orders_dataset o
        JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
    )
    SELECT DATE_TRUNC('month', o.order_purchase_timestamp) AS month,
           COUNT(DISTINCT c.customer_unique_id) FILTER (
               WHERE DATE_TRUNC('month', o.order_purchase_timestamp) = fp.cohort_month
           ) AS new_customers,
           COUNT(DISTINCT c.customer_unique_id) FILTER (
               WHERE DATE_TRUNC('month', o.order_purchase_timestamp) > fp.cohort_month
           ) AS returning_customers
    FROM olist_orders_dataset o
    JOIN olist_customers_dataset c ON c.customer_id = o.customer_id
    JOIN first_purchase fp ON fp.customer_unique_id = c.customer_unique_id
    {where_n}
    GROUP BY 1 ORDER BY 1
    """,
    params_n,
)
st.subheader("New vs returning customers by month")
st.caption("A customer counts as new in the month of their first delivered "
           "order, returning in every later month they order.")
fig = px.bar(new_ret, x="month", y=["new_customers", "returning_customers"],
             labels={"month": "Month", "value": "Customers", "variable": ""},
             barmode="stack")
st.plotly_chart(fig, width="stretch")

col_a, col_b = st.columns(2)
with col_a:
    # --- RFM segments -------------------------------------------------------
    rfm = run_query("SELECT segment, customers FROM vw_customer_rfm_summary")
    st.subheader("RFM segments")
    st.caption("Recency, Frequency, Monetary — who is valuable and who is drifting away.")
    fig = px.bar(rfm, x="customers", y="segment", orientation="h",
                 labels={"customers": "Customers", "segment": ""})
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, width="stretch")

with col_b:
    # --- Payment method share -----------------------------------------------
    where_p, params_p = build_where(has_payment=True)
    pay = run_query(
        f"""
        SELECT pay.payment_type,
               COUNT(DISTINCT pay.order_id) AS orders,
               ROUND(SUM(pay.payment_value), 2) AS total_value
        FROM olist_order_payments_dataset pay
        JOIN olist_orders_dataset o ON o.order_id = pay.order_id
        {where_p}
        GROUP BY 1 ORDER BY 3 DESC
        """,
        params_p,
    )
    st.subheader("Payment method share")
    st.caption("By total payment value. Credit card dominates Brazilian e-commerce.")
    fig = px.pie(pay, values="total_value", names="payment_type")
    st.plotly_chart(fig, width="stretch")

# --- Cohort retention matrix -------------------------------------------------
cohort = run_query(
    """
    SELECT cohort_month,
           cohort_size,
           retention_month_1_pct AS "Month 1",
           retention_month_2_pct AS "Month 2",
           retention_month_3_pct AS "Month 3"
    FROM vw_cohort_retention
    ORDER BY 1
    """
)
st.subheader("Cohort retention")
st.caption("Of the customers who first bought in a month, what share came back "
           "1, 2 and 3 months later? Rows are cohorts, values are % retained.")
fig = px.imshow(
    cohort.set_index("cohort_month")[["Month 1", "Month 2", "Month 3"]],
    labels={"x": "", "y": "First-purchase month", "color": "Retained (%)"},
    color_continuous_scale="Blues",
    aspect="auto",
)
st.plotly_chart(fig, width="stretch")
