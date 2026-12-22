# Zippto Night Owl: are late-night orders making or losing money?

India AI Open 2026, Round 2 (Data Analyst, Build level).

Zippto, a 10-minute grocery app, started midnight to 4 AM delivery in 4 cities
(Bengaluru, Mumbai, Gurugram, Hyderabad) on 28 Sep 2026 and waived the night
delivery fee for a random half of customers. This repo cleans 16 weeks of order
data and answers whether night orders make money and whether free delivery
changes behaviour.

## Stack

- **DuckDB SQL** for all cleaning and every answer (one `.sql` file per step or question, so each number has its query).
- **Python** only to run the SQL files in order, check them and save outputs.
- **Streamlit** for the dashboard (planned, see PLAN.md).

## Repo layout

```
data/raw/            raw dataset (not committed; see data/raw/README.md)
data/clean/          cleaned parquet tables built by the pipeline
sql/m1_cleaning/     M1 cleaning steps 00 to 06, plus 90_checks.sql
sql/m2_unit_economics/  M2 margin build-up, 4 steps plus 90_checks.sql
sql/questions/       one query per business question, q01 to q11
pipeline/run_m1.py   runs the M1 steps, logs row counts, runs checks
pipeline/run_m2_m3.py  runs M2 and the questions, writes the answer table
outputs/             data quality log, unit economics, answers.md, check results
WALKTHROUGH.md       plain-English explanation of every step and number
PLAN.md              day-by-day plan for M2 to M7
```

## Run it

```bash
python -m pip install -r requirements.txt
python pipeline/run_m1.py            # expects the raw files in data/raw/
python pipeline/run_m2_m3.py         # needs the clean tables from run_m1.py
```

## Status

| Deliverable | Status |
|---|---|
| M1 Data quality | Done: 5 planted issues fixed, 18 checks pass, log in `outputs/dq_log.md` |
| M2 Unit economics | Done: 8 checks pass, build-up in `outputs/unit_economics.md`. Night orders lose Rs 21.52 each before refunds, day orders earn Rs 97.17 |
| M3 The 12 questions | Q1 to Q11 answered in `outputs/answers.md`, one query each; Q12 comes with M4 |
| M4 Experiment readout | Planned |
| M5 Dashboard | Planned |
| M6 CFO memo | Planned |
| M7 AI judgment | Planned |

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
