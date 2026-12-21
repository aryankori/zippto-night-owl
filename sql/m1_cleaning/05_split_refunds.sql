-- Step 5: move refunds into their own table.
-- Problem: a refund is stored as an extra NEGATIVE row (status REFUNDED,
-- order_id = original id + '-R'). If we left it in the orders table, it would
-- count as an extra order and pull averages down.
-- Fix: refunds become a separate table, linked back by the original order_id,
-- with the amount made positive. Orders keep only DELIVERED and CANCELLED rows.

CREATE OR REPLACE TABLE refunds_clean AS
SELECT
    replace(order_id, '-R', '') AS order_id,      -- link to the original order
    -CAST(gmv AS DOUBLE)        AS refund_amount, -- stored negative, make positive
    created_at_ist              AS refunded_at_ist
FROM s4_no_test
WHERE status = 'REFUNDED';

CREATE OR REPLACE TABLE s5_orders AS
SELECT *
FROM s4_no_test
WHERE status <> 'REFUNDED';

SELECT count(*) AS rows_affected
FROM s4_no_test
WHERE status = 'REFUNDED';
