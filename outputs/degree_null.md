# Degree-preserving nulls

The null uses the directed configuration model with the observed in/out-degree
sequences, then simplifies parallel edges and removes self-loops. It preserves
the degree sequence, not the observed clustering.

| Period | Metric | Observed | Null mean | Null SD | z |
|---|---:|---:|---:|---:|---:|
| before | reciprocity | 0.1663 | 0.0136 | 0.0004 | +357.77 |
| before | transitivity | 0.0872 | 0.0405 | 0.0004 | +111.64 |
| before | clustering | 0.2531 | 0.0624 | 0.0009 | +219.16 |
| after | reciprocity | 0.2140 | 0.0136 | 0.0003 | +630.11 |
| after | transitivity | 0.0908 | 0.0387 | 0.0004 | +132.19 |
| after | clustering | 0.2365 | 0.0551 | 0.0011 | +159.01 |

A large z means the observed value is unusual relative to degree alone. It
does not identify an event cause.
