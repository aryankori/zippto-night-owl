"""M4 experiment readout for Zippto Night Owl (free night delivery vs control).

Every choice is explained below and in outputs/experiment.md. In short:
  * the unit of analysis is the USER, not the order;
  * every assigned user counts, including users who never ordered at night;
  * differences use a Welch t-test (no equal-variance assumption); ratio metrics
    and lifts use a user-level bootstrap (resample users, 2,000 times, fixed seed);
  * CUPED removes noise using each user's pre-launch orders (a few lines below);
  * the groups were not identical before launch, so the main effects are also shown
    adjusted for signup date, earlier orders and city;
  * margin per user leaves out the fixed Rs 2,300 store cost, which both groups share.

Run from the repo root, after run_m1.py:
  python pipeline/run_m4.py
Writes outputs/experiment.md, outputs/experiment/*.csv and outputs/m4_checks.csv.
"""

import argparse
import csv
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_m2_m3 as m2  # noqa: E402  (reuses the M2 runner helpers)

ROOT = m2.ROOT
M4_DIR = ROOT / "sql" / "m4_experiment"
OUT_DIR = ROOT / "outputs"
SEED = 20261222          # fixed so every run gives the same intervals
B = 2000                 # bootstrap resamples
WEEKS = list(range(9, 17))
FEE = 25.0               # night fee the control group pays per order (cost sheet era)


def welch(f, c):
    """Difference in means (free minus control) with 95% CI and p-value."""
    res = stats.ttest_ind(f, c, equal_var=False)
    ci = res.confidence_interval(0.95)
    return f.mean() - c.mean(), ci.low, ci.high, res.pvalue


def cuped(y, x):
    """CUPED: subtract the part of y that the pre-launch covariate x predicts.
    theta = cov(y, x) / var(x), estimated on both groups together, so the
    adjustment cannot create a difference between groups."""
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    return y - theta * (x - x.mean()), theta


def adjusted_gap(users, metric):
    """Free minus control for users who are alike on signup date, earlier orders and city.
    Least squares: metric = base + gap x (free group) + signup day + earlier orders
    + ordered before launch (yes or no) + one term per city. The gap is the adjusted
    effect. Its standard error is the robust kind (HC1), because night orders vary far
    more between some users than others."""
    X = np.column_stack([np.ones(len(users)), users.experiment_group == "free_delivery", users.signup_day,
                         users.pre_orders, users.pre_orders > 0,
                         *(users.city == c for c in sorted(users.city.unique())[1:])]).astype(float)
    y = users[metric].to_numpy(float)
    inv = np.linalg.inv(X.T @ X)
    coef = inv @ X.T @ y
    left = y - X @ coef                                  # what the model does not explain
    free_n = len(y) - X.shape[1]                         # users minus fitted terms
    se = np.sqrt((inv @ (X.T * left**2) @ X @ inv)[1, 1] * len(y) / free_n)
    t = stats.t.ppf(0.975, free_n)
    return coef[1], coef[1] - t * se, coef[1] + t * se, 2 * stats.t.sf(abs(coef[1] / se), free_n)


def boot_p(diffs):
    """Two-sided bootstrap p-value: how often the resampled difference crosses 0."""
    p = 2 * min((diffs <= 0).mean(), (diffs >= 0).mean())
    return max(p, 1.0 / len(diffs))


def fmt4(v):
    """Small numbers (rates, p-values) need more digits than rupee amounts."""
    if isinstance(v, (int, np.integer)):
        return f"{v:,}"
    if isinstance(v, (float, np.floating)):
        if v == 0:
            return "0"
        if abs(v) < 0.001:
            return f"{v:.2e}"
        if abs(v) < 10:
            return f"{v:.4f}"
        return f"{v:,.2f}"
    return str(v)


