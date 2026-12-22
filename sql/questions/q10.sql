-- Q10: How many duplicate order rows did you remove?
-- Computed straight from the raw file: every row beyond the first for an order_id
-- is a duplicate. This is independent of the M1 pipeline, and the runner checks
-- it equals the 3,702 rows removed in M1 step 03 (outputs/dq_log.csv).
-- {raw_dir} is filled in by pipeline/run_m2_m3.py.
SELECT
    count(*)                       AS raw_rows,
    count(DISTINCT order_id)       AS distinct_order_ids,
    count(*) - count(DISTINCT order_id) AS duplicate_rows_removed
FROM read_csv('{raw_dir}/orders.csv', all_varchar = true, header = true);
