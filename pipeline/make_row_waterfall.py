"""Raw-to-clean row waterfall: how 340,249 raw rows become 316,981 delivered orders.

Reads outputs/dq_log.csv (written by run_m1.py) and data/clean/orders_clean.parquet.
Writes outputs/row_waterfall.svg (plain SVG, no plotting library) and
outputs/row_waterfall.md (the same numbers as a table).
Run from the repo root after run_m1.py:  python pipeline/make_row_waterfall.py
"""

import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
AXIS_MIN = 300_000          # bars start here so the small drops are visible


def main():
    log = {r["step"]: r for r in csv.DictReader(open(OUT / "dq_log.csv", encoding="utf-8"))}
    raw = int(log["00"]["rows_after"])
    dup = int(log["03"]["rows_removed"])
    test = int(log["04"]["rows_removed"])
    refund = int(log["05"]["rows_removed"])
    cancelled = duckdb.connect().execute(
        f"SELECT count(*) FROM read_parquet('{(ROOT / 'data/clean/orders_clean.parquet').as_posix()}') "
        "WHERE status = 'CANCELLED'").fetchone()[0]
    after_refunds = raw - dup - test - refund
    delivered = after_refunds - cancelled

    # (label, value, kind): kind is total (a full bar) or drop (a floating bar)
    steps = [("Raw rows", raw, "total"), ("Duplicates", dup, "drop"), ("Test orders", test, "drop"),
             ("Refund rows", refund, "drop"), ("Orders after cleaning", after_refunds, "total"),
             ("Cancelled", cancelled, "drop"), ("Delivered orders", delivered, "total")]

    w, h, left, top, bottom = 900, 420, 70, 40, 90
    bar_w = (w - left - 20) / len(steps) * 0.62
    gap = (w - left - 20) / len(steps)
    scale = (h - top - bottom) / (raw * 1.01 - AXIS_MIN)
    y = lambda v: h - bottom - (v - AXIS_MIN) * scale      # noqa: E731

    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           'font-family="Segoe UI, Arial, sans-serif" font-size="13">',
           f'<rect width="{w}" height="{h}" fill="white"/>',
           f'<text x="{left}" y="24" font-size="16" font-weight="bold">From raw rows to delivered orders</text>']
    running = raw
    rows_md = []
    for i, (label, v, kind) in enumerate(steps):
        x = left + i * gap + (gap - bar_w) / 2
        if kind == "total":
            top_v, bot_v, colour, shown = v, AXIS_MIN, "#2b6cb0", f"{v:,}"
            running = v
        else:
            top_v, bot_v, colour, shown = running, running - v, "#c53030", f"-{v:,}"
            running -= v
        y1, y2 = y(top_v), y(bot_v)
        svg.append(f'<rect x="{x:.1f}" y="{y1:.1f}" width="{bar_w:.1f}" height="{max(y2 - y1, 2):.1f}" fill="{colour}"/>')
        svg.append(f'<text x="{x + bar_w / 2:.1f}" y="{y1 - 6:.1f}" text-anchor="middle" font-weight="bold">{shown}</text>')
        svg.append(f'<text x="{x + bar_w / 2:.1f}" y="{h - bottom + 20}" text-anchor="middle">{label}</text>')
        rows_md.append((label, shown, f"{running:,}"))
    svg.append(f'<text x="{left}" y="{h - 12}" fill="#555">Bars start at {AXIS_MIN:,} rows so the small drops are visible.</text>')
    svg.append("</svg>")
    (OUT / "row_waterfall.svg").write_text("\n".join(svg), encoding="utf-8")

    lines = ["| Step | Rows | Running total |", "|---|---:|---:|"]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in rows_md]
    (OUT / "row_waterfall.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert delivered == 316_981, delivered          # same number as Q1
    print(f"Wrote outputs/row_waterfall.svg and .md ({raw:,} raw rows to {delivered:,} delivered orders).")


if __name__ == "__main__":
    main()
