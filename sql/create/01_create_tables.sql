-- 01_create_tables.sql
-- Creates the 9 Olist tables in the `olist` database.
-- Run: psql "$DATABASE_URL" -f sql/create/01_create_tables.sql
-- or: python src/load_data.py --create-only
-- All timestamp columns are real TIMESTAMPs; dates are converted on load.

BEGIN;

DROP TABLE IF EXISTS olist_order_reviews_dataset CASCADE;
DROP TABLE IF EXISTS olist_order_payments_dataset CASCADE;
DROP TABLE IF EXISTS olist_order_items_dataset CASCADE;
DROP TABLE IF EXISTS olist_orders_dataset CASCADE;
DROP TABLE IF EXISTS olist_products_dataset CASCADE;
DROP TABLE IF EXISTS olist_sellers_dataset CASCADE;
DROP TABLE IF EXISTS olist_customers_dataset CASCADE;
DROP TABLE IF EXISTS olist_geolocation_dataset CASCADE;
DROP TABLE IF EXISTS product_category_name_translation CASCADE;

CREATE TABLE olist_customers_dataset (
    customer_id               VARCHAR(64)  PRIMARY KEY,
    customer_unique_id        VARCHAR(64)  NOT NULL,
    customer_zip_code_prefix  VARCHAR(10),
    customer_city             VARCHAR(64),
    customer_state            VARCHAR(2)
);

CREATE TABLE olist_geolocation_dataset (
    geolocation_zip_code_prefix VARCHAR(10) NOT NULL,
    geolocation_lat             NUMERIC(10, 6),
    geolocation_lng             NUMERIC(10, 6),
    geolocation_city            VARCHAR(64),
    geolocation_state           VARCHAR(2)
);

CREATE TABLE product_category_name_translation (
    product_category_name         VARCHAR(64) PRIMARY KEY,
    product_category_name_english VARCHAR(64)
);

CREATE TABLE olist_sellers_dataset (
    seller_id              VARCHAR(64) PRIMARY KEY,
    seller_zip_code_prefix VARCHAR(10),
    seller_city            VARCHAR(64),
    seller_state           VARCHAR(2)
);

CREATE TABLE olist_products_dataset (
    product_id                 VARCHAR(64) PRIMARY KEY,
    product_category_name      VARCHAR(64),
    product_name_lenght        INTEGER,
    product_description_lenght INTEGER,
    product_photos_qty         INTEGER,
    product_weight_g           INTEGER,
    product_length_cm          NUMERIC(8, 2),
    product_height_cm          NUMERIC(8, 2),
    product_width_cm           NUMERIC(8, 2)
);

CREATE TABLE olist_orders_dataset (
    order_id                     VARCHAR(64) PRIMARY KEY,
    customer_id                  VARCHAR(64) NOT NULL REFERENCES olist_customers_dataset(customer_id),
    order_status                 VARCHAR(32),
    order_purchase_timestamp     TIMESTAMP,
    order_approved_at            TIMESTAMP,
    order_delivered_carrier_date TIMESTAMP,
    order_delivered_customer_date TIMESTAMP,
    order_estimated_delivery_date TIMESTAMP
);

CREATE TABLE olist_order_items_dataset (
    order_id           VARCHAR(64) NOT NULL REFERENCES olist_orders_dataset(order_id),
    order_item_id      INTEGER     NOT NULL,
    product_id         VARCHAR(64) REFERENCES olist_products_dataset(product_id),
    seller_id          VARCHAR(64) REFERENCES olist_sellers_dataset(seller_id),
    shipping_limit_date TIMESTAMP,
    price              NUMERIC(10, 2),
    freight_value      NUMERIC(10, 2),
    PRIMARY KEY (order_id, order_item_id)
);

CREATE TABLE olist_order_payments_dataset (
    order_id             VARCHAR(64) NOT NULL REFERENCES olist_orders_dataset(order_id),
    payment_sequential   INTEGER     NOT NULL,
    payment_type         VARCHAR(32),
    payment_installments INTEGER,
    payment_value        NUMERIC(10, 2),
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE olist_order_reviews_dataset (
    review_id               VARCHAR(64) PRIMARY KEY,
    order_id                VARCHAR(64) REFERENCES olist_orders_dataset(order_id),
    review_score            INTEGER CHECK (review_score BETWEEN 1 AND 5),
    review_comment_title    TEXT,
    review_comment_message  TEXT,
    review_creation_date    TIMESTAMP,
    review_answer_timestamp TIMESTAMP
);

-- Helpful indexes for the analysis queries
CREATE INDEX idx_orders_purchase ON olist_orders_dataset (order_purchase_timestamp);
CREATE INDEX idx_orders_customer ON olist_orders_dataset (customer_id);
CREATE INDEX idx_orders_status ON olist_orders_dataset (order_status);
CREATE INDEX idx_items_product ON olist_order_items_dataset (product_id);
CREATE INDEX idx_items_seller ON olist_order_items_dataset (seller_id);
CREATE INDEX idx_payments_type ON olist_order_payments_dataset (payment_type);
CREATE INDEX idx_reviews_order ON olist_order_reviews_dataset (order_id);
CREATE INDEX idx_customers_state ON olist_customers_dataset (customer_state);

COMMIT;
