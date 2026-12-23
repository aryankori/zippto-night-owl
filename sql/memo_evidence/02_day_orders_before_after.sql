-- Memo evidence 2: did night service pull orders away from the day?
-- Day orders per store per day, in the 8 weeks before launch and the 8 weeks
-- after, for stores that got night service and for stores that did not.
-- If night cannibalised the day, night-enabled stores would fall behind the
-- others after launch. Indicative only: stores differ and this is not an experiment.
CREATE OR REPLACE TABLE day_orders_before_after AS
SELECT
    CASE WHEN s.night_enabled THEN 'night-enabled stores' ELSE 'other stores' END AS store_group,
    CASE WHEN o.since_launch THEN 'after launch (wk 9-16)' ELSE 'before launch (wk 1-8)' END AS period,
    count(*)                                                           AS day_orders,
    count(DISTINCT o.store_id)                                         AS stores,
    count(DISTINCT o.order_date)                                       AS days,
    round(count(*) / (count(DISTINCT o.store_id) * count(DISTINCT o.order_date)), 2) AS orders_per_store_day
FROM orders_clean AS o
JOIN stores AS s USING (store_id)
WHERE o.status = 'DELIVERED' AND NOT o.is_night
GROUP BY s.night_enabled, o.since_launch
ORDER BY s.night_enabled DESC, o.since_launch;

SELECT count(*) AS rows_created FROM day_orders_before_after;
