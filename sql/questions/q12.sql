-- Q12: Experiment. Night orders per ASSIGNED user since launch, free-delivery
-- group vs control group, and the % lift.
-- The denominator is every assigned user (experiment_assignment), including the
-- many who never ordered at night, because the offer was given to all of them.
-- Dividing by only the users who ordered would hide the effect on how many
-- people order at all. Night orders = delivered, placed 00:00 to 03:59 IST.
-- Significance and confidence intervals are in outputs/experiment.md (M4).
WITH per_user AS (
    SELECT
        e.customer_id,
        e.experiment_group,
        count(o.order_id) AS night_orders
    FROM experiment_assignment AS e
    LEFT JOIN orders_clean AS o
           ON o.customer_id = e.customer_id
          AND o.is_night
          AND o.since_launch
          AND o.status = 'DELIVERED'
    GROUP BY e.customer_id, e.experiment_group
),
by_group AS (
    SELECT
        experiment_group,
        count(*)                          AS assigned_users,
        sum(night_orders)                 AS night_orders,
        sum(night_orders) * 1.0 / count(*) AS night_orders_per_user
    FROM per_user
    GROUP BY experiment_group
)
SELECT
    max(CASE WHEN experiment_group = 'free_delivery' THEN assigned_users END)        AS free_users,
    max(CASE WHEN experiment_group = 'control'       THEN assigned_users END)        AS control_users,
    max(CASE WHEN experiment_group = 'free_delivery' THEN night_orders END)          AS free_night_orders,
    max(CASE WHEN experiment_group = 'control'       THEN night_orders END)          AS control_night_orders,
    printf('%.4f', max(CASE WHEN experiment_group = 'free_delivery' THEN night_orders_per_user END)) AS free_per_user,
    printf('%.4f', max(CASE WHEN experiment_group = 'control'       THEN night_orders_per_user END)) AS control_per_user,
    round(100.0 * (max(CASE WHEN experiment_group = 'free_delivery' THEN night_orders_per_user END)
                 / max(CASE WHEN experiment_group = 'control'       THEN night_orders_per_user END) - 1), 2) AS lift_pct
FROM by_group;
