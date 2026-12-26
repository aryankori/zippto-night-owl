# Experiment readout: free night delivery vs control (since 28 Sep 2026)

Built by `pipeline/run_m4.py` and `sql/m4_experiment/`. Unit of analysis: the user. All 42,000 assigned users count, including those who never ordered at night. Intervals are 95%; bootstrap = 2,000 user resamples, fixed seed.

## Headline (Q12)

Free delivery users placed **0.7467** night orders each against **0.6501** for control: a lift of **+14.85%** (95% CI +10.12% to +19.79%, p = 1.7e-10, significant). The share of users who ordered at night moved from 21.18% to 21.53% (+1.67%, p = 0.38, not significant), so the extra orders come mostly from night users ordering more often, not from more people trying night delivery.

**Does it pay?** Variable margin per user is Rs 18.22 (free) against Rs 31.86 (control): a difference of Rs -13.64 per user (95% CI Rs -15.38 to -11.90, p = 3.4e-53). Free delivery gave up Rs 25 on every night order and bought about 2,038 extra orders, i.e. Rs 193 of fee per extra order.

**Is it a novelty effect?** The weekly lift falls from +36.6% in week 9 to -0.0% in week 16 (weeks 9 to 12: +22.4%, weeks 13 to 16: +7.5%). See section 5.

## 1. Is the split fair? Sample ratio check

| scope | free_users | control_users | free_share | chi2_p_value |
|---|---|---|---|---|
| All cities | 21,098 | 20,902 | 0.5023 | 0.3389 |
| Bengaluru | 7,255 | 7,119 | 0.5047 | 0.2566 |
| Gurugram | 3,729 | 3,798 | 0.4954 | 0.4264 |
| Hyderabad | 3,727 | 3,731 | 0.4997 | 0.9631 |
| Mumbai | 6,387 | 6,254 | 0.5053 | 0.2368 |

A p-value above 0.05 means the split is consistent with 50/50. It is checked overall and inside each city.

## 2. Were the groups alike before launch?

| measure | control | free_delivery | difference | ci95_low | ci95_high | p_value |
|---|---|---|---|---|---|---|
| Orders per user, weeks 1 to 8 | 3.4141 | 3.4076 | -0.0065 | -0.0648 | 0.0517 | 0.8257 |
| GMV per user, weeks 1 to 8 (Rs) | 1,972.91 | 1,961.78 | -11.13 | -46.19 | 23.93 | 0.5337 |
| Share of users who ordered before launch | 0.8577 | 0.8682 | 0.0105 | 0.0039 | 0.0171 | 0.0017 |
| Signup day (days since 1 Jan 2026) | 13.43 | 16.38 | 2.9516 | 0.7419 | 5.1614 | 0.0088 |

Not everything matches: share of users who ordered before launch, 0.8682 free against 0.8577 control (p = 0.0017); signup day (days since 1 Jan 2026), 16.38 free against 13.43 control (p = 0.0088). Average orders and average GMV per user do match. The gaps are small, and section 3 shows the results adjusted for them.

City mix by group (chi-square p = 0.49):

| city | control | free_delivery |
|---|---|---|
| Bengaluru | 7,119 | 7,255 |
| Gurugram | 3,798 | 3,729 |
| Hyderabad | 3,731 | 3,727 |
| Mumbai | 6,254 | 6,387 |

## 3. Effects since launch, per assigned user

| metric | control | free_delivery | difference | ci95_low | ci95_high | p_value | lift_pct | lift_ci95_low_pct | lift_ci95_high_pct |
|---|---|---|---|---|---|---|---|---|---|
| Night orders per assigned user (Q12) | 0.6501 | 0.7467 | 0.0966 | 0.0670 | 0.1262 | 1.66e-10 | 14.85 | 10.12 | 19.79 |
| Share of users with 1+ night order | 0.2118 | 0.2153 | 0.0035 | -0.0043 | 0.0114 | 0.3773 | 1.6675 | -1.9256 | 5.4325 |
| Night margin per user before refunds (Rs) | 40.30 | 27.82 | -12.48 | -14.16 | -10.80 | 5.50e-48 | -30.96 | -34.23 | -27.49 |
| Night margin per user after refunds (Rs) | 31.86 | 18.22 | -13.64 | -15.38 | -11.90 | 3.45e-53 | -42.82 | -46.80 | -38.59 |
| Day orders per user (cannibalisation check) | 3.4213 | 3.4539 | 0.0326 | -0.0260 | 0.0912 | 0.2752 | 0.9537 | -0.7378 | 2.6657 |
| Night AOV, GMV per order (Rs, ratio metric) | 474.54 | 475.54 | 0.9932 | -4.0315 | 6.1874 | 0.6910 | 0.2093 | -0.8457 | 1.3143 |

Day orders per user: 3.421 (control) vs 3.454 (free), p = 0.28 (not significant). No sign that free night delivery took orders away from the day.

### Adjusted for the differences before launch

The same effects from a regression that compares users who are alike on signup date, number of earlier orders, having ordered before launch or not, and city.

