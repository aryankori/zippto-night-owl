-- Q7: Which city has the most negative contribution margin per night order?
-- Same margin as Q6 (before refunds), night orders only, ranked worst first.
SELECT
    rank() OVER (ORDER BY avg(margin_before_refund)) AS worst_rank,
    city,
    count(*)                            AS night_orders,
    round(avg(margin_before_refund), 2) AS margin_per_night_order,
    round(avg(margin_after_refund), 2)  AS margin_per_night_order_after_refunds
FROM order_econ
WHERE is_night
GROUP BY city
ORDER BY worst_rank;
