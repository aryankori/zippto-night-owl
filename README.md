# Zippto Night Owl: are late-night orders making or losing money?

**They lose money. Decision: end free night delivery, stop night service in Hyderabad and Gurugram, and test Bengaluru and Mumbai for 4 more weeks with the Rs 25 fee back.**

- **Rs -21.52** per night order before refunds, against Rs +97.17 for a day order.
- **32.7** orders per store per night, against 47.2 needed to cover the Rs 2,300 a night store costs.
- **+14.85%** night orders per user from free delivery, against 66.4% needed to pay for itself. The lift faded to about zero by week 16.

[Live dashboard](https://aryankori-zippto-night-owl.streamlit.app) (totals only, the order data is not public) | [Report, PDF](reports/zippto_night_owl_report.pdf) | [CFO memo, one page](reports/cfo_memo.pdf) | [The 12 answers](outputs/answers.md)

A data analysis for the India AI Open 2026 Round 2 (Data Analyst) challenge: it cleans 16 weeks of order data, builds the unit economics of midnight to 4 AM delivery, answers 12 business questions and reads out a free-delivery experiment.

## Why it exists

Zippto, a 10-minute grocery app, started night delivery (00:00 to 04:00 IST) in Bengaluru, Mumbai, Gurugram and Hyderabad on 28 Sep 2026, and waived the night delivery fee for a random half of customers. The raw order file has duplicates, mixed UTC and IST timestamps, many city spellings, test orders and refunds as negative rows, so a plain query gives the wrong answer. This repo shows each fix, each cost line and each number with the query behind it, so a reader can check the work and not just read the result.

## Screenshot or sample output

![Dashboard home tab](docs/dashboard.png)

Real output of `python tests/test_dashboard_numbers.py` (the last lines):

```text
[PASS] Q8 night repeat rate %: answers.md 85.72, dashboard 85.72
[PASS] Q9 refund rate % night: answers.md 2.72, dashboard 2.72
[PASS] Q9 refund rate % day: answers.md 1.81, dashboard 1.81
All 21 dashboard numbers match outputs/answers.md.
```

## Install

Requirements: Python 3.11 or newer, and the dataset archive `zippto_night_owl_v1.1.zip` from the challenge (not included here; see `data/raw/README.md`).

```sh
git clone https://github.com/aryankori/zippto-night-owl.git
cd zippto-night-owl
python -m venv .venv
# Windows: .venv\Scripts\activate     macOS or Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
# unzip the dataset files into data/raw/ (flat, no sub-folder)
```

## Usage

Run the pipeline in order, then open the dashboard:

```sh
python pipeline/run_m1.py        # M1: clean the data, 18 checks
python pipeline/run_m2_m3.py     # M2 unit economics, Q1 to Q12, 8 checks
python pipeline/run_m4.py        # M4 experiment readout, 9 checks
python pipeline/run_habits.py    # bonus: do night users order more by day, 6 checks
python pipeline/run_forecast.py  # bonus: 4-week night forecast, 8 checks
streamlit run app/streamlit_app.py
```

`run_m2_m3.py` ends with `All M2 checks passed. Wrote outputs/unit_economics.md and outputs/answers.md.` The answers are in `outputs/answers.md`, for example Q1 = 316,981 delivered orders, Q10 = 3,702 duplicate rows removed, Q11 = 102,224 UTC rows, Q12 = +14.85% night orders per assigned user.

The decision and the evidence for it are on one page in `reports/cfo_memo.pdf`, and the full report is `reports/zippto_night_owl_report.pdf`. To rebuild both after a change, install [pandoc](https://pandoc.org) and [typst](https://typst.app) and run `python reports/build_pdfs.py`.

The last dashboard tab, "Ask the data", answers typed questions such as `margin per night order by city`. It matches the words to a fixed list of measures and filters and runs one query. It uses no AI model and no API key, shows how it read the question, and says so when it cannot answer.

## Project structure

```text
data/raw/               raw dataset (not committed)
data/clean/             cleaned parquet tables built by the pipeline (not committed)
sql/m1_cleaning/        M1 cleaning steps and 18 checks
sql/m2_unit_economics/  M2 margin build-up and 8 checks
sql/questions/          one query per business question, q01 to q12
sql/m4_experiment/      user tables and 9 checks for the experiment
sql/bonus/              night volume per night, orders per customer, and their checks
sql/memo_evidence/      queries behind every figure in the CFO memo (including refund sensitivity)
pipeline/               run_m1.py, run_m2_m3.py, run_m4.py, run_habits.py, run_forecast.py, make_row_waterfall.py
app/                    Streamlit dashboard (streamlit_app.py), its maths (kpis.py) and the question box (ask.py)
tests/                  dashboard, question box and app tests, and a failing-check demo
outputs/                data quality log, unit economics, answers, experiment readout, forecast, habits, row waterfall
reports/                CFO memo, AI judgment note, the PDF report and the script that builds it
PLAN.md                 day-by-day plan
```

## Tests

```sh
python tests/test_dashboard_numbers.py   # 21 dashboard numbers equal outputs/answers.md
python tests/test_ask_the_data.py        # answers of the question box equal the answer table; bad questions are refused
python tests/test_app_runs.py            # opens the app without a browser and tries tabs, filters and examples
python tests/test_memo_numbers.py        # the figures in the CFO memo and at the top of this README equal outputs/
python tests/demo_failing_check.py       # spoils 25 city names in a temp copy and shows the named checks failing
```

The pipelines also run their own checks (18, 8, 9, 6 and 8) and stop if one fails.

## Tech stack

- Python 3.11 or newer, DuckDB SQL (one file per step or question)
- pandas, scipy, pyarrow, streamlit
- Runs locally; the dashboard reads the cleaned tables the pipeline writes

## Status

Active. M1 to M5 and the three bonus questions (forecast, night users by day, question box) work and are checked. The CFO memo (M6) is in `reports/cfo_memo.md`, the AI judgment note (M7) in `reports/ai_judgment.md`, and the written report in `reports/zippto_night_owl_report.pdf`.

## Licence

No licence: all rights reserved.

## M1 data quality log

| Step | Issue | Fix | Rows affected | Rows before | Rows after |
|---|---|---|---:|---:|---:|
| 00 | Load raw orders.csv as text | No change | 0 | 340,249 | 340,249 |
| 01 | City spelled many ways | Trim, lowercase, map to 4 names | 102,359 | 340,249 | 340,249 |
| 02 | legacy_pos rows stamped in UTC | Add 5h30m so all times are IST | 102,224 | 340,249 | 340,249 |
| 03 | Same order_id appears twice | Keep one row per order_id | 3,702 | 340,249 | 336,547 |
| 04 | QA test orders | Drop | 900 | 336,547 | 335,647 |
| 05 | Refunds as negative rows | Move to refunds table | 10,005 | 335,647 | 325,642 |
| 06 | Types and helper columns | Cast, add is_night, since_launch, week_no | 0 | 325,642 | 325,642 |

Result: 325,642 clean orders (316,981 delivered, 8,661 cancelled) and 10,005 refunds.
