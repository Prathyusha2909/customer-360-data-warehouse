from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import Connection, Engine, text

from src.etl.transform import WarehouseFrames


def execute_sql_file(engine: Engine, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    raw_connection = engine.raw_connection()
    try:
        with raw_connection.cursor() as cursor:
            cursor.execute(sql, prepare=False)
        raw_connection.commit()
    finally:
        raw_connection.close()


def read_key_map(connection: Connection, table: str, natural_key: str, surrogate_key: str) -> dict:
    rows = connection.execute(
        text(f"SELECT {natural_key}, {surrogate_key} FROM customer360.{table}")
    )
    return {row[0]: row[1] for row in rows}


def date_key(values: pd.Series) -> pd.Series:
    return pd.to_datetime(values).dt.strftime("%Y%m%d").astype(int)


def load_warehouse(engine: Engine, frames: WarehouseFrames) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                "TRUNCATE customer360.fact_marketing_engagement, "
                "customer360.fact_support_tickets, customer360.fact_customer_transactions, "
                "customer360.dim_channel, customer360.dim_date, customer360.dim_region, "
                "customer360.dim_product, customer360.dim_customer RESTART IDENTITY CASCADE"
            )
        )

        frames.customers.to_sql(
            "dim_customer", connection, schema="customer360", if_exists="append", index=False
        )
        frames.products.to_sql(
            "dim_product", connection, schema="customer360", if_exists="append", index=False
        )
        frames.regions.to_sql(
            "dim_region", connection, schema="customer360", if_exists="append", index=False
        )
        frames.dates.to_sql(
            "dim_date", connection, schema="customer360", if_exists="append", index=False
        )
        frames.channels.to_sql(
            "dim_channel", connection, schema="customer360", if_exists="append", index=False
        )

        customer_map = read_key_map(connection, "dim_customer", "customer_id", "customer_key")
        product_map = read_key_map(connection, "dim_product", "product_id", "product_key")
        region_map = read_key_map(connection, "dim_region", "region_id", "region_key")
        channel_map = read_key_map(connection, "dim_channel", "channel_name", "channel_key")

        transactions = pd.DataFrame(
            {
                "transaction_id": frames.transactions["transaction_id"],
                "customer_key": frames.transactions["customer_id"].map(customer_map),
                "product_key": frames.transactions["product_id"].map(product_map),
                "region_key": frames.transactions["region_id"].map(region_map),
                "date_key": date_key(frames.transactions["order_date"]),
                "channel_key": frames.transactions["channel"].map(channel_map),
                "order_id": frames.transactions["order_id"],
                "revenue": frames.transactions["revenue"],
                "quantity": frames.transactions["quantity"],
                "cost": frames.transactions["cost"],
                "profit": frames.transactions["profit"],
                "discount_amount": frames.transactions["discount_amount"],
            }
        )
        transactions.to_sql(
            "fact_customer_transactions",
            connection,
            schema="customer360",
            if_exists="append",
            index=False,
            chunksize=1000,
        )

        support = pd.DataFrame(
            {
                "ticket_id": frames.support["ticket_id"],
                "customer_key": frames.support["customer_id"].map(customer_map),
                "opened_date_key": date_key(frames.support["opened_date"]),
                "channel_key": frames.support["support_channel"].map(channel_map),
                "category": frames.support["category"],
                "priority": frames.support["priority"],
                "status": frames.support["status"],
                "resolution_hours": frames.support["resolution_hours"],
                "satisfaction_score": frames.support["satisfaction_score"],
            }
        )
        support.to_sql(
            "fact_support_tickets",
            connection,
            schema="customer360",
            if_exists="append",
            index=False,
        )

        marketing = pd.DataFrame(
            {
                "engagement_id": frames.marketing["engagement_id"],
                "customer_key": frames.marketing["customer_id"].map(customer_map),
                "date_key": date_key(frames.marketing["engagement_date"]),
                "channel_key": frames.marketing["channel"].map(channel_map),
                "campaign_name": frames.marketing["campaign_name"],
                "impressions": frames.marketing["impressions"],
                "clicks": frames.marketing["clicks"],
                "converted": frames.marketing["converted"],
                "campaign_cost": frames.marketing["campaign_cost"],
            }
        )
        marketing.to_sql(
            "fact_marketing_engagement",
            connection,
            schema="customer360",
            if_exists="append",
            index=False,
        )
