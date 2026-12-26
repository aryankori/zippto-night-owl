# Unit economics since launch (28 Sep to 22 Nov 2026)

All figures are Rs per delivered order unless stated. Built by `sql/m2_unit_economics/`. Decisions are written in the SQL comments.

**Night orders are margin-NEGATIVE: Rs -21.52 per order before refunds, Rs -34.44 after refunds (day: Rs 97.17 and Rs 86.76).**

## Margin build-up, night vs day

| Line | Night | Day |
|---|---|---|
| Delivered orders since launch | 29,343 | 144,383 |
| GMV | 475.08 | 575.30 |
| less discount | 10.84 | 11.73 |
| Goods margin (22% x (GMV - discount)) | 102.13 | 123.99 |
| plus delivery fee | 11.58 | 15.00 |
| = Net revenue | 113.71 | 138.99 |
| less rider cost (by IST hour) | 58.00 | 34.81 |
| less packaging (Rs 7) | 7.00 | 7.00 |
| less night store cost | 70.23 | 0.00 |
| = Margin per order, before refunds (Q6 definition) | -21.52 | 97.17 |
| less refunds (full amount) | 12.92 | 10.42 |
| = Margin per order, after refunds | -34.44 | 86.76 |
| Total margin, after refunds (Rs) | -1,010,511.71 | 12,526,531.01 |

## By hour band

| hour_band | orders | net_revenue | rider_cost | packaging_cost | night_store_cost | margin_before_refund | margin_after_refund | total_margin_after_refund |
|---|---|---|---|---|---|---|---|---|
| night 00-04 | 29,343 | 113.71 | 58.00 | 7.00 | 70.23 | -21.52 | -34.44 | -1,010,511.71 |
| early 06-10 | 14,529 | 138.65 | 34.00 | 7.00 | 0.00 | 97.65 | 86.63 | 1,258,659.74 |
| midday 10-16 | 46,520 | 139.43 | 34.00 | 7.00 | 0.00 | 98.43 | 87.72 | 4,080,651.72 |
| evening 16-22 | 68,678 | 138.75 | 34.00 | 7.00 | 0.00 | 97.75 | 87.71 | 6,023,622.10 |
| late 22-24 | 14,656 | 139.02 | 42.00 | 7.00 | 0.00 | 90.02 | 79.39 | 1,163,597.45 |

## By city, night vs day

| city | period | orders | net_revenue | rider_cost | night_store_cost | margin_before_refund | margin_after_refund | total_margin_after_refund |
|---|---|---|---|---|---|---|---|---|
| Bengaluru | night | 10,070 | 114.39 | 58.00 | 51.16 | -1.77 | -15.06 | -151,620.88 |
| Bengaluru | day | 48,679 | 138.80 | 34.81 | 0.00 | 96.98 | 86.48 | 4,209,743.56 |
| Gurugram | night | 5,239 | 112.68 | 58.00 | 98.34 | -50.65 | -63.53 | -332,843.36 |
| Gurugram | day | 25,770 | 139.44 | 34.81 | 0.00 | 97.63 | 87.27 | 2,248,971.27 |
| Hyderabad | night | 5,061 | 114.65 | 58.00 | 101.80 | -52.14 | -63.64 | -322,097.27 |
| Hyderabad | day | 25,581 | 138.94 | 34.80 | 0.00 | 97.14 | 87.01 | 2,225,882.81 |
| Mumbai | night | 8,973 | 113.01 | 58.00 | 57.42 | -9.41 | -22.73 | -203,950.19 |
| Mumbai | day | 44,353 | 138.96 | 34.82 | 0.00 | 97.14 | 86.62 | 3,841,933.36 |

## Night store cost

16 night-enabled stores x 56 nights = 896 store-nights x Rs 2,300 = Rs 2,060,800. 0 store-nights had no delivered order (Rs 0); that cost is spread over all night orders of the same city, so every rupee is charged (Rs 2,060,800 charged to orders).

