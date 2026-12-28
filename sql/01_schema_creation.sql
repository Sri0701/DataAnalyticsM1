-- Enterprise Data Intelligence - Module 1 Normalized Schema (PostgreSQL)
-- Note: Cross-domain FKs between SYN_* tables and Olist hash IDs are intentionally
-- omitted due to 100% referential mismatch discovered during profiling.

CREATE TABLE IF NOT EXISTS olist_customers (
    customer_id          VARCHAR(64) PRIMARY KEY,
    customer_unique_id   VARCHAR(64) NOT NULL,
    customer_zip_code_prefix INTEGER,
    customer_city        VARCHAR(120),
    customer_state       VARCHAR(10)
);

CREATE TABLE IF NOT EXISTS olist_closed_deals (
    mql_id                       VARCHAR(64) PRIMARY KEY,
    seller_id                    VARCHAR(64) NOT NULL,
    sdr_id                       VARCHAR(64),
    sr_id                        VARCHAR(64),
    won_date                     DATE,
    business_segment             VARCHAR(120),
    lead_type                    VARCHAR(100),
    lead_behaviour_profile       VARCHAR(100),
    has_company                  BOOLEAN,
    has_gtin                     BOOLEAN,
    average_stock                VARCHAR(50),
    business_type                VARCHAR(100),
    declared_product_catalog_size NUMERIC(12, 2),
    declared_monthly_revenue     NUMERIC(14, 2)
);

CREATE TABLE IF NOT EXISTS synthetic_products (
    product_id           VARCHAR(32) PRIMARY KEY,
    seller_id            VARCHAR(32) NOT NULL,
    product_category     VARCHAR(100) NOT NULL,
    reference_list_price NUMERIC(12, 2) NOT NULL CHECK (reference_list_price >= 0)
);

CREATE TABLE IF NOT EXISTS marketing_campaign_spend (
    campaign_id                 VARCHAR(32) NOT NULL,
    report_date                 DATE NOT NULL,
    channel                     VARCHAR(64) NOT NULL,
    campaign_objective          VARCHAR(64) NOT NULL,
    impressions                 BIGINT NOT NULL CHECK (impressions >= 0),
    clicks                      BIGINT NOT NULL CHECK (clicks >= 0),
    spend                       NUMERIC(12, 2) NOT NULL CHECK (spend >= 0),
    platform_conversion_factor  NUMERIC(10, 4),
    record_source               VARCHAR(32) NOT NULL,
    PRIMARY KEY (campaign_id, report_date)
);

CREATE TABLE IF NOT EXISTS synthetic_orders (
    order_id           VARCHAR(32) PRIMARY KEY,
    customer_id        VARCHAR(32) NOT NULL,
    order_date         DATE NOT NULL,
    order_status       VARCHAR(32) NOT NULL,
    order_gross_value  NUMERIC(12, 2) NOT NULL CHECK (order_gross_value >= 0),
    seller_id          VARCHAR(32) NOT NULL,
    product_id         VARCHAR(32) NOT NULL REFERENCES synthetic_products(product_id),
    quantity           INTEGER NOT NULL CHECK (quantity > 0)
);

CREATE TABLE IF NOT EXISTS campaign_attribution (
    order_id                        VARCHAR(32) PRIMARY KEY REFERENCES synthetic_orders(order_id),
    customer_id                     VARCHAR(32) NOT NULL,
    campaign_id                     VARCHAR(32) NOT NULL,
    conversion_date                 DATE NOT NULL,
    attribution_model               VARCHAR(32) NOT NULL,
    attributed_conversion_fraction  NUMERIC(6, 4) NOT NULL CHECK (attributed_conversion_fraction >= 0),
    attributed_order_value          NUMERIC(12, 2) NOT NULL CHECK (attributed_order_value >= 0),
    record_source                   VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS inventory_snapshots (
    product_id      VARCHAR(32) NOT NULL REFERENCES synthetic_products(product_id),
    snapshot_date   DATE NOT NULL,
    warehouse_id    VARCHAR(32) NOT NULL,
    stock_quantity  INTEGER NOT NULL CHECK (stock_quantity >= 0),
    record_source   VARCHAR(32) NOT NULL,
    PRIMARY KEY (product_id, snapshot_date, warehouse_id)
);

CREATE TABLE IF NOT EXISTS product_cost_history (
    product_id      VARCHAR(32) NOT NULL REFERENCES synthetic_products(product_id),
    effective_date  DATE NOT NULL,
    unit_cost       NUMERIC(12, 2) NOT NULL CHECK (unit_cost >= 0),
    supplier_id     VARCHAR(32) NOT NULL,
    change_reason   VARCHAR(32) NOT NULL,
    PRIMARY KEY (product_id, effective_date, supplier_id)
);

CREATE TABLE IF NOT EXISTS refunds_returns (
    return_id        VARCHAR(32) PRIMARY KEY,
    order_id         VARCHAR(32) NOT NULL REFERENCES synthetic_orders(order_id),
    product_id       VARCHAR(32) NOT NULL REFERENCES synthetic_products(product_id),
    seller_id        VARCHAR(32) NOT NULL,
    return_date      DATE NOT NULL,
    return_quantity  INTEGER NOT NULL CHECK (return_quantity > 0),
    refund_amount    NUMERIC(12, 2) NOT NULL CHECK (refund_amount >= 0),
    return_reason    VARCHAR(100) NOT NULL,
    refund_status    VARCHAR(32) NOT NULL,
    record_source    VARCHAR(32) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_orders_customer ON synthetic_orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_date ON synthetic_orders(order_date);
CREATE INDEX IF NOT EXISTS idx_attribution_campaign ON campaign_attribution(campaign_id);
CREATE INDEX IF NOT EXISTS idx_refunds_order ON refunds_returns(order_id);
CREATE INDEX IF NOT EXISTS idx_customers_unique ON olist_customers(customer_unique_id);