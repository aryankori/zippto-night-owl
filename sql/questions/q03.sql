-- Q3: Share of orders since launch that are night orders (%).
-- Delivered orders only; night = placed 00:00 to 03:59 IST.
SELECT
    count(*) FILTER (WHERE is_night)               AS night_orders,
    count(*)                                       AS all_orders,
    round(100.0 * count(*) FILTER (WHERE is_night) / count(*), 2) AS night_share_pct
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch;
