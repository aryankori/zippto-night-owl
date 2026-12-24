-- M4 step 1: one row per assigned user, and one row per user per week.
-- Needs the M2 tables (order_econ) because the margin per user uses the same
-- cost build-up as unit economics. The user, not the order, is the unit of
-- analysis: one customer places many orders, and orders from the same customer
-- are not independent, so testing per order would make the result look surer
-- than it is.
--
-- DECISION (margin per user): variable margin only = net revenue - rider cost
-- - packaging - refund, summed over the user's night orders. The Rs 2,300 night
-- store cost is left out on purpose: it is paid per store per night whichever
-- group the customer is in, so spreading it per order would make the group with
-- more orders look cheaper just by dilution.
-- Users with no night order keep a row with zeros, so they count in every average.

CREATE OR REPLACE TABLE user_level AS
WITH night AS (
    SELECT customer_id,
           count(*)                                                AS night_orders,
           sum(gmv)                                                AS night_gmv,
           sum(delivery_fee)                                       AS night_fee_paid,
           sum(net_revenue - rider_cost - packaging_cost)          AS night_margin_before_refund,
           sum(net_revenue - rider_cost - packaging_cost - refund_amount) AS night_margin_after_refund
    FROM order_econ
    WHERE is_night
    GROUP BY customer_id
),
day AS (
    SELECT customer_id, count(*) AS day_orders
    FROM order_econ
    WHERE NOT is_night
    GROUP BY customer_id
),
pre AS (
    SELECT customer_id, count(*) AS pre_orders, sum(gmv) AS pre_gmv
    FROM orders_clean
    WHERE status = 'DELIVERED' AND NOT since_launch
    GROUP BY customer_id
)
SELECT
    e.customer_id,
    e.experiment_group,
    c.city,
    c.signup_date,
    coalesce(p.pre_orders, 0)                       AS pre_orders,
    coalesce(p.pre_gmv, 0)                          AS pre_gmv,
    coalesce(n.night_orders, 0)                     AS night_orders,
    CAST(coalesce(n.night_orders, 0) > 0 AS INTEGER) AS ordered_at_night,
    coalesce(n.night_gmv, 0)                        AS night_gmv,
    coalesce(n.night_fee_paid, 0)                   AS night_fee_paid,
    coalesce(n.night_margin_before_refund, 0)       AS night_margin_before_refund,
    coalesce(n.night_margin_after_refund, 0)        AS night_margin_after_refund,
    coalesce(d.day_orders, 0)                       AS day_orders
FROM experiment_assignment AS e
JOIN customers AS c USING (customer_id)
LEFT JOIN night AS n USING (customer_id)
LEFT JOIN day   AS d USING (customer_id)
LEFT JOIN pre   AS p USING (customer_id);

-- weekly night orders per user for weeks 9 to 16 (zeros included)
CREATE OR REPLACE TABLE user_week AS
SELECT e.customer_id, e.experiment_group, w.week_no, count(o.order_id) AS night_orders
FROM experiment_assignment AS e
CROSS JOIN (SELECT DISTINCT week_no FROM order_econ) AS w
LEFT JOIN order_econ AS o
       ON o.customer_id = e.customer_id AND o.week_no = w.week_no AND o.is_night
GROUP BY e.customer_id, e.experiment_group, w.week_no;

SELECT count(*) AS rows_created FROM user_level;
