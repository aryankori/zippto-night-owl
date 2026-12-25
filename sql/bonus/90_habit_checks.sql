-- Checks for 02_customer_habits.sql, same shape as M1, M2 and M4: (name, expected, actual).
SELECT 'every assigned customer appears once' AS check_name,
       (SELECT count(DISTINCT customer_id) FROM experiment_assignment) AS expected,
       (SELECT count(*) FROM customer_habits) AS actual
UNION ALL
SELECT 'night orders per customer add up to all night orders since launch',
       (SELECT count(*) FROM orders_clean WHERE status = 'DELIVERED' AND since_launch AND is_night),
       (SELECT sum(night_orders) FROM customer_habits)
UNION ALL
SELECT 'day orders per customer add up to all day orders since launch',
       (SELECT count(*) FROM orders_clean WHERE status = 'DELIVERED' AND since_launch AND NOT is_night),
       (SELECT sum(day_orders) FROM customer_habits)
UNION ALL
SELECT 'orders before launch add up to all orders in weeks 1 to 8',
       (SELECT count(*) FROM orders_clean WHERE status = 'DELIVERED' AND NOT since_launch),
       (SELECT sum(day_orders_before) FROM customer_habits)
UNION ALL
SELECT 'no night orders exist before launch', 0,
       (SELECT count(*) FROM orders_clean WHERE NOT since_launch AND is_night)
UNION ALL
SELECT 'both periods are the same length in days',
       (SELECT count(DISTINCT order_date) FROM orders_clean WHERE NOT since_launch),
       (SELECT count(DISTINCT order_date) FROM orders_clean WHERE since_launch);
