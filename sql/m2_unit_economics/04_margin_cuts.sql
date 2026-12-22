-- M2 step 4: the tables the memo and the dashboard read.
-- All figures are Rs per delivered order since launch unless the name says total.

-- Night vs day build-up (the waterfall): each line is the average per order.
CREATE OR REPLACE TABLE margin_waterfall AS
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
    count(*)                                  AS orders,
    avg(gmv)                                  AS gmv,
    avg(discount)                             AS discount,
    avg(goods_margin)                         AS goods_margin_22pct,
    avg(delivery_fee)                         AS delivery_fee,
    avg(net_revenue)                          AS net_revenue,
    avg(rider_cost)                           AS rider_cost,
    avg(packaging_cost)                       AS packaging_cost,
    avg(night_store_cost)                     AS night_store_cost,
    avg(margin_before_refund)                 AS margin_before_refund,
    avg(refund_amount)                        AS refund,
    avg(margin_after_refund)                  AS margin_after_refund,
    sum(margin_before_refund)                 AS total_margin_before_refund,
    sum(margin_after_refund)                  AS total_margin_after_refund
FROM order_econ
GROUP BY is_night
ORDER BY is_night DESC;

-- By hour band (night, early, midday, evening, late).
CREATE OR REPLACE TABLE margin_by_band AS
SELECT
    hour_band,
    count(*)                      AS orders,
    avg(net_revenue)              AS net_revenue,
    avg(rider_cost)               AS rider_cost,
    avg(packaging_cost)           AS packaging_cost,
    avg(night_store_cost)         AS night_store_cost,
    avg(margin_before_refund)     AS margin_before_refund,
    avg(margin_after_refund)      AS margin_after_refund,
    sum(margin_after_refund)      AS total_margin_after_refund
FROM order_econ
GROUP BY hour_band
ORDER BY min(order_hour);

-- By city, night and day separately.
CREATE OR REPLACE TABLE margin_by_city AS
SELECT
    city,
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
    count(*)                      AS orders,
    avg(net_revenue)              AS net_revenue,
    avg(rider_cost)               AS rider_cost,
    avg(night_store_cost)         AS night_store_cost,
    avg(margin_before_refund)     AS margin_before_refund,
    avg(margin_after_refund)      AS margin_after_refund,
    sum(margin_after_refund)      AS total_margin_after_refund
FROM order_econ
GROUP BY city, is_night
ORDER BY city, is_night DESC;

-- Fixed night store cost and how much of it sat on empty store-nights.
CREATE OR REPLACE TABLE night_store_cost_summary AS
SELECT
    (SELECT count(DISTINCT store_id) FROM store_nights)                 AS night_stores,
    (SELECT count(DISTINCT night_date) FROM store_nights)               AS nights,
    (SELECT count(*) FROM store_nights)                                 AS store_nights,
    (SELECT count(*) FROM store_nights WHERE delivered_night_orders = 0) AS empty_store_nights,
    (SELECT sum(night_cost) FROM store_nights)                          AS total_night_store_cost,
    (SELECT coalesce(sum(night_cost), 0) FROM store_nights WHERE delivered_night_orders = 0) AS empty_store_night_cost,
    (SELECT sum(night_store_cost) FROM order_econ)                      AS cost_charged_to_orders;

SELECT count(*) AS rows_created FROM margin_by_band;
