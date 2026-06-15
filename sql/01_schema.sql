CREATE SCHEMA IF NOT EXISTS customer360;

CREATE TABLE IF NOT EXISTS customer360.dim_customer (
    customer_key BIGSERIAL PRIMARY KEY,
    customer_id VARCHAR(30) NOT NULL UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(40),
    signup_date DATE NOT NULL,
    customer_status VARCHAR(30) NOT NULL,
    acquisition_source VARCHAR(50),
    age_group VARCHAR(20),
    billing_plan VARCHAR(40),
    credit_score_band VARCHAR(20),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS customer360.dim_product (
    product_key BIGSERIAL PRIMARY KEY,
    product_id VARCHAR(30) NOT NULL UNIQUE,
    product_name VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    subcategory VARCHAR(80),
    unit_cost NUMERIC(14, 2) NOT NULL CHECK (unit_cost >= 0),
    list_price NUMERIC(14, 2) NOT NULL CHECK (list_price >= 0)
);

CREATE TABLE IF NOT EXISTS customer360.dim_region (
    region_key BIGSERIAL PRIMARY KEY,
    region_id VARCHAR(30) NOT NULL UNIQUE,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    market VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS customer360.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    day_of_month SMALLINT NOT NULL,
    month_number SMALLINT NOT NULL,
    month_name VARCHAR(12) NOT NULL,
    quarter_number SMALLINT NOT NULL,
    year_number SMALLINT NOT NULL,
    week_of_year SMALLINT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS customer360.dim_channel (
    channel_key BIGSERIAL PRIMARY KEY,
    channel_id VARCHAR(30) NOT NULL UNIQUE,
    channel_name VARCHAR(80) NOT NULL,
    channel_group VARCHAR(50) NOT NULL
);

CREATE TABLE IF NOT EXISTS customer360.fact_customer_transactions (
    transaction_id VARCHAR(40) PRIMARY KEY,
    customer_key BIGINT NOT NULL REFERENCES customer360.dim_customer(customer_key),
    product_key BIGINT NOT NULL REFERENCES customer360.dim_product(product_key),
    region_key BIGINT NOT NULL REFERENCES customer360.dim_region(region_key),
    date_key INTEGER NOT NULL REFERENCES customer360.dim_date(date_key),
    channel_key BIGINT NOT NULL REFERENCES customer360.dim_channel(channel_key),
    order_id VARCHAR(40) NOT NULL,
    revenue NUMERIC(14, 2) NOT NULL CHECK (revenue >= 0),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    cost NUMERIC(14, 2) NOT NULL CHECK (cost >= 0),
    profit NUMERIC(14, 2) NOT NULL,
    discount_amount NUMERIC(14, 2) NOT NULL DEFAULT 0 CHECK (discount_amount >= 0),
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS customer360.fact_support_tickets (
    ticket_id VARCHAR(40) PRIMARY KEY,
    customer_key BIGINT NOT NULL REFERENCES customer360.dim_customer(customer_key),
    opened_date_key INTEGER NOT NULL REFERENCES customer360.dim_date(date_key),
    channel_key BIGINT NOT NULL REFERENCES customer360.dim_channel(channel_key),
    category VARCHAR(80) NOT NULL,
    priority VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL,
    resolution_hours NUMERIC(10, 2),
    satisfaction_score NUMERIC(3, 1) CHECK (satisfaction_score BETWEEN 1 AND 5)
);

CREATE TABLE IF NOT EXISTS customer360.fact_marketing_engagement (
    engagement_id VARCHAR(40) PRIMARY KEY,
    customer_key BIGINT NOT NULL REFERENCES customer360.dim_customer(customer_key),
    date_key INTEGER NOT NULL REFERENCES customer360.dim_date(date_key),
    channel_key BIGINT NOT NULL REFERENCES customer360.dim_channel(channel_key),
    campaign_name VARCHAR(120) NOT NULL,
    impressions INTEGER NOT NULL DEFAULT 0,
    clicks INTEGER NOT NULL DEFAULT 0,
    converted BOOLEAN NOT NULL DEFAULT FALSE,
    campaign_cost NUMERIC(12, 2) NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_transactions_customer
    ON customer360.fact_customer_transactions(customer_key);
CREATE INDEX IF NOT EXISTS idx_transactions_date
    ON customer360.fact_customer_transactions(date_key);
CREATE INDEX IF NOT EXISTS idx_transactions_region
    ON customer360.fact_customer_transactions(region_key);
CREATE INDEX IF NOT EXISTS idx_support_customer
    ON customer360.fact_support_tickets(customer_key);
CREATE INDEX IF NOT EXISTS idx_marketing_customer
    ON customer360.fact_marketing_engagement(customer_key);

