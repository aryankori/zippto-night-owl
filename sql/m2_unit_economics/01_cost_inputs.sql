-- M2 step 1: load the cost inputs, so no cost number is typed into a query.
-- {raw_dir} is filled in by pipeline/run_m2_m3.py.
--   cost_sheet.json        22% gross margin on goods, Rs 7 packaging, Rs 2,300 night store cost
--   cost_rider_by_hour.csv rider cost per order by IST hour of the order

CREATE OR REPLACE TABLE cost_params AS
SELECT
    gross_margin_on_goods                  AS gross_margin,
    packaging_cost_per_order               AS packaging_per_order,
    night_store_cost_per_store_per_night_inr AS night_store_cost_per_night
FROM read_json('{raw_dir}/cost_sheet.json');

CREATE OR REPLACE TABLE rider_cost_by_hour AS
SELECT CAST(hour AS INTEGER) AS order_hour,
       CAST(rider_cost_per_order AS DOUBLE) AS rider_cost
FROM read_csv('{raw_dir}/cost_rider_by_hour.csv', header = true);

SELECT count(*) AS rows_created FROM rider_cost_by_hour;
