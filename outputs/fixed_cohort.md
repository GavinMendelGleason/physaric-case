# Fixed-cohort check

The fixed cohort contains people active both before 14 August 2001 and from
20 August 2001 onward. Edges are retained only when both endpoints are in the
cohort, so new joiners and people who disappear cannot drive the comparison.

| Scope | People | Metric | Before | After | Change | p |
|---|---:|---|---:|---:|---:|---:|
| full | 17,781 | messages | 3936.5000 | 2802.7000 | -28.8% | 0.0173 |
| full | 17,781 | active_nodes | 2710.8125 | 3210.2000 | +18.4% | 0.13 |
| full | 17,781 | edges | 6020.6562 | 7788.4500 | +29.4% | 0.225 |
| full | 17,781 | density | 0.0017 | 0.0017 | +3.9% | 0.173 |
| full | 17,781 | avg_degree | 4.3538 | 4.5839 | +5.3% | 0.198 |
| full | 17,781 | reciprocity | 0.0833 | 0.1137 | +36.5% | 0.000735 |
| full | 17,781 | transitivity | 0.0484 | 0.0609 | +25.8% | 0.0246 |
| fixed | 7,296 | messages | 3060.5312 | 2607.2000 | -14.8% | 0.173 |
| fixed | 7,296 | active_nodes | 1934.5625 | 2545.6000 | +31.6% | 0.00869 |
| fixed | 7,296 | edges | 4123.8438 | 6711.0000 | +62.7% | 0.00492 |
| fixed | 7,296 | density | 0.0023 | 0.0023 | -0.4% | 0.125 |
| fixed | 7,296 | avg_degree | 4.2097 | 4.9616 | +17.9% | 0.0027 |
| fixed | 7,296 | reciprocity | 0.0979 | 0.1245 | +27.2% | 0.00919 |
| fixed | 7,296 | transitivity | 0.0592 | 0.0758 | +28.2% | 0.0127 |

The fixed cohort is a coverage control, not a causal estimate. If a result
disappears here, coverage/composition is a serious alternative explanation.
