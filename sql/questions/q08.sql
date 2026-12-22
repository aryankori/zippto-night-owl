-- Q8: Night repeat rate: of customers with at least one night order since launch,
-- what % placed 2 or more? Delivered night orders only.
WITH per_customer AS (
    SELECT customer_id, count(*) AS night_orders
    FROM orders_clean
    WHERE status = 'DELIVERED' AND since_launch AND is_night
    GROUP BY customer_id
)
SELECT
    count(*)                                   AS night_customers,
    count(*) FILTER (WHERE night_orders >= 2)  AS repeat_customers,
    round(100.0 * count(*) FILTER (WHERE night_orders >= 2) / count(*), 2) AS night_repeat_rate_pct
FROM per_customer;
