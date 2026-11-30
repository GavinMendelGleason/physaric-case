# Finding

## Primary finding

The **internal message volume** fell after the mid-August 2001 CEO transition: from **3,856.182** in the weeks before 15 August to **2,802.700** afterward — a change of **-1,053.482** (-27.3%).

- 95% bootstrap CI for the difference: **[-2,029.400, -6.762]**
- Mann–Whitney p-value: **0.02703**
- Weeks before/after: **33/20**
- Confidence: **moderate** (observational, weekly snapshots; see limits)

The direction is consistent with the organisation contracting and concentrating its internal communication after Skilling's departure and Lay's return, before the December bankruptcy. This is an association, not a causal claim.

## Supporting monthly view

The monthly series is saved in `monthly_metrics.csv` and plotted in `monthly_network.png`.

| Month | Messages | Active nodes | Edges | Density | Centralisation | Largest component |
|---|---:|---:|---:|---:|---:|---:|
| 2001-01 | 17,805 | 4,015 | 12,414 | 0.0015 | 0.122 | 99.6% |
| 2001-02 | 17,161 | 4,316 | 13,620 | 0.0015 | 0.114 | 99.4% |
| 2001-03 | 20,731 | 4,114 | 15,361 | 0.0018 | 0.099 | 99.9% |
| 2001-04 | 26,391 | 5,448 | 18,577 | 0.0013 | 0.109 | 99.8% |
| 2001-05 | 23,620 | 7,461 | 31,032 | 0.0011 | 0.093 | 99.6% |
| 2001-06 | 11,242 | 6,804 | 22,911 | 0.0010 | 0.130 | 99.7% |
| 2001-07 | 7,017 | 4,496 | 12,942 | 0.0013 | 0.055 | 99.6% |
| 2001-08 | 6,093 | 5,116 | 15,837 | 0.0012 | 0.180 | 99.7% |
| 2001-09 | 6,982 | 6,661 | 20,443 | 0.0009 | 0.131 | 99.8% |
| 2001-10 | 22,470 | 8,241 | 35,356 | 0.0010 | 0.098 | 99.8% |
| 2001-11 | 17,628 | 7,236 | 30,235 | 0.0012 | 0.102 | 99.7% |
| 2001-12 | 6,168 | 3,797 | 11,472 | 0.0016 | 0.060 | 99.7% |

## Robustness

The same metric at three alternative split dates:

| Split | Difference | Change | p | Same direction |
|---|---:|---:|---:|---|
| 2001-06-01 | -2398.746 | -49.3% | 4.741e-06 | True |
| 2001-08-15 | -1053.482 | -27.3% | 0.02703 | True |
| 2001-10-01 | -209.183 | -6.0% | 0.5383 | True |

See `comparisons.csv` for all metrics and `finding.json` for the full payload. The finding should not be read as proof that the CEO change caused the network change.

## Limits

- The corpus is an incomplete archive of senior staff, not a census of Enron.
- Missing messages, aliases and external recipients can bias degree and volume.
- Weekly snapshots are descriptive; the p-value is a rank test, not a causal identification strategy.
- The finding is about the observed email network, not private meetings or all communication.
