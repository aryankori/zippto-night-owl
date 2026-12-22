-- Q1: How many delivered orders are there after cleaning (all 16 weeks)?
SELECT count(*) AS delivered_orders
FROM orders_clean
WHERE status = 'DELIVERED';
