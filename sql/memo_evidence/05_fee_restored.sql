-- Memo evidence 5: what changes if every night order pays the Rs 25 fee again?
-- The memo's test puts the fee back, so its pass mark must use the break-even
-- WITH the fee, not the break-even at today's mix of free and paid orders
-- (03_breakeven_by_city.sql).
--
-- Expected volume: the control group already pays Rs 25, so its night orders per
-- assigned user are applied to every assigned user of the city, then divided by
-- 4 night stores x 56 nights. This assumes everyone behaves like the control group.
-- Break-even = Rs 2,300 / contribution per order, with the fee set to Rs 25 on
-- every order. Refunds are read in the same three ways as 04_refund_treatment.sql.
CREATE OR REPLACE TABLE fee_restored AS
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
           count(*)                                              AS orders,
           count(*) FILTER (e.experiment_group = 'control')      AS control_orders,
           avg(o.goods_margin + 25 - o.rider_cost - o.packaging_cost) AS contribution,
           avg(o.refund_amount)                                  AS refund
    FROM order_econ AS o
    JOIN experiment_assignment AS e USING (customer_id)
    WHERE o.is_night
    GROUP BY o.city
)
SELECT
    n.city,
    round(n.orders / (4 * 56.0), 1)                                        AS actual_orders_per_store_night,
    round(n.control_orders / a.control_users * a.users / (4 * 56.0), 1)    AS expected_orders_with_fee,
    round(n.contribution, 2)                                               AS contribution_with_fee,
    round(p.night_store_cost_per_night / n.contribution, 1)                AS breakeven_no_refund,
    round(p.night_store_cost_per_night
          / (n.contribution - p.gross_margin * n.refund), 1)               AS breakeven_commission_only,
    round(p.night_store_cost_per_night / (n.contribution - n.refund), 1)   AS breakeven_full_refund
FROM night AS n
JOIN assigned AS a USING (city)
CROSS JOIN cost_params AS p
ORDER BY expected_orders_with_fee DESC;

SELECT count(*) AS rows_created FROM fee_restored;
