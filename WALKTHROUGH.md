# Walkthrough notes: M1 data cleaning

Written for the 20-minute camera walkthrough. Read it once out loud before the
call. Every number here comes from `python pipeline/run_m1.py`; if you change a
step, run it again and update this file.

## The story in 30 seconds

"The raw file has 340,249 rows. I found five problems: city names spelled
13 different ways, one source system writing times in UTC, the same order
appearing twice, QA test orders, and refunds stored as extra negative rows.
I fixed them in that order, logged the row count before and after each fix,
and wrote 18 automatic checks. All pass. I end with 325,642 real orders, of
which 316,981 were delivered, plus 10,005 refunds in their own table."

## Why this structure

- Each cleaning step is one small SQL file (`sql/m1_cleaning/01_...` to `06_...`).
  You can read them top to bottom like a recipe.
- Each step creates a new table (`s1_city`, `s2_time`, ...), so I can count rows
  before and after every step. Nothing is overwritten.
- The last line of each step file returns "rows affected". `pipeline/run_m1.py`
  reads that number and writes the log. Python does no data logic; all logic is SQL.
- I read every column as text first (`all_varchar = true`). If DuckDB guessed
  types, a bad value could silently become NULL. I convert types myself in step 06.

## Step by step

### Step 01: city spellings (102,359 rows changed, 0 removed)
- Raw `city` has 13 versions of 4 cities: `Bangalore`, `BLR`, `bengaluru ` (with
  a trailing space), `Bombay`, `mumbai`, `Gurgaon`, `gurugram`, `Hyd`, `hyderabad`.
- Fix: `lower(trim(city))`, then join to a 9-row mapping table.
- Why a mapping table and not many `CASE WHEN`s: easy to read, and with a
  `LEFT JOIN` any spelling I did not expect shows up as NULL. A check confirms
  there are 0 NULLs.
- Second check: the cleaned city always equals the city of the order's store
  (from `stores.csv`). 0 mismatches.

### Step 02: UTC and IST (102,224 rows shifted, 0 removed)
- `source_system = 'legacy_pos'` writes `2026-08-24T13:17:47Z`. The `Z` means UTC.
- `source_system = 'app'` writes `2026-11-10 18:02:19`, already IST.
- Fix: legacy_pos time + 330 minutes (IST = UTC + 5h30m).
- Why it matters: night = 00:00 to 04:00 IST. Without the shift, an order at
  01:00 IST shows as 19:30 the day before and is counted as a day order. Night
  share, night margin and the experiment would all be wrong.
- How I know the shift is right: after the fix there are **zero orders between
  04:00 and 05:59 IST**, when stores are closed. Before the fix, 9,056 legacy_pos
  orders landed in those hours. Also checked: the `Z` appears on every
  legacy_pos row and on no app row.

### Step 03: duplicates (3,702 rows removed)
- 3,702 order_ids appear twice. Only 1,133 of the extra rows are exact copies.
  The other 2,569 look different but are the same order:

  | Kind of duplicate | Extra rows |
  |---|---:|
  | Exact copy | 1,133 |
  | Same order, different city spelling | 1,022 |
  | Same order from both systems (one UTC, one IST) | 775 |
  | Both systems and a different spelling | 772 |
  | **Total** | **3,702** |

- So I dedupe **after** steps 01 and 02. A plain `SELECT DISTINCT` on the raw
  file would remove only 1,133 and leave 2,569 double-counted orders.
- Fix: `row_number()` per `order_id`, keep row 1 (the app copy first).
- Safety check: after cleaning, the two copies of every duplicate are identical
  in every business column (customer, store, rider, time, status, GMV, discount,
  fee, promo, minutes). So it does not matter which one I keep.

### Step 04: test orders (900 rows removed)
- 917 raw rows are QA tests: `is_test = True`, customer `C_TEST_QA`, order id
  starts with `T`, GMV Rs 1. A check confirms all three markers always agree.
- 17 of them were also duplicates, already removed in step 03, so this step
  removes 900. (917 = 900 + 17.)

### Step 05: refunds (10,005 rows moved to their own table)
- A refund is a separate row: status `REFUNDED`, negative GMV, order id = the
  original id + `-R` (for example `O0306630-R`).
