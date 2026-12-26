"""Check that the figures typed in the CFO memo, and at the top of the README, equal outputs/.

Run from the repo root, after all four pipeline scripts:
  python tests/test_memo_numbers.py
Builds each phrase from the CSV files and looks for it, word for word, in the text.
Exit code 1 and a FAIL line if one is missing.
"""

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def rows(path):
    with open(OUT / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def n(value, places, sign=False):
    return f"{float(value):{'+' if sign else ''},.{places}f}"


def size(value, places, unit=1):
    """The same without its minus sign, for phrases such as "lost Rs 0.63 million"."""
    return n(abs(float(value)) / unit, places)


def memo_phrases():
    margin = {r["period"]: r for r in rows("unit_economics/margin_waterfall.csv")}
    even = {r["city"]: r for r in rows("memo_evidence/breakeven_by_city.csv")}["All cities"]
    refund = {r["band"]: r for r in rows("memo_evidence/refund_treatment.csv")}["night"]
    effect = {r["metric"]: r for r in rows("experiment/effects.csv")}
    lift = effect["Night orders per assigned user (Q12)"]
    per_user = effect["Night margin per user after refunds (Rs)"]
    week9 = rows("experiment/weekly.csv")[0]
    pay = {r["item"].strip(): r["value"] for r in rows("experiment/payback.csv")}
    all_hours = {r["margin"]: r for r in rows("memo_evidence/all_hours_margin.csv")}["before refunds"]
    paid = {r["city"]: r for r in rows("memo_evidence/paid_margin_by_city.csv")}
    fee = {r["city"]: r for r in rows("memo_evidence/fee_restored.csv")}
    repeat = {r["item"]: r["value"] for r in rows("habits/repeat_rate.csv")}
    need = {r["margin"]: r for r in rows("experiment/breakeven_lift.csv")}
    adjusted = {r["metric"]: r for r in rows("experiment/adjusted.csv")}["Night orders per assigned user (Q12)"]
    balance = {r["measure"]: r for r in rows("experiment/balance.csv")}
    before, signup = balance["Share of users who ordered before launch"], balance["Signup day (days since 1 Jan 2026)"]
    stores = {(r["city"], r["night_stores"]): r for r in rows("memo_evidence/fewer_stores.csv")}
    day = rows("habits/day_orders.csv")[1]
    ahead = next(r for r in rows("forecast/by_city.csv") if r["case"].startswith("A") and r["city"] == "All")

    yield f"loses **Rs {size(margin['night']['margin_before_refund'], 2)}**"
    yield f"a day order earns Rs {n(margin['day']['margin_before_refund'], 2)}"
    yield f"Rs {n(even['contribution_before_refund'], 2)} before the store cost"
    yield f"{n(even['breakeven_before_refund'], 1)} orders per store-night; we get {n(even['actual_orders_per_store_night'], 1)}"
    yield (f"Rs {size(refund['total_no_refund'], 2, 1e6)} million before refunds, "
           f"Rs {size(refund['total_full_refund'], 2, 1e6)} million after")
    yield (f"{n(ahead['per_store_night'], 1)} orders per store-night (95% range {n(ahead['per_store_night_lo95'], 1)} "
           f"to {n(ahead['per_store_night_hi95'], 1)})")
    yield f"**{n(lift['lift_pct'], 2)}%** (95% CI {n(lift['lift_ci95_low_pct'], 1)}% to {n(lift['lift_ci95_high_pct'], 1)}%)"
    yield f"+{n(week9['lift_pct'], 1)}% in week 9"
    yield (f"needed **{n(need['before refunds']['lift_needed_pct'], 1)}%** to break even before refunds, "
           f"and {n(need['refunds in full']['lift_needed_pct'], 1)}% after")
    yield f"Rs {n(pay['Fee given up per extra night order (Rs)'], 0)}** in fees"
    yield f"Rs {size(per_user['difference'], 2)}** lower"
    yield (f"Rs {size(all_hours['difference'], 2)} lower before refunds (95% CI {size(all_hours['ci95_high'], 2)} "
           f"to {size(all_hours['ci95_low'], 2)} lower)")
    yield (f"Bengaluru Rs {n(paid['Bengaluru']['paid_margin_after_refund'], 2)}, "
           f"Mumbai Rs {n(paid['Mumbai']['paid_margin_after_refund'], 2)}")
    yield (f"Rs {n(refund['margin_per_order_no_refund'], 2)} ignoring refunds, "
           f"{n(refund['margin_per_order_commission_only'], 2)} if only our 22% share is lost, "
           f"{n(refund['margin_per_order_full_refund'], 2)} if all")
    yield f"{n(repeat['Repeat rate, actual (%)'], 1)}% of night customers"
    yield (f"chance gives at {n(repeat['Night orders per night customer'], 1)} orders each "
           f"({n(repeat['Repeat rate if orders came at random at one shared rate (%)'], 1)}%)")
    yield f"({n(day['night_users'], 2)} against {n(day['other_customers'], 2)})"
    yield (f"{n(100 * float(before['free_delivery']), 1)}% of the free group had ordered before against "
           f"{n(100 * float(before['control']), 1)}% of control (p = {n(before['p_value'], 3)})")
    yield f"signup dates differ by {n(signup['difference'], 0)} days (p = {n(signup['p_value'], 2)})"
    yield f"the lift is {n(adjusted['lift_adjusted_pct'], 2, True)}%, not {n(adjusted['lift_plain_pct'], 2, True)}%"
    for k, label in (("4", "4 in each city (decision 3)"), ("3", "3 in each city")):
        b, m = stores["Bengaluru", k], stores["Mumbai", k]
        both = [n((float(b[c]) + float(m[c])) / 1e6, 2, True) for c in ("four_weeks_no_refund", "four_weeks_full_refund")]
        yield (f"| {label} | {b['orders_per_store_night']} | {m['orders_per_store_night']} "
               f"| Rs {both[0]} million | Rs {both[1]} million |")
    yield (f"Bengaluru must keep {n(stores['Bengaluru', '3']['needed_pct_full_refund'], 0)}% of its orders to break even "
           f"and Mumbai {n(stores['Mumbai', '3']['needed_pct_full_refund'], 0)}%")
    for city, f in fee.items():
        yield (f"| {city} | Rs {n(paid[city]['paid_margin_before_refund'], 2, True)} | {n(f['expected_orders_with_fee'], 1)} "
               f"| {n(f['breakeven_no_refund'], 1)} | {n(f['breakeven_full_refund'], 1)} |")


def readme_phrases():
    margin = {r["period"]: r for r in rows("unit_economics/margin_waterfall.csv")}
    even = {r["city"]: r for r in rows("memo_evidence/breakeven_by_city.csv")}["All cities"]
    need = rows("experiment/breakeven_lift.csv")[0]
    yield (f"**Rs {n(margin['night']['margin_before_refund'], 2)}** per night order before refunds, "
           f"against Rs {n(margin['day']['margin_before_refund'], 2, True)}")
    yield (f"**{n(even['actual_orders_per_store_night'], 1)}** orders per store per night, "
           f"against {n(even['breakeven_before_refund'], 1)} needed")
    yield (f"**{n(need['lift_got_pct'], 2, True)}%** night orders per user from free delivery, "
           f"against {n(need['lift_needed_pct'], 1)}% needed")


def main():
    results = []
    for name, path, phrases in (("memo", "reports/cfo_memo.md", memo_phrases), ("README", "README.md", readme_phrases)):
        text = (ROOT / path).read_text(encoding="utf-8")
        for phrase in phrases():
            results.append(phrase in text)
            print(f"[{'PASS' if results[-1] else 'FAIL'}] {name} says: {phrase}")
    if not all(results):
        sys.exit(1)
    print(f"All {len(results)} phrases match outputs/.")


if __name__ == "__main__":
    main()
