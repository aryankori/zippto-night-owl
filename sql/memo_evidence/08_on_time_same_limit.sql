-- Memo evidence 8: why does night look more punctual than day in question 5?
-- Question 5 counts an order as on time when it arrives within ITS OWN promise,
-- and the promise is not the same: 15 minutes at night, 10 minutes by day.
-- So the two percentages in question 5 use two different limits. Here both
-- periods are also measured against one limit, first 10 minutes, then 15.
-- Same orders as question 5: delivered, since launch. Question 5 is unchanged.
CREATE OR REPLACE TABLE on_time_same_limit AS
SELECT
    CASE WHEN is_night THEN 'night' ELSE 'day' END                              AS period,
    count(*)                                                                    AS orders,
    min(promised_minutes)                                                       AS shortest_promise,
    max(promised_minutes)                                                       AS longest_promise,   -- equal: one promise per period
    round(100.0 * count(*) FILTER (WHERE delivered_minutes <= promised_minutes) / count(*), 2) AS within_own_promise_pct,
    round(100.0 * count(*) FILTER (WHERE delivered_minutes <= 10) / count(*), 2) AS within_10_min_pct,
    round(100.0 * count(*) FILTER (WHERE delivered_minutes <= 15) / count(*), 2) AS within_15_min_pct,
    median(delivered_minutes)                                                   AS median_minutes
FROM order_econ
GROUP BY is_night
ORDER BY is_night DESC;

SELECT count(*) AS rows_created FROM on_time_same_limit;
