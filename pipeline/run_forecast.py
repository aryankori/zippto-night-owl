"""Bonus: night orders for the 4 weeks after the data ends (23 Nov to 20 Dec 2026).

The model has two parts:
  * a flat base: night orders per user in the control group, city by city;
  * a fading extra: what free delivery adds per free user, a * exp(-k * weeks since launch).
Case A keeps the free offer (base + extra). Case B charges everyone Rs 25 (base only).
The ranges come from resampling users 2,000 times (as in run_m4.py), refitting the
model each time, and adding the chance noise of nightly counts. The seed is fixed.

Run from the repo root, after run_m1.py:
  python pipeline/run_forecast.py
Writes outputs/forecast.md, outputs/forecast/*.csv and outputs/forecast_checks.csv.
"""

import argparse
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_m2_m3 as m2  # noqa: E402  (reuses the M2 runner helpers)

OUT_DIR = m2.OUT_DIR
SEED = 20261222                              # fixed so every run gives the same ranges
DRAWS = 2000                                 # times the users are resampled
TRAIN = 28                                   # backtest: learn from nights 1 to 28 (weeks 9 to 12)
FADE_SPEEDS = np.arange(0, 3.001, 0.01)      # values of k that are tried, per week
CASE_A, CASE_B = "A: free offer carries on", "B: everyone pays Rs 25"
MODEL = "Flat base plus fading extra"
RANGES = ["forecast", "lo80", "hi80", "lo95", "hi95"]


def fit(orders, users):
    """orders: [sample, city, group, night], group 0 = control, 1 = free. users: [city, group]."""
    nights = orders.shape[-1]
    base = orders[:, :, 0].sum(axis=-1) / users[:, 0] / nights          # per user per night, by city
    extra = (orders[:, :, 1].sum(axis=1) - (base @ users[:, 1])[:, None]) / users[:, 1].sum()
    # For each fade speed k the best start size a has a formula (least squares).
    # Try every k and keep the one with the smallest squared error.
    curve = np.exp(-np.outer(FADE_SPEEDS, (np.arange(nights) + 0.5) / 7))
    match, size = extra @ curve.T, (curve ** 2).sum(axis=1)
    a = np.clip(match / size, 0, None)
    best = np.argmin(a ** 2 * size - 2 * a * match, axis=1)
    return base, a[np.arange(len(a)), best], FADE_SPEEDS[best]


def expected(params, users, nights):
    """Expected orders per [sample, city, night] in each case. Night 0 is 28 Sep 2026."""
    base, a, k = params
    fade = a[:, None] * np.exp(-np.outer(k, (nights + 0.5) / 7))
    case_b = np.repeat((base * users.sum(axis=1))[:, :, None], len(nights), axis=2)
    return {CASE_A: case_b + users[:, 1][None, :, None] * fade[:, None, :], CASE_B: case_b}


