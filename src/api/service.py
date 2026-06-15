from __future__ import annotations

from decimal import Decimal
from typing import Any

from sqlalchemy import Engine, text


def normalize_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    return value


def normalize_row(row: Any) -> dict[str, Any]:
    return {key: normalize_value(value) for key, value in row._mapping.items()}


class AnalyticsService:
    def __init__(self, engine: Engine):
        self.engine = engine

    def revenue(self, months: int) -> dict[str, Any]:
        query = text(
            """
            SELECT month_start, month_name, year_number, revenue, profit, orders,
                   customers, average_order_value
            FROM customer360.vw_monthly_revenue
            ORDER BY month_start DESC
            LIMIT :months
            """
        )
        with self.engine.connect() as connection:
            rows = [normalize_row(row) for row in connection.execute(query, {"months": months})]
        rows.reverse()
        latest = rows[-1] if rows else None
        previous = rows[-2] if len(rows) > 1 else None
        growth = None
        if latest and previous and previous["revenue"]:
            growth = round((latest["revenue"] - previous["revenue"]) / previous["revenue"] * 100, 2)
        return {
            "current_month": latest,
            "month_over_month_growth_pct": growth,
            "series": rows,
        }

    def retention(self, period_months: int) -> dict[str, Any]:
        query = text(
            """
            WITH bounds AS (
                SELECT
                    MAX(d.full_date) AS as_of_date,
                    MAX(d.full_date) - make_interval(months => :period_months) AS current_start,
                    MAX(d.full_date) - make_interval(months => :period_months * 2) AS previous_start
                FROM customer360.fact_customer_transactions f
                JOIN customer360.dim_date d ON d.date_key = f.date_key
            ), previous_customers AS (
                SELECT DISTINCT f.customer_key
                FROM customer360.fact_customer_transactions f
                JOIN customer360.dim_date d ON d.date_key = f.date_key
                CROSS JOIN bounds b
                WHERE d.full_date >= b.previous_start AND d.full_date < b.current_start
            ), current_customers AS (
                SELECT DISTINCT f.customer_key
                FROM customer360.fact_customer_transactions f
                JOIN customer360.dim_date d ON d.date_key = f.date_key
                CROSS JOIN bounds b
                WHERE d.full_date >= b.current_start AND d.full_date <= b.as_of_date
            )
            SELECT
                COUNT(*) AS previous_period_customers,
                COUNT(c.customer_key) AS retained_customers,
                ROUND(100.0 * COUNT(c.customer_key) / NULLIF(COUNT(*), 0), 2) AS retention_rate_pct
            FROM previous_customers p
            LEFT JOIN current_customers c ON c.customer_key = p.customer_key
            """
        )
        with self.engine.connect() as connection:
            result = normalize_row(
                connection.execute(query, {"period_months": period_months}).one()
            )
        result["period_months"] = period_months
        return result

    def churn(self, period_months: int) -> dict[str, Any]:
        retention = self.retention(period_months)
        retention_rate = retention.get("retention_rate_pct")
        churn_rate = round(100 - retention_rate, 2) if retention_rate is not None else None
        return {
            "period_months": period_months,
            "previous_period_customers": retention["previous_period_customers"],
            "churned_customers": (
                retention["previous_period_customers"] - retention["retained_customers"]
            ),
            "churn_rate_pct": churn_rate,
        }

    def top_customers(self, limit: int) -> list[dict[str, Any]]:
        query = text(
            """
            SELECT customer_id, full_name, customer_status, billing_plan, lifetime_value,
                   lifetime_profit, total_orders, average_order_value, last_order_date,
                   satisfaction_score
            FROM customer360.vw_customer_360
            ORDER BY lifetime_value DESC, total_orders DESC
            LIMIT :limit
            """
        )
        with self.engine.connect() as connection:
            return [normalize_row(row) for row in connection.execute(query, {"limit": limit})]

    def customer_segments(self) -> dict[str, Any]:
        query = text(
            """
            WITH customer_metrics AS (
                SELECT
                    c.customer_id,
                    c.full_name,
                    c.customer_status,
                    MAX(d.full_date) AS last_order_date,
                    (MAX(MAX(d.full_date)) OVER () - MAX(d.full_date))::INT AS recency_days,
                    COUNT(DISTINCT f.order_id) AS frequency,
                    ROUND(SUM(f.revenue), 2) AS monetary_value
                FROM customer360.fact_customer_transactions f
                JOIN customer360.dim_customer c ON c.customer_key = f.customer_key
                JOIN customer360.dim_date d ON d.date_key = f.date_key
                GROUP BY c.customer_id, c.full_name, c.customer_status
            ), segmented AS (
                SELECT *,
                    CASE
                        WHEN recency_days <= 90 AND frequency >= 6 THEN 'Champions'
                        WHEN frequency >= 4 AND recency_days <= 180 THEN 'Loyal Customers'
                        WHEN recency_days > 180 AND frequency >= 3 THEN 'At Risk'
                        WHEN frequency = 1 AND recency_days <= 90 THEN 'New Customers'
                        ELSE 'Promising'
                    END AS segment
                FROM customer_metrics
            )
            SELECT segment, COUNT(*) AS customer_count,
                   ROUND(SUM(monetary_value), 2) AS segment_revenue,
                   ROUND(AVG(monetary_value), 2) AS average_customer_value
            FROM segmented
            GROUP BY segment
            ORDER BY segment_revenue DESC
            """
        )
        with self.engine.connect() as connection:
            segments = [normalize_row(row) for row in connection.execute(query)]
        return {"method": "behavioral RFM rules", "segments": segments}

    def lifetime_value(self, limit: int) -> dict[str, Any]:
        query = text(
            """
            SELECT customer_id, full_name, customer_status, billing_plan, lifetime_value,
                   lifetime_profit, total_orders, average_order_value, last_order_date
            FROM customer360.vw_customer_360
            ORDER BY lifetime_value DESC
            LIMIT :limit
            """
        )
        summary_query = text(
            """
            SELECT ROUND(AVG(lifetime_value), 2) AS average_clv,
                   ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY lifetime_value)::NUMERIC, 2)
                       AS median_clv,
                   ROUND(SUM(lifetime_value), 2) AS total_customer_value
            FROM customer360.vw_customer_360
            """
        )
        with self.engine.connect() as connection:
            summary = normalize_row(connection.execute(summary_query).one())
            customers = [
                normalize_row(row) for row in connection.execute(query, {"limit": limit})
            ]
        return {"summary": summary, "customers": customers}

    def support_kpis(self) -> dict[str, Any]:
        query = text(
            """
            SELECT COUNT(*) AS total_tickets,
                   COUNT(*) FILTER (WHERE status = 'Open') AS open_tickets,
                   ROUND(AVG(resolution_hours), 2) AS average_resolution_hours,
                   ROUND(AVG(satisfaction_score), 2) AS customer_satisfaction_score
            FROM customer360.fact_support_tickets
            """
        )
        with self.engine.connect() as connection:
            return normalize_row(connection.execute(query).one())

    def overview(self) -> dict[str, Any]:
        query = text(
            """
            SELECT
                ROUND(SUM(revenue), 2) AS total_revenue,
                ROUND(SUM(profit), 2) AS total_profit,
                COUNT(DISTINCT customer_key) AS purchasing_customers,
                COUNT(DISTINCT order_id) AS total_orders,
                ROUND(SUM(revenue) / NULLIF(COUNT(DISTINCT order_id), 0), 2)
                    AS average_order_value,
                ROUND(100.0 * COUNT(DISTINCT customer_key) FILTER (
                    WHERE customer_key IN (
                        SELECT customer_key
                        FROM customer360.fact_customer_transactions
                        GROUP BY customer_key
                        HAVING COUNT(DISTINCT order_id) > 1
                    )
                ) / NULLIF(COUNT(DISTINCT customer_key), 0), 2) AS repeat_purchase_rate_pct
            FROM customer360.fact_customer_transactions
            """
        )
        with self.engine.connect() as connection:
            return normalize_row(connection.execute(query).one())

