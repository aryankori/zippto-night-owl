-- M2 step 2: night store cost, charged to the night orders it belongs to.
--
-- Rule from cost_sheet.json: every night-enabled store (16 stores) costs
-- Rs 2,300 for every night (00:00 to 04:00 IST) since launch, whether or not it
-- gets an order. A "night" is the calendar date of the 00:00 to 04:00 window.
--
-- DECISION (zero-order store-nights): a store-night with delivered orders
-- spreads its Rs 2,300 evenly over those orders. A store-night with NO
-- delivered order has nobody to spread over, so its Rs 2,300 is spread over ALL
-- night orders of the same CITY. Nothing is dropped: the total charged to night
-- orders equals 16 stores x nights x Rs 2,300 (checked in 90_checks.sql).
-- "Orders" here means delivered orders: cancelled orders earn no revenue.

CREATE OR REPLACE TABLE night_dates AS
SELECT CAST(d AS DATE) AS night_date
FROM generate_series(
    DATE '2026-09-28',
    (SELECT max(order_date) FROM orders_clean),
    INTERVAL 1 DAY) AS t(d);

-- one row per night-enabled store per night since launch, zero-order ones too
CREATE OR REPLACE TABLE store_nights AS
SELECT
    s.store_id,
    s.city,
    n.night_date,
    (SELECT night_store_cost_per_night FROM cost_params) AS night_cost,
    count(o.order_id) AS delivered_night_orders
FROM stores AS s
CROSS JOIN night_dates AS n
LEFT JOIN orders_clean AS o
       ON o.store_id = s.store_id
      AND o.order_date = n.night_date
      AND o.is_night
      AND o.status = 'DELIVERED'
WHERE s.night_enabled
GROUP BY s.store_id, s.city, n.night_date;

-- per city: Rs spread over every night order because their store-night was empty
CREATE OR REPLACE TABLE city_empty_night_cost AS
SELECT
    c.city,
    c.empty_store_nights,
    c.empty_cost,
    n.night_orders,
    c.empty_cost / n.night_orders AS empty_cost_per_night_order
FROM (
    SELECT city,
           count(*) FILTER (WHERE delivered_night_orders = 0)            AS empty_store_nights,
           coalesce(sum(night_cost) FILTER (WHERE delivered_night_orders = 0), 0) AS empty_cost
    FROM store_nights
    GROUP BY city
) AS c
JOIN (
    SELECT city, count(*) AS night_orders
    FROM orders_clean
    WHERE is_night AND since_launch AND status = 'DELIVERED'
    GROUP BY city
) AS n USING (city);

SELECT count(*) AS rows_created FROM store_nights;
