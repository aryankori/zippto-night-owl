-- Checks: each row is one test of the cleaning. "expected" vs "actual".
-- pipeline/run_m1.py stops with an error if any check fails, so a broken
-- cleaning step can never quietly reach the answers or the dashboard.

SELECT 'every city spelling is in the mapping' AS check_name,
       0 AS expected,
       (SELECT count(*) FROM s1_city WHERE city_clean IS NULL) AS actual

UNION ALL
SELECT 'cleaned order city matches the city of its store', 0,
       (SELECT count(*) FROM orders_clean o JOIN stores s USING (store_id) WHERE o.city <> s.city)

UNION ALL
SELECT 'every timestamp parsed', 0,
       (SELECT count(*) FROM s2_time WHERE created_at_ist IS NULL)

UNION ALL
SELECT 'timestamp format agrees with source_system (Z only on legacy_pos)', 0,
       (SELECT count(*) FROM raw_orders
        WHERE (source_system = 'legacy_pos') <> (created_at LIKE '%Z'))

UNION ALL
SELECT 'duplicate copies are identical once city and time are fixed', 0,
       (SELECT count(*) FROM (
            SELECT order_id
            FROM s2_time
            GROUP BY order_id
            HAVING count(DISTINCT (customer_id, store_id, rider_id, city_clean, created_at_ist,
                                   status, gmv, discount, delivery_fee, promo_code,
                                   promised_minutes, delivered_minutes, is_test)) > 1))

UNION ALL
SELECT 'order_id is unique in orders_clean', 0,
       (SELECT count(*) - count(DISTINCT order_id) FROM orders_clean)

UNION ALL
SELECT 'test markers agree (is_test, C_TEST_QA, T-prefixed id)', 0,
       (SELECT count(*) FROM raw_orders
        WHERE NOT ((is_test = 'True') = (customer_id = 'C_TEST_QA')
               AND (is_test = 'True') = (order_id LIKE 'T%')))

UNION ALL
SELECT 'no test customer left in orders_clean', 0,
       (SELECT count(*) FROM orders_clean WHERE customer_id = 'C_TEST_QA')

UNION ALL
SELECT 'every refund links to a DELIVERED order', 0,
       (SELECT count(*) FROM refunds_clean r
        LEFT JOIN orders_clean o USING (order_id)
        WHERE o.status IS DISTINCT FROM 'DELIVERED')

UNION ALL
SELECT 'no refund is larger than its order GMV', 0,
       (SELECT count(*) FROM refunds_clean r JOIN orders_clean o USING (order_id)
        WHERE r.refund_amount > o.gmv)

UNION ALL
SELECT 'at most one refund per order', 0,
       (SELECT count(*) - count(DISTINCT order_id) FROM refunds_clean)

UNION ALL
SELECT 'no orders 04:00 to 05:59 IST (stores closed; proves the UTC shift)', 0,
       (SELECT count(*) FROM orders_clean WHERE order_hour IN (4, 5))

UNION ALL
SELECT 'no night orders before launch on 28 Sep', 0,
       (SELECT count(*) FROM orders_clean WHERE is_night AND NOT since_launch)

UNION ALL
SELECT 'night orders only at night-enabled stores', 0,
       (SELECT count(*) FROM orders_clean o JOIN stores s USING (store_id)
        WHERE o.is_night AND NOT s.night_enabled)

UNION ALL
SELECT 'every delivered order has delivered_minutes', 0,
       (SELECT count(*) FROM orders_clean WHERE status = 'DELIVERED' AND delivered_minutes IS NULL)

UNION ALL
SELECT 'every order customer exists in customers.csv', 0,
       (SELECT count(*) FROM orders_clean WHERE customer_id NOT IN (SELECT customer_id FROM customers))

UNION ALL
SELECT 'every customer has an experiment group', 0,
       (SELECT count(*) FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM experiment_assignment))

UNION ALL
SELECT 'rows reconcile: raw - duplicates - tests - refunds = orders_clean', 0,
       (SELECT (SELECT count(*) FROM raw_orders)
             - ((SELECT count(*) FROM s2_time) - (SELECT count(*) FROM s3_dedup))
             - (SELECT count(*) FROM s3_dedup WHERE is_test <> 'False')
             - (SELECT count(*) FROM refunds_clean)
             - (SELECT count(*) FROM orders_clean));
