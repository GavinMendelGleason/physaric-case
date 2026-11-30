# Daily clique signal around the 2 December collapse

The clique signal is a daily maximal-clique count (cliques of size at least
three) over the internal graph. It is a proxy for the paper's "active email
cliques", not the same definition.

At each day the threshold is the prior 90-day quantile. No future data and no
event date enter the score.

## Signal around the end of November

| Day | Maximal cliques | Messages | Prior 90d q=0.99 threshold | Alarm |
|---|---:|---:|---:|---|
| 2001-11-16 | 588 | 7,715 | 1,122 | no |
| 2001-11-19 | **1,302** | 45,463 | 1,122 | **yes** |
| 2001-11-20 | 861 | 12,982 | 1,160 | no |
| 2001-11-21 | 841 | 11,801 | 1,160 | no |
| 2001-11-26 | 937 | 15,649 | 1,160 | no |
| 2001-11-28 | 397 | 4,310 | 1,160 | no |
| 2001-11-29 | 310 | 2,424 | 1,160 | no |
| 2001-11-30 | 245 | 2,824 | 1,160 | no |
| 2001-12-01 | 13 | 152 | 1,160 | no |
| 2001-12-02 | 8 | 139 | 1,160 | no |

The alarm is **19 November 2001**, 13 days before the 2 December bankruptcy
filing. The three days before the filing are 29 November, 30 November and
1 December; the signal is low on all three, partly because they are Thursday,
Friday and the weekend.

## Threshold trade-off

| Threshold rule | 2001 alarm days | Alarms 18 Nov-1 Dec | Three-day window? |
|---|---:|---|---|
| Prior 90d q=0.90 | 76 | 19, 20, 21, 26, 27 Nov | no |
| Prior 90d q=0.95 | 51 | 19 Nov | no |
| Prior 90d q=0.99 | 28 | 19 Nov | no |
| Prior 90d q=0.999 | 19 | 19 Nov | no |
| Fixed threshold 300 | 99 | 19-21, 26-29 Nov | yes |
| Fixed threshold 1000 | 5 | 19 Nov | no |
| Fixed threshold 1159 | 1 | 19 Nov | no |

The fixed thresholds are shown only as a trade-off; choosing 1000 or 1159 after
seeing the event is not a valid alarm rule.

## Reading

- A **13-day lead** is available at the 99.9th percentile, but it buys
  **19 alarm days in 2001**; the signal is not specific.
- A threshold low enough to fire in the three-day window fires on **99 days**
  in 2001.
- The 19 November spike coincides with an unusually large message day
  (45,463 messages), so the clique count is not independent of volume.
- The three-day window contains a weekend; a business-day version also does not
  cross the 99th-percentile threshold.

So the answer is not "no threshold". It is: **the clique signal can give a
13-day warning if you accept roughly one alarm every three weeks; it cannot give
a clean three-day warning.** That is a candidate, not a deployable alarm.
