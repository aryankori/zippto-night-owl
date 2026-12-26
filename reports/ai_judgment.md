# AI judgment: where AI helped, how it was checked, where it was wrong

## Where AI helped

Claude Code profiled the raw file and drafted most of this repo: the SQL files, the
Python runners, the experiment statistics, the forecast, the dashboard with its
question box, the tests and the first versions of the CFO memo and this note. Every
cleaning step, margin line and question is a plain SQL file, so the work can be read
and re-run, not just trusted.

## How it was checked

- **Automatic checks in the repo.** 18 data checks (for example "no orders between
  04:00 and 05:59 IST", which supports the UTC fix), 8 unit economics checks (for
  example "night store cost charged to orders equals 16 stores x 56 nights x
  Rs 2,300 = Rs 2,060,800") and 9 experiment checks (for example "every assigned
  user appears once"). The pipelines exit with an error if one fails.
- **A second method.** Night and day margin, night margin by city, refund totals and
  the night repeat rate were recomputed in pandas, outside the SQL, and matched. The
  14.85% lift was recomputed in pandas and in a separate library (`tea-tasting`, not
  part of this project), with the same p-value.
- **The dashboard against the answers.** One test compares 21 dashboard numbers with
  `outputs/answers.md`. Two more open the app and ask the question box things it
  should answer and things it should refuse.
- **The memo against the tables.** `tests/test_memo_numbers.py` rebuilds 30 phrases with figures
  from `outputs/` and looks for each one, word for word, in the memo and the README.
- **The forecast against weeks it had not seen.** The method was fitted on weeks 9 to
  12 and scored on weeks 13 to 16. Repeating the last week did slightly better in that
  test, and `outputs/forecast.md` says so and why the method was kept.
- **Breaking it on purpose.** `tests/demo_failing_check.py` spoils 25 city names in a
  copy of the data and shows the pipeline refusing it and naming the failed checks.

These checks were also written and run with Claude Code. On 25 Dec all of them, except
the one-off pandas and `tea-tasting` recomputations, were run again in a clean copy of
the repo, and all passed.

## Where AI was wrong

1. **A pass mark with the wrong label.** The memo draft asked two cities to reach 47
   orders per store-night and called that "break-even before refunds". But the same
   memo puts the Rs 25 fee back, and with the fee the before-refunds break-even is
   about 37. 47 is right only after refunds are counted in full. The figure now has
   its own query, `sql/memo_evidence/05_fee_restored.sql`.
2. **A true number used as wrong evidence.** The memo draft gave the 85.7% night repeat
   rate as a reason to keep testing. But night customers average 3.3 night orders each,
   and if they ordered purely at random 85.7% of them would order twice or more anyway.
   The number is right; it just says nothing about loyalty. It moved to the risks, and
   `outputs/habits.md` shows the calculation.
3. **Charts that added up things that should be compared.** The first dashboard
   stacked "before refunds" on "after refunds", so day margin looked like Rs 185 per
   order when it is Rs 97. The number test passed, because the numbers were right and
   only the picture was wrong. Looking at the page found it.
4. **Text written before the result.** The first experiment report said an adjustment
   (CUPED) makes the interval narrower. In this data it removes under 0.01% of the
   variance, so there is no gain. The sentence is now written from the result.
5. **One assumption too strict.** Margin after refunds first showed only the harshest
   reading, the whole refund lost (Rs -34.44 per night order). A milder one, only the
   22% share lost, gives Rs -24.36. Both are now shown, and night loses money in each.

## A trap that was avoided

`SELECT DISTINCT` is the obvious fix for duplicates and removes only 1,133 rows. The
right answer is 3,702, because most duplicates are not identical text: they differ in
city spelling, or in UTC against IST time. Grouping by `order_id` showed the gap, so
city and time are fixed first and duplicates removed after.

## What AI should not decide

The business call. Stopping two cities and testing two follows from the numbers, but
whether 4 more weeks in Bengaluru and Mumbai are worth the possible loss is for the CFO.
