# Data Quality Assessment Report — Module 1

## 1. Executive Summary
- Raw files profiled: 9 CSV datasets (`data/raw/`), preserved unmodified.
- Exact duplicate rows removed: 0 across all datasets.
- Pipeline outputs generated: `data/cleaned/*_cleaned.csv` and `data/processed/*_processed.csv` via `scripts/clean_pipeline.py`.
- Primary architectural finding: Two ID namespaces coexist (synthetic `SYN_*` tables vs. Olist hashed IDs), with **100% non-overlapping cross-domain keys**.

## 2. Dataset Volume & Completeness
| Dataset | Rows | Cols | Exact Duplicates | Notable Missingness |
|---|---:|---:|---:|---|
| campaign_attribution | 30,000 | 8 | 0 | None |
| inventory_snapshots | 115,500 | 5 | 0 | None (361 zero-stock snapshots) |
| marketing_campaign_spend | 1,145 | 9 | 0 | None |
| olist_closed_deals_dataset | 842 | 14 | 0 | Heavy nulls in `has_company` (92.52%), `has_gtin` (92.40%), `average_stock` (92.16%), `declared_product_catalog_size` (91.81%); `lead_behaviour_profile` (21.02%) |
| olist_customers_dataset | 99,441 | 5 | 0 | None (96,096 unique `customer_unique_id`) |
| product_cost_history | 3,290 | 5 | 0 | None |
| refunds_returns | 3,800 | 10 | 0 | None |
| synthetic_order_bridge | 30,000 | 8 | 0 | None |
| synthetic_product_bridge | 2,500 | 4 | 0 | None |

## 3. Referential Integrity & Broken Relationships
- **Intact synthetic joins (0 orphans):**
  - `campaign_attribution.order_id` -> `synthetic_order_bridge.order_id`
  - `campaign_attribution.campaign_id` -> `marketing_campaign_spend.campaign_id`
  - `refunds_returns.order_id` -> `synthetic_order_bridge.order_id`
  - `refunds_returns.product_id` -> `synthetic_product_bridge.product_id`
  - `synthetic_order_bridge.product_id` -> `synthetic_product_bridge.product_id`
  - `inventory_snapshots.product_id` -> `synthetic_product_bridge.product_id`
  - `product_cost_history.product_id` -> `synthetic_product_bridge.product_id`
- **Broken cross-domain joins (documented, not forced via FK):**
  - `campaign_attribution.customer_id` -> `olist_customers_dataset.customer_id` (14,621 / 14,621 unmatched)
  - `synthetic_order_bridge.customer_id` -> `olist_customers_dataset.customer_id` (14,621 / 14,621 unmatched)
  - `olist_closed_deals_dataset.seller_id` -> `synthetic_order_bridge.seller_id` (842 / 842 unmatched)

## 4. Key Cleaning Decisions & Assumptions
- **No blind row deletion:** High-null CRM attributes in `olist_closed_deals_dataset` are retained as `NULL` rather than dropping rows.
- **Date standardization:** Parsed string date columns to ISO `YYYY-MM-DD`.
- **Grain preservation:** Kept order-level (`synthetic_order_bridge`), snapshot-level (`inventory_snapshots`), and campaign-report-level (`marketing_campaign_spend`) grains separate to avoid fan-out/double-counting.
- **Zero-stock handling:** Retained `stock_quantity = 0` records as valid stockout observations.