# Architecture

```mermaid
flowchart LR
    CRM[CRM CSV] --> ETL[Python + Pandas ETL]
    Sales[Sales CSV] --> ETL
    Support[Support CSV] --> ETL
    Marketing[Marketing CSV] --> ETL
    Billing[Billing CSV] --> ETL
    ETL --> Quality[Validation and Cleansing]
    Quality --> DW[(PostgreSQL Customer 360)]
    DW --> Star[Star Schema and BI Views]
    Star --> API[FastAPI Analytics API]
    Star --> PBI[Power BI Dashboards]
```

## Warehouse Model

```mermaid
erDiagram
    DIM_CUSTOMER ||--o{ FACT_CUSTOMER_TRANSACTIONS : customer
    DIM_PRODUCT ||--o{ FACT_CUSTOMER_TRANSACTIONS : product
    DIM_REGION ||--o{ FACT_CUSTOMER_TRANSACTIONS : region
    DIM_DATE ||--o{ FACT_CUSTOMER_TRANSACTIONS : date
    DIM_CHANNEL ||--o{ FACT_CUSTOMER_TRANSACTIONS : channel
    DIM_CUSTOMER ||--o{ FACT_SUPPORT_TICKETS : customer
    DIM_DATE ||--o{ FACT_SUPPORT_TICKETS : opened_date
    DIM_CHANNEL ||--o{ FACT_SUPPORT_TICKETS : support_channel
    DIM_CUSTOMER ||--o{ FACT_MARKETING_ENGAGEMENT : customer
    DIM_DATE ||--o{ FACT_MARKETING_ENGAGEMENT : engagement_date
    DIM_CHANNEL ||--o{ FACT_MARKETING_ENGAGEMENT : campaign_channel
```

The transaction fact is the primary business-process fact. Support and marketing use separate
facts because their grains differ: one row per ticket and one row per customer-campaign event.
Conformed customer, date, and channel dimensions make cross-domain analysis possible.

