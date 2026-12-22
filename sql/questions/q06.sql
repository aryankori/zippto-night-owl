-- Q6: Contribution margin per order, night and day, since launch.
-- Definition from questions.md: net revenue after discounts, minus rider cost,
-- packaging and night store cost (including store-nights with no orders).
-- Refunds are NOT part of this definition, so margin_per_order is before refunds.
-- The after-refund figure is shown next to it because it is what the CFO sees.
-- Build-up and decisions: sql/m2_unit_economics/.
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END AS period,
    count(*)                                  AS orders,
    round(avg(margin_before_refund), 2)       AS margin_per_order,
    round(avg(margin_after_refund), 2)        AS margin_per_order_after_refunds
FROM order_econ
GROUP BY is_night
ORDER BY is_night DESC;
