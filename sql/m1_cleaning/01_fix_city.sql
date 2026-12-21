-- Step 1: one spelling per city.
-- Problem: the same city is written many ways: "Bangalore", "BLR",
-- "bengaluru " (with a trailing space), "Bombay", "Gurgaon", "Hyd", ...
-- Fix: trim spaces, lowercase, then look the value up in a small mapping table.
-- No rows are removed here; we only rewrite the city column.

CREATE OR REPLACE TABLE city_map AS
SELECT * FROM (VALUES
    ('bengaluru', 'Bengaluru'), ('bangalore', 'Bengaluru'), ('blr', 'Bengaluru'),
    ('mumbai',    'Mumbai'),    ('bombay',    'Mumbai'),
    ('gurugram',  'Gurugram'),  ('gurgaon',   'Gurugram'),
    ('hyderabad', 'Hyderabad'), ('hyd',       'Hyderabad')
) AS t(raw_city_key, city_clean);

CREATE OR REPLACE TABLE s1_city AS
SELECT
    o.*,
    m.city_clean
FROM raw_orders AS o
LEFT JOIN city_map AS m
    ON lower(trim(o.city)) = m.raw_city_key;   -- LEFT JOIN so an unknown spelling shows up as NULL (checked in 90_checks.sql)

-- rows affected = rows whose city text was not already the clean name
SELECT count(*) AS rows_affected
FROM s1_city
WHERE city IS DISTINCT FROM city_clean;
