-- Step 3: keep one row per order_id.
-- Problem: some orders appear twice. Only some copies are identical text.
-- Others are the SAME order written by both systems (one UTC, one IST) or with
-- a different city spelling. That is why this step runs AFTER steps 1 and 2:
-- once city and time are cleaned, the two copies become identical.
-- (A plain SELECT DISTINCT on the raw file would miss most of them.)
-- 90_checks.sql proves every duplicate pair is identical after cleaning,
-- so it does not matter which copy we keep. We keep the 'app' copy first.

CREATE OR REPLACE TABLE s3_dedup AS
SELECT * EXCLUDE (copy_no)
FROM (
    SELECT
        *,
        row_number() OVER (
            PARTITION BY order_id
            ORDER BY source_system = 'app' DESC, created_at
        ) AS copy_no
    FROM s2_time
)
WHERE copy_no = 1;

-- rows affected = rows removed
SELECT (SELECT count(*) FROM s2_time) - (SELECT count(*) FROM s3_dedup) AS rows_affected;
