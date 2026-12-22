-- Q11: How many raw rows have timestamps stamped in UTC?
-- UTC timestamps end in "Z" (ISO format); app timestamps have no zone marker.
-- Counted on the raw file before any cleaning, duplicates included.
-- {raw_dir} is filled in by pipeline/run_m2_m3.py.
SELECT
    count(*) FILTER (WHERE created_at LIKE '%Z')           AS utc_rows,
    count(*) FILTER (WHERE source_system = 'legacy_pos')   AS legacy_pos_rows
FROM read_csv('{raw_dir}/orders.csv', all_varchar = true, header = true);
