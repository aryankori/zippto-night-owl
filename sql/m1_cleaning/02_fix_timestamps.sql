-- Step 2: put every timestamp in IST.
-- Problem: two source systems write created_at differently.
--   app        -> '2026-11-10 18:02:19'      already IST (no time zone marker)
--   legacy_pos -> '2026-08-24T13:17:47Z'     UTC ("Z" means UTC)
-- IST = UTC + 5 hours 30 minutes, so legacy_pos times get +330 minutes.
-- Night/day depends on the IST hour, so without this fix a 01:00 IST order
-- stamped as 19:30 UTC would be counted as a day order.
-- try_strptime returns NULL instead of crashing if a value does not match the
-- expected format; 90_checks.sql then asserts there are zero NULLs.

CREATE OR REPLACE TABLE s2_time AS
SELECT
    *,
    CASE
        WHEN source_system = 'legacy_pos'
            THEN try_strptime(created_at, '%Y-%m-%dT%H:%M:%SZ') + INTERVAL 330 MINUTE
        WHEN source_system = 'app'
            THEN try_strptime(created_at, '%Y-%m-%d %H:%M:%S')
    END AS created_at_ist
FROM s1_city;

-- rows affected = rows that were stamped in UTC and got shifted
SELECT count(*) AS rows_affected
FROM s2_time
WHERE source_system = 'legacy_pos';
