"""Generate deterministic CRM, sales, support, marketing, and billing CSV sources."""

from __future__ import annotations

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

FIRST_NAMES = [
    "Aarav", "Aisha", "Amelia", "Arjun", "Ava", "Daniel", "Emma", "Ethan",
    "Fatima", "Ishaan", "James", "Kabir", "Liam", "Maya", "Mia", "Neha",
    "Noah", "Olivia", "Priya", "Rohan", "Sophia", "Vihaan", "William", "Zara",
]
LAST_NAMES = [
    "Anderson", "Brown", "Chen", "Davis", "Garcia", "Gupta", "Johnson", "Khan",
    "Kumar", "Lee", "Martin", "Mehta", "Miller", "Patel", "Rao", "Robinson",
    "Shah", "Singh", "Smith", "Taylor", "Thomas", "Walker", "Williams", "Wilson",
]
REGIONS = [
    ("R001", "New York", "New York", "United States", "North America"),
    ("R002", "Austin", "Texas", "United States", "North America"),
    ("R003", "San Francisco", "California", "United States", "North America"),
    ("R004", "Toronto", "Ontario", "Canada", "North America"),
    ("R005", "London", "England", "United Kingdom", "Europe"),
    ("R006", "Berlin", "Berlin", "Germany", "Europe"),
    ("R007", "Bengaluru", "Karnataka", "India", "Asia Pacific"),
    ("R008", "Hyderabad", "Telangana", "India", "Asia Pacific"),
    ("R009", "Singapore", "Singapore", "Singapore", "Asia Pacific"),
    ("R010", "Sydney", "New South Wales", "Australia", "Asia Pacific"),
]
CHANNELS = ["Web", "Mobile App", "Retail Store", "Partner", "Email", "Social Media"]


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def random_date(rng: random.Random, start: date, end: date) -> date:
    return start + timedelta(days=rng.randint(0, (end - start).days))


def build_products() -> list[dict]:
    catalog = [
        ("Analytics Starter", "Software", "Analytics", 22, 79),
        ("Analytics Pro", "Software", "Analytics", 58, 189),
        ("CRM Essentials", "Software", "CRM", 31, 109),
        ("CRM Enterprise", "Software", "CRM", 92, 299),
        ("Support Desk", "Software", "Support", 27, 89),
        ("Campaign Studio", "Software", "Marketing", 44, 149),
        ("Data Connector", "Software", "Integration", 19, 69),
        ("Cloud Storage 1TB", "Cloud", "Storage", 12, 49),
        ("Cloud Compute S", "Cloud", "Compute", 35, 99),
        ("Cloud Compute M", "Cloud", "Compute", 72, 199),
        ("Implementation Pack", "Services", "Implementation", 280, 500),
        ("Data Migration", "Services", "Implementation", 430, 750),
        ("Admin Training", "Services", "Training", 140, 300),
        ("Analytics Workshop", "Services", "Training", 210, 450),
        ("Premium Support", "Services", "Support", 95, 220),
    ]
    return [
        {
            "product_id": f"P{index:03d}",
            "product_name": name,
            "category": category,
            "subcategory": subcategory,
            "unit_cost": cost,
            "list_price": price,
        }
        for index, (name, category, subcategory, cost, price) in enumerate(catalog, 1)
    ]


