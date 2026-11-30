# Decay-weighted sliding windows

Adapted from Zenk & Stadtfeld (2010):

- directed graph, each event adds to a tie;
- half-life 14 days;
- 14-day lookback;
- weekly window stride;
- binary terms from any edge present in the lookback;
- weighted reciprocity uses `min(w_ij, w_ji) / sum(w)`.

This is the measurement layer, not the full ERGM/DyNAM model.

| Term | 2000 pre | 2000 post | 2001 pre | 2001 post | 2000 mean | 2001 mean |
|---|---:|---:|---:|---:|---:|---:|
| reciprocity | 0.1032 | 0.1177 | 0.1030 | 0.1356 | 0.1087 | 0.1155 |
| transitivity | 0.0485 | 0.0576 | 0.0614 | 0.0710 | 0.0520 | 0.0651 |
| two_path | 20987.2500 | 73068.7000 | 92765.0000 | 149864.3000 | 41018.5769 | 114726.2692 |
| two_in_star | 8643.5000 | 33217.6000 | 45588.9375 | 73918.2000 | 18095.0769 | 56484.8077 |
| two_out_star | 158125.7812 | 414437.1500 | 525883.9688 | 681632.4500 | 256707.0769 | 585787.2308 |
| weighted_reciprocity | 0.0892 | 0.0842 | 0.0707 | 0.0783 | 0.0873 | 0.0736 |

The 2000 columns are a calendar placebo. The binary terms are sensitive to the
lookback and to coverage; the half-life is borrowed from a student project and
is not tuned for Enron. Treat trajectories as descriptive.