def resample_users(buyers, users, nights, rng):
    """Redo the 8 weeks many times. Each time, draw as many users as there really are, at
    random and with repeats, inside each city and group. Users with no order count too."""
    out = np.zeros((DRAWS, *users.shape, nights))
    for i, (_, rows) in enumerate(buyers.groupby(["city", "experiment_group"])):
        per_user = pd.crosstab(rows.customer_id, rows.night).reindex(columns=range(nights), fill_value=0).to_numpy(float)
        n = users[i // 2, i % 2]
        for d in range(DRAWS):
            times_drawn = np.bincount(rng.integers(0, n, n), minlength=n)[:len(per_user)]
            out[d, i // 2, i % 2] = times_drawn @ per_user
    return out


def simple_methods(total, nights):
    """Simple forecasts to compare with. Last week is used as an average, not weekday by
    weekday, because the weekday test finds no pattern."""
    line = np.polyfit(np.arange(len(total)), total, 1)
    return {"Last week's nightly average, repeated": np.full(len(nights), total[-7:].mean()),
            "Average of all past nights": np.full(len(nights), total.mean()),
            "Straight line through past nights": np.polyval(line, nights)}


def with_range(point, sims):
    """[forecast, lo80, hi80, lo95, hi95], rounded to 0.1 order."""
    return [round(float(v), 1) for v in [point, *np.percentile(sims, [10, 90, 2.5, 97.5])]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default=str(m2.ROOT / "data" / "raw"))
    raw_dir = Path(parser.parse_args().raw_dir).resolve().as_posix()

    # ---- 1. Data: rebuild order_econ the way run_m4.py does, then count nights ----
    con = duckdb.connect()
    for t in m2.CLEAN_TABLES:
        con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_parquet('{(m2.CLEAN_DIR / t).as_posix()}.parquet')")
    for name in m2.M2_FILES:
        m2.run_file(con, m2.M2_DIR / name, raw_dir)
    m2.run_file(con, m2.ROOT / "sql" / "bonus" / "01_nightly_demand.sql", raw_dir)
    m2.run_file(con, m2.ROOT / "sql" / "memo_evidence" / "05_fee_restored.sql", raw_dir)     # for a check
    demand = con.execute("SELECT * FROM nightly_demand ORDER BY city, experiment_group, order_date").df()
    past = con.execute("""SELECT order_date, coalesce(city, 'All') AS city, CAST(sum(night_orders) AS INTEGER) AS night_orders
                          FROM nightly_demand GROUP BY order_date, ROLLUP (city) ORDER BY 1, 2""").df()
    bars = con.execute("SELECT * FROM forecast_breakeven ORDER BY city").df().set_index("city").round(1)
    buyers = con.execute("""SELECT o.customer_id, o.city, e.experiment_group,
                                   date_diff('day', DATE '2026-09-28', o.order_date) AS night
                            FROM order_econ AS o JOIN experiment_assignment AS e USING (customer_id)
                            WHERE o.is_night ORDER BY ALL""").df()
    cities, dates = sorted(demand.city.unique()), pd.DatetimeIndex(sorted(demand.order_date.unique()))
    shape = (len(cities), 2, len(dates))                      # 2 groups: control, then free_delivery
    history = demand.night_orders.to_numpy(float).reshape(1, *shape)
    users = demand.users.to_numpy().reshape(shape)[:, :, 0]
    weeks = demand.week_no.to_numpy()[:len(dates)]
    total = history.sum(axis=(0, 1, 2))
    future, future_dates = np.arange(len(dates), len(dates) + 28), pd.date_range(dates[-1], periods=29)[1:]

    # ---- 2. Weekday pattern, spread against pure chance, trend in the control group ----
    week_avg = total.reshape(-1, 7).mean(axis=1).repeat(7)
    spread, spread_df = ((total - week_avg) ** 2 / week_avg).sum(), len(total) - len(total) // 7
    trend = stats.linregress(np.arange(len(dates)), history[0, :, 0].sum(axis=0))
    facts = {"weekday_p": stats.chisquare(np.bincount(dates.day_of_week, weights=total)).pvalue,
             "spread": spread / spread_df, "spread_p": stats.chi2.sf(spread, spread_df), "trend_p": trend.pvalue,
             "drift_b": (trend.intercept + trend.slope * future).sum() * users.sum() / users[:, 0].sum(), "users": users.sum()}

    # ---- 3. Backtest: learn from weeks 9 to 12, predict weeks 13 to 16 -------------
    rng = np.random.default_rng(SEED)
    redrawn = resample_users(buyers, users, len(dates), rng)
    test, full_fit = np.arange(TRAIN, len(dates)), fit(history, users)
    ahead = expected(full_fit, users, future)
    in_test = {**simple_methods(total[:TRAIN], test),
               MODEL: expected(fit(history[..., :TRAIN], users), users, test)[CASE_A][0].sum(axis=0)}
    in_future = {**simple_methods(total, future), MODEL: ahead[CASE_A][0].sum(axis=0)}
    backtest = pd.DataFrame([{
        "method": name, "mae_per_night": np.abs(f - total[test]).mean(),
        "mape_pct": 100 * (np.abs(f - total[test]) / total[test]).mean(),
        "forecast_total": f.sum(), "actual_total": total[test].sum(),
        "total_error_pct": 100 * (f.sum() / total[test].sum() - 1),
        "next_28_nights": in_future[name].sum()} for name, f in in_test.items()]).round(2)
    test_sims = rng.poisson(expected(fit(redrawn[..., :TRAIN], users), users, test)[CASE_A]).sum(axis=(1, 2))
    facts["test_range"] = with_range(in_test[MODEL].sum(), test_sims)

    # ---- 4. Forecast: fitted on all 8 weeks, ranges = refits + chance noise --------
    refits = expected(fit(redrawn, users), users, future)
    facts["extra"] = with_range((ahead[CASE_A] - ahead[CASE_B]).sum(), (refits[CASE_A] - refits[CASE_B]).sum(axis=(1, 2)))
    nightly, weekly, by_city = [], [], []
    for case, bar in [(CASE_A, "today"), (CASE_B, "fee")]:
        sims = rng.poisson(refits[case])
        for city in cities + ["All"]:
            pick = [c for c, name in enumerate(cities) if city in (name, "All")]
            point, sim = ahead[case][0][pick].sum(axis=0), sims[:, pick].sum(axis=1)
            nightly += [[f"{d:%Y-%m-%d}", case, city, *with_range(point[i], sim[:, i])] for i, d in enumerate(future_dates)]
            r = with_range(point.sum(), sim.sum(axis=1))
            by_city.append([case, city, *r, *[round(v / bars.night_stores[city] / 28, 1) for v in (r[0], r[3], r[4])],
                            bars.loc[city, f"{bar}_before_refunds"], bars.loc[city, f"{bar}_after_refunds"]])
        for w in range(0, 28, 7):                             # point and sim now hold the 'All' rows
            r = with_range(point[w:w + 7].sum(), sim[:, w:w + 7].sum(axis=1))
            weekly.append([case, weeks[-1] + 1 + w // 7, f"{future_dates[w]:%Y-%m-%d}", *r, round(r[0] / bars.night_stores["All"] / 7, 1)])
    nightly = pd.DataFrame(nightly, columns=["order_date", "case", "city", *RANGES])
    weekly = pd.DataFrame(weekly, columns=["case", "week_no", "week_start", *RANGES, "per_store_night"])
    by_city = pd.DataFrame(by_city, columns=["case", "city", *RANGES, "per_store_night", "per_store_night_lo95",
                                             "per_store_night_hi95", "breakeven_before_refunds", "breakeven_after_refunds"])

    # ---- 5. Checks ------------------------------------------------------------------
    from_users = pd.crosstab([buyers.city, buyers.experiment_group], buyers.night).to_numpy().ravel()
    only_cities = by_city[by_city.city != "All"]
    add_up = [" and ".join(f"{v:,.0f}" for v in t.groupby("case").forecast.sum()) for t in (weekly, only_cities)]
    memo = con.execute("SELECT expected_orders_with_fee FROM fee_restored ORDER BY city").df().iloc[:, 0]
    checks = [
        ("night orders in the input (same as M2)", 29343, int(total.sum())),
        ("nights of history", 56, len(dates)),
        ("night, city and group counts that differ from the user-level data", 0,
         int((from_users != demand.night_orders.to_numpy()).sum())),
        ("latest week the backtest learns from", 12, int(weeks[:TRAIN].max())),
        ("forecast nights", "28 from 2026-11-23 to 2026-12-20",
         f"{nightly.order_date.nunique()} from {nightly.order_date.min()} to {nightly.order_date.max()}"),
        ("weekly forecasts and city forecasts give the same total, case A and B", *add_up),
        ("case B orders per store-night by city match sql/memo_evidence/05_fee_restored.sql",
         " ".join(map(str, memo)), " ".join(map(str, only_cities[only_cities.case == CASE_B].per_store_night))),
        ("break-even orders per store-night at today's mix (same as the memo)", 47.2, float(bars.today_before_refunds["All"])),
    ]
    for name, want, got in checks:
        print(f"[{'PASS' if want == got else 'FAIL'}] {name}: expected {m2.fmt(want)}, got {m2.fmt(got)}")

    # ---- 6. Write -------------------------------------------------------------------
    (OUT_DIR / "forecast").mkdir(parents=True, exist_ok=True)
    for name, table in [("nightly", nightly), ("weekly", weekly), ("by_city", by_city), ("backtest", backtest), ("history", past)]:
        table.to_csv(OUT_DIR / "forecast" / f"{name}.csv", index=False)
    pd.DataFrame([[*c, c[1] == c[2]] for c in checks], columns=["check_name", "expected", "actual", "passed"]
                 ).to_csv(OUT_DIR / "forecast_checks.csv", index=False)
    facts["a"], facts["k"] = full_fit[1][0] * users[:, 1].sum(), full_fit[2][0]
    diwali = dates.get_indexer(["2026-11-08", "2026-11-09"])
    facts["diwali"] = list(zip(total[diwali], expected(full_fit, users, diwali)[CASE_A][0].sum(axis=0)))
    write_report(weekly, by_city, backtest, facts)
    if any(want != got for _, want, got in checks):
        raise SystemExit("A forecast check failed; see outputs/forecast_checks.csv")
    print("All forecast checks passed. Wrote outputs/forecast.md.")


def write_report(weekly, by_city, backtest, x):
    """Every number and every either/or phrase below comes from the results."""
    a, b = [by_city[(by_city.case == c) & (by_city.city == "All")].iloc[0] for c in (CASE_A, CASE_B)]
    bar = a.breakeven_before_refunds
    model = backtest.set_index("method").loc[MODEL]
    best_night = backtest.loc[backtest.mae_per_night.idxmin()]
    best_total = backtest.loc[backtest.total_error_pct.abs().idxmin()]
    per_store = backtest.next_28_nights * a.per_store_night / a.forecast
    actual, (_, lo80, hi80, lo95, hi95) = model.actual_total, x["test_range"]
    gap, week_noise = abs(model.total_error_pct) - abs(best_total.total_error_pct), 100 / (actual / 4) ** 0.5
    size = lambda r: [f"{r.forecast:,.0f}", f"{r.lo80:,.0f} to {r.hi80:,.0f}", f"{r.lo95:,.0f} to {r.hi95:,.0f}", str(r.per_store_night)]  # noqa: E731

    def reach(case, col):
        rows = by_city[(by_city.case == case) & (by_city.city != "All") & (by_city.per_store_night >= by_city[col])]
        return ", ".join(f"{r.city} ({r.per_store_night} against {r[col]})" for _, r in rows.iterrows()) or "no city"

    if best_night.method == best_total.method == MODEL:
        verdict = "The fading model had the smallest error per night and on the total, so it is the one used."
    else:
        both = "" if best_night.method == best_total.method else f' per night and "{best_total.method}" on the total'
        verdict = (f'**The fading model did not win this test.** The smallest error came from "{best_night.method}"{both}: '
                   f"{best_night.mae_per_night:.1f} orders a night against the model's {model.mae_per_night:.1f}, and "
                   f"{best_total.total_error_pct:+.1f}% on the 4-week total against the model's {model.total_error_pct:+.1f}%. The model is still "
                   "used for the tables above, for one reason: it is the only method here that separates free users from paying "
                   "users, so it is the only one that can answer case B. For case A alone, the winner is a fair alternative.")
    diwali = " and ".join(f"{n:.0f} (expected {e:.0f})" for n, e in x["diwali"])
    stands_out = any(abs(n - e) > 2 * e ** 0.5 for n, e in x["diwali"])
    text = f"""# Night demand forecast: 23 Nov to 20 Dec 2026

**If the free offer carries on, expect about {a.per_store_night} orders per store-night over these 4 weeks (95% range {a.per_store_night_lo95} to {a.per_store_night_hi95}), {"still below" if a.per_store_night_hi95 < bar else "with the range reaching"} the break-even of {bar} before refunds.** That is {a.forecast:,.0f} night orders. If every user pays Rs 25 again, expect {b.per_store_night} per store-night ({b.per_store_night_lo95} to {b.per_store_night_hi95}), or {b.forecast:,.0f} orders; the break-even is then {b.breakeven_before_refunds}, because every order brings in the fee.

Built by `pipeline/run_forecast.py` and `sql/bonus/01_nightly_demand.sql`. Every night is in `outputs/forecast/nightly.csv`.

## By week

{m2.md_table(["Case", "Week", "Starts", "Orders", "80% range", "95% range", "Per store-night"],
             [[r.case, r.week_no, r.week_start, *size(r)] for _, r in weekly.iterrows()])}

## By city, all 4 weeks

{m2.md_table(["Case", "City", "Orders", "80% range", "95% range", "Per store-night", "Break-even before refunds", "Break-even, refunds in full"],
             [[r.case, r.city, *size(r), str(r.breakeven_before_refunds), str(r.breakeven_after_refunds)] for _, r in by_city.iterrows()])}

Cities that reach break-even before refunds: in case A, {reach(CASE_A, "breakeven_before_refunds")}; in case B, {reach(CASE_B, "breakeven_before_refunds")}. With refunds counted in full: in case A, {reach(CASE_A, "breakeven_after_refunds")}; in case B, {reach(CASE_B, "breakeven_after_refunds")}.

## Backtest: learn from weeks 9 to 12, predict weeks 13 to 16

{m2.md_table(["Method", "Error per night (MAE)", "MAPE", "4-week total", "Actual", "Error on total", "Its forecast for the next 28 nights"],
             [[r.method, f"{r.mae_per_night:.1f}", f"{r.mape_pct:.1f}%", f"{r.forecast_total:,.0f}", f"{r.actual_total:,.0f}",
               f"{r.total_error_pct:+.1f}%", f"{r.next_28_nights:,.0f}"] for _, r in backtest.iterrows()])}

{verdict}

- **Does the choice matter?** The four methods give {per_store.min():.1f} to {per_store.max():.1f} orders per store-night for the next 28 nights. {"All are below" if per_store.max() < bar else "Not all are below"} {bar}.
- **How much does this prove?** Not much. It is one test window with {TRAIN} nights to learn from. Chance alone typically moves a one-week total by about {week_noise:.1f}%, so the gap of {gap:.1f} points between the model and the best method is {"too small to settle which is better" if gap < 2 * week_noise else "large enough to matter"}.
- **Did the real total land in the range?** The real total, {actual:,.0f}, was {"inside" if lo80 <= actual <= hi80 else "outside"} the model's 80% range ({lo80:,.0f} to {hi80:,.0f}) and {"inside" if lo95 <= actual <= hi95 else "outside"} its 95% range ({lo95:,.0f} to {hi95:,.0f}).

## How it works

1. **Flat base.** The control group always paid Rs 25. Its night orders per user, city by city, are applied to every user. Its nightly orders show {"no clear trend" if x["trend_p"] > 0.05 else "a trend, which a flat base ignores"} (p = {x["trend_p"]:.2f}).
2. **Fading extra.** Free delivery added about {x["a"]:.0f} orders a night at launch, and that extra shrinks by about {100 * (1 - np.exp(-x["k"])):.0f}% a week. About {x["extra"][0]:,.0f} extra orders are left for the 4 weeks together (95% range {x["extra"][3]:,.0f} to {x["extra"][4]:,.0f}).
3. **Weekdays.** A chi-square test finds {"no clear weekday pattern, so no weekday factor is used" if x["weekday_p"] > 0.05 else "a weekday pattern, which this model leaves out"} (p = {x["weekday_p"]:.2f}).
4. **Ranges.** The users are redrawn at random {DRAWS:,} times and the model is refitted each time. Chance noise is then added to every night. Real nights vary {x["spread"]:.2f} times as much as pure chance (Poisson) would give, {"which is not a clear difference" if x["spread_p"] > 0.05 else "so the ranges are too narrow"} (p = {x["spread_p"]:.2f}).

## What it cannot know

- **Season and festivals.** The data covers 8 weeks, too short to show a yearly pattern. Diwali (8 Nov 2026) falls inside it and is not modelled separately. The nights just before and just after it (8 and 9 Nov, midnight to 4 AM) had {diwali} orders, so they {"stand out" if stands_out else "do not stand out"}.
- **A slow drift.** The ranges assume the base stays flat. If the small drift in the control group were real and went on, case B would be about {x["drift_b"]:,.0f} orders, not {b.forecast:,.0f}.
- **What free users do when the fee returns.** Case B assumes they then order like the control group. The data cannot test that.
- **Changes in the business.** Stores, prices, costs and the {x["users"]:,} users are taken as unchanged. New users are not counted.
"""
    (OUT_DIR / "forecast.md").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
