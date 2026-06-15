# Data Dictionary

## Dimensions

| Table | Grain | Business Key | Purpose |
|---|---|---|---|
| `dim_customer` | One row per customer | `customer_id` | Unified CRM and billing profile |
| `dim_product` | One row per product | `product_id` | Product hierarchy and pricing |
| `dim_region` | One row per sales region | `region_id` | Geographic rollups |
| `dim_date` | One row per calendar date | `date_key` (`YYYYMMDD`) | Time intelligence |
| `dim_channel` | One row per channel | `channel_id` | Digital, physical, and assisted channels |

## Facts

| Table | Grain | Measures |
|---|---|---|
| `fact_customer_transactions` | One product line in an order | Revenue, quantity, cost, profit, discount |
| `fact_support_tickets` | One support ticket | Resolution hours, satisfaction score |
| `fact_marketing_engagement` | One customer-campaign event | Impressions, clicks, conversion, campaign cost |

## KPI Definitions

| KPI | Definition |
|---|---|
| Customer Lifetime Value | Sum of recognized transaction revenue per customer |
| Retention Rate | Prior-period buyers who also bought in the current period / prior-period buyers |
| Churn Rate | 100% minus retention rate for the selected period |
| Repeat Purchase Rate | Customers with more than one order / all purchasing customers |
| Average Order Value | Revenue / distinct orders |
| Revenue Growth | Month-over-month percentage change in revenue |
| Resolution Time | Average hours to resolve closed or resolved tickets |
| Customer Satisfaction | Average ticket satisfaction score on a 1-5 scale |