- Left in the orders table, each refund would count as an extra order and pull
  AOV down. So I move them to `refunds_clean` with a positive `refund_amount`,
  linked back by `order_id`.
- Checks: every refund links to a DELIVERED order, no refund is bigger than its
  order, at most one refund per order. Refunds are partial (20% to 100% of GMV).
- 123 refund rows were duplicates (removed in step 03): 10,128 raw, 10,005 clean.

### Step 06: final table (0 rows removed)
- Gives each column its real type and adds the columns every later question
  needs, so each definition exists in one place only:
  `is_night` (hour < 4 IST), `since_launch` (on or after 28 Sep 2026),
  `week_no` (week 1 starts Mon 3 Aug), `refund_amount` (0 if none).

### Reconciliation
340,249 raw - 3,702 duplicates - 900 tests - 10,005 refunds = **325,642** orders.
This sum is itself one of the 18 checks.

## Numbers to remember

| What | Number |
|---|---:|
| Raw rows | 340,249 |
| Rows stamped in UTC (Q11) | 102,224 |
| Rows with a wrong city spelling | 102,359 |
| Duplicate rows removed (Q10) | 3,702 |
| Test rows removed (after dedupe) | 900 (917 raw) |
| Refunds | 10,005 |
| Clean orders | 325,642 |
| Delivered orders, all 16 weeks (Q1) | 316,981 |
| Cancelled orders | 8,661 |

## Judgement calls (be ready to defend these)

1. **Q10 counts test duplicates too.** 3,702 is every extra copy of an order_id
   in the raw file (raw rows 340,249 minus distinct order_ids 336,547). If the
   answer key removed tests first, it would be 3,685. I state 3,702 and mention 3,685.
2. **Dedupe before removing tests.** Order does not change the final table, only
   how the removed rows are split between steps 03 and 04.
3. **Cancelled orders stay in `orders_clean`** with status CANCELLED, but every
   answer uses delivered orders only, as questions.md says.
4. **A refund belongs to its original order's time**, not the refund's time.
   A refund for a night order lowers night GMV, even if it was issued in the day.
5. **I keep the app copy** of a duplicate. Proven identical, so this is cosmetic.

## Things in the data worth mentioning

- No night orders exist before launch, and night orders only come from the
  16 night-enabled stores (checked).
- At night, every free_delivery customer paid Rs 0 and every control customer
  paid Rs 25. No leakage between groups. Day fee is Rs 15 for everyone.
- `NIGHT15` promo appears only at night, `SAVE15` only in the day.
- Orders run from Mon 3 Aug to Sun 22 Nov 2026: exactly 16 weeks.

## 5 questions the examiner may ask

**1. Why did you not just use SELECT DISTINCT?**
Because most duplicates are not exact text copies. 2,569 of 3,702 differ only in
how city or time was written. DISTINCT would leave them in and double-count
those orders. I fixed city and time first, then kept one row per order_id, and a
check proves the copies are identical after cleaning.

**2. How do you know the UTC fix is correct and not off by a day or reversed?**
Three ways. The `Z` appears on exactly the legacy_pos rows. After adding 5h30m,
there are zero orders between 04:00 and 05:59 IST, when stores are closed. And
the duplicate pairs from both systems match to the second after the fix.

**3. Why are refunds a separate table and not just negative GMV in the same table?**
A refund is not a new order. Counting it as a row adds 10,005 fake orders and
pulls AOV down. In its own table I can still do net GMV = GMV - refunds, and
refund rate = refunded GMV / GMV, by joining on order_id.

**4. Which time do you use to decide if a refunded order is night or day?**
The original order's time. The question is whether night orders make money, so
the refund must reduce the revenue of the order it belongs to.

**5. What would break if a new city spelling arrived next week?**
The mapping join would return NULL for it and the check "every city spelling is
in the mapping" would fail, so the pipeline stops instead of silently dropping
or mislabelling those orders. I would add one row to the mapping table.

## M2 and M3: unit economics and the questions (added 22 Dec)

Run `python pipeline/run_m2_m3.py` after `run_m1.py`. It reads the clean tables,
runs `sql/m2_unit_economics/` (4 steps and 8 checks), then one file per question
in `sql/questions/` (Q1 to Q11; Q12 is the M4 experiment). Results are in
`outputs/unit_economics.md` and `outputs/answers.md`.