| metric | difference_plain | difference_adjusted | ci95_low | ci95_high | p_value | lift_plain_pct | lift_adjusted_pct | lift_ci95_low_pct | lift_ci95_high_pct |
|---|---|---|---|---|---|---|---|---|---|
| Night orders per assigned user (Q12) | 0.0966 | 0.0969 | 0.0673 | 0.1266 | 1.48e-10 | 14.85 | 14.91 | 10.35 | 19.47 |
| Night margin per user before refunds (Rs) | -12.48 | -12.49 | -14.17 | -10.81 | 4.90e-48 | -30.96 | -31.00 | -35.17 | -26.83 |
| Night margin per user after refunds (Rs) | -13.64 | -13.66 | -15.40 | -11.91 | 4.03e-53 | -42.82 | -42.86 | -48.33 | -37.39 |

The lift is +14.91% adjusted against +14.85% plain, so the differences before launch do not explain the result. Question 12 keeps the plain figure.

## 4. CUPED (same questions, less noise)

| metric | difference_plain | ci_width_plain | p_plain | difference_cuped | ci_width_cuped | p_cuped | variance_removed_pct | theta |
|---|---|---|---|---|---|---|---|---|
| Night orders per assigned user (Q12) | 0.0966 | 0.0592 | 1.66e-10 | 0.0966 | 0.0592 | 1.64e-10 | 0.0067 | 0.0042 |
| Share of users with 1+ night order | 0.0035 | 0.0157 | 0.3773 | 0.0035 | 0.0157 | 0.3764 | 0.0054 | 9.92e-04 |
| Night margin per user after refunds (Rs) | -13.64 | 3.4790 | 3.45e-53 | -13.64 | 3.4788 | 3.52e-53 | 0.0084 | 0.2747 |

CUPED subtracts what each user's own weeks 1 to 8 order count predicts. Here it removes at most 0.01% of the variance, so the differences and intervals barely move: how often someone ordered in weeks 1 to 8 says almost nothing about whether they order at night. It is kept as a robustness check, and it agrees with the plain test.

## 5. Novelty: lift by week

| week_no | control_orders_per_user | free_orders_per_user | lift_pct | lift_ci95_low_pct | lift_ci95_high_pct | p_value |
|---|---|---|---|---|---|---|
| 9 | 0.0794 | 0.1084 | 36.57 | 26.91 | 47.46 | 5.61e-17 |
| 10 | 0.0789 | 0.1003 | 27.19 | 18.72 | 36.77 | 1.31e-10 |
| 11 | 0.0851 | 0.0954 | 12.05 | 4.2626 | 20.20 | 0.0023 |
| 12 | 0.0790 | 0.0904 | 14.42 | 6.3378 | 23.33 | 3.79e-04 |
| 13 | 0.0801 | 0.0883 | 10.19 | 2.3126 | 18.68 | 0.0112 |
| 14 | 0.0815 | 0.0917 | 12.51 | 4.6841 | 21.52 | 0.0017 |
| 15 | 0.0819 | 0.0880 | 7.4668 | -0.4379 | 16.26 | 0.0620 |
| 16 | 0.0843 | 0.0842 | -0.0289 | -7.0546 | 7.3801 | 0.9940 |

Weeks 9 to 12 lift: +22.37%. Weeks 13 to 16 lift: +7.46%. Late minus early: -14.91 points (95% CI -20.16 to -9.40, bootstrap p = 0.0005). Trend: -4.26 points of lift per week. The lift is shrinking: the late-minus-early interval is entirely below zero.

## 6. Does the extra volume pay for the fee given up?

| item | value |
|---|---|
| Users in the free_delivery group | 21,098 |
| Night orders placed by the free group | 15,754 |
| Extra night orders from free delivery (rate gap x free users) | 2,037.57 |
| Fee given up: Rs 25 x every night order of the free group (Rs) | 393,850.00 |
| Fee given up per extra night order (Rs) | 193.29 |
| Variable margin per free-group night order after refunds (Rs) | 24.40 |
| Night orders the free group would have placed anyway (control rate x free users) | 13,716.43 |
| Fee lost on those orders: Rs 25 x each (Rs) | 342,910.63 |
| Extra orders needed to pay back the fee lost | 14,056.09 |
| Extra orders actually gained | 2,037.57 |
| Margin per user, free minus control, after refunds (Rs) | -13.64 |
|    95% CI low (Rs) | -15.38 |
|    95% CI high (Rs) | -11.90 |
|    p-value | 3.45e-53 |
| Total effect on variable margin, free group over 8 weeks (Rs) | -287,867.88 |

Margin here is variable margin (net revenue - rider - packaging - refund). The Rs 2,300 store cost is fixed and the same in both groups, so it is left out.

### The lift it needed, against the lift it got

| margin | margin_per_paid_order | margin_per_free_order | lift_needed_pct | lift_got_pct | best_week_lift_pct | fee_waived_per_user | extra_orders_per_user | other_order_differences_per_user | difference_per_user |
|---|---|---|---|---|---|---|---|---|---|
| before refunds | 61.99 | 37.26 | 66.37 | 14.85 | 36.57 | -16.25 | 3.5983 | 0.1776 | -12.48 |
| refunds in full | 49.01 | 24.40 | 100.88 | 14.85 | 36.57 | -16.25 | 2.3561 | 0.2528 | -13.64 |

A free order earns Rs 37.26 before refunds and a paid one Rs 61.99, so the free group had to order 66.4% more often to earn the same per user (100.9% with refunds in full). It ordered 14.85% more often, and 36.6% more in its best week.

Before refunds, per user: Rs -16.25 of fee waived on orders that would have come anyway, Rs +3.60 from the extra orders, Rs +0.18 because the orders themselves differ a little, in total Rs -12.48. The 14,056 extra orders in the table above are the same idea with only the fee counted.
