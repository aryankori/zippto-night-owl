-- Q5: On-time % (delivered within the promised minutes), night and day, since launch.
-- On time = delivered_minutes <= promised_minutes. Delivered orders only,
-- because cancelled orders have no delivery time.
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
    count(*)                                         AS orders,
    count(*) FILTER (WHERE delivered_minutes <= promised_minutes) AS on_time_orders,
    round(100.0 * count(*) FILTER (WHERE delivered_minutes <= promised_minutes) / count(*), 2) AS on_time_pct
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch
GROUP BY is_night
ORDER BY is_night DESC;