| city | empty_store_nights | empty_cost | night_orders | empty_cost_per_night_order |
|---|---|---|---|---|
| Hyderabad | 0 | 0.00 | 5,061 | 0.00 |
| Mumbai | 0 | 0.00 | 8,973 | 0.00 |
| Bengaluru | 0 | 0.00 | 10,070 | 0.00 |
| Gurugram | 0 | 0.00 | 5,239 | 0.00 |

## Break-even orders per store-night (memo evidence)

| city | night_orders | actual_orders_per_store_night | contribution_before_refund | contribution_after_refund | breakeven_before_refund | breakeven_after_refund | margin_per_order_before_refund | total_margin_after_refund | margin_after_refund_per_night |
|---|---|---|---|---|---|---|---|---|---|
| Bengaluru | 10,070 | 45.00 | 49.39 | 36.11 | 46.60 | 63.70 | -1.77 | -151,620.88 | -2,708.00 |
| Mumbai | 8,973 | 40.10 | 48.01 | 34.69 | 47.90 | 66.30 | -9.41 | -203,950.19 | -3,642.00 |
| Gurugram | 5,239 | 23.40 | 47.68 | 34.81 | 48.20 | 66.10 | -50.65 | -332,843.36 | -5,944.00 |
| Hyderabad | 5,061 | 22.60 | 49.65 | 38.16 | 46.30 | 60.30 | -52.14 | -322,097.27 | -5,752.00 |
| All cities | 29,343 | 32.70 | 48.71 | 35.79 | 47.20 | 64.30 | -21.52 | -1,010,511.71 | -18,045.00 |

## If every night order pays the Rs 25 fee again (memo evidence)

Expected orders use the control group's night orders per user for every assigned user. Break-even is shown for the three ways of counting a refund.

| city | actual_orders_per_store_night | expected_orders_with_fee | contribution_with_fee | breakeven_no_refund | breakeven_commission_only | breakeven_full_refund |
|---|---|---|---|---|---|---|
| Bengaluru | 45.00 | 42.60 | 62.65 | 36.70 | 38.50 | 46.60 |
| Mumbai | 40.10 | 36.70 | 61.68 | 37.30 | 39.20 | 47.60 |
| Hyderabad | 22.60 | 21.50 | 62.77 | 36.60 | 38.20 | 44.90 |
| Gurugram | 23.40 | 21.10 | 61.30 | 37.50 | 39.30 | 47.50 |

## The same orders with fewer night stores (memo evidence)

Four weeks, everyone pays Rs 25. This assumes that every customer of a closed store orders from the stores that stay open; that has not been tested. The last two columns are the share of the expected orders the city must keep to break even (over 100 means it must grow).

| city | night_stores | orders_per_store_night | busiest_store_night | four_weeks_no_refund | four_weeks_full_refund | needed_pct_no_refund | needed_pct_full_refund |
|---|---|---|---|---|---|---|---|
| Bengaluru | 4 | 42.60 | 66 | 41,616.00 | -21,848.00 | 86.10 | 109.30 |
| Bengaluru | 3 | 56.90 | 66 | 106,016.00 | 42,552.00 | 64.60 | 82.00 |
| Bengaluru | 2 | 85.30 | 66 | 170,416.00 | 106,952.00 | 43.00 | 54.60 |
| Mumbai | 4 | 36.70 | 61 | -4,092.00 | -58,844.00 | 101.60 | 129.60 |
| Mumbai | 3 | 48.90 | 61 | 60,308.00 | 5,556.00 | 76.20 | 97.20 |
| Mumbai | 2 | 73.40 | 61 | 124,708.00 | 69,956.00 | 50.80 | 64.80 |
| Hyderabad | 4 | 21.50 | 34 | -106,656.00 | -134,310.00 | 170.70 | 208.90 |
| Hyderabad | 3 | 28.60 | 34 | -42,256.00 | -69,910.00 | 128.00 | 156.70 |
| Hyderabad | 2 | 42.90 | 34 | 22,144.00 | -5,510.00 | 85.30 | 104.50 |
| Gurugram | 4 | 21.10 | 35 | -112,719.00 | -143,152.00 | 177.80 | 225.10 |
| Gurugram | 3 | 28.10 | 35 | -48,319.00 | -78,752.00 | 133.40 | 168.80 |
| Gurugram | 2 | 42.20 | 35 | 16,081.00 | -14,352.00 | 88.90 | 112.50 |

