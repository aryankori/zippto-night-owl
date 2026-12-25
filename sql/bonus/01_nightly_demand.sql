-- Bonus step 1: the two tables the 4-week night demand forecast starts from.
-- Run by pipeline/run_forecast.py after the M2 files, because it uses
-- order_econ, night_dates and cost_params.
--
-- nightly_demand: one row per night, city and experiment group.
-- The list of nights is crossed with the list of groups first and the orders are
-- joined on afterwards, so a night with no order would still show as a 0 row.
-- "users" is every assigned user of that city and group, whether they ordered or not.

CREATE OR REPLACE TABLE nightly_demand AS
WITH groups AS (
    SELECT c.city, e.experiment_group, count(*) AS users
    FROM experiment_assignment AS e
    JOIN customers AS c USING (customer_id)
    GROUP BY c.city, e.experiment_group
),
night_orders AS (
    SELECT o.order_date, o.city, e.experiment_group, count(*) AS night_orders
    FROM order_econ AS o
    JOIN experiment_assignment AS e USING (customer_id)
    WHERE o.is_night
    GROUP BY o.order_date, o.city, e.experiment_group
)
SELECT
    n.night_date                                              AS order_date,
    date_diff('day', DATE '2026-08-03', n.night_date) // 7 + 1 AS week_no,
    g.city,
    g.experiment_group,
    g.users,
    coalesce(o.night_orders, 0)                               AS night_orders
FROM night_dates AS n
CROSS JOIN groups AS g
LEFT JOIN night_orders AS o
       ON o.order_date = n.night_date
      AND o.city = g.city
      AND o.experiment_group = g.experiment_group
ORDER BY g.city, g.experiment_group, order_date;

-- forecast_breakeven: orders a store-night needs to cover its Rs 2,300.
-- Same sums as sql/memo_evidence/03_breakeven_by_city.sql (today's mix of free and
-- paid orders) and 05_fee_restored.sql (Rs 25 on every order), plus an 'All' row.
CREATE OR REPLACE TABLE forecast_breakeven AS
WITH night AS (
    SELECT city, store_id,
           net_revenue - rider_cost - packaging_cost       AS earns_today,
           goods_margin + 25 - rider_cost - packaging_cost AS earns_with_fee,
           refund_amount
    FROM order_econ
    WHERE is_night
)
SELECT
    coalesce(n.city, 'All')                                                AS city,
    count(DISTINCT store_id)                                               AS night_stores,
    any_value(p.night_store_cost_per_night) / avg(earns_today)             AS today_before_refunds,
    any_value(p.night_store_cost_per_night) / avg(earns_today - refund_amount)    AS today_after_refunds,
    any_value(p.night_store_cost_per_night) / avg(earns_with_fee)          AS fee_before_refunds,
    any_value(p.night_store_cost_per_night) / avg(earns_with_fee - refund_amount) AS fee_after_refunds
FROM night AS n
CROSS JOIN cost_params AS p
GROUP BY ROLLUP (n.city)
ORDER BY city;

SELECT count(*) AS rows_created FROM nightly_demand;
