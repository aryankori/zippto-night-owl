-- M2 checks. Same shape as M1: (name, expected, actual); all must match.
SELECT 'night store cost charged to orders = 16 stores x nights x Rs 2,300' AS check_name,
       round((SELECT sum(night_cost) FROM store_nights), 2) AS expected,
       round((SELECT sum(night_store_cost) FROM order_econ), 2) AS actual
UNION ALL
SELECT 'night-enabled stores x nights = store-nights',
       (SELECT count(*) FROM stores WHERE night_enabled) * (SELECT count(*) FROM night_dates),
       (SELECT count(*) FROM store_nights)
UNION ALL
SELECT 'order_econ rows = delivered orders since launch',
       (SELECT count(*) FROM orders_clean WHERE status = 'DELIVERED' AND since_launch),
       (SELECT count(*) FROM order_econ)
UNION ALL
SELECT 'every order found a rider cost for its hour',
       0, (SELECT count(*) FROM order_econ WHERE rider_cost IS NULL)
UNION ALL
SELECT 'every night order has a night store cost',
       0, (SELECT count(*) FROM order_econ WHERE is_night AND night_store_cost IS NULL)
UNION ALL
SELECT 'no day order carries a night store cost',
       0, (SELECT count(*) FROM order_econ WHERE NOT is_night AND night_store_cost <> 0)
UNION ALL
SELECT 'refunds in order_econ = refunds on delivered orders since launch',
       round((SELECT sum(refund_amount) FROM orders_clean WHERE status = 'DELIVERED' AND since_launch), 2),
       round((SELECT sum(refund_amount) FROM order_econ), 2)
UNION ALL
SELECT 'band totals add up to the overall margin',
       round((SELECT sum(margin_after_refund) FROM order_econ), 2),
       round((SELECT sum(total_margin_after_refund) FROM margin_by_band), 2);
