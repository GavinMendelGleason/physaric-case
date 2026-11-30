# Topology report

Volume is seasonally confounded: the weekly message count falls through the
summer, and the August split is not a clean natural experiment. The graph
measures below ask whether the internal network's *shape* changed, independent
of how much mail was sent.

## Pre/post event

Enron's press release is dated Tuesday, 14 August 2001. The week of 13 August
contains the event and is excluded; the first full post-event week starts on
20 August.

| Metric | Before | After | Change | p | 95% CI |
|---|---:|---:|---:|---:|---|
| reciprocity | 0.0833 | 0.1137 | +36.5% | 0.000735 | [+0.0164, +0.0455] |
| edges | 6020.6562 | 7788.4500 | +29.4% | 0.225 | [-158.4694, +3626.1598] |
| transitivity | 0.0484 | 0.0609 | +25.8% | 0.0246 | [+0.0010, +0.0241] |
| active_nodes | 2710.8125 | 3210.2000 | +18.4% | 0.13 | [-176.2452, +1136.8064] |
| degree_centralization | 0.1272 | 0.1194 | -6.2% | 0.0923 | [-0.0432, +0.0297] |
| avg_degree | 4.3538 | 4.5839 | +5.3% | 0.198 | [-0.1395, +0.6056] |
| avg_clustering | 0.2009 | 0.2091 | +4.1% | 0.728 | [-0.0116, +0.0280] |
| density | 0.0017 | 0.0017 | +3.9% | 0.173 | [-0.0003, +0.0005] |
| degree_assortativity | -0.3110 | -0.2998 | -3.6% | 0.742 | [-0.0306, +0.0511] |
| max_k_core | 10.4375 | 10.1500 | -2.8% | 0.849 | [-1.5439, +0.8503] |
| largest_component_share | 0.9900 | 0.9935 | +0.4% | 0.0021 | [-0.0030, +0.0094] |
| degree_gini | 0.6552 | 0.6551 | -0.0% | 0.403 | [-0.0150, +0.0128] |

## Seasonal view

| Period | Weeks | Reciprocity | Transitivity | Density | Avg degree | Degree Gini |
|---|---:|---:|---:|---:|---:|---:|
| pre_summer | 22 | 0.0910 | 0.0518 | 0.0017 | 4.533 | 0.6581 |
| summer | 10 | 0.0665 | 0.0409 | 0.0016 | 3.958 | 0.6488 |
| post | 11 | 0.1033 | 0.0531 | 0.0014 | 4.690 | 0.6661 |
| late | 9 | 0.1265 | 0.0704 | 0.0022 | 4.454 | 0.6417 |

## Split sensitivity

| Split | Reciprocity change | p | Transitivity change | p |
|---|---:|---:|---:|---:|
| 2001-06-01 | +7.7% | 1 | +4.6% | 0.6769 |
| 2001-08-20 | +36.5% | 0.000735 | +25.8% | 0.0246 |
| 2001-10-01 | +53.8% | 6.556e-06 | +39.0% | 0.006267 |

## Tie turnover

`edge_turnover.csv` reports adjacent-period Jaccard overlap of internal
undirected ties. Mean weekly Jaccard: **0.175**;
mean new ties per week: **4892**; mean dropped:
**4949**.

## Reading

- `density`, `avg_degree`, `max_k_core` and `degree_gini` are size/shape controls;
  if they stay flat while `reciprocity` or `transitivity` moves, the change is
  relational rather than simply more people or more mail.
- `reciprocity` is directed: the share of internal arcs whose reverse also exists.
- `transitivity` is undirected: the share of open two-paths that close into triangles.
- The June split is a seasonal/placebo check; if reciprocity is already moving by
  June, the August timing is not clean. The table above makes that visible.
- These are observational and weekly; the summer/autumn pattern is shown rather
  than adjusted away. Do not read the August split as causal identification.
- The Lean package formalises the shared definitions and proves basic
  invariants; the Python implementation is the empirical instrument.
