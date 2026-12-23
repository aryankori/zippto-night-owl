-- M2 step 3: one row per delivered order since launch, with every cost line.
--
-- Build-up, in this order (cost_sheet.json notes):
--   goods_margin     = 22% x (GMV - discount)
--   net_revenue      = goods_margin + delivery_fee
--   margin_before_refund = net_revenue - rider_cost - packaging - night_store_cost
--   margin_after_refund  = margin_before_refund - refund_amount
--
-- DECISION (refunds): a refund hands the customer's money back, but the goods
-- are not returned, so Zippto still paid for them. The lost cash is the FULL
-- refunded amount, so it is subtracted in full, from the order it belongs to
-- (night/day by the ORIGINAL order time). questions.md Q6 defines the margin
-- without refunds, so both columns are kept: Q6 uses margin_before_refund and
-- the "are night orders margin-positive" answer is given after refunds too.
-- Rider cost is looked up by the IST hour the order was placed.
-- Cancelled orders are excluded: no goods delivered, no revenue.

CREATE OR REPLACE TABLE order_econ AS
SELECT
    o.order_id,
    o.customer_id,
    o.city,
    o.store_id,
    o.order_date,
    o.order_hour,
    o.week_no,
    o.is_night,
    CASE
        WHEN o.order_hour < 4  THEN 'night 00-04'
        WHEN o.order_hour < 10 THEN 'early 06-10'      -- stores are closed 04:00 to 05:59
        WHEN o.order_hour < 16 THEN 'midday 10-16'
        WHEN o.order_hour < 22 THEN 'evening 16-22'
        ELSE 'late 22-24'
    END AS hour_band,
    o.gmv,
    o.discount,
    o.delivery_fee,
    o.promised_minutes,
    o.delivered_minutes,
    o.delivered_minutes <= o.promised_minutes                     AS on_time,
    p.gross_margin * (o.gmv - o.discount)                         AS goods_margin,
    p.gross_margin * (o.gmv - o.discount) + o.delivery_fee        AS net_revenue,
    r.rider_cost,
    p.packaging_per_order                                         AS packaging_cost,
    CASE WHEN o.is_night
         THEN sn.night_cost / sn.delivered_night_orders + e.empty_cost_per_night_order
         ELSE 0 END                                               AS night_store_cost,
    o.refund_amount
FROM orders_clean AS o
CROSS JOIN cost_params AS p
JOIN rider_cost_by_hour AS r USING (order_hour)
LEFT JOIN store_nights AS sn
       ON o.is_night
      AND sn.store_id = o.store_id
      AND sn.night_date = o.order_date
LEFT JOIN city_empty_night_cost AS e
       ON o.is_night AND e.city = o.city
WHERE o.status = 'DELIVERED'
  AND o.since_launch;

ALTER TABLE order_econ ADD COLUMN margin_before_refund DOUBLE;
ALTER TABLE order_econ ADD COLUMN margin_after_refund DOUBLE;
UPDATE order_econ
SET margin_before_refund = net_revenue - rider_cost - packaging_cost - night_store_cost,
    margin_after_refund  = net_revenue - rider_cost - packaging_cost - night_store_cost - refund_amount;

SELECT count(*) AS rows_created FROM order_econ;
