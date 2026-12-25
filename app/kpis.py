"""KPI maths for the dashboard, kept apart from the screen code so tests can import it.

Every number is computed from data/clean/order_econ.parquet, the table that
sql/m2_unit_economics/ builds, so with no filter the dashboard shows exactly what
outputs/answers.md shows. Filters only cut rows; they never change a formula.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "outputs"

BANDS = ["night 00-04", "early 06-10", "midday 10-16", "evening 16-22", "late 22-24"]


def load():
    """Delivered orders since launch (with experiment group) and the Q1 total."""
    econ = pd.read_parquet(CLEAN / "order_econ.parquet")
    groups = pd.read_parquet(CLEAN / "experiment_assignment.parquet")[["customer_id", "experiment_group"]]
    econ = econ.merge(groups, on="customer_id", how="left")
    status = pd.read_parquet(CLEAN / "orders_clean.parquet", columns=["status"])
    delivered_all_weeks = int((status["status"] == "DELIVERED").sum())
    return econ, delivered_all_weeks


def apply_filters(df, cities=None, bands=None, weeks=None, groups=None):
    """Keep only rows that match every filter that is set (None = no filter)."""
    mask = pd.Series(True, index=df.index)
    if cities:
        mask &= df["city"].isin(cities)
    if bands:
        mask &= df["hour_band"].isin(bands)
    if weeks:
        mask &= df["week_no"].between(weeks[0], weeks[1])
    if groups:
        mask &= df["experiment_group"].isin(groups)
    return df[mask]


def kpis(df):
    """The headline numbers for a set of delivered orders."""
    n = len(df)
    if n == 0:
        return None
    night = df[df["is_night"]]
    per_customer = night.groupby("customer_id").size()
    return {
        "orders": n,
        "gmv": df["gmv"].sum(),
        "net_gmv": (df["gmv"] - df["refund_amount"]).sum(),
        "aov": df["gmv"].mean(),
        "margin_per_order": df["margin_before_refund"].mean(),            # Q6 definition
        "margin_per_order_after_refunds": df["margin_after_refund"].mean(),
        "total_margin_after_refunds": df["margin_after_refund"].sum(),
        "on_time_pct": 100 * df["on_time"].mean(),
        "refund_rate_pct": 100 * df["refund_amount"].sum() / df["gmv"].sum(),
        "night_share_pct": 100 * df["is_night"].mean(),
        "night_customers": len(per_customer),
        "night_repeat_rate_pct": (100 * (per_customer >= 2).mean()) if len(per_customer) else None,
    }


def night_vs_day(df):
    """KPIs side by side for night and day orders."""
    rows = {}
    for label, part in (("night", df[df["is_night"]]), ("day", df[~df["is_night"]])):
        rows[label] = kpis(part)
    return rows


def group_table(df, by):
    """Drill-down: one row per value of `by` (city, store, week, hour band, date)."""
    g = df.groupby(by)
    out = g.agg(orders=("order_id", "count"),
                gmv=("gmv", "sum"),
                aov=("gmv", "mean"),
                margin_per_order=("margin_before_refund", "mean"),
                margin_per_order_after_refunds=("margin_after_refund", "mean"),
                total_margin_after_refunds=("margin_after_refund", "sum"),
                on_time_pct=("on_time", lambda s: 100 * s.mean()),
                refunded=("refund_amount", "sum"))
    return out.round(2).reset_index()
