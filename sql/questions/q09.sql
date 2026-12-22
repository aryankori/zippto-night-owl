-- Q9: Refund rate (refunded GMV as % of GMV), night and day, since launch.
-- Refund counted in the period of its original order; delivered orders only.
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
    round(sum(gmv), 2)                              AS gmv,
    round(sum(refund_amount), 2)                    AS refunded_gmv,
    round(100.0 * sum(refund_amount) / sum(gmv), 2) AS refund_rate_pct
FROM orders_clean
WHERE status = 'DELIVERED' AND since_launch
GROUP BY is_night
ORDER BY is_night DESC;
