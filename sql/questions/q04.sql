-- Q4: Average order value (GMV) of night orders and of day orders since launch.
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
    count(*)             AS orders,
    round(avg(gmv), 2)   AS aov_gmv
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch
GROUP BY is_night
ORDER BY is_night DESC;
