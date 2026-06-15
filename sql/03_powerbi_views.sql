CREATE OR REPLACE VIEW customer360.bi_sales AS
SELECT
    f.transaction_id,
    f.order_id,
    d.full_date,
    d.month_name,
    d.quarter_number,
    d.year_number,
    c.customer_id,
    c.full_name,
    c.customer_status,
    c.age_group,
    p.product_name,
    p.category,
    p.subcategory,
    r.city,
    r.state,
    r.country,
    r.market,
    ch.channel_name,
    f.quantity,
    f.revenue,
    f.cost,
    f.profit,
    f.discount_amount
FROM customer360.fact_customer_transactions f
JOIN customer360.dim_customer c ON c.customer_key = f.customer_key
JOIN customer360.dim_product p ON p.product_key = f.product_key
JOIN customer360.dim_region r ON r.region_key = f.region_key
JOIN customer360.dim_date d ON d.date_key = f.date_key
JOIN customer360.dim_channel ch ON ch.channel_key = f.channel_key;

