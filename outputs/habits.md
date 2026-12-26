# Do night users order more during the day too?

Built by `pipeline/run_habits.py` and `sql/bonus/02_customer_habits.sql`. Delivered orders only; all 42,000 customers count, including those with zero orders.

**No.** Since launch, customers who used the night service placed 3.439 day orders each and everyone else placed 3.437: a difference of +0.002 (95% CI -0.069 to +0.073, p = 0.96). Their change against the 8 weeks before launch is -0.053 different from the change of everyone else (95% CI -0.114 to +0.008).

## Night users against everyone else

| day_orders_per_customer | night_users | other_customers | difference | ci95_low | ci95_high | p_value |
|---|---|---|---|---|---|---|
| Before launch (weeks 1 to 8) | 3.4539 | 3.3991 | 0.0548 | -0.0162 | 0.1258 | 0.1302 |
| Since launch (weeks 9 to 16) | 3.4391 | 3.4373 | 0.0018 | -0.0694 | 0.0731 | 0.9602 |
| Change | -0.0148 | 0.0382 | -0.0530 | -0.1141 | 0.0081 | 0.0889 |

## By number of night orders

| night_orders | customers | day_orders_before_launch | day_orders_since_launch |
|---|---|---|---|
| 0 | 33,032 | 3.3991 | 3.4373 |
| 1 | 1,281 | 3.3396 | 3.4254 |
| 2 | 2,056 | 3.4591 | 3.4446 |
| 3 | 2,060 | 3.4990 | 3.4510 |
| 4 | 1,600 | 3.5000 | 3.4269 |
| 5 | 1,046 | 3.3537 | 3.3375 |
| 6 or more | 925 | 3.5341 | 3.5557 |

Correlation between a customer's night orders and day orders: 0.001 (0 means no link).

The two groups chose themselves, so this alone cannot prove cause. The experiment can: free delivery raised night orders and left day orders unchanged (`outputs/experiment.md`, section 3).

## Is the night repeat rate a habit?

| item | value |
|---|---|
| Night customers | 8,968 |
| Night orders per night customer | 3.2720 |
| Repeat rate, actual (%) | 85.72 |
| Repeat rate if orders came at random at one shared rate (%) | 85.68 |

The night repeat rate is 85.72%. If every night customer ordered at random at one shared rate (3.13 orders in 8 weeks), it would be 85.68%. The actual rate is the same as chance would give, so the repeat rate is no evidence of a habit beyond the average itself. It is high because night customers average 3.27 night orders each.
