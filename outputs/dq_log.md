| Step | Issue | Fix | Rows affected | Rows before | Rows after |
|---|---|---|---:|---:|---:|
| 00 | Load raw orders.csv as text | No change; every column read as text | 0 | 340,249 | 340,249 |
| 01 | City spelled many ways (Bangalore, BLR, Bombay, Gurgaon, Hyd, lowercase, trailing spaces) | Trim, lowercase, map to 4 clean names | 102,359 | 340,249 | 340,249 |
| 02 | legacy_pos rows stamped in UTC, app rows in IST | Add 5h30m to legacy_pos times so all are IST | 102,224 | 340,249 | 340,249 |
| 03 | Same order_id appears twice (exact copies, or the same order from both systems) | Keep one row per order_id, after city and time are cleaned | 3,702 | 340,249 | 336,547 |
| 04 | QA test orders (is_test = True, customer C_TEST_QA, GMV Rs 1) | Drop them | 900 | 336,547 | 335,647 |
| 05 | Refunds stored as negative rows with order_id ending in -R | Move to refunds_clean (positive amount, linked by order_id) | 10,005 | 335,647 | 325,642 |
| 06 | Columns still text; night/launch/week rules needed everywhere | Cast types; add is_night, since_launch, week_no, refund_amount | 0 | 325,642 | 325,642 |
