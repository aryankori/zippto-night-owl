-- Memo evidence 4: does the night verdict depend on how a refund is counted?
-- questions.md (Q6) defines margin without refunds, and the brief does not say
-- how a refund hits margin, so three readings are shown side by side:
--   none            : ignore refunds (the Q6 definition)
--   commission only : a refund reverses only Zippto's 22% share of the goods
--   full            : the whole refunded amount is lost (the stricter reading
--                     used for the "after refunds" columns elsewhere)
-- Delivered orders since launch.
CREATE OR REPLACE TABLE refund_treatment AS
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END                              AS band,
    count(*)                                                                    AS orders,
    round(avg(margin_before_refund), 2)                                         AS margin_per_order_no_refund,
    round(avg(margin_before_refund
              - (SELECT gross_margin FROM cost_params) * refund_amount), 2) AS margin_per_order_commission_only,
    round(avg(margin_after_refund), 2)                                          AS margin_per_order_full_refund,
    round(sum(margin_before_refund), 0)                                         AS total_no_refund,
    round(sum(margin_before_refund
              - (SELECT gross_margin FROM cost_params) * refund_amount), 0) AS total_commission_only,
    round(sum(margin_after_refund), 0)                                          AS total_full_refund
FROM order_econ
GROUP BY is_night
ORDER BY is_night DESC;

SELECT count(*) AS rows_created FROM refund_treatment;
