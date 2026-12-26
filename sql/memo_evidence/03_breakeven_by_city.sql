-- Memo evidence 3: how many orders does a store-night need to pay for itself?
-- Each delivered night order earns a "contribution" before the fixed store cost:
--   net revenue - rider cost - packaging  (and minus refund, in the second column)
-- A night-enabled store costs Rs 2,300 a night, so
--   breakeven orders per store-night = 2,300 / contribution per order.
-- Compared with the orders per store-night the city actually gets.
CREATE OR REPLACE TABLE breakeven_by_city AS
SELECT
    city,
    count(*)                                                        AS night_orders,
    round(count(*) / (4 * 56.0), 1)                                 AS actual_orders_per_store_night,
    round(avg(net_revenue - rider_cost - packaging_cost), 2)        AS contribution_before_refund,
    round(avg(net_revenue - rider_cost - packaging_cost - refund_amount), 2) AS contribution_after_refund,
    round((SELECT night_store_cost_per_night FROM cost_params)
          / avg(net_revenue - rider_cost - packaging_cost), 1)      AS breakeven_before_refund,
    round((SELECT night_store_cost_per_night FROM cost_params)
          / avg(net_revenue - rider_cost - packaging_cost - refund_amount), 1) AS breakeven_after_refund,
    round(avg(margin_before_refund), 2)                             AS margin_per_order_before_refund,
    round(sum(margin_after_refund), 2)                              AS total_margin_after_refund,
    round(sum(margin_after_refund) / 56, 0)                         AS margin_after_refund_per_night
FROM order_econ
WHERE is_night
GROUP BY city
UNION ALL
SELECT
    'All cities',
    count(*),
    round(count(*) / (16 * 56.0), 1),
    round(avg(net_revenue - rider_cost - packaging_cost), 2),
    round(avg(net_revenue - rider_cost - packaging_cost - refund_amount), 2),
    round((SELECT night_store_cost_per_night FROM cost_params) / avg(net_revenue - rider_cost - packaging_cost), 1),
    round((SELECT night_store_cost_per_night FROM cost_params) / avg(net_revenue - rider_cost - packaging_cost - refund_amount), 1),
    round(avg(margin_before_refund), 2),
    round(sum(margin_after_refund), 2),
    round(sum(margin_after_refund) / 56, 0)
FROM order_econ
WHERE is_night
ORDER BY city = 'All cities', actual_orders_per_store_night DESC;   -- fixed row order on every run

SELECT count(*) AS rows_created FROM breakeven_by_city;
