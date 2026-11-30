# Dyad-level early-warning check

The dyad analysis distinguishes:

- **inner**: both endpoints had direct pre-event correspondence with Lay or Skilling;
- **peripheral**: exactly one endpoint did;
- **outside**: neither.

Ties are undirected dyads. `reciprocity` is the share of active dyads with
messages in both directions in the same week. `alternation` is the mean share
of adjacent messages that switch direction. `median_gap` is the median gap
between opposite-direction messages within a dyad-week. No message content is
used.

## Pre/post, +/- 8 weeks

| Year | Group | Metric | Pre | Post | Difference |
|---|---:|---|---:|---:|---:|
| 2000 | inner | reciprocity | 0.0721 | 0.1128 | +0.0407 |
| 2000 | inner | alternation | 0.0726 | 0.0875 | +0.0150 |
| 2000 | inner | median_gap | 20.8329 | 7.5046 | -13.3283 |
| 2000 | inner | messages | 165.0000 | 220.4444 | +55.4444 |
| 2000 | inner | active_dyads | 23.2500 | 29.6667 | +6.4167 |
| 2000 | peripheral | reciprocity | 0.0801 | 0.0606 | -0.0195 |
| 2000 | peripheral | alternation | 0.0622 | 0.0640 | +0.0018 |
| 2000 | peripheral | median_gap | 7.4508 | 8.7951 | +1.3443 |
| 2000 | peripheral | messages | 1836.3750 | 2454.2222 | +617.8472 |
| 2000 | peripheral | active_dyads | 336.6250 | 411.4444 | +74.8194 |
| 2000 | outside | reciprocity | 0.0382 | 0.0461 | +0.0079 |
| 2000 | outside | alternation | 0.0388 | 0.0447 | +0.0059 |
| 2000 | outside | median_gap | 6.2059 | 5.9122 | -0.2936 |
| 2000 | outside | messages | 13721.7500 | 18216.7778 | +4495.0278 |
| 2000 | outside | active_dyads | 2876.0000 | 3638.0000 | +762.0000 |
| 2001 | inner | reciprocity | 0.0486 | 0.0868 | +0.0382 |
| 2001 | inner | alternation | 0.0966 | 0.1448 | +0.0482 |
| 2001 | inner | median_gap | 13.1771 | 5.8451 | -7.3320 |
| 2001 | inner | messages | 1246.0000 | 1116.7778 | -129.2222 |
| 2001 | inner | active_dyads | 317.1250 | 322.1111 | +4.9861 |
| 2001 | peripheral | reciprocity | 0.0379 | 0.0628 | +0.0249 |
| 2001 | peripheral | alternation | 0.0674 | 0.1161 | +0.0487 |
| 2001 | peripheral | median_gap | 8.8242 | 7.2258 | -1.5985 |
| 2001 | peripheral | messages | 4492.0000 | 4736.7778 | +244.7778 |
| 2001 | peripheral | active_dyads | 1213.1250 | 1505.6667 | +292.5417 |
| 2001 | outside | reciprocity | 0.0329 | 0.0374 | +0.0045 |
| 2001 | outside | alternation | 0.0713 | 0.0812 | +0.0098 |
| 2001 | outside | median_gap | 8.1483 | 7.5490 | -0.5993 |
| 2001 | outside | messages | 7483.5000 | 14310.2222 | +6826.7222 |
| 2001 | outside | active_dyads | 3014.6250 | 5032.2222 | +2017.5972 |

## Pre-event window versus 2000

The event date is used only to select the reported window; the comparison is
still descriptive. A positive `pre_diff_vs_2000` means the 2001 pre-event
window was higher than the same calendar window in 2000.

| Group | Metric | 2001 pre | 2000 same window | Difference |
|---|---:|---:|---:|---:|
| inner | reciprocity | 0.0486 | 0.0721 | -0.0235 |
| inner | alternation | 0.0966 | 0.0726 | +0.0240 |
| inner | median_gap | 13.1771 | 20.8329 | -7.6558 |
| peripheral | reciprocity | 0.0379 | 0.0801 | -0.0422 |
| peripheral | alternation | 0.0674 | 0.0622 | +0.0052 |
| peripheral | median_gap | 8.8242 | 7.4508 | +1.3735 |
| outside | reciprocity | 0.0329 | 0.0382 | -0.0054 |
| outside | alternation | 0.0713 | 0.0388 | +0.0325 |
| outside | median_gap | 8.1483 | 6.2059 | +1.9425 |

## Reading

This is the closest thing to a dyad-level event-building check available from
headers alone. It is still post-hoc: the window, groups and metrics are chosen
after seeing the data. A real alarm would require a pre-registered threshold,
multiple events and an out-of-sample evaluation. The 2000 columns are a
calendar placebo, not a clean control for coverage or trend.
