"""Bonus: do night users order more during the day too, and is the repeat rate a habit?

Reads the cleaned tables, builds one row per customer in SQL
(sql/bonus/02_customer_habits.sql) and compares night users with everyone else.
Averages are per customer and include customers with zero orders. Differences use
a Welch t-test, as in run_m4.py.

Run from the repo root, after run_m1.py:
  python pipeline/run_habits.py
Writes outputs/habits.md, outputs/habits/*.csv and outputs/habit_checks.csv.
"""

import csv
import sys
from pathlib import Path

import duckdb
import numpy as np
from scipy import optimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_m2_m3 as m2  # noqa: E402  (SQL runner and table helpers)
from run_m4 import md4, welch  # noqa: E402  (the same t-test as the experiment)

BONUS_DIR = m2.ROOT / "sql" / "bonus"
OUT = m2.OUT_DIR / "habits"


def expected_repeat_rate(mean_orders):
    """Repeat rate if night customers had no habit at all.

    Suppose every night customer orders at random at one shared rate r. Then the
    number of orders follows a Poisson distribution, seen only for people with 1 or
    more. Find the r that gives the average we observe, then read off the share with
    2 or more: 1 - P(exactly 1), given at least 1.
    """
    r = optimize.brentq(lambda x: x / (1 - np.exp(-x)) - mean_orders, 0.01, 50)
    return r, 100 * (1 - r * np.exp(-r) / (1 - np.exp(-r)))


def main():
    con = duckdb.connect()
    for t in ("orders_clean", "experiment_assignment"):
        con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_parquet('{(m2.CLEAN_DIR / (t + '.parquet')).as_posix()}')")
    m2.run_file(con, BONUS_DIR / "02_customer_habits.sql", "")
    checks, _ = m2.run_file(con, BONUS_DIR / "90_habit_checks.sql", "")
    for name, expected, actual in checks:
        print(f"[{'PASS' if expected == actual else 'FAIL'}] {name}: expected {m2.fmt(expected)}, got {m2.fmt(actual)}")

    h = con.execute("SELECT * FROM customer_habits ORDER BY customer_id").df()
    night, rest = h[h.night_user], h[~h.night_user]

    # 1. night users against everyone else, before and after launch
    rows = []
    change_n, change_r = night.day_orders - night.day_orders_before, rest.day_orders - rest.day_orders_before
    for label, a, b in (("Before launch (weeks 1 to 8)", night.day_orders_before, rest.day_orders_before),
                        ("Since launch (weeks 9 to 16)", night.day_orders, rest.day_orders),
                        ("Change", change_n, change_r)):
        d, lo, hi, p = welch(a.to_numpy(float), b.to_numpy(float))
        rows.append([label, a.mean(), b.mean(), d, lo, hi, p])
    cols = ["day_orders_per_customer", "night_users", "other_customers", "difference", "ci95_low", "ci95_high", "p_value"]

    # 2. does ordering more often at night go with more day orders?
    h["bucket"] = h.night_orders.clip(upper=6)
    by_n = [["6 or more" if n == 6 else str(n), len(g), g.day_orders_before.mean(), g.day_orders.mean()]
            for n, g in h.groupby("bucket")]
    n_cols = ["night_orders", "customers", "day_orders_before_launch", "day_orders_since_launch"]
    corr = np.corrcoef(h.night_orders, h.day_orders)[0, 1]

    # 3. is the night repeat rate a sign of habit?
    mean_n = night.night_orders.mean()
    repeat = 100 * (night.night_orders >= 2).mean()
    rate, by_chance = expected_repeat_rate(mean_n)
    rep = [["Night customers", len(night)], ["Night orders per night customer", mean_n],
           ["Repeat rate, actual (%)", repeat], ["Repeat rate if orders came at random at one shared rate (%)", by_chance]]

    OUT.mkdir(parents=True, exist_ok=True)
    for name, c, r in (("day_orders", cols, rows), ("by_night_orders", n_cols, by_n), ("repeat_rate", ["item", "value"], rep)):
        with open(OUT / f"{name}.csv", "w", newline="") as f:
            csv.writer(f).writerows([c, *r])
    with open(m2.OUT_DIR / "habit_checks.csv", "w", newline="") as f:
        csv.writer(f).writerows([["check_name", "expected", "actual", "passed"], *[[*c, c[1] == c[2]] for c in checks]])

    since, change = rows[1], rows[2]
    clear = since[6] < 0.05
    answer = ("No" if not clear else "Yes" if since[3] > 0 else "No, they order less")
    rep_text = ("the same as chance would give, so the repeat rate is no evidence of a habit beyond the average itself" if abs(repeat - by_chance) < 1 else
                "above what chance would give, which points to a habit" if repeat > by_chance else "below what chance would give")
    with open(m2.OUT_DIR / "habits.md", "w", encoding="utf-8") as f:
        f.write("# Do night users order more during the day too?\n\n"
                "Built by `pipeline/run_habits.py` and `sql/bonus/02_customer_habits.sql`. Delivered orders only; "
                "all 42,000 customers count, including those with zero orders.\n\n"
                f"**{answer}.** Since launch, customers who used the night service placed {since[1]:.3f} day orders each and "
                f"everyone else placed {since[2]:.3f}: a difference of {since[3]:+.3f} (95% CI {since[4]:+.3f} to {since[5]:+.3f}, "
                f"p = {since[6]:.2f}). Their change against the 8 weeks before launch is {change[3]:+.3f} different from the change "
                f"of everyone else (95% CI {change[4]:+.3f} to {change[5]:+.3f}).\n\n")
        f.write("## Night users against everyone else\n\n" + md4(cols, rows) + "\n\n")
        f.write("## By number of night orders\n\n" + md4(n_cols, by_n) + "\n\n"
                f"Correlation between a customer's night orders and day orders: {corr:.3f} (0 means no link).\n\n")
        f.write("The two groups chose themselves, so this alone cannot prove cause. The experiment can: free delivery raised "
                "night orders and left day orders unchanged (`outputs/experiment.md`, section 3).\n\n")
        f.write("## Is the night repeat rate a habit?\n\n" + md4(["item", "value"], rep) + "\n\n"
                f"The night repeat rate is {repeat:.2f}%. If every night customer ordered at random at one shared rate "
                f"({rate:.2f} orders in 8 weeks), it would be {by_chance:.2f}%. The actual rate is {rep_text}. "
                f"It is high because night customers average {mean_n:.2f} night orders each.\n")
    if any(c[1] != c[2] for c in checks):
        raise SystemExit("A habit check failed; see outputs/habit_checks.csv")
    print(f"All {len(checks)} habit checks passed. Wrote outputs/habits.md.")


if __name__ == "__main__":
    main()