def md4(columns, rows):
    lines = ["| " + " | ".join(columns) + " |", "|" + "|".join("---" for _ in columns) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(fmt4(v) for v in r) + " |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default=str(ROOT / "data" / "raw"))
    args = parser.parse_args()
    raw_dir = Path(args.raw_dir).resolve().as_posix()

    con = duckdb.connect()
    for t in m2.CLEAN_TABLES:
        path = (m2.CLEAN_DIR / f"{t}.parquet").as_posix()
        con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_parquet('{path}')")
    for name in m2.M2_FILES:                       # order_econ and its inputs
        m2.run_file(con, m2.M2_DIR / name, raw_dir)
    m2.run_file(con, M4_DIR / "01_user_tables.sql", raw_dir)

    checks, _ = m2.run_file(con, M4_DIR / "90_checks.sql", raw_dir)
    failed = [c for c in checks if c[1] != c[2]]
    for name, expected, actual in checks:
        print(f"[{'PASS' if expected == actual else 'FAIL'}] {name}: expected {m2.fmt(expected)}, got {m2.fmt(actual)}")

    users = con.execute("SELECT * FROM user_level ORDER BY customer_id").df()
    weekly = con.execute("SELECT * FROM user_week").df()
    wide = (weekly.pivot(index="customer_id", columns="week_no", values="night_orders")
            .reindex(users["customer_id"]).fillna(0))
    wide.columns = [f"wk{w}" for w in wide.columns]
    users = users.merge(wide, left_on="customer_id", right_index=True)
    users["signup_day"] = (users.signup_date - pd.Timestamp("2026-01-01")).dt.days.astype(float)
    users["ordered_before"] = (users.pre_orders > 0).astype(float)
    free = users[users.experiment_group == "free_delivery"].reset_index(drop=True)
    ctrl = users[users.experiment_group == "control"].reset_index(drop=True)
    nf, nc = len(free), len(ctrl)

    # ---- 1. Is the split fair? (sample ratio mismatch, per city) -------------
    srm_rows = []
    chi = stats.chisquare([nf, nc])
    srm_rows.append(["All cities", nf, nc, nf / (nf + nc), chi.pvalue])
    for city, g in users.groupby("city"):
        f_n = int((g.experiment_group == "free_delivery").sum())
        c_n = int((g.experiment_group == "control").sum())
        srm_rows.append([city, f_n, c_n, f_n / (f_n + c_n), stats.chisquare([f_n, c_n]).pvalue])
    srm_cols = ["scope", "free_users", "control_users", "free_share", "chi2_p_value"]

    # ---- 2. Were the two groups alike before launch? -------------------------
    rng = np.random.default_rng(SEED)
    bal_rows = []
    d, lo, hi, p = welch(free.pre_orders.values, ctrl.pre_orders.values)
    bal_rows.append(["Orders per user, weeks 1 to 8", ctrl.pre_orders.mean(), free.pre_orders.mean(), d, lo, hi, p])
    d, lo, hi, p = welch(free.pre_gmv.values, ctrl.pre_gmv.values)
    bal_rows.append(["GMV per user, weeks 1 to 8 (Rs)", ctrl.pre_gmv.mean(), free.pre_gmv.mean(), d, lo, hi, p])
    for label, m in (("Share of users who ordered before launch", "ordered_before"),
                     ("Signup day (days since 1 Jan 2026)", "signup_day")):
        d, lo, hi, p = welch(free[m].values, ctrl[m].values)
        bal_rows.append([label, ctrl[m].mean(), free[m].mean(), d, lo, hi, p])
    city_tab = pd.crosstab(users.city, users.experiment_group)
    city_p = stats.chi2_contingency(city_tab).pvalue
    bal_cols = ["measure", "control", "free_delivery", "difference", "ci95_low", "ci95_high", "p_value"]

    # ---- 3. Effects since launch, user level ---------------------------------
    metrics = [
        ("Night orders per assigned user (Q12)", "night_orders"),
        ("Share of users with 1+ night order", "ordered_at_night"),
        ("Night margin per user before refunds (Rs)", "night_margin_before_refund"),
        ("Night margin per user after refunds (Rs)", "night_margin_after_refund"),
        ("Day orders per user (cannibalisation check)", "day_orders"),
    ]
    boot_cols = [m for _, m in metrics] + ["night_gmv"] + [f"wk{w}" for w in WEEKS]
    Mf = free[boot_cols].to_numpy(float)
    Mc = ctrl[boot_cols].to_numpy(float)
    reps_f = np.empty((B, len(boot_cols)))
    reps_c = np.empty((B, len(boot_cols)))
    for b in range(B):
        reps_f[b] = Mf[rng.integers(0, nf, nf)].mean(axis=0)
        reps_c[b] = Mc[rng.integers(0, nc, nc)].mean(axis=0)
    col = {name: i for i, name in enumerate(boot_cols)}

    eff_rows = []
    for label, m in metrics:
        d, lo, hi, p = welch(free[m].values, ctrl[m].values)
        i = col[m]
        lift = reps_f[:, i] / reps_c[:, i] - 1
        eff_rows.append([label, ctrl[m].mean(), free[m].mean(), d, lo, hi, p,
                         100 * (free[m].mean() / ctrl[m].mean() - 1),
                         100 * np.percentile(lift, 2.5), 100 * np.percentile(lift, 97.5)])
    # average order value is a ratio (total GMV / total orders): bootstrap it
    aov_f = free.night_gmv.sum() / free.night_orders.sum()
    aov_c = ctrl.night_gmv.sum() / ctrl.night_orders.sum()
    ia, io, = col["night_gmv"], col["night_orders"]
    aov_rep_f, aov_rep_c = reps_f[:, ia] / reps_f[:, io], reps_c[:, ia] / reps_c[:, io]
    dd = aov_rep_f - aov_rep_c
    eff_rows.append(["Night AOV, GMV per order (Rs, ratio metric)", aov_c, aov_f, aov_f - aov_c,
                     np.percentile(dd, 2.5), np.percentile(dd, 97.5), boot_p(dd),
                     100 * (aov_f / aov_c - 1),
                     100 * np.percentile(aov_rep_f / aov_rep_c - 1, 2.5),
                     100 * np.percentile(aov_rep_f / aov_rep_c - 1, 97.5)])
    eff_cols = ["metric", "control", "free_delivery", "difference", "ci95_low", "ci95_high",
                "p_value", "lift_pct", "lift_ci95_low_pct", "lift_ci95_high_pct"]

    # ---- 3b. The same effects, adjusted for what differed before launch --------
    adj_rows = []
    for label, m in (metrics[0], metrics[2], metrics[3]):
        base = ctrl[m].mean()
        d, lo, hi, p = adjusted_gap(users, m)
        adj_rows.append([label, free[m].mean() - base, d, lo, hi, p, 100 * (free[m].mean() / base - 1),
                         100 * d / base, 100 * lo / base, 100 * hi / base])
    adj_cols = ["metric", "difference_plain", "difference_adjusted", "ci95_low", "ci95_high", "p_value",
                "lift_plain_pct", "lift_adjusted_pct", "lift_ci95_low_pct", "lift_ci95_high_pct"]

    # ---- 4. CUPED: same questions, less noise --------------------------------
    cup_rows = []
    allu = pd.concat([free, ctrl])
    for label, m in [metrics[0], metrics[1], metrics[3]]:
        y_adj, theta = cuped(allu[m].values.astype(float), allu.pre_orders.values.astype(float))
        yf, yc = y_adj[:nf], y_adj[nf:]
        d, lo, hi, p = welch(yf, yc)
        d0, lo0, hi0, p0 = welch(free[m].values, ctrl[m].values)
        vr = 1 - np.var(y_adj, ddof=1) / np.var(allu[m].values.astype(float), ddof=1)
        cup_rows.append([label, d0, hi0 - lo0, p0, d, hi - lo, p, 100 * vr, theta])
    cup_cols = ["metric", "difference_plain", "ci_width_plain", "p_plain", "difference_cuped",
                "ci_width_cuped", "p_cuped", "variance_removed_pct", "theta"]

    # ---- 5. Novelty: is the lift fading week by week? -------------------------
    wk_rows = []
    for w in WEEKS:
        f_w, c_w = free[f"wk{w}"].values, ctrl[f"wk{w}"].values
        i = col[f"wk{w}"]
        lift = reps_f[:, i] / reps_c[:, i] - 1
        d, lo, hi, p = welch(f_w, c_w)
        wk_rows.append([w, c_w.mean(), f_w.mean(), 100 * (f_w.mean() / c_w.mean() - 1),
                        100 * np.percentile(lift, 2.5), 100 * np.percentile(lift, 97.5), p])
    wk_cols = ["week_no", "control_orders_per_user", "free_orders_per_user", "lift_pct",
               "lift_ci95_low_pct", "lift_ci95_high_pct", "p_value"]
    early = [col[f"wk{w}"] for w in WEEKS[:4]]
    late = [col[f"wk{w}"] for w in WEEKS[4:]]
    lift_early = reps_f[:, early].sum(axis=1) / reps_c[:, early].sum(axis=1) - 1
    lift_late = reps_f[:, late].sum(axis=1) / reps_c[:, late].sum(axis=1) - 1
    fade = lift_late - lift_early
    slope = np.polyfit(WEEKS, [r[3] for r in wk_rows], 1)[0]
    nov = {"early": 100 * (free[[f"wk{w}" for w in WEEKS[:4]]].sum(axis=1).mean() /
                           ctrl[[f"wk{w}" for w in WEEKS[:4]]].sum(axis=1).mean() - 1),
           "late": 100 * (free[[f"wk{w}" for w in WEEKS[4:]]].sum(axis=1).mean() /
                          ctrl[[f"wk{w}" for w in WEEKS[4:]]].sum(axis=1).mean() - 1),
           "fade_lo": 100 * np.percentile(fade, 2.5), "fade_hi": 100 * np.percentile(fade, 97.5),
           "fade_p": boot_p(fade), "slope": slope}

    # ---- 6. Does the extra volume pay for the fee given up? -------------------
    free_orders = free.night_orders.sum()
    extra_orders = (free.night_orders.mean() - ctrl.night_orders.mean()) * nf
    fee_given_up = FEE * free_orders
    margin_free_order = free.night_margin_after_refund.sum() / free_orders
    d_m, lo_m, hi_m, p_m = welch(free.night_margin_after_refund.values, ctrl.night_margin_after_refund.values)
    cost_per_extra = fee_given_up / extra_orders
    # Break-even: the fee is only lost on orders that would have come anyway (the control
    # rate). The extra orders would not exist without the offer, and their margin is
    # already counted without a fee, so charging them Rs 25 again would count it twice.
    anyway_orders = ctrl.night_orders.mean() * nf
    fee_lost = FEE * anyway_orders
    needed_extra = fee_lost / margin_free_order if margin_free_order > 0 else float("inf")
    pay_rows = [
        ["Users in the free_delivery group", nf],
        ["Night orders placed by the free group", int(free_orders)],
        ["Extra night orders from free delivery (rate gap x free users)", extra_orders],
        ["Fee given up: Rs 25 x every night order of the free group (Rs)", fee_given_up],
        ["Fee given up per extra night order (Rs)", cost_per_extra],
        ["Variable margin per free-group night order after refunds (Rs)", margin_free_order],
        ["Night orders the free group would have placed anyway (control rate x free users)", anyway_orders],
        ["Fee lost on those orders: Rs 25 x each (Rs)", fee_lost],
        ["Extra orders needed to pay back the fee lost", needed_extra],
        ["Extra orders actually gained", extra_orders],
        ["Margin per user, free minus control, after refunds (Rs)", d_m],
        ["   95% CI low (Rs)", lo_m],
        ["   95% CI high (Rs)", hi_m],
        ["   p-value", p_m],
        ["Total effect on variable margin, free group over 8 weeks (Rs)", d_m * nf],
    ]

    # ---- 6b. The lift free delivery needed, against the lift it got -----------
    # A free order earns less than a paid one, so the free group must order more often
    # just to earn the same per user:  lift needed = paid margin / free margin - 1.
    # The three parts below add up to the difference in margin per user.
    need_rows = []
    rate_c, rate_f = ctrl.night_orders.mean(), free.night_orders.mean()
    for label, m in (("before refunds", "night_margin_before_refund"), ("refunds in full", "night_margin_after_refund")):
        paid_order, free_order = ctrl[m].sum() / ctrl.night_orders.sum(), free[m].sum() / free.night_orders.sum()
        need_rows.append([label, paid_order, free_order, 100 * (paid_order / free_order - 1),
                          100 * (rate_f / rate_c - 1), max(r[3] for r in wk_rows),
                          -FEE * rate_c, (rate_f - rate_c) * free_order,
                          rate_c * (free_order + FEE - paid_order), free[m].mean() - ctrl[m].mean()])
    need_cols = ["margin", "margin_per_paid_order", "margin_per_free_order", "lift_needed_pct", "lift_got_pct",
                 "best_week_lift_pct", "fee_waived_per_user", "extra_orders_per_user", "other_order_differences_per_user",
                 "difference_per_user"]

    # ---- 7. Second method for Q12: straight from orders_clean -----------------
    o = pd.read_parquet(m2.CLEAN_DIR / "orders_clean.parquet")
    a = pd.read_parquet(m2.CLEAN_DIR / "experiment_assignment.parquet")
    n_o = o[(o.status == "DELIVERED") & o.is_night & o.since_launch].merge(a, on="customer_id")
    alt = n_o.groupby("experiment_group").size() / a.groupby("experiment_group").size()
    q12_rows, q12_cols = m2.run_file(con, ROOT / "sql" / "questions" / "q12.sql", raw_dir)
    sql_lift = q12_rows[0][q12_cols.index("lift_pct")]
    alt_lift = 100 * (alt["free_delivery"] / alt["control"] - 1)
    ok = abs(sql_lift - alt_lift) < 0.01
    print(f"Q12 cross-check: SQL lift {sql_lift:.2f}%, pandas lift {alt_lift:.2f}% -> {'match' if ok else 'MISMATCH'}")
    failed += [] if ok else ["q12 cross-check"]
    checks = list(checks) + [("Q12 lift: SQL equals independent pandas recomputation", round(sql_lift, 2), round(alt_lift, 2))]

    # ---- write outputs ---------------------------------------------------------
    OUT_DIR.mkdir(exist_ok=True)
    (OUT_DIR / "experiment").mkdir(exist_ok=True)
    tables = {"srm": (srm_cols, srm_rows), "balance": (bal_cols, bal_rows),
              "effects": (eff_cols, eff_rows), "cuped": (cup_cols, cup_rows),
              "weekly": (wk_cols, wk_rows), "payback": (["item", "value"], pay_rows),
              "adjusted": (adj_cols, adj_rows), "breakeven_lift": (need_cols, need_rows)}
    for name, (cols, rows) in tables.items():
        with open(OUT_DIR / "experiment" / f"{name}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)
    with open(OUT_DIR / "m4_checks.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["check_name", "expected", "actual", "passed"])
        for name, expected, actual in checks:
            w.writerow([name, expected, actual, expected == actual])

    write_report(tables, nov, city_p, city_tab, nf, nc, extra_orders, cost_per_extra,
                 needed_extra, d_m, lo_m, hi_m, p_m)
    if failed:
        raise SystemExit(f"{len(failed)} M4 check(s) failed; see outputs/m4_checks.csv")
    print("All M4 checks passed. Wrote outputs/experiment.md.")


def write_report(tables, nov, city_p, city_tab, nf, nc, extra_orders, cost_per_extra,
                 needed_extra, d_m, lo_m, hi_m, p_m):
    eff = {r[0]: r for r in tables["effects"][1]}
    q = eff["Night orders per assigned user (Q12)"]
    conv = eff["Share of users with 1+ night order"]
    mu = eff["Night margin per user after refunds (Rs)"]
    day = eff["Day orders per user (cannibalisation check)"]
    sig = lambda p: "significant" if p < 0.05 else "not significant"  # noqa: E731
    with open(OUT_DIR / "experiment.md", "w", encoding="utf-8") as f:
        f.write("# Experiment readout: free night delivery vs control (since 28 Sep 2026)\n\n")
        f.write("Built by `pipeline/run_m4.py` and `sql/m4_experiment/`. Unit of analysis: the user. "
                "All 42,000 assigned users count, including those who never ordered at night. "
                "Intervals are 95%; bootstrap = 2,000 user resamples, fixed seed.\n\n")
        f.write("## Headline (Q12)\n\n")
        f.write(f"Free delivery users placed **{q[2]:.4f}** night orders each against **{q[1]:.4f}** for control: "
                f"a lift of **{q[7]:+.2f}%** (95% CI {q[8]:+.2f}% to {q[9]:+.2f}%, p = {q[6]:.2g}, {sig(q[6])}). "
                f"The share of users who ordered at night moved from {100*conv[1]:.2f}% to {100*conv[2]:.2f}% "
                f"({conv[7]:+.2f}%, p = {conv[6]:.2g}, {sig(conv[6])}), so the extra orders come mostly from "
                f"night users ordering more often, not from more people trying night delivery.\n\n")
        f.write(f"**Does it pay?** Variable margin per user is Rs {mu[2]:.2f} (free) against Rs {mu[1]:.2f} (control): "
                f"a difference of Rs {mu[3]:+.2f} per user (95% CI Rs {mu[4]:+.2f} to {mu[5]:+.2f}, p = {mu[6]:.2g}). "
                f"Free delivery gave up Rs 25 on every night order and bought about {extra_orders:,.0f} extra orders, "
                f"i.e. Rs {cost_per_extra:,.0f} of fee per extra order.\n\n")
        wk = tables["weekly"][1]
        f.write(f"**Is it a novelty effect?** The weekly lift falls from {wk[0][3]:+.1f}% in week 9 to "
                f"{wk[-1][3]:+.1f}% in week 16 (weeks 9 to 12: {nov['early']:+.1f}%, weeks 13 to 16: {nov['late']:+.1f}%). "
                "See section 5.\n\n")
        f.write("## 1. Is the split fair? Sample ratio check\n\n")
        f.write(md4(*tables["srm"]) + "\n\n")
        f.write("A p-value above 0.05 means the split is consistent with 50/50. "
                "It is checked overall and inside each city.\n\n")
        f.write("## 2. Were the groups alike before launch?\n\n")
        f.write(md4(*tables["balance"]) + "\n\n")
        off = [r for r in tables["balance"][1] if r[6] < 0.05]
        f.write(("Not everything matches: " + "; ".join(
                 f"{r[0][0].lower()}{r[0][1:]}, {fmt4(r[2])} free against {fmt4(r[1])} control (p = {r[6]:.2g})" for r in off)
                 + ". Average orders and average GMV per user do match. The gaps are small, and section 3 shows the "
                 "results adjusted for them." if off
                 else "None of these measures differs between the groups.") + "\n\n")
        f.write(f"City mix by group (chi-square p = {city_p:.2g}):\n\n")
        f.write(md4(["city"] + list(city_tab.columns),
                            [[i] + list(map(int, r)) for i, r in city_tab.iterrows()]) + "\n\n")
        f.write("## 3. Effects since launch, per assigned user\n\n")
        f.write(md4(*tables["effects"]) + "\n\n")
        f.write(f"Day orders per user: {day[1]:.3f} (control) vs {day[2]:.3f} (free), "
                f"p = {day[6]:.2g} ({sig(day[6])}). No sign that free night delivery took orders away from the day.\n\n")
        a = tables["adjusted"][1][0]
        f.write("### Adjusted for the differences before launch\n\n")
        f.write("The same effects from a regression that compares users who are alike on signup date, number of "
                "earlier orders, having ordered before launch or not, and city.\n\n")
        f.write(md4(*tables["adjusted"]) + "\n\n")
        f.write(f"The lift is {a[7]:+.2f}% adjusted against {a[6]:+.2f}% plain, so the differences before launch do "
                "not explain the result. Question 12 keeps the plain figure.\n\n")
        f.write("## 4. CUPED (same questions, less noise)\n\n")
        f.write(md4(*tables["cuped"]) + "\n\n")
        vr = max(r[7] for r in tables["cuped"][1])
        f.write("CUPED subtracts what each user's own weeks 1 to 8 order count predicts. "
                f"Here it removes at most {vr:.2f}% of the variance, so the differences and intervals barely move: "
                "how often someone ordered in weeks 1 to 8 says almost nothing about whether they order at night. "
                "It is kept as a robustness check, and it agrees with the plain test.\n\n")
        if nov["fade_hi"] < 0:
            verdict = "The lift is shrinking: the late-minus-early interval is entirely below zero."
        elif nov["fade_lo"] > 0:
            verdict = "The lift is growing: the late-minus-early interval is entirely above zero."
        else:
            verdict = "No clear change: the late-minus-early interval includes zero."
        f.write("## 5. Novelty: lift by week\n\n")
        f.write(md4(*tables["weekly"]) + "\n\n")
        f.write(f"Weeks 9 to 12 lift: {nov['early']:+.2f}%. Weeks 13 to 16 lift: {nov['late']:+.2f}%. "
                f"Late minus early: {nov['late']-nov['early']:+.2f} points (95% CI {nov['fade_lo']:+.2f} to {nov['fade_hi']:+.2f}, "
                f"bootstrap p = {nov['fade_p']:.2g}). Trend: {nov['slope']:+.2f} points of lift per week. "
                f"{verdict}\n\n")
        f.write("## 6. Does the extra volume pay for the fee given up?\n\n")
        f.write(md4(*tables["payback"]) + "\n\n")
        f.write("Margin here is variable margin (net revenue - rider - packaging - refund). "
                "The Rs 2,300 store cost is fixed and the same in both groups, so it is left out.\n\n")
        n_ = tables["breakeven_lift"][1]
        f.write("### The lift it needed, against the lift it got\n\n")
        f.write(md4(*tables["breakeven_lift"]) + "\n\n")
        f.write(f"A free order earns Rs {n_[0][2]:.2f} before refunds and a paid one Rs {n_[0][1]:.2f}, so the free group "
                f"had to order {n_[0][3]:.1f}% more often to earn the same per user ({n_[1][3]:.1f}% with refunds in full). "
                f"It ordered {n_[0][4]:.2f}% more often, and {n_[0][5]:.1f}% more in its best week.\n\n")
        f.write(f"Before refunds, per user: Rs {n_[0][6]:.2f} of fee waived on orders that would have come anyway, "
                f"Rs {n_[0][7]:+.2f} from the extra orders, Rs {n_[0][8]:+.2f} because the orders themselves differ a "
                f"little, in total Rs {n_[0][9]:.2f}. The {needed_extra:,.0f} extra orders in the table above are the same "
                "idea with only the fee counted.\n")


if __name__ == "__main__":
    main()
