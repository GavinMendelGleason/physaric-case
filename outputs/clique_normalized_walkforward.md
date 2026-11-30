# Active-clique signal, volume-normalized

## Definition used

An **active clique** is a maximal complete subgraph: every member has had direct
email contact with every other member. I count maximal cliques of size at least
three, so an ordinary two-person edge is not counted.

The volume-normalized signal is:

`active_cliques / messages * 1000`

i.e. active cliques per 1,000 emails. This removes the raw message-count spike
from driving the alarm.

## Walk-forward signal at the collapse

Threshold: prior 90-day 99th percentile. No future data; no event date in the
score.

| Day | Active cliques | Messages | Cliques/1k | Prior 90d q99 | Alarm |
|---|---:|---:|---:|---:|---|
| 2001-11-26 | 937 | 15,649 | 59.9 | 127.0 | no |
| 2001-11-27 | 891 | 14,816 | 60.1 | 127.0 | no |
| 2001-11-28 | 397 | 4,310 | 92.1 | 127.0 | no |
| **2001-11-29** | **310** | **2,424** | **127.9** | **127.0** | **yes** |
| 2001-11-30 | 245 | 2,824 | 86.8 | 127.0 | no |
| 2001-12-01 | 13 | 152 | 85.5 | 127.0 | no |
| 2001-12-02 | 8 | 139 | 57.6 | 127.0 | no |

**29 November is three days before the 2 December bankruptcy filing.**

The raw (un-normalized) signal fires on **19 November**, 13 days before, but the
normalized signal moves to 29 November because the 19 November clique spike is
accompanied by 45,463 messages.

## Threshold trade-off

| Signal | q | 2000 alarms | 2001 alarms | Near collapse |
|---|---:|---:|---:|---|
| Active cliques | 0.99 | 25 | 25 | 19 Nov |
| Active cliques | 0.995 | 18 | 19 | 19 Nov |
| Active cliques | 0.999 | 13 | 17 | 19 Nov |
| Cliques/1k messages | 0.99 | 6 | 18 | **29 Nov** |
| Cliques/1k messages | 0.995 | 5 | 8 | none |
| Cliques/1k messages | 0.999 | 3 | 7 | none |
| Cliques/edge | 0.99 | 8 | 9 | 19, 21 Nov |
| Cliques/node | 0.99 | 9 | 12 | 19, 21 Nov |

## Reading

- **Yes**, the active-clique definition can be used, and **yes**, normalizing by
  message volume moves the alarm from the volume spike to a low-volume day.
- The three-day warning exists, but it is **marginal**: 127.89 vs a 127.05
  threshold, a margin of 0.84 cliques per 1,000 messages.
- At a stricter 99.5th-percentile threshold the alarm disappears. A one- or
  two-day shift, a slightly different clique definition, or a slightly different
  lookback can remove it.
- The 99th-percentile rule produces **18 alarm days in 2001** and **6 in 2000**.
  It is a candidate for human review, not an automated catastrophe alarm.

This is the first variant that gives a three-day lead, but the result is fragile
and must be reported as such.
