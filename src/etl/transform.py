from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd


class DataQualityError(ValueError):
    pass


@dataclass
class WarehouseFrames:
    customers: pd.DataFrame
    products: pd.DataFrame
    regions: pd.DataFrame
    dates: pd.DataFrame
    channels: pd.DataFrame
    transactions: pd.DataFrame
    support: pd.DataFrame
    marketing: pd.DataFrame
    quality_summary: dict[str, int]


REQUIRED_COLUMNS = {
    "customers": {
        "customer_id", "first_name", "last_name", "email", "signup_date",
        "customer_status", "date_of_birth", "region_id", "city", "state", "country", "market",
    },
    "billing": {"customer_id", "billing_plan", "credit_score_band"},
    "products": {
        "product_id", "product_name", "category", "subcategory", "unit_cost", "list_price",
    },
    "sales": {
        "transaction_id", "order_id", "customer_id", "product_id", "region_id",
        "order_date", "channel", "quantity", "unit_price", "discount_pct",
    },
    "support": {
        "ticket_id", "customer_id", "opened_date", "support_channel", "category",
        "priority", "status", "resolution_hours", "satisfaction_score",
    },
    "marketing": {
        "engagement_id", "customer_id", "engagement_date", "channel", "campaign_name",
        "impressions", "clicks", "converted", "campaign_cost",
    },
}


def validate_sources(sources: dict[str, pd.DataFrame]) -> None:
    for name, columns in REQUIRED_COLUMNS.items():
        if name not in sources:
            raise DataQualityError(f"Source '{name}' was not provided")
        missing = columns - set(sources[name].columns)
        if missing:
            raise DataQualityError(f"Source '{name}' is missing columns: {sorted(missing)}")

    key_checks = {
        "customers": "customer_id",
        "products": "product_id",
        "sales": "transaction_id",
        "support": "ticket_id",
        "marketing": "engagement_id",
    }
    for name, key in key_checks.items():
        if sources[name][key].isna().any() or sources[name][key].duplicated().any():
            raise DataQualityError(f"Source '{name}' has missing or duplicate values in {key}")


def age_group(date_of_birth: pd.Timestamp, as_of: date) -> str:
    age = as_of.year - date_of_birth.year - (
        (as_of.month, as_of.day) < (date_of_birth.month, date_of_birth.day)
    )
    if age < 25:
        return "18-24"
    if age < 35:
        return "25-34"
    if age < 45:
        return "35-44"
    if age < 55:
        return "45-54"
    return "55+"


def channel_group(channel: str) -> str:
    if channel in {"Web", "Mobile App", "Email", "Chat", "Social Media", "Paid Search"}:
        return "Digital"
    if channel == "Retail Store":
        return "Physical"
    return "Assisted"


