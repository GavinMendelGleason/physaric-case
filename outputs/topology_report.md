# Topology report

Volume is seasonally confounded: the weekly message count falls through the
summer, and the August split is not a clean natural experiment. The graph
measures below ask whether the internal network's *shape* changed, independent
of how much mail was sent.

## Pre/post 15 August 2001

| Metric | Before | After | Change | p | 95% CI |
|---|---:|---:|---:|---:|---|
| reciprocity | 0.0828 | 0.1137 | +37.4% | 0.000542 | [+0.0167, +0.0449] |
| edges | 5975.6667 | 7788.4500 | +30.3% | 0.209 | [-116.7032, +3773.9414] |
| transitivity | 0.0486 | 0.0609 | +25.4% | 0.0234 | [+0.0006, +0.0237] |
| active_nodes | 2700.1515 | 3210.2000 | +18.9% | 0.117 | [-128.8115, +1132.9228] |
| avg_degree | 4.3384 | 4.5839 | +5.7% | 0.166 | [-0.1219, +0.6175] |
| degree_centralization | 0.1257 | 0.1194 | -5.0% | 0.117 | [-0.0408, +0.0321] |
| avg_clustering | 0.2002 | 0.2091 | +4.4% | 0.653 | [-0.0108, +0.0274] |
| degree_assortativity | -0.3128 | -0.2998 | -4.2% | 0.64 | [-0.0290, +0.0537] |
| density | 0.0017 | 0.0017 | +4.0% | 0.155 | [-0.0003, +0.0005] |
| max_k_core | 10.4242 | 10.1500 | -2.6% | 0.874 | [-1.5728, +0.9108] |
| largest_component_share | 0.9901 | 0.9935 | +0.3% | 0.00176 | [-0.0030, +0.0093] |
| degree_gini | 0.6549 | 0.6551 | +0.0% | 0.383 | [-0.0150, +0.0134] |

## Seasonal view

| Period | Weeks | Reciprocity | Transitivity | Density | Avg degree | Degree Gini |
|---|---:|---:|---:|---:|---:|---:|
| pre_summer | 22 | 0.0910 | 0.0518 | 0.0017 | 4.533 | 0.6581 |
| summer | 11 | 0.0665 | 0.0420 | 0.0016 | 3.948 | 0.6485 |
| post | 11 | 0.1033 | 0.0531 | 0.0014 | 4.690 | 0.6661 |
| late | 9 | 0.1265 | 0.0704 | 0.0022 | 4.454 | 0.6417 |

## Split sensitivity

| Split | Reciprocity change | p | Transitivity change | p |
|---|---:|---:|---:|---:|
| 2001-06-01 | +6.6% | 0.8638 | +4.6% | 0.6979 |
| 2001-08-15 | +37.4% | 0.0005425 | +25.4% | 0.02344 |
| 2001-10-01 | +54.5% | 5.383e-06 | +38.6% | 0.006264 |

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