def generate(output_dir: Path, seed: int = 360, customer_count: int = 500) -> None:
    rng = random.Random(seed)
    today = date.today()
    start = today - timedelta(days=365 * 3)
    products = build_products()

    customers: list[dict] = []
    billing: list[dict] = []
    for index in range(1, customer_count + 1):
        first = rng.choice(FIRST_NAMES)
        last = rng.choice(LAST_NAMES)
        region = rng.choice(REGIONS)
        signup = random_date(rng, start, today - timedelta(days=30))
        age = rng.randint(20, 72)
        status = rng.choices(["Active", "At Risk", "Churned"], [0.72, 0.16, 0.12])[0]
        customer_id = f"C{index:05d}"
        customers.append(
            {
                "customer_id": customer_id,
                "first_name": first,
                "last_name": last,
                "email": f"{first}.{last}.{index}@example.com".lower(),
                "phone": f"+1-555-{index:04d}",
                "signup_date": signup.isoformat(),
                "customer_status": status,
                "acquisition_source": rng.choice(
                    ["Organic Search", "Paid Search", "Referral", "Event", "Social Media"]
                ),
                "date_of_birth": date(today.year - age, rng.randint(1, 12), 1).isoformat(),
                "region_id": region[0],
                "city": region[1],
                "state": region[2],
                "country": region[3],
                "market": region[4],
            }
        )
        billing.append(
            {
                "account_id": f"A{index:05d}",
                "customer_id": customer_id,
                "billing_plan": rng.choices(
                    ["Basic", "Professional", "Enterprise"], [0.45, 0.4, 0.15]
                )[0],
                "payment_method": rng.choice(["Card", "Bank Transfer", "Invoice"]),
                "credit_score_band": rng.choices(
                    ["Excellent", "Good", "Fair", "Limited"], [0.25, 0.45, 0.22, 0.08]
                )[0],
                "account_status": status,
            }
        )

    sales: list[dict] = []
    transaction_index = 1
    for customer in customers:
        if customer["customer_status"] == "Churned":
            order_count = rng.randint(1, 5)
            last_possible = today - timedelta(days=120)
        else:
            order_count = rng.randint(2, 12)
            last_possible = today
        signup = date.fromisoformat(customer["signup_date"])
        for order_number in range(1, order_count + 1):
            order_date = random_date(rng, signup, max(signup, last_possible))
            order_id = f"O{int(customer['customer_id'][1:]):05d}-{order_number:02d}"
            for _ in range(rng.randint(1, 3)):
                product = rng.choice(products)
                quantity = rng.randint(1, 5)
                discount_pct = rng.choice([0, 0, 0.05, 0.1, 0.15, 0.2])
                sales.append(
                    {
                        "transaction_id": f"T{transaction_index:07d}",
                        "order_id": order_id,
                        "customer_id": customer["customer_id"],
                        "product_id": product["product_id"],
                        "region_id": customer["region_id"],
                        "order_date": order_date.isoformat(),
                        "channel": rng.choice(CHANNELS[:4]),
                        "quantity": quantity,
                        "unit_price": product["list_price"],
                        "discount_pct": discount_pct,
                    }
                )
                transaction_index += 1

    tickets: list[dict] = []
    for index in range(1, int(customer_count * 1.3) + 1):
        customer = rng.choice(customers)
        opened = random_date(rng, date.fromisoformat(customer["signup_date"]), today)
        status = rng.choices(["Resolved", "Closed", "Open"], [0.58, 0.34, 0.08])[0]
        resolution = "" if status == "Open" else round(rng.uniform(1.5, 96), 2)
        satisfaction = (
            ""
            if status == "Open"
            else rng.choices([1, 2, 3, 4, 5], [2, 5, 18, 40, 35])[0]
        )
        tickets.append(
            {
                "ticket_id": f"S{index:06d}",
                "customer_id": customer["customer_id"],
                "opened_date": opened.isoformat(),
                "support_channel": rng.choice(["Email", "Phone", "Chat", "Web"]),
                "category": rng.choice(["Billing", "Technical", "Account", "Product Question"]),
                "priority": rng.choices(["Low", "Medium", "High", "Critical"], [35, 40, 20, 5])[0],
                "status": status,
                "resolution_hours": resolution,
                "satisfaction_score": satisfaction,
            }
        )

    marketing: list[dict] = []
    campaigns = ["Spring Growth", "Product Launch", "Win Back", "Upgrade Week", "Year End"]
    for index in range(1, customer_count * 2 + 1):
        customer = rng.choice(customers)
        impressions = rng.randint(1, 12)
        clicks = rng.randint(0, min(4, impressions))
        converted = clicks > 0 and rng.random() < 0.18
        marketing.append(
            {
                "engagement_id": f"M{index:07d}",
                "customer_id": customer["customer_id"],
                "engagement_date": random_date(
                    rng, date.fromisoformat(customer["signup_date"]), today
                ).isoformat(),
                "channel": rng.choice(["Email", "Social Media", "Paid Search"]),
                "campaign_name": rng.choice(campaigns),
                "impressions": impressions,
                "clicks": clicks,
                "converted": converted,
                "campaign_cost": round(impressions * rng.uniform(0.05, 0.8), 2),
            }
        )

    write_csv(output_dir / "crm_customers.csv", customers)
    write_csv(output_dir / "billing_accounts.csv", billing)
    write_csv(output_dir / "products.csv", products)
    write_csv(output_dir / "sales_transactions.csv", sales)
    write_csv(output_dir / "support_tickets.csv", tickets)
    write_csv(output_dir / "marketing_engagement.csv", marketing)
    print(
        f"Generated {len(customers)} customers, {len(sales)} transactions, "
        f"{len(tickets)} tickets, and {len(marketing)} marketing events in {output_dir}."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--seed", type=int, default=360)
    parser.add_argument("--customers", type=int, default=500)
    arguments = parser.parse_args()
    generate(arguments.output_dir, arguments.seed, arguments.customers)