## Night margin per order: customers who pay the fee against the free group (memo evidence)

| city | paid_orders | paid_margin_before_refund | paid_margin_after_refund | free_orders | free_margin_before_refund | free_margin_after_refund |
|---|---|---|---|---|---|---|
| Bengaluru | 4,731 | 10.58 | -3.11 | 5,339 | -12.72 | -25.64 |
| Mumbai | 4,067 | 4.31 | -9.21 | 4,906 | -20.78 | -33.94 |
| Gurugram | 2,385 | -37.14 | -50.87 | 2,854 | -61.95 | -74.11 |
| Hyderabad | 2,406 | -38.24 | -48.14 | 2,655 | -64.74 | -77.69 |
| All cities | 13,589 | -8.31 | -21.29 | 15,754 | -32.91 | -45.78 |

## Free night delivery and margin per user over all hours, day and night (memo evidence)

Rs per assigned user over 8 weeks, before the night store cost, which both groups share.

| margin | control_per_user | free_per_user | difference | ci95_low | ci95_high |
|---|---|---|---|---|---|
| before refunds | 371.84 | 364.37 | -7.47 | -13.77 | -1.16 |
| after refunds | 327.66 | 318.89 | -8.77 | -15.02 | -2.53 |

## Does the verdict depend on how a refund is counted? (memo evidence)

Three readings: none (the question 6 definition), commission only (a refund reverses Zippto's 22% share), full (the whole refunded amount is lost).

| band | orders | margin_per_order_no_refund | margin_per_order_commission_only | margin_per_order_full_refund | total_no_refund | total_commission_only | total_full_refund |
|---|---|---|---|---|---|---|---|
| night | 29,343 | -21.52 | -24.36 | -34.44 | -631,513.00 | -714,893.00 | -1,010,512.00 |
| day | 144,383 | 97.17 | 94.88 | 86.76 | 14,030,314.00 | 13,699,482.00 | 12,526,531.00 |

## Night volume by week (memo evidence)

| week_no | night_orders | orders_per_store_night | margin_before_refund | margin_after_refund | total_margin_after_refund |
|---|---|---|---|---|---|
| 9 | 3,946 | 35.23 | -18.96 | -30.25 | -119,352.64 |
| 10 | 3,766 | 33.63 | -19.09 | -34.33 | -129,290.67 |
| 11 | 3,791 | 33.85 | -19.42 | -31.39 | -119,003.98 |
| 12 | 3,560 | 31.79 | -23.82 | -37.46 | -133,354.71 |
| 13 | 3,538 | 31.59 | -23.72 | -37.13 | -131,358.70 |
| 14 | 3,637 | 32.47 | -21.40 | -34.61 | -125,869.90 |
| 15 | 3,567 | 31.85 | -23.60 | -36.76 | -131,114.56 |
| 16 | 3,538 | 31.59 | -22.73 | -34.25 | -121,166.55 |

## Day orders per store per day, before and after launch (memo evidence)

| store_group | period | day_orders | stores | days | orders_per_store_day |
|---|---|---|---|---|---|
| night-enabled stores | before launch (wk 1-8) | 81,945 | 16 | 56 | 91.46 |
| night-enabled stores | after launch (wk 9-16) | 82,775 | 16 | 56 | 92.38 |
| other stores | before launch (wk 1-8) | 61,310 | 12 | 56 | 91.24 |
| other stores | after launch (wk 9-16) | 61,608 | 12 | 56 | 91.68 |
