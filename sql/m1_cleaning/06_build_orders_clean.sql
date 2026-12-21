-- Step 6: final typed orders table with helper columns.
-- No rows are removed. We give each column its real type and add the fields
-- every later question needs, so the definitions live in ONE place:
--   is_night      : placed 00:00 to 03:59 IST (questions.md definition)
--   since_launch  : placed on or after 28 Sep 2026 00:00 IST
--   week_no       : week 1 starts Mon 3 Aug 2026
--   refund_amount : total refunded for this order (0 if none)

CREATE OR REPLACE TABLE orders_clean AS
SELECT
    o.order_id,
    o.customer_id,
    o.store_id,
    o.rider_id,
    o.city_clean                                   AS city,
    o.created_at_ist,
    CAST(o.created_at_ist AS DATE)                 AS order_date,
    hour(o.created_at_ist)                         AS order_hour,
    hour(o.created_at_ist) < 4                     AS is_night,
    o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00' AS since_launch,
    date_diff('day', DATE '2026-08-03', CAST(o.created_at_ist AS DATE)) // 7 + 1 AS week_no,
    o.source_system,                               -- kept for lineage only
    o.status,
    CAST(o.gmv               AS DOUBLE)  AS gmv,
    CAST(o.discount          AS DOUBLE)  AS discount,
    CAST(o.delivery_fee      AS DOUBLE)  AS delivery_fee,
    o.promo_code,
    CAST(o.promised_minutes  AS INTEGER) AS promised_minutes,
    CAST(o.delivered_minutes AS DOUBLE)  AS delivered_minutes,  -- NULL for cancelled orders
    coalesce(r.refund_amount, 0)         AS refund_amount
FROM s5_orders AS o
LEFT JOIN (
    SELECT order_id, sum(refund_amount) AS refund_amount
    FROM refunds_clean
    GROUP BY order_id
) AS r USING (order_id);

SELECT 0 AS rows_affected;
