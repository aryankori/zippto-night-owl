"""M2 unit economics and M3 business questions (Q1 to Q11) for Zippto Night Owl.

Reads the cleaned tables written by run_m1.py (data/clean/*.parquet), runs the
SQL files in sql/m2_unit_economics/ in order, checks them, then runs one SQL
file per question in sql/questions/. Writes:
  outputs/unit_economics.md          margin build-up, by hour band, by city
  outputs/unit_economics/*.csv       the same tables as CSV
  outputs/m2_checks.csv              pass/fail of every M2 check
  outputs/answers.md                 answer table: question, answer, query file

Run from the repo root, after run_m1.py:
  python pipeline/run_m2_m3.py
  python pipeline/run_m2_m3.py --raw-dir path/to/raw   # raw files elsewhere
"""

import argparse
import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
M2_DIR = ROOT / "sql" / "m2_unit_economics"
Q_DIR = ROOT / "sql" / "questions"
CLEAN_DIR = ROOT / "data" / "clean"
OUT_DIR = ROOT / "outputs"

CLEAN_TABLES = ["orders_clean", "refunds_clean", "customers", "stores", "riders",
                "experiment_assignment"]
M2_FILES = ["01_cost_inputs.sql", "02_night_store_cost.sql",
            "03_order_economics.sql", "04_margin_cuts.sql"]
M2_EXPORTS = ["margin_waterfall", "margin_by_band", "margin_by_city",
              "night_store_cost_summary", "city_empty_night_cost"]

# Numbers already proven in M1 (outputs/dq_log.csv). Q1, Q10, Q11 must still match.
KNOWN = {"q01": ("delivered_orders", 316981),
         "q10": ("duplicate_rows_removed", 3702),
         "q11": ("utc_rows", 102224)}

QUESTIONS = {
    "q01": "Delivered orders after cleaning (all 16 weeks)",
    "q02": "Net GMV by city since launch, ranked",
    "q03": "Night share of orders since launch (%)",
    "q04": "Average order value (GMV), night vs day",
    "q05": "On-time %, night vs day",
    "q06": "Contribution margin per order, night vs day",
    "q07": "City with the most negative margin per night order",
    "q08": "Night repeat rate (%)",
    "q09": "Refund rate (% of GMV), night vs day",
    "q10": "Duplicate order rows removed",
    "q11": "Raw rows stamped in UTC",
}


def fmt(value):
    if isinstance(value, float):
        return f"{value:,.2f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def run_file(con, path, raw_dir):
    sql = path.read_text().replace("{raw_dir}", raw_dir)
    cur = con.execute(sql)
    return cur.fetchall(), [d[0] for d in cur.description]


def md_table(columns, rows):
    lines = ["| " + " | ".join(columns) + " |",
             "|" + "|".join("---" for _ in columns) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(fmt(v) for v in r) + " |")
    return "\n".join(lines)


