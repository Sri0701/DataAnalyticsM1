# Data Dictionary — Module 1

| Table | Grain | Primary / Composite Key | Key Columns & Notes |
|---|---|---|---|
| `synthetic_product_bridge` | Product | `product_id` | `seller_id`, `product_category`, `reference_list_price` |
| `synthetic_order_bridge` | Order | `order_id` | `customer_id`, `order_date`, `order_status`, `order_gross_value`, `seller_id`, `product_id`, `quantity` |
| `campaign_attribution` | Order attribution | `order_id` | `customer_id`, `campaign_id`, `conversion_date`, `attribution_model`, `attributed_conversion_fraction`, `attributed_order_value` |
| `marketing_campaign_spend` | Campaign + Date | `(campaign_id, report_date)` | `channel`, `campaign_objective`, `impressions`, `clicks`, `spend`, `platform_conversion_factor` |
| `inventory_snapshots` | Product + Date + Warehouse | `(product_id, snapshot_date, warehouse_id)` | `stock_quantity`, `record_source` |
| `product_cost_history` | Product + Date + Supplier | `(product_id, effective_date, supplier_id)` | `unit_cost`, `change_reason` |
| `refunds_returns` | Return | `return_id` | `order_id`, `product_id`, `seller_id`, `return_date`, `return_quantity`, `refund_amount`, `return_reason`, `refund_status` |
| `olist_customers_dataset` | Order-customer key | `customer_id` | `customer_unique_id` (repeat buyer key), `customer_zip_code_prefix`, `customer_city`, `customer_state` |
| `olist_closed_deals_dataset` | Closed MQL deal | `mql_id` | `seller_id`, `sdr_id`, `sr_id`, `won_date`, `business_segment`, `declared_monthly_revenue` |