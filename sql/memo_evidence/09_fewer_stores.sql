-- Memo evidence 9: what if a city keeps its night orders but opens fewer night stores?
-- The Rs 2,300 is paid per store per night, so fewer stores need fewer orders.
--
-- ASSUMPTION, not measured: every customer of a closed store orders from the
-- stores that stay open, so the city keeps all its orders. The two "needed"
-- columns show how far that can be wrong: the share of the expected orders the
-- city must keep to break even. Over 100 means it must grow.
--
-- Orders and margin per order are the ones in 05_fee_restored.sql: everyone pays
-- Rs 25 and orders like the control group. Four weeks = 28 nights.
-- busiest_store_night = most delivered orders one store had in one night so far,
-- to compare with orders_per_store_night, which is an average.
CREATE OR REPLACE TABLE fewer_stores AS
WITH assigned AS (
    SELECT c.city,
           count(*)                                              AS users,
           count(*) FILTER (e.experiment_group = 'control')      AS control_users
    FROM experiment_assignment AS e
    JOIN customers AS c USING (customer_id)
    GROUP BY c.city
),
night AS (
    SELECT o.city,
           count(*) FILTER (e.experiment_group = 'control')      AS control_orders,
           avg(o.goods_margin + 25 - o.rider_cost - o.packaging_cost) AS contribution,
           avg(o.refund_amount)                                  AS refund
    FROM order_econ AS o
    JOIN experiment_assignment AS e USING (customer_id)
    WHERE o.is_night
    GROUP BY o.city
),
busiest AS (
    SELECT city, max(delivered_night_orders) AS orders FROM store_nights GROUP BY city
),
plan AS (
    SELECT n.city,
           s.stores,
           n.control_orders / a.control_users * a.users / 56.0   AS orders_per_night,
           n.contribution,
           n.contribution - n.refund                             AS contribution_full_refund,
           s.stores * p.night_store_cost_per_night               AS store_cost_per_night,
           b.orders                                              AS busiest
    FROM night AS n
    JOIN assigned AS a USING (city)
    JOIN busiest AS b USING (city)
    CROSS JOIN (VALUES (4), (3), (2)) AS s(stores)
    CROSS JOIN cost_params AS p
)
SELECT
    city,
    stores                                                                    AS night_stores,
    round(orders_per_night / stores, 1)                                       AS orders_per_store_night,
    busiest                                                                   AS busiest_store_night,
    round(28 * (orders_per_night * contribution - store_cost_per_night), 0)   AS four_weeks_no_refund,
    round(28 * (orders_per_night * contribution_full_refund - store_cost_per_night), 0) AS four_weeks_full_refund,
    round(100 * store_cost_per_night / (orders_per_night * contribution), 1)  AS needed_pct_no_refund,
    round(100 * store_cost_per_night / (orders_per_night * contribution_full_refund), 1) AS needed_pct_full_refund
FROM plan
ORDER BY sum(orders_per_night) OVER (PARTITION BY city) DESC, stores DESC;

SELECT count(*) AS rows_created FROM fewer_stores;
