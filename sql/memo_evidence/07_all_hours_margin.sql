-- Memo evidence 7: does free night delivery cost money once DAY orders are counted?
-- A night-only view would miss a gain by day, so this adds up each assigned
-- user's margin over all hours since launch (users with no orders count as 0)
-- and compares the two groups. Variable margin, as in M4: net revenue - rider -
-- packaging, with the night store cost left out because both groups share it.
-- Interval: difference +/- 1.96 standard errors, unequal variances (over 20,000
-- users per group, so the normal value is close enough to the t value).
CREATE OR REPLACE TABLE all_hours_margin AS
WITH per_user AS (
    SELECT e.customer_id, e.experiment_group,
           coalesce(sum(o.net_revenue - o.rider_cost - o.packaging_cost), 0)                   AS before_refund,
           coalesce(sum(o.net_revenue - o.rider_cost - o.packaging_cost - o.refund_amount), 0) AS after_refund
    FROM experiment_assignment AS e
    LEFT JOIN order_econ AS o USING (customer_id)
    GROUP BY e.customer_id, e.experiment_group
),
long AS (
    SELECT 'before refunds' AS margin, experiment_group, before_refund AS v FROM per_user
    UNION ALL
    SELECT 'after refunds', experiment_group, after_refund FROM per_user
),
stats AS (
    SELECT margin,
           avg(v) FILTER (experiment_group = 'control')        AS control,
           avg(v) FILTER (experiment_group = 'free_delivery')  AS free_delivery,
           sqrt(var_samp(v) FILTER (experiment_group = 'control') / count(*) FILTER (experiment_group = 'control')
              + var_samp(v) FILTER (experiment_group = 'free_delivery') / count(*) FILTER (experiment_group = 'free_delivery')) AS se
    FROM long
    GROUP BY margin
)
SELECT margin,
       round(control, 2)                                  AS control_per_user,
       round(free_delivery, 2)                            AS free_per_user,
       round(free_delivery - control, 2)                  AS difference,
       round(free_delivery - control - 1.96 * se, 2)      AS ci95_low,
       round(free_delivery - control + 1.96 * se, 2)      AS ci95_high
FROM stats
ORDER BY margin DESC;

SELECT count(*) AS rows_created FROM all_hours_margin;
