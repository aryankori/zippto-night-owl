-- Step 4: drop internal test orders.
-- Problem: QA test orders sit in the data (is_test = True). They all use the
-- customer C_TEST_QA, order ids starting with 'T', and a GMV of Rs 1.
-- They are not real demand, so they would distort counts and averages.

CREATE OR REPLACE TABLE s4_no_test AS
SELECT *
FROM s3_dedup
WHERE is_test = 'False';

SELECT count(*) AS rows_affected
FROM s3_dedup
WHERE is_test <> 'False';
