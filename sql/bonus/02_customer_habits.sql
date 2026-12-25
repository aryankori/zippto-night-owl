-- Bonus: do night users order more during the day too?
-- One row per assigned customer: night orders and day orders since launch
-- (weeks 9 to 16) and all orders before launch (weeks 1 to 8, when no night
-- service existed, so every order was a day order). Both periods are 56 days
-- long, so the counts can be compared directly. Customers with no orders keep a
-- row with zeros; leaving them out would make every average look higher.
--
-- "Night user" = 1 or more delivered night orders since launch.
CREATE OR REPLACE TABLE customer_habits AS
WITH counts AS (
    SELECT customer_id,
           count(*) FILTER (since_launch AND is_night)      AS night_orders,
           count(*) FILTER (since_launch AND NOT is_night)  AS day_orders,
           count(*) FILTER (NOT since_launch)               AS day_orders_before
    FROM orders_clean
    WHERE status = 'DELIVERED'
    GROUP BY customer_id
)
SELECT
    e.customer_id,
    coalesce(c.night_orders, 0)        AS night_orders,
    coalesce(c.day_orders, 0)          AS day_orders,
    coalesce(c.day_orders_before, 0)   AS day_orders_before,
    coalesce(c.night_orders, 0) > 0    AS night_user
FROM experiment_assignment AS e
LEFT JOIN counts AS c USING (customer_id)
ORDER BY e.customer_id;

SELECT count(*) AS rows_created FROM customer_habits;
