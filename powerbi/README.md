# Power BI Setup

1. Start the platform with `docker compose up --build`.
2. In Power BI Desktop, choose **Get Data > PostgreSQL database**.
3. Connect to `localhost:5432`, database `customer360`, with user and password `customer360`.
4. Import `customer360.bi_sales`, `customer360.vw_customer_360`,
   `customer360.vw_monthly_revenue`, and `customer360.vw_regional_performance`.
5. Add the measures from `measures.dax`.

## Recommended Pages

| Page | Visuals |
|---|---|
| Executive | Revenue, profit, customers, growth, monthly trend, category mix |
| Customer | CLV, retention, churn, repeat purchase rate, RFM segments, top customers |
| Regional | Revenue and profit map, market ranking, state and city drill-down |
| Operations | Ticket volume, resolution time, satisfaction, priority and status mix |

The repository does not include a binary `.pbix` file. The SQL views and DAX file are source
controlled so the semantic model can be reproduced and reviewed without opaque binary changes.

