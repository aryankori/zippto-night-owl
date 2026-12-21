-- Step 0: load the raw files exactly as they are.
-- Every column is read as TEXT (all_varchar) on purpose: if a value were
-- malformed, an automatic type guess could silently turn it into NULL.
-- We convert types ourselves in later steps, where we can count problems.
-- {raw_dir} is filled in by pipeline/run_m1.py.

CREATE OR REPLACE TABLE raw_orders AS
SELECT * FROM read_csv('{raw_dir}/orders.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE stores AS
SELECT store_id, city, night_enabled::BOOLEAN AS night_enabled
FROM read_csv('{raw_dir}/stores.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE customers AS
SELECT customer_id, city, signup_date::DATE AS signup_date
FROM read_csv('{raw_dir}/customers.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE riders AS
SELECT * FROM read_csv('{raw_dir}/riders.csv', all_varchar = true, header = true);

CREATE OR REPLACE TABLE experiment_assignment AS
SELECT customer_id, experiment_group, assigned_at::DATE AS assigned_at
FROM read_csv('{raw_dir}/experiment_assignment.csv', all_varchar = true, header = true);

-- The last SELECT in each step file is the "rows affected" number for the log.
-- Loading changes nothing, so it is 0.
SELECT 0 AS rows_affected;