def short_answer(columns, rows):
    """One-line answer for the answer table: 'col=value, ...' per row."""
    parts = []
    for r in rows:
        parts.append(", ".join(f"{c}={fmt(v)}" for c, v in zip(columns, r)))
    return "<br>".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default=str(ROOT / "data" / "raw"))
    args = parser.parse_args()
    raw_dir = Path(args.raw_dir).resolve().as_posix()

    con = duckdb.connect()
    for t in CLEAN_TABLES:
        path = (CLEAN_DIR / f"{t}.parquet").as_posix()
        con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_parquet('{path}')")

    # ---- M2: unit economics -------------------------------------------------
    for name in M2_FILES:
        run_file(con, M2_DIR / name, raw_dir)
        print(f"M2 {name} ok")

    checks, _ = run_file(con, M2_DIR / "90_checks.sql", raw_dir)
    failed = [c for c in checks if c[1] != c[2]]
    for name, expected, actual in checks:
        print(f"[{'PASS' if expected == actual else 'FAIL'}] {name}: expected {fmt(expected)}, got {fmt(actual)}")

    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "unit_economics").mkdir(exist_ok=True)
    with open(OUT_DIR / "m2_checks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["check_name", "expected", "actual", "passed"])
        for name, expected, actual in checks:
            w.writerow([name, expected, actual, expected == actual])

    tables = {}
    for t in M2_EXPORTS:
        cur = con.execute(f"SELECT * FROM {t}")
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        tables[t] = (cols, rows)
        con.execute(f"COPY {t} TO '{(OUT_DIR / 'unit_economics' / (t + '.csv')).as_posix()}' (HEADER, DELIMITER ',')")

    # ---- M3: the questions --------------------------------------------------
    answers = {}
    for key in QUESTIONS:
        rows, cols = run_file(con, Q_DIR / f"{key}.sql", raw_dir)
        answers[key] = (cols, rows)
        print(f"{key}: {short_answer(cols, rows).replace('<br>', ' | ')}")

    mismatches = []
    for key, (col, expected) in KNOWN.items():
        cols, rows = answers[key]
        actual = rows[0][cols.index(col)]
        if actual != expected:
            mismatches.append(f"{key}: expected {expected}, got {actual}")
    if mismatches:
        raise SystemExit("M1 numbers no longer match: " + "; ".join(mismatches))

    write_unit_economics(tables)
    write_answers(answers)

    if failed:
        raise SystemExit(f"{len(failed)} M2 check(s) failed; see outputs/m2_checks.csv")
    print("All M2 checks passed. Wrote outputs/unit_economics.md and outputs/answers.md.")


def write_unit_economics(tables):
    wf_cols, wf_rows = tables["margin_waterfall"]
    # Show the waterfall as lines (rows) by period (columns): easier to read.
    lines = ["night", "day"]
    by_period = {r[0]: dict(zip(wf_cols, r)) for r in wf_rows}
    items = [("Delivered orders since launch", "orders"),
             ("GMV", "gmv"),
             ("less discount", "discount"),
             ("Goods margin (22% x (GMV - discount))", "goods_margin_22pct"),
             ("plus delivery fee", "delivery_fee"),
             ("= Net revenue", "net_revenue"),
             ("less rider cost (by IST hour)", "rider_cost"),
             ("less packaging (Rs 7)", "packaging_cost"),
             ("less night store cost", "night_store_cost"),
             ("= Margin per order, before refunds (Q6 definition)", "margin_before_refund"),
             ("less refunds (full amount)", "refund"),
             ("= Margin per order, after refunds", "margin_after_refund"),
             ("Total margin, after refunds (Rs)", "total_margin_after_refund")]
    wf = [(label, *[by_period[p][key] for p in lines]) for label, key in items]

    s_cols, s_rows = tables["night_store_cost_summary"]
    s = dict(zip(s_cols, s_rows[0]))
    night = by_period["night"]
    verdict = ("Night orders are margin-POSITIVE" if night["margin_after_refund"] > 0
               else "Night orders are margin-NEGATIVE")

    with open(OUT_DIR / "unit_economics.md", "w") as f:
        f.write("# Unit economics since launch (28 Sep to 22 Nov 2026)\n\n")
        f.write("All figures are Rs per delivered order unless stated. Built by "
                "`sql/m2_unit_economics/`. Decisions are written in the SQL comments.\n\n")
        f.write(f"**{verdict}: Rs {night['margin_before_refund']:,.2f} per order before refunds, "
                f"Rs {night['margin_after_refund']:,.2f} after refunds "
                f"(day: Rs {by_period['day']['margin_before_refund']:,.2f} and "
                f"Rs {by_period['day']['margin_after_refund']:,.2f}).**\n\n")
        f.write("## Margin build-up, night vs day\n\n")
        f.write(md_table(["Line", "Night", "Day"], wf) + "\n\n")
        f.write("## By hour band\n\n")
        f.write(md_table(*tables["margin_by_band"]) + "\n\n")
        f.write("## By city, night vs day\n\n")
        f.write(md_table(*tables["margin_by_city"]) + "\n\n")
        f.write("## Night store cost\n\n")
        f.write(f"{s['night_stores']} night-enabled stores x {s['nights']} nights = "
                f"{s['store_nights']:,} store-nights x Rs 2,300 = Rs {s['total_night_store_cost']:,.0f}. "
                f"{s['empty_store_nights']:,} store-nights had no delivered order "
                f"(Rs {s['empty_store_night_cost']:,.0f}); that cost is spread over all night orders "
                f"of the same city, so every rupee is charged "
                f"(Rs {s['cost_charged_to_orders']:,.0f} charged to orders).\n\n")
        f.write(md_table(*tables["city_empty_night_cost"]) + "\n")


def write_answers(answers):
    with open(OUT_DIR / "answers.md", "w") as f:
        f.write("# Answers to the business questions (Q1 to Q11)\n\n")
        f.write("Q12 (experiment) is answered in M4. Queries are in `sql/questions/`. "
                "Run `python pipeline/run_m1.py` then `python pipeline/run_m2_m3.py` to reproduce.\n\n")
        f.write("| # | Question | Answer | Query |\n|---|---|---|---|\n")
        for key, title in QUESTIONS.items():
            cols, rows = answers[key]
            f.write(f"| {int(key[1:])} | {title} | {short_answer(cols, rows)} | `sql/questions/{key}.sql` |\n")
        f.write("\n## Detail\n")
        for key, title in QUESTIONS.items():
            cols, rows = answers[key]
            f.write(f"\n### Q{int(key[1:])}. {title}\n\n{md_table(cols, rows)}\n")


if __name__ == "__main__":
    main()
