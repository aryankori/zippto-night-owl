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
| Gurugram | 0 | 0.00 | 5,239 | 0.00 |
| Bengaluru | 0 | 0.00 | 10,070 | 0.00 |
| Hyderabad | 0 | 0.00 | 5,061 | 0.00 |
| Mumbai | 0 | 0.00 | 8,973 | 0.00 |
