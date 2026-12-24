-- M4 checks, same shape as M1 and M2: (name, expected, actual).
SELECT 'every assigned user appears once in user_level' AS check_name,
       (SELECT count(DISTINCT customer_id) FROM experiment_assignment) AS expected,
       (SELECT count(*) FROM user_level) AS actual
UNION ALL
SELECT 'no QA test customer in the assignment table', 0,
       (SELECT count(*) FROM experiment_assignment WHERE customer_id LIKE 'C_TEST%')
UNION ALL
SELECT 'every night-order customer is assigned to a group', 0,
       (SELECT count(DISTINCT customer_id) FROM order_econ
        WHERE is_night AND customer_id NOT IN (SELECT customer_id FROM experiment_assignment))
UNION ALL
SELECT 'night orders per user add up to all night orders (M2)',
       (SELECT count(*) FROM order_econ WHERE is_night),
       (SELECT sum(night_orders) FROM user_level)
UNION ALL
SELECT 'weekly night orders add up to the same total',
       (SELECT count(*) FROM order_econ WHERE is_night),
       (SELECT sum(night_orders) FROM user_week)
UNION ALL
SELECT 'free_delivery group paid Rs 0 night fee on every night order', 0,
       (SELECT count(*) FROM order_econ o JOIN experiment_assignment e USING (customer_id)
        WHERE o.is_night AND e.experiment_group = 'free_delivery' AND o.delivery_fee <> 0)
UNION ALL
SELECT 'control group paid Rs 25 night fee on every night order', 0,
       (SELECT count(*) FROM order_econ o JOIN experiment_assignment e USING (customer_id)
        WHERE o.is_night AND e.experiment_group = 'control' AND o.delivery_fee <> 25)
UNION ALL
SELECT 'every user belongs to one of the two groups', 0,
       (SELECT count(*) FROM experiment_assignment WHERE experiment_group NOT IN ('free_delivery', 'control'))
UNION ALL
SELECT 'no customer signed up after the assignment date', 0,
       (SELECT count(*) FROM user_level WHERE signup_date >= DATE '2026-09-28');
