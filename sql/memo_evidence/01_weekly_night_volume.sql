-- Memo evidence 1: is night volume growing? One row per week since launch.
-- Orders per store-night = delivered night orders / (16 night stores x 7 nights).
-- Margins are per delivered night order, from order_econ (sql/m2_unit_economics/).
CREATE OR REPLACE TABLE weekly_night_volume AS
SELECT
    week_no,
    count(*)                                   AS night_orders,
    round(count(*) / (16 * 7.0), 2)            AS orders_per_store_night,
    round(avg(margin_before_refund), 2)        AS margin_before_refund,
    round(avg(margin_after_refund), 2)         AS margin_after_refund,
    round(sum(margin_after_refund), 2)         AS total_margin_after_refund
FROM order_econ
WHERE is_night
GROUP BY week_no
ORDER BY week_no;

SELECT count(*) AS rows_created FROM weekly_night_volume;
