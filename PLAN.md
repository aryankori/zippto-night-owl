# Plan: 22 to 26 Dec 2026

Deadline: **Sat 26 Dec, 11:59 PM IST** (rules page). The dashboard says 27 Dec;
plan for the earlier date. Commit at least once every day so the history shows
5 days of work. Run `python pipeline/run_m1.py` after any change to cleaning.

Points: Data quality 12, Unit economics 18, 12 questions 20, Experiment 20,
Dashboard 12, CFO memo 10, AI judgment 8, Bonus up to +30.
Mandatory items only score if they work on the live link.

## Day 1, Tue 22 Dec: M1 (12 pts), done
- [x] Cleaning pipeline, 7 steps, 18 checks, data quality log
- [x] Q1 = 316,981, Q10 = 3,702, Q11 = 102,224 (numbers ready; SQL files on day 2)
- [x] Run the pipeline on your laptop
- [x] Create the public GitHub repo and push

## Day 2, Wed 23 Dec: M2 unit economics (18) + M3 questions (20), built early on 22 Dec
- `sql/m2_unit_economics/`: margin per order build-up, in this order:
  GMV, minus discount, x 22% gross margin, plus delivery fee = net revenue;
  minus rider cost (by IST hour, from cost_rider_by_hour.csv), minus Rs 7
  packaging, minus night store cost.
- Night store cost: Rs 2,300 per night-enabled store (16 stores) per night since
  launch, **including store-nights with zero orders**, spread over that
  store-night's orders. Decide and write down how zero-order store-nights are
  charged (to the city's night orders in total).
- Cut by hour band (night 00-04, early 06-10, midday 10-16, evening 16-22,
  late 22-24) and by city. Answer: are night orders margin-positive?
- Refunds: decide whether refunded GMV also reduces margin (it should: lost
  revenue). Write the choice in the SQL comment.
- `sql/questions/q01.sql` to `q11.sql` + `outputs/answers.md` (answer table:
  question, answer, query file).
- Extension, 23 Dec (idea 1): cost per extra night order. Compare the night
  cost of the free_delivery group with the control group (the Rs 25 fee given
  up plus the extra rider and store cost) and divide by the extra night orders it
  bought. Also margin per assigned user, so a group with fewer but better
  orders is not hidden by a per-order average. Needs the group labels; the
  significance test stays in M4.
- M1 polish, 23 Dec (idea 5): a demo that proves the pipeline stops when data
  is wrong (break one input on a copy, show a named check failing and the run
  exiting with an error), and a raw-to-clean row waterfall (340,249 raw rows
  down to 316,981 delivered orders, one bar per step) for the report.

## Day 3, Thu 24 Dec: M4 experiment readout (20) + Q12
- Q12: night orders per assigned user, free_delivery vs control, % lift.
- Randomisation check: group sizes (21,098 vs 20,902), city mix, and pre-launch
  behaviour (orders, AOV in weeks 1 to 8) should be the same in both groups.
- Effects since launch: conversion (share with 1+ night order), frequency (night
  orders per user), AOV, margin per order. Each with a 95% confidence interval
  and p-value (Welch t-test or bootstrap; adds `scipy`).
- Novelty effect: lift by week (weeks 9 to 16). Is it shrinking?
- Margin view: does the extra volume pay for the Rs 25 fee given up?
- Extras, 24 Dec (idea 2): a confidence interval per user (not per order, since
  one customer places many orders), a sample-ratio mismatch check run separately
  for each city (the 21,098 vs 20,902 split should hold inside every city, not
  just overall), and the lift by week so a fading novelty effect shows as a
  falling line instead of one averaged number.

## Day 4, Fri 25 Dec: M5 dashboard (12) + bonus
- `app/streamlit_app.py`: KPIs (orders, GMV, AOV, margin per order, repeat rate,
  on-time %), filters (city, hour band, week, experiment group), drill-down
  table. Numbers must match `outputs/answers.md` exactly.
- Commit `data/clean/*.parquet` (about 9 MB) so Streamlit Community Cloud can
  read it. Deploy, then test in an incognito window (must open without login).
- Bonus (pick 1 or 2): night users' day ordering vs others; 4-week night demand
  forecast. Skip "ask the data" chat unless time is left (needs an API key).
- Decision tools, 25 Dec (idea 3): an assumptions table (every rate and rupee
  figure from the cost sheet and every modelling choice, such as full refund
  subtracted and delivered orders only, with its source), a sensitivity view
  (move rider cost, store cost and refund treatment up and down and show how the
  night margin per order changes), and a breakeven view (orders per store-night
  needed in each city, against the actual). Put them on the dashboard and in the
  report.

## Day 5, Sat 26 Dec: M6 memo (10) + M7 AI judgment (8) + submit
- CFO memo, 1 page: the decision, 3 pieces of evidence, risks.
  Idea 4: write it as a fixed decision template, so the CFO can answer in
  seconds: the decision in one line, what we do next, the 3 numbers behind it,
  what would change our mind, and the risks. Trim the 22 Dec draft to one page.
- AI judgment: where AI helped, how it was checked, one place it was wrong.
- Report (PDF or Google Doc, open to anyone with the link): data quality log,
  unit economics, all 12 answers, experiment, memo, AI section.
- Final checks from the site: repo public, commits across 5 days, dashboard
  opens in incognito, report answers all 12, queries match report numbers.
- Write the 3-line "what you built" (600 chars max).
- Submit before 11:59 PM. The attestation box is yours to tick.
- Rehearse the walkthrough: cleaning decision, margin build-up, could the
  experiment result be wrong.

## Where things stand (26 Dec 2026)
Days 3 and 4 were mostly built early, on 22 Dec, and committed in parts: the M4
readout (ideas 1 and 2) on 24 Dec, the dashboard (idea 3) on 25 Dec, the memo
(idea 4) and the AI note on 26 Dec. On 23 Dec the dashboard charts and the memo's
pass mark were corrected, with a new query for the fee-restored break-even.
The three bonus questions were built on 23 Dec and tested on 24 Dec: the 4-week forecast and the day
orders of night users (`sql/bonus/`), and the question box, which works on fixed rules
and needs no API key. The memo no longer uses the repeat rate as a sign of loyalty, and
now shows the margin of customers who already pay the fee, city by city.
Reviewed on 25 Dec: on-time measured against one limit for night and day, the experiment
adjusted for what differed before launch, the lift needed to break even, and the option of
3 night stores per city (`sql/memo_evidence/08` and `09`, `outputs/experiment.md`).