**The story in 30 seconds.** "Day orders earn Rs 97 each. Night orders lose
Rs 22 each before refunds and Rs 34 after. A night order brings Rs 114 of net
revenue, but the rider costs Rs 58 (against Rs 35 by day) and the night stores
cost Rs 70 per order, because Rs 2.06 million of store cost is spread over only
29,343 night orders. Bengaluru and Mumbai are close to break-even; Hyderabad and
Gurugram lose about Rs 50 a night order."

**Margin build-up, in this order:** GMV, minus discount, times 22% gross margin,
plus delivery fee = net revenue; minus rider cost for the IST hour, minus Rs 7
packaging, minus night store cost.

**Judgement calls (write these down, they are in the SQL comments):**

1. *Zero-order store-nights.* 16 night stores x 56 nights x Rs 2,300 =
   Rs 2,060,800. A store-night with orders spreads its Rs 2,300 over those
   orders. One with no delivered order would be spread over all night orders of
   its city, so no rupee is dropped. In this data there are no empty store-nights
   (every one has delivered orders), so that rule changes nothing today. The check
   "cost charged to orders = total cost" proves nothing was lost.
2. *Refunds.* The margin is shown twice. Q6 is defined without refunds, so Q6 uses
   the before-refund margin. The after-refund margin subtracts the full refunded
   amount from the order it belongs to (night or day by the original order time):
   the customer got the money back and the goods are not returned. Night refunds
   are heavier (2.72% of GMV against 1.81%), so refunds make night worse.
3. *Delivered orders only.* Cancelled orders earn nothing and have no delivery
   time, so they are out of every economics and on-time number.
4. *Hour bands.* Night 00-04, early 06-10, midday 10-16, evening 16-22, late 22-24.
   Stores are closed 04:00 to 05:59, so the early band starts at 06:00 in practice.

**Answers (since launch, 28 Sep to 22 Nov):** Q1 316,981 delivered orders. Q3 night
share 16.89%. Q4 AOV Rs 475.08 night, Rs 575.30 day. Q5 on time 80.31% night,
66.58% day. Q6 margin Rs -21.52 night, Rs 97.17 day. Q7 Hyderabad is worst
(Rs -52.14 per night order). Q8 night repeat rate 85.72%. Q9 refund rate 2.72%
night, 1.81% day. Q10 3,702 duplicates. Q11 102,224 UTC rows.

**How I checked it.** The margin, per-city night margin, refund totals and repeat
rate were recomputed in pandas, outside the SQL, and match to the paisa. Q10 is
computed from the raw file (rows minus distinct order_id) and equals the M1 log.

**Questions the examiner may ask.**
- *Why are night orders negative when on-time is better?* Night is faster (80% on
  time) but costs more: rider Rs 58 vs Rs 35 and Rs 70 of store cost per order.
  Volume is too low to cover Rs 2,300 per store per night.
- *Would more volume fix it?* Partly. Fixed store cost per order falls as volume
  rises, but even with zero store cost a night order earns Rs 48.7 before refunds,
  and the free delivery offer gives up Rs 25 per order. M4 tests this.
- *Is the Rs 2,300 charge fair?* It is the cost sheet's own rule, applied to every
  night-enabled store and night, including quiet ones.

## Run it yourself (Windows)

```powershell
cd zippto-night-owl
python -m pip install -r requirements.txt
# copy the 8 files from the dataset zip into data\raw\
python pipeline\run_m1.py
```

You should see the 7 step lines and 18 `[PASS]` lines. Then open
`outputs\dq_log.md` and `outputs\dq_checks.csv`.

## Notes for M7 (AI judgment), from this session

- AI (Claude Code) profiled the raw data and drafted these SQL files.
- What was checked: every count above was re-run in a separate query; the
  reconciliation and the 04:00 to 05:59 test are automatic checks.
- What went wrong once: the first profiling script failed because the installed
  DuckDB (2.0) no longer allows `.fetchone()` on a query object; it was rewritten
  to use `con.execute(...)`. Small, but real.
- A trap AI or a person could fall into: deduping with `SELECT DISTINCT` gives
  1,133 instead of 3,702. Grouping by `order_id` showed the gap.
