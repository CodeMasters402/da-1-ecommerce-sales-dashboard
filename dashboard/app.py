"""DA-1 E-commerce Sales Performance Dashboard — Olist (Brazil).

Multipage Streamlit app. Pages live in dashboard/pages/:
  1 Executive Overview — KPIs, monthly revenue, categories, states
  2 Products & Sellers — treemap, top sellers, price vs freight, reviews
  3 Delivery & Satisfaction — delivery days, on-time %, review scores
  4 Customers — new vs returning, RFM segments, cohorts, payments

Run locally:  streamlit run dashboard/app.py
"""

import streamlit as st

from db import render_sidebar

st.set_page_config(
    page_title="Olist Sales Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("🛒 Olist E-commerce Sales Performance Dashboard")
st.markdown(
    "100,000 real orders from Olist, Brazil's largest marketplace (2016–2018). "
    "Use the sidebar filters — they apply to every page. "
    "Pick a page on the left to explore."
)

render_sidebar()

st.markdown("### What is in this dashboard?")
st.markdown(
    """
- **Executive Overview** — revenue, orders, customers, average order value,
  average review score and on-time delivery %, plus monthly revenue and the
  top categories and states.
- **Products & Sellers** — which categories earn the most, who the top sellers
  are, and how price, freight and reviews relate.
- **Delivery & Satisfaction** — how long delivery takes, how often it is late,
  and what lateness does to review scores.
- **Customers** — new vs returning customers, RFM segments, cohort retention
  and how people pay.
"""
)
st.info(
    "Revenue = sum of item prices for **delivered** orders only. "
    "Cancelled orders never generated revenue, so they are excluded from "
    "revenue figures (total order counts are shown separately)."
)
