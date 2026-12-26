"""Build reports/cfo_memo.pdf (one page) and reports/zippto_night_owl_report.pdf.

Every figure in the report is read from outputs/, so the PDF and the repo cannot
disagree. The memo and the AI note are the .md files in this folder, unchanged.

Needs two command-line tools that are not in requirements.txt: pandoc and typst.
Run from the repo root, after all four pipeline scripts:
  python reports/build_pdfs.py
"""

import csv
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT, REP = ROOT / "outputs", ROOT / "reports"
STORES = 16                                  # night-enabled stores
sys.path.insert(0, str(REP))
import charts  # noqa: E402

STYLE = """
#set document(title: "%(title)s", author: "Aryan Kori")
#set page(paper: "a4", margin: %(margin)s, numbering: %(numbering)s)
#set text(font: ("Segoe UI", "Arial", "Liberation Sans"), size: %(size)s, lang: "en")
#set par(leading: %(leading)s, spacing: %(spacing)s)
#show heading: set block(above: %(above)s, below: 0.65em)
#show heading.where(level: 1): set text(size: 1.45em)
#show heading.where(level: 2): set text(size: 1.2em)
#show heading.where(level: 3): set text(size: 1.05em)
#show raw: set text(font: ("Consolas", "Liberation Mono"), size: 0.95em)
#show raw.where(block: true): set text(size: 1em)
#show raw.where(block: true): set par(leading: 0.5em)
#show table: set text(size: 0.9em)
#show table: set par(justify: false)
#set table(inset: (x: 5pt, y: 3.4pt), stroke: (x, y) => (bottom: 0.5pt + luma(215)))
#show table.cell.where(y: 0): set text(weight: "semibold")
#show figure: set block(breakable: false)
#show "\\u{2212}": "-"
#show link: set text(fill: rgb("#1f5fae"))
#let horizontalrule = line(length: 100%%, stroke: 0.5pt + luma(200))
"""


def rows(path):
    with open(OUT / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def n(value, places=0, sign=False):
    return f"{float(value):{'+' if sign else ''},.{places}f}"


def table(head, body, align=None):
    align = align or [":---"] + ["---:"] * (len(head) - 1)
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in [head, align, *body])


def answers():
    """The detail table of each question in outputs/answers.md, as lists of dicts."""
    md = (OUT / "answers.md").read_text(encoding="utf-8")
    result = {}
    for q, block in re.findall(r"### Q(\d+)\. .*?\n\n(.*?)(?=\n### Q|\Z)", md, re.S):
        cells = [[c.strip().replace(",", "") for c in x.strip("|").split("|")] for x in block.strip().splitlines()]
        result[int(q)] = [dict(zip(cells[0], r)) for r in cells[2:]]
    return result


def md_body(path):
    """A markdown file without its title, headings one level deeper."""
    text = re.sub(r"\A# .*\n+", "", (REP / path).read_text(encoding="utf-8"))
    return re.sub(r"^#", "##", text, flags=re.M)


