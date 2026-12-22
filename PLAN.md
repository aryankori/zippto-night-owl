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
- [x] Read WALKTHROUGH.md and run the pipeline on your laptop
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
  revenue). Write the choice in the SQL comment and the walkthrough.
- `sql/questions/q01.sql` to `q11.sql` + `outputs/answers.md` (answer table:
  question, answer, query file).

## Day 3, Thu 24 Dec: M4 experiment readout (20) + Q12
- Q12: night orders per assigned user, free_delivery vs control, % lift.
- Randomisation check: group sizes (21,098 vs 20,902), city mix, and pre-launch
  behaviour (orders, AOV in weeks 1 to 8) should be the same in both groups.
- Effects since launch: conversion (share with 1+ night order), frequency (night
  orders per user), AOV, margin per order. Each with a 95% confidence interval
  and p-value (Welch t-test or bootstrap; adds `scipy`).
- Novelty effect: lift by week (weeks 9 to 16). Is it shrinking?
- Margin view: does the extra volume pay for the Rs 25 fee given up?

## Day 4, Fri 25 Dec: M5 dashboard (12) + bonus
- `app/streamlit_app.py`: KPIs (orders, GMV, AOV, margin per order, repeat rate,
  on-time %), filters (city, hour band, week, experiment group), drill-down
  table. Numbers must match `outputs/answers.md` exactly.
- Commit `data/clean/*.parquet` (about 9 MB) so Streamlit Community Cloud can
  read it. Deploy, then test in an incognito window (must open without login).
- Bonus (pick 1 or 2): night users' day ordering vs others; 4-week night demand
  forecast. Skip "ask the data" chat unless time is left (needs an API key).

## Day 5, Sat 26 Dec: M6 memo (10) + M7 AI judgment (8) + submit
- CFO memo, 1 page: the decision, 3 pieces of evidence, risks.
- AI judgment: where AI helped, how it was checked, one place it was wrong
  (start from the notes at the end of WALKTHROUGH.md).
- Report (PDF or Google Doc, open to anyone with the link): data quality log,
  unit economics, all 12 answers, experiment, memo, AI section.
- Final checks from the site: repo public, commits across 5 days, dashboard
  opens in incognito, report answers all 12, queries match report numbers.
- Write the 3-line "what you built" (600 chars max).
- Submit before 11:59 PM. The attestation box is yours to tick.
- Rehearse the walkthrough: cleaning decision, margin build-up, could the
  experiment result be wrong.
