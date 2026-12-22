-- Q2: Net GMV (GMV minus refunds) by city since launch, ranked.
-- Delivered orders only. A refund is counted against the city and period of its
-- original order (refund_amount sits on the order row; see 06_build_orders_clean.sql).
SELECT
    rank() OVER (ORDER BY sum(gmv - refund_amount) DESC) AS rank,
    city,
    round(sum(gmv), 2)                AS gmv,
    round(sum(refund_amount), 2)      AS refunds,
    round(sum(gmv - refund_amount), 2) AS net_gmv
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch
GROUP BY city
ORDER BY rank;
