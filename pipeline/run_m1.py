"""M1 data quality pipeline for Zippto Night Owl.

Runs the SQL files in sql/m1_cleaning/ in order, one step at a time, and
records how many rows each step touched. Writes:
  outputs/dq_log.csv, outputs/dq_log.md   the data quality log (row counts)
  outputs/dq_checks.csv                    pass/fail of every check
  data/clean/*.parquet                     cleaned tables for later stages

Run from the repo root:
  python pipeline/run_m1.py                       # raw files in data/raw/
  python pipeline/run_m1.py --raw-dir path/to/raw # raw files elsewhere
  python pipeline/run_m1.py --out-dir X --clean-dir Y  # write outputs somewhere else
                                                       # (used by tests/demo_failing_check.py)
"""

import argparse
import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql" / "m1_cleaning"
OUT_DIR = ROOT / "outputs"
CLEAN_DIR = ROOT / "data" / "clean"

# One entry per cleaning step:
# (sql file, table before, table after, issue found, how we fixed it)
STEPS = [
    ("00_load_raw.sql", None, "raw_orders",
     "Load raw orders.csv as text", "No change; every column read as text"),
    ("01_fix_city.sql", "raw_orders", "s1_city",
     "City spelled many ways (Bangalore, BLR, Bombay, Gurgaon, Hyd, lowercase, trailing spaces)",
     "Trim, lowercase, map to 4 clean names"),
    ("02_fix_timestamps.sql", "s1_city", "s2_time",
     "legacy_pos rows stamped in UTC, app rows in IST",
     "Add 5h30m to legacy_pos times so all are IST"),
    ("03_remove_duplicates.sql", "s2_time", "s3_dedup",
     "Same order_id appears twice (exact copies, or the same order from both systems)",
     "Keep one row per order_id, after city and time are cleaned"),
    ("04_remove_test_orders.sql", "s3_dedup", "s4_no_test",
     "QA test orders (is_test = True, customer C_TEST_QA, GMV Rs 1)",
     "Drop them"),
    ("05_split_refunds.sql", "s4_no_test", "s5_orders",
     "Refunds stored as negative rows with order_id ending in -R",
     "Move to refunds_clean (positive amount, linked by order_id)"),
    ("06_build_orders_clean.sql", "s5_orders", "orders_clean",
     "Columns still text; night/launch/week rules needed everywhere",
     "Cast types; add is_night, since_launch, week_no, refund_amount"),
]


def count_rows(con, table):
    return con.execute(f"SELECT count(*) FROM {table}").fetchone()[0]


def run_sql_file(con, path, raw_dir):
    """Run one step file. Its last statement returns rows_affected."""
    sql = path.read_text().replace("{raw_dir}", raw_dir)
    return con.execute(sql).fetchone()[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default=str(ROOT / "data" / "raw"))
    parser.add_argument("--out-dir", default=str(OUT_DIR))
    parser.add_argument("--clean-dir", default=str(CLEAN_DIR))
    args = parser.parse_args()
    raw_dir = Path(args.raw_dir).resolve().as_posix()
    out_dir, clean_dir = Path(args.out_dir), Path(args.clean_dir)

    con = duckdb.connect()  # in-memory database; nothing is written until the end

    # 1. Run each cleaning step and log row counts before and after.
    log = []
    for file_name, table_before, table_after, issue, fix in STEPS:
        affected = run_sql_file(con, SQL_DIR / file_name, raw_dir)
        rows_after = count_rows(con, table_after)
        rows_before = count_rows(con, table_before) if table_before else rows_after
        log.append({
            "step": file_name.split("_")[0],
            "issue": issue,
            "fix": fix,
            "rows_affected": affected,
            "rows_before": rows_before,
            "rows_after": rows_after,
            "rows_removed": rows_before - rows_after,
        })
        print(f"{file_name:28s} before={rows_before:>7,}  affected={affected:>7,}  after={rows_after:>7,}")

    # 2. Run every check. Stop if any fails.
    checks = con.execute((SQL_DIR / "90_checks.sql").read_text()).fetchall()
    failed = [c for c in checks if c[1] != c[2]]
    for name, expected, actual in checks:
        print(f"[{'PASS' if expected == actual else 'FAIL'}] {name}: expected {expected}, got {actual}")

    # 3. Save outputs.
    out_dir.mkdir(exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)

    with open(out_dir / "dq_log.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=log[0].keys())
        writer.writeheader()
        writer.writerows(log)

    with open(out_dir / "dq_log.md", "w") as f:
        f.write("| Step | Issue | Fix | Rows affected | Rows before | Rows after |\n")
        f.write("|---|---|---|---:|---:|---:|\n")
        for r in log:
            f.write(f"| {r['step']} | {r['issue']} | {r['fix']} | {r['rows_affected']:,} "
                    f"| {r['rows_before']:,} | {r['rows_after']:,} |\n")

    with open(out_dir / "dq_checks.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["check_name", "expected", "actual", "passed"])
        for name, expected, actual in checks:
            writer.writerow([name, expected, actual, expected == actual])

    for table in ["orders_clean", "refunds_clean", "customers", "stores", "riders",
                  "experiment_assignment"]:
        con.execute(f"COPY {table} TO '{(clean_dir / table).as_posix()}.parquet' (FORMAT parquet)")

    if failed:
        raise SystemExit(f"{len(failed)} check(s) failed; see outputs/dq_checks.csv")
    print("All checks passed. Clean tables written to data/clean/.")


if __name__ == "__main__":
    main()
