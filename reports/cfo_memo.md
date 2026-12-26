# Zippto Night Owl: end free night delivery, stop two cities, test the other two

**To:** CFO  **From:** Aryan Kori  **Date:** 26 Dec 2026  **Data:** 3 Aug to 22 Nov 2026 (8 weeks of night service)

## Decision

1. **End the free-delivery offer for night orders now.**
2. **Stop night service in Hyderabad and Gurugram now.**
3. **Keep Bengaluru and Mumbai for 4 more weeks as a test, with the Rs 25 fee back.** Pass mark: **47 orders per store per night**, the break-even once refunds are counted in full. A city that misses it closes at night too.

## Three pieces of evidence

**1. Night orders lose money because volume is too low.** A night order loses **Rs 21.52** before refunds; a day order earns Rs 97.17. It brings in Rs 48.71 before the store cost, but a store costs Rs 2,300 a night. That needs **47.2 orders per store-night; we get 32.7**. Over 8 weeks night lost Rs 0.63 million before refunds, Rs 1.01 million after. Waiting will not fix it: the forecast for the 4 weeks after the data ends is 30.8 orders per store-night (95% range 29.9 to 31.8).

**2. Free delivery does not pay for itself.** It raised night orders per user by **14.85%** (95% CI 10.1% to 19.8%). A free order earns less, so it needed **66.4%** to break even before refunds, and 100.9% after. Even its best week fell short: the lift faded from +36.6% in week 9 to about zero in week 16. Each extra order cost **Rs 193** in fees given up, and night margin per user is **Rs 13.64** lower after refunds. Day orders did not make up for it: over all hours, margin per user is still Rs 7.47 lower before refunds (95% CI 1.16 to 13.77 lower).

**3. With the fee back, two cities are close and two are not.**

| City | Margin per order today, customers who pay the fee | Expected orders per store-night, all paying | Needed, no refunds | Needed, full refunds |
|:---|---:|---:|---:|---:|
| Bengaluru | Rs +10.58 | 42.6 | 36.7 | 46.6 |
| Mumbai | Rs +4.31 | 36.7 | 37.3 | 47.6 |
| Hyderabad | Rs -38.24 | 21.5 | 36.6 | 44.9 |
| Gurugram | Rs -37.14 | 21.1 | 37.5 | 47.5 |

Margins are before refunds; after full refunds even paying customers lose money in every city (Bengaluru Rs -3.11, Mumbai Rs -9.21). **At today's ordering rate neither kept city reaches 47:** Bengaluru would be about 4 orders a night short and Mumbai about 10. The test asks whether they can close that gap.

## Option: the same test with 3 night stores in each city, not 4

The Rs 2,300 is paid per store, so fewer stores need fewer orders. Bengaluru and Mumbai together, 4 weeks, everyone paying Rs 25:

| Night stores open | Orders per store-night, Bengaluru | Mumbai | Result, no refunds | Result, full refunds |
|:---|---:|---:|---:|---:|
| 4 in each city (decision 3) | 42.6 | 36.7 | Rs +0.04 million | Rs -0.08 million |
| 3 in each city | 56.9 | 48.9 | Rs +0.17 million | Rs +0.05 million |

**This assumes every customer of the closed store moves to the three that stay open. That is not tested.** With refunds in full, Bengaluru must keep 82% of its orders to break even and Mumbai 97%, so Bengaluru should go first.

## What would change our mind

- A kept city holds 47 orders per store-night for 3 weeks in a row: keep it.
- A cheaper night store (fewer hours, shared staff) cuts the Rs 2,300.

## Risks

- **Refunds.** The brief does not say how a refund hits margin. Night loses money under every reading: Rs -21.52 ignoring refunds, -24.36 if only our 22% share is lost, -34.44 if all of it is. The pass mark uses the strictest.
- **Loyalty is not proven.** 85.7% of night customers order again, but that is what chance gives at 3.3 orders each (85.7%), and they order no more by day than others (3.44 against 3.44).
- **Eight weeks is short, and the two groups were not identical before launch.** Average orders match, but 86.8% of the free group had ordered before against 85.8% of control (p = 0.002), and signup dates differ by 3 days (p = 0.01). Adjusted for signup date, earlier orders and city, the lift is +14.91%, not +14.85%.

Evidence: `outputs/answers.md`, `outputs/unit_economics.md`, `outputs/experiment.md`, `outputs/habits.md`. Queries: `sql/`.
