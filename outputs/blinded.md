# Blinded-style change-point check

The detector is deliberately simple and label-free:

- fixed graph-only features: active_nodes, edges, density, avg_degree, degree_centralization, avg_clustering, transitivity, degree_assortativity, max_k_core, degree_gini, reciprocity;
- robust median/MAD scaling;
- first differences;
- a three-month window mean-shift score;
- no event date, label, threshold or regime count during scoring.

The event date is used only below, after the scores are computed.

## Top detected months

| Rank | Month | Score |
|---:|---|---:|
| 1 | 2001-06 | 0.835 |
| 2 | 2001-09 | 0.810 |
| 3 | 2001-08 | 0.801 |
| 4 | 2000-07 | 0.791 |
| 5 | 2001-04 | 0.789 |

August 2001 ranks **3** with score **0.801**.

## What this does and does not say

The detector would have surfaced June 2001 first, then September 2001, with
August third. The same top-five list contains July 2000, a no-crisis month.
It is therefore not a unique August-2001 alarm.

The exercise is **post-hoc**: the feature set, window and score were chosen
after we had seen the data, so it is not a genuinely blinded prospective test.
It is a check against the stronger claim that a simple graph-only detector
would have singled out the event date.

A defensible predictive evaluation would need a pre-registered detector, many
event and non-event periods, rolling-origin forecasts, and a held-out horizon.
A deep forecaster such as PyTorch Forecasting would have far too little data
here; a simple state-space or change-point baseline is the honest instrument.
