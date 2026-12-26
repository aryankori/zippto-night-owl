-- Memo evidence 6: what does a night order earn from customers who already pay
-- the Rs 25 fee? The control group pays it today, so this is measured, not assumed.
-- It answers "would ending the free offer fix night?" city by city.
-- The store cost per order is the one at today's volume (free and paid orders
-- together share the Rs 2,300), exactly as in question 6.
CREATE OR REPLACE TABLE paid_margin_by_city AS
SELECT
    coalesce(o.city, 'All cities')                                              AS city,
    count(*) FILTER (e.experiment_group = 'control')                            AS paid_orders,
    round(avg(o.margin_before_refund) FILTER (e.experiment_group = 'control'), 2)       AS paid_margin_before_refund,
    round(avg(o.margin_after_refund)  FILTER (e.experiment_group = 'control'), 2)       AS paid_margin_after_refund,
    count(*) FILTER (e.experiment_group = 'free_delivery')                      AS free_orders,
    round(avg(o.margin_before_refund) FILTER (e.experiment_group = 'free_delivery'), 2) AS free_margin_before_refund,
    round(avg(o.margin_after_refund)  FILTER (e.experiment_group = 'free_delivery'), 2) AS free_margin_after_refund
FROM order_econ AS o
JOIN experiment_assignment AS e USING (customer_id)
WHERE o.is_night
GROUP BY GROUPING SETS ((o.city), ())
ORDER BY o.city IS NULL, paid_margin_before_refund DESC;

SELECT count(*) AS rows_created FROM paid_margin_by_city;
