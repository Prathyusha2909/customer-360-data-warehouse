CREATE OR REPLACE VIEW customer360.vw_monthly_revenue AS
SELECT
    d.year_number,
    d.month_number,
    d.month_name,
    DATE_TRUNC('month', d.full_date)::DATE AS month_start,
    ROUND(SUM(f.revenue), 2) AS revenue,
    ROUND(SUM(f.profit), 2) AS profit,
    COUNT(DISTINCT f.order_id) AS orders,
    COUNT(DISTINCT f.customer_key) AS customers,
    ROUND(SUM(f.revenue) / NULLIF(COUNT(DISTINCT f.order_id), 0), 2) AS average_order_value
FROM customer360.fact_customer_transactions f
JOIN customer360.dim_date d ON d.date_key = f.date_key
GROUP BY d.year_number, d.month_number, d.month_name, DATE_TRUNC('month', d.full_date);

CREATE OR REPLACE VIEW customer360.vw_customer_360 AS
WITH sales AS (
    SELECT
        customer_key,
        ROUND(SUM(revenue), 2) AS lifetime_value,
        ROUND(SUM(profit), 2) AS lifetime_profit,
        COUNT(DISTINCT order_id) AS total_orders,
        MAX(d.full_date) AS last_order_date,
        ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2) AS average_order_value
    FROM customer360.fact_customer_transactions f
    JOIN customer360.dim_date d ON d.date_key = f.date_key
    GROUP BY customer_key
), support AS (
    SELECT
        customer_key,
        COUNT(*) AS support_tickets,
        ROUND(AVG(resolution_hours), 2) AS average_resolution_hours,
        ROUND(AVG(satisfaction_score), 2) AS satisfaction_score
    FROM customer360.fact_support_tickets
    GROUP BY customer_key
), marketing AS (
    SELECT
        customer_key,
        SUM(impressions) AS marketing_impressions,
        SUM(clicks) AS marketing_clicks,
        COUNT(*) FILTER (WHERE converted) AS campaign_conversions
    FROM customer360.fact_marketing_engagement
    GROUP BY customer_key
)
SELECT
    c.customer_id,
    c.full_name,
    c.email,
    c.signup_date,
    c.customer_status,
    c.acquisition_source,
    c.age_group,
    c.billing_plan,
    COALESCE(s.lifetime_value, 0) AS lifetime_value,
    COALESCE(s.lifetime_profit, 0) AS lifetime_profit,
    COALESCE(s.total_orders, 0) AS total_orders,
    s.last_order_date,
    COALESCE(s.average_order_value, 0) AS average_order_value,
    COALESCE(t.support_tickets, 0) AS support_tickets,
    t.average_resolution_hours,
    t.satisfaction_score,
    COALESCE(m.marketing_impressions, 0) AS marketing_impressions,
    COALESCE(m.marketing_clicks, 0) AS marketing_clicks,
    COALESCE(m.campaign_conversions, 0) AS campaign_conversions
FROM customer360.dim_customer c
LEFT JOIN sales s ON s.customer_key = c.customer_key
LEFT JOIN support t ON t.customer_key = c.customer_key
LEFT JOIN marketing m ON m.customer_key = c.customer_key;

CREATE OR REPLACE VIEW customer360.vw_regional_performance AS
SELECT
    r.country,
    r.market,
    r.state,
    r.city,
    ROUND(SUM(f.revenue), 2) AS revenue,
    ROUND(SUM(f.profit), 2) AS profit,
    COUNT(DISTINCT f.order_id) AS orders,
    COUNT(DISTINCT f.customer_key) AS customers
FROM customer360.fact_customer_transactions f
JOIN customer360.dim_region r ON r.region_key = f.region_key
GROUP BY r.country, r.market, r.state, r.city;

