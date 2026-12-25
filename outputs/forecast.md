# Night demand forecast: 23 Nov to 20 Dec 2026

**If the free offer carries on, expect about 30.8 orders per store-night over these 4 weeks (95% range 29.9 to 31.8), still below the break-even of 47.2 before refunds.** That is 13,815 night orders. If every user pays Rs 25 again, expect 30.5 per store-night (29.4 to 31.5), or 13,654 orders; the break-even is then 37.0, because every order brings in the fee.

Built by `pipeline/run_forecast.py` and `sql/bonus/01_nightly_demand.sql`. Every night is in `outputs/forecast/nightly.csv`.

## By week

| Case | Week | Starts | Orders | 80% range | 95% range | Per store-night |
|---|---|---|---|---|---|---|
| A: free offer carries on | 17 | 2026-11-23 | 3,472 | 3,381 to 3,573 | 3,324 to 3,621 | 31.0 |
| A: free offer carries on | 18 | 2026-11-30 | 3,458 | 3,372 to 3,554 | 3,324 to 3,605 | 30.9 |
| A: free offer carries on | 19 | 2026-12-07 | 3,447 | 3,357 to 3,546 | 3,306 to 3,590 | 30.8 |
| A: free offer carries on | 20 | 2026-12-14 | 3,439 | 3,350 to 3,541 | 3,293 to 3,587 | 30.7 |
| B: everyone pays Rs 25 | 17 | 2026-11-23 | 3,414 | 3,308 to 3,512 | 3,257 to 3,569 | 30.5 |
| B: everyone pays Rs 25 | 18 | 2026-11-30 | 3,414 | 3,310 to 3,513 | 3,250 to 3,567 | 30.5 |
| B: everyone pays Rs 25 | 19 | 2026-12-07 | 3,414 | 3,308 to 3,514 | 3,263 to 3,582 | 30.5 |
| B: everyone pays Rs 25 | 20 | 2026-12-14 | 3,414 | 3,312 to 3,517 | 3,264 to 3,567 | 30.5 |

## By city, all 4 weeks

| Case | City | Orders | 80% range | 95% range | Per store-night | Break-even before refunds | Break-even, refunds in full |
|---|---|---|---|---|---|---|---|
| A: free offer carries on | Bengaluru | 4,832 | 4,665 to 5,003 | 4,576 to 5,102 | 43.1 | 46.6 | 63.7 |
| A: free offer carries on | Gurugram | 2,392 | 2,268 to 2,526 | 2,211 to 2,600 | 21.4 | 48.2 | 66.1 |
| A: free offer carries on | Hyderabad | 2,433 | 2,310 to 2,567 | 2,244 to 2,634 | 21.7 | 46.3 | 60.3 |
| A: free offer carries on | Mumbai | 4,159 | 3,996 to 4,328 | 3,900 to 4,396 | 37.1 | 47.9 | 66.3 |
| A: free offer carries on | All | 13,815 | 13,566 to 14,105 | 13,404 to 14,261 | 30.8 | 47.2 | 64.3 |
| B: everyone pays Rs 25 | Bengaluru | 4,776 | 4,594 to 4,957 | 4,490 to 5,054 | 42.6 | 36.7 | 46.6 |
| B: everyone pays Rs 25 | Gurugram | 2,363 | 2,236 to 2,493 | 2,165 to 2,572 | 21.1 | 37.5 | 47.5 |
| B: everyone pays Rs 25 | Hyderabad | 2,405 | 2,276 to 2,538 | 2,205 to 2,596 | 21.5 | 36.6 | 44.9 |
| B: everyone pays Rs 25 | Mumbai | 4,110 | 3,939 to 4,276 | 3,840 to 4,368 | 36.7 | 37.3 | 47.6 |
| B: everyone pays Rs 25 | All | 13,654 | 13,332 to 13,959 | 13,184 to 14,134 | 30.5 | 37.0 | 46.7 |

Cities that reach break-even before refunds: in case A, no city; in case B, Bengaluru (42.6 against 36.7). With refunds counted in full: in case A, no city; in case B, no city.

## Backtest: learn from weeks 9 to 12, predict weeks 13 to 16

| Method | Error per night (MAE) | MAPE | 4-week total | Actual | Error on total | Its forecast for the next 28 nights |
|---|---|---|---|---|---|---|
| Last week's nightly average, repeated | 15.1 | 3.0% | 14,240 | 14,280 | -0.3% | 14,152 |
| Average of all past nights | 29.3 | 5.9% | 15,063 | 14,280 | +5.5% | 14,672 |
| Straight line through past nights | 36.8 | 7.1% | 13,384 | 14,280 | -6.3% | 13,450 |
| Flat base plus fading extra | 20.0 | 3.9% | 13,966 | 14,280 | -2.2% | 13,815 |

**The fading model did not win this test.** The smallest error came from "Last week's nightly average, repeated": 15.1 orders a night against the model's 20.0, and -0.3% on the 4-week total against the model's -2.2%. The model is still used for the tables above, for one reason: it is the only method here that separates free users from paying users, so it is the only one that can answer case B. For case A alone, the winner is a fair alternative.

- **Does the choice matter?** The four methods give 30.0 to 32.7 orders per store-night for the next 28 nights. All are below 47.2.
- **How much does this prove?** Not much. It is one test window with 28 nights to learn from. Chance alone typically moves a one-week total by about 1.7%, so the gap of 1.9 points between the model and the best method is too small to settle which is better.
- **Did the real total land in the range?** The real total, 14,280, was inside the model's 80% range (13,666 to 14,301) and inside its 95% range (13,518 to 14,460).

## How it works

1. **Flat base.** The control group always paid Rs 25. Its night orders per user, city by city, are applied to every user. Its nightly orders show no clear trend (p = 0.14).
2. **Fading extra.** Free delivery added about 90 orders a night at launch, and that extra shrinks by about 24% a week. About 161 extra orders are left for the 4 weeks together (95% range 44 to 384).
3. **Weekdays.** A chi-square test finds no clear weekday pattern, so no weekday factor is used (p = 0.23).
4. **Ranges.** The users are redrawn at random 2,000 times and the model is refitted each time. Chance noise is then added to every night. Real nights vary 1.13 times as much as pure chance (Poisson) would give, which is not a clear difference (p = 0.25).

## What it cannot know

- **Season and festivals.** The data covers 8 weeks, too short to show a yearly pattern. Diwali (8 Nov 2026) falls inside it and is not modelled separately. The nights just before and just after it (8 and 9 Nov, midnight to 4 AM) had 514 (expected 505) and 509 (expected 504) orders, so they do not stand out.
- **A slow drift.** The ranges assume the base stays flat. If the small drift in the control group were real and went on, case B would be about 14,127 orders, not 13,654.
- **What free users do when the fee returns.** Case B assumes they then order like the control group. The data cannot test that.
- **Changes in the business.** Stores, prices, costs and the 42,000 users are taken as unchanged. New users are not counted.
