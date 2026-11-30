# Bounded DyNAM / relational-event model

This is a real `goldfish` DyNAM choice model, not an aggregate graph metric. It
is fit on a **bounded sample**: the 60 most active internal actors and up to
5,000 sampled events per period. The choice model includes:

- inertia (existing tie), 14-day window;
- reciprocity, 14-day window;
- transitivity, 14-day window;
- in-degree and out-degree;
- same executive-exposure group.

A separate rate model was not fitted. The sample is selected for tractability;
the full corpus would require a remote job and a larger risk set.

| Term | 2000 pre | 2000 post | Δ2000 | 2001 pre | 2001 post | Δ2001 | Difference-in-differences |
|---|---:|---:|---:|---:|---:|---:|---:|
| indeg | 0.059 | 0.038 | -0.021 | 0.079 | 0.053 | -0.026 | -0.005 (SE 0.010) |
| inertia | 3.801 | 2.821 | -0.980 | 2.494 | 4.099 | +1.605 | +2.585 (SE 0.096) |
| outdeg | -0.009 | -0.010 | -0.001 | -0.003 | -0.021 | -0.018 | -0.016 (SE 0.010) |
| recip | 0.896 | 0.660 | -0.236 | 0.533 | 0.460 | -0.073 | +0.163 (SE 0.086) |
| same | -0.023 | 0.288 | +0.311 | 0.124 | 0.036 | -0.088 | -0.399 (SE 0.076) |
| trans | 0.247 | 0.237 | -0.010 | 0.192 | 0.181 | -0.011 | -0.000 (SE 0.032) |

## Reading

The strongest result is **inertia**: the tendency to direct an email to an
already-used contact rises after the event in 2001 (`+1.605`) while it falls in
the 2000 placebo (`-0.980`); the simple DiD is about `+2.585` with SE `0.096`.

Reciprocity and transitivity coefficients do **not** show an event-specific
increase; in both years they move slightly down. The executive-exposure term is
positive pre-event in 2001 but not post, and changes in the opposite direction in
2000.

This is still descriptive and bounded: 60 actors, 5,000 events per period, top-
activity selection, no rate model, no seasonal adjustment. It suggests a
post-event shift toward existing ties, not a pre-event alarm.
