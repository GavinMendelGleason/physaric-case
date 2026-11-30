# Finding

## Primary finding

The **reciprocity of internal ties** rose after the 14 August 2001 CEO transition: from **0.0833** in the weeks before the event to **0.1137** afterward — a change of **+0.0304** (+36.5%). The event week is excluded; the first full post-event week starts 20 August.

- 95% bootstrap CI for the difference: **[+0.0165, +0.0441]**
- Mann–Whitney p-value: **0.000735**
- Weeks before/after (event week excluded): **32/20**
- Confidence: **high** (observational, weekly snapshots; see limits)

This is a change in the pattern of internal ties, not only a change in volume. It is descriptive: the no-crisis 2000 calendar shows the same summer-to-autumn direction, and a blinded graph-only change-point detector ranks August 2001 third, not first. It is not an event-specific predictor or a causal claim.

## Supporting monthly view

The monthly series is saved in `monthly_metrics.csv` and plotted in `monthly_network.png`.

| Month | Messages | Active nodes | Edges | Density | Reciprocity | Transitivity | Largest component |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2001-01 | 17,805 | 4,015 | 12,414 | 0.0015 | 0.1397 | 0.0830 | 99.6% |
| 2001-02 | 17,161 | 4,316 | 13,620 | 0.0015 | 0.1268 | 0.0794 | 99.4% |
| 2001-03 | 20,731 | 4,114 | 15,361 | 0.0018 | 0.1506 | 0.0988 | 99.9% |
| 2001-04 | 26,391 | 5,448 | 18,577 | 0.0013 | 0.1443 | 0.0769 | 99.8% |
| 2001-05 | 23,620 | 7,461 | 31,031 | 0.0011 | 0.1109 | 0.0534 | 99.6% |
| 2001-06 | 11,242 | 6,804 | 22,911 | 0.0010 | 0.0921 | 0.0441 | 99.7% |
| 2001-07 | 7,017 | 4,496 | 12,942 | 0.0013 | 0.1083 | 0.0872 | 99.6% |
| 2001-08 | 6,093 | 5,116 | 15,837 | 0.0012 | 0.1127 | 0.0572 | 99.7% |
| 2001-09 | 6,982 | 6,661 | 20,443 | 0.0009 | 0.1244 | 0.0453 | 99.8% |
| 2001-10 | 22,470 | 8,241 | 35,356 | 0.0010 | 0.1904 | 0.0889 | 99.8% |
| 2001-11 | 17,628 | 7,236 | 30,235 | 0.0012 | 0.1871 | 0.0950 | 99.7% |
| 2001-12 | 6,168 | 3,797 | 11,472 | 0.0016 | 0.1834 | 0.1108 | 99.7% |

## Volume caveat

Internal message volume fell over the same period, but summer is a plausible
confounder: the weekly series declines from June, before the event. The
topology report in `topology_report.md` gives the seasonal view and treats
`messages` as a comparison, not the primary claim.

## Robustness

The same metric at three alternative split dates:

| Split | Difference | Change | p | Same direction |
|---|---:|---:|---:|---|
| 2001-06-01 | +0.0070 | +7.7% | 1 | True |
| 2001-08-20 | +0.0304 | +36.5% | 0.000735 | True |
| 2001-10-01 | +0.0446 | +53.8% | 6.556e-06 | True |

See `comparisons.csv` for all metrics and `finding.json` for the full payload. The finding should not be read as proof that the CEO change caused the network change.

## Limits

- The corpus is an incomplete archive of senior staff, not a census of Enron.
- Missing messages, aliases and external recipients can bias degree and volume.
- Weekly snapshots are descriptive; the p-value is a rank test, not a causal identification strategy.
- Summer and late-year seasonality are shown, not fully adjusted away.
- The finding is about the observed email network, not private meetings or all communication.