def transform_sources(
    sources: dict[str, pd.DataFrame], as_of: date | None = None
) -> WarehouseFrames:
    validate_sources(sources)
    as_of = as_of or date.today()

    crm = sources["customers"].copy()
    billing = sources["billing"].copy()
    crm["signup_date"] = pd.to_datetime(crm["signup_date"], errors="raise").dt.date
    crm["date_of_birth"] = pd.to_datetime(crm["date_of_birth"], errors="raise")
    crm["full_name"] = crm["first_name"].str.strip() + " " + crm["last_name"].str.strip()
    crm["email"] = crm["email"].str.strip().str.lower()
    crm["age_group"] = crm["date_of_birth"].apply(lambda value: age_group(value, as_of))
    customers = crm.merge(
        billing[["customer_id", "billing_plan", "credit_score_band"]],
        on="customer_id",
        how="left",
        validate="one_to_one",
    )
    customers = customers[
        [
            "customer_id", "full_name", "email", "phone", "signup_date", "customer_status",
            "acquisition_source", "age_group", "billing_plan", "credit_score_band",
        ]
    ].fillna({"billing_plan": "Unknown", "credit_score_band": "Unknown"})

    regions = crm[["region_id", "city", "state", "country", "market"]].drop_duplicates()
    if regions["region_id"].duplicated().any():
        raise DataQualityError("A region_id maps to multiple region definitions")

    products = sources["products"].copy()
    for column in ["unit_cost", "list_price"]:
        products[column] = pd.to_numeric(products[column], errors="raise")
    if (products[["unit_cost", "list_price"]] < 0).any().any():
        raise DataQualityError("Product costs and prices must be non-negative")

    sales = sources["sales"].copy()
    sales["order_date"] = pd.to_datetime(sales["order_date"], errors="raise").dt.date
    sales["quantity"] = pd.to_numeric(sales["quantity"], errors="raise").astype(int)
    sales["unit_price"] = pd.to_numeric(sales["unit_price"], errors="raise")
    sales["discount_pct"] = pd.to_numeric(sales["discount_pct"], errors="raise")
    if (sales["quantity"] <= 0).any() or (~sales["discount_pct"].between(0, 1)).any():
        raise DataQualityError("Sales contain invalid quantities or discounts")
    known_customers = set(customers["customer_id"])
    known_products = set(products["product_id"])
    known_regions = set(regions["region_id"])
    if not set(sales["customer_id"]).issubset(known_customers):
        raise DataQualityError("Sales contain unknown customer IDs")
    if not set(sales["product_id"]).issubset(known_products):
        raise DataQualityError("Sales contain unknown product IDs")
    if not set(sales["region_id"]).issubset(known_regions):
        raise DataQualityError("Sales contain unknown region IDs")
    sales = sales.merge(
        products[["product_id", "unit_cost"]], on="product_id", validate="many_to_one"
    )
    sales["gross_revenue"] = sales["quantity"] * sales["unit_price"]
    sales["discount_amount"] = (sales["gross_revenue"] * sales["discount_pct"]).round(2)
    sales["revenue"] = (sales["gross_revenue"] - sales["discount_amount"]).round(2)
    sales["cost"] = (sales["quantity"] * sales["unit_cost"]).round(2)
    sales["profit"] = (sales["revenue"] - sales["cost"]).round(2)

    support = sources["support"].copy()
    support["opened_date"] = pd.to_datetime(support["opened_date"], errors="raise").dt.date
    support["resolution_hours"] = pd.to_numeric(support["resolution_hours"], errors="coerce")
    support["satisfaction_score"] = pd.to_numeric(support["satisfaction_score"], errors="coerce")
    if not set(support["customer_id"]).issubset(known_customers):
        raise DataQualityError("Support tickets contain unknown customer IDs")
    scored = support["satisfaction_score"].dropna()
    if not scored.between(1, 5).all():
        raise DataQualityError("Satisfaction scores must be between 1 and 5")

    marketing = sources["marketing"].copy()
    marketing["engagement_date"] = pd.to_datetime(
        marketing["engagement_date"], errors="raise"
    ).dt.date
    marketing["converted"] = marketing["converted"].astype(str).str.lower().eq("true")
    for column in ["impressions", "clicks", "campaign_cost"]:
        marketing[column] = pd.to_numeric(marketing[column], errors="raise")
    if not set(marketing["customer_id"]).issubset(known_customers):
        raise DataQualityError("Marketing events contain unknown customer IDs")
    if (marketing["clicks"] > marketing["impressions"]).any():
        raise DataQualityError("Marketing clicks cannot exceed impressions")

    all_channels = sorted(
        set(sales["channel"]) | set(support["support_channel"]) | set(marketing["channel"])
    )
    channels = pd.DataFrame(
        {
            "channel_id": [f"CH{index:02d}" for index in range(1, len(all_channels) + 1)],
            "channel_name": all_channels,
            "channel_group": [channel_group(value) for value in all_channels],
        }
    )

    all_event_dates = pd.concat(
        [sales["order_date"], support["opened_date"], marketing["engagement_date"]],
        ignore_index=True,
    )
    date_range = pd.date_range(min(all_event_dates), max(all_event_dates), freq="D")
    dates = pd.DataFrame({"full_date": date_range})
    dates["date_key"] = dates["full_date"].dt.strftime("%Y%m%d").astype(int)
    dates["day_of_month"] = dates["full_date"].dt.day
    dates["month_number"] = dates["full_date"].dt.month
    dates["month_name"] = dates["full_date"].dt.month_name()
    dates["quarter_number"] = dates["full_date"].dt.quarter
    dates["year_number"] = dates["full_date"].dt.year
    dates["week_of_year"] = dates["full_date"].dt.isocalendar().week.astype(int)
    dates["is_weekend"] = dates["full_date"].dt.dayofweek >= 5
    dates["full_date"] = dates["full_date"].dt.date
    dates = dates[
        [
            "date_key", "full_date", "day_of_month", "month_number", "month_name",
            "quarter_number", "year_number", "week_of_year", "is_weekend",
        ]
    ]

    return WarehouseFrames(
        customers=customers,
        products=products[
            ["product_id", "product_name", "category", "subcategory", "unit_cost", "list_price"]
        ],
        regions=regions,
        dates=dates,
        channels=channels,
        transactions=sales,
        support=support,
        marketing=marketing,
        quality_summary={
            "customers": len(customers),
            "products": len(products),
            "regions": len(regions),
            "transactions": len(sales),
            "support_tickets": len(support),
            "marketing_events": len(marketing),
        },
    )