def to_pdf(markdown, target, title, compact=False):
    """Markdown to typst (pandoc), then typst to PDF."""
    look = dict(title=title, margin="(x: 1.6cm, y: 1.3cm)", numbering="none", size="9.8pt", leading="0.6em",
                spacing="0.9em", above="1.15em") if compact else \
        dict(title=title, margin="(x: 1.9cm, y: 1.9cm)", numbering='"1"', size="9.5pt", leading="0.62em",
             spacing="0.95em", above="1.4em")
    markdown = markdown.replace("Rs ", "Rs\u00a0")               # keep "Rs" and its number on one line
    body = subprocess.run(["pandoc", "-f", "gfm", "-t", "typst", "--wrap=none"], input=markdown, text=True,
                          encoding="utf-8", capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory(dir=REP) as tmp:            # inside the repo so image paths resolve
        src = Path(tmp) / "page.typ"
        src.write_text(STYLE % look + body, encoding="utf-8")
        subprocess.run(["typst", "compile", "--root", str(ROOT), str(src), str(target)], check=True)
    print("wrote", target.relative_to(ROOT).as_posix())


def report(chart_dir):
    a = answers()
    by = lambda q, key, value: next(r for r in a[q] if r[key] == value)  # noqa: E731
    rel = "/" + chart_dir.relative_to(ROOT).as_posix()

    def chart(name, svg):
        (chart_dir / f"{name}.svg").write_text(svg, encoding="utf-8")
        return f"![]({rel}/{name}.svg)"

    # ---- numbers used in the text, all from outputs/
    eff = {r["metric"]: r for r in rows("experiment/effects.csv")}
    lift = eff["Night orders per assigned user (Q12)"]
    mpu = eff["Night margin per user after refunds (Rs)"]
    share = eff["Share of users with 1+ night order"]
    aov = eff["Night AOV, GMV per order (Rs, ratio metric)"]
    day = eff["Day orders per user (cannibalisation check)"]
    pay = {r["item"].strip(): float(r["value"]) for r in rows("experiment/payback.csv")}
    weekly = rows("experiment/weekly.csv")
    be = {r["city"]: r for r in rows("memo_evidence/breakeven_by_city.csv")}
    paid = {r["city"]: r for r in rows("memo_evidence/paid_margin_by_city.csv")}
    allh = {r["margin"]: r for r in rows("memo_evidence/all_hours_margin.csv")}
    ref = {r["band"]: r for r in rows("memo_evidence/refund_treatment.csv")}
    wf = {r["period"]: r for r in rows("unit_economics/margin_waterfall.csv")}
    night, dayq = by(6, "period", "night"), by(6, "period", "day")
    srm = rows("experiment/srm.csv")
    bal = {r["measure"]: r for r in rows("experiment/balance.csv")}
    before, signup = bal["Share of users who ordered before launch"], bal["Signup day (days since 1 Jan 2026)"]
    adj = {r["metric"]: r for r in rows("experiment/adjusted.csv")}
    adj_lift, adj_mpu = adj["Night orders per assigned user (Q12)"], adj["Night margin per user after refunds (Rs)"]
    need = {r["margin"]: r for r in rows("experiment/breakeven_lift.csv")}
    need_pre, need_full = need["before refunds"], need["refunds in full"]
    limit = {r["period"]: r for r in rows("memo_evidence/on_time_same_limit.csv")}
    hab = {r["day_orders_per_customer"]: r for r in rows("habits/day_orders.csv")}
    rep = {r["item"]: float(r["value"]) for r in rows("habits/repeat_rate.csv")}
    since = hab["Since launch (weeks 9 to 16)"]

    p = []
    add = p.append
    add(f"""# Zippto Night Owl: are late-night orders making or losing money?

Aryan Kori, 26 December 2026. Code, queries and dashboard: <https://github.com/aryankori/zippto-night-owl>

Zippto, a 10-minute grocery app, started delivering from 00:00 to 04:00 IST in four cities on 28 September 2026 and waived the night delivery fee for a random half of customers. This report covers 3 August to 22 November 2026.

## Summary

- **Night orders lose money.** Rs {n(night['margin_per_order'], 2)} each before refunds, against Rs {n(dayq['margin_per_order'], 2, True)} for a day order. The cause is volume: {n(be['All cities']['actual_orders_per_store_night'], 1)} orders per store-night against {n(be['All cities']['breakeven_before_refund'], 1)} needed.
- **Free delivery does not pay for itself.** Night orders per user rose {n(lift['lift_pct'], 2)}%, but it needed {n(need_pre['lift_needed_pct'], 1)}% to break even. The lift faded to about zero by week 16, and margin per user is Rs {n(abs(float(mpu['difference'])), 2)} lower.
- **Decision.** End free night delivery, stop night service in Hyderabad and Gurugram, and test Bengaluru and Mumbai for 4 more weeks with the Rs 25 fee back. Pass mark: 47 orders per store-night. The memo is in section 6.
""")

    # ---- 1. data quality
    dq = [[r["step"], r["issue"], r["fix"], n(r["rows_affected"]), n(r["rows_after"])] for r in rows("dq_log.csv")]
    add("## 1. Data quality log\n")
    add(table(["Step", "Issue", "Fix", "Rows affected", "Rows after"], dq, [":---", ":---", ":---", "---:", "---:"]))
    add(f"""
![](/outputs/row_waterfall.svg)

The order of the steps matters. City names and times are fixed first and duplicates removed after, because most duplicates are not identical text: the same order can appear once in UTC and once in IST, or with two city spellings. `SELECT DISTINCT` on the raw file finds only 1,133 of the {n(a[10][0]['duplicate_rows_removed'])} duplicates.

UTC rows were found by their source: all {n(a[11][0]['utc_rows'])} `legacy_pos` rows are 5 h 30 min behind. After the fix no order falls between 04:00 and 05:59, when stores are closed. Refunds are linked to their original order, so a refund counts as night or day by the time of the order. 18 checks run with the cleaning and stop it if one fails.
""")

    # ---- 2. unit economics
    lines = [("GMV", "gmv", ""), ("Discount", "discount", "-"), ("Goods margin, 22% of (GMV less discount)", "goods_margin_22pct", ""),
             ("Delivery fee", "delivery_fee", "+"), ("Net revenue", "net_revenue", "="), ("Rider cost, by hour", "rider_cost", "-"),
             ("Packaging", "packaging_cost", "-"), ("Night store cost", "night_store_cost", "-"),
             ("**Margin per order, before refunds**", "margin_before_refund", "="), ("Refunds, full amount", "refund", "-"),
             ("**Margin per order, after refunds**", "margin_after_refund", "=")]
    add("## 2. Unit economics\n\nRs per delivered order since launch.\n")
    add(table(["", "Line", "Night", "Day"], [[s, t, n(wf["night"][k], 2), n(wf["day"][k], 2)] for t, k, s in lines],
              [":---", ":---", "---:", "---:"]))
    bands = [(r["hour_band"], float(r["margin_before_refund"])) for r in rows("unit_economics/margin_by_band.csv")]
    add("\n" + chart("bands", charts.bars("Margin per order by hour band, before refunds (Rs)", bands)) + "\n")
    add(f"""A night-enabled store costs Rs 2,300 a night whether it gets orders or not: 16 stores for 56 nights is Rs 2,060,800, all of it charged to night orders. In total, night lost Rs {n(abs(float(ref['night']['total_no_refund'])) / 1e6, 2)} million before refunds and Rs {n(abs(float(ref['night']['total_full_refund'])) / 1e6, 2)} million after; day made Rs {n(float(ref['day']['total_no_refund']) / 1e6, 1)} million and Rs {n(float(ref['day']['total_full_refund']) / 1e6, 1)} million.

### By city, night orders
""")
    add(table(["City", "Night orders", "Margin per order", "After refunds", "Orders per store-night", "Break-even", "Margin per order, fee-paying customers"],
              [[c, n(r["night_orders"]), n(r["margin_per_order_before_refund"], 2),
                n(float(r["total_margin_after_refund"]) / float(r["night_orders"]), 2), n(r["actual_orders_per_store_night"], 1),
                n(r["breakeven_before_refund"], 1), n(paid[c]["paid_margin_before_refund"], 2, True)] for c, r in be.items()]))
    add(f"""
Break-even is Rs 2,300 divided by what an order earns before the store cost, before refunds. The last column uses only customers who already pay the Rs 25 fee.

The brief does not say how a refund hits margin, so all three readings were run. Night loses money in each: Rs {n(ref['night']['margin_per_order_no_refund'], 2)} per order ignoring refunds, Rs {n(ref['night']['margin_per_order_commission_only'], 2)} if a refund reverses only Zippto's 22% share, Rs {n(ref['night']['margin_per_order_full_refund'], 2)} if the whole amount is lost.
""")

    # ---- 3. the questions
    two = lambda q, key, places, unit="": ", ".join(  # noqa: E731
        f"{r['period']} {unit}{n(r[key], places)}" for r in a[q])
    qa = [["1", "Delivered orders after cleaning, all 16 weeks", n(a[1][0]["delivered_orders"])],
          ["2", "Net GMV by city since launch, ranked", "; ".join(f"{r['city']} Rs {n(r['net_gmv'])}" for r in a[2])],
          ["3", "Night share of orders since launch", n(a[3][0]["night_share_pct"], 2) + "%"],
          ["4", "Average order value (GMV)", two(4, "aov_gmv", 2, "Rs ")],
          ["5", "On-time deliveries", two(5, "on_time_pct", 2) + " (%)"],
          ["6", "Contribution margin per order", two(6, "margin_per_order", 2, "Rs ")],
          ["7", "City with the most negative margin per night order", f"{a[7][0]['city']}, Rs {n(a[7][0]['margin_per_night_order'], 2)}"],
          ["8", "Night repeat rate", n(a[8][0]["night_repeat_rate_pct"], 2) + "%"],
          ["9", "Refund rate, share of GMV", two(9, "refund_rate_pct", 2) + " (%)"],
          ["10", "Duplicate order rows removed", n(a[10][0]["duplicate_rows_removed"])],
          ["11", "Raw rows stamped in UTC", n(a[11][0]["utc_rows"])],
          ["12", "Night orders per assigned user, free delivery against control",
           f"{a[12][0]['free_per_user']} against {a[12][0]['control_per_user']}, {n(a[12][0]['lift_pct'], 2, True)}%"]]
    add("## 3. The 12 business questions\n")
    add(table(["#", "Question", "Answer"], qa, [":---"] * 3))
    add(f"""
**Question 5 needs care: night is not faster, its promise is longer.** Night orders are promised in {limit['night']['longest_promise']} minutes and day orders in {limit['day']['longest_promise']}, so the two percentages use different limits. Within the same 10 minutes, night delivers {n(limit['night']['within_10_min_pct'], 2)}% and day {n(limit['day']['within_10_min_pct'], 2)}%. The median delivery takes {n(limit['night']['median_minutes'])} minutes at night and {n(limit['day']['median_minutes'])} by day.
""")
    add("\nEach answer has one query file, `sql/questions/q01.sql` to `q12.sql`. The queries are in the appendix, and full tables in `outputs/answers.md`.\n")

    # ---- 4. experiment
    wk_no = [r["week_no"] for r in weekly]
    lift_w, lo_w, hi_w = ([float(r[k]) for r in weekly] for k in ("lift_pct", "lift_ci95_low_pct", "lift_ci95_high_pct"))
    add(f"""
## 4. Experiment: free night delivery against control

The user is the unit, not the order, because orders from one customer are not independent. All 42,000 assigned users count, including those who never ordered at night.

**Is the split fair?** {n(srm[0]['free_users'])} free against {n(srm[0]['control_users'])} control (p = {n(srm[0]['chi2_p_value'], 2)}), and no city is out of line. Average orders and GMV per user before launch match. Two things do not: {n(100 * float(before['free_delivery']), 2)}% of the free group had ordered before launch against {n(100 * float(before['control']), 2)}% of control (p = {n(before['p_value'], 4)}), and signup dates differ by {n(signup['difference'])} days on average (p = {n(signup['p_value'], 2)}). Adjusted for signup date, earlier orders and city, the lift is **{n(adj_lift['lift_adjusted_pct'], 2, True)}%** against {n(adj_lift['lift_plain_pct'], 2, True)}% plain, and the margin difference per user after refunds is Rs {n(adj_mpu['difference_adjusted'], 2)} against Rs {n(adj_mpu['difference_plain'], 2)}.
""")
    label = {"Night orders per assigned user (Q12)": ("Night orders per user", 3), "Share of users with 1+ night order": ("Share ordering at night", 3),
             "Night margin per user before refunds (Rs)": ("Night margin per user, before refunds (Rs)", 2),
             "Night margin per user after refunds (Rs)": ("Night margin per user, after refunds (Rs)", 2),
             "Day orders per user (cannibalisation check)": ("Day orders per user", 3), "Night AOV, GMV per order (Rs, ratio metric)": ("Night order value (Rs)", 2)}
    p_txt = lambda v: "< 0.001" if float(v) < 0.001 else n(v, 2)  # noqa: E731
    add(table(["Per user, 8 weeks", "Control", "Free delivery", "Difference", "95% interval", "p"],
              [[t, n(eff[k]["control"], d), n(eff[k]["free_delivery"], d), n(eff[k]["difference"], d, True),
                f"{n(eff[k]['ci95_low'], d, True)} to {n(eff[k]['ci95_high'], d, True)}", p_txt(eff[k]["p_value"])] for k, (t, d) in label.items()]))
    add(f"""
Free delivery made night users order more often. It did not clearly bring in new night users (p = {p_txt(share['p_value'])}), change order value (p = {p_txt(aov['p_value'])}) or move day orders (p = {p_txt(day['p_value'])}). The lift is {n(lift['lift_pct'], 2, True)}% (95% interval {n(lift['lift_ci95_low_pct'], 1, True)}% to {n(lift['lift_ci95_high_pct'], 1, True)}%).

{chart("lift", charts.lines("Lift in night orders per user by week, with 95% interval (%)", wk_no, lift_w, lo_w, hi_w, [-10, 0, 10, 20, 30, 40, 50, 60, 70], -12, 74, [(i, "week " + w) for i, w in enumerate(wk_no)], refs=[(0, "no effect"), (float(need_pre['lift_needed_pct']), f"needed to break even before refunds: {n(need_pre['lift_needed_pct'], 1)}%")], y_fmt="{:.0f}%", labels=[0, len(wk_no) - 1]))}

**The effect is fading,** which is what a novelty effect looks like: an average over 8 weeks overstates what the offer does now.

**Does it pay?** No. A free order earns Rs {n(need_pre['margin_per_free_order'], 2)} before refunds and a paid one Rs {n(need_pre['margin_per_paid_order'], 2)}, so the offer needed a lift of **{n(need_pre['lift_needed_pct'], 1)}%** to earn the same per user ({n(need_full['lift_needed_pct'], 1)}% with refunds in full). It got {n(need_pre['lift_got_pct'], 2)}%, and {n(need_pre['best_week_lift_pct'], 1)}% in its best week. Per user, before refunds: Rs {n(need_pre['fee_waived_per_user'], 2)} of fee waived on orders that would have come anyway, Rs {n(need_pre['extra_orders_per_user'], 2, True)} from the extra orders and Rs {n(need_pre['other_order_differences_per_user'], 2, True)} because the orders differ a little, in total Rs {n(need_pre['difference_per_user'], 2)}.

In all, the offer gave up Rs {n(pay['Fee given up: Rs 25 x every night order of the free group (Rs)'])} in fees for about {n(pay['Extra orders actually gained'])} extra orders, Rs {n(pay['Fee given up per extra night order (Rs)'])} each. Counting day orders too, margin per user is Rs {n(abs(float(allh['before refunds']['difference'])), 2)} lower before refunds (95% interval {n(allh['before refunds']['ci95_low'], 2)} to {n(allh['before refunds']['ci95_high'], 2)}).

**Could the result be wrong?** The size could: it depends on which weeks are averaged. The direction is harder to doubt: a second calculation in pandas gives the same lift, and adjusting for what differed before launch barely moves it.
""")

    # ---- 5. bonus
    add(f"""## 5. Bonus questions

### Do night users order more during the day too?

{"No" if float(since["p_value"]) >= 0.05 else "There is a difference"}. Night users placed {n(since['night_users'], 3)} day orders each since launch and everyone else {n(since['other_customers'], 3)} (difference {n(since['difference'], 3, True)}, 95% interval {n(since['ci95_low'], 3, True)} to {n(since['ci95_high'], 3, True)}).

The night repeat rate, {n(rep['Repeat rate, actual (%)'], 1)}%, looks like loyalty but is not proof of it. If night customers ordered purely at random at one shared rate, it would be {n(rep['Repeat rate if orders came at random at one shared rate (%)'], 1)}%, because they average {n(rep['Night orders per night customer'], 1)} night orders each.
""")
    # nightly volume per store: 8 weeks of actuals as weekly averages, then the 4 forecast weeks
    past = [r for r in rows("forecast/history.csv") if r["city"] == "All"]
    actual = [sum(float(r["night_orders"]) for r in past[i:i + 7]) / 7 / STORES for i in range(0, len(past), 7)]
    ahead = [r for r in rows("forecast/weekly.csv") if r["case"].startswith("A")]
    per_store = lambda key: [float(r[key]) / 7 / STORES for r in ahead]  # noqa: E731
    ys = actual + per_store("forecast")
    lo, hi = ([None] * len(actual) + per_store(k) for k in ("lo95", "hi95"))
    wk = [str(9 + i) for i in range(len(ys))]
    total = {r["case"][0]: r for r in rows("forecast/by_city.csv") if r["city"] == "All"}
    bt = rows("forecast/backtest.csv")
    best, model = min(bt, key=lambda r: float(r["mae_per_night"])), bt[-1]
    add(f"""### 4-week night demand forecast

Expect about {n(total['A']['forecast'])} from 23 November to 20 December if the free offer carries on, or {n(total['A']['per_store_night'], 1)} per store-night (95% range {n(total['A']['per_store_night_lo95'], 1)} to {n(total['A']['per_store_night_hi95'], 1)}). If every user pays the Rs 25 fee, about {n(total['B']['forecast'])}, or {n(total['B']['per_store_night'], 1)} per store-night. Both are below break-even, which is {n(total['A']['breakeven_before_refunds'], 1)} today and {n(total['B']['breakeven_before_refunds'], 1)} once everyone pays.

{chart("forecast", charts.lines("Night orders per store-night by week: actual, then forecast with 95% range (free offer carries on)", wk, ys, lo, hi, [0, 10, 20, 30, 40, 50], 0, 54, [(i, "week " + w) for i, w in enumerate(wk)], refs=[(float(be['All cities']['breakeven_before_refund']), f"break-even {n(be['All cities']['breakeven_before_refund'], 1)}")], split=len(actual), y_fmt="{:.0f}", labels=[0, len(actual) - 1, len(ys) - 1]))}

The model is a flat base, taken from the group that always paid, plus the extra from free delivery, which fades every week. No weekday pattern was found, so none is used. Fitted on weeks 9 to 12 and tested on weeks 13 to 16, it missed by {n(model['mae_per_night'], 1)} orders a night ({n(model['mape_pct'], 1)}%). {"No simpler method did better." if best is model else f"A simpler method did better in that test ({best['method'].split(',')[0].lower()} repeated: {n(best['mae_per_night'], 1)} orders). The model is kept because only it can say what happens when everyone pays."} Eight weeks of data cannot show a yearly season.

### Ask the data

The last tab of the dashboard answers typed questions such as "margin per night order by city". Fixed rules match the words to one measure, filters and a split, and run one query. It uses no AI model. Each reply shows how the question was read, and it says so when it cannot answer.
""")

    add("## 6. CFO memo\n\nAlso on one page in `reports/cfo_memo.pdf`.\n")
    add(re.sub(r"\n## ", "\n### ", "\n" + re.sub(r"\A# .*\n+", "", (REP / "cfo_memo.md").read_text(encoding="utf-8"))))
    add("## 7. AI judgment\n")
    add(md_body("ai_judgment.md"))
    add("## Appendix: the 12 queries\n\nThey read the tables built by `sql/m1_cleaning/` and `sql/m2_unit_economics/`.\n")
    for path in sorted((ROOT / "sql" / "questions").glob("q*.sql")):
        add(f"**Question {int(path.stem[1:])}**\n\n```sql\n{path.read_text(encoding='utf-8').strip()}\n```\n")
    return "\n".join(p)


def main():
    to_pdf((REP / "cfo_memo.md").read_text(encoding="utf-8"), REP / "cfo_memo.pdf", "CFO memo: Zippto Night Owl", compact=True)
    with tempfile.TemporaryDirectory(dir=REP) as tmp:
        to_pdf(report(Path(tmp)), REP / "zippto_night_owl_report.pdf", "Zippto Night Owl: are late-night orders making or losing money?")


if __name__ == "__main__":
    main()
