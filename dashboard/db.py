"""Shared data access for the Streamlit dashboard.

- Builds a SQLAlchemy engine from .env (via src/config.py).
- Cached query helper so pages don't re-hit Postgres on every interaction.
- Shared sidebar filters (date range, state, category, payment type) stored in
  st.session_state and translated into SQL WHERE fragments. Queries use the
  fixed aliases: o = orders, c = customers, oi = order items,
  p = products, pay = payments.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from config import db_url  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parent.parent


@st.cache_resource
def get_engine():
    return create_engine(db_url())


@st.cache_data(ttl=3600)
def run_query(sql: str, params: dict | None = None) -> pd.DataFrame:
    return pd.read_sql_query(sql, get_engine(), params=params or {})


@st.cache_data(ttl=3600)
def get_filter_options() -> dict:
    """Distinct values for the sidebar filters (min/max dates, states, ...)."""
    opts = {}
    opts["date_min"], opts["date_max"] = run_query(
        "SELECT MIN(order_purchase_timestamp)::date, MAX(order_purchase_timestamp)::date "
        "FROM olist_orders_dataset WHERE order_status = 'delivered'"
    ).iloc[0]
    opts["states"] = run_query(
        "SELECT DISTINCT customer_state FROM olist_customers_dataset "
        "WHERE customer_state IS NOT NULL ORDER BY 1"
    )["customer_state"].tolist()
    opts["categories"] = run_query(
        "SELECT DISTINCT product_category_name_english FROM olist_products_dataset "
        "WHERE product_category_name_english IS NOT NULL ORDER BY 1"
    )["product_category_name_english"].tolist()
    opts["payment_types"] = run_query(
        "SELECT DISTINCT payment_type FROM olist_order_payments_dataset "
        "WHERE payment_type IS NOT NULL ORDER BY 1"
    )["payment_type"].tolist()
    return opts


def init_filters() -> None:
    """Populate session-state filter defaults on first load."""
    if "filters_init" in st.session_state:
        return
    opts = get_filter_options()
    st.session_state["date_range"] = (opts["date_min"], opts["date_max"])
    st.session_state["states"] = opts["states"]
    st.session_state["categories"] = opts["categories"]
    st.session_state["payment_types"] = opts["payment_types"]
    st.session_state["filters_init"] = True


def build_where(has_customer: bool = False, has_items: bool = False,
                has_product: bool = False, has_payment: bool = False):
    """Return (where_sql, params) for the current sidebar filters.

    Only includes conditions for the tables the query actually joins, using
    the fixed aliases o/c/oi/p/pay.
    """
    clauses = ["o.order_status = 'delivered'"]
    params: dict = {}
    d0, d1 = st.session_state["date_range"]
    clauses.append("o.order_purchase_timestamp >= %(d0)s")
    clauses.append("o.order_purchase_timestamp < %(d1)s + INTERVAL '1 day'")
    params["d0"], params["d1"] = d0, d1
    if has_customer and st.session_state["states"]:
        clauses.append("c.customer_state = ANY(%(states)s)")
        params["states"] = st.session_state["states"]
    if has_product and st.session_state["categories"]:
        clauses.append("p.product_category_name_english = ANY(%(categories)s)")
        params["categories"] = st.session_state["categories"]
    if has_payment and st.session_state["payment_types"]:
        clauses.append("pay.payment_type = ANY(%(payment_types)s)")
        params["payment_types"] = st.session_state["payment_types"]
    return "WHERE " + " AND ".join(clauses), params


def render_sidebar() -> None:
    """Shared filters in the sidebar + a reset button (shown on every page)."""
    init_filters()
    opts = get_filter_options()
    st.sidebar.header("Filters")
    st.sidebar.date_input(
        "Purchase date range",
        min_value=opts["date_min"],
        max_value=opts["date_max"],
        key="date_range",
    )
    st.sidebar.multiselect("Customer state", opts["states"], key="states")
    st.sidebar.multiselect("Product category", opts["categories"], key="categories")
    st.sidebar.multiselect("Payment type", opts["payment_types"], key="payment_types")
    if st.sidebar.button("Reset filters"):
        for key in ("date_range", "states", "categories", "payment_types"):
            del st.session_state[key]
        del st.session_state["filters_init"]
        st.rerun()
