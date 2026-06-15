from pathlib import Path

import pandas as pd

SOURCE_FILES = {
    "customers": "crm_customers.csv",
    "billing": "billing_accounts.csv",
    "products": "products.csv",
    "sales": "sales_transactions.csv",
    "support": "support_tickets.csv",
    "marketing": "marketing_engagement.csv",
}


def extract_sources(raw_data_dir: Path) -> dict[str, pd.DataFrame]:
    missing = [
        filename
        for filename in SOURCE_FILES.values()
        if not (raw_data_dir / filename).is_file()
    ]
    if missing:
        raise FileNotFoundError(f"Missing source files: {', '.join(missing)}")
    return {
        name: pd.read_csv(raw_data_dir / filename)
        for name, filename in SOURCE_FILES.items()
    }
